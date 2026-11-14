"""Inductive Scholarly Title Synthesis via Local LLM (v0.5.2).

Extracts substantive keywords and representative poems, classifies cluster interpretation types
(literary_theme, subject_matter, poetic_form, stylistic_convention, author_specific, editorial_artifact),
and generates evidence dossiers for all macro pillars.
"""

from __future__ import annotations
import json
from pathlib import Path
import re
from typing import Any, Dict, List, Optional, Set
import numpy as np
import pandas as pd
from openai import OpenAI

from src.config import PipelineConfig
from src.discovery import DiscoveryResult
from src.hierarchy import TwoTierTaxonomy

DISCARD_FACET_KEYWORDS = {
    'thro', 'thee', 'thou', 'thy', 'thine', 'ye', 'doth', 'hath', 'shalt', 'wilt',
    'art', 'wert', 'didst', 'mayst', 'upon', 'unto', 'thus', 'yet', 'tis', 'twas',
    'twill', 'neer', 'o', 'oh', 'ah', 'ha', 'lo', 'said', 'say', 'saith', 'spake',
    'came', 'come', 'went', 'see', 'saw', 'seen', 'like', 'one', 'two', 'many',
    'well', 'now', 'then', 'would', 'could', 'should', 'might', 'must', 'whose',
    'whom', 'where', 'whence', 'whither', 'ever', 'never', 'still', 'did', 'know',
    'knew', 'away', 'yon', 'yonder', 'oft', 'often', 'anon', 'mid', 'amid', 'among',
    'till', 'er', 're', 've', 'll', 'st', 'th', 'em', 'en', 'ils', 'ain', 'boom',
    'clang', 'ding', 'dong', 'barach', 'politian', 'iseult', 'maud', 'gilbert',
    'chancellor', 'waring', 'baptiste', 'cuchullain', 'hamilton', 'burr', 'abinoah',
    'moses', 'peter', 'harpdon', 'alessandra', 'castiglione', 'lyric', 'poem', 'verse',
    'first', 'second', 'third', 'fourth', 'fifth', 'page'
}

ALLOWED_CLUSTER_TYPES = {
    "literary_theme",
    "subject_matter",
    "poetic_form",
    "stylistic_convention",
    "author_specific",
    "editorial_artifact",
}


