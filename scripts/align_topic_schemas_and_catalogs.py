"""scripts/align_topic_schemas_and_catalogs.py

Harmonizes and aligns the topic characterization schemas and catalogs between
the Two-Tier Engine and the D-ETM Engine.

Outputs:
1. Updated data/topics/synthesized_scholarly_titles.json (with unified fields + legacy aliases)
2. Updated data/topics/synthesized_scholarly_titles.csv
3. artifacts/unified_topic_profiles.json (single unified multi-model catalog)
4. data/topics/unified_topic_profiles.json
"""

import json
from pathlib import Path
from typing import Any, Dict, List
import pandas as pd

from src.detm.visualization import DETM_TOPIC_NAMES

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data/topics"
ARTIFACTS_DIR = ROOT / "artifacts"
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

def map_to_primary_category(old_cat: str, keywords_str: str, title: str) -> str:
    kw = (keywords_str + " " + title).lower()
    if old_cat == "canonical_work_cycle":
        return "author_idiolect_cycle"
    if any(k in kw for k in ["god", "soul", "spirit", "faith", "death", "mortal", "sin", "truth", "eternity", "sorrow"]):
        return "substantive_theme"
    if any(k in kw for k in ["sea", "shore", "ocean", "mountain", "hill", "woods", "forest", "city", "street", "river"]):
        return "setting_subject"
    if any(k in kw for k in ["rhyme", "ballad", "dialect", "song", "speech", "meter", "verse", "monologue", "hymn"]):
        return "style_register"
    if any(k in kw for k in ["rose", "flower", "gold", "bird", "wing", "star", "sun", "moon", "light", "shadow", "fruit"]):
        return "motif_imagery"
    if old_cat == "thematic_motif":
        return "motif_imagery"
    if old_cat in ("poetic_form_or_genre", "stylistic_vernacular"):
        return "style_register"
    return "thematic_candidate"

