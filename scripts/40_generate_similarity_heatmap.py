#!/usr/bin/env python3
"""
scripts/40_generate_similarity_heatmap.py

Generates publication-grade Cosine Similarity & Affinity Heatmaps for the English Poetry Topic Hierarchy:
- Panel A: 13x13 Macro Thematic Pillar Cosine Similarity Matrix with exact numerical values and biclustered dendrogram.
- Panel B: 45x45 Granular Facets Cosine Affinity Matrix partitioned along the block diagonal by Parent Macro.
Outputs:
- outputs/topic_discovery/macro_similarity_heatmap.png (300 DPI)
- outputs/topic_discovery/macro_similarity_heatmap.svg (Scalable Vector XML)
"""

import logging
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics.pairwise import cosine_similarity

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("similarity_heatmap")

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data/topics"
OUTPUT_DIR = ROOT / "outputs/topic_discovery"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CATALOG_MACRO = DATA_DIR / "two_tier_macro_catalog.csv"
CATALOG_FACET = DATA_DIR / "two_tier_detailed_catalog.csv"
ASSIGN_PARQUET = DATA_DIR / "two_tier_assignments_all.parquet"
EMB_NPY_JINA = ROOT / "data/cache/parsed_poems_embeddings_jina_v3.npy"
EMB_NPY_MINILM = ROOT / "data/cache/parsed_poems_embeddings_minilm.npy"
METRICS_JSON = ROOT / "outputs/topic_discovery/two_tier_metrics.json"
_embedding_model = pd.read_json(METRICS_JSON, typ="series").get("embedding_model", "") if METRICS_JSON.exists() else ""
if "minilm" in str(_embedding_model).lower():
    EMB_NPY = EMB_NPY_MINILM
else:
    EMB_NPY = EMB_NPY_JINA if EMB_NPY_JINA.exists() else ROOT / "data/cache/parsed_poems_embeddings.npy"

PNG_PATH = OUTPUT_DIR / "macro_similarity_heatmap.png"
SVG_PATH = OUTPUT_DIR / "macro_similarity_heatmap.svg"

# Project Official 13-Macro Color Palette
PALETTE = {
    1: "#E11D48",   # Rose Red
    2: "#B45309",   # Amber/Brown
    3: "#F97316",   # Orange
    4: "#9333EA",   # Purple
    5: "#84CC16",   # Lime
    6: "#10B981",   # Emerald
    7: "#0284C7",   # Sky Blue
    8: "#0D9488",   # Teal
    9: "#D946EF",   # Fuchsia
    10: "#EC4899",  # Pink
    11: "#64748B",  # Slate
    12: "#EAB308",  # Gold
    13: "#6366F1",  # Indigo
}


def compute_centroids(
    assign_df: pd.DataFrame,
    embeddings: np.ndarray,
    macro_df: pd.DataFrame,
    facet_df: pd.DataFrame,
) -> Tuple[np.ndarray, np.ndarray, List[str], List[str]]:
    # 1. Macro centroids
    macro_centroids = []
    macro_labels = []
    for _, r in macro_df.sort_values("macro_id").iterrows():
        mid = int(r["macro_id"])
        stitle = str(r["macro_short_title"]).strip() if pd.notna(r.get("macro_short_title")) else str(r["macro_title"])
        macro_labels.append(f"M{mid}: {stitle}")

        idx = assign_df[assign_df["primary_macro_id"] == mid].index
        c = np.mean(embeddings[idx], axis=0) if len(idx) > 0 else np.zeros(embeddings.shape[1])
        c = c / (np.linalg.norm(c) + 1e-9)
        macro_centroids.append(c)
    macro_centroids = np.array(macro_centroids)

    # 2. Facet centroids (grouped by parent macro for block diagonal ordering)
    facet_centroids = []
    facet_labels = []
    sorted_facets = facet_df.sort_values(by=["parent_macro_id", "facet_id"])
    for _, r in sorted_facets.iterrows():
        fid = int(r["facet_id"])
        mid = int(r["parent_macro_id"])
        stitle = str(r["short_title"]).strip() if pd.notna(r.get("short_title")) else f"Facet {fid}"
        facet_labels.append(f"F{fid} (M{mid}): {stitle}")

        idx = assign_df[assign_df["primary_facet_id"] == fid].index
        c = np.mean(embeddings[idx], axis=0) if len(idx) > 0 else np.zeros(embeddings.shape[1])
        c = c / (np.linalg.norm(c) + 1e-9)
        facet_centroids.append(c)
    facet_centroids = np.array(facet_centroids)

    return macro_centroids, facet_centroids, macro_labels, facet_labels


