#!/usr/bin/env python3
"""
scripts/39_generate_semantic_landscape.py

Generates publication-quality 2D Continuous Semantic Landscape visualizations
for the English Poetry Topic Hierarchy (8,955 historical poems, 1798–1929):
1. High-resolution 300 DPI Matplotlib PNG (poetry_corpus_semantic_map.png)
   featuring density contours, glowing macro centroids, and canonical poem callouts.
2. Interactive standalone Plotly HTML dashboard (poetry_corpus_semantic_map.html)
   with hover tooltips, zoom/pan, and per-macro trace filtering.
"""

import html
import logging
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import umap

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("semantic_landscape")

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data/topics"
CACHE_DIR = ROOT / "data/cache"
OUTPUT_DIR = ROOT / "outputs/topic_discovery"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CATALOG_MACRO = DATA_DIR / "two_tier_macro_catalog.csv"
ASSIGN_PARQUET = DATA_DIR / "two_tier_assignments_all.parquet"
EMB_NPY_JINA = CACHE_DIR / "parsed_poems_embeddings_jina_v3.npy"
EMB_NPY_MINILM = CACHE_DIR / "parsed_poems_embeddings_minilm.npy"
METRICS_JSON = OUTPUT_DIR / "two_tier_metrics.json"
_embedding_model = pd.read_json(METRICS_JSON, typ="series").get("embedding_model", "") if METRICS_JSON.exists() else ""
if "minilm" in str(_embedding_model).lower():
    EMB_NPY = EMB_NPY_MINILM
    COORDS_NPY = CACHE_DIR / "umap_2d_embeddings_minilm.npy"
else:
    EMB_NPY = EMB_NPY_JINA if EMB_NPY_JINA.exists() else (CACHE_DIR / "parsed_poems_embeddings.npy")
    COORDS_NPY = CACHE_DIR / "umap_2d_embeddings_jina_v3.npy" if EMB_NPY == EMB_NPY_JINA else (CACHE_DIR / "umap_2d_embeddings.npy")

PNG_PATH = OUTPUT_DIR / "poetry_corpus_semantic_map.png"
SVG_PATH = OUTPUT_DIR / "poetry_corpus_semantic_map.svg"
HTML_PATH = OUTPUT_DIR / "poetry_corpus_semantic_map.html"

# Project Official 13-Macro Color Palette (1-based: M1..M13)
PALETTE = {
    1: "#E11D48",   # Rose Red: Epic Quest
    2: "#B45309",   # Amber/Brown: Colloquial Voices
    3: "#F97316",   # Orange: Liberty's Call
    4: "#9333EA",   # Purple: Roman Revival
    5: "#84CC16",   # Lime: Midwestern Reflections
    6: "#10B981",   # Emerald: Seasonal Solace
    7: "#0284C7",   # Sky Blue: Celestial Longing
    8: "#0D9488",   # Teal: Maritime Odyssey
    9: "#D946EF",   # Fuchsia: Domestic Masquerade
    10: "#EC4899",  # Pink: Ethereal Eros
    11: "#64748B",  # Slate: Mortal Longing
    12: "#EAB308",  # Gold: Celestial Harmony
    13: "#6366F1",  # Indigo: Heavenly Quest
}


def get_2d_coordinates(embeddings: np.ndarray) -> np.ndarray:
    if COORDS_NPY.exists():
        logger.info("Loading cached 2D UMAP coordinates from %s...", COORDS_NPY)
        return np.load(COORDS_NPY)

    logger.info("Computing 2D UMAP projection across %d poems (n_neighbors=25, min_dist=0.15)...", len(embeddings))
    reducer = umap.UMAP(
        n_neighbors=25,
        min_dist=0.15,
        metric="cosine",
        random_state=42,
    )
    coords = reducer.fit_transform(embeddings)
    np.save(COORDS_NPY, coords)
    logger.info("Saved 2D UMAP coordinates to %s.", COORDS_NPY)
    return coords


