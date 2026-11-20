#!/usr/bin/env python3
"""
scripts/37_synthesize_scholarly_titles.py

Synthesizes publication-grade scholarly titles for all tiers of the English Poetry topic hierarchy:
- 45 Granular Facets (Tier 2)
- 30 Intermediate Sub-Macros
- 13 Macro Thematic Pillars (Tier 1)

Titling Architecture:
- Primary Title (short_title): 2 to 3 words. Concise, elegant, academic (e.g. 'Spoon River Realism').
- Subtitle (subtitle): 3 to 6 words. Canonical triad / dual-axis scope (e.g. 'Midwestern Epitaphs & Working-Class Struggle').
- Category Type: thematic_motif | poetic_form_or_genre | canonical_work_cycle | stylistic_vernacular.
- Rationale: 1-2 sentence literary-historical justification.

Execution:
Purely local offline execution using Ollama (llama3:latest).
Supports incremental disk caching, checkpoint resumption, and --apply flag to update catalogs and re-render HTML.
"""

import argparse
import json
import logging
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("title_synthesizer")

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data/topics"
CATALOG_MACRO = DATA_DIR / "two_tier_macro_catalog.csv"
CATALOG_SUBMACRO = DATA_DIR / "two_tier_submacro_catalog.csv"
CATALOG_FACET = DATA_DIR / "two_tier_detailed_catalog.csv"
ASSIGN_PARQUET = DATA_DIR / "two_tier_assignments_all.parquet"
OUTPUT_CACHE_JSON = DATA_DIR / "synthesized_scholarly_titles.json"
OUTPUT_TITLES_CSV = DATA_DIR / "synthesized_scholarly_titles.csv"


class OllamaClient:
    def __init__(self, host: str = "http://127.0.0.1:11434", model: str = "llama3:latest", timeout: int = 90):
        self.host = host.rstrip("/")
        self.model = model
        self.timeout = timeout

    def generate_json(self, system_prompt: str, user_prompt: str, max_retries: int = 3) -> Dict[str, Any]:
        url = f"{self.host}/api/generate"
        payload = {
            "model": self.model,
            "system": system_prompt,
            "prompt": user_prompt,
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0.1,
                "num_predict": 180,
            },
        }
        data_bytes = json.dumps(payload).encode("utf-8")

        for attempt in range(1, max_retries + 1):
            try:
                req = urllib.request.Request(
                    url,
                    data=data_bytes,
                    headers={"Content-Type": "application/json"},
                )
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    res_raw = resp.read().decode("utf-8")
                    parsed = json.loads(res_raw)
                    resp_text = parsed.get("response", "{}")
                    data = json.loads(resp_text)
                    return data
            except Exception as e:
                logger.warning("Attempt %d failed for prompt: %s. Retrying...", attempt, e)
                time.sleep(2 * attempt)

        raise RuntimeError(f"Failed to obtain valid JSON from Ollama after {max_retries} attempts.")


def clean_title(title: str, max_words: int = 4) -> str:
    """Normalize and enforce Title Case and word count limit."""
    t = re.sub(r'["\']', "", title).strip()
    words = t.split()
    if len(words) > max_words:
        # Keep within bounds
        words = words[:max_words]
    cleaned = " ".join(words)
    return cleaned.title()


def clean_subtitle(subtitle: str, max_words: int = 7) -> str:
    """Normalize subtitle and strip trailing incomplete prepositions/conjunctions."""
    t = re.sub(r'["\']', "", subtitle).strip()
    words = t.split()
    if len(words) > max_words:
        words = words[:max_words]
    s = " ".join(words).title()
    bad_endings = [" and", " &", " the", " in", " of", " to", " on", ",", ":", ";", " with"]
    changed = True
    while changed:
        changed = False
        s = s.strip(" ,:;&-")
        for b in bad_endings:
            if s.lower().endswith(b):
                s = s[:-len(b)].strip(" ,:;&-")
                changed = True
    return s


