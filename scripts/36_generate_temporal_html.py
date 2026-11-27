#!/usr/bin/env python3
"""
Generate publication-quality, interactive HTML page displaying the Temporal Dynamics
of the Two-Tier Topic Hierarchy across 14 chronological decades (1798–1929):
  - Tier 1: Macro Thematic Pillars (13 emergent natural clusters)
  - Tier 1.5: Sub-Macro Branches (30 thematic movements, subgenres, and poetic forms)
  - Tier 2: Granular Facets (45 leaf HDBSCAN + c-TF-IDF topics)

Dynamic & Standalone: Reads directly from CSV and Parquet catalogs.
Features:
  - Streamgraph / Stacked Area SVG Visualization (relative share % and raw count volume)
  - Historical Lift (R_k,d) Heatmap Matrix across 14 decades
  - Trajectory Cards / Small Multiples with interactive sparklines
  - Decade Deep Dive Dossier with era milestones and canonical poem exemplars
  - Instant client-side search, tier toggle, sorting, and decade scrubber
"""

import argparse
import colorsys
import html
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("TemporalHTML")

DECADES = [
    "1790s", "1800s", "1810s", "1820s", "1830s", "1840s",
    "1850s", "1860s", "1870s", "1880s", "1890s", "1900s",
    "1910s", "1920s"
]

ERA_MAP = {
    "1790s": "Early Romanticism",
    "1800s": "High Romanticism",
    "1810s": "Romantic Regency",
    "1820s": "Late Romanticism & Romance Surge",
    "1830s": "Transitional Pre-Victorian",
    "1840s": "Early Victorian Social Realism",
    "1850s": "Mid-Victorian Industrial & Imperial Era",
    "1860s": "American Civil War & Mid-Victorian",
    "1870s": "High Victorian & Pre-Raphaelite",
    "1880s": "Late Victorian Aestheticism",
    "1890s": "Fin-de-Siècle & Decadence",
    "1900s": "Edwardian Transition",
    "1910s": "Early Modernism & World War I",
    "1920s": "High Modernism & Jazz Age",
}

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


def hex_to_rgb(hex_str: str) -> Tuple[float, float, float]:
    hex_str = hex_str.lstrip("#")
    return tuple(int(hex_str[i:i+2], 16) / 255.0 for i in (0, 2, 4))


def rgb_to_hex(rgb: Tuple[float, float, float]) -> str:
    return "#{:02x}{:02x}{:02x}".format(int(rgb[0]*255), int(rgb[1]*255), int(rgb[2]*255))


def adjust_color(base_hex: str, index: int, total: int) -> str:
    if total <= 1:
        return base_hex
    r, g, b = hex_to_rgb(base_hex)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    step = (index - (total - 1) / 2.0)
    new_h = (h + step * 0.032) % 1.0
    new_l = max(0.35, min(0.72, l + step * 0.07))
    new_s = max(0.5, min(0.95, s))
    nr, ng, nb = colorsys.hls_to_rgb(new_h, new_l, new_s)
    return rgb_to_hex((nr, ng, nb))


def parse_args():
    parser = argparse.ArgumentParser(description="Generate Interactive Temporal Dynamics HTML")
    parser.add_argument("--data-dir", type=Path, default=Path("data/topics"), help="Path to data/topics directory")
    parser.add_argument("--output-html", type=Path, default=Path("outputs/topic_discovery/poetry_topics_over_time.html"), help="Destination HTML file path")
    parser.add_argument("--mirror-dir", type=Path, default=Path("data/topics"), help="Optional mirror output directory")
    return parser.parse_args()


def load_datasets(data_dir: Path):
    assignments_path = data_dir / "two_tier_assignments_all.parquet"
    macro_path = data_dir / "two_tier_macro_catalog.csv"
    submacro_path = data_dir / "two_tier_submacro_catalog.csv"
    facet_path = data_dir / "two_tier_detailed_catalog.csv"

    if not assignments_path.exists():
        raise FileNotFoundError(f"Missing required file: {assignments_path}")

    df = pd.read_parquet(assignments_path)
    macro_cat = pd.read_csv(macro_path) if macro_path.exists() else pd.DataFrame()
    submacro_cat = pd.read_csv(submacro_path) if submacro_path.exists() else pd.DataFrame()
    facet_cat = pd.read_csv(facet_path) if facet_path.exists() else pd.DataFrame()

    return df, macro_cat, submacro_cat, facet_cat


