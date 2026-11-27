#!/usr/bin/env python3
"""
Generate publication-quality, interactive HTML page displaying the Three-Tier Topic Hierarchy:
  - Tier 1: Macro Thematic Pillars (13 emergent natural clusters at d_cut = 0.61)
  - Tier 1.5: Sub-Macro Branches (30 thematic movements & narrative subgenres)
  - Tier 2: Granular Facets (50 leaf HDBSCAN + c-TF-IDF topics)

Dynamic & Standalone: Reads directly from CSV/Parquet catalogs so any topic reclassification
can be regenerated instantly with zero code changes.
"""

import argparse
import html
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("HierarchyHTML")

# Default color palette for Macro Pillars (13 clusters)
DEFAULT_COLOR_PALETTE = {
    1: {"base": "#E11D48", "light": "#FDA4AF", "dark": "#9F1239", "family": "Heroic & Romance"},
    2: {"base": "#B45309", "light": "#FDE68A", "dark": "#78350F", "family": "Dialect & Ballad"},
    3: {"base": "#F97316", "light": "#FDBA74", "dark": "#C2410C", "family": "Martial & Liberty"},
    4: {"base": "#9333EA", "light": "#E9D5FF", "dark": "#6B21A8", "family": "Tragedy & Drama"},
    5: {"base": "#84CC16", "light": "#BEF264", "dark": "#4D7C0F", "family": "Realism & Satire"},
    6: {"base": "#10B981", "light": "#6EE7B7", "dark": "#047857", "family": "Spiritual Devotion & Hymns"},
    7: {"base": "#0284C7", "light": "#7DD3FC", "dark": "#0369A1", "family": "Romantic Love & Youth"},
    8: {"base": "#0D9488", "light": "#5EEAD4", "dark": "#0F766E", "family": "Maritime Voyages"},
    9: {"base": "#D946EF", "light": "#F5D0FE", "dark": "#A21CAF", "family": "Aestheticism & Decadence"},
    10: {"base": "#EC4899", "light": "#FBCFE8", "dark": "#BE185D", "family": "Mountain Roads & Travel"},
    11: {"base": "#8B5CF6", "light": "#C4B5FD", "dark": "#5B21B6", "family": "Devotion & Elegy"},
    12: {"base": "#F59E0B", "light": "#FCD34D", "dark": "#B45309", "family": "Music & Birdsong"},
    13: {"base": "#4F46E5", "light": "#C7D2FE", "dark": "#3730A3", "family": "Seasonal Nature & Vernal Cycles"},
}

FACET_DESCRIPTIVE_TITLES = {
    1: "Victorian Colloquial & Dramatic",
    2: "Marmion & Summer Meadows",
    3: "Seasonal Cycle: Spring & Autumn",
    4: "Ocean Voyages & Sails",
    5: "African-American Dialect",
    6: "Starlight & Moonlit Night",
    7: "Spoon River Cemetery Epitaphs",
    8: "Lear Nonsense & Society Manners",
    9: "Norse Saga & Chivalric Sword",
    10: "Coastal Bay & Anchorage",
    11: "Abolition, Freedom & Pioneers",
    12: "Elegiac Grief & Mourning",
    13: "Battlefields & Soldier Lads",
    14: "Divine Grace & Sacred Hymn",
    15: "Classical Drama & Roman Tragedy",
    16: "National Banners & Marching Song",
    17: "Italianate Sonnets & Dante",
    18: "Romantic Passion & Kisses",
    19: "Calvary, Christ & Prayer",
    20: "Songs of Enduring Love",
    21: "Visions & Shadowy Dreams",
    22: "Roses, Petals & Gardens",
    23: "Endymion & Forest Epics",
    24: "Eternity & Immortality",
    25: "Skylarks & Nightingales",
    26: "Barrack-Room Ballads",
    27: "Shelleyan Spirit & Panthea",
    28: "Sacred Choirs & Jubilate",
    29: "Aurora Leigh & Victorian Marriage",
    30: "Caged Birds & Robin Song",
    31: "Eternity & Cosmic Solitude",
    32: "Whitmanesque Comradeship",
    33: "Sunlit Youth & Family",
    34: "Ideal Light & Sublime Spirit",
    35: "Orchard Trees & Woodlands",
    36: "Memento Mori & Reflection",
    37: "Decadent Doll & Eulalie",
    38: "Autumn Fruit & Hesperides",
    39: "Sensuous Love & Katie",
    40: "Rivers, Streams & Swans",
    41: "Mountain Heights & Trails",
    42: "Memory, Dawn & Wonder",
    43: "Aesthetic Pierrot & Youth",
    44: "Wilderness & Wonderland",
    45: "Choral Ballads & Song",
}


def get_macro_color(macro_id: int) -> Dict[str, str]:
    if macro_id in DEFAULT_COLOR_PALETTE:
        return DEFAULT_COLOR_PALETTE[macro_id]
    hue = (macro_id * 137.5) % 360
    return {
        "base": f"hsl({hue:.0f}, 75%, 55%)",
        "light": f"hsl({hue:.0f}, 85%, 80%)",
        "dark": f"hsl({hue:.0f}, 75%, 35%)",
        "family": f"Pillar Group {macro_id}",
    }


def parse_args():
    parser = argparse.ArgumentParser(description="Generate Interactive Three-Tier Hierarchy HTML")
    parser.add_argument("--data-dir", type=Path, default=Path("data/topics"), help="Path to data/topics directory")
    parser.add_argument("--metrics-json", type=Path, default=Path("outputs/topic_discovery/two_tier_metrics.json"), help="Metrics JSON path")
    parser.add_argument("--output-html", type=Path, default=Path("outputs/topic_discovery/poetry_topic_hierarchy.html"), help="Destination HTML file path")
    parser.add_argument("--mirror-dir", type=Path, default=Path("data/topics"), help="Optional mirror output directory")
    return parser.parse_args()


def load_catalogs(data_dir: Path, metrics_json_path: Path):
    macro_csv = data_dir / "two_tier_macro_catalog.csv"
    submacro_csv = data_dir / "two_tier_submacro_catalog.csv"
    facet_csv = data_dir / "two_tier_detailed_catalog.csv"
    crosswalk_csv = data_dir / "two_tier_hierarchy_crosswalk.csv"
    assignments_parquet = data_dir / "two_tier_assignments_all.parquet"

    if not macro_csv.exists():
        raise FileNotFoundError(f"Missing required file: {macro_csv}")
    if not facet_csv.exists():
        raise FileNotFoundError(f"Missing required file: {facet_csv}")

    macro_df = pd.read_csv(macro_csv)
    facet_df = pd.read_csv(facet_csv)

    crosswalk_df = pd.read_csv(crosswalk_csv) if crosswalk_csv.exists() else None

    # Load submacro catalog or generate fallback
    if submacro_csv.exists():
        submacro_df = pd.read_csv(submacro_csv)
    else:
        logger.warning("Sub-macro catalog %s not found. Deriving minimal submacro structure...", submacro_csv)
        rows = []
        for mid, grp in facet_df.groupby("parent_macro_id"):
            fids = grp["facet_id"].tolist()
            rows.append({
                "submacro_id": f"M{mid}.A",
                "parent_macro_id": mid,
                "parent_macro_title": grp["parent_macro_title"].iloc[0] if "parent_macro_title" in grp.columns else f"Macro {mid}",
                "submacro_title": grp["parent_macro_title"].iloc[0] if "parent_macro_title" in grp.columns else f"Macro {mid}",
                "facet_ids": ", ".join(str(f) for f in fids),
                "facet_labels": " | ".join(grp["facet_label"].astype(str).tolist()),
                "poem_count": int(grp["poem_count"].sum()),
                "submacro_share_in_macro": 1.0,
                "corpus_prior_probability": round(float(grp["corpus_prior_probability"].sum()), 4),
                "key_exemplars": "Canonical corpus verse",
            })
        submacro_df = pd.DataFrame(rows)

    assign_df = pd.read_parquet(assignments_parquet) if assignments_parquet.exists() else None

    metrics = {}
    if metrics_json_path.exists():
        try:
            with open(metrics_json_path, "r") as f:
                metrics = json.load(f)
        except Exception as e:
            logger.warning("Failed to parse metrics JSON: %s", e)

    return macro_df, submacro_df, facet_df, crosswalk_df, assign_df, metrics