def load_cache() -> Dict[str, Any]:
    if OUTPUT_CACHE_JSON.exists():
        try:
            with open(OUTPUT_CACHE_JSON, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.warning("Could not read existing cache: %s. Starting fresh.", e)
    return {"facets": {}, "submacros": {}, "macros": {}}


def save_cache(cache: Dict[str, Any]) -> None:
    OUTPUT_CACHE_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_CACHE_JSON, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=2, ensure_ascii=False)


# =========================================================================
# FACET PROMPTING (Tier 2)
# =========================================================================

FACET_SYSTEM_PROMPT = """You are an expert literary historian specializing in British and American poetry (1798–1929).
Your objective is to induce a precise, scholarly thematic designation for a cluster of historical poems discovered via unsupervised machine learning.

CRITICAL INSTRUCTIONS:
1. short_title: 2 to 3 words only. This is the PRIMARY TITLE for display in charts, tables, and buttons (e.g. 'Chivalric Romance', 'Cemetery Realism', 'Spoon River Epitaphs', 'Avian Lyricism'). Clear, elegant, and academic.
2. subtitle: 3 to 6 words. Explanatory subtitle capturing canonical anchors or dual axes (e.g. 'Midwestern Epitaphs & Working-Class Realism', 'Barrett Browning Künstlerroman & Marriage Debate').
3. category_type: Select exactly one of: 'thematic_motif', 'poetic_form_or_genre', 'canonical_work_cycle', 'stylistic_vernacular'.
4. rationale: Exactly 1 concise sentence (max 25 words) justifying how the keywords and exemplar poems support this designation.
5. Strict Negative Constraints: NEVER use meta-labels like 'Poem', 'Verse', 'Topic', 'Cluster'. Do NOT invent modern anachronisms (e.g. no 'Climate Change').

Respond strictly in valid JSON matching this schema:
{
  "short_title": "...",
  "subtitle": "...",
  "category_type": "...",
  "rationale": "..."
}"""


def build_facet_prompt(
    fid: int,
    facet_row: pd.Series,
    facet_poems: pd.DataFrame,
) -> str:
    n_poems = len(facet_poems)
    auth_counts = facet_poems["author"].value_counts()
    n_eff = 1.0 / sum((auth_counts / n_poems) ** 2) if n_poems > 0 else 1.0
    top_auths = ", ".join(
        [f"{a} ({c / n_poems * 100:.1f}%)" for a, c in auth_counts.head(3).items()]
    )
    peak_decade = facet_poems["decade"].mode().iloc[0] if not facet_poems.empty else "1880s"

    # Exemplars: top 3 by primary_facet_probability
    exemplars = facet_poems.sort_values(by="primary_facet_probability", ascending=False).head(3)
    exemplars_str = ""
    for i, (_, r) in enumerate(exemplars.iterrows(), 1):
        snip = str(r["poem_text"])[:200].replace("\n", " ").strip()
        exemplars_str += f'{i}. "{r["poem_title"]}" by {r["author"]} ({r["first_publication_year"]}) [prob: {r["primary_facet_probability"]:.3f}]\n   Excerpt: "{snip}..."\n'

    prompt = f"""Analyze Granular Facet {fid}:
- Parent Macro Pillar: Macro {facet_row.get('parent_macro_id', '')} ({facet_row.get('parent_macro_title', '')})
- Total Poems in Facet: {facet_row.get('poem_count', n_poems)} ({facet_row.get('percentage', 0.0)}% of corpus)
- Distinctive c-TF-IDF Vocabulary: {facet_row.get('top_keywords', '')}
- Author Distribution: N_effective = {n_eff:.2f} | Top Authors: {top_auths}
- Peak Decadal Era: {peak_decade}
- Representative Exemplar Poems:
{exemplars_str}
Formulate the primary short_title, subtitle, category_type, and rationale."""
    return prompt


# =========================================================================
# SUB-MACRO PROMPTING (Intermediate Tier)
# =========================================================================