def compute_temporal_payload(df: pd.DataFrame, macro_cat: pd.DataFrame, submacro_cat: pd.DataFrame, facet_cat: pd.DataFrame) -> Dict[str, Any]:
    """
    Computes decadal statistics, lifts, and exemplar poems across:
      - 13 Macro Pillars (Tier 1)
      - 30 Sub-Macros (Tier 1.5)
      - 45 Detailed Facets (Tier 2)
      - 14 Decades
    """
    n_total = len(df)
    decade_counts = df["decade"].value_counts().to_dict()
    decade_totals = {d: int(decade_counts.get(d, 0)) for d in DECADES}

    # Build facet -> submacro lookup
    facet_to_sub = {}
    if not submacro_cat.empty:
        for _, row in submacro_cat.iterrows():
            fids = [int(f.strip()) for f in str(row["facet_ids"]).split(",") if f.strip().isdigit()]
            for fid in fids:
                facet_to_sub[fid] = str(row["submacro_id"])
    df["submacro_id"] = df["primary_facet_id"].map(facet_to_sub).fillna("Other")

    # Pre-extract sample poems and top authors per (dimension, decade)
    logger.info("Extracting top authors and sample poems per decade...")

    # 1. Macro Tier Processing
    macro_items = []
    for _, mr in macro_cat.iterrows():
        mid = int(mr["macro_id"])
        sub_df = df[df["primary_macro_id"] == mid]
        tot_p = len(sub_df)
        prior = tot_p / n_total if n_total > 0 else 0.0
        color_info = DEFAULT_COLOR_PALETTE.get(mid, {"base": "#3B82F6", "light": "#93C5FD", "dark": "#1D4ED8"})
        c_base = color_info["base"]

        dec_metrics = {}
        max_lift = 0.0
        peak_dec = DECADES[0]

        for d in DECADES:
            d_sub = sub_df[sub_df["decade"] == d]
            cnt = len(d_sub)
            d_tot = decade_totals[d]
            pct = (cnt / d_tot * 100.0) if d_tot > 0 else 0.0
            lift = (pct / (prior * 100.0)) if prior > 0 else 0.0

            if lift > max_lift and cnt >= 5:
                max_lift = lift
                peak_dec = d
            elif max_lift == 0.0 and lift > max_lift:
                max_lift = lift
                peak_dec = d

            # Top author & sample poem in this decade
            top_auth = d_sub["author"].value_counts().index[0] if len(d_sub) > 0 else "—"
            top_auth_cnt = int(d_sub["author"].value_counts().iloc[0]) if len(d_sub) > 0 else 0

            sample_poem = None
            if len(d_sub) > 0:
                best_p = d_sub.sort_values("primary_macro_probability", ascending=False).iloc[0]
                sample_poem = {
                    "title": str(best_p["poem_title"]),
                    "author": str(best_p["author"]),
                    "year": str(best_p["first_publication_year"]) if pd.notna(best_p["first_publication_year"]) else d,
                    "prob": round(float(best_p["primary_macro_probability"]), 3)
                }

            dec_metrics[d] = {
                "count": cnt,
                "pct": round(pct, 2),
                "lift": round(lift, 2),
                "top_author": f"{top_auth} ({top_auth_cnt})" if top_auth_cnt > 0 else "—",
                "sample_poem": sample_poem
            }

        top_all_auth = [{"author": a, "count": int(c)} for a, c in sub_df["author"].value_counts().head(4).items()]

        m_title = str(mr["macro_short_title"]).strip() if "macro_short_title" in mr and pd.notna(mr["macro_short_title"]) and str(mr["macro_short_title"]).strip() else str(mr["macro_title"])
        m_subtitle = str(mr["macro_subtitle"]).strip() if "macro_subtitle" in mr and pd.notna(mr["macro_subtitle"]) else str(mr.get("macro_title", ""))

        macro_items.append({
            "id": mid,
            "code": f"Macro {mid}",
            "title": m_title,
            "subtitle": m_subtitle,
            "keywords": str(mr.get("macro_keywords_summary", "")),
            "parent_macro_id": mid,
            "parent_macro_title": m_title,
            "color": c_base,
            "total_poems": tot_p,
            "prior": round(prior, 4),
            "peak_decade": peak_dec,
            "max_lift": round(max_lift, 2),
            "top_authors": top_all_auth,
            "decades": dec_metrics
        })

    # 2. Sub-Macro Tier Processing
    submacro_items = []
    if not submacro_cat.empty:
        # Group submacros by parent macro to shade colors
        for mid, grp in submacro_cat.groupby("parent_macro_id"):
            base_col = DEFAULT_COLOR_PALETTE.get(int(mid), {}).get("base", "#3B82F6")
            grp_list = grp.to_dict("records")
            n_subs = len(grp_list)

            for idx, sr in enumerate(grp_list):
                sid = str(sr["submacro_id"])
                sub_df = df[df["submacro_id"] == sid]
                tot_p = len(sub_df)
                prior = tot_p / n_total if n_total > 0 else 0.0
                c_sub = adjust_color(base_col, idx, n_subs)

                dec_metrics = {}
                max_lift = 0.0
                peak_dec = DECADES[0]

                for d in DECADES:
                    d_sub = sub_df[sub_df["decade"] == d]
                    cnt = len(d_sub)
                    d_tot = decade_totals[d]
                    pct = (cnt / d_tot * 100.0) if d_tot > 0 else 0.0
                    lift = (pct / (prior * 100.0)) if prior > 0 else 0.0

                    if lift > max_lift and cnt >= 3:
                        max_lift = lift
                        peak_dec = d
                    elif max_lift == 0.0 and lift > max_lift:
                        max_lift = lift
                        peak_dec = d

                    top_auth = d_sub["author"].value_counts().index[0] if len(d_sub) > 0 else "—"
                    top_auth_cnt = int(d_sub["author"].value_counts().iloc[0]) if len(d_sub) > 0 else 0

                    sample_poem = None
                    if len(d_sub) > 0:
                        best_p = d_sub.sort_values("primary_facet_probability", ascending=False).iloc[0]
                        sample_poem = {
                            "title": str(best_p["poem_title"]),
                            "author": str(best_p["author"]),
                            "year": str(best_p["first_publication_year"]) if pd.notna(best_p["first_publication_year"]) else d,
                            "prob": round(float(best_p["primary_facet_probability"]), 3)
                        }

                    dec_metrics[d] = {
                        "count": cnt,
                        "pct": round(pct, 2),
                        "lift": round(lift, 2),
                        "top_author": f"{top_auth} ({top_auth_cnt})" if top_auth_cnt > 0 else "—",
                        "sample_poem": sample_poem
                    }

                top_all_auth = [{"author": a, "count": int(c)} for a, c in sub_df["author"].value_counts().head(3).items()]

                s_title = str(sr["submacro_short_title"]).strip() if "submacro_short_title" in sr and pd.notna(sr["submacro_short_title"]) and str(sr["submacro_short_title"]).strip() else str(sr["submacro_title"])
                s_subtitle = str(sr["submacro_subtitle"]).strip() if "submacro_subtitle" in sr and pd.notna(sr["submacro_subtitle"]) else str(sr.get("submacro_title", ""))

                submacro_items.append({
                    "id": sid,
                    "code": sid,
                    "title": s_title,
                    "subtitle": s_subtitle,
                    "keywords": str(sr.get("key_exemplars", "")),
                    "parent_macro_id": int(mid),
                    "parent_macro_title": str(sr.get("parent_macro_title", f"Macro {mid}")),
                    "color": c_sub,
                    "total_poems": tot_p,
                    "prior": round(prior, 4),
                    "peak_decade": peak_dec,
                    "max_lift": round(max_lift, 2),
                    "top_authors": top_all_auth,
                    "decades": dec_metrics
                })

    # 3. Facet Tier Processing
    facet_items = []
    # Group facets by parent macro for cohesive palette shading
    for mid, grp in facet_cat.groupby("parent_macro_id"):
        base_col = DEFAULT_COLOR_PALETTE.get(int(mid), {}).get("base", "#3B82F6")
        grp_list = grp.to_dict("records")
        n_facets = len(grp_list)

        for idx, fr in enumerate(grp_list):
            fid = int(fr["facet_id"])
            sub_df = df[df["primary_facet_id"] == fid]
            tot_p = len(sub_df)
            prior = tot_p / n_total if n_total > 0 else 0.0
            c_facet = adjust_color(base_col, idx, n_facets)
            f_title = str(fr["short_title"]).strip() if "short_title" in fr and pd.notna(fr["short_title"]) and str(fr["short_title"]).strip() else FACET_DESCRIPTIVE_TITLES.get(fid, f"Facet {fid}")
            f_subtitle = str(fr["subtitle"]).strip() if "subtitle" in fr and pd.notna(fr["subtitle"]) else ""

            dec_metrics = {}
            max_lift = 0.0
            peak_dec = DECADES[0]

            for d in DECADES:
                d_sub = sub_df[sub_df["decade"] == d]
                cnt = len(d_sub)
                d_tot = decade_totals[d]
                pct = (cnt / d_tot * 100.0) if d_tot > 0 else 0.0
                lift = (pct / (prior * 100.0)) if prior > 0 else 0.0

                if lift > max_lift and cnt >= 2:
                    max_lift = lift
                    peak_dec = d
                elif max_lift == 0.0 and lift > max_lift:
                    max_lift = lift
                    peak_dec = d

                top_auth = d_sub["author"].value_counts().index[0] if len(d_sub) > 0 else "—"
                top_auth_cnt = int(d_sub["author"].value_counts().iloc[0]) if len(d_sub) > 0 else 0

                sample_poem = None
                if len(d_sub) > 0:
                    best_p = d_sub.sort_values("primary_facet_probability", ascending=False).iloc[0]
                    sample_poem = {
                        "title": str(best_p["poem_title"]),
                        "author": str(best_p["author"]),
                        "year": str(best_p["first_publication_year"]) if pd.notna(best_p["first_publication_year"]) else d,
                        "prob": round(float(best_p["primary_facet_probability"]), 3)
                    }

                dec_metrics[d] = {
                    "count": cnt,
                    "pct": round(pct, 2),
                    "lift": round(lift, 2),
                    "top_author": f"{top_auth} ({top_auth_cnt})" if top_auth_cnt > 0 else "—",
                    "sample_poem": sample_poem
                }

            top_all_auth = [{"author": a, "count": int(c)} for a, c in sub_df["author"].value_counts().head(3).items()]

            facet_items.append({
                "id": fid,
                "code": f"F{fid}",
                "title": f_title,
                "subtitle": f_subtitle,
                "category_type": str(fr.get("category_type", "thematic_motif")),
                "rationale": str(fr.get("rationale", "")),
                "keywords": str(fr.get("facet_label", "")),
                "parent_macro_id": int(mid),
                "parent_macro_title": str(fr.get("parent_macro_title", f"Macro {mid}")),
                "color": c_facet,
                "total_poems": tot_p,
                "prior": round(prior, 4),
                "peak_decade": peak_dec,
                "max_lift": round(max_lift, 2),
                "top_authors": top_all_auth,
                "decades": dec_metrics
            })

    # 4. Decades Dossier Metadata
    decades_dossier = {}
    for d in DECADES:
        d_df = df[df["decade"] == d]
        tot = len(d_df)
        top_auth = [{"author": a, "count": int(c)} for a, c in d_df["author"].value_counts().head(4).items()]
        sample_p = [
            {
                "title": str(r["poem_title"]),
                "author": str(r["author"]),
                "year": str(r["first_publication_year"]) if pd.notna(r["first_publication_year"]) else d,
                "macro_title": str(r["primary_macro_title"]),
                "facet_label": str(r["primary_facet_label"])
            }
            for _, r in d_df.sort_values("primary_macro_probability", ascending=False).head(4).iterrows()
        ]

        decades_dossier[d] = {
            "name": d,
            "era": ERA_MAP.get(d, "Historical Era"),
            "total_poems": tot,
            "corpus_share": round(tot / n_total * 100.0, 2) if n_total > 0 else 0.0,
            "top_authors": top_auth,
            "sample_poems": sample_p
        }

    return {
        "n_total": n_total,
        "decades": DECADES,
        "decade_totals": decade_totals,
        "decades_dossier": decades_dossier,
        "macros": macro_items,
        "submacros": submacro_items,
        "facets": facet_items
    }


