#!/usr/bin/env python3
"""
scripts/38_generate_hierarchical_dendrogram.py

Generates publication-grade Hierarchical Dendrogram visualizations for the English Poetry Topic Hierarchy:
- Reconstructs the exact Centered Average Linkage agglomeration tree across all 50 Granular Facets.
- Visually establishes the mathematical foundation of the Natural Distance Cut (d_cut = 0.61 in 1,024D Jina-v3 space)
  which naturally produces the 13 emergent Macro Thematic Pillars at peak silhouette (0.185).
- Color-codes leaf labels by their parent Macro Pillar using the project's official palette.
- Outputs high-resolution 300 DPI PNG and scalable vector SVG.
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
from scipy.cluster.hierarchy import dendrogram, linkage, fcluster
from scipy.spatial.distance import squareform
from sklearn.metrics.pairwise import cosine_distances

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("dendrogram_generator")

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data/topics"
OUTPUT_DIR = ROOT / "outputs/topic_discovery"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CATALOG_MACRO = DATA_DIR / "two_tier_macro_catalog.csv"
CATALOG_FACET = DATA_DIR / "two_tier_detailed_catalog.csv"
ASSIGN_PARQUET = DATA_DIR / "two_tier_assignments_all.parquet"
EMB_NPY = ROOT / "data/cache/parsed_poems_embeddings.npy"

PNG_PATH = OUTPUT_DIR / "poetry_hierarchical_dendrogram.png"
SVG_PATH = OUTPUT_DIR / "poetry_hierarchical_dendrogram.svg"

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


def load_data() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, np.ndarray]:
    logger.info("Loading topic catalogs, parquet assignments, and dense embeddings...")
    macro_df = pd.read_csv(CATALOG_MACRO)
    facet_df = pd.read_csv(CATALOG_FACET).sort_values("facet_id")
    assign_df = pd.read_parquet(ASSIGN_PARQUET)
    embeddings = np.load(EMB_NPY)
    return macro_df, facet_df, assign_df, embeddings


def compute_linkage_matrix(
    facet_df: pd.DataFrame,
    assign_df: pd.DataFrame,
    embeddings: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, List[str], Dict[int, int]]:
    n_facets = len(facet_df)
    facet_centroids = []
    labels = []
    facet_to_macro = {}

    for _, r in facet_df.iterrows():
        fid = int(r["facet_id"])
        mid = int(r["parent_macro_id"])
        stitle = str(r["short_title"]).strip() if pd.notna(r.get("short_title")) else f"Facet {fid}"
        labels.append(f"F{fid}: {stitle}")
        facet_to_macro[fid] = mid

        idx = assign_df[assign_df["primary_facet_id"] == fid].index
        if len(idx) > 0:
            c = np.mean(embeddings[idx], axis=0)
            c = c / (np.linalg.norm(c) + 1e-9)
        else:
            c = np.zeros(embeddings.shape[1])
        facet_centroids.append(c)

    facet_centroids = np.array(facet_centroids)

    # Isotropic Center-Subtraction
    corpus_mean = np.mean(embeddings, axis=0, keepdims=True)
    centered = (facet_centroids - corpus_mean) / np.maximum(
        1e-9, np.linalg.norm(facet_centroids - corpus_mean, axis=-1, keepdims=True)
    )

    dist_matrix = cosine_distances(centered)
    np.fill_diagonal(dist_matrix, 0.0)
    condensed_dist = squareform(dist_matrix, checks=False)

    logger.info("Computing Centered Average Linkage matrix...")
    Z = linkage(condensed_dist, method="average")
    return Z, centered, labels, facet_to_macro


def generate_dendrogram_plot(
    Z: np.ndarray,
    labels: List[str],
    facet_to_macro: Dict[int, int],
    macro_df: pd.DataFrame,
    cut_threshold: float = 0.61,
) -> None:
    logger.info("Rendering hierarchical dendrogram figure (cut = %.2f)...", cut_threshold)
    plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
    fig, ax = plt.subplots(figsize=(24, 13), dpi=300)

    # Set background styling
    fig.patch.set_facecolor("#0F172A")  # Dark slate background
    ax.set_facecolor("#1E293B")        # Surface slate background

    # Dendrogram plot
    ddata = dendrogram(
        Z,
        labels=labels,
        leaf_rotation=90,
        leaf_font_size=9,
        color_threshold=cut_threshold,
        above_threshold_color="#94A3B8",
        ax=ax,
    )

    # Color leaf labels according to parent Macro Pillar
    xlbls = ax.get_xmajorticklabels()
    for lbl in xlbls:
        text = lbl.get_text()
        fid = int(text.split(":")[0].replace("F", ""))
        mid = facet_to_macro.get(fid, 0)
        col = PALETTE.get(mid, "#38BDF8")
        lbl.set_color(col)
        lbl.set_fontweight("bold")
        lbl.set_fontsize(9)

    # Draw the Natural Cut Threshold line (d_cut = 0.61 in 1,024D)
    ax.axhline(
        y=cut_threshold,
        color="#F43F5E",
        linestyle="--",
        linewidth=2.2,
        zorder=10,
        label=f"Natural Distance Cut (d_cut = {cut_threshold:.2f}, 1,024D Calibration, 13 Macro Pillars)",
    )

    # Add annotation banner for the threshold line
    ax.text(
        x=20,
        y=cut_threshold + 0.012,
        s=f"Natural Distance Threshold Cut ($d_{{cut}} = {cut_threshold:.2f}$) in 1,024D Space → 13 Emergent Macro Pillars (Silhouette = 0.185)",
        color="#FFE4E6",
        fontsize=11,
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#BE123C", edgecolor="#FDA4AF", alpha=0.9),
        zorder=11,
    )

    # Titles and axis labels
    ax.set_title(
        "Hierarchical Dendrogram of English Poetry Topics (1798–1929)\nCentered Average Linkage Agglomeration of 45 Granular Facets into 13 Natural Macro Pillars",
        fontsize=16,
        fontweight="bold",
        color="#F8FAFC",
        pad=20,
    )
    ax.set_ylabel("Centered Cosine Distance (d_cos)", fontsize=13, fontweight="bold", color="#F8FAFC")
    ax.set_xlabel("45 Granular Poetic Facets (Colored by Parent Macro Pillar)", fontsize=13, fontweight="bold", color="#F8FAFC", labelpad=15)

    # Grid and tick styling
    ax.tick_params(colors="#CBD5E1", labelsize=10)
    ax.grid(color="#334155", linestyle=":", linewidth=0.8, alpha=0.7)
    ax.set_ylim(0.0, max(Z[:, 2]) * 1.08)

    # Construct Legend for 13 Macro Pillars (placed outside the graph on the right side)
    macro_patches = []
    for _, mr in macro_df.sort_values("macro_id").iterrows():
        mid = int(mr["macro_id"])
        stitle = str(mr["macro_short_title"]).strip() if pd.notna(mr.get("macro_short_title")) else str(mr["macro_title"])
        col = PALETTE.get(mid, "#38BDF8")
        patch = mpatches.Patch(color=col, label=f"M{mid}: {stitle} ({mr['poem_count']} poems)")
        macro_patches.append(patch)

    cut_line_handle = Line2D([0], [0], color="#F43F5E", linestyle="--", linewidth=2.2, label=f"Distance Cut d={cut_threshold:.2f}")
    all_handles = [cut_line_handle] + macro_patches

    # Place legend OUTSIDE the graph on the right side so zooming in doesn't lose it
    leg = ax.legend(
        handles=all_handles,
        loc="center left",
        bbox_to_anchor=(1.01, 0.5),
        frameon=True,
        facecolor="#0F172A",
        edgecolor="#475569",
        fontsize=9,
        title="13 Macro Pillars",
        title_fontsize=10.5,
    )
    plt.setp(leg.get_title(), color="#F8FAFC", fontweight="bold")
    for text in leg.get_texts():
        text.set_color("#E2E8F0")

    plt.subplots_adjust(left=0.05, right=0.78, top=0.92, bottom=0.20)

    # Save PNG and SVG
    logger.info("Saving PNG dendrogram to %s...", PNG_PATH)
    fig.savefig(PNG_PATH, dpi=300, facecolor=fig.get_facecolor(), edgecolor="none")
    logger.info("Saving SVG dendrogram to %s...", SVG_PATH)
    fig.savefig(SVG_PATH, format="svg", facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close(fig)

    # Post-process SVG to tag leaf ticks and legend items with data-macro-id
    logger.info("Tagging dendrogram SVG elements with data-macro-id...")
    tag_dendrogram_svg(SVG_PATH, facet_to_macro)
    data_svg_path = DATA_DIR / SVG_PATH.name
    data_svg_path.write_text(SVG_PATH.read_text(encoding="utf-8"), encoding="utf-8")
    logger.info("Dendrogram visualizations successfully created.")


def tag_dendrogram_svg(svg_path: Path, facet_to_macro: Dict[int, int]) -> None:
    import re
    text = svg_path.read_text(encoding="utf-8")

    def replace_xtick(m):
        chunk = m.group(0)
        gid = m.group(2)
        fm = re.search(r'<!--\s*F(\d+):', chunk)
        if fm:
            fid = int(fm.group(1))
            mid = facet_to_macro.get(fid, 0)
            return chunk.replace(f'<g id="{gid}"', f'<g id="{gid}" data-macro-id="{mid}" data-facet-id="{fid}"')
        return chunk

    text = re.sub(r'(<g id="(xtick_\d+)">[\s\S]*?<!--\s*F\d+:[\s\S]*?</g>\s*</g>)', replace_xtick, text)
    svg_path.write_text(text, encoding="utf-8")


def main():
    macro_df, facet_df, assign_df, embeddings = load_data()
    Z, centered, labels, facet_to_macro = compute_linkage_matrix(facet_df, assign_df, embeddings)
    generate_dendrogram_plot(Z, labels, facet_to_macro, macro_df, cut_threshold=0.61)


if __name__ == "__main__":
    main()