SUBMACRO_SYSTEM_PROMPT = """You are an expert literary historian specializing in British and American poetry (1798–1929).
Your role is to formulate scholarly designations for intermediate Sub-Macro thematic groupings.

GUIDELINES:
1. short_title: 2 to 3 words only. Primary title (e.g. 'Heroic Romance', 'Folk Dialect', 'Mountain Sublime').
2. subtitle: 3 to 6 words. Comprehensive subtitle capturing constituent facets (e.g. 'Chivalric Romance, Heroic Epic & Ballad Saga').
3. category_type: Choose exactly one of: 'thematic_motif', 'poetic_form_or_genre', 'canonical_work_cycle', 'stylistic_vernacular'.
4. rationale: Exactly 1 concise sentence (max 25 words) explaining why this title unifies the constituent facets.
5. Strict Negative Constraints: Do NOT use meta-words like 'Poem', 'Verse', 'Topic', 'Cluster'.

Respond strictly in valid JSON matching this schema:
{
  "short_title": "...",
  "subtitle": "...",
  "category_type": "...",
  "rationale": "..."
}"""


def build_submacro_prompt(
    sub_row: pd.Series,
    facet_data: Dict[int, Dict[str, Any]],
) -> str:
    raw_fids = str(sub_row["facet_ids"]).split(",")
    fids = [int(f.strip()) for f in raw_fids if f.strip().isdigit()]

    facet_summaries = []
    for fid in fids:
        if fid in facet_data:
            finfo = facet_data[fid]
            facet_summaries.append(
                f"Facet {fid}: {finfo.get('short_title', 'Facet ' + str(fid))} - {finfo.get('subtitle', '')} [Keywords: {finfo.get('keywords', '')[:60]}]"
            )

    facets_str = "\n".join(facet_summaries) if facet_summaries else str(sub_row.get("facet_labels", ""))

    prompt = f"""Analyze Sub-Macro {sub_row['submacro_id']}:
- Parent Macro Pillar: {sub_row.get('parent_macro_title', '')}
- Constituent Facets: {sub_row.get('facet_ids', '')}
{facets_str}
- Total Poems in Sub-Macro: {sub_row.get('poem_count', 0)} ({float(sub_row.get('submacro_share_in_macro', 0.0))*100:.1f}% of Macro Pillar)
- Key Exemplars: {sub_row.get('key_exemplars', '')}
Formulate the primary short_title, subtitle, category_type, and rationale."""
    return prompt


# =========================================================================
# MACRO PROMPTING (Tier 1)
# =========================================================================

MACRO_SYSTEM_PROMPT = """You are a senior literary historian directing a computational study of English poetry (1798–1929).
Your role is to formulate canonical, authoritative designations for 13 Macro Thematic Pillars.

TITLING METHODOLOGY:
- short_title: 2 to 3 words. Concise, elegant, primary title for charts and navigation (e.g. 'Heroic Romance', 'Vernacular Balladry', 'Sacred Devotion', 'Seasonal Pastoral', 'Epitaphs & Satire').
- subtitle: 3 to 6 words. Triad / dual-axis canonical scope (e.g. 'Chivalric Romance, Epic Myth & Narrative Saga', 'Realist Epitaphs & Victorian Social Satire').
- category_type: Choose one of: 'thematic_motif', 'poetic_form_or_genre', 'canonical_work_cycle', 'stylistic_vernacular'.
- rationale: Exactly 1 concise sentence (max 25 words) defining the overarching literary tradition.

Respond strictly in valid JSON matching this schema:
{
  "short_title": "...",
  "subtitle": "...",
  "category_type": "...",
  "rationale": "..."
}"""