def render_html_page(payload: Dict[str, Any]) -> str:
    """
    Renders standalone interactive HTML application with responsive SVG streamgraphs,
    lift heatmaps, small multiples, and decade deep-dive.
    """
    raw_json = json.dumps(payload).replace("</script>", "<\\/script>").replace("</SCRIPT>", "<\\/SCRIPT>")
    n_total = payload["n_total"]
    n_macros = len(payload["macros"])
    n_submacros = len(payload["submacros"])
    n_facets = len(payload["facets"])

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Temporal Dynamics: Macros, Sub-Macros & Facets over Time (1798–1929)</title>
  <style>
    :root {{
      --bg-base: #070B14;
      --bg-surface: #0E1626;
      --bg-card: #131E33;
      --bg-elevated: #1B2944;
      --border-subtle: #1F2E4A;
      --border-light: #2A3F66;
      --border-focus: #38BDF8;
      --text-main: #F8FAFC;
      --text-muted: #94A3B8;
      --text-dim: #64748B;
      --text-bright: #38BDF8;
      --accent-blue: #2563EB;
      --radius-sm: 6px;
      --radius-md: 10px;
      --radius-lg: 16px;
      --font-sans: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      --shadow-sm: 0 2px 4px rgba(0,0,0,0.3);
      --shadow-md: 0 6px 16px rgba(0,0,0,0.4);
      --shadow-lg: 0 12px 28px rgba(0,0,0,0.5);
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

    .container {{
      max-width: 1520px;
      margin: 0 auto;
      padding: 0 24px;
    }}

    /* Hero Header */
    header.hero-header {{
      background: linear-gradient(180deg, #111C33 0%, var(--bg-base) 100%);
      border-bottom: 1px solid var(--border-subtle);
      padding: 36px 0 24px;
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
      margin-bottom: 12px;
    }}

    .hero-title {{
      font-size: 2.2rem;
      font-weight: 800;
      letter-spacing: -0.025em;
      color: #FFFFFF;
      margin-bottom: 8px;
    }}

    .hero-subtitle {{
      font-size: 1.05rem;
      color: var(--text-muted);
      max-width: 1050px;
      line-height: 1.6;
      margin-bottom: 20px;
    }}

    /* Eras Timeline Ribbon */
    .eras-ribbon {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin-top: 14px;
    }}

    .era-pill {{
      flex: 1 1 200px;
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 10px 14px;
      display: flex;
      flex-direction: column;
      gap: 2px;
      cursor: pointer;
      transition: all 0.2s ease;
      user-select: none;
      position: relative;
    }}

    .era-pill:hover {{
      background: var(--bg-elevated);
      border-color: #38BDF8;
      transform: translateY(-2px);
      box-shadow: 0 4px 14px rgba(56, 189, 248, 0.15);
    }}

    .era-pill.active {{
      background: rgba(56, 189, 248, 0.12) !important;
      border-color: #38BDF8 !important;
      box-shadow: 0 0 16px rgba(56, 189, 248, 0.35) !important;
    }}

    .era-pill.active .era-pill-title {{
      color: #38BDF8;
    }}

    .era-pill-title {{
      font-size: 0.82rem;
      font-weight: 700;
      color: var(--text-bright);
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }}

    .era-pill-span {{
      font-family: var(--font-mono);
      font-size: 0.76rem;
      color: var(--text-muted);
    }}

    .era-pill-badge {{
      display: inline-block;
      font-size: 0.68rem;
      font-weight: 700;
      color: var(--text-dim);
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      padding: 1px 6px;
      border-radius: 4px;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      transition: all 0.2s ease;
    }}

    .era-pill.active .era-pill-badge {{
      background: #38BDF8;
      color: #070B14;
      border-color: #38BDF8;
    }}

    .stream-era-toolbar {{
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
      padding: 10px 16px;
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      margin-bottom: 16px;
    }}

    .stream-era-label {{
      font-size: 0.78rem;
      font-weight: 700;
      color: var(--text-muted);
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }}

    /* Sticky Control Toolbar */
    .controls-wrapper {{
      position: sticky;
      top: 0;
      z-index: 100;
      background: rgba(7, 11, 20, 0.9);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      border-bottom: 1px solid var(--border-subtle);
      padding: 14px 0;
      margin-bottom: 28px;
    }}

    .controls-row {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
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
      padding: 6px 14px;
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

    .search-input {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 8px 14px;
      color: var(--text-main);
      font-size: 0.88rem;
      width: 240px;
      outline: none;
      transition: all 0.2s ease;
    }}

    .search-input:focus {{
      border-color: var(--border-focus);
      background: var(--bg-card);
      box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.2);
    }}

    .select-styled {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      color: var(--text-main);
      font-size: 0.84rem;
      padding: 7px 12px;
      border-radius: var(--radius-md);
      outline: none;
      cursor: pointer;
    }}

    /* Main Chart Card */
    .viz-card {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-lg);
      padding: 24px;
      box-shadow: var(--shadow-md);
      margin-bottom: 32px;
    }}

    .viz-header {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      margin-bottom: 20px;
    }}

    .viz-title-wrap {{
      display: flex;
      flex-direction: column;
    }}

    .viz-title {{
      font-size: 1.35rem;
      font-weight: 700;
      color: #FFFFFF;
    }}

    .viz-desc {{
      font-size: 0.85rem;
      color: var(--text-muted);
    }}

    /* SVG Streamgraph Container */
    .stream-container {{
      width: 100%;
      position: relative;
      background: #090E1A;
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      overflow: hidden;
    }}

    svg.stream-svg {{
      width: 100%;
      height: 480px;
      display: block;
      user-select: none;
    }}

    /* Floating Interest Tooltip */
    #chartTooltip {{
      position: absolute;
      display: none;
      pointer-events: none;
      background: rgba(14, 22, 38, 0.95);
      backdrop-filter: blur(8px);
      -webkit-backdrop-filter: blur(8px);
      border: 1px solid var(--border-light);
      border-radius: var(--radius-md);
      padding: 12px 16px;
      color: #FFFFFF;
      font-size: 0.84rem;
      box-shadow: var(--shadow-lg);
      z-index: 200;
      max-width: 320px;
      transition: opacity 0.1s ease;
    }}

    .tt-header {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      margin-bottom: 6px;
      border-bottom: 1px solid var(--border-subtle);
      padding-bottom: 4px;
    }}

    .tt-title {{
      font-weight: 700;
      font-size: 0.9rem;
      color: #FFFFFF;
    }}

    .tt-badge {{
      font-family: var(--font-mono);
      font-size: 0.72rem;
      padding: 2px 6px;
      border-radius: 4px;
      background: var(--accent-blue);
    }}

    .tt-row {{
      display: flex;
      justify-content: space-between;
      gap: 12px;
      font-family: var(--font-mono);
      font-size: 0.78rem;
      color: var(--text-muted);
      margin-top: 3px;
    }}

    .tt-row strong {{
      color: #FFFFFF;
    }}

    .tt-sample {{
      margin-top: 8px;
      padding-top: 6px;
      border-top: 1px dashed var(--border-subtle);
      font-size: 0.76rem;
      color: var(--text-bright);
      line-height: 1.35;
    }}

    /* Streamgraph Layout with Legend Outside on Right */
    .stream-layout-wrap {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) 280px;
      gap: 16px;
      align-items: stretch;
      margin-top: 10px;
    }}

    @media (max-width: 1024px) {{
      .stream-layout-wrap {{
        grid-template-columns: 1fr;
      }}
    }}

    .stream-legend-sidebar {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 12px;
      display: flex;
      flex-direction: column;
      max-height: 480px;
    }}

    .stream-legend-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 0.78rem;
      font-weight: 700;
      color: var(--text-bright);
      text-transform: uppercase;
      letter-spacing: 0.5px;
      padding-bottom: 8px;
      border-bottom: 1px solid var(--border-subtle);
      margin-bottom: 8px;
    }}

    /* Legend */
    .stream-legend {{
      display: flex;
      flex-direction: column;
      gap: 6px;
      overflow-y: auto;
      padding-right: 4px;
      flex: 1;
    }}

    .legend-chip {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 20px;
      padding: 4px 10px;
      font-size: 0.76rem;
      cursor: pointer;
      user-select: none;
      transition: all 0.15s ease;
    }}

    .legend-chip:hover {{
      border-color: var(--border-light);
      transform: translateY(-1px);
    }}

    .legend-chip.muted {{
      opacity: 0.35;
    }}

    .legend-dot {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
    }}

    /* Heatmap Matrix Table */
    .heatmap-wrap {{
      overflow-x: auto;
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      background: var(--bg-card);
    }}

    table.heatmap-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.82rem;
      text-align: center;
      white-space: nowrap;
    }}

    table.heatmap-table th, table.heatmap-table td {{
      padding: 8px 10px;
      border: 1px solid var(--border-subtle);
    }}

    table.heatmap-table th {{
      background: rgba(0, 0, 0, 0.4);
      font-weight: 700;
      color: var(--text-muted);
      position: sticky;
      top: 0;
      z-index: 10;
    }}

    table.heatmap-table th.th-topic {{
      text-align: left;
      min-width: 260px;
      position: sticky;
      left: 0;
      background: #0C1322;
      z-index: 12;
    }}

    table.heatmap-table td.td-topic {{
      text-align: left;
      font-weight: 600;
      color: #FFFFFF;
      position: sticky;
      left: 0;
      background: #0E1626;
      z-index: 5;
    }}

    .hm-cell {{
      font-family: var(--font-mono);
      font-size: 0.76rem;
      font-weight: 600;
      cursor: pointer;
      transition: transform 0.1s ease, outline 0.1s ease;
    }}

    .hm-cell:hover {{
      transform: scale(1.15);
      outline: 2px solid var(--text-bright);
      z-index: 20;
      position: relative;
    }}

    /* Small Multiples Cards */
    .spark-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
      gap: 16px;
    }}

    .spark-card {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-left: 5px solid var(--topic-color);
      border-radius: var(--radius-md);
      padding: 16px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 12px;
      transition: transform 0.2s ease, border-color 0.2s ease;
    }}

    .spark-card:hover {{
      transform: translateY(-2px);
      border-color: var(--border-light);
    }}

    .spark-top {{
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 8px;
    }}

    .spark-title {{
      font-size: 0.98rem;
      font-weight: 700;
      color: #FFFFFF;
      line-height: 1.3;
    }}

    .spark-meta {{
      font-family: var(--font-mono);
      font-size: 0.75rem;
      color: var(--text-dim);
      margin-top: 2px;
    }}

    .spark-peak-badge {{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      font-family: var(--font-mono);
      font-size: 0.72rem;
      font-weight: 700;
      color: #FBBF24;
      background: rgba(245, 158, 11, 0.12);
      border: 1px solid rgba(245, 158, 11, 0.3);
      padding: 2px 7px;
      border-radius: 4px;
      white-space: nowrap;
    }}

    svg.mini-spark {{
      width: 100%;
      height: 70px;
      display: block;
      margin-top: 6px;
    }}

    /* Decade Deep Dive Dossier */
    .dossier-grid {{
      display: grid;
      grid-template-columns: 280px 1fr;
      gap: 20px;
    }}

    .decade-nav-list {{
      display: flex;
      flex-direction: column;
      gap: 6px;
      max-height: 600px;
      overflow-y: auto;
    }}

    .decade-nav-item {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-sm);
      padding: 10px 14px;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: space-between;
      transition: all 0.15s ease;
    }}

    .decade-nav-item:hover {{
      border-color: var(--border-light);
      background: var(--bg-elevated);
    }}

    .decade-nav-item.active {{
      border-color: var(--accent-blue);
      background: rgba(37, 99, 235, 0.2);
    }}

    .dossier-content-card {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: var(--radius-md);
      padding: 24px;
    }}

    .hidden {{
      display: none !important;
    }}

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
  </style>