def generate_heatmap_figure(
    macro_sim: np.ndarray,
    facet_sim: np.ndarray,
    macro_labels: List[str],
    facet_labels: List[str],
) -> None:
    logger.info("Rendering composite 300 DPI Similarity Heatmap figure...")
    fig = plt.figure(figsize=(26, 12), dpi=300)
    fig.patch.set_facecolor("#0F172A")

    # Grid layout: 1 row, 2 columns with unequal width
    gs = fig.add_gridspec(1, 2, width_ratios=[1.1, 1.2], wspace=0.28)

    # -------------------------------------------------------------
    # Panel A: 13x13 Macro Pillars Similarity Heatmap
    # -------------------------------------------------------------
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor("#1E293B")

    # Mask upper triangle for clean triangular display, or show full matrix
    cmap_macro = sns.color_palette("mako", as_cmap=True)

    sns.heatmap(
        macro_sim,
        annot=True,
        fmt=".2f",
        cmap=cmap_macro,
        vmin=0.35,
        vmax=1.0,
        square=True,
        xticklabels=macro_labels,
        yticklabels=macro_labels,
        cbar_kws={"label": "Cosine Similarity S(M_i, M_j)", "shrink": 0.78},
        ax=ax1,
        linewidths=0.6,
        linecolor="#0F172A",
    )

    ax1.set_title(
        "Panel A: Macro Thematic Pillar Inter-Affinity Matrix (13x13)\nPairwise Centroid Cosine Similarities Across All Historical Traditions",
        fontsize=13,
        fontweight="bold",
        color="#F8FAFC",
        pad=15,
    )
    ax1.tick_params(axis="x", rotation=45, labelsize=8.5, colors="#CBD5E1")
    ax1.tick_params(axis="y", rotation=0, labelsize=8.5, colors="#CBD5E1")

    # Color tick labels by macro palette
    for idx, (x_lbl, y_lbl) in enumerate(zip(ax1.get_xticklabels(), ax1.get_yticklabels())):
        col = PALETTE.get(idx + 1, "#38BDF8")
        x_lbl.set_color(col)
        x_lbl.set_fontweight("bold")
        y_lbl.set_color(col)
        y_lbl.set_fontweight("bold")

    # -------------------------------------------------------------
    # Panel B: 45x45 Granular Facets Block-Diagonal Matrix
    # -------------------------------------------------------------
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_facecolor("#1E293B")

    cmap_facet = sns.color_palette("rocket", as_cmap=True)

    sns.heatmap(
        facet_sim,
        annot=False,
        cmap=cmap_facet,
        vmin=0.20,
        vmax=1.0,
        square=True,
        xticklabels=facet_labels,
        yticklabels=facet_labels,
        cbar_kws={"label": "Cosine Similarity S(F_i, F_j)", "shrink": 0.78},
        ax=ax2,
        linewidths=0.2,
        linecolor="#0F172A",
    )

    n_facets = len(facet_labels)
    ax2.set_title(
        f"Panel B: {n_facets} Granular Facets High-Resolution Affinity Matrix\nGrouped by Parent Macro Pillar to Reveal Block-Diagonal Cohesion",
        fontsize=13,
        fontweight="bold",
        color="#F8FAFC",
        pad=15,
    )
    ax2.tick_params(axis="x", rotation=90, labelsize=6.5, colors="#CBD5E1")
    ax2.tick_params(axis="y", rotation=0, labelsize=6.5, colors="#CBD5E1")

    # Adjust colorbar text color
    for cbar_ax in fig.axes:
        if cbar_ax not in (ax1, ax2):
            cbar_ax.yaxis.label.set_color("#F8FAFC")
            cbar_ax.tick_params(colors="#CBD5E1")

    plt.suptitle(
        "Mathematical Semantic Topology & Cross-Tradition Affinities in English Poetry (1798–1929)",
        fontsize=16,
        fontweight="bold",
        color="#FFFFFF",
        y=0.98,
    )

    logger.info("Saving PNG heatmap to %s...", PNG_PATH)
    fig.savefig(PNG_PATH, dpi=300, facecolor=fig.get_facecolor(), edgecolor="none", bbox_inches="tight")
    logger.info("Saving SVG heatmap to %s...", SVG_PATH)
    fig.savefig(SVG_PATH, format="svg", facecolor=fig.get_facecolor(), edgecolor="none", bbox_inches="tight")
    plt.close(fig)

    # Post-process SVG to tag axis ticks with data-macro-id and data-facet-id
    logger.info("Tagging heatmap SVG elements with data-macro-id...")
    tag_heatmap_svg(SVG_PATH)
    data_svg_path = DATA_DIR / SVG_PATH.name
    data_svg_path.write_text(SVG_PATH.read_text(encoding="utf-8"), encoding="utf-8")
    logger.info("Similarity Heatmap visualizations complete.")


def tag_heatmap_svg(svg_path: Path) -> None:
    import re
    text = svg_path.read_text(encoding="utf-8")

    def repl_m(m):
        chunk = m.group(0)
        gid = m.group(2)
        mm = re.search(r'<!--\s*M(\d+):', chunk)
        if mm:
            mid = int(mm.group(1))
            return chunk.replace(f'<g id="{gid}"', f'<g id="{gid}" data-macro-id="{mid}"')
        return chunk

    def repl_f(m):
        chunk = m.group(0)
        gid = m.group(2)
        fm = re.search(r'<!--\s*F(\d+)\s*\(M(\d+)\):', chunk)
        if fm:
            fid = int(fm.group(1))
            mid = int(fm.group(2))
            return chunk.replace(f'<g id="{gid}"', f'<g id="{gid}" data-macro-id="{mid}" data-facet-id="{fid}"')
        return chunk

    text = re.sub(r'(<g id="([xy]tick_\d+)">[\s\S]*?<!--\s*M\d+:[\s\S]*?</g>\s*</g>)', repl_m, text)
    text = re.sub(r'(<g id="([xy]tick_\d+)">[\s\S]*?<!--\s*F\d+\s*\(M\d+\):[\s\S]*?</g>\s*</g>)', repl_f, text)
    svg_path.write_text(text, encoding="utf-8")


def main():
    macro_df = pd.read_csv(CATALOG_MACRO)
    facet_df = pd.read_csv(CATALOG_FACET)
    assign_df = pd.read_parquet(ASSIGN_PARQUET)
    embeddings = np.load(EMB_NPY)

    macro_centroids, facet_centroids, macro_labels, facet_labels = compute_centroids(
        assign_df, embeddings, macro_df, facet_df
    )

    macro_sim = cosine_similarity(macro_centroids)
    facet_sim = cosine_similarity(facet_centroids)

    generate_heatmap_figure(macro_sim, facet_sim, macro_labels, facet_labels)


if __name__ == "__main__":
    main()