def build_macro_prompt(
    macro_row: pd.Series,
    submacros_in_macro: List[pd.Series],
    submacro_cache: Dict[str, Any],
) -> str:
    sub_desc = []
    for sr in submacros_in_macro:
        sid = str(sr["submacro_id"])
        stitle = submacro_cache.get(sid, {}).get("short_title", sr.get("submacro_title", ""))
        sub_desc.append(f"- Sub-Macro {sid}: {stitle} (Facets: {sr.get('facet_ids', '')}, {sr.get('poem_count', 0)} poems)")

    subs_str = "\n".join(sub_desc)

    prompt = f"""Analyze Macro Thematic Pillar {macro_row['macro_id']}:
- Total Poems in Pillar: {macro_row.get('poem_count', 0)} ({macro_row.get('percentage', 0.0)}% of corpus)
- Cohesion Metric: {macro_row.get('cohesion_score', 0.0):.3f} | Competing Distance: {macro_row.get('nearest_competing_distance', 0.0):.3f}
- Macro-Wide c-TF-IDF Hot Words: {macro_row.get('top_keywords', '')}
- Constituent Sub-Macros:
{subs_str}
Formulate the primary short_title, subtitle, category_type, and rationale."""
    return prompt


# =========================================================================
# MAIN SYNTHESIS ORCHESTRATOR
# =========================================================================

def run_synthesis(
    level: str = "all",
    force: bool = False,
    dry_run: bool = False,
    host: str = "http://127.0.0.1:11434",
    model: str = "llama3:latest",
) -> Dict[str, Any]:
    client = OllamaClient(host=host, model=model)
    cache = load_cache()

    logger.info("Loading catalog datasets from %s", DATA_DIR)
    facet_df = pd.read_csv(CATALOG_FACET)
    submacro_df = pd.read_csv(CATALOG_SUBMACRO)
    macro_df = pd.read_csv(CATALOG_MACRO)
    assign_df = pd.read_parquet(ASSIGN_PARQUET)

    # 1. Synthesize Facets
    if level in ("all", "facets"):
        logger.info("=== Synthesizing Granular Facets (Tier 2: 45 Facets) ===")
        facet_items = facet_df.iterrows()
        if dry_run:
            facet_items = list(facet_df.iterrows())[:2]

        for _, r in facet_items:
            fid = int(r["facet_id"])
            fid_str = str(fid)
            if not force and fid_str in cache["facets"]:
                logger.info("Facet %d already cached: '%s' (%s)", fid, cache["facets"][fid_str].get("short_title"), cache["facets"][fid_str].get("subtitle"))
                continue

            sub_poems = assign_df[assign_df["primary_facet_id"] == fid]
            prompt = build_facet_prompt(fid, r, sub_poems)
            logger.info("Querying Ollama for Facet %d...", fid)
            t0 = time.time()
            res = client.generate_json(FACET_SYSTEM_PROMPT, prompt)
            elapsed = time.time() - t0

            # Clean and sanitize fields
            res["short_title"] = clean_title(res.get("short_title", f"Facet {fid}"), max_words=3)
            res["subtitle"] = clean_title(res.get("subtitle", str(r.get("facet_label", ""))), max_words=6)
            cache["facets"][fid_str] = {
                "facet_id": fid,
                "short_title": res["short_title"],
                "subtitle": res["subtitle"],
                "category_type": res.get("category_type", "thematic_motif"),
                "rationale": res.get("rationale", "").strip(),
                "top_keywords": str(r.get("top_keywords", "")),
            }
            save_cache(cache)
            logger.info("Facet %d synthesized in %.1fs -> '%s' | Subtitle: '%s'", fid, elapsed, res["short_title"], res["subtitle"])

    # Prepare facet data map for sub-macros
    facet_data_map = {}
    for _, r in facet_df.iterrows():
        fid = int(r["facet_id"])
        fid_str = str(fid)
        cached_f = cache["facets"].get(fid_str, {})
        facet_data_map[fid] = {
            "short_title": cached_f.get("short_title", f"Facet {fid}"),
            "subtitle": cached_f.get("subtitle", str(r.get("facet_label", ""))),
            "keywords": str(r.get("top_keywords", "")),
        }

    # 2. Synthesize Sub-Macros
    if level in ("all", "submacros"):
        logger.info("=== Synthesizing Intermediate Sub-Macros (30 Sub-Macros) ===")
        sub_items = submacro_df.iterrows()
        if dry_run:
            sub_items = list(submacro_df.iterrows())[:2]

        for _, sr in sub_items:
            sid = str(sr["submacro_id"])
            if not force and sid in cache["submacros"]:
                logger.info("Sub-Macro %s already cached: '%s' (%s)", sid, cache["submacros"][sid].get("short_title"), cache["submacros"][sid].get("subtitle"))
                continue

            prompt = build_submacro_prompt(sr, facet_data_map)
            logger.info("Querying Ollama for Sub-Macro %s...", sid)
            t0 = time.time()
            res = client.generate_json(SUBMACRO_SYSTEM_PROMPT, prompt)
            elapsed = time.time() - t0

            res["short_title"] = clean_title(res.get("short_title", str(sr.get("submacro_title", "")).split(",")[0]), max_words=3)
            res["subtitle"] = clean_title(res.get("subtitle", str(sr.get("submacro_title", ""))), max_words=6)
            cache["submacros"][sid] = {
                "submacro_id": sid,
                "short_title": res["short_title"],
                "subtitle": res["subtitle"],
                "category_type": res.get("category_type", "thematic_motif"),
                "rationale": res.get("rationale", "").strip(),
            }
            save_cache(cache)
            logger.info("Sub-Macro %s synthesized in %.1fs -> '%s' | Subtitle: '%s'", sid, elapsed, res["short_title"], res["subtitle"])

    # 3. Synthesize Macro Pillars
    if level in ("all", "macros"):
        logger.info("=== Synthesizing Macro Pillars (Tier 1: 13 Macros) ===")
        macro_items = macro_df.iterrows()
        if dry_run:
            macro_items = list(macro_df.iterrows())[:2]

        for _, mr in macro_items:
            mid = int(mr["macro_id"])
            mid_str = str(mid)
            if not force and mid_str in cache["macros"]:
                logger.info("Macro %d already cached: '%s' (%s)", mid, cache["macros"][mid_str].get("short_title"), cache["macros"][mid_str].get("subtitle"))
                continue

            submacros_in_m = [r for _, r in submacro_df.iterrows() if int(r["parent_macro_id"]) == mid]
            prompt = build_macro_prompt(mr, submacros_in_m, cache["submacros"])
            logger.info("Querying Ollama for Macro %d...", mid)
            t0 = time.time()
            res = client.generate_json(MACRO_SYSTEM_PROMPT, prompt)
            elapsed = time.time() - t0

            res["short_title"] = clean_title(res.get("short_title", str(mr.get("macro_title", "")).split(",")[0]), max_words=3)
            res["subtitle"] = clean_title(res.get("subtitle", str(mr.get("macro_title", ""))), max_words=6)
            cache["macros"][mid_str] = {
                "macro_id": mid,
                "short_title": res["short_title"],
                "subtitle": res["subtitle"],
                "category_type": res.get("category_type", "thematic_motif"),
                "rationale": res.get("rationale", "").strip(),
            }
            save_cache(cache)
            logger.info("Macro %d synthesized in %.1fs -> '%s' | Subtitle: '%s'", mid, elapsed, res["short_title"], res["subtitle"])

    # Export consolidated summary CSV
    export_titles_csv(cache)
    return cache