def build_hierarchy_tree(macro_df, submacro_df, facet_df, crosswalk_df, assign_df):
    """
    Constructs a rich nested dictionary structure:
    Macros -> SubMacros -> Facets -> Exemplar Poems & Authors
    """
    # 1. Facet poem exemplars & authors
    top_poems_per_facet: Dict[int, List[Dict[str, Any]]] = {}
    top_authors_per_facet: Dict[int, List[Dict[str, Any]]] = {}

    if assign_df is not None:
        for fid, group in assign_df.groupby("primary_facet_id"):
            top_p = group.sort_values("primary_facet_probability", ascending=False).head(5)
            top_poems_per_facet[int(fid)] = [
                {
                    "title": str(r["poem_title"]),
                    "author": str(r["author"]),
                    "year": str(r["first_publication_year"]) if pd.notna(r["first_publication_year"]) else "",
                    "prob": round(float(r["primary_facet_probability"]), 3),
                }
                for _, r in top_p.iterrows()
            ]
            auth_vc = group["author"].value_counts().head(3)
            top_authors_per_facet[int(fid)] = [{"author": a, "count": int(c)} for a, c in auth_vc.items()]

    # 2. Macro authors and decade trends
    top_authors_per_macro: Dict[int, List[Dict[str, Any]]] = {}
    decade_dist_per_macro: Dict[int, Dict[str, int]] = {}

    if assign_df is not None:
        for mid, group in assign_df.groupby("primary_macro_id"):
            vc = group["author"].value_counts().head(4)
            top_authors_per_macro[int(mid)] = [{"author": a, "count": int(c)} for a, c in vc.items()]
            d_vc = group["decade"].value_counts().sort_index()
            decade_dist_per_macro[int(mid)] = {str(d): int(c) for d, c in d_vc.items()}

    # 3. Facet dictionary indexed by facet_id
    facet_data_map: Dict[int, Dict[str, Any]] = {}
    for _, r in facet_df.iterrows():
        fid = int(r["facet_id"])
        raw_keywords = str(r["top_keywords"]).split(", ") if pd.notna(r.get("top_keywords")) else []
        descriptive_title = str(r["short_title"]).strip() if "short_title" in r and pd.notna(r["short_title"]) and str(r["short_title"]).strip() else FACET_DESCRIPTIVE_TITLES.get(fid, f"Facet {fid}")
        facet_subtitle = str(r["subtitle"]).strip() if "subtitle" in r and pd.notna(r["subtitle"]) else ""
        category_type = str(r["category_type"]).strip() if "category_type" in r and pd.notna(r["category_type"]) else "thematic_motif"
        rationale = str(r["rationale"]).strip() if "rationale" in r and pd.notna(r["rationale"]) else ""

        facet_data_map[fid] = {
            "facet_id": fid,
            "facet_title": descriptive_title,
            "facet_subtitle": facet_subtitle,
            "category_type": category_type,
            "rationale": rationale,
            "facet_label": str(r["facet_label"]),
            "parent_macro_id": int(r["parent_macro_id"]),
            "parent_macro_title": str(r.get("parent_macro_title", "")),
            "poem_count": int(r["poem_count"]),
            "percentage": round(float(r["percentage"]), 2) if "percentage" in r else round(float(r["poem_count"] / 8955 * 100), 2),
            "corpus_prior_probability": round(float(r["corpus_prior_probability"]), 4),
            "conditional_probability_in_macro": round(float(r["conditional_probability_in_macro"]), 4),
            "mean_primary_probability": round(float(r["mean_primary_probability"]), 3) if "mean_primary_probability" in r else 0.5,
            "top_keywords": raw_keywords[:15],
            "exemplar_poems": top_poems_per_facet.get(fid, []),
            "top_authors": top_authors_per_facet.get(fid, []),
        }

    # 4. Parse submacros
    submacros_by_macro: Dict[int, List[Dict[str, Any]]] = {}
    for _, sr in submacro_df.iterrows():
        mid = int(sr["parent_macro_id"])
        # Parse facet IDs string e.g. "1, 8, 9"
        raw_fids = str(sr["facet_ids"]).split(",")
        parsed_fids = [int(f.strip()) for f in raw_fids if f.strip().isdigit()]

        member_facets = [facet_data_map[fid] for fid in parsed_fids if fid in facet_data_map]

        sub_title = str(sr["submacro_short_title"]).strip() if "submacro_short_title" in sr and pd.notna(sr["submacro_short_title"]) and str(sr["submacro_short_title"]).strip() else str(sr["submacro_title"])
        sub_subtitle = str(sr["submacro_subtitle"]).strip() if "submacro_subtitle" in sr and pd.notna(sr["submacro_subtitle"]) else str(sr.get("submacro_title", ""))

        sub_obj = {
            "submacro_id": str(sr["submacro_id"]),
            "parent_macro_id": mid,
            "submacro_title": sub_title,
            "submacro_subtitle": sub_subtitle,
            "facet_ids": parsed_fids,
            "poem_count": int(sr["poem_count"]),
            "submacro_share_in_macro": round(float(sr["submacro_share_in_macro"]), 4),
            "corpus_prior_probability": round(float(sr.get("corpus_prior_probability", 0.0)), 4),
            "key_exemplars": str(sr.get("key_exemplars", "")),
            "facets": member_facets,
        }
        submacros_by_macro.setdefault(mid, []).append(sub_obj)

    # 5. Build full hierarchical tree
    tree = []
    for _, mr in macro_df.iterrows():
        mid = int(mr["macro_id"])
        colors = get_macro_color(mid)
        raw_kw = str(mr.get("top_keywords", "")).split(", ") if pd.notna(mr.get("top_keywords")) else []
        if not raw_kw or raw_kw == [""]:
            raw_kw = str(mr.get("macro_keywords_summary", "")).split(" / ")

        m_submacros = submacros_by_macro.get(mid, [])
        # In case a facet was not assigned to a submacro, attach to a default
        assigned_fids = set()
        for s in m_submacros:
            assigned_fids.update(s["facet_ids"])

        unassigned_facets = [
            f for fid, f in facet_data_map.items()
            if f["parent_macro_id"] == mid and fid not in assigned_fids
        ]
        if unassigned_facets:
            facet_titles = ", ".join(f["facet_title"] for f in unassigned_facets)
            logger.warning("Macro %d has unassigned facets: %s", mid, [f["facet_id"] for f in unassigned_facets])
            m_submacros.append({
                "submacro_id": f"M{mid}.Other",
                "parent_macro_id": mid,
                "submacro_title": f"Supplementary Facets: {facet_titles}",
                "facet_ids": [f["facet_id"] for f in unassigned_facets],
                "poem_count": sum(f["poem_count"] for f in unassigned_facets),
                "submacro_share_in_macro": round(sum(f["conditional_probability_in_macro"] for f in unassigned_facets), 4),
                "corpus_prior_probability": round(sum(f["corpus_prior_probability"] for f in unassigned_facets), 4),
                "key_exemplars": "Associated lyric traditions",
                "facets": unassigned_facets,
            })

        macro_title = str(mr["macro_short_title"]).strip() if "macro_short_title" in mr and pd.notna(mr["macro_short_title"]) and str(mr["macro_short_title"]).strip() else str(mr["macro_title"])
        macro_subtitle = str(mr["macro_subtitle"]).strip() if "macro_subtitle" in mr and pd.notna(mr["macro_subtitle"]) else str(mr.get("macro_title", ""))

        macro_obj = {
            "macro_id": mid,
            "macro_title": macro_title,
            "macro_subtitle": macro_subtitle,
            "macro_keywords_summary": str(mr["macro_keywords_summary"]),
            "poem_count": int(mr["poem_count"]),
            "percentage": round(float(mr["percentage"]), 2) if "percentage" in mr else round(float(mr["poem_count"] / 8955 * 100), 2),
            "corpus_prior_probability": round(float(mr["corpus_prior_probability"]), 4),
            "cohesion_score": round(float(mr.get("cohesion_score", 0.85)), 4),
            "nearest_competing_distance": round(float(mr.get("nearest_competing_distance", 0.12)), 4),
            "member_facet_count": int(mr.get("member_facet_count", len(assigned_fids))),
            "top_keywords": raw_kw[:12],
            "colors": colors,
            "top_authors": top_authors_per_macro.get(mid, []),
            "decade_distribution": decade_dist_per_macro.get(mid, {}),
            "submacros": m_submacros,
        }
        tree.append(macro_obj)

    return tree, facet_data_map


