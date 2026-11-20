#!/usr/bin/env python3
"""
scripts/41_generate_sunburst_hierarchy.py

Generates an interactive Hierarchical Sunburst and Treemap visualization
for the English Poetry Topic Hierarchy (Corpus -> 13 Macros -> 30 Sub-Macros -> 45 Facets):
- Allows users to explore the proportional volume of historical genres at every level.
- Features smooth zoomable drill-down navigation (click to zoom into any Macro or Sub-Macro).
- Provides an instant toggle between Sunburst (radial) and Treemap (nested rectangles).
- Outputs standalone HTML to outputs/topic_discovery/poetry_sunburst_hierarchy.html.
"""

import html
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Tuple

import pandas as pd
import plotly.graph_objects as go

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("sunburst_generator")

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data/topics"
OUTPUT_DIR = ROOT / "outputs/topic_discovery"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CATALOG_MACRO = DATA_DIR / "two_tier_macro_catalog.csv"
CATALOG_SUBMACRO = DATA_DIR / "two_tier_submacro_catalog.csv"
CATALOG_FACET = DATA_DIR / "two_tier_detailed_catalog.csv"

HTML_PATH = OUTPUT_DIR / "poetry_sunburst_hierarchy.html"

# Project Official 13-Macro Color Palette
PALETTE = {
    0: "#E11D48",   # Rose Red: Epic Quest
    1: "#B45309",   # Amber/Brown: Colloquial Voices
    2: "#F97316",   # Orange: Liberty's Call
    3: "#9333EA",   # Purple: Roman Revival
    4: "#84CC16",   # Lime: Midwestern Reflections
    5: "#10B981",   # Emerald: Seasonal Solace
    6: "#0284C7",   # Sky Blue: Celestial Longing
    7: "#0D9488",   # Teal: Maritime Odyssey
    8: "#D946EF",   # Fuchsia: Domestic Masquerade
    9: "#EC4899",   # Pink: Ethereal Eros
    10: "#64748B",  # Slate: Mortal Longing
    11: "#EAB308",  # Gold: Celestial Harmony
    12: "#6366F1",  # Indigo: Heavenly Quest
}


def build_hierarchy_records() -> Tuple[List[str], List[str], List[str], List[int], List[str], List[str]]:
    macro_df = pd.read_csv(CATALOG_MACRO)
    submacro_df = pd.read_csv(CATALOG_SUBMACRO)
    facet_df = pd.read_csv(CATALOG_FACET)

    ids = ["Root"]
    labels = ["English Poetry<br>Corpus (8,955)"]
    parents = [""]
    values = [8955]
    colors = ["#0F172A"]
    hover_texts = ["<b>English Poetry Corpus</b><br>Total Poems: 8,955 (1798–1929)"]

    # Level 1: 13 Macro Pillars
    for _, mr in macro_df.sort_values("macro_id").iterrows():
        mid = int(mr["macro_id"])
        stitle = str(mr["macro_short_title"]).strip() if pd.notna(mr.get("macro_short_title")) else str(mr["macro_title"])
        subtitle = str(mr.get("macro_subtitle", ""))
        cnt = int(mr["poem_count"])
        pct = float(mr.get("percentage", cnt / 8955 * 100))
        col = PALETTE.get(mid, "#38BDF8")

        m_id_str = f"M{mid}"
        ids.append(m_id_str)
        labels.append(f"<b>M{mid}: {stitle}</b>")
        parents.append("Root")
        values.append(cnt)
        colors.append(col)
        hover_texts.append(
            f"<b>Macro {mid}: {stitle}</b><br>"
            f"<i>{subtitle}</i><br>"
            f"Poem Count: {cnt:,} ({pct:.1f}% of corpus)<br>"
            f"Prior Pr: {float(mr['corpus_prior_probability']):.4f}<br>"
            f"Keywords: {str(mr.get('top_keywords', ''))[:50]}..."
        )

    # Level 2: 30 Sub-Macros
    facet_to_sub = {}
    for _, sr in submacro_df.iterrows():
        sid = str(sr["submacro_id"])
        mid = int(sr["parent_macro_id"])
        stitle = str(sr["submacro_short_title"]).strip() if pd.notna(sr.get("submacro_short_title")) else str(sr["submacro_title"])
        subtitle = str(sr.get("submacro_subtitle", ""))
        cnt = int(sr["poem_count"])
        col = PALETTE.get(mid, "#38BDF8")

        # Map constituent facets
        raw_fids = str(sr["facet_ids"]).split(",")
        for f in raw_fids:
            if f.strip().isdigit():
                facet_to_sub[int(f.strip())] = sid

        ids.append(sid)
        labels.append(f"{sid}: {stitle}")
        parents.append(f"M{mid}")
        values.append(cnt)
        colors.append(col)
        hover_texts.append(
            f"<b>Sub-Macro {sid}: {stitle}</b><br>"
            f"<i>{subtitle}</i><br>"
            f"Poem Count: {cnt:,}<br>"
            f"Facets: {sr['facet_ids']}<br>"
            f"Key Exemplars: {str(sr.get('key_exemplars', ''))}"
        )

    # Level 3: 45 Granular Facets
    for _, fr in facet_df.iterrows():
        fid = int(fr["facet_id"])
        mid = int(fr["parent_macro_id"])
        stitle = str(fr["short_title"]).strip() if pd.notna(fr.get("short_title")) else f"Facet {fid}"
        subtitle = str(fr.get("subtitle", ""))
        cnt = int(fr["poem_count"])
        pct = float(fr.get("percentage", cnt / 8955 * 100))
        col = PALETTE.get(mid, "#38BDF8")

        parent_sid = facet_to_sub.get(fid, f"M{mid}")

        fid_str = f"F{fid}"
        ids.append(fid_str)
        labels.append(f"F{fid}: {stitle}")
        parents.append(parent_sid)
        values.append(cnt)
        colors.append(col)
        hover_texts.append(
            f"<b>Facet {fid}: {stitle}</b><br>"
            f"<i>{subtitle}</i><br>"
            f"Poems: {cnt:,} ({pct:.1f}%)<br>"
            f"Category: {fr.get('category_type', 'thematic_motif')}<br>"
            f"Keywords: {str(fr.get('top_keywords', ''))[:60]}...<br>"
            f"Rationale: {str(fr.get('rationale', ''))[:100]}..."
        )

    return ids, labels, parents, values, colors, hover_texts


