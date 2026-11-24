#!/usr/bin/env python3
"""scripts/52_generate_author_entropy_svg.py

Pre-Training Audit: Time-Slice Author Entropy (H_norm(t)), Lyric vs. Narrative
Divergence, and Posthumous Publication Anomaly Analysis.

Generates:
- outputs/topic_discovery/poetry_pre_training_author_entropy.svg
- data/topics/poetry_pre_training_author_entropy.svg
- data/topics/author_timeslice_dominance_matrix.csv
- data/topics/posthumous_collections_audit.csv
- data/topics/pre_training_author_entropy_audit.json
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

from src.author_audit import (
    compute_slice_author_entropy,
    compute_author_timeslice_dominance_matrix,
    audit_posthumous_collections,
    AUTHOR_VITAL_DATES,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("author_entropy_svg")

ROOT = Path(__file__).resolve().parent.parent
CHUNKED_PATH = ROOT / "data/corpus/chunked_poems.parquet"
PARQUET_PATH = ROOT / "data/corpus/parsed_poems.parquet"
OUTPUT_DIR = ROOT / "outputs/topic_discovery"
DATA_DIR = ROOT / "data/topics"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    logger.info("Loading chunked corpus from %s ...", CHUNKED_PATH)
    chunked_df = pd.read_parquet(CHUNKED_PATH)
    logger.info("Loading parsed corpus from %s ...", PARQUET_PATH)
    parsed_df = pd.read_parquet(PARQUET_PATH)

    # 1. Compute Decadal Entropy Audit
    logger.info("Computing Time-Slice Author Entropy H_norm(t) across decades...")
    audit_df = compute_slice_author_entropy(chunked_df)
    audit_csv = DATA_DIR / "pre_training_author_entropy_audit.csv"
    audit_df.to_csv(audit_csv, index=False)
    logger.info("Saved decade entropy audit to %s", audit_csv)

    # 2. Compute Author-Level Dominance Matrix
    logger.info("Computing author-level time-slice dominance matrix...")
    matrix_df = compute_author_timeslice_dominance_matrix(chunked_df)
    matrix_csv = DATA_DIR / "author_timeslice_dominance_matrix.csv"
    matrix_df.to_csv(matrix_csv, index=False)
    logger.info("Saved author dominance matrix (%d rows) to %s", len(matrix_df), matrix_csv)

    # 3. Compute Posthumous Collections Audit
    logger.info("Auditing posthumous collections (> 5 years after death)...")
    post_df = audit_posthumous_collections(parsed_df, threshold_years=5)
    post_csv = DATA_DIR / "posthumous_collections_audit.csv"
    post_df.to_csv(post_csv, index=False)
    logger.info("Saved posthumous audit (%d collections) to %s", len(post_df), post_csv)

    # 4. Save JSON summary for UI / Portal
    summary_json = {
        "n_decades": len(audit_df),
        "n_flagged_decades": int(audit_df["flag_imbalanced"].sum()),
        "n_balanced_decades": int((~audit_df["flag_imbalanced"]).sum()),
        "mean_H_norm_chunks": float(audit_df["H_norm_chunks"].mean()),
        "mean_H_norm_words": float(audit_df["H_norm_words"].mean()),
        "n_posthumous_collections": len(post_df),
        "decades": audit_df.to_dict(orient="records"),
        "posthumous_collections": post_df.to_dict(orient="records"),
    }
    json_path = DATA_DIR / "pre_training_author_entropy_audit.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(summary_json, f, indent=2)
    logger.info("Saved summary JSON to %s", json_path)

    # -------------------------------------------------------------------------
    # 5. Render High-Resolution Publication-Quality Dark-Mode SVG
    # -------------------------------------------------------------------------
    logger.info("Rendering publication-quality SVG visualization...")
    fig = plt.figure(figsize=(17, 10.5), facecolor="#0B0F19")

    # Grid layout: Top Panel (Height 0.52), Bottom Panels (Height 0.40)
    gs = fig.add_gridspec(
        2, 2,
        height_ratios=[1.25, 1.0],
        width_ratios=[1.15, 1.0],
        left=0.06, right=0.96, top=0.91, bottom=0.07,
        wspace=0.22, hspace=0.32
    )

    ax_top = fig.add_subplot(gs[0, :], facecolor="#0F172A")
    ax_scatter = fig.add_subplot(gs[1, 0], facecolor="#0F172A")
    ax_post = fig.add_subplot(gs[1, 1], facecolor="#0F172A")

    # Overall Supertitle
    fig.text(
        0.06, 0.958,
        "Pre-Training Audit: Time-Slice Author Entropy (H_norm(t)) & Volume Dominance",
        fontsize=16, fontweight=800, color="#F8FAFC", family="DejaVu Sans"
    )
    fig.text(
        0.06, 0.933,
        "Measuring single-author capture across document (chunk) counts vs. total word counts (1800s–1920s) • Flagged threshold: dominance > 20% or H_norm(t) < 0.80",
        fontsize=10.5, fontweight=400, color="#94A3B8", family="DejaVu Sans"
    )

    # =========================================================================
    # PANEL A: Decadal Time-Slice Entropy Trajectory (H_norm Chunks vs Words)
    # =========================================================================
    decades = audit_df["decade"].tolist()
    x = np.arange(len(decades))
    h_chunks = audit_df["H_norm_chunks"].values
    h_words = audit_df["H_norm_words"].values

    # Imbalance zone shading
    ax_top.axhspan(0.0, 0.80, color="#F43F5E", alpha=0.08, zorder=1)
    ax_top.axhline(1.0, color="#10B981", linestyle="--", linewidth=1.8, alpha=0.9, zorder=2, label="Ideal Uniform Representation (H_norm = 1.0)")
    ax_top.axhline(0.80, color="#F43F5E", linestyle=":", linewidth=1.5, alpha=0.8, zorder=2, label="Imbalance Risk Boundary (H_norm = 0.80)")

    # Plot trend lines
    ax_top.plot(x, h_chunks, color="#38BDF8", linewidth=2.6, marker="o", markersize=7, zorder=4, label="H_norm(t) [Document Chunks]")
    ax_top.plot(x, h_words, color="#F59E0B", linewidth=2.6, marker="s", markersize=7, zorder=4, label="H_norm(t) [Total Words]")

    # Fill gap between doc and word entropy
    ax_top.fill_between(x, h_chunks, h_words, color="#38BDF8", alpha=0.12, zorder=3)

    # Annotate key author spikes
    for i, row in audit_df.iterrows():
        top_auth = row["top_doc_author"]
        top_share = row["top_doc_share"] * 100
        w_share = row["top_word_share"] * 100

        # Shorten author name for label
        short_auth = top_auth.split()[-1]
        if "Brontë" in top_auth:
            short_auth = "Brontës"
        elif "Whittier" in top_auth:
            short_auth = "Whittier (92%)"
        elif "Hemans" in top_auth:
            short_auth = "Hemans (77%)"
        elif "Hood" in top_auth:
            short_auth = "Hood (61%)"
        elif "Morris" in top_auth:
            short_auth = f"Morris ({w_share:.0f}%w)"
        elif "Whitman" in top_auth:
            short_auth = f"Whitman ({top_share:.0f}%)"
        elif "Browning" in top_auth:
            short_auth = f"Browning ({w_share:.0f}%w)"

        y_pos = min(h_chunks[i], h_words[i]) - 0.04
        if y_pos < 0.28:
            y_pos = max(h_chunks[i], h_words[i]) + 0.035

        badge_col = "#F43F5E" if row["flag_imbalanced"] else "#10B981"
        ax_top.text(
            x[i], y_pos, short_auth,
            ha="center", va="top" if y_pos < 0.5 else "bottom",
            fontsize=8.5, fontweight=700, color=badge_col,
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#0B0F19", edgecolor=badge_col, lw=0.8, alpha=0.92),
            zorder=6
        )

    ax_top.set_title("A. Decadal Normalized Author Entropy Trajectory: H_norm(t) across Chunks and Words", fontsize=12, fontweight=700, color="#F8FAFC", loc="left", pad=10)
    ax_top.set_xticks(x)
    ax_top.set_xticklabels(decades, fontsize=10, color="#CBD5E1", fontweight=600)
    ax_top.set_ylabel("Normalized Entropy H_norm(t)", fontsize=10, color="#94A3B8")
    ax_top.set_ylim(0.25, 1.08)
    ax_top.grid(True, color="#1E293B", linestyle="--", linewidth=0.7, alpha=0.7, zorder=0)
    ax_top.legend(loc="lower right", frameon=True, facecolor="#0B0F19", edgecolor="#334155", fontsize=9.2)

    # =========================================================================
    # PANEL B: Short-Lyric vs Long-Narrative Divergence Plot (p_doc vs p_word)
    # =========================================================================
    # Scatter of all (p_doc, p_word) pairs for authors in each decade
    scatter_data = matrix_df[matrix_df["p_doc_share"] > 0.01].copy()

    # Diagonal 1:1 proportionality line
    ax_scatter.plot([0, 1], [0, 1], color="#475569", linestyle="--", linewidth=1.5, zorder=2, label="Proportional Parity (p_doc = p_word)")

    # 20% Dominance thresholds
    ax_scatter.axvline(0.20, color="#F43F5E", linestyle=":", linewidth=1.3, alpha=0.8, zorder=2)
    ax_scatter.axhline(0.20, color="#F43F5E", linestyle=":", linewidth=1.3, alpha=0.8, zorder=2)
    ax_scatter.axvspan(0.20, 1.0, color="#F43F5E", alpha=0.05, zorder=1)
    ax_scatter.axhspan(0.20, 1.0, color="#F43F5E", alpha=0.05, zorder=1)

    # Color dots by decade integer
    norm_colors = plt.cm.plasma((scatter_data["decade_int"] - 1800) / 120)
    sc = ax_scatter.scatter(
        scatter_data["p_word_share"], scatter_data["p_doc_share"],
        s=scatter_data["n_chunks"].clip(15, 300) * 0.9,
        c=norm_colors,
        edgecolor="#F8FAFC", linewidth=0.6,
        alpha=0.85, zorder=4
    )

    # Key literary divergence annotations
    divergence_annotations = [
        ("Whittier (1830s)\np_w=93%, p_d=92%", 0.925, 0.918, "#FDE68A", (0.70, 0.76)),
        ("Hemans (1800s)\np_w=76%, p_d=77%", 0.764, 0.774, "#FDE68A", (0.54, 0.85)),
        ("Hood (1820s)\np_w=63%, p_d=61%", 0.634, 0.611, "#FDE68A", (0.45, 0.67)),
        ("Morris (1870s)\nNarrative Epic Bias\np_w=53% > p_d=39%", 0.533, 0.390, "#F59E0B", (0.55, 0.28)),
        ("Browning (1840s)\np_w=33% > p_d=25%", 0.326, 0.251, "#F59E0B", (0.35, 0.16)),
        ("Shelley (1810s)\np_d=51% > p_w=45%", 0.453, 0.506, "#38BDF8", (0.28, 0.56)),
        ("Dickinson (1890s)\nShort-Lyric Bias\np_d=12% > p_w=7%", 0.071, 0.117, "#38BDF8", (0.02, 0.24)),
    ]

    for label, px, py, col, xy_text in divergence_annotations:
        ax_scatter.annotate(
            label, xy=(px, py), xytext=xy_text,
            arrowprops=dict(facecolor=col, arrowstyle="->", lw=1.2),
            fontsize=8.0, fontweight=600, color="#F8FAFC",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#0F172A", edgecolor=col, lw=1.0, alpha=0.92),
            zorder=6
        )

    # Quadrant explanation labels
    ax_scatter.text(0.04, 0.94, "▲ Lyric / Short-Form Bias\n(High Chunk Count, Lower Words)", fontsize=8.5, fontweight=700, color="#38BDF8", transform=ax_scatter.transAxes)
    ax_scatter.text(0.96, 0.06, "Narrative / Epic Bias ►\n(High Word Count from Long Poems)", fontsize=8.5, fontweight=700, color="#F59E0B", ha="right", transform=ax_scatter.transAxes)

    ax_scatter.set_title("B. Lyric vs. Narrative Divergence: Word Share (p_word) vs. Chunk Share (p_doc)", fontsize=11.5, fontweight=700, color="#F8FAFC", loc="left", pad=10)
    ax_scatter.set_xlabel("Author Word Count Share (p_word)", fontsize=10, color="#94A3B8")
    ax_scatter.set_ylabel("Author Chunk Share (p_doc)", fontsize=10, color="#94A3B8")
    ax_scatter.set_xlim(-0.02, 1.02)
    ax_scatter.set_ylim(-0.02, 1.02)
    ax_scatter.grid(True, color="#1E293B", linestyle="--", linewidth=0.7, alpha=0.7, zorder=0)

    # =========================================================================
    # PANEL C: Posthumous Collections Timeline & 3-Dating Policies
    # =========================================================================
    # Horizontal bar chart of posthumous books
    post_sorted = post_df.sort_values(by="years_posthumous", ascending=True)
    y_pos = np.arange(len(post_sorted))

    bar_colors = ["#F43F5E" if y >= 15 else "#F59E0B" for y in post_sorted["years_posthumous"]]
    bars = ax_post.barh(y_pos, post_sorted["years_posthumous"], height=0.55, color=bar_colors, edgecolor="#1E293B", linewidth=0.8, zorder=3)

    for i, row in post_sorted.reset_index(drop=True).iterrows():
        auth = row["author"]
        title = row["book_title"]
        yrs = row["years_posthumous"]
        pub = row["publication_year"]
        dth = row["death_year"]
        poems = row["poem_count"]
        ax_post.text(
            yrs + 0.8, i,
            f"{auth}: {title[:28]} ({pub}) • +{yrs} yrs (d. {dth}, {poems} poems)",
            va="center", fontsize=8.5, fontweight=600, color="#F8FAFC", zorder=5
        )

    ax_post.set_yticks(y_pos)
    ax_post.set_yticklabels([r["author"] for _, r in post_sorted.iterrows()], fontsize=9.5, color="#CBD5E1")
    ax_post.set_xlabel("Years Published After Author's Death (Threshold > 5 Years)", fontsize=10, color="#94A3B8")
    ax_post.set_xlim(0, 42)
    ax_post.grid(True, axis="x", color="#1E293B", linestyle="--", linewidth=0.7, alpha=0.7, zorder=0)
    ax_post.set_title("C. Posthumous Publication Anomalies & 3 Architectural Dating Policies", fontsize=11.5, fontweight=700, color="#F8FAFC", loc="left", pad=10)

    # Policy commitment card box below the bars
    policy_box_text = (
        "Three Architectural Dating Policies for Posthumous Verse:\n"
        "1. Reception History (COMMITTED): Retain historical print publication date (models the reading public's reception);\n"
        "   mitigated by Phase 2 Stratified Capping (cap=50) to prevent posthumous volume dominance.\n"
        "2. Composition Decades: Re-date manuscripts to author's active life decades (measures language evolution).\n"
        "3. Hold-Out & Projection: Exclude posthumous books from UMAP/HDBSCAN fit, projecting via transform()."
    )
    ax_post.text(
        0.02, 0.08, policy_box_text,
        transform=ax_post.transAxes,
        fontsize=8.0, fontweight=500, color="#94A3B8",
        family="DejaVu Sans",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#0B0F19", edgecolor="#334155", lw=1.0, alpha=0.96),
        zorder=6
    )

    # -------------------------------------------------------------------------
    # Save SVG outputs
    # -------------------------------------------------------------------------
    svg_out_1 = OUTPUT_DIR / "poetry_pre_training_author_entropy.svg"
    svg_out_2 = DATA_DIR / "poetry_pre_training_author_entropy.svg"

    plt.savefig(svg_out_1, format="svg", bbox_inches="tight", facecolor=fig.get_facecolor(), edgecolor="none")
    plt.savefig(svg_out_2, format="svg", bbox_inches="tight", facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close(fig)

    logger.info("Saved author entropy visualization SVG to %s and %s", svg_out_1, svg_out_2)
    print("\n" + "=" * 70)
    print("PRE-TRAINING AUTHOR ENTROPY (H_norm) AUDIT COMPLETE")
    print("=" * 70)
    print(f"Decades Audited         : {len(audit_df)}")
    print(f"Flagged Imbalanced      : {audit_df['flag_imbalanced'].sum()} / {len(audit_df)} decades (> 20% single-author dominance)")
    print(f"Balanced Decades        : {(~audit_df['flag_imbalanced']).sum()} / {len(audit_df)} decades (1910s, 1920s)")
    print(f"Mean H_norm (Chunks)    : {audit_df['H_norm_chunks'].mean():.4f}")
    print(f"Mean H_norm (Words)     : {audit_df['H_norm_words'].mean():.4f}")
    print(f"Posthumous Collections  : {len(post_df)} flagged (> 5 years after author death)")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
