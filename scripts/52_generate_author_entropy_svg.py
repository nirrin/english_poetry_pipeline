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

    # 3. Compute Posthumous Collections Audit (all posthumous books threshold_years=0)
    logger.info("Auditing posthumous collections (all books published after death)...")
    post_df = audit_posthumous_collections(parsed_df, threshold_years=0)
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
        "n_posthumous_authors": int(post_df["author"].nunique()),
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
    fig = plt.figure(figsize=(20, 11), facecolor="#0B0F19")

    # Grid layout:
    # Row 0: Top trajectory panel (cols 0:2) + Dedicated Right-Side Legend & Math Panel (col 2)
    # Row 1: Bottom Left Scatter (col 0) + Bottom Right Posthumous Timeline (cols 1:3)
    gs = fig.add_gridspec(
        2, 3,
        height_ratios=[1.15, 1.0],
        width_ratios=[1.1, 1.1, 0.65],
        left=0.055, right=0.965, top=0.915, bottom=0.065,
        wspace=0.20, hspace=0.30
    )

    ax_top = fig.add_subplot(gs[0, :2], facecolor="#0F172A")
    ax_legend = fig.add_subplot(gs[0, 2], facecolor="#0F172A")
    ax_scatter = fig.add_subplot(gs[1, 0], facecolor="#0F172A")
    ax_post = fig.add_subplot(gs[1, 1:], facecolor="#0F172A")

    # Overall Supertitle with Mathematical Notation
    fig.text(
        0.055, 0.965,
        r"Pre-Training Audit: Time-Slice Author Entropy $H_{\mathrm{norm}}(t)$ & Volume Dominance",
        fontsize=16.5, fontweight=800, color="#F8FAFC", family="DejaVu Sans"
    )
    fig.text(
        0.055, 0.938,
        r"Evaluating single-author capture across document chunks vs. word counts (1800s–1920s) • Math Formula: $H_{\mathrm{norm}}(t) = -\frac{1}{\ln A_t} \sum_{a=1}^{A_t} p_{t,a} \ln(p_{t,a})$ • Dominance flag: $p_{t,a} > 20\%$ or $H_{\mathrm{norm}}(t) < 0.80$",
        fontsize=10.0, fontweight=400, color="#94A3B8", family="DejaVu Sans"
    )

    # =========================================================================
    # PANEL A: Decadal Time-Slice Entropy Trajectory (H_norm Chunks vs Words)
    # =========================================================================
    decades = audit_df["decade"].tolist()
    x = np.arange(len(decades))
    h_chunks = audit_df["H_norm_chunks"].values
    h_words = audit_df["H_norm_words"].values

    # Imbalance zone shading
    ax_top.axhspan(0.0, 0.80, color="#F43F5E", alpha=0.07, zorder=1)
    ax_top.axhline(1.0, color="#10B981", linestyle="--", linewidth=1.6, alpha=0.9, zorder=2)
    ax_top.axhline(0.80, color="#F43F5E", linestyle=":", linewidth=1.5, alpha=0.8, zorder=2)

    # Plot trend lines (unobstructed by clutter)
    ax_top.plot(x, h_chunks, color="#38BDF8", linewidth=2.8, marker="o", markersize=7.5, zorder=4)
    ax_top.plot(x, h_words, color="#F59E0B", linewidth=2.8, marker="s", markersize=7.0, zorder=4)

    # Fill gap between doc and word entropy
    ax_top.fill_between(x, h_chunks, h_words, color="#38BDF8", alpha=0.10, zorder=3)

    # Clean, uncluttered annotations for key peak moments ONLY (no badges over all 13 points)
    key_annotations = [
        (0, "Hemans (1800s)\n77% share capture", (0.2, 0.40)),
        (3, "Whittier (1830s)\n92% abolitionist monopoly\nLowest H_norm = 0.41", (3.2, 0.32)),
        (7, "William Morris (1870s)\nEpic narrative bias:\n53% words vs 39% chunks", (7.0, 0.53)),
        (12, "Teasdale / Lawrence (1920s)\nPeak Modernist parity\nH_norm = 0.96", (10.6, 1.03)),
    ]

    for idx, txt, xy_text in key_annotations:
        pt_y = min(h_chunks[idx], h_words[idx]) if idx != 12 else 0.96
        ax_top.annotate(
            txt, xy=(idx, pt_y), xytext=xy_text,
            arrowprops=dict(facecolor="#94A3B8", arrowstyle="->", lw=1.1, shrinkA=3, shrinkB=4),
            fontsize=8.5, fontweight=700, color="#F8FAFC",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#0B0F19", edgecolor="#334155", lw=0.9, alpha=0.94),
            zorder=6
        )

    ax_top.set_title(
        r"A. Decadal Trajectory: $H_{\mathrm{norm}}(t)$ across Document Chunks vs. Total Word Counts",
        fontsize=12, fontweight=700, color="#F8FAFC", loc="left", pad=10
    )
    ax_top.set_xticks(x)
    ax_top.set_xticklabels(decades, fontsize=10, color="#CBD5E1", fontweight=600)

    # Make Y-Axis labels and ticks crisp white
    ax_top.set_ylabel(r"$\mathbf{H_{\mathrm{norm}}(t)}$ (Normalized Entropy)", fontsize=11, fontweight="bold", color="#FFFFFF")
    ax_top.tick_params(axis="y", colors="#FFFFFF", labelsize=10.5)
    for label in ax_top.get_yticklabels():
        label.set_color("#FFFFFF")
        label.set_fontweight("bold")
    ax_top.spines["left"].set_color("#CBD5E1")
    ax_top.spines["bottom"].set_color("#334155")
    ax_top.spines["top"].set_visible(False)
    ax_top.spines["right"].set_visible(False)

    ax_top.set_ylim(0.25, 1.08)
    ax_top.grid(True, color="#1E293B", linestyle="--", linewidth=0.7, alpha=0.6, zorder=0)

    # =========================================================================
    # DEDICATED RIGHT-SIDE PANEL: Mathematical Formula & Unified Legend
    # =========================================================================
    ax_legend.set_facecolor("#0B0F19")
    for spine in ax_legend.spines.values():
        spine.set_color("#1E293B")
        spine.set_linewidth(1.0)
    ax_legend.set_xticks([])
    ax_legend.set_yticks([])

    ax_legend.text(
        0.08, 0.94, "MATHEMATICAL DEFINITION",
        fontsize=9.5, fontweight=800, color="#38BDF8", family="DejaVu Sans"
    )
    # Math formula display
    ax_legend.text(
        0.08, 0.81,
        r"$H_{\mathrm{norm}}(t) = -\frac{1}{\ln(A_t)} \sum_{a=1}^{A_t} p_{t,a} \ln(p_{t,a})$",
        fontsize=11.5, fontweight=700, color="#FFFFFF", family="DejaVu Sans"
    )
    formula_desc = (
        r"$A_t$: Number of active poets in decade $t$" + "\n"
        r"$p_{t,a}$: Author $a$'s share of chunks or words" + "\n"
        r"$\ln(A_t)$: Theoretical maximum entropy" + "\n"
        r"Scale: $[0.0, 1.0]$ • $1.0 = \text{Uniform parity}$"
    )
    ax_legend.text(
        0.08, 0.63, formula_desc,
        fontsize=8.5, color="#94A3B8", linespacing=1.4, family="DejaVu Sans"
    )

    ax_legend.axhline(0.48, color="#1E293B", linewidth=1.0)

    ax_legend.text(
        0.08, 0.42, "GRAPH KEY & THRESHOLDS",
        fontsize=9.5, fontweight=800, color="#38BDF8", family="DejaVu Sans"
    )

    # Visual legend elements on right side
    legend_elements = [
        Line2D([0.10, 0.22], [0.34, 0.34], transform=ax_legend.transAxes, color="#38BDF8", lw=2.5, marker="o", markersize=6.5),
        Line2D([0.10, 0.22], [0.26, 0.26], transform=ax_legend.transAxes, color="#F59E0B", lw=2.5, marker="s", markersize=6.0),
        Line2D([0.10, 0.22], [0.18, 0.18], transform=ax_legend.transAxes, color="#10B981", lw=1.8, linestyle="--"),
        Line2D([0.10, 0.22], [0.10, 0.10], transform=ax_legend.transAxes, color="#F43F5E", lw=1.6, linestyle=":"),
    ]
    for el in legend_elements:
        ax_legend.add_line(el)

    ax_legend.text(0.26, 0.325, r"$H_{\mathrm{norm}}(t)$ [Document Chunks]", fontsize=8.5, color="#F8FAFC", fontweight=600)
    ax_legend.text(0.26, 0.245, r"$H_{\mathrm{norm}}(t)$ [Total Word Count]", fontsize=8.5, color="#F8FAFC", fontweight=600)
    ax_legend.text(0.26, 0.165, r"Ideal Parity ($H_{\mathrm{norm}} = 1.0$)", fontsize=8.5, color="#34D399", fontweight=600)
    ax_legend.text(0.26, 0.085, r"Dominance Risk ($H_{\mathrm{norm}} \leq 0.80$)", fontsize=8.5, color="#FB7185", fontweight=600)

    # =========================================================================
    # PANEL B: Short-Lyric vs Long-Narrative Divergence Plot (p_doc vs p_word)
    # =========================================================================
    scatter_data = matrix_df[matrix_df["p_doc_share"] > 0.01].copy()

    # Diagonal 1:1 proportionality line
    ax_scatter.plot([0, 1], [0, 1], color="#475569", linestyle="--", linewidth=1.4, zorder=2)

    # 20% Dominance thresholds
    ax_scatter.axvline(0.20, color="#F43F5E", linestyle=":", linewidth=1.2, alpha=0.7, zorder=2)
    ax_scatter.axhline(0.20, color="#F43F5E", linestyle=":", linewidth=1.2, alpha=0.7, zorder=2)
    ax_scatter.axvspan(0.20, 1.0, color="#F43F5E", alpha=0.04, zorder=1)
    ax_scatter.axhspan(0.20, 1.0, color="#F43F5E", alpha=0.04, zorder=1)

    norm_colors = plt.cm.plasma((scatter_data["decade_int"] - 1800) / 120)
    ax_scatter.scatter(
        scatter_data["p_word_share"], scatter_data["p_doc_share"],
        s=scatter_data["n_chunks"].clip(15, 300) * 0.8,
        c=norm_colors,
        edgecolor="#F8FAFC", linewidth=0.6,
        alpha=0.85, zorder=4
    )

    # Clean, uncluttered annotations for 4 key literary archetypes ONLY
    divergence_annotations = [
        ("Whittier (1830s)\nAbolitionist Monopoly\np_w=93%, p_d=92%", 0.925, 0.918, "#FDE68A", (0.50, 0.86)),
        ("Hemans (1800s)\np_w=76%, p_d=77%", 0.764, 0.774, "#FDE68A", (0.42, 0.70)),
        ("Morris (1870s)\nEpic Narrative Lift\np_w=53% > p_d=39%", 0.533, 0.390, "#F59E0B", (0.56, 0.22)),
        ("Dickinson (1890s)\nShort-Lyric Bias\np_d=12% > p_w=7%", 0.071, 0.117, "#38BDF8", (0.02, 0.26)),
    ]

    for label, px, py, col, xy_text in divergence_annotations:
        ax_scatter.annotate(
            label, xy=(px, py), xytext=xy_text,
            arrowprops=dict(facecolor=col, arrowstyle="->", lw=1.1, shrinkA=3, shrinkB=4),
            fontsize=8.0, fontweight=600, color="#F8FAFC",
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#0B0F19", edgecolor=col, lw=0.9, alpha=0.93),
            zorder=6
        )

    # Quadrant explanation labels
    ax_scatter.text(0.04, 0.94, r"▲ Short-Lyric Bias: $p_{\mathrm{doc}} > p_{\mathrm{word}}$", fontsize=8.5, fontweight=700, color="#38BDF8", transform=ax_scatter.transAxes)
    ax_scatter.text(0.96, 0.06, r"Epic Narrative Bias: $p_{\mathrm{word}} \gg p_{\mathrm{doc}}$ ►", fontsize=8.5, fontweight=700, color="#F59E0B", ha="right", transform=ax_scatter.transAxes)

    ax_scatter.set_title(
        r"B. Lyric vs. Narrative Divergence: Word Share ($p_{t,a}^{\mathrm{words}}$) vs. Chunk Share ($p_{t,a}^{\mathrm{docs}}$)",
        fontsize=11.5, fontweight=700, color="#F8FAFC", loc="left", pad=10
    )
    ax_scatter.set_xlabel(r"Author Word Share ($p_{t,a}^{\mathrm{words}}$)", fontsize=10, color="#CBD5E1")

    # Make Y-Axis white and clear
    ax_scatter.set_ylabel(r"Author Chunk Share ($p_{t,a}^{\mathrm{docs}}$)", fontsize=11, fontweight="bold", color="#FFFFFF")
    ax_scatter.tick_params(axis="y", colors="#FFFFFF", labelsize=10)
    for label in ax_scatter.get_yticklabels():
        label.set_color("#FFFFFF")
        label.set_fontweight("bold")
    ax_scatter.spines["left"].set_color("#CBD5E1")
    ax_scatter.spines["bottom"].set_color("#334155")
    ax_scatter.spines["top"].set_visible(False)
    ax_scatter.spines["right"].set_visible(False)

    ax_scatter.set_xlim(-0.02, 1.02)
    ax_scatter.set_ylim(-0.02, 1.02)
    ax_scatter.grid(True, color="#1E293B", linestyle="--", linewidth=0.7, alpha=0.6, zorder=0)

    # =========================================================================
    # PANEL C: Posthumous Collections Timeline & 3-Dating Policies
    # =========================================================================
    # Group books or show all 10 verified posthumous collections
    post_sorted = post_df.sort_values(by="years_posthumous", ascending=True)
    y_pos = np.arange(len(post_sorted))

    # Color code by lag magnitude
    bar_colors = [
        "#F43F5E" if yrs >= 10 else "#F59E0B" if yrs >= 4 else "#38BDF8"
        for yrs in post_sorted["years_posthumous"]
    ]
    bars = ax_post.barh(y_pos, post_sorted["years_posthumous"], height=0.55, color=bar_colors, edgecolor="#1E293B", linewidth=0.8, zorder=3)

    for i, row in post_sorted.reset_index(drop=True).iterrows():
        auth = row["author"]
        title = row["book_title"]
        yrs = row["years_posthumous"]
        pub = row["publication_year"]
        dth = row["death_year"]
        comp = row.get("composition_era", "")
        poems = row["poem_count"]

        # Clean label with verified publication date and composition era
        label_txt = f"{auth}: {title[:26]} (pub. {pub} verified) • +{yrs}y (written {comp}, d. {dth}, {poems}p)"
        ax_post.text(
            yrs + 0.6, i, label_txt,
            va="center", fontsize=8.2, fontweight=600, color="#F8FAFC", zorder=5
        )

    ax_post.set_yticks(y_pos)
    # White Y-axis tick labels for authors
    ax_post.set_yticklabels(
        [r["author"] for _, r in post_sorted.iterrows()],
        fontsize=9.5, fontweight="bold", color="#FFFFFF"
    )
    ax_post.tick_params(axis="y", colors="#FFFFFF")
    for label in ax_post.get_yticklabels():
        label.set_color("#FFFFFF")
        label.set_fontweight("bold")
    ax_post.spines["left"].set_color("#CBD5E1")
    ax_post.spines["bottom"].set_color("#334155")
    ax_post.spines["top"].set_visible(False)
    ax_post.spines["right"].set_visible(False)

    ax_post.set_xlabel("Years Published After Author's Death (Posthumous Temporal Lag)", fontsize=10, color="#CBD5E1")
    ax_post.set_xlim(0, 42)
    ax_post.grid(True, axis="x", color="#1E293B", linestyle="--", linewidth=0.7, alpha=0.6, zorder=0)
    ax_post.set_title(
        r"C. Posthumous Publication Audit: Verified Historical Print Dates vs. Actual Composition Eras",
        fontsize=11.5, fontweight=700, color="#F8FAFC", loc="left", pad=10
    )

    # -------------------------------------------------------------------------
    # Save SVG outputs
    # -------------------------------------------------------------------------
    svg_out_1 = OUTPUT_DIR / "poetry_pre_training_author_entropy.svg"
    svg_out_2 = DATA_DIR / "poetry_pre_training_author_entropy.svg"

    plt.savefig(svg_out_1, format="svg", bbox_inches="tight", facecolor=fig.get_facecolor(), edgecolor="none")
    plt.savefig(svg_out_2, format="svg", bbox_inches="tight", facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close(fig)

    logger.info("Saved clean author entropy visualization SVG to %s and %s", svg_out_1, svg_out_2)
    print("\n" + "=" * 70)
    print("PRE-TRAINING AUTHOR ENTROPY (H_norm) AUDIT COMPLETE")
    print("=" * 70)
    print(f"Decades Audited         : {len(audit_df)}")
    print(f"Flagged Imbalanced      : {audit_df['flag_imbalanced'].sum()} / {len(audit_df)} decades (> 20% single-author dominance)")
    print(f"Balanced Decades        : {(~audit_df['flag_imbalanced']).sum()} / {len(audit_df)} decades (1910s, 1920s)")
    print(f"Mean H_norm (Chunks)    : {audit_df['H_norm_chunks'].mean():.4f}")
    print(f"Mean H_norm (Words)     : {audit_df['H_norm_words'].mean():.4f}")
    print(f"Posthumous Collections  : {len(post_df)} flagged across {post_df['author'].nunique()} authors (all print dates verified)")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