def generate_sunburst_and_treemap() -> None:
    logger.info("Building multi-tier hierarchy records for Sunburst & Treemap...")
    ids, labels, parents, values, colors, hover_texts = build_hierarchy_records()

    # Create figure with 2 subplots (Sunburst & Treemap)
    fig = go.Figure()

    # Trace 1: Sunburst
    fig.add_trace(
        go.Sunburst(
            ids=ids,
            labels=labels,
            parents=parents,
            values=values,
            branchvalues="total",
            marker=dict(
                colors=colors,
                line=dict(color="#0F172A", width=1.5),
            ),
            hovertext=hover_texts,
            hoverinfo="text",
            insidetextorientation="radial",
            name="Sunburst",
            visible=True,
        )
    )

    # Trace 2: Treemap
    fig.add_trace(
        go.Treemap(
            ids=ids,
            labels=labels,
            parents=parents,
            values=values,
            branchvalues="total",
            marker=dict(
                colors=colors,
                line=dict(color="#0F172A", width=1.5),
            ),
            hovertext=hover_texts,
            hoverinfo="text",
            name="Treemap",
            visible=False,
        )
    )

    # Updatemenus: Toggle between Sunburst and Treemap
    updatemenus = [
        dict(
            type="buttons",
            direction="left",
            active=0,
            x=0.03,
            y=1.06,
            bgcolor="#1E293B",
            bordercolor="#475569",
            font=dict(color="#F8FAFC", size=12),
            buttons=[
                dict(
                    label="Radial Sunburst View",
                    method="update",
                    args=[{"visible": [True, False]}, {"title": "Interactive Radial Sunburst Partitioning (Click any ring segment to zoom in, center to zoom out)"}],
                ),
                dict(
                    label="Nested Treemap View",
                    method="update",
                    args=[{"visible": [False, True]}, {"title": "Interactive Nested Treemap Partitioning (Click any tile to zoom in, top bar to zoom out)"}],
                ),
            ],
        )
    ]

    fig.update_layout(
        title=dict(
            text="Interactive Proportional Taxonomy Partitioning of English Poetry (1798–1929)<br><sup>Click any ring segment to zoom in / click center to zoom out. Toggle between Sunburst and Treemap layouts.</sup>",
            font=dict(size=17, color="#F8FAFC", family="Inter, system-ui, sans-serif"),
            x=0.03,
            y=0.96,
        ),
        paper_bgcolor="#0F172A",
        plot_bgcolor="#1E293B",
        margin=dict(t=100, l=40, r=40, b=40),
        updatemenus=updatemenus,
    )

    logger.info("Saving Sunburst & Treemap HTML to %s...", HTML_PATH)
    fig.write_html(str(HTML_PATH), include_plotlyjs="cdn")
    logger.info("Sunburst & Treemap visualization complete.")


def main():
    generate_sunburst_and_treemap()


if __name__ == "__main__":
    main()