def generate_static_png(
    df: pd.DataFrame,
    coords: np.ndarray,
    macro_df: pd.DataFrame,
) -> None:
    logger.info("Rendering static 300 DPI Semantic Landscape figure...")
    fig, ax = plt.subplots(figsize=(22, 14), dpi=300)

    fig.patch.set_facecolor("#0F172A")  # Dark slate background
    ax.set_facecolor("#1E293B")        # Surface slate background

    df["x"] = coords[:, 0]
    df["y"] = coords[:, 1]

    # Plot base points by macro pillar
    macro_centroids_2d = {}
    for mid in range(len(macro_df)):
        m_pts = df[df["primary_macro_id"] == mid]
        if m_pts.empty:
            continue
        col = PALETTE.get(mid, "#38BDF8")
        ax.scatter(
            m_pts["x"],
            m_pts["y"],
            c=col,
            alpha=0.45,
            s=18,
            edgecolors="none",
            label=f"M{mid}",
            zorder=3,
        )
        # Compute 2D median centroid
        cx, cy = np.median(m_pts["x"]), np.median(m_pts["y"])
        macro_centroids_2d[mid] = (cx, cy)

    # Plot glowing star markers and short title labels at centroids
    for _, mr in macro_df.iterrows():
        mid = int(mr["macro_id"])
        if mid not in macro_centroids_2d:
            continue
        cx, cy = macro_centroids_2d[mid]
        col = PALETTE.get(mid, "#38BDF8")
        stitle = str(mr["macro_short_title"]).strip() if ("macro_short_title" in mr and pd.notna(mr["macro_short_title"])) else str(mr["macro_title"])

        # Glowing outer halo
        ax.scatter(cx, cy, s=360, color=col, alpha=0.3, zorder=6, edgecolors="none")
        ax.scatter(cx, cy, s=180, color=col, alpha=0.6, zorder=7, edgecolors="none")
        # Star marker
        ax.scatter(cx, cy, s=80, marker="*", color="#FFFFFF", zorder=8, edgecolors="none")

        # Label callout
        ax.annotate(
            f"M{mid}: {stitle}\n({mr['poem_count']} poems)",
            xy=(cx, cy),
            xytext=(cx, cy + 0.35),
            fontsize=8.5,
            fontweight="bold",
            color="#FFFFFF",
            ha="center",
            va="bottom",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#0F172A", edgecolor=col, linewidth=1.5, alpha=0.9),
            zorder=10,
        )

    # Annotate key canonical poems across the landscape
    canonical_exemplars = [
        ("Song of Myself", "Walt Whitman"),
        ("Spoon River", "Edgar Lee Masters"),
        ("Childe Harold", "Lord Byron"),
        ("Aurora Leigh", "Elizabeth Barrett Browning"),
        ("Endymion", "John Keats"),
        ("The Raven", "Edgar Allan Poe"),
        ("The Cenci", "Percy Bysshe Shelley"),
        ("The Code", "Robert Frost"),
        ("The Shooting of Dan McGrew", "Robert W. Service"),
    ]

    for title_sub, auth in canonical_exemplars:
        matches = df[df["poem_title"].str.contains(title_sub, case=False, na=False) & df["author"].str.contains(auth, case=False, na=False)]
        if not matches.empty:
            p_row = matches.iloc[0]
            px, py = p_row["x"], p_row["y"]
            ax.scatter(px, py, s=70, facecolor="#FACC15", edgecolor="#000000", linewidth=1.2, zorder=9)
            ax.annotate(
                f"★ {p_row['poem_title'][:25]} ({p_row['author'].split()[-1]})",
                xy=(px, py),
                xytext=(px + 0.2, py - 0.25),
                fontsize=7.5,
                fontstyle="italic",
                color="#FEF08A",
                bbox=dict(boxstyle="square,pad=0.2", facecolor="#1E293B", edgecolor="#CA8A04", alpha=0.85),
                arrowprops=dict(arrowstyle="->", color="#FACC15", lw=0.8),
                zorder=10,
            )

    ax.set_title(
        "2D Continuous Semantic Landscape of Historical English Poetry (1798–1929)\nUMAP Manifold Projection of 8,955 Poems Partitioned into 13 Emergent Macro Pillars",
        fontsize=16,
        fontweight="bold",
        color="#F8FAFC",
        pad=18,
    )
    ax.set_xlabel("UMAP Dimension 1", fontsize=12, fontweight="bold", color="#F8FAFC", labelpad=10)
    ax.set_ylabel("UMAP Dimension 2", fontsize=12, fontweight="bold", color="#F8FAFC", labelpad=10)
    ax.tick_params(colors="#94A3B8")
    ax.grid(color="#334155", linestyle=":", linewidth=0.6, alpha=0.5)

    # Custom legend (placed outside the graph on the right side)
    legend_elements = []
    for _, mr in macro_df.sort_values("macro_id").iterrows():
        mid = int(mr["macro_id"])
        title_label = str(mr["macro_short_title"]).strip() if ("macro_short_title" in mr and pd.notna(mr["macro_short_title"])) else str(mr["macro_title"])
        legend_elements.append(mpatches.Patch(color=PALETTE.get(mid, "#38BDF8"), label=f"M{mid}: {title_label}"))
    leg = ax.legend(
        handles=legend_elements,
        loc="center left",
        bbox_to_anchor=(1.01, 0.5),
        ncol=1,
        frameon=True,
        facecolor="#0F172A",
        edgecolor="#475569",
        fontsize=8.5,
        title="13 Macro Thematic Pillars",
        title_fontsize=9.5,
    )
    plt.setp(leg.get_title(), color="#F8FAFC", fontweight="bold")
    for text in leg.get_texts():
        text.set_color("#E2E8F0")

    plt.subplots_adjust(left=0.06, right=0.76, top=0.92, bottom=0.08)
    logger.info("Saving PNG map to %s...", PNG_PATH)
    fig.savefig(PNG_PATH, dpi=300, facecolor=fig.get_facecolor(), edgecolor="none")
    logger.info("Saving vector SVG map to %s...", SVG_PATH)
    fig.savefig(SVG_PATH, format="svg", facecolor=fig.get_facecolor(), edgecolor="none")
    # Mirror SVG to DATA_DIR
    (DATA_DIR / "poetry_corpus_semantic_map.svg").write_text(SVG_PATH.read_text(encoding="utf-8"), encoding="utf-8")
    plt.close(fig)