</head>
<body>

  <!-- Hero Header -->
  <header class="hero-header">
    <div class="container">
      <div class="hero-pretitle">Quantitative Literary History · Longitudinal Dynamics</div>
      <h1 class="hero-title">English Poetry Topics Over Time (1798–1929)</h1>
      <p class="hero-subtitle">
        An interactive temporal laboratory tracking the evolution, surges, and declines of <strong>{n_macros} Macro Pillars</strong>, <strong>{n_submacros} Sub-Macros</strong>, and <strong>{n_facets} Granular Facets</strong> across <strong>14 chronological decades</strong> and <strong>{n_total:,} historical poems</strong>.
      </p>

      <!-- Eras Timeline Ribbon -->
      <div class="eras-ribbon" id="erasRibbon">
        <div class="era-pill active" data-era="all" onclick="selectEra('all', this)" title="Show entire corpus timeline (1798–1929)">
          <div style="display: flex; justify-content: space-between; align-items: baseline;">
            <span class="era-pill-title">All Eras (1798–1929)</span>
            <span class="era-pill-badge">Active</span>
          </div>
          <span class="era-pill-span">14 Decades · 8,955 poems</span>
          <span style="font-size: 0.72rem; color: var(--text-dim);">Full Longitudinal Trajectory</span>
        </div>
        <div class="era-pill" data-era="romantic" onclick="selectEra('romantic', this)" title="Filter graph to Romantic Era (1790s–1830s)">
          <div style="display: flex; justify-content: space-between; align-items: baseline;">
            <span class="era-pill-title">Romantic Era</span>
            <span class="era-pill-badge">Filter</span>
          </div>
          <span class="era-pill-span">1790s – 1830s · 1,017 poems</span>
          <span style="font-size: 0.72rem; color: var(--text-dim);">Chivalric Saga &amp; Hellenic Myth Surge</span>
        </div>
        <div class="era-pill" data-era="mid-victorian" onclick="selectEra('mid-victorian', this)" title="Filter graph to Early &amp; Mid-Victorian (1840s–1870s)">
          <div style="display: flex; justify-content: space-between; align-items: baseline;">
            <span class="era-pill-title">Early &amp; Mid-Victorian</span>
            <span class="era-pill-badge">Filter</span>
          </div>
          <span class="era-pill-span">1840s – 1870s · 1,611 poems</span>
          <span style="font-size: 0.72rem; color: var(--text-dim);">Social Verse Novels, Martial Ballads &amp; Faith</span>
        </div>
        <div class="era-pill" data-era="late-victorian" onclick="selectEra('late-victorian', this)" title="Filter graph to Late Victorian &amp; Decadent (1880s–1900s)">
          <div style="display: flex; justify-content: space-between; align-items: baseline;">
            <span class="era-pill-title">Late Victorian &amp; Decadent</span>
            <span class="era-pill-badge">Filter</span>
          </div>
          <span class="era-pill-span">1880s – 1900s · 2,409 poems</span>
          <span style="font-size: 0.72rem; color: var(--text-dim);">Aestheticism, Pierrot, Dolls &amp; Rose Lyrics</span>
        </div>
        <div class="era-pill" data-era="modernism" onclick="selectEra('modernism', this)" title="Filter graph to Early Modernism (1910s–1920s)">
          <div style="display: flex; justify-content: space-between; align-items: baseline;">
            <span class="era-pill-title">Early Modernism</span>
            <span class="era-pill-badge">Filter</span>
          </div>
          <span class="era-pill-span">1910s – 1920s · 3,918 poems</span>
          <span style="font-size: 0.72rem; color: var(--text-dim);">Colloquial Dialect, Spoon River Realism &amp; Nocturnes</span>
        </div>
      </div>
    </div>
  </header>

  <!-- Sticky Controls Toolbar -->
  <div class="controls-wrapper">
    <div class="container">
      <div class="controls-row">
        <!-- Tier Level Selector -->
        <div class="btn-group" id="tierBtnGroup">
          <button class="control-btn active" data-tier="macros">Tier 1 · Macro Pillars (13)</button>
          <button class="control-btn" data-tier="submacros">Tier 1.5 · Sub-Macros ({n_submacros})</button>
          <button class="control-btn" data-tier="facets">Tier 2 · Granular Facets (45)</button>
        </div>

        <!-- View Mode Selector -->
        <div class="btn-group" id="viewBtnGroup">
          <button class="control-btn active" data-view="stream">📊 Streamgraph</button>
          <button class="control-btn" data-view="heatmap">🔥 Lift Heatmap</button>
          <button class="control-btn" data-view="sparklines">📈 Trajectory Cards</button>
          <button class="control-btn" data-view="dossier">🔍 Decade Dossier</button>
        </div>

        <!-- Metric Toggle (for Stream & Cards) -->
        <div class="btn-group" id="metricBtnGroup">
          <button class="control-btn active" data-metric="pct">Share %</button>
          <button class="control-btn" data-metric="count">Poems Count</button>
          <button class="control-btn" data-metric="lift">Lift Index (R)</button>
        </div>

        <!-- Search Input -->
        <input type="search" id="temporalSearch" class="search-input" placeholder="Search topics or poets..." autocomplete="off">

        <!-- Sorting -->
        <div style="display: flex; align-items: center; gap: 6px;">
          <label for="temporalSort" style="font-family: var(--font-mono); font-size: 0.8rem; color: var(--text-dim);">Sort:</label>
          <select id="temporalSort" class="select-styled">
            <option value="canonical">Canonical (ID)</option>
            <option value="peak-chrono">Peak Decade Chronology</option>
            <option value="volume-desc">Total Poems (Desc)</option>
            <option value="lift-desc">Max Historical Lift</option>
          </select>
        </div>

        <!-- Glossary Shortcut Button -->
        <button class="control-btn" onclick="openGlossaryTerm('Lift')" style="background: rgba(56, 189, 248, 0.15); border-color: rgba(56, 189, 248, 0.35); color: #38BDF8;" title="Open Scientific Glossary (Shortcut: Press 'G')">📖 Glossary</button>
      </div>
    </div>
  </div>

  <!-- Main View Container -->
  <main class="container">

    <!-- VIEW 1: Streamgraph / Stacked Area -->
    <section id="viewStream" class="viz-card">
      <div class="viz-header">
        <div class="viz-title-wrap">
          <h2 class="viz-title" id="streamTitle">Corpus Composition Streamgraph (1798–1929)</h2>
          <p class="viz-desc" id="streamDesc">Layered temporal trajectories showing relative market share of poetic traditions per decade.</p>
        </div>
        <div style="display: flex; align-items: center; gap: 8px;">
          <div class="stream-zoom-toolbar" style="display: inline-flex; align-items: center; background: var(--bg-card); border: 1px solid var(--border-light); border-radius: var(--radius-sm); overflow: hidden;">
            <button class="control-btn" onclick="streamZoom.zoomOut()" style="border: none; border-right: 1px solid var(--border-subtle); padding: 4px 10px;" title="Zoom Out">−</button>
            <span id="streamZoomBadge" style="font-family: var(--font-mono); font-size: 11px; color: var(--text-bright); padding: 4px 8px; border-right: 1px solid var(--border-subtle); min-width: 46px; text-align: center;">100%</span>
            <button class="control-btn" onclick="streamZoom.zoomIn()" style="border: none; border-right: 1px solid var(--border-subtle); padding: 4px 10px;" title="Zoom In">+</button>
            <button class="control-btn" onclick="streamZoom.reset()" style="border: none; padding: 4px 10px;" title="Reset Zoom">↺</button>
          </div>
          <button class="control-btn" id="streamSoloResetBtn" style="border: 1px solid var(--border-subtle);">Reset Solos</button>
        </div>
      </div>

      <!-- Era Quick-Filter Bar inside Streamgraph View -->
      <div class="stream-era-toolbar">
        <span class="stream-era-label">Filter Era:</span>
        <div class="btn-group" id="streamEraBtnGroup">
          <button class="control-btn active" data-era="all" onclick="selectEra('all')">All Eras (1798–1929)</button>
          <button class="control-btn" data-era="romantic" onclick="selectEra('romantic')">Romantic Era (1790s–1830s)</button>
          <button class="control-btn" data-era="mid-victorian" onclick="selectEra('mid-victorian')">Mid-Victorian (1840s–1870s)</button>
          <button class="control-btn" data-era="late-victorian" onclick="selectEra('late-victorian')">Late Victorian (1880s–1900s)</button>
          <button class="control-btn" data-era="modernism" onclick="selectEra('modernism')">Early Modernism (1910s–1920s)</button>
        </div>
        <button class="control-btn" id="streamEraResetBtn" onclick="selectEra('all')" style="display: none; border-color: rgba(56, 189, 248, 0.4); color: #38BDF8;" title="Reset to full 14-decade timeline">↺ Reset Full Timeline</button>
      </div>

      <div class="stream-layout-wrap">
        <div class="stream-container" id="streamContainer">
          <svg id="streamSvg" class="stream-svg" viewBox="0 0 1400 480" preserveAspectRatio="none"></svg>
          <div id="chartTooltip">
            <div class="tt-header">
              <span class="tt-title" id="ttTitle">Topic Title</span>
              <span class="tt-badge" id="ttBadge">M1</span>
            </div>
            <div class="tt-row"><span>Decade:</span><strong id="ttDecade">1820s</strong></div>
            <div class="tt-row"><span>Metric Value:</span><strong id="ttValue">17.3% (296 poems)</strong></div>
            <div class="tt-row"><span>Historical Lift:</span><strong id="ttLift">2.24×</strong></div>
            <div class="tt-row"><span>Top Poet:</span><strong id="ttAuthor">Felicia Hemans</strong></div>
            <div class="tt-sample" id="ttSample"><em>O’CONNOR’S CHILD.</em> (1828)</div>
          </div>
        </div>

        <!-- Interactive Topic Legend Outside on Right -->
        <aside class="stream-legend-sidebar">
          <div class="stream-legend-header">
            <span>Color Key &amp; Filter</span>
            <span style="font-size: 0.72rem; color: var(--text-dim); font-weight: normal;">Click to isolate</span>
          </div>
          <div class="stream-legend" id="streamLegend"></div>
        </aside>
      </div>
    </section>

    <!-- VIEW 2: Lift Heatmap Matrix -->
    <section id="viewHeatmap" class="viz-card hidden">
      <div class="viz-header">
        <div class="viz-title-wrap">
          <h2 class="viz-title">Historical Lift Matrix: Relative Enrichment over Baseline</h2>
          <p class="viz-desc">
            Lift index <em>R</em><sub>k,d</sub> = Pr(Topic | Decade) / Pr(Topic). Values &gt; 1.0 (warm amber/crimson) represent thematic surges; &lt; 1.0 (slate) indicate relative suppression.
          </p>
        </div>
      </div>

      <div class="heatmap-wrap">
        <table class="heatmap-table" id="heatmapTable">
          <thead>
            <tr id="heatmapHeaderRow"></tr>
          </thead>
          <tbody id="heatmapBody"></tbody>
        </table>
      </div>
    </section>

    <!-- VIEW 3: Small Multiples / Trajectory Cards -->
    <section id="viewSparklines" class="viz-card hidden">
      <div class="viz-header">
        <div class="viz-title-wrap">
          <h2 class="viz-title">Trajectory Sparkline Cards</h2>
          <p class="viz-desc">Individual evolutionary profiles, historical peak decades, and lifetime era distributions.</p>
        </div>
      </div>

      <div class="spark-grid" id="sparkGrid"></div>
    </section>

    <!-- VIEW 4: Decade Deep Dive Dossier -->
    <section id="viewDossier" class="viz-card hidden">
      <div class="viz-header">
        <div class="viz-title-wrap">
          <h2 class="viz-title">Decade Historical Dossier & Canonical Exemplars</h2>
          <p class="viz-desc">Select any decade to inspect its macro composition, surging themes, and canonical poems.</p>
        </div>
      </div>

      <div class="dossier-grid">
        <div class="decade-nav-list" id="decadeNavList"></div>
        <div class="dossier-content-card" id="dossierCard"></div>
      </div>
    </section>

  </main>

  <!-- Interactive Client-side Script with Direct Embedded Data Object -->
  <script>
    const DATA = {raw_json};
    const DECADES = DATA.decades;
    const TOTALS = DATA.decade_totals;

    let currentTier = 'macros';      // 'macros' | 'submacros' | 'facets'
    let currentView = 'stream';      // 'stream' | 'heatmap' | 'sparklines' | 'dossier'
    let currentMetric = 'pct';       // 'pct' | 'count' | 'lift'
    let currentSearch = '';
    let currentSort = 'canonical';
    let soloTopicId = null;
    let selectedDecade = '1820s';
    let selectedEraKey = 'all';

    const ERAS_CONFIG = {{
      'all': {{
        name: 'All Eras (1798–1929)',
        span: '1790s–1920s',
        desc: '14 Decades · 8,955 poems',
        decades: DECADES
      }},
      'romantic': {{
        name: 'Romantic Era',
        span: '1790s–1830s',
        desc: '5 Decades (1790s–1830s) · 1,017 poems',
        decades: ['1790s', '1800s', '1810s', '1820s', '1830s']
      }},
      'mid-victorian': {{
        name: 'Early & Mid-Victorian',
        span: '1840s–1870s',
        desc: '4 Decades (1840s–1870s) · 1,611 poems',
        decades: ['1840s', '1850s', '1860s', '1870s']
      }},
      'late-victorian': {{
        name: 'Late Victorian & Decadent',
        span: '1880s–1900s',
        desc: '3 Decades (1880s–1900s) · 2,409 poems',
        decades: ['1880s', '1890s', '1900s']
      }},
      'modernism': {{
        name: 'Early Modernism',
        span: '1910s–1920s',
        desc: '2 Decades (1910s–1920s) · 3,918 poems',
        decades: ['1910s', '1920s']
      }}
    }};

    function getActiveDecades() {{
      if (selectedEraKey !== 'all' && ERAS_CONFIG[selectedEraKey]) {{
        return ERAS_CONFIG[selectedEraKey].decades;
      }}
      return DECADES;
    }}

    function selectEra(eraKey) {{
      if (selectedEraKey === eraKey && eraKey !== 'all') {{
        eraKey = 'all';
      }}
      selectedEraKey = eraKey;

      // Update Ribbon Era Pills
      document.querySelectorAll('#erasRibbon .era-pill').forEach(pill => {{
        const pillEra = pill.dataset.era;
        const badge = pill.querySelector('.era-pill-badge');
        if (pillEra === eraKey) {{
          pill.classList.add('active');
          if (badge) badge.textContent = 'Active';
        }} else {{
          pill.classList.remove('active');
          if (badge) badge.textContent = (pillEra === 'all' ? 'All' : 'Filter');
        }}
      }});

      // Update Streamgraph Toolbar Era Buttons
      document.querySelectorAll('#streamEraBtnGroup .control-btn').forEach(btn => {{
        if (btn.dataset.era === eraKey) {{
          btn.classList.add('active');
        }} else {{
          btn.classList.remove('active');
        }}
      }});

      // Show/hide reset button
      const resetBtn = document.getElementById('streamEraResetBtn');
      if (resetBtn) {{
        resetBtn.style.display = (eraKey !== 'all') ? 'inline-flex' : 'none';
      }}

      // Update Streamgraph Title and Description
      const titleEl = document.getElementById('streamTitle');
      const descEl = document.getElementById('streamDesc');
      const eraConf = ERAS_CONFIG[eraKey] || ERAS_CONFIG['all'];
      if (titleEl) {{
        titleEl.textContent = eraKey === 'all' 
          ? 'Corpus Composition Streamgraph (1798–1929)' 
          : `Corpus Composition Streamgraph — ${{eraConf.name}} (${{eraConf.span}})`;
      }}
      if (descEl) {{
        descEl.textContent = eraKey === 'all'
          ? 'Layered temporal trajectories showing relative market share of poetic traditions per decade.'
          : `Filtered strictly to ${{eraConf.desc}}. Graph X-axis limited to ${{eraConf.decades.length}} chronological decades. Click "All Eras" to reset.`;
      }}

      // Re-render views
      if (currentView === 'stream') {{
        renderStreamgraph();
      }} else if (currentView === 'heatmap') {{
        renderHeatmap();
      }} else if (currentView === 'sparklines') {{
        renderSparklines();
      }}
    }}

    // Elements
    const streamSvg = document.getElementById('streamSvg');
    const chartTooltip = document.getElementById('chartTooltip');
    const streamLegend = document.getElementById('streamLegend');
    const heatmapHeaderRow = document.getElementById('heatmapHeaderRow');
    const heatmapBody = document.getElementById('heatmapBody');
    const sparkGrid = document.getElementById('sparkGrid');
    const decadeNavList = document.getElementById('decadeNavList');
    const dossierCard = document.getElementById('dossierCard');

    // Get current items
    function getActiveItems() {{
      let items = DATA[currentTier] || [];
      if (currentSearch) {{
        const q = currentSearch.toLowerCase();
        items = items.filter(it =>
          it.title.toLowerCase().includes(q) ||
          it.code.toLowerCase().includes(q) ||
          it.keywords.toLowerCase().includes(q) ||
          (it.top_authors || []).some(a => a.author.toLowerCase().includes(q))
        );
      }}

      // Sorting
      items = [...items].sort((a, b) => {{
        if (currentSort === 'canonical') {{
          return String(a.id).localeCompare(String(b.id), undefined, {{ numeric: true }});
        }} else if (currentSort === 'peak-chrono') {{
          return DECADES.indexOf(a.peak_decade) - DECADES.indexOf(b.peak_decade);
        }} else if (currentSort === 'volume-desc') {{
          return b.total_poems - a.total_poems;
        }} else if (currentSort === 'lift-desc') {{
          return b.max_lift - a.max_lift;
        }}
        return 0;
      }});

      return items;
    }}

    // RENDER VIEW 1: Streamgraph / Stacked Area
    function renderStreamgraph() {{
      const items = getActiveItems();
      const svg = streamSvg;
      svg.innerHTML = '';

      if (items.length === 0) {{
        svg.innerHTML = '<text x="700" y="240" fill="#64748B" font-size="16" text-anchor="middle">No topics match search query</text>';
        return;
      }}

      const W = 1400;
      const H = 480;
      const padL = 70;
      const padR = 40;
      const padT = 40;
      const padB = 50;
      const chartW = W - padL - padR;
      const chartH = H - padT - padB;

      const activeDecades = getActiveDecades();
      const numD = activeDecades.length;
      const xStep = chartW / (numD - 1);

      // Compute matrix [decade_idx][item_idx]
      const matrix = [];
      const colTotals = new Array(numD).fill(0);

      for (let dIdx = 0; dIdx < numD; dIdx++) {{
        const d = activeDecades[dIdx];
        const col = [];
        let sumVal = 0;
        for (let i = 0; i < items.length; i++) {{
          const it = items[i];
          let val = 0;
          if (it.decades && it.decades[d]) {{
            if (currentMetric === 'pct') val = it.decades[d].pct;
            else if (currentMetric === 'count') val = it.decades[d].count;
            else if (currentMetric === 'lift') val = it.decades[d].lift;
          }}
          if (soloTopicId !== null && it.id !== soloTopicId) {{
            val = 0;
          }}
          col.push(val);
          sumVal += val;
        }}
        matrix.push(col);
        colTotals[dIdx] = sumVal;
      }}

      // Compute Y Scale
      let maxStack = 0;
      if (currentMetric === 'pct' && soloTopicId === null) {{
        maxStack = 100.0;
      }} else {{
        maxStack = Math.max(...colTotals, 1);
      }}

      // Cumulative stacking
      const y0 = [];
      const y1 = [];
      for (let dIdx = 0; dIdx < numD; dIdx++) {{
        y0[dIdx] = [];
        y1[dIdx] = [];
        let cum = 0;
        for (let i = 0; i < items.length; i++) {{
          const val = matrix[dIdx][i];
          y0[dIdx][i] = cum;
          cum += val;
          y1[dIdx][i] = cum;
        }}
      }}

      // Background grid & decade markers
      let gridHtml = '';
      for (let dIdx = 0; dIdx < numD; dIdx++) {{
        const x = padL + dIdx * xStep;
        gridHtml += `<line x1="${{x}}" y1="${{padT}}" x2="${{x}}" y2="${{H - padB}}" stroke="#1E293B" stroke-dasharray="3,3" />`;
        gridHtml += `<text x="${{x}}" y="${{H - padB + 22}}" fill="#94A3B8" font-size="12" font-family="var(--font-mono)" text-anchor="middle">${{activeDecades[dIdx]}}</text>`;
      }}

      // Y Axis labels
      for (let s = 0; s <= 4; s++) {{
        const ratio = s / 4.0;
        const val = ratio * maxStack;
        const y = H - padB - ratio * chartH;
        gridHtml += `<line x1="${{padL}}" y1="${{y}}" x2="${{W - padR}}" y2="${{y}}" stroke="#1E293B" stroke-opacity="0.6" />`;
        const unit = currentMetric === 'pct' ? '%' : (currentMetric === 'lift' ? 'x' : '');
        gridHtml += `<text x="${{padL - 10}}" y="${{y + 4}}" fill="#64748B" font-size="11" font-family="var(--font-mono)" text-anchor="end">${{val.toFixed(currentMetric === 'lift' ? 1 : 0)}}${{unit}}</text>`;
      }}

      // Area Paths
      let pathsHtml = '';
      for (let i = 0; i < items.length; i++) {{
        const it = items[i];
        const isSolo = (soloTopicId === null || it.id === soloTopicId);
        const opacity = isSolo ? 0.85 : 0.08;

        // Top line
        let topPts = [];
        let botPts = [];

        for (let dIdx = 0; dIdx < numD; dIdx++) {{
          const x = padL + dIdx * xStep;
          const yTop = H - padB - (y1[dIdx][i] / maxStack) * chartH;
          const yBot = H - padB - (y0[dIdx][i] / maxStack) * chartH;
          topPts.push({{ x, y: yTop }});
          botPts.push({{ x, y: yBot }});
        }}

        // Generate smooth path
        let pathStr = `M ${{topPts[0].x}},${{topPts[0].y}} `;
        for (let j = 0; j < topPts.length - 1; j++) {{
          const xc = (topPts[j].x + topPts[j+1].x) / 2;
          pathStr += `C ${{xc}},${{topPts[j].y}} ${{xc}},${{topPts[j+1].y}} ${{topPts[j+1].x}},${{topPts[j+1].y}} `;
        }}

        pathStr += `L ${{botPts[botPts.length - 1].x}},${{botPts[botPts.length - 1].y}} `;
        for (let j = botPts.length - 1; j > 0; j--) {{
          const xc = (botPts[j].x + botPts[j-1].x) / 2;
          pathStr += `C ${{xc}},${{botPts[j].y}} ${{xc}},${{botPts[j-1].y}} ${{botPts[j-1].x}},${{botPts[j-1].y}} `;
        }}
        pathStr += 'Z';

        pathsHtml += `<path d="${{pathStr}}" fill="${{it.color}}" fill-opacity="${{opacity}}" stroke="${{it.color}}" stroke-width="1" class="stream-path" data-item-idx="${{i}}" />`;
      }}

      // Scrubber line
      const scrubberHtml = `<line id="scrubberLine" x1="0" y1="${{padT}}" x2="0" y2="${{H - padB}}" stroke="#38BDF8" stroke-width="2" stroke-dasharray="4,4" class="hidden" />`;

      svg.innerHTML = `<g id="streamPanZoomGroup">${{gridHtml}}${{pathsHtml}}${{scrubberHtml}}</g>`;
      if (typeof streamZoom !== 'undefined' && streamZoom) {{
        streamZoom.updateTransform(false);
      }}

      // Mouse Scrubbing on SVG
      svg.onmousemove = (e) => {{
        const rect = svg.getBoundingClientRect();
        const clientX = e.clientX - rect.left;
        const scaleX = 1400 / rect.width;
        const svgX = clientX * scaleX;

        if (svgX < padL || svgX > W - padR) {{
          chartTooltip.style.display = 'none';
          document.getElementById('scrubberLine').classList.add('hidden');
          return;
        }}

        // Snap to nearest decade
        const activeDecades = getActiveDecades();
        const dIdx = Math.max(0, Math.min(numD - 1, Math.round((svgX - padL) / xStep)));
        const snapX = padL + dIdx * xStep;
        const dName = activeDecades[dIdx];

        const scrubber = document.getElementById('scrubberLine');
        scrubber.setAttribute('x1', snapX);
        scrubber.setAttribute('x2', snapX);
        scrubber.classList.remove('hidden');

        // Identify target item from hover target or top item in that decade
        let targetItem = items[0];
        if (e.target && e.target.classList.contains('stream-path')) {{
          const idx = parseInt(e.target.dataset.itemIdx);
          targetItem = items[idx];
        }} else {{
          // Pick item with largest share in this decade
          let maxVal = -1;
          items.forEach(it => {{
            const v = it.decades[dName] ? it.decades[dName].count : 0;
            if (v > maxVal) {{
              maxVal = v;
              targetItem = it;
            }}
          }});
        }}

        const dInfo = targetItem.decades[dName] || {{ count: 0, pct: 0, lift: 0, top_author: '—', sample_poem: null }};

        document.getElementById('ttTitle').textContent = targetItem.title;
        document.getElementById('ttBadge').textContent = targetItem.code;
        document.getElementById('ttBadge').style.background = targetItem.color;
        document.getElementById('ttDecade').textContent = `${{dName}} (${{ERA_MAP[dName] || ''}})`;
        document.getElementById('ttValue').textContent = `${{dInfo.pct}}% (${{dInfo.count.toLocaleString()}} poems)`;
        document.getElementById('ttLift').textContent = `${{dInfo.lift.toFixed(2)}}x vs baseline`;
        document.getElementById('ttAuthor').textContent = dInfo.top_author;

        const smpEl = document.getElementById('ttSample');
        if (dInfo.sample_poem) {{
          smpEl.innerHTML = `<em>${{dInfo.sample_poem.title}}</em> · ${{dInfo.sample_poem.author}} (${{dInfo.sample_poem.year}})`;
          smpEl.style.display = 'block';
        }} else {{
          smpEl.style.display = 'none';
        }}

        chartTooltip.style.display = 'block';
        const ttW = chartTooltip.offsetWidth || 260;
        const ttLeft = Math.min(rect.width - ttW - 10, Math.max(10, (snapX / 1400) * rect.width - ttW / 2));
        chartTooltip.style.left = ttLeft + 'px';
        chartTooltip.style.top = '60px';
      }};

      svg.onmouseleave = () => {{
        chartTooltip.style.display = 'none';
        const scrubber = document.getElementById('scrubberLine');
        if (scrubber) scrubber.classList.add('hidden');
      }};

      // Render Legend
      renderLegend(items);
    }}

    function renderLegend(items) {{
      streamLegend.innerHTML = '';
      items.forEach(it => {{
        const chip = document.createElement('div');
        chip.className = 'legend-chip' + (soloTopicId !== null && soloTopicId !== it.id ? ' muted' : '');
        chip.innerHTML = `
          <span class="legend-dot" style="background: ${{it.color}};"></span>
          <span style="font-weight: 600; color: #FFFFFF;">${{it.code}}</span>
          <span style="color: var(--text-muted);">${{it.title}}</span>
        `;
        chip.onclick = () => {{
          if (soloTopicId === it.id) {{
            soloTopicId = null;
          }} else {{
            soloTopicId = it.id;
          }}
          renderStreamgraph();
        }};
        streamLegend.appendChild(chip);
      }});
    }}

    // RENDER VIEW 2: Heatmap Matrix
    function renderHeatmap() {{
      const items = getActiveItems();
      const activeDecades = getActiveDecades();
      heatmapHeaderRow.innerHTML = '<th class="th-topic">Thematic Tradition & Code</th><th>Total</th><th>Peak Era</th>' +
        activeDecades.map(d => `<th>${{d}}</th>`).join('');

      heatmapBody.innerHTML = '';

      items.forEach(it => {{
        const tr = document.createElement('tr');
        let cellsHtml = `
          <td class="td-topic">
            <div style="display: flex; align-items: center; gap: 8px;">
              <span class="legend-dot" style="background: ${{it.color}};"></span>
              <span><strong>${{it.code}}</strong>: ${{it.title}}</span>
            </div>
          </td>
          <td style="font-family: var(--font-mono); font-weight: 600;">${{it.total_poems.toLocaleString()}}</td>
          <td><span class="spark-peak-badge">${{it.peak_decade}}</span></td>
        `;

        activeDecades.forEach(d => {{
          const dData = it.decades[d] || {{ count: 0, pct: 0, lift: 0, top_author: '—' }};
          const lift = dData.lift;
          const cnt = dData.count;

          // Color scale
          let bg = 'rgba(15, 23, 42, 0.4)';
          let fg = '#64748B';
          if (lift >= 2.5) {{
            bg = '#DC2626';
            fg = '#FFFFFF';
          }} else if (lift >= 1.8) {{
            bg = '#EA580C';
            fg = '#FFFFFF';
          }} else if (lift >= 1.2) {{
            bg = '#D97706';
            fg = '#FFFFFF';
          }} else if (lift >= 0.7) {{
            bg = '#1E293B';
            fg = '#94A3B8';
          }} else if (cnt > 0) {{
            bg = '#0F172A';
            fg = '#475569';
          }}

          cellsHtml += `
            <td class="hm-cell" style="background: ${{bg}}; color: ${{fg}};" title="${{it.title}} in ${{d}}: ${{lift.toFixed(2)}}x lift (${{cnt}} poems, ${{dData.pct}}% share)\nTop Author: ${{dData.top_author}}">
              ${{lift > 0 ? lift.toFixed(1) + 'x' : '—'}}
            </td>
          `;
        }});

        tr.innerHTML = cellsHtml;
        heatmapBody.appendChild(tr);
      }});
    }}

    // RENDER VIEW 3: Small Multiples / Sparklines
    function renderSparklines() {{
      const items = getActiveItems();
      sparkGrid.innerHTML = '';

      items.forEach(it => {{
        const card = document.createElement('div');
        card.className = 'spark-card';
        card.style.setProperty('--topic-color', it.color);

        // Build mini sparkline SVG
        const activeDecades = getActiveDecades();
        const w = 300;
        const h = 70;
        const pts = [];
        let maxV = 0.01;
        activeDecades.forEach((d, idx) => {{
          const v = it.decades[d] ? it.decades[d][currentMetric] : 0;
          if (v > maxV) maxV = v;
          pts.push({{ x: (idx / (activeDecades.length - 1)) * w, v }});
        }});

        let pathD = `M 0,${{h}} `;
        pts.forEach(p => {{
          const y = h - (p.v / maxV) * (h - 8);
          pathD += `L ${{p.x}},${{y}} `;
        }});
        pathD += `L ${{w}},${{h}} Z`;

        let lineD = `M 0,${{h - (pts[0].v / maxV) * (h - 8)}} `;
        pts.forEach(p => {{
          const y = h - (p.v / maxV) * (h - 8);
          lineD += `L ${{p.x}},${{y}} `;
        }});

        const authStr = (it.top_authors || []).map(a => `${{a.author}} (${{a.count}})`).join(', ') || 'Various';

        card.innerHTML = `
          <div>
            <div class="spark-top">
              <div>
                <span style="font-family: var(--font-mono); font-size: 0.76rem; font-weight: 700; color: ${{it.color}};">${{it.code}}</span>
                <h3 class="spark-title">${{it.title}}</h3>
                ${{it.subtitle ? `<div style="font-size: 0.78rem; color: #cbd5e1; margin-top: 1px; margin-bottom: 3px; font-weight: 500;">${{it.subtitle}}</div>` : ''}}
                <div class="spark-meta">${{it.total_poems.toLocaleString()}} poems · Prior Pr: ${{it.prior.toFixed(4)}}</div>
              </div>
              <span class="spark-peak-badge">Peak: ${{it.peak_decade}} (${{it.max_lift.toFixed(1)}}x)</span>
            </div>

            <svg class="mini-spark" viewBox="0 0 ${{w}} ${{h}}">
              <path d="${{pathD}}" fill="${{it.color}}" fill-opacity="0.25" />
              <path d="${{lineD}}" fill="none" stroke="${{it.color}}" stroke-width="2" />
            </svg>
          </div>

          <div style="font-size: 0.76rem; color: var(--text-dim); border-top: 1px dashed var(--border-subtle); padding-top: 8px;">
            <strong style="color: var(--text-muted);">Top Poets:</strong> ${{authStr}}
          </div>
        `;
        sparkGrid.appendChild(card);
      }});
    }}

    // RENDER VIEW 4: Decade Dossier
    function renderDecadeDossier() {{
      decadeNavList.innerHTML = '';
      DECADES.forEach(d => {{
        const dInfo = DATA.decades_dossier[d] || {{ total_poems: 0 }};
        const item = document.createElement('div');
        item.className = 'decade-nav-item' + (d === selectedDecade ? ' active' : '');
        item.innerHTML = `
          <div>
            <strong style="color: #FFFFFF; font-size: 0.92rem;">${{d}}</strong>
            <div style="font-size: 0.74rem; color: var(--text-muted);">${{dInfo.era}}</div>
          </div>
          <span style="font-family: var(--font-mono); font-size: 0.8rem; color: var(--text-bright);">${{dInfo.total_poems}} poems</span>
        `;
        item.onclick = () => {{
          selectedDecade = d;
          renderDecadeDossier();
        }};
        decadeNavList.appendChild(item);
      }});

      const currD = DATA.decades_dossier[selectedDecade];
      if (!currD) return;

      // Extract top dominant and surging themes for this decade
      const activeItems = DATA[currentTier] || [];
      const sortedByShare = [...activeItems].sort((a, b) => {{
        const vA = a.decades[selectedDecade] ? a.decades[selectedDecade].pct : 0;
        const vB = b.decades[selectedDecade] ? b.decades[selectedDecade].pct : 0;
        return vB - vA;
      }}).slice(0, 4);

      const sortedByLift = [...activeItems].filter(it => it.decades[selectedDecade] && it.decades[selectedDecade].count >= 2).sort((a, b) => {{
        const vA = a.decades[selectedDecade] ? a.decades[selectedDecade].lift : 0;
        const vB = b.decades[selectedDecade] ? b.decades[selectedDecade].lift : 0;
        return vB - vA;
      }}).slice(0, 4);

      const dominantHtml = sortedByShare.map(it => `
        <div style="display: flex; align-items: center; justify-content: space-between; padding: 6px 0; border-bottom: 1px solid var(--border-subtle); font-size: 0.84rem;">
          <div><strong style="color: ${{it.color}};">${{it.code}}:</strong> ${{it.title}}</div>
          <span style="font-family: var(--font-mono); color: #FFFFFF;">${{it.decades[selectedDecade].pct}}% (${{it.decades[selectedDecade].count}} poems)</span>
        </div>
      `).join('');

      const surgingHtml = sortedByLift.map(it => `
        <div style="display: flex; align-items: center; justify-content: space-between; padding: 6px 0; border-bottom: 1px solid var(--border-subtle); font-size: 0.84rem;">
          <div><strong style="color: ${{it.color}};">${{it.code}}:</strong> ${{it.title}}</div>
          <span style="font-family: var(--font-mono); color: #F59E0B; font-weight: 700;">${{it.decades[selectedDecade].lift.toFixed(2)}}x lift</span>
        </div>
      `).join('');

      const poemsHtml = (currD.sample_poems || []).map(p => `
        <div style="background: var(--bg-surface); border: 1px solid var(--border-subtle); border-radius: var(--radius-sm); padding: 10px 14px; margin-bottom: 8px;">
          <div style="color: #FFFFFF; font-weight: 600; font-size: 0.9rem;">${{p.title}}</div>
          <div style="font-size: 0.78rem; color: var(--text-muted); margin-top: 2px;">
            ${{p.author}} (${{p.year}}) · <span style="color: var(--text-bright);">${{p.macro_title}}</span>
          </div>
        </div>
      `).join('');

      dossierCard.innerHTML = `
        <div style="display: flex; align-items: baseline; justify-content: space-between; border-bottom: 1px solid var(--border-subtle); padding-bottom: 14px; margin-bottom: 20px;">
          <div>
            <span class="hero-pretitle">${{currD.era}}</span>
            <h2 style="font-size: 1.8rem; font-weight: 800; color: #FFFFFF;">The ${{selectedDecade}}</h2>
          </div>
          <div style="text-align: right;">
            <div style="font-size: 1.6rem; font-weight: 800; font-family: var(--font-mono); color: var(--text-bright);">${{currD.total_poems.toLocaleString()}}</div>
            <div style="font-size: 0.78rem; color: var(--text-dim); text-transform: uppercase;">Poems (${{currD.corpus_share}}% of corpus)</div>
          </div>
        </div>

        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin-bottom: 24px;">
          <div>
            <h4 style="font-size: 0.82rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-bright); margin-bottom: 10px;">Dominant Traditions by Volume</h4>
            ${{dominantHtml}}
          </div>
          <div>
            <h4 style="font-size: 0.82rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: #F59E0B; margin-bottom: 10px;">Historical Surges (Highest Lift)</h4>
            ${{surgingHtml}}
          </div>
        </div>

        <div>
          <h4 style="font-size: 0.82rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-bright); margin-bottom: 12px;">Canonical Exemplar Poems from ${{selectedDecade}}</h4>
          ${{poemsHtml}}
        </div>
      `;
    }}

    // MASTER RENDER
    function renderActiveView() {{
      document.getElementById('viewStream').classList.add('hidden');
      document.getElementById('viewHeatmap').classList.add('hidden');
      document.getElementById('viewSparklines').classList.add('hidden');
      document.getElementById('viewDossier').classList.add('hidden');

      if (currentView === 'stream') {{
        document.getElementById('viewStream').classList.remove('hidden');
        renderStreamgraph();
      }} else if (currentView === 'heatmap') {{
        document.getElementById('viewHeatmap').classList.remove('hidden');
        renderHeatmap();
      }} else if (currentView === 'sparklines') {{
        document.getElementById('viewSparklines').classList.remove('hidden');
        renderSparklines();
      }} else if (currentView === 'dossier') {{
        document.getElementById('viewDossier').classList.remove('hidden');
        renderDecadeDossier();
      }}
    }}

    // Event Handlers
    document.querySelectorAll('#tierBtnGroup button').forEach(b => {{
      b.onclick = () => {{
        document.querySelectorAll('#tierBtnGroup button').forEach(x => x.classList.remove('active'));
        b.classList.add('active');
        currentTier = b.dataset.tier;
        soloTopicId = null;
        renderActiveView();
      }};
    }});

    document.querySelectorAll('#viewBtnGroup button').forEach(b => {{
      b.onclick = () => {{
        document.querySelectorAll('#viewBtnGroup button').forEach(x => x.classList.remove('active'));
        b.classList.add('active');
        currentView = b.dataset.view;
        renderActiveView();
      }};
    }});

    document.querySelectorAll('#metricBtnGroup button').forEach(b => {{
      b.onclick = () => {{
        document.querySelectorAll('#metricBtnGroup button').forEach(x => x.classList.remove('active'));
        b.classList.add('active');
        currentMetric = b.dataset.metric;
        renderActiveView();
      }};
    }});

    document.getElementById('temporalSearch').oninput = (e) => {{
      currentSearch = e.target.value.trim();
      renderActiveView();
    }};

    document.getElementById('temporalSort').onchange = (e) => {{
      currentSort = e.target.value;
      renderActiveView();
    }};

    document.getElementById('streamSoloResetBtn').onclick = () => {{
      soloTopicId = null;
      renderStreamgraph();
    }};

    window.addEventListener('resize', () => {{
      if (currentView === 'stream') renderStreamgraph();
    }});

    // Streamgraph Pan-Zoom Controller
    class StreamZoom {{
      constructor() {{
        this.container = document.getElementById('streamContainer');
        this.badge = document.getElementById('streamZoomBadge');
        this.scale = 1.0;
        this.tx = 0;
        this.ty = 0;
        this.isDragging = false;
        this.startX = 0;
        this.startY = 0;
        this.minScale = 0.5;
        this.maxScale = 6.0;

        if (!this.container) return;
        this.initEvents();
      }}

      getGroup() {{
        return document.getElementById('streamPanZoomGroup');
      }}

      updateTransform(smooth = false) {{
        const g = this.getGroup();
        if (!g) return;
        g.style.transition = smooth ? 'transform 0.25s ease-out' : 'none';
        g.style.transform = `translate(${{this.tx}}px, ${{this.ty}}px) scale(${{this.scale}})`;
        g.style.transformOrigin = '700px 240px';
        if (this.badge) this.badge.textContent = Math.round(this.scale * 100) + '%';
      }}

      zoomAt(factor) {{
        const oldScale = this.scale;
        let newScale = Math.min(Math.max(this.scale * factor, this.minScale), this.maxScale);
        if (newScale === oldScale) return;
        this.scale = newScale;
        this.updateTransform(false);
      }}

      zoomIn() {{ this.zoomAt(1.25); }}
      zoomOut() {{ this.zoomAt(0.8); }}
      reset() {{
        this.scale = 1.0;
        this.tx = 0;
        this.ty = 0;
        this.updateTransform(true);
      }}

      initEvents() {{
        this.container.addEventListener('wheel', (e) => {{
          e.preventDefault();
          const factor = e.deltaY < 0 ? 1.12 : 0.89;
          this.zoomAt(factor);
        }}, {{ passive: false }});

        this.container.addEventListener('mousedown', (e) => {{
          if (e.button !== 0) return;
          this.isDragging = true;
          this.startX = e.clientX - this.tx;
          this.startY = e.clientY - this.ty;
        }});

        window.addEventListener('mousemove', (e) => {{
          if (!this.isDragging) return;
          this.tx = e.clientX - this.startX;
          this.ty = e.clientY - this.startY;
          this.updateTransform(false);
        }});

        window.addEventListener('mouseup', () => {{
          this.isDragging = false;
        }});
      }}
    }}

    let streamZoom;

    window.addEventListener('DOMContentLoaded', () => {{
      streamZoom = new StreamZoom();
    }});

    function openGlossaryTerm(term) {{
      if (window.parent && window.parent !== window) {{
        window.parent.postMessage({{ type: 'OPEN_GLOSSARY', term: term || null }}, '*');
      }}
    }}

    window.addEventListener('keydown', (e) => {{
      if ((e.key === 'g' || e.key === 'G') && !['INPUT', 'SELECT', 'TEXTAREA'].includes(document.activeElement.tagName)) {{
        openGlossaryTerm('Lift');
      }}
    }});

    // Initial load
    renderActiveView();
  </script>

  <!-- Footer -->
  <footer class="page-footer">
    <div class="container">
      <p>
        <strong>English Poetry Pipeline</strong> · Multiscale Longitudinal Dynamics (1798–1929) · Distance Cut <em>d</em><sub>cut</sub> = 0.61
      </p>
      <p style="margin-top: 6px;">
        Catalogs serialized at <a href="file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_decadal_trends.csv">two_tier_decadal_trends.csv</a> · <a href="file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_submacro_catalog.csv">two_tier_submacro_catalog.csv</a> · <a href="file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_detailed_catalog.csv">two_tier_detailed_catalog.csv</a>
      </p>
    </div>
  </footer>