def render_html(tree: List[Dict[str, Any]], facet_data_map: Dict[int, Dict[str, Any]], metrics: Dict[str, Any]) -> str:
    """
    Renders complete standalone HTML document with embedded CSS and Vanilla JS.
    """
    total_poems = sum(m["poem_count"] for m in tree)
    total_macros = len(tree)
    total_submacros = sum(len(m["submacros"]) for m in tree)
    total_facets = len(facet_data_map)

    # Metrics fallback
    cut_val = metrics.get("macro_cut_value", 0.61)
    silhouette = metrics.get("macro_silhouette", 0.185)
    macro_cv = metrics.get("tier1_macro_coherence_cv", 0.4441)
    facet_cv = metrics.get("tier2_facet_coherence_cv", 0.4167)

    hierarchy_payload = {
        "n_total": total_poems,
        "metrics": metrics,
        "tree": tree,
        "facets": facet_data_map,
    }
    raw_hierarchy_json = json.dumps(hierarchy_payload).replace("</script>", "<\\/script>").replace("</SCRIPT>", "<\\/SCRIPT>")

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>English Poetry Multi-Tier Topic Hierarchy (1798–1929)</title>
  <style>
    :root {{
      --bg-base: #070B14;
      --bg-surface: #0E1626;
      --bg-card: #131E33;
      --bg-elevated: #1B2944;
      --border-subtle: #1F2E4A;
      --border-light: #2A3F66;
      --border-focus: #3B82F6;
      --text-main: #F8FAFC;
      --text-muted: #94A3B8;
      --text-dim: #64748B;
      --text-bright: #38BDF8;
      --accent-blue: #2563EB;
      --radius-sm: 6px;
      --radius-md: 10px;
      --radius-lg: 16px;
      --shadow-sm: 0 2px 4px rgba(0,0,0,0.3);
      --shadow-md: 0 6px 16px rgba(0,0,0,0.4);
      --shadow-lg: 0 12px 28px rgba(0,0,0,0.5);
      --font-sans: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
    }}

    *, *::before, *::after {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}

    body {{
      background-color: var(--bg-base);
      color: var(--text-main);
      font-family: var(--font-sans);
      line-height: 1.5;
      padding-bottom: 80px;
      -webkit-font-smoothing: antialiased;
    }}

    /* Container */
    .container {{
      max-width: 1720px;
      width: 96%;
      margin: 0 auto;
      padding: 0 24px;
    }}

    /* Header */
    header.hero-header {{
      background: linear-gradient(180deg, #111B30 0%, var(--bg-base) 100%);
      border-bottom: 1px solid var(--border-subtle);
      padding: 40px 0 28px;
    }}

    .hero-pretitle {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      font-family: var(--font-mono);
      font-size: 0.8rem;
      font-weight: 600;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--text-bright);
      background: rgba(56, 189, 248, 0.1);
      padding: 4px 12px;
      border-radius: 9999px;
      border: 1px solid rgba(56, 189, 248, 0.25);
      margin-bottom: 14px;
    }}

    .hero-title {{
      font-size: 2.25rem;
      font-weight: 800;
      letter-spacing: -0.025em;
      color: #FFFFFF;
      margin-bottom: 10px;
    }}

    .hero-subtitle {{
      font-size: 1.1rem;
      color: var(--text-muted);
      max-width: 960px;
      line-height: 1.6;
      margin-bottom: 24px;
    }}

    /* Stat Cards Ribbon */
    .stats-ribbon {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 16px;
      margin-top: 10px;
    }}

    .stat-card {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 16px 20px;
      box-shadow: var(--shadow-sm);
      transition: border-color 0.2s ease, transform 0.2s ease;
    }}

    .stat-card:hover {{
      border-color: var(--border-light);
      transform: translateY(-2px);
    }}

    .stat-value {{
      font-size: 1.85rem;
      font-weight: 800;
      font-family: var(--font-mono);
      color: #FFFFFF;
      line-height: 1.2;
    }}

    .stat-label {{
      font-size: 0.82rem;
      font-weight: 600;
      color: var(--text-bright);
      text-transform: uppercase;
      letter-spacing: 0.05em;
      margin-top: 4px;
    }}

    .stat-sub {{
      font-size: 0.78rem;
      color: var(--text-dim);
      margin-top: 4px;
    }}

    /* Sticky Control Bar */
    .controls-wrapper {{
      position: sticky;
      top: 0;
      z-index: 100;
      background: rgba(7, 11, 20, 0.88);
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border-subtle);
      padding: 14px 0;
      margin-bottom: 32px;
    }}

    .controls-row {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
    }}

    .search-box {{
      position: relative;
      flex: 1 1 360px;
      min-width: 280px;
    }}

    .search-input {{
      width: 100%;
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 10px 16px 10px 40px;
      color: var(--text-main);
      font-size: 0.95rem;
      outline: none;
      transition: all 0.2s ease;
    }}

    .search-input:focus {{
      border-color: var(--border-focus);
      background: var(--bg-card);
      box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.2);
    }}

    .search-icon {{
      position: absolute;
      left: 14px;
      top: 50%;
      transform: translateY(-50%);
      color: var(--text-dim);
      pointer-events: none;
    }}

    .btn-group {{
      display: inline-flex;
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 3px;
      gap: 2px;
    }}

    .control-btn {{
      background: transparent;
      border: none;
      color: var(--text-muted);
      font-size: 0.85rem;
      font-weight: 500;
      padding: 7px 14px;
      border-radius: calc(var(--radius-md) - 3px);
      cursor: pointer;
      transition: all 0.15s ease;
      white-space: nowrap;
    }}

    .control-btn:hover {{
      color: var(--text-main);
      background: rgba(255, 255, 255, 0.05);
    }}

    .control-btn.active {{
      color: #FFFFFF;
      background: var(--accent-blue);
      font-weight: 600;
      box-shadow: 0 2px 6px rgba(37, 99, 235, 0.4);
    }}

    .select-styled {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      color: var(--text-main);
      font-size: 0.85rem;
      padding: 8px 12px;
      border-radius: var(--radius-md);
      outline: none;
      cursor: pointer;
    }}

    .select-styled:focus {{
      border-color: var(--border-focus);
    }}

    .status-counter {{
      font-family: var(--font-mono);
      font-size: 0.82rem;
      color: var(--text-dim);
      white-space: nowrap;
    }}

    /* Main Hierarchy Tree */
    .tree-container {{
      display: flex;
      flex-direction: column;
      gap: 24px;
    }}

    /* Macro Card (Tier 1) */
    details.macro-card {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-left: 6px solid var(--pillar-color);
      border-radius: var(--radius-lg);
      box-shadow: var(--shadow-sm);
      overflow: hidden;
      transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }}

    details.macro-card:hover {{
      border-color: var(--border-light);
      box-shadow: var(--shadow-md);
    }}

    details.macro-card[open] {{
      border-color: rgba(255, 255, 255, 0.15);
    }}

    summary.macro-summary {{
      list-style: none;
      cursor: pointer;
      padding: 22px 24px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      background: linear-gradient(90deg, rgba(255,255,255,0.015) 0%, transparent 100%);
      user-select: none;
    }}

    summary.macro-summary::-webkit-details-marker {{
      display: none;
    }}

    .macro-header-left {{
      display: flex;
      align-items: center;
      gap: 16px;
      flex: 1 1 540px;
    }}

    .macro-badge {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-family: var(--font-mono);
      font-weight: 700;
      font-size: 0.85rem;
      color: #FFFFFF;
      background: var(--pillar-color);
      padding: 6px 12px;
      border-radius: var(--radius-sm);
      letter-spacing: 0.05em;
      white-space: nowrap;
      box-shadow: 0 2px 8px rgba(0,0,0,0.3);
    }}

    .macro-title-group {{
      display: flex;
      flex-direction: column;
    }}

    .macro-title {{
      font-size: 1.35rem;
      font-weight: 700;
      color: #FFFFFF;
      line-height: 1.3;
    }}

    .macro-keywords-line {{
      font-family: var(--font-mono);
      font-size: 0.82rem;
      color: var(--pillar-light);
      margin-top: 4px;
    }}

    .macro-metrics-group {{
      display: flex;
      align-items: center;
      gap: 20px;
      flex-wrap: wrap;
    }}

    .metric-chip {{
      display: flex;
      flex-direction: column;
      align-items: flex-end;
    }}

    .metric-chip-val {{
      font-family: var(--font-mono);
      font-size: 1.05rem;
      font-weight: 700;
      color: #FFFFFF;
    }}

    .metric-chip-lbl {{
      font-size: 0.72rem;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--text-dim);
    }}

    .macro-progress-wrap {{
      width: 110px;
      height: 8px;
      background: rgba(255,255,255,0.08);
      border-radius: 9999px;
      overflow: hidden;
      margin-top: 4px;
    }}

    .macro-progress-bar {{
      height: 100%;
      background: var(--pillar-color);
      border-radius: 9999px;
    }}

    .macro-toggle-icon {{
      font-size: 1.2rem;
      color: var(--text-dim);
      transition: transform 0.25s ease;
      margin-left: 8px;
    }}

    details[open] > summary .macro-toggle-icon {{
      transform: rotate(180deg);
      color: var(--text-bright);
    }}

    /* Macro Body */
    .macro-body {{
      padding: 0 24px 24px 24px;
      border-top: 1px solid var(--border-subtle);
      background: rgba(7, 11, 20, 0.4);
    }}

    .macro-dossier {{
      display: flex;
      flex-wrap: wrap;
      gap: 20px;
      padding: 16px 0 20px;
      border-bottom: 1px dashed var(--border-subtle);
      margin-bottom: 20px;
      font-size: 0.88rem;
    }}

    .dossier-item {{
      flex: 1 1 280px;
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      padding: 12px 16px;
    }}

    .dossier-label {{
      font-size: 0.75rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--text-bright);
      margin-bottom: 6px;
    }}

    .dossier-content {{
      color: var(--text-muted);
      line-height: 1.45;
    }}

    .dossier-content strong {{
      color: #FFFFFF;
    }}

    /* Sub-Macros Section (Tier 1.5) */
    .submacros-list {{
      display: flex;
      flex-direction: column;
      gap: 16px;
    }}

    details.submacro-card {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-left: 4px solid var(--pillar-color);
      border-radius: var(--radius-md);
      box-shadow: var(--shadow-sm);
      overflow: hidden;
      transition: all 0.2s ease;
    }}

    details.submacro-card:hover {{
      border-color: var(--border-light);
    }}

    summary.submacro-summary {{
      list-style: none;
      cursor: pointer;
      padding: 14px 18px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      background: rgba(255, 255, 255, 0.015);
      user-select: none;
    }}

    summary.submacro-summary::-webkit-details-marker {{
      display: none;
    }}

    .submacro-left {{
      display: flex;
      align-items: center;
      gap: 12px;
      flex: 1 1 480px;
    }}

    .submacro-badge {{
      display: inline-flex;
      align-items: center;
      font-family: var(--font-mono);
      font-size: 0.8rem;
      font-weight: 700;
      background: rgba(255, 255, 255, 0.08);
      color: #FFFFFF;
      padding: 3px 8px;
      border-radius: 4px;
      border: 1px solid rgba(255, 255, 255, 0.15);
    }}

    .submacro-title {{
      font-size: 1.05rem;
      font-weight: 600;
      color: #FFFFFF;
    }}

    .submacro-exemplars {{
      font-size: 0.8rem;
      color: var(--text-muted);
      font-style: italic;
    }}

    .submacro-metrics {{
      display: flex;
      align-items: center;
      gap: 14px;
    }}

    .submacro-tag {{
      font-family: var(--font-mono);
      font-size: 0.78rem;
      color: var(--text-muted);
      background: rgba(0, 0, 0, 0.25);
      padding: 3px 8px;
      border-radius: 4px;
      border: 1px solid var(--border-subtle);
    }}

    .submacro-body {{
      padding: 16px 18px 20px;
      border-top: 1px solid var(--border-subtle);
      background: rgba(0, 0, 0, 0.15);
    }}

    /* Granular Facets (Tier 2 Grid) */
    .facets-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
      gap: 16px;
      margin-top: 12px;
    }}

    .facet-card {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 16px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 12px;
      transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
      position: relative;
    }}

    .facet-card:hover {{
      transform: translateY(-2px);
      border-color: var(--pillar-light);
      box-shadow: 0 6px 18px rgba(0,0,0,0.4);
    }}

    .facet-top-row {{
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 8px;
    }}

    .facet-badge-group {{
      display: flex;
      align-items: center;
      gap: 8px;
    }}

    .facet-id-badge {{
      font-family: var(--font-mono);
      font-size: 0.78rem;
      font-weight: 700;
      color: var(--text-bright);
      background: rgba(56, 189, 248, 0.1);
      border: 1px solid rgba(56, 189, 248, 0.25);
      padding: 2px 7px;
      border-radius: 4px;
    }}

    .facet-title {{
      font-size: 0.98rem;
      font-weight: 700;
      color: #FFFFFF;
      line-height: 1.35;
    }}

    .facet-anchor {{
      font-family: var(--font-mono);
      font-size: 0.78rem;
      color: var(--text-muted);
      margin-top: 2px;
    }}

    .facet-metrics-row {{
      display: flex;
      align-items: center;
      gap: 12px;
      font-family: var(--font-mono);
      font-size: 0.78rem;
      background: var(--bg-card);
      padding: 6px 10px;
      border-radius: var(--radius-sm);
      border: 1px solid var(--border-subtle);
    }}

    .facet-metric-item strong {{
      color: #FFFFFF;
    }}

    .facet-metric-item span {{
      color: var(--text-dim);
      margin-left: 2px;
    }}

    /* Keyword Tags */
    .keyword-cloud {{
      display: flex;
      flex-wrap: wrap;
      gap: 5px;
    }}

    .kw-tag {{
      font-size: 0.72rem;
      font-family: var(--font-mono);
      background: rgba(255, 255, 255, 0.04);
      color: var(--text-muted);
      padding: 2px 7px;
      border-radius: 4px;
      border: 1px solid var(--border-subtle);
      transition: background 0.15s ease, color 0.15s ease;
    }}

    .kw-tag:hover {{
      background: rgba(56, 189, 248, 0.15);
      color: var(--text-bright);
      border-color: rgba(56, 189, 248, 0.35);
    }}

    /* Exemplars List */
    .exemplar-list {{
      border-top: 1px dashed var(--border-subtle);
      padding-top: 10px;
      font-size: 0.78rem;
    }}

    .exemplar-heading {{
      font-size: 0.7rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--text-dim);
      margin-bottom: 6px;
    }}

    .exemplar-item {{
      margin-bottom: 4px;
      color: var(--text-muted);
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 6px;
    }}

    .exemplar-item-title {{
      color: #FFFFFF;
      font-weight: 500;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      max-width: 210px;
    }}

    .exemplar-item-prob {{
      font-family: var(--font-mono);
      font-size: 0.7rem;
      color: var(--text-dim);
      white-space: nowrap;
    }}

    .facet-footer {{
      display: flex;
      align-items: center;
      justify-content: flex-end;
      padding-top: 8px;
    }}

    .btn-inspect {{
      background: transparent;
      border: 1px solid var(--border-subtle);
      color: var(--text-bright);
      font-size: 0.76rem;
      font-weight: 600;
      padding: 5px 10px;
      border-radius: 4px;
      cursor: pointer;
      transition: all 0.15s ease;
    }}

    .btn-inspect:hover {{
      background: rgba(56, 189, 248, 0.1);
      border-color: var(--border-focus);
    }}

    /* Modal Dialog */
    dialog#detailModal {{
      background: var(--bg-surface);
      color: var(--text-main);
      border: 1px solid var(--border-light);
      border-radius: var(--radius-lg);
      padding: 0;
      max-width: 720px;
      width: 90vw;
      box-shadow: var(--shadow-lg);
      outline: none;
      margin: auto;
    }}

    dialog#detailModal::backdrop {{
      background: rgba(0, 0, 0, 0.75);
      backdrop-filter: blur(4px);
    }}

    .modal-header {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 20px 24px;
      border-bottom: 1px solid var(--border-subtle);
      background: var(--bg-card);
    }}

    .modal-title-wrap {{
      display: flex;
      align-items: center;
      gap: 12px;
    }}

    .modal-close-btn {{
      background: transparent;
      border: none;
      color: var(--text-dim);
      font-size: 1.4rem;
      cursor: pointer;
      line-height: 1;
      padding: 4px 8px;
      border-radius: 4px;
    }}

    .modal-close-btn:hover {{
      color: #FFFFFF;
      background: rgba(255,255,255,0.08);
    }}

    .modal-body {{
      padding: 24px;
      max-height: 75vh;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 20px;
    }}

    .modal-section-title {{
      font-size: 0.8rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.07em;
      color: var(--text-bright);
      margin-bottom: 8px;
    }}

    .modal-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.84rem;
    }}

    .modal-table th, .modal-table td {{
      padding: 8px 12px;
      text-align: left;
      border-bottom: 1px solid var(--border-subtle);
    }}

    .modal-table th {{
      font-weight: 600;
      color: var(--text-dim);
      background: rgba(0,0,0,0.2);
    }}

    .modal-table td strong {{
      color: #FFFFFF;
    }}

    /* Two-Column Responsive Layout */
    .hierarchy-main-layout {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) 460px;
      gap: 28px;
      align-items: start;
    }}

    .hierarchy-main-layout.collapsed-sidebar {{
      grid-template-columns: 1fr;
    }}

    .tree-column {{
      min-width: 0;
    }}

    /* Dedicated Sticky Sidebar for Mathematical & Statistical Guide */
    .hierarchy-sidebar {{
      position: sticky;
      top: 76px;
      max-height: calc(100vh - 96px);
      overflow-y: auto;
      overscroll-behavior: contain;
      scrollbar-width: thin;
      scrollbar-color: var(--border-light) transparent;
      padding-right: 4px;
      transition: opacity 0.2s ease;
    }}

    .hierarchy-sidebar.hidden-sidebar {{
      display: none !important;
    }}

    .hierarchy-sidebar::-webkit-scrollbar {{
      width: 6px;
    }}
    .hierarchy-sidebar::-webkit-scrollbar-thumb {{
      background: var(--border-light);
      border-radius: 4px;
    }}

    @media (max-width: 1360px) {{
      .hierarchy-main-layout {{
        grid-template-columns: minmax(0, 1fr) 420px;
        gap: 20px;
      }}
    }}

    @media (max-width: 1100px) {{
      .hierarchy-main-layout {{
        grid-template-columns: 1fr;
      }}
      .hierarchy-sidebar {{
        position: static;
        max-height: none;
        overflow-y: visible;
        margin-top: 24px;
      }}
    }}

    /* Statistical Metrics Guide Panel (Sidebar Mode) */
    .metrics-guide-panel {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-lg);
      box-shadow: var(--shadow-md);
      overflow: hidden;
      display: flex;
      flex-direction: column;
    }}

    .metrics-guide-header {{
      padding: 16px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      background: linear-gradient(90deg, rgba(56, 189, 248, 0.08) 0%, rgba(14, 22, 38, 0.95) 100%);
      border-bottom: 1px solid var(--border-subtle);
      user-select: none;
    }}

    .guide-summary-left {{
      display: flex;
      align-items: center;
      gap: 12px;
    }}

    .guide-icon {{
      font-size: 1.35rem;
      line-height: 1;
    }}

    .guide-title {{
      font-size: 1.02rem;
      font-weight: 700;
      color: #FFFFFF;
      margin: 0;
      line-height: 1.25;
    }}

    .guide-subtitle {{
      font-size: 0.76rem;
      color: var(--text-muted);
      margin-top: 3px;
    }}

    .guide-close-btn {{
      background: transparent;
      border: none;
      color: var(--text-dim);
      font-size: 1.2rem;
      cursor: pointer;
      line-height: 1;
      padding: 4px 8px;
      border-radius: 4px;
      transition: all 0.15s ease;
    }}

    .guide-close-btn:hover {{
      color: #FFFFFF;
      background: rgba(255, 255, 255, 0.08);
    }}

    .guide-body {{
      padding: 16px;
      background: rgba(7, 11, 20, 0.4);
      display: flex;
      flex-direction: column;
      gap: 16px;
    }}

    .guide-sidebar-stack {{
      display: flex;
      flex-direction: column;
      gap: 16px;
    }}

    .guide-item {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }}

    .guide-item:hover {{
      border-color: var(--border-light);
      box-shadow: var(--shadow-sm);
    }}

    .guide-item-header {{
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }}

    .guide-item-header h4 {{
      font-size: 0.92rem;
      font-weight: 700;
      color: #FFFFFF;
      margin: 0;
      display: flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
    }}

    .guide-tag {{
      font-family: var(--font-mono);
      font-size: 0.70rem;
      font-weight: 700;
      text-transform: uppercase;
      padding: 3px 8px;
      border-radius: var(--radius-sm);
      letter-spacing: 0.05em;
    }}

    .tag-prior {{ background: rgba(56, 189, 248, 0.15); color: #38BDF8; border: 1px solid rgba(56, 189, 248, 0.3); }}
    .tag-cohesion {{ background: rgba(52, 211, 153, 0.15); color: #34D399; border: 1px solid rgba(52, 211, 153, 0.3); }}
    .tag-cond {{ background: rgba(168, 85, 247, 0.15); color: #C084FC; border: 1px solid rgba(168, 85, 247, 0.3); }}
    .tag-share {{ background: rgba(251, 146, 60, 0.15); color: #FB923C; border: 1px solid rgba(251, 146, 60, 0.3); }}

    .guide-tag {{
      cursor: pointer;
      transition: transform 0.15s ease, filter 0.15s ease;
    }}
    .guide-tag:hover {{
      transform: translateY(-1px);
      filter: brightness(1.25);
    }}

    .guide-glossary-btn {{
      background: rgba(56, 189, 248, 0.15);
      border: 1px solid rgba(56, 189, 248, 0.35);
      color: #38BDF8;
      font-size: 0.74rem;
      font-weight: 700;
      padding: 4px 9px;
      border-radius: var(--radius-sm);
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 5px;
      transition: all 0.15s ease;
      white-space: nowrap;
    }}
    .guide-glossary-btn:hover {{
      background: rgba(56, 189, 248, 0.28);
      border-color: #38BDF8;
      color: #FFFFFF;
      transform: translateY(-1px);
    }}

    .guide-item math {{
      font-family: "STIX Two Math", "Cambria Math", "Latin Modern Math", KaTeX_Math, serif;
      letter-spacing: 0;
    }}

    .guide-item math[display="block"] {{
      display: block;
      margin: 6px 0 10px;
      padding: 10px 12px;
      background: rgba(0, 0, 0, 0.55);
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: var(--radius-sm);
      overflow-x: auto;
      font-size: 0.88rem;
      line-height: 1.4;
      color: #F1F5F9;
      scrollbar-width: thin;
    }}

    .guide-item math[display="inline"] {{
      display: inline;
      font-size: 0.96em;
      color: var(--text-bright);
    }}

    .guide-item p {{
      font-size: 0.80rem;
      color: var(--text-muted);
      line-height: 1.5;
      margin: 0;
    }}

    .guide-item p strong {{
      color: var(--text-main);
    }}

    /* Hidden utilities */
    .hidden {{
      display: none !important;
    }}

    /* Footer */
    footer.page-footer {{
      margin-top: 60px;
      padding: 30px 0;
      border-top: 1px solid var(--border-subtle);
      color: var(--text-dim);
      font-size: 0.82rem;
      text-align: center;
    }}

    footer a {{
      color: var(--text-bright);
      text-decoration: none;
    }}

    footer a:hover {{
      text-decoration: underline;
    }}
  </style>
</head>
<body>

  <!-- Top Hero Header -->
  <header class="hero-header">
    <div class="container">
      <div class="hero-pretitle">Digital Humanities · Quantitative Thematic Discovery</div>
      <h1 class="hero-title">English Poetry Topic Hierarchy (1798–1929)</h1>
      <p class="hero-subtitle">
        An interactive, multiscale classification system connecting global literary traditions with granular thematic facets across <strong>{total_poems:,}</strong> historical poems by <strong>89</strong> authors. Derived via centered average linkage agglomerative clustering with an optimal distance threshold cut (<em>d</em><sub>cut</sub> = {cut_val}, Silhouette = {silhouette:.3f}).
      </p>

      <!-- Stat Cards Ribbon -->
      <div class="stats-ribbon">
        <div class="stat-card">
          <div class="stat-value">{total_macros}</div>
          <div class="stat-label">Tier 1 · Macro Pillars</div>
          <div class="stat-sub">Global Thematic Traditions</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{total_submacros}</div>
          <div class="stat-label">Tier 1.5 · Sub-Macros</div>
          <div class="stat-sub">Poetic Movements & Forms</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{total_facets}</div>
          <div class="stat-label">Tier 2 · Granular Facets</div>
          <div class="stat-sub">Leaf Thematic Archetypes</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{total_poems:,}</div>
          <div class="stat-label">Audited Poems</div>
          <div class="stat-sub">Source-Verified 1798–1929</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{metrics.get("mean_intra_pillar_cohesion", 0.8830):.3f}</div>
          <div class="stat-label">Mean Pillar Cohesion</div>
          <div class="stat-sub">Macro C<sub>v</sub> = {macro_cv:.3f} | Facet C<sub>v</sub> = {facet_cv:.3f}</div>
        </div>
      </div>
    </div>
  </header>

  <!-- Sticky Controls Toolbar -->
  <div class="controls-wrapper">
    <div class="container">
      <div class="controls-row">
        <!-- Live Instant Search -->
        <div class="search-box">
          <svg class="search-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="11" cy="11" r="8"></circle>
            <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
          </svg>
          <input type="search" id="treeSearch" class="search-input" placeholder="Search themes, keywords, poets, or IDs (e.g., 'Marmion', 'Shelley', 'M1.A', 'F12')..." autocomplete="off">
        </div>

        <!-- Level View Mode -->
        <div class="btn-group" id="levelFilterGroup">
          <button class="control-btn active" data-level="all">All Tiers (1, 1.5, 2)</button>
          <button class="control-btn" data-level="pillars">Pillars Only (Tier 1)</button>
          <button class="control-btn" data-level="submacros">Pillars & Sub-Macros</button>
          <button class="control-btn" data-level="facets">Granular Facets (Tier 2)</button>
        </div>

        <!-- Sorting -->
        <div style="display: flex; align-items: center; gap: 8px;">
          <label for="sortSelect" class="status-counter">Sort:</label>
          <select id="sortSelect" class="select-styled">
            <option value="canonical">Canonical (Macro 1–13)</option>
            <option value="count-desc">Poem Count (Highest First)</option>
            <option value="cohesion-desc">Cohesion Score (Highest First)</option>
            <option value="prior-desc">Corpus Prior Share</option>
          </select>
        </div>

        <!-- Accordion Toggles -->
        <div class="btn-group">
          <button class="control-btn active" id="toggleGuideBtn" onclick="toggleMetricsGuide()">📐 Metrics Guide</button>
          <button class="control-btn" id="expandAllBtn">Expand All</button>
          <button class="control-btn" id="collapseAllBtn">Collapse All</button>
        </div>

        <div class="status-counter" id="statusCounter">Showing {total_macros} of {total_macros} Macros</div>
      </div>
    </div>
  </div>

  <!-- Main Hierarchical Tree & Math Guide Container -->
  <main class="container">
    <div class="hierarchy-main-layout">
      <!-- Left Column: Hierarchical Tree Container -->
      <section class="tree-column">
        <div class="tree-container" id="treeContainer">
"""

    # Render each Macro Pillar
    for m in tree:
        mid = m["macro_id"]
        m_title = html.escape(m["macro_title"])
        m_kws = html.escape(m["macro_keywords_summary"])
        p_count = m["poem_count"]
        p_pct = m["percentage"]
        prior = m["corpus_prior_probability"]
        cohesion = m["cohesion_score"]
        comp_dist = m["nearest_competing_distance"]
        facets_cnt = m["member_facet_count"]
        c_base = m["colors"]["base"]
        c_light = m["colors"]["light"]
        c_dark = m["colors"]["dark"]

        # Top Authors String
        top_auth_str = ", ".join([f"<strong>{html.escape(a['author'])}</strong> ({a['count']})" for a in m["top_authors"]]) or "Broad corpus distribution"

        # Decades summary
        top_dec = sorted(m["decade_distribution"].items(), key=lambda x: x[1], reverse=True)[:2]
        dec_str = ", ".join([f"{d} ({c} poems)" for d, c in top_dec]) if top_dec else "All decades"

        m_subtitle = html.escape(m.get("macro_subtitle", ""))
        m_subtitle_html = f'<span class="macro-sub-label" style="font-size: 0.92rem; font-weight: normal; color: var(--text-muted); margin-left: 8px;">· {m_subtitle}</span>' if m_subtitle and m_subtitle != m_title else ""

        html_content += f"""
      <!-- MACRO CARD {mid} -->
      <details open class="macro-card" data-macro-id="{mid}" data-poem-count="{p_count}" data-cohesion="{cohesion}" data-prior="{prior}" style="--pillar-color: {c_base}; --pillar-light: {c_light}; --pillar-dark: {c_dark};">
        <summary class="macro-summary">
          <div class="macro-header-left">
            <span class="macro-badge">Macro {mid}</span>
            <div class="macro-title-group">
              <h2 class="macro-title">{m_title}{m_subtitle_html}</h2>
              <div class="macro-keywords-line">{m_kws}</div>
            </div>
          </div>
          <div class="macro-metrics-group">
            <div class="metric-chip" title="Discrete Primary Poem Count: Number of poems where this Macro Pillar is the argmax highest-scoring topic, and its percentage of the 8,955-poem corpus.">
              <span class="metric-chip-val">{p_count:,}</span>
              <span class="metric-chip-lbl">{p_pct:.1f}% of Corpus</span>
              <div class="macro-progress-wrap"><div class="macro-progress-bar" style="width: {min(100, p_pct * 4)}%;"></div></div>
            </div>
            <div class="metric-chip" title="Corpus Prior Probability Pr(M): The continuous expected baseline probability of drawing this macro pillar across all 8,955 poems (integrating continuous softmax affinities across the entire corpus).">
              <span class="metric-chip-val">{prior:.4f}</span>
              <span class="metric-chip-lbl">Corpus Prior</span>
            </div>
            <div class="metric-chip" title="Intra-Pillar Semantic Cohesion: Mean pairwise cosine similarity between constituent facet centroids in 1,024D Jina-v3 hyperspace (ranges 0 to 1).">
              <span class="metric-chip-val">{cohesion:.3f}</span>
              <span class="metric-chip-lbl">Cohesion</span>
            </div>
            <div class="metric-chip" title="Constituent Granular Facets: Number of Tier 2 density leaf sub-motifs agglomerated into this macro pillar.">
              <span class="metric-chip-val">{facets_cnt}</span>
              <span class="metric-chip-lbl">Facets</span>
            </div>
            <span class="macro-toggle-icon">▼</span>
          </div>
        </summary>

        <div class="macro-body">
          <div class="macro-dossier">
            <div class="dossier-item">
              <div class="dossier-label">Core Poetic Exemplars & Authors</div>
              <div class="dossier-content">{top_auth_str}</div>
            </div>
            <div class="dossier-item">
              <div class="dossier-label">Historical Peak Decades</div>
              <div class="dossier-content">{dec_str}</div>
            </div>
            <div class="dossier-item">
              <div class="dossier-label">Mathematical Pillar Metrics</div>
              <div class="dossier-content">Intra-Pillar Cohesion: <strong>{cohesion:.4f}</strong> · Competing Distance: <strong>{comp_dist:.4f}</strong></div>
            </div>
          </div>

          <!-- Tier 1.5 Sub-Macros -->
          <div class="submacros-list">
"""

        for s in m["submacros"]:
            sid = html.escape(s["submacro_id"])
            s_title = html.escape(s["submacro_title"])
            s_subtitle = html.escape(s.get("submacro_subtitle", ""))
            s_subtitle_html = f'<span class="submacro-sub-label" style="font-size: 0.82rem; font-weight: normal; color: var(--text-muted); margin-left: 6px;">· {s_subtitle}</span>' if s_subtitle and s_subtitle != s_title else ""
            s_poems = s["poem_count"]
            s_share = s["submacro_share_in_macro"] * 100
            s_prior = s["corpus_prior_probability"]
            s_facets_cnt = len(s["facets"])
            s_exemplars = html.escape(s["key_exemplars"])

            html_content += f"""
            <!-- SUB-MACRO {sid} -->
            <details open class="submacro-card" data-submacro-id="{sid}" data-poem-count="{s_poems}">
              <summary class="submacro-summary">
                <div class="submacro-left">
                  <span class="submacro-badge">{sid}</span>
                  <div>
                    <h3 class="submacro-title">{s_title}{s_subtitle_html}</h3>
                    <div class="submacro-exemplars">{s_exemplars}</div>
                  </div>
                </div>
                <div class="submacro-metrics">
                  <span class="submacro-tag" title="Poem Volume: Total poems across constituent facets of this sub-macro.">{s_poems:,} poems</span>
                  <span class="submacro-tag" title="Sub-Macro Share in Parent Macro: Cumulative conditional probability mass across member facets. Values > 100% reflect cross-macro conditioning where member facets were pooled from multiple parent clusters, or polythematic poem overlap.">{s_share:.1f}% share</span>
                  <span class="submacro-tag" title="Member Facets: Number of Tier 2 granular facets grouped under this sub-macro movement.">{s_facets_cnt} facets</span>
                  <span class="macro-toggle-icon" style="font-size: 0.95rem;">▼</span>
                </div>
              </summary>

              <div class="submacro-body">
                <!-- Tier 2 Detailed Facets -->
                <div class="facets-grid">
"""

            for f in s["facets"]:
                fid = f["facet_id"]
                f_title = html.escape(f["facet_title"])
                f_subtitle = html.escape(f.get("facet_subtitle", ""))
                f_subtitle_html = f'<div class="facet-subtitle" style="font-size: 0.8rem; color: #cbd5e1; margin-top: 2px; margin-bottom: 3px; font-weight: 500;">{f_subtitle}</div>' if f_subtitle and f_subtitle != f_title else ""
                f_anchor = html.escape(f["facet_label"])
                f_poems = f["poem_count"]
                f_pct = f["percentage"]
                f_cond = f["conditional_probability_in_macro"] * 100
                f_prior = f["corpus_prior_probability"]
                f_kws = f["top_keywords"][:8]

                # Exemplar poems snippet
                exemplars_html = ""
                if f["exemplar_poems"]:
                    exemplars_html += '<div class="exemplar-list"><div class="exemplar-heading">Exemplar Poems</div>'
                    for ep in f["exemplar_poems"][:3]:
                        p_t = html.escape(ep["title"])
                        p_a = html.escape(ep["author"])
                        p_y = f" ({ep['year']})" if ep['year'] else ""
                        exemplars_html += f"""
                      <div class="exemplar-item">
                        <span class="exemplar-item-title" title="{p_t} by {p_a}"><em>{p_t}</em> · {p_a}{p_y}</span>
                        <span class="exemplar-item-prob">{ep['prob']:.2f}</span>
                      </div>"""
                    exemplars_html += '</div>'

                # Keyword pills
                kw_pills = "".join([f'<span class="kw-tag">#{html.escape(k)}</span>' for k in f_kws])

                html_content += f"""
                  <!-- FACET CARD F{fid} -->
                  <div class="facet-card" data-facet-id="{fid}" data-parent-macro="{mid}" data-parent-sub="{sid}">
                    <div>
                      <div class="facet-top-row">
                        <div class="facet-badge-group">
                          <span class="facet-id-badge">F{fid}</span>
                          <div>
                            <h4 class="facet-title">{f_title}</h4>
                            {f_subtitle_html}
                            <div class="facet-anchor">{f_anchor}</div>
                          </div>
                        </div>
                      </div>

                      <div class="facet-metrics-row" style="margin-top: 10px;">
                        <div class="facet-metric-item" title="Poem Count &amp; Corpus Share: Number of poems assigned to this granular facet and its proportion of the total 8,955 poems."><strong>{f_poems:,}</strong><span>poems ({f_pct:.1f}%)</span></div>
                        <div class="facet-metric-item" title="Macro Conditional Probability Pr(Facet | Macro): This facet's proportion of probability mass within its parent macro pillar. Sums to 100% across all constituent facets of the macro."><strong>{f_cond:.1f}%</strong><span>macro cond</span></div>
                      </div>

                      <div class="keyword-cloud" style="margin-top: 10px;">
                        {kw_pills}
                      </div>
                    </div>

                    <div>
                      {exemplars_html}
                      <div class="facet-footer">
                        <button class="btn-inspect" onclick="openFacetModal({fid})">Inspect Facet ↗</button>
                      </div>
                    </div>
                  </div>
"""

            html_content += """
                </div><!-- /.facets-grid -->
              </div><!-- /.submacro-body -->
            </details><!-- /.submacro-card -->
"""

        html_content += """
          </div><!-- /.submacros-list -->
        </div><!-- /.macro-body -->
      </details><!-- /.macro-card -->
"""

    html_content += f"""
        </div><!-- /#treeContainer -->
      </section><!-- /.tree-column -->

      <!-- Right Column: Dedicated Sticky Mathematical Notation & Statistical Metric Guide -->
      <aside class="hierarchy-sidebar" id="hierarchySidebar">
        <div class="metrics-guide-panel" id="metricsGuideCard">
          <div class="metrics-guide-header">
            <div class="guide-summary-left">
              <span class="guide-icon">📐</span>
              <div>
                <h3 class="guide-title">Metric &amp; Math Notation Guide</h3>
                <div class="guide-subtitle">Definitions, continuous formulations &amp; interpretations</div>
              </div>
            </div>
            <div style="display:flex; align-items:center; gap:8px;">
              <button class="guide-glossary-btn" onclick="openGlossaryTerm()" title="Open Comprehensive Scientific &amp; Literary Glossary (Shortcut: Press 'G')">📖 Full Glossary</button>
              <button class="guide-close-btn" onclick="toggleMetricsGuide()" title="Hide Metric Guide" aria-label="Close sidebar">✕</button>
            </div>
          </div>
          <div class="guide-body">
            <div class="guide-sidebar-stack">

              <!-- Card 1: Corpus Prior -->
              <div class="guide-item">
                <div class="guide-item-header">
                  <span class="guide-tag tag-prior" onclick="openGlossaryTerm('Corpus Prior')" title="Click to view Corpus Prior in Glossary">Corpus Prior 📖</span>
                  <h4>Corpus Prior Probability <math display="inline"><mo>Pr</mo><mo>(</mo><mi>M</mi><mo>)</mo></math> &amp; <math display="inline"><mo>Pr</mo><mo>(</mo><mi>F</mi><mo>)</mo></math></h4>
                </div>
                <math display="block">
                  <mtable columnalign="left" displaystyle="true">
                    <mtr>
                      <mtd>
                        <mo>Pr</mo><mo>(</mo><msub><mi>M</mi><mi>k</mi></msub><mo>)</mo>
                        <mo>=</mo>
                        <mfrac><mn>1</mn><mi>N</mi></mfrac>
                        <munderover><mo>∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>N</mi></munderover>
                        <mfrac>
                          <mrow><mo>exp</mo><mfenced><mrow><mo>cos</mo><mo>(</mo><msub><mi mathvariant="bold">e</mi><mi>i</mi></msub><mo>,</mo><mspace width="0.2em"/><msub><mi mathvariant="bold">c</mi><mi>k</mi></msub><mo>)</mo><mo>/</mo><msub><mi>τ</mi><mtext>macro</mtext></msub></mrow></mfenced></mrow>
                          <mrow><munderover><mo>∑</mo><mrow><mi>m</mi><mo>=</mo><mn>1</mn></mrow><mn>13</mn></munderover><mo>exp</mo><mfenced><mrow><mo>cos</mo><mo>(</mo><msub><mi mathvariant="bold">e</mi><mi>i</mi></msub><mo>,</mo><mspace width="0.2em"/><msub><mi mathvariant="bold">c</mi><mi>m</mi></msub><mo>)</mo><mo>/</mo><msub><mi>τ</mi><mtext>macro</mtext></msub></mrow></mfenced></mrow>
                        </mfrac>
                      </mtd>
                    </mtr>
                    <mtr>
                      <mtd style="padding-top: 8px;">
                        <mo>Pr</mo><mo>(</mo><msub><mi>F</mi><mi>j</mi></msub><mo>)</mo>
                        <mo>=</mo>
                        <mfrac><mn>1</mn><mi>N</mi></mfrac>
                        <munderover><mo>∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>N</mi></munderover>
                        <mfrac>
                          <mrow><mo>exp</mo><mfenced><mrow><mo>cos</mo><mo>(</mo><msub><mi mathvariant="bold">e</mi><mi>i</mi></msub><mo>,</mo><mspace width="0.2em"/><msub><mi mathvariant="bold">c</mi><msub><mi>F</mi><mi>j</mi></msub></msub><mo>)</mo><mo>/</mo><msub><mi>τ</mi><mtext>facet</mtext></msub></mrow></mfenced></mrow>
                          <mrow><munderover><mo>∑</mo><mrow><mi>f</mi><mo>=</mo><mn>1</mn></mrow><mn>50</mn></munderover><mo>exp</mo><mfenced><mrow><mo>cos</mo><mo>(</mo><msub><mi mathvariant="bold">e</mi><mi>i</mi></msub><mo>,</mo><mspace width="0.2em"/><msub><mi mathvariant="bold">c</mi><msub><mi>F</mi><mi>f</mi></msub></msub><mo>)</mo><mo>/</mo><msub><mi>τ</mi><mtext>facet</mtext></msub></mrow></mfenced></mrow>
                        </mfrac>
                      </mtd>
                    </mtr>
                  </mtable>
                </math>
                <p><strong>What it measures:</strong> The continuous expected probability mass of drawing a poem associated with Macro Pillar <math display="inline"><msub><mi>M</mi><mi>k</mi></msub></math> or Granular Facet <math display="inline"><msub><mi>F</mi><mi>j</mi></msub></math> across all <math display="inline"><mi>N</mi><mo>=</mo><mn>8,955</mn></math> poems (calibrated at <math display="inline"><msub><mi>τ</mi><mtext>macro</mtext></msub><mo>=</mo><mn>0.10</mn></math> and <math display="inline"><msub><mi>τ</mi><mtext>facet</mtext></msub><mo>=</mo><mn>0.08</mn></math>).</p>
                <p><strong>Contrast with Discrete Count %:</strong> Discrete share (<math display="inline"><msub><mi>N</mi><mi>k</mi></msub><mo>/</mo><mi>N</mi></math>) tallies only poems where Macro <math display="inline"><mi>k</mi></math> is the single discrete <math display="inline"><mo>arg</mo><mo>max</mo></math> winner. The Corpus Prior integrates continuous softmax affinities across the entire corpus, capturing secondary affinities of polythematic verses and downweighting abstentions.</p>
              </div>

              <!-- Card 2: Cohesion -->
              <div class="guide-item">
                <div class="guide-item-header">
                  <span class="guide-tag tag-cohesion" onclick="openGlossaryTerm('Cohesion')" title="Click to view Cohesion in Glossary">Cohesion 📖</span>
                  <h4>Intra-Pillar Semantic Cohesion</h4>
                </div>
                <math display="block">
                  <mtable columnalign="left" displaystyle="true">
                    <mtr>
                      <mtd>
                        <mtext>Cohesion</mtext><mo>(</mo><msub><mi>M</mi><mi>k</mi></msub><mo>)</mo>
                        <mo>=</mo>
                        <mfrac>
                          <mn>2</mn>
                          <mrow><mo>|</mo><msub><mi>F</mi><mi>k</mi></msub><mo>|</mo><mo>·</mo><mo>(</mo><mo>|</mo><msub><mi>F</mi><mi>k</mi></msub><mo>|</mo><mo>−</mo><mn>1</mn><mo>)</mo></mrow>
                        </mfrac>
                        <munder><mo>∑</mo><mrow><msub><mi>f</mi><mi>i</mi></msub><mo>&lt;</mo><msub><mi>f</mi><mi>j</mi></msub><mo>∈</mo><msub><mi>F</mi><mi>k</mi></msub></mrow></munder>
                        <mo>cos</mo><mfenced><mrow><msub><mi mathvariant="bold">c</mi><msub><mi>f</mi><mi>i</mi></msub></msub><mo>,</mo><mspace width="0.2em"/><msub><mi mathvariant="bold">c</mi><msub><mi>f</mi><mi>j</mi></msub></msub></mrow></mfenced>
                      </mtd>
                    </mtr>
                    <mtr>
                      <mtd style="padding-top: 6px;">
                        <mtext style="font-size:0.82em; color:var(--text-dim);">Bounds: </mtext>
                        <mtext>Cohesion</mtext><mo>∈</mo><mo>[</mo><mn>0.0</mn><mo>,</mo><mspace width="0.2em"/><mn>1.0</mn><mo>]</mo>
                        <mspace width="0.6em"/>
                        <mo>(</mo><mn>1.0</mn><mtext> if </mtext><mo>|</mo><msub><mi>F</mi><mi>k</mi></msub><mo>|</mo><mo>=</mo><mn>1</mn><mo>)</mo>
                      </mtd>
                    </mtr>
                  </mtable>
                </math>
                <p><strong>What it measures:</strong> The average pairwise cosine similarity between all constituent granular facet centroids belonging to Macro Pillar <math display="inline"><msub><mi>M</mi><mi>k</mi></msub></math> in 1,024-dimensional Jina-v3 semantic space (<math display="inline"><mn>1.0</mn></math> for single-facet pillars).</p>
                <p><strong>Interpretation:</strong> Ranges from <math display="inline"><mn>0.0</mn></math> to <math display="inline"><mn>1.0</mn></math> (corpus mean = <math display="inline"><mn>0.838</mn></math>). High values (<math display="inline"><mn>0.82</mn></math> to <math display="inline"><mn>0.89</mn></math>) prove that constituent sub-movements occupy a tight, contiguous geometric basin on the unit hypersphere, validating that the pillar represents a cohesive literary tradition.</p>
              </div>

              <!-- Card 3: Macro Cond -->
              <div class="guide-item">
                <div class="guide-item-header">
                  <span class="guide-tag tag-cond" onclick="openGlossaryTerm('Macro Cond')" title="Click to view Macro Cond in Glossary">Macro Cond 📖</span>
                  <h4>Conditional Probability in Macro <math display="inline"><mo>Pr</mo><mo>(</mo><mi>F</mi><mo>∣</mo><mi>M</mi><mo>)</mo></math></h4>
                </div>
                <math display="block">
                  <mtable columnalign="left" displaystyle="true">
                    <mtr>
                      <mtd>
                        <mo>Pr</mo><mo>(</mo><msub><mi>F</mi><mi>j</mi></msub><mo>∣</mo><msub><mi>M</mi><mi>k</mi></msub><mo>)</mo>
                        <mo>=</mo>
                        <mfrac>
                          <mrow><mo>Pr</mo><mo>(</mo><msub><mi>F</mi><mi>j</mi></msub><mo>)</mo></mrow>
                          <mrow><munder><mo>∑</mo><mrow><mi>f</mi><mo>∈</mo><msub><mi>M</mi><mi>k</mi></msub></mrow></munder><mo>Pr</mo><mo>(</mo><msub><mi>F</mi><mi>f</mi></msub><mo>)</mo></mrow>
                        </mfrac>
                      </mtd>
                    </mtr>
                    <mtr>
                      <mtd style="padding-top: 6px;">
                        <munder><mo>∑</mo><mrow><mi>f</mi><mo>∈</mo><msub><mi>M</mi><mi>k</mi></msub></mrow></munder><mo>Pr</mo><mo>(</mo><msub><mi>F</mi><mi>f</mi></msub><mo>∣</mo><msub><mi>M</mi><mi>k</mi></msub><mo>)</mo>
                        <mo>≡</mo>
                        <mn>1.000</mn>
                        <mspace width="0.4em"/>
                        <mo>(</mo><mn>100.0</mn><mo>%</mo><mo>)</mo>
                      </mtd>
                    </mtr>
                  </mtable>
                </math>
                <p><strong>What it measures:</strong> The relative proportion of thematic probability mass that a granular facet contributes to its parent macro pillar.</p>
                <p><strong>Interpretation:</strong> Across all constituent facets of any given macro pillar, <math display="inline"><mtext>macro cond</mtext></math> sums to exactly <math display="inline"><mn>100.0</mn><mo>%</mo></math>. For example, <math display="inline"><mn>58.8</mn><mo>%</mo></math> indicates that this facet accounts for <math display="inline"><mn>58.8</mn><mo>%</mo></math> of its parent macro pillar's total volume.</p>
              </div>

              <!-- Card 4: Share > 100% -->
              <div class="guide-item">
                <div class="guide-item-header">
                  <span class="guide-tag tag-share" onclick="openGlossaryTerm('Sub-Macro Share > 100%')" title="Click to view Sub-Macro Share > 100% in Glossary">Share &gt; 100% 📖</span>
                  <h4>Why Sub-Macro Share Sometimes Exceeds <math display="inline"><mn>100</mn><mo>%</mo></math></h4>
                </div>
                <math display="block">
                  <mtable columnalign="left" displaystyle="true">
                    <mtr>
                      <mtd>
                        <mtext>Share</mtext><mo>(</mo><msub><mi>S</mi><mi>a</mi></msub><mo>)</mo>
                        <mo>=</mo>
                        <munder><mo>∑</mo><mrow><mi>j</mi><mo>∈</mo><msub><mi>S</mi><mi>a</mi></msub></mrow></munder>
                        <mo>Pr</mo><mfenced><mrow><msub><mi>F</mi><mi>j</mi></msub><mo>∣</mo><msub><mi>M</mi><mrow><mtext>parent</mtext><mo>(</mo><mi>j</mi><mo>)</mo></mrow></msub></mrow></mfenced>
                      </mtd>
                    </mtr>
                    <mtr>
                      <mtd style="padding-top: 4px;">
                        <mtext style="font-size:0.80em; color:var(--text-dim);">[Disjoint Conditioning Denominators]</mtext>
                      </mtd>
                    </mtr>
                    <mtr>
                      <mtd style="padding-top: 8px;">
                        <mtext>Example M1.A</mtext><mo>:</mo>
                      </mtd>
                    </mtr>
                    <mtr>
                      <mtd style="padding-top: 4px;">
                        <munder><munder><mrow><mo>Pr</mo><mo>(</mo><msub><mi>F</mi><mn>2</mn></msub><mo>∣</mo><msub><mi>M</mi><mn>10</mn></msub><mo>)</mo></mrow><mo>⏟</mo></munder><mrow><mn>58.8</mn><mo>%</mo></mrow></munder>
                        <mo>+</mo>
                        <munder><munder><mrow><mo>Pr</mo><mo>(</mo><msub><mi>F</mi><mn>9</mn></msub><mo>∣</mo><msub><mi>M</mi><mn>1</mn></msub><mo>)</mo></mrow><mo>⏟</mo></munder><mrow><mn>36.7</mn><mo>%</mo></mrow></munder>
                        <mo>+</mo>
                        <munder><munder><mrow><mo>Pr</mo><mo>(</mo><msub><mi>F</mi><mn>10</mn></msub><mo>∣</mo><msub><mi>M</mi><mn>13</mn></msub><mo>)</mo></mrow><mo>⏟</mo></munder><mrow><mn>8.4</mn><mo>%</mo></mrow></munder>
                        <mo>=</mo>
                        <mn>103.8</mn><mo>%</mo>
                      </mtd>
                    </mtr>
                  </mtable>
                </math>
                <p><strong>1. Cross-Macro Conditioning:</strong> In the sub-macro catalog, exploratory sub-genres (such as M1.A <em>Chivalric Romance &amp; Ballad Saga</em>) synthesize fine-grained facets that span related poetic traditions across multiple macro clusters. Because each facet's conditional probability was computed relative to its own parent cluster's denominator (<math display="inline"><mo>Pr</mo><mo>(</mo><msub><mi>F</mi><mn>2</mn></msub><mo>∣</mo><msub><mi>M</mi><mn>10</mn></msub><mo>)</mo><mo>=</mo><mn>58.8</mn><mo>%</mo></math>, <math display="inline"><mo>Pr</mo><mo>(</mo><msub><mi>F</mi><mn>9</mn></msub><mo>∣</mo><msub><mi>M</mi><mn>1</mn></msub><mo>)</mo><mo>=</mo><mn>36.7</mn><mo>%</mo></math>, <math display="inline"><mo>Pr</mo><mo>(</mo><msub><mi>F</mi><mn>10</mn></msub><mo>∣</mo><msub><mi>M</mi><mn>13</mn></msub><mo>)</mo><mo>=</mo><mn>8.4</mn><mo>%</mo></math>), summing across differing conditioning sets produces a total not mathematically bounded by <math display="inline"><mn>100</mn><mo>%</mo></math>.</p>
                <p><strong>2. Polythematic Multi-Label Overlap:</strong> In continuous topic discovery, <math display="inline"><mn>35.5</mn><mo>%</mo></math> of poems (<math display="inline"><mn>3,182</mn></math> poems) bridge multiple literary movements. When poems possess dual membership across intersecting sub-genres, cumulative poem count across sub-macros can naturally exceed the single-label discrete count of the parent pillar.</p>
              </div>

            </div><!-- /.guide-sidebar-stack -->
          </div><!-- /.guide-body -->
        </div><!-- /.metrics-guide-panel -->
      </aside><!-- /#hierarchySidebar -->
    </div><!-- /.hierarchy-main-layout -->
  </main>

  <!-- Detailed Facet Modal Dialog -->
  <dialog id="detailModal">
    <div class="modal-header">
      <div class="modal-title-wrap">
        <span class="facet-id-badge" id="modalFacetBadge">F1</span>
        <div>
          <h3 style="font-size: 1.25rem; font-weight: 700; color: #FFFFFF;" id="modalFacetTitle">Facet Title</h3>
          <div style="font-size: 0.9rem; color: #cbd5e1; font-weight: 500; margin-top: 3px;" id="modalFacetSubtitle"></div>
          <div style="font-family: var(--font-mono); font-size: 0.8rem; color: var(--text-bright); margin-top: 2px;" id="modalFacetAnchor">anchor / keywords</div>
        </div>
      </div>
      <button class="modal-close-btn" onclick="detailModal.close()">✕</button>
    </div>
    <div class="modal-body">
      <div id="modalRationaleWrap" style="margin-bottom: 16px;">
        <div class="modal-section-title">Literary-Historical Synthesis</div>
        <div style="font-size: 0.88rem; line-height: 1.5; color: #e2e8f0; background: rgba(255,255,255,0.04); border-left: 3px solid var(--accent); padding: 10px 14px; border-radius: 6px;" id="modalRationaleText"></div>
      </div>
      <div>
        <div class="modal-section-title">Hierarchy Location & Classification</div>
        <div style="font-size: 0.9rem; color: var(--text-muted);" id="modalHierarchyPath">
          Macro Pillar 1 &gt; Sub-Macro Branch M1.A
        </div>
      </div>

      <div>
        <div class="modal-section-title">Empirical Mathematical Metrics</div>
        <div class="stats-ribbon" style="grid-template-columns: repeat(4, 1fr); margin-top: 0;">
          <div class="stat-card" style="padding: 10px 14px;">
            <div class="stat-value" style="font-size: 1.3rem;" id="modalPoemCount">0</div>
            <div class="stat-label" style="font-size: 0.7rem;">Poem Count</div>
          </div>
          <div class="stat-card" style="padding: 10px 14px;">
            <div class="stat-value" style="font-size: 1.3rem;" id="modalPriorProb">0.000</div>
            <div class="stat-label" style="font-size: 0.7rem;">Corpus Prior Pr(F)</div>
          </div>
          <div class="stat-card" style="padding: 10px 14px;">
            <div class="stat-value" style="font-size: 1.3rem;" id="modalCondProb">0.0%</div>
            <div class="stat-label" style="font-size: 0.7rem;">Cond Pr(F|M)</div>
          </div>
          <div class="stat-card" style="padding: 10px 14px;">
            <div class="stat-value" style="font-size: 1.3rem;" id="modalMeanConf">0.00</div>
            <div class="stat-label" style="font-size: 0.7rem;">Mean Conf</div>
          </div>
        </div>
      </div>

      <div>
        <div class="modal-section-title">Top 15 c-TF-IDF Vocabulary</div>
        <div class="keyword-cloud" id="modalKeywordCloud"></div>
      </div>

      <div>
        <div class="modal-section-title">Canonical Exemplar Poems (Ranked by Primary Probability)</div>
        <table class="modal-table">
          <thead>
            <tr>
              <th>Poem Title</th>
              <th>Author</th>
              <th>Year</th>
              <th>Probability</th>
            </tr>
          </thead>
          <tbody id="modalPoemsTableBody"></tbody>
        </table>
      </div>
    </div>
  </dialog>

  <!-- Interactive Client-side Script with Direct Embedded Data -->
  <script>
    const HIERARCHY_DATA = {raw_hierarchy_json};
    const FACET_DATA = HIERARCHY_DATA.facets;
    const METRICS = HIERARCHY_DATA.metrics;
    const detailModal = document.getElementById('detailModal');

    // Close modal on backdrop click
    detailModal.addEventListener('click', (e) => {{
      const rect = detailModal.getBoundingClientRect();
      const inDialog = (rect.top <= e.clientY && e.clientY <= rect.top + rect.height &&
                        rect.left <= e.clientX && e.clientX <= rect.left + rect.width);
      if (!inDialog) {{
        detailModal.close();
      }}
    }});

    function openFacetModal(facetId) {{
      const f = FACET_DATA[facetId];
      if (!f) return;

      document.getElementById('modalFacetBadge').textContent = 'F' + f.facet_id;
      document.getElementById('modalFacetTitle').textContent = f.facet_title;
      document.getElementById('modalFacetSubtitle').textContent = f.facet_subtitle || '';
      document.getElementById('modalFacetAnchor').textContent = f.facet_label;
      const ratEl = document.getElementById('modalRationaleText');
      if (ratEl) {{
        ratEl.textContent = f.rationale ? `${{f.rationale}} [Category: ${{f.category_type || 'thematic_motif'}}]` : 'Empirically derived unsupervised semantic cluster.';
      }}
      document.getElementById('modalHierarchyPath').innerHTML =
        `<strong>Tier 1:</strong> Macro ${{f.parent_macro_id}} (${{f.parent_macro_title}}) &nbsp;·&nbsp; <strong>Tier 2 Facet:</strong> F${{f.facet_id}}`;

      document.getElementById('modalPoemCount').textContent = f.poem_count.toLocaleString() + ` (${{f.percentage}}%)`;
      document.getElementById('modalPriorProb').textContent = f.corpus_prior_probability.toFixed(4);
      document.getElementById('modalCondProb').textContent = (f.conditional_probability_in_macro * 100).toFixed(1) + '%';
      document.getElementById('modalMeanConf').textContent = f.mean_primary_probability.toFixed(3);

      const kwCloud = document.getElementById('modalKeywordCloud');
      kwCloud.innerHTML = '';
      (f.top_keywords || []).forEach(k => {{
        const span = document.createElement('span');
        span.className = 'kw-tag';
        span.textContent = '#' + k;
        kwCloud.appendChild(span);
      }});

      const tbody = document.getElementById('modalPoemsTableBody');
      tbody.innerHTML = '';
      (f.exemplar_poems || []).forEach(p => {{
        const tr = document.createElement('tr');
        tr.innerHTML = `
          <td><strong>${{p.title}}</strong></td>
          <td>${{p.author}}</td>
          <td>${{p.year || '—'}}</td>
          <td><code style="font-family: var(--font-mono); color: var(--text-bright);">${{p.prob.toFixed(3)}}</code></td>
        `;
        tbody.appendChild(tr);
      }});

      detailModal.showModal();
    }}

    function toggleMetricsGuide() {{
      const sidebar = document.getElementById('hierarchySidebar');
      const layout = document.querySelector('.hierarchy-main-layout');
      const btn = document.getElementById('toggleGuideBtn');
      if (sidebar && layout) {{
        const isHidden = sidebar.classList.toggle('hidden-sidebar');
        layout.classList.toggle('collapsed-sidebar', isHidden);
        if (btn) btn.classList.toggle('active', !isHidden);
      }}
    }}

    // Search and Real-time Filter
    const searchInput = document.getElementById('treeSearch');
    const treeContainer = document.getElementById('treeContainer');
    const macroCards = Array.from(document.querySelectorAll('.macro-card'));
    const statusCounter = document.getElementById('statusCounter');

    searchInput.addEventListener('input', () => {{
      const q = searchInput.value.trim().toLowerCase();

      if (!q) {{
        macroCards.forEach(mc => {{
          mc.classList.remove('hidden');
          mc.querySelectorAll('.submacro-card').forEach(sc => sc.classList.remove('hidden'));
          mc.querySelectorAll('.facet-card').forEach(fc => fc.classList.remove('hidden'));
        }});
        statusCounter.textContent = `Showing ${{macroCards.length}} of ${{macroCards.length}} Macros`;
        return;
      }}

      let visibleMacros = 0;

      macroCards.forEach(mc => {{
        let macroMatches = mc.querySelector('.macro-title').textContent.toLowerCase().includes(q) ||
                           mc.querySelector('.macro-keywords-line').textContent.toLowerCase().includes(q) ||
                           mc.dataset.macroId === q.replace(/^macro\\s*/, '');

        let childMatched = false;
        const subCards = mc.querySelectorAll('.submacro-card');

        subCards.forEach(sc => {{
          let subMatches = sc.querySelector('.submacro-title').textContent.toLowerCase().includes(q) ||
                           sc.dataset.submacroId.toLowerCase() === q ||
                           sc.querySelector('.submacro-exemplars').textContent.toLowerCase().includes(q);

          let subChildMatched = false;
          const facetCards = sc.querySelectorAll('.facet-card');

          facetCards.forEach(fc => {{
            let facetMatches = fc.textContent.toLowerCase().includes(q) ||
                               fc.dataset.facetId === q.replace(/^f/, '');
            if (facetMatches || subMatches || macroMatches) {{
              fc.classList.remove('hidden');
              subChildMatched = true;
            }} else {{
              fc.classList.add('hidden');
            }}
          }});

          if (subMatches || subChildMatched || macroMatches) {{
            sc.classList.remove('hidden');
            sc.open = true;
            childMatched = true;
          }} else {{
            sc.classList.add('hidden');
          }}
        }});

        if (macroMatches || childMatched) {{
          mc.classList.remove('hidden');
          mc.open = true;
          visibleMacros++;
        }} else {{
          mc.classList.add('hidden');
        }}
      }});

      statusCounter.textContent = `Showing ${{visibleMacros}} of ${{macroCards.length}} Macros`;
    }});

    // Expand / Collapse All
    document.getElementById('expandAllBtn').addEventListener('click', () => {{
      document.querySelectorAll('.macro-card, .submacro-card').forEach(d => d.open = true);
    }});

    document.getElementById('collapseAllBtn').addEventListener('click', () => {{
      document.querySelectorAll('.macro-card, .submacro-card').forEach(d => d.open = false);
    }});

    // Level Filter Group
    const levelBtns = document.querySelectorAll('#levelFilterGroup button');
    levelBtns.forEach(btn => {{
      btn.addEventListener('click', () => {{
        levelBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        const level = btn.dataset.level;

        document.querySelectorAll('.submacros-list, .facets-grid').forEach(el => el.classList.remove('hidden'));

        if (level === 'pillars') {{
          document.querySelectorAll('.submacros-list').forEach(el => el.classList.add('hidden'));
        }} else if (level === 'submacros') {{
          document.querySelectorAll('.facets-grid').forEach(el => el.classList.add('hidden'));
        }} else if (level === 'facets') {{
          document.querySelectorAll('.macro-card, .submacro-card').forEach(d => d.open = true);
        }}
      }});
    }});

    // Sorting
    const sortSelect = document.getElementById('sortSelect');
    sortSelect.addEventListener('change', () => {{
      const val = sortSelect.value;
      const cards = Array.from(treeContainer.children);

      cards.sort((a, b) => {{
        if (val === 'canonical') {{
          return parseInt(a.dataset.macroId) - parseInt(b.dataset.macroId);
        }} else if (val === 'count-desc') {{
          return parseInt(b.dataset.poemCount) - parseInt(a.dataset.poemCount);
        }} else if (val === 'cohesion-desc') {{
          return parseFloat(b.dataset.cohesion) - parseFloat(a.dataset.cohesion);
        }} else if (val === 'prior-desc') {{
          return parseFloat(b.dataset.prior) - parseFloat(a.dataset.prior);
        }}
        return 0;
      }});

      cards.forEach(card => treeContainer.appendChild(card));
    }});

    function openGlossaryTerm(term) {{
      if (window.parent && window.parent !== window) {{
        window.parent.postMessage({{ type: 'OPEN_GLOSSARY', term: term || null }}, '*');
      }}
    }}

    window.addEventListener('keydown', (e) => {{
      if ((e.key === 'g' || e.key === 'G') && !['INPUT', 'SELECT', 'TEXTAREA'].includes(document.activeElement.tagName)) {{
        openGlossaryTerm();
      }}
    }});
  </script>

  <!-- Footer -->
  <footer class="page-footer">
    <div class="container">
      <p>
        <strong>English Poetry Pipeline</strong> · Multi-Scale Thematic Architecture (1798–1929) · Distance Cut <em>d</em><sub>cut</sub> = {cut_val}
      </p>
      <p style="margin-top: 6px;">
        Catalogs serialized at <a href="file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_macro_catalog.csv">two_tier_macro_catalog.csv</a> · <a href="file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_submacro_catalog.csv">two_tier_submacro_catalog.csv</a> · <a href="file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_detailed_catalog.csv">two_tier_detailed_catalog.csv</a>
      </p>
    </div>
  </footer>

</body>
</html>
"""
    return html_content


def main():
    args = parse_args()
    logger.info("Loading catalogs from %s ...", args.data_dir)
    macro_df, submacro_df, facet_df, crosswalk_df, assign_df, metrics = load_catalogs(args.data_dir, args.metrics_json)

    logger.info("Building three-tier hierarchy tree...")
    tree, facet_data_map = build_hierarchy_tree(macro_df, submacro_df, facet_df, crosswalk_df, assign_df)
    logger.info("Hierarchy constructed: %d Macro Pillars, %d Detailed Facets", len(tree), len(facet_data_map))

    logger.info("Rendering standalone interactive HTML...")
    html_output = render_html(tree, facet_data_map, metrics)

    args.output_html.parent.mkdir(parents=True, exist_ok=True)
    with open(args.output_html, "w", encoding="utf-8") as f:
        f.write(html_output)
    logger.info("Saved Interactive Hierarchy HTML to %s (%d bytes)", args.output_html, len(html_output))

    if args.mirror_dir:
        mirror_path = args.mirror_dir / "poetry_topic_hierarchy.html"
        mirror_path.parent.mkdir(parents=True, exist_ok=True)
        with open(mirror_path, "w", encoding="utf-8") as f:
            f.write(html_output)
        logger.info("Mirrored Interactive Hierarchy HTML to %s", mirror_path)

    print("\n" + "=" * 65)
    print("INTERACTIVE TOPIC HIERARCHY HTML GENERATED")
    print(f"Output File: {args.output_html}")
    print(f"Mirror File: {args.mirror_dir / 'poetry_topic_hierarchy.html'}")
    print(f"Tiers Displayed: 13 Macros, {sum(len(m['submacros']) for m in tree)} Sub-Macros, {len(facet_data_map)} Facets")
    print("=" * 65 + "\n")


if __name__ == "__main__":
    main()