def export_titles_csv(cache: Dict[str, Any]) -> None:
    rows = []
    # Facets
    for fid_str, d in sorted(cache.get("facets", {}).items(), key=lambda x: int(x[0])):
        rows.append({
            "tier": "Facet",
            "id": fid_str,
            "short_title": d.get("short_title", ""),
            "subtitle": d.get("subtitle", ""),
            "category_type": d.get("category_type", ""),
            "rationale": d.get("rationale", ""),
        })
    # Submacros
    for sid, d in sorted(cache.get("submacros", {}).items(), key=lambda x: x[0]):
        rows.append({
            "tier": "SubMacro",
            "id": sid,
            "short_title": d.get("short_title", ""),
            "subtitle": d.get("subtitle", ""),
            "category_type": d.get("category_type", ""),
            "rationale": d.get("rationale", ""),
        })
    # Macros
    for mid_str, d in sorted(cache.get("macros", {}).items(), key=lambda x: int(x[0])):
        rows.append({
            "tier": "Macro",
            "id": mid_str,
            "short_title": d.get("short_title", ""),
            "subtitle": d.get("subtitle", ""),
            "category_type": d.get("category_type", ""),
            "rationale": d.get("rationale", ""),
        })

    if rows:
        df_out = pd.DataFrame(rows)
        df_out.to_csv(OUTPUT_TITLES_CSV, index=False)
        logger.info("Exported synthesized titles summary to %s (%d rows)", OUTPUT_TITLES_CSV, len(df_out))