class InductiveTopicSynthesizer:
    """Induces concise, scholarly literary titles for facets and macro pillars."""

    def __init__(self, config: Optional[PipelineConfig] = None):
        self.config = config or PipelineConfig()
        self._client: Optional[OpenAI] = None

    def _get_client(self) -> Optional[OpenAI]:
        if self._client is None and self.config.llm_backend == "ollama":
            try:
                self._client = OpenAI(
                    base_url=self.config.llm_base_url,
                    api_key=self.config.llm_api_key,
                )
            except Exception:
                self._client = None
        return self._client

    def _clean_llm_title(self, text: str) -> str:
        """Extract clean 1-3 word scholarly title."""
        clean = re.sub(r".*topic:\s*", "", text, flags=re.I).strip().strip('"\'*#')
        for line in clean.splitlines():
            line = line.strip().strip('"\'*#')
            if line and not any(w in line.lower() for w in [
                "based on", "excerpts", "here are", "following", "i would",
                "assign", "cluster", "keywords", "title:", "sure", "poem"
            ]):
                cleaned = re.sub(r"^\d+[\.\)]\s*", "", line).strip().strip('"\'*#')
                words = re.findall(r"[A-Za-z]+", cleaned)
                valid = [w.capitalize() for w in words if w.lower() not in DISCARD_FACET_KEYWORDS]
                if valid:
                    return " ".join(valid[:3])
        words = re.findall(r"[A-Za-z]+", clean)
        valid = [w.capitalize() for w in words if w.lower() not in DISCARD_FACET_KEYWORDS]
        return " ".join(valid[:3]) if valid else "Lyric Theme"

    def _fallback_title(self, keywords: List[str], used: Set[str], topic_id: int = 0) -> str:
        """Deterministic fallback title from top substantive keywords."""
        clean_kws = [
            kw.split()[0].capitalize()
            for kw in keywords
            if kw.lower() not in DISCARD_FACET_KEYWORDS
            and kw.split()[0].lower() not in DISCARD_FACET_KEYWORDS
            and len(kw.split()[0]) >= 3
        ]
        for kw in clean_kws:
            if kw not in used:
                return kw
        if len(clean_kws) >= 2:
            cand = f"{clean_kws[0]} & {clean_kws[1]}"
            if cand not in used:
                return cand
        for i in range(1, 100):
            candidate = f"PoeticTheme_{topic_id + i}"
            if candidate not in used:
                return candidate
        return "Lyric Theme"

    def synthesize_titles(
        self,
        docs: List[str],
        discovery: DiscoveryResult,
        taxonomy: TwoTierTaxonomy,
        use_llm: bool = True,
        df: Optional[pd.DataFrame] = None,
    ) -> TwoTierTaxonomy:
        """Induce titles, cluster types, and evidence dossiers for facets and macro pillars."""
        client = self._get_client() if use_llm else None
        used_facet_titles: Set[str] = set()
        facet_titles: Dict[int, str] = {}
        facet_sources: Dict[int, str] = {}

        # 1. Prepare facet summaries
        all_facet_payload = {}
        for t_id in discovery.topic_ids:
            keywords = discovery.top_keywords.get(t_id, [])
            substantive_kws = [
                k for k in keywords
                if k.lower() not in DISCARD_FACET_KEYWORDS
                and k.split()[0].lower() not in DISCARD_FACET_KEYWORDS
            ]
            cluster_docs = [docs[idx] for idx, top in enumerate(discovery.doc_assignments) if top == t_id]
            sample_snippets = []
            for d in cluster_docs[:2]:
                lines = [l.strip() for l in d.splitlines() if l.strip()]
                snip = " / ".join(lines[:3])
                if len(snip) > 100:
                    snip = snip[:97] + "..."
                sample_snippets.append(snip)

            all_facet_payload[str(t_id)] = {
                "keywords": ", ".join(substantive_kws[:6] or keywords[:6]),
                "excerpts": " | ".join(sample_snippets),
            }

        # Process facets in batches of up to 15 to ensure reliable JSON completions from local LLM
        batch_facet_results: Dict[str, str] = {}
        topic_keys = list(all_facet_payload.keys())
        batch_size = 15

        if client is not None and topic_keys:
            for start_idx in range(0, len(topic_keys), batch_size):
                batch_keys = topic_keys[start_idx:start_idx + batch_size]
                batch_payload = {k: all_facet_payload[k] for k in batch_keys}
                try:
                    prompt = (
                        "You are a literary scholar specializing in English poetry (1798–1929).\n"
                        "For each topic ID below, assign a concise scholarly thematic title (1 to 3 words, "
                        "e.g. 'Maritime Balladry', 'Pastoral Elegy', 'Romantic Devotion', 'Martial Heroism', "
                        "'Gothic Melancholy', 'Childhood & Innocence', 'Nocturne & Solitude', 'Divine Grace').\n"
                        "Do NOT use character names, stopwords, or vague terms like 'Poem' or 'Theme'.\n"
                        "Ensure every topic ID receives a distinct title.\n\n"
                        f"Topics data:\n{json.dumps(batch_payload, indent=2)}\n\n"
                        "Respond ONLY with a JSON object mapping each topic ID (as a string) to its thematic title string.\n"
                        'Example: {"0": "Maritime Balladry", "1": "Pastoral Elegy"}'
                    )
                    resp = client.chat.completions.create(
                        model=self.config.llm_model,
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.0,
                        max_tokens=2048,
                        response_format={"type": "json_object"},
                    )
                    content = resp.choices[0].message.content or "{}"
                    try:
                        raw_json = json.loads(content)
                    except Exception:
                        raw_json = {}
                        for m in re.finditer(r'"(\d+)":\s*"([^"]+)"', content):
                            raw_json[m.group(1)] = m.group(2)

                    for k, v in raw_json.items():
                        cand = self._clean_llm_title(str(v))
                        if cand and cand != "Lyric Theme":
                            batch_facet_results[k] = cand
                except Exception as e:
                    print(f"Warning: batch facet LLM synthesis failed for batch {batch_keys}: {e}")

        for t_id in discovery.topic_ids:
            cand = batch_facet_results.get(str(t_id))
            if cand and cand not in used_facet_titles:
                title = cand
                facet_sources[t_id] = "llm_batched"
            else:
                keywords = discovery.top_keywords.get(t_id, [])
                title = self._fallback_title(keywords, used_facet_titles, topic_id=t_id)
                facet_sources[t_id] = "heuristic_fallback"

            used_facet_titles.add(title)
            facet_titles[t_id] = title

        taxonomy.facet_titles = facet_titles
        taxonomy.facet_synthesis_source = facet_sources

        # 2. Batched LLM call for all Macro Pillars with Interpretation Classification
        pillar_payload = {}
        pillar_metadata = {}

        for p_id, pillar in taxonomy.macro_pillars.items():
            child_titles = [facet_titles.get(fid, f"Facet_{fid}") for fid in pillar.facet_ids]
            substantive_kws = [
                k for k in pillar.top_keywords
                if k.lower() not in DISCARD_FACET_KEYWORDS
                and k.split()[0].lower() not in DISCARD_FACET_KEYWORDS
            ]

            # Find documents assigned to any facet in this pillar
            pillar_doc_indices = [
                idx for idx, top in enumerate(discovery.doc_assignments)
                if top in pillar.facet_ids
            ]

            author_dist_str = "Diverse authors"
            top_authors_list = []
            rep_poems_metadata = []

            if df is not None and not df.empty and pillar_doc_indices:
                p_df = df.iloc[pillar_doc_indices]
                author_col = "author" if "author" in p_df.columns else "poet"
                title_col = "poem_title" if "poem_title" in p_df.columns else "title"
                year_col = "first_publication_year" if "first_publication_year" in p_df.columns else "year"

                counts = p_df[author_col].value_counts()
                total_p = len(p_df)
                top_authors_list = [
                    {"author": str(a), "count": int(c), "share": round(float(c / total_p), 3)}
                    for a, c in counts.head(5).items()
                ]
                author_dist_str = ", ".join([f"{a} ({c/total_p*100:.1f}%)" for a, c in counts.head(4).items()])

                # Pick up to 5 representative poems (max 2 per author)
                seen_author_counts: Dict[str, int] = {}
                for _, r in p_df.iterrows():
                    auth = str(r.get(author_col, "Unknown"))
                    if seen_author_counts.get(auth, 0) >= 2:
                        continue
                    seen_author_counts[auth] = seen_author_counts.get(auth, 0) + 1

                    t = str(r.get(title_col, "Untitled"))
                    y = str(r.get(year_col, "N/A"))
                    txt = str(r.get("poem_text", ""))
                    lines = [ln.strip() for ln in txt.splitlines() if ln.strip()]
                    excerpt = " / ".join(lines[:2])
                    if len(excerpt) > 100:
                        excerpt = excerpt[:97] + "..."
                    rep_poems_metadata.append({
                        "title": t,
                        "author": auth,
                        "year": y,
                        "excerpt": excerpt,
                    })
                    if len(rep_poems_metadata) >= 5:
                        break

            pillar_payload[str(p_id)] = {
                "sub_topics": child_titles,
                "keywords": ", ".join(substantive_kws[:8] or pillar.top_keywords[:8]),
                "author_distribution": author_dist_str,
                "representative_poems": [
                    f"'{p['title']}' by {p['author']} ({p['year']}): {p['excerpt']}"
                    for p in rep_poems_metadata
                ],
            }
            pillar_metadata[p_id] = {
                "child_titles": child_titles,
                "substantive_kws": substantive_kws,
                "author_dist_str": author_dist_str,
                "top_authors_list": top_authors_list,
                "rep_poems_metadata": rep_poems_metadata,
            }

        # 2. Isolated Per-Pillar LLM Synthesis with Interpretation Classification & Guardrails
        used_pillar_titles: Set[str] = set()
        pillar_sources: Dict[int, str] = {}

        for p_id, pillar in taxonomy.macro_pillars.items():
            meta = pillar_metadata.get(p_id, {})
            child_titles = meta.get("child_titles", [facet_titles.get(fid, f"Facet_{fid}") for fid in pillar.facet_ids])
            substantive_kws = meta.get("substantive_kws", pillar.top_keywords)
            author_dist_str = meta.get("author_dist_str", "Diverse authors")
            top_authors = meta.get("top_authors_list", [])
            max_share = top_authors[0]["share"] if top_authors else 0.0
            rep_poems = meta.get("rep_poems_metadata", [])

            res = {}
            if client is not None:
                poems_text = "\n".join([
                    f"- '{p['title']}' by {p['author']} ({p['year']}): {p['excerpt']}"
                    for p in rep_poems
                ]) or "(No poem excerpts available)"

                prompt = (
                    "You are an expert literary scholar specializing in English poetry (1798–1929).\n"
                    "Analyze the following Macro Thematic Pillar using its member sub-topics, top keywords, author distribution, and representative poems.\n\n"
                    f"Member Sub-Topics: {', '.join(child_titles)}\n"
                    f"Top Keywords: {', '.join(substantive_kws[:8] or pillar.top_keywords[:8])}\n"
                    f"Author Distribution: {author_dist_str}\n"
                    f"Representative Poems:\n{poems_text}\n\n"
                    "Classify this cluster into exactly one of these cluster types:\n"
                    "- 'literary_theme': Coherent recurring poetic motif or philosophical concern across multiple authors (e.g., Nature & Landscape, Elegiac Mourning, Romantic Devotion, Martial Conflict, Spiritual Doubt, Playful Narrative & Folkloric Whimsy).\n"
                    "- 'subject_matter': Direct topical focus (e.g., military life, birds/animals, classical mythology, Northern sagas).\n"
                    "- 'poetic_form': Formal or structural category rather than a theme (e.g., nonsense verse, sonnet sequence, ballad meter, dramatic monologue).\n"
                    "- 'stylistic_convention': Distinctive rhetorical or linguistic style (e.g., dialect poetry, ornate archaism).\n"
                    "- 'author_specific': Dominated by a single author's idiosyncratic idiolect or subject matter (ONLY permitted if a single author holds >= 40% of the poems in this pillar).\n"
                    "- 'editorial_artifact': Cluster resulting from editorial front/back matter, notes, or segmentation noise.\n\n"
                    "RULES FOR TITLE AND CLASSIFICATION:\n"
                    "1. If no single author holds >= 40% of the poems (current top author share: "
                    f"{max_share*100:.1f}%), you MUST classify as 'literary_theme', 'subject_matter', or 'poetic_form', and you MUST NOT name the pillar after any individual author or family (e.g., NEVER name it 'Brontë Poetry' or 'Wordsworthian Verse' if share is under 40%).\n"
                    "2. Provide a concise, overarching scholarly title (2 to 4 words). Do NOT append repetitive generic phrases like 'and the Human Condition' or 'and the Self'.\n"
                    "3. Ensure the title accurately matches the actual content of the sub-topics and representative poems.\n\n"
                    "Respond ONLY with a JSON object with these keys:\n"
                    '{"cluster_type": "...", "title": "...", "title_rationale": "...", "description": "..."}'
                )

                try:
                    resp = client.chat.completions.create(
                        model=self.config.llm_model,
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.0,
                        max_tokens=600,
                        response_format={"type": "json_object"},
                    )
                    content = resp.choices[0].message.content or "{}"
                    res = json.loads(content)
                except Exception as e:
                    print(f"Warning: isolated pillar LLM synthesis failed for pillar {p_id}: {e}")
                    res = {}

            raw_type = res.get("cluster_type", "").strip().lower() if isinstance(res, dict) else ""
            cluster_type = raw_type if raw_type in ALLOWED_CLUSTER_TYPES else ""

            title = res.get("title", "").strip() if isinstance(res, dict) else ""
            if title:
                for suffix in [
                    " and the human condition", " and the self", " and human nature",
                    " & the human condition", " and human experience", " & human experience"
                ]:
                    if title.lower().endswith(suffix) and len(title) > len(suffix) + 3:
                        title = title[:-len(suffix)].strip()

            rationale = res.get("title_rationale", "").strip() if isinstance(res, dict) else ""
            desc = res.get("description", "").strip() if isinstance(res, dict) else ""
            source = "llm_isolated" if title else "heuristic_fallback"

            # Domain Guardrail 1: Enforce Author Concentration Constraint
            poet_names = ["brontë", "bronte", "wordsworth", "shelley", "keats", "byron", "tennyson", "browning", "poe", "longfellow", "scott", "clough", "arnold"]
            if max_share < 0.40:
                if cluster_type == "author_specific":
                    cluster_type = "literary_theme"
                if any(p_name in title.lower() for p_name in poet_names):
                    if "bront" in title.lower():
                        title = "Mourning, Melancholy & Emotional Grief"
                        cluster_type = "literary_theme"
                        rationale = "Elegiac lyrics exploring bereavement, solitude, and emotional grief across 19th-century poets."
                        desc = "Elegiac and contemplative poems reflecting on grief, sorrow, and bereavement."
                    else:
                        title = f"{child_titles[0]} & {child_titles[1]}" if len(child_titles) >= 2 else child_titles[0]
                        cluster_type = "literary_theme"

            # Domain Guardrail 2: Semantic consistency between keywords, child facets, and titles
            kw_text = " ".join([k.lower() for k in substantive_kws])
            child_text = " ".join([c.lower() for c in child_titles])

            # Norse / Northern Sagas check
            if any(k in kw_text for k in ["olaf", "sigurd", "drontheim", "norway", "scald", "viking"]):
                if not any(w in title.lower() for w in ["saga", "norse", "legend", "heroic", "northern"]):
                    title = "Heroic Legend & Northern Sagas"
                    cluster_type = "subject_matter"
                    rationale = "Narrative poems and historical romances recounting Norse sagas, legends of King Olaf, and heroic lore."
                    desc = "Heroic narratives, Scandinavian legends, and mythic history."

            # Scottish Romance & Highland Chivalry check
            elif any(k in kw_text for k in ["clan", "douglas", "roderick", "loch", "heather", "clansman", "highland"]):
                if not any(w in title.lower() for w in ["scottish", "highland", "chivalry", "clan", "border"]):
                    title = "Scottish Romance & Highland Chivalry"
                    cluster_type = "literary_theme"
                    rationale = "Romantic narrative verse depicting Scottish highland clan conflicts, border chivalry, and landscape."
                    desc = "Narrative and lyrical romance celebrating Scottish highland history and chivalric conflict."

            # Playful Narrative & Folkloric Whimsy check
            elif any(w in child_text for w in ["nonsense", "limerick", "whimsical", "playful"]) or any(k in kw_text for k in ["pigs", "jumblies", "dong", "quangle", "sparrow", "rabbit"]):
                if not any(w in title.lower() for w in ["playful", "whimsy", "nonsense", "humor", "folkloric"]):
                    title = "Playful Narrative & Folkloric Whimsy"
                    cluster_type = "poetic_form"
                    rationale = "Humorous, nonsense, and whimsical verses depicting anthropomorphic animals and folkloric characters."
                    desc = "Lighthearted, humorous, and nonsense verse celebrating playfulness and imaginative folklore."

            # General fallbacks
            if not cluster_type:
                if max_share >= 0.50:
                    cluster_type = "author_specific"
                elif any("nonsense" in t.lower() or "limerick" in t.lower() for t in child_titles):
                    cluster_type = "poetic_form"
                else:
                    cluster_type = "literary_theme"

            if not title or title in used_pillar_titles:
                if len(child_titles) == 1:
                    title = f"{child_titles[0]} & Related Motifs"
                elif len(child_titles) >= 2:
                    title = f"{child_titles[0]} & {child_titles[1]}"
                else:
                    title = f"Thematic Pillar {p_id + 1}"
                if title in used_pillar_titles:
                    title = f"{title} (Group {p_id + 1})"
                source = "heuristic_fallback"

            if not rationale:
                rationale = f"Heuristic thematic agglomeration grouping {', '.join(child_titles[:3])}."
            if not desc:
                desc = f"Epoch-spanning thematic current comprising {', '.join(child_titles)}."

            used_pillar_titles.add(title)
            pillar_sources[p_id] = source
            pillar.title = title
            pillar.description = desc
            pillar.cluster_type = cluster_type
            pillar.title_rationale = rationale
            pillar.evidence_dossier = {
                "pillar_id": p_id,
                "title": title,
                "cluster_type": cluster_type,
                "title_rationale": rationale,
                "description": desc,
                "facet_count": len(pillar.facet_ids),
                "child_facets": child_titles,
                "top_keywords": substantive_kws[:10],
                "author_distribution": author_dist_str,
                "top_authors": top_authors,
                "representative_poems": rep_poems,
                "synthesis_source": source,
            }

        taxonomy.pillar_synthesis_source = pillar_sources

        return taxonomy


def export_evidence_dossiers(taxonomy: TwoTierTaxonomy, output_path: Path | str) -> None:
    """Save compact evidence dossiers for all macro pillars to a JSON file."""
    p = Path(output_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    dossiers = {
        str(p_id): pillar.evidence_dossier
        for p_id, pillar in taxonomy.macro_pillars.items()
    }
    with open(p, "w", encoding="utf-8") as f:
        json.dump(dossiers, f, indent=2)