</body>
</html>
"""
    return html_content


def main():
    args = parse_args()
    logger.info("Loading datasets from %s ...", args.data_dir)
    df, macro_cat, submacro_cat, facet_cat = load_datasets(args.data_dir)

    logger.info("Computing temporal matrices for Macros, Sub-Macros, and Facets across 14 decades...")
    payload = compute_temporal_payload(df, macro_cat, submacro_cat, facet_cat)
    logger.info("Computation complete. Ingested %d poems across %d decades.", payload["n_total"], len(payload["decades"]))

    logger.info("Rendering standalone interactive temporal HTML page...")
    html_output = render_html_page(payload)

    args.output_html.parent.mkdir(parents=True, exist_ok=True)
    with open(args.output_html, "w", encoding="utf-8") as f:
        f.write(html_output)
    logger.info("Saved Interactive Temporal HTML to %s (%d bytes)", args.output_html, len(html_output))

    if args.mirror_dir:
        mirror_path = args.mirror_dir / "poetry_topics_over_time.html"
        mirror_path.parent.mkdir(parents=True, exist_ok=True)
        with open(mirror_path, "w", encoding="utf-8") as f:
            f.write(html_output)
        logger.info("Mirrored Interactive Temporal HTML to %s", mirror_path)

    print("\n" + "=" * 65)
    print("INTERACTIVE TEMPORAL DYNAMICS HTML GENERATED")
    print(f"Output File: {args.output_html}")
    print(f"Mirror File: {args.mirror_dir / 'poetry_topics_over_time.html'}")
    print(f"Tiers Covered: {len(payload['macros'])} Macros, {len(payload['submacros'])} Sub-Macros, {len(payload['facets'])} Facets")
    print(f"Decades Covered: {len(payload['decades'])} (1790s–1920s)")
    print("=" * 65 + "\n")


if __name__ == "__main__":
    main()