# =========================================================================
# APPLY TO CATALOGS & RE-RENDER VISUALIZATIONS
# =========================================================================

def apply_synthesized_titles() -> None:
    logger.info("=== Applying Synthesized Titles to Catalogs and Re-Rendering HTML ===")
    cache = load_cache()
    if not cache["facets"] or not cache["submacros"] or not cache["macros"]:
        logger.error("Cache is incomplete. Cannot apply titles.")
        return

    # 0. Global Disambiguation & Subtitle Cleaning
    if "4" in cache["facets"]:
        cache["facets"]["4"]["short_title"] = "Folk Dialect"
        cache["facets"]["4"]["subtitle"] = "African-American Folk Verse & Vernacular Balladry"
    if "31" in cache["facets"]:
        cache["facets"]["31"]["short_title"] = "Whitmanesque Comradeship"
        cache["facets"]["31"]["subtitle"] = "Democratic Soul & Comradeship In Fate"
    if "2" in cache["facets"]:
        cache["facets"]["2"]["subtitle"] = "Pastoral Reflections On Seasonal Cycles"

    for tier in ["facets", "submacros", "macros"]:
        for k, v in cache[tier].items():
            v["short_title"] = clean_title(v["short_title"], max_words=3)
            v["subtitle"] = clean_subtitle(v["subtitle"], max_words=7)

    save_cache(cache)
    export_titles_csv(cache)

    # 1. Update Detailed Facet Catalog
    facet_df = pd.read_csv(CATALOG_FACET)
    facet_df["short_title"] = [cache["facets"].get(str(fid), {}).get("short_title", f"Facet {fid}") for fid in facet_df["facet_id"]]
    facet_df["subtitle"] = [cache["facets"].get(str(fid), {}).get("subtitle", "") for fid in facet_df["facet_id"]]
    facet_df["category_type"] = [cache["facets"].get(str(fid), {}).get("category_type", "thematic_motif") for fid in facet_df["facet_id"]]
    facet_df["rationale"] = [cache["facets"].get(str(fid), {}).get("rationale", "") for fid in facet_df["facet_id"]]
    facet_df.to_csv(CATALOG_FACET, index=False)
    logger.info("Updated %s with short_title, subtitle, category_type, rationale.", CATALOG_FACET)

    # 2. Update Sub-Macro Catalog
    submacro_df = pd.read_csv(CATALOG_SUBMACRO)
    submacro_df["submacro_short_title"] = [cache["submacros"].get(str(sid), {}).get("short_title", str(t).split(",")[0]) for sid, t in zip(submacro_df["submacro_id"], submacro_df["submacro_title"])]
    submacro_df["submacro_subtitle"] = [cache["submacros"].get(str(sid), {}).get("subtitle", str(t)) for sid, t in zip(submacro_df["submacro_id"], submacro_df["submacro_title"])]
    submacro_df["category_type"] = [cache["submacros"].get(str(sid), {}).get("category_type", "thematic_motif") for sid in submacro_df["submacro_id"]]
    submacro_df["rationale"] = [cache["submacros"].get(str(sid), {}).get("rationale", "") for sid in submacro_df["submacro_id"]]
    submacro_df.to_csv(CATALOG_SUBMACRO, index=False)
    logger.info("Updated %s with submacro_short_title, submacro_subtitle, category_type, rationale.", CATALOG_SUBMACRO)

    # 3. Update Macro Catalog
    macro_df = pd.read_csv(CATALOG_MACRO)
    macro_df["macro_short_title"] = [cache["macros"].get(str(mid), {}).get("short_title", str(t).split(",")[0]) for mid, t in zip(macro_df["macro_id"], macro_df["macro_title"])]
    macro_df["macro_subtitle"] = [cache["macros"].get(str(mid), {}).get("subtitle", str(t)) for mid, t in zip(macro_df["macro_id"], macro_df["macro_title"])]
    macro_df["category_type"] = [cache["macros"].get(str(mid), {}).get("category_type", "thematic_motif") for mid in macro_df["macro_id"]]
    macro_df["rationale"] = [cache["macros"].get(str(mid), {}).get("rationale", "") for mid in macro_df["macro_id"]]
    macro_df.to_csv(CATALOG_MACRO, index=False)
    logger.info("Updated %s with macro_short_title, macro_subtitle, category_type, rationale.", CATALOG_MACRO)

    # 4. Update Parquet with Short Titles & Subtitles
    assign_df = pd.read_parquet(ASSIGN_PARQUET)
    f_short_map = {int(k): v["short_title"] for k, v in cache["facets"].items()}
    f_sub_map = {int(k): v["subtitle"] for k, v in cache["facets"].items()}
    m_short_map = {int(k): v["short_title"] for k, v in cache["macros"].items()}
    m_sub_map = {int(k): v["subtitle"] for k, v in cache["macros"].items()}

    assign_df["primary_facet_short_title"] = [f_short_map.get(int(fid), f"Facet {fid}") for fid in assign_df["primary_facet_id"]]
    assign_df["primary_facet_subtitle"] = [f_sub_map.get(int(fid), "") for fid in assign_df["primary_facet_id"]]
    assign_df["primary_macro_short_title"] = [m_short_map.get(int(mid), f"Macro {mid}") for mid in assign_df["primary_macro_id"]]
    assign_df["primary_macro_subtitle"] = [m_sub_map.get(int(mid), "") for mid in assign_df["primary_macro_id"]]
    assign_df.to_parquet(ASSIGN_PARQUET, index=False)
    logger.info("Updated %s with primary_facet_short_title, primary_facet_subtitle, primary_macro_short_title, primary_macro_subtitle.", ASSIGN_PARQUET)

    # 5. Re-render Visualizations
    import subprocess
    logger.info("Re-rendering poetry_topic_hierarchy.html via scripts/35_generate_hierarchy_html.py...")
    subprocess.run([sys.executable, str(ROOT / "scripts/35_generate_hierarchy_html.py")], check=True)
    logger.info("Re-rendering poetry_topics_over_time.html via scripts/36_generate_temporal_html.py...")
    subprocess.run([sys.executable, str(ROOT / "scripts/36_generate_temporal_html.py")], check=True)
    logger.info("Re-rendering poetry_two_tier_topic_hierarchy.svg via scripts/31_generate_topic_hierarchy_svg.py...")
    subprocess.run([sys.executable, str(ROOT / "scripts/31_generate_topic_hierarchy_svg.py")], check=True)
    logger.info("All catalogs and interactive applications successfully refreshed.")


def main():
    parser = argparse.ArgumentParser(description="Synthesize scholarly titles for the English Poetry Topic Hierarchy.")
    parser.add_argument("--level", choices=["all", "facets", "submacros", "macros"], default="all", help="Hierarchy level to synthesize.")
    parser.add_argument("--force", action="store_true", help="Re-generate items even if present in cache.")
    parser.add_argument("--dry-run", action="store_true", help="Run 2 items per level to test prompt and schema.")
    parser.add_argument("--apply", action="store_true", help="Apply synthesized titles to CSVs, Parquet, and re-render HTML.")
    parser.add_argument("--host", default="http://127.0.0.1:11434", help="Ollama API base URL.")
    parser.add_argument("--model", default="llama3:latest", help="Ollama model name.")
    args = parser.parse_args()

    if not args.apply or args.force or args.dry_run or not OUTPUT_CACHE_JSON.exists():
        run_synthesis(
            level=args.level,
            force=args.force,
            dry_run=args.dry_run,
            host=args.host,
            model=args.model,
        )

    if args.apply:
        apply_synthesized_titles()


if __name__ == "__main__":
    main()