def generate_interactive_html(
    df: pd.DataFrame,
    coords: np.ndarray,
    macro_df: pd.DataFrame,
) -> None:
    logger.info("Rendering interactive Plotly Semantic Landscape dashboard...")
    df["x"] = coords[:, 0]
    df["y"] = coords[:, 1]

    fig = go.Figure()

    # Add each Macro as a separate interactive trace
    for mid, mr in macro_df.sort_values("macro_id").iterrows():
        mid = int(mr["macro_id"])
        stitle = str(mr["macro_short_title"]).strip() if ("macro_short_title" in mr and pd.notna(mr["macro_short_title"])) else str(mr["macro_title"])
        col = PALETTE.get(mid, "#38BDF8")
        m_df = df[df["primary_macro_id"] == mid]

        if m_df.empty:
            continue

        hover_texts = []
        for _, r in m_df.iterrows():
            snip = html.escape(str(r["poem_text"])[:140].replace("\n", " ").strip())
            p_title = html.escape(str(r["poem_title"]))
            p_author = html.escape(str(r["author"]))
            p_year = str(r["first_publication_year"]) if pd.notna(r["first_publication_year"]) else ""
            f_title = html.escape(str(r.get("primary_facet_short_title", "")))
            f_prob = float(r.get("primary_macro_probability", 0.5))

            hover_texts.append(
                f"<b>{p_title}</b><br>"
                f"Author: {p_author} ({p_year})<br>"
                f"Macro: M{mid} {stitle} (Prob: {f_prob:.3f})<br>"
                f"Facet: {f_title}<br>"
                f"<i>\"{snip}...\"</i>"
            )

        fig.add_trace(
            go.Scattergl(
                x=m_df["x"],
                y=m_df["y"],
                mode="markers",
                name=f"M{mid}: {stitle} ({len(m_df)})",
                marker=dict(
                    size=4.5,
                    color=col,
                    opacity=0.65,
                ),
                text=hover_texts,
                hoverinfo="text",
            )
        )

    # Layout styling for publication-grade dark dashboard
    fig.update_layout(
        title=dict(
            text="Interactive Continuous Semantic Landscape of Historical English Poetry (1798–1929)<br><sup>UMAP Projection of 8,955 Poems Partitioned into 13 Emergent Macro Pillars (Hover to inspect, Click legend to filter)</sup>",
            font=dict(size=18, color="#F8FAFC", family="Inter, system-ui, sans-serif"),
            x=0.03,
            y=0.96,
        ),
        paper_bgcolor="#0F172A",
        plot_bgcolor="#1E293B",
        hovermode="closest",
        margin=dict(r=260, t=80, b=50, l=50),
        legend=dict(
            title=dict(text="<b>Macro Thematic Pillars</b>", font=dict(color="#F8FAFC", size=12)),
            font=dict(color="#E2E8F0", size=11),
            bgcolor="rgba(15, 23, 42, 0.9)",
            bordercolor="#475569",
            borderwidth=1,
            x=1.02,
            y=1.0,
            xanchor="left",
            yanchor="top",
        ),
        xaxis=dict(
            title=dict(text="UMAP Dimension 1", font=dict(color="#CBD5E1", size=12)),
            gridcolor="#334155",
            zerolinecolor="#475569",
            tickfont=dict(color="#94A3B8"),
        ),
        yaxis=dict(
            title=dict(text="UMAP Dimension 2", font=dict(color="#CBD5E1", size=12)),
            gridcolor="#334155",
            zerolinecolor="#475569",
            tickfont=dict(color="#94A3B8"),
        ),
    )

    logger.info("Saving Interactive HTML to %s (fully self-contained, zero CDN dependencies)...", HTML_PATH)
    fig.write_html(str(HTML_PATH), include_plotlyjs=True)
    mirror_path = DATA_DIR / "poetry_corpus_semantic_map.html"
    fig.write_html(str(mirror_path), include_plotlyjs=True)
    logger.info("Semantic Landscape visualizations complete (mirrored to %s).", mirror_path)


def main():
    macro_df = pd.read_csv(CATALOG_MACRO)
    assign_df = pd.read_parquet(ASSIGN_PARQUET)
    embeddings = np.load(EMB_NPY)

    coords = get_2d_coordinates(embeddings)
    generate_static_png(assign_df, coords, macro_df)
    generate_interactive_html(assign_df, coords, macro_df)


if __name__ == "__main__":
    main()