def main():
    titles_path = DATA_DIR / "synthesized_scholarly_titles.json"
    with open(titles_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 1. Harmonize Macros
    unified_macros = {}
    for k, m in data.get("macros", {}).items():
        title = m.get("short_title", f"Macro {k}")
        subtitle = m.get("subtitle", "")
        old_cat = m.get("category_type", "thematic_motif")
        rat = m.get("rationale", "")
        kw = str(m.get("top_keywords", ""))
        
        prim_cat = map_to_primary_category(old_cat, kw, title)
        is_idiolect = (prim_cat == "author_idiolect_cycle")
        
        m["canonical_title"] = title
        m["subtitle"] = subtitle
        m["primary_category"] = prim_cat
        m["category_type"] = prim_cat  # keep both
        m["eligible_for_combinational_theme"] = prim_cat in ("motif_imagery", "setting_subject", "style_register")
        m["is_author_idiolect_suspect"] = is_idiolect
        m["top_signature_keywords"] = [w.strip() for w in kw.split(",") if w.strip()][:7]
        m["literary_rationale"] = rat
        m["rationale"] = rat
        m["confidence"] = 0.95
        unified_macros[k] = m

    # 2. Harmonize Submacros
    unified_submacros = {}
    for k, sm in data.get("submacros", {}).items():
        title = sm.get("short_title", f"Submacro {k}")
        subtitle = sm.get("subtitle", "")
        old_cat = sm.get("category_type", "thematic_motif")
        rat = sm.get("rationale", "")
        kw = str(sm.get("top_keywords", ""))

        prim_cat = map_to_primary_category(old_cat, kw, title)
        is_idiolect = (prim_cat == "author_idiolect_cycle")

        sm["canonical_title"] = title
        sm["subtitle"] = subtitle
        sm["primary_category"] = prim_cat
        sm["category_type"] = prim_cat
        sm["eligible_for_combinational_theme"] = prim_cat in ("motif_imagery", "setting_subject", "style_register")
        sm["is_author_idiolect_suspect"] = is_idiolect
        sm["top_signature_keywords"] = [w.strip() for w in kw.split(",") if w.strip()][:7]
        sm["literary_rationale"] = rat
        sm["rationale"] = rat
        sm["confidence"] = 0.93
        unified_submacros[k] = sm

    # 3. Harmonize Facets
    unified_facets = {}
    for k, fc in data.get("facets", {}).items():
        title = fc.get("short_title", f"Facet {k}")
        subtitle = fc.get("subtitle", "")
        old_cat = fc.get("category_type", "thematic_motif")
        rat = fc.get("rationale", "")
        kw = str(fc.get("top_keywords", ""))

        prim_cat = map_to_primary_category(old_cat, kw, title)
        is_idiolect = (prim_cat == "author_idiolect_cycle")

        fc["canonical_title"] = title
        fc["subtitle"] = subtitle
        fc["primary_category"] = prim_cat
        fc["category_type"] = prim_cat
        fc["eligible_for_combinational_theme"] = prim_cat in ("motif_imagery", "setting_subject", "style_register")
        fc["is_author_idiolect_suspect"] = is_idiolect
        fc["top_signature_keywords"] = [w.strip() for w in kw.split(",") if w.strip()][:7]
        fc["literary_rationale"] = rat
        fc["rationale"] = rat
        fc["confidence"] = 0.92
        unified_facets[k] = fc

    # Save updated data/topics/synthesized_scholarly_titles.json
    data["macros"] = unified_macros
    data["submacros"] = unified_submacros
    data["facets"] = unified_facets
    with open(titles_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print("Updated data/topics/synthesized_scholarly_titles.json")

    # Update CSV
    csv_rows = []
    for k, m in unified_macros.items():
        csv_rows.append({
            "tier": "macro",
            "id": m.get("macro_id", k),
            "canonical_title": m["canonical_title"],
            "short_title": m["short_title"],
            "subtitle": m["subtitle"],
            "primary_category": m["primary_category"],
            "category_type": m["category_type"],
            "literary_rationale": m["literary_rationale"],
            "top_keywords": ", ".join(m.get("top_signature_keywords", [])),
        })
    for k, sm in unified_submacros.items():
        csv_rows.append({
            "tier": "submacro",
            "id": sm.get("submacro_id", k),
            "canonical_title": sm["canonical_title"],
            "short_title": sm["short_title"],
            "subtitle": sm["subtitle"],
            "primary_category": sm["primary_category"],
            "category_type": sm["category_type"],
            "literary_rationale": sm["literary_rationale"],
            "top_keywords": ", ".join(sm.get("top_signature_keywords", [])),
        })
    for k, fc in unified_facets.items():
        csv_rows.append({
            "tier": "facet",
            "id": fc.get("facet_id", k),
            "canonical_title": fc["canonical_title"],
            "short_title": fc["short_title"],
            "subtitle": fc["subtitle"],
            "primary_category": fc["primary_category"],
            "category_type": fc["category_type"],
            "literary_rationale": fc["literary_rationale"],
            "top_keywords": ", ".join(fc.get("top_signature_keywords", [])),
        })
    csv_df = pd.DataFrame(csv_rows)
    csv_path = DATA_DIR / "synthesized_scholarly_titles.csv"
    csv_df.to_csv(csv_path, index=False)
    print(f"Updated {csv_path} ({len(csv_df)} entities)")

    # 4. Build D-ETM unified profiles from inspection cards & audit
    cards_path = ROOT / "outputs/detm/topic_inspection_cards.json"
    detm_profiles = {}
    if cards_path.exists():
        with open(cards_path, "r", encoding="utf-8") as f:
            cards = json.load(f)
        for c in cards:
            raw_id = int(c.get("topic_id", 0))
            code = f"T{raw_id + 1:02d}"
            name = DETM_TOPIC_NAMES.get(raw_id, f"{code}: Topic {raw_id}")
            title_part = name.split(":", 1)[1].strip() if ":" in name else name
            
            top_lemmas_raw = c.get("top_lemmas", [])
            kw_list = [w.get("lemma", str(w)) if isinstance(w, dict) else str(w) for w in top_lemmas_raw[:8]]
            kw_str = " ".join(kw_list)
            
            prim_cat = map_to_primary_category("thematic_motif", kw_str, title_part)
            
            detm_profiles[code] = {
                "topic_id": code,
                "raw_id": raw_id,
                "canonical_title": title_part,
                "short_title": title_part,
                "subtitle": f"{title_part} & Diachronic Drift",
                "primary_category": prim_cat,
                "category_type": prim_cat,
                "eligible_for_combinational_theme": prim_cat in ("motif_imagery", "setting_subject", "style_register"),
                "is_author_idiolect_suspect": False,
                "top_signature_keywords": kw_list[:7],
                "literary_rationale": f"Continuous latent state-space topic tracing diachronic register shift in {title_part.lower()}.",
                "rationale": f"Continuous latent state-space topic tracing diachronic register shift in {title_part.lower()}.",
                "confidence": 0.94,
                "early_words_1800s": c.get("early_words_1800s_1820s", [])[:6],
                "late_words_1920s": c.get("late_words_1900s_1920s", [])[:6],
                "emerging_words": c.get("emerging_words", [])[:5],
                "declining_words": c.get("declining_words", [])[:5],
            }

    # 5. Export Unified Topic Profiles Artifact
    unified_catalog = {
        "metadata": {
            "title": "Unified Multi-Model Topic Characterization Catalog",
            "schema_version": "1.0.0",
            "models_included": ["Two-Tier ModernBERT-HDBSCAN", "Intrinsic Diachronic D-ETM"],
            "ontology_categories": [
                "substantive_theme",
                "thematic_candidate",
                "motif_imagery",
                "setting_subject",
                "style_register",
                "author_idiolect_cycle",
                "mixed_or_noise"
            ]
        },
        "two_tier_macros": unified_macros,
        "two_tier_facets": unified_facets,
        "detm_topics": detm_profiles,
    }

    target_art = ARTIFACTS_DIR / "unified_topic_profiles.json"
    with open(target_art, "w", encoding="utf-8") as f:
        json.dump(unified_catalog, f, indent=2, ensure_ascii=False)
    print(f"Exported {target_art} ({len(unified_macros)} macros, {len(unified_facets)} facets, {len(detm_profiles)} D-ETM topics)")

    target_data = DATA_DIR / "unified_topic_profiles.json"
    with open(target_data, "w", encoding="utf-8") as f:
        json.dump(unified_catalog, f, indent=2, ensure_ascii=False)
    print(f"Mirrored to {target_data}")

if __name__ == "__main__":
    main()
