#!/usr/bin/env python3
"""scripts/50_generate_poem_length_histogram.py

Generates publication-quality dark-mode histogram and density visualization of
poem lengths (word counts) across the historical English poetry corpus (8,955 poems),
highlighting summary statistics, percentiles, and the Phase 1 stanza-aligned
chunking threshold (500 words).

Outputs:
- outputs/topic_discovery/poetry_poem_length_histogram.svg
- data/topics/poetry_poem_length_histogram.svg
- data/topics/poem_length_summary_statistics.json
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
from scipy import stats

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("poem_length_histogram")

ROOT = Path(__file__).resolve().parent.parent
PARQUET_PATH = ROOT / "data/corpus/parsed_poems.parquet"
OUTPUT_DIR = ROOT / "outputs/topic_discovery"
DATA_DIR = ROOT / "data/topics"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)


def count_words(text: str) -> int:
    return len(str(text or "").split())


def compute_statistics(lengths: np.ndarray) -> dict:
    n = len(lengths)
    total_words = int(lengths.sum())
    mean_val = float(np.mean(lengths))
    std_val = float(np.std(lengths))
    median_val = float(np.median(lengths))
    q25, q75 = [float(v) for v in np.percentile(lengths, [25, 75])]
    iqr_val = q75 - q25
    p90, p95, p99 = [float(v) for v in np.percentile(lengths, [90, 95, 99])]
    min_val = int(np.min(lengths))
    max_val = int(np.max(lengths))
    skew_val = float(stats.skew(lengths))
    kurt_val = float(stats.kurtosis(lengths))

    short_mask = lengths <= 500
    long_mask = lengths > 500
    n_short = int(short_mask.sum())
    n_long = int(long_mask.sum())
    words_short = int(lengths[short_mask].sum())
    words_long = int(lengths[long_mask].sum())

    cohorts = [
        {"name": "Ultra-Short Vignettes", "range": "1 – 49 words", "mask": lengths < 50},
        {"name": "Short Lyric & Sonnets", "range": "50 – 150 words", "mask": (lengths >= 50) & (lengths <= 150)},
        {"name": "Extended Lyric & Odes", "range": "151 – 300 words", "mask": (lengths > 150) & (lengths <= 300)},
        {"name": "Meditative Verse & Ballads", "range": "301 – 500 words", "mask": (lengths > 300) & (lengths <= 500)},
        {"name": "Long Verse Narratives", "range": "501 – 2,000 words", "mask": (lengths > 500) & (lengths <= 2000)},
        {"name": "Book-Length Epics & Cycles", "range": "> 2,000 words", "mask": lengths > 2000},
    ]

    cohort_stats = []
    for c in cohorts:
        cnt = int(c["mask"].sum())
        w = int(lengths[c["mask"]].sum())
        cohort_stats.append({
            "cohort": c["name"],
            "range": c["range"],
            "poem_count": cnt,
            "poem_pct": round(cnt / n * 100, 2),
            "total_words": w,
            "words_pct": round(w / total_words * 100, 2),
            "mean_words": round(w / max(1, cnt), 1),
        })

    return {
        "n_poems": n,
        "total_words": total_words,
        "mean": round(mean_val, 2),
        "std": round(std_val, 2),
        "median": round(median_val, 1),
        "q25": round(q25, 1),
        "q75": round(q75, 1),
        "iqr": round(iqr_val, 1),
        "p90": round(p90, 1),
        "p95": round(p95, 1),
        "p99": round(p99, 1),
        "min": min_val,
        "max": max_val,
        "skewness": round(skew_val, 2),
        "kurtosis": round(kurt_val, 2),
        "short_intact_poems": {
            "threshold": 500,
            "count": n_short,
            "pct_poems": round(n_short / n * 100, 2),
            "words": words_short,
            "pct_words": round(words_short / total_words * 100, 2),
        },
        "long_chunked_poems": {
            "threshold": 500,
            "count": n_long,
            "pct_poems": round(n_long / n * 100, 2),
            "words": words_long,
            "pct_words": round(words_long / total_words * 100, 2),
        },
        "cohorts": cohort_stats,
    }


def render_histogram_svg(lengths: np.ndarray, summary: dict, output_svg_path: Path) -> None:
    """Generate a dual-panel dark-mode publication SVG with Matplotlib."""
    plt.style.use("dark_background")
    fig = plt.figure(figsize=(18, 12), dpi=200)
    fig.patch.set_facecolor("#080D1A")

    # Grid: Top panel for lyric/strophic core (0 - 800 words), Bottom panel for log10 full tail
    gs = fig.add_gridspec(2, 2, height_ratios=[1.2, 0.9], width_ratios=[2.8, 1.2], hspace=0.32, wspace=0.22)

    ax_core = fig.add_subplot(gs[0, 0])
    ax_log = fig.add_subplot(gs[1, 0])
    ax_card = fig.add_subplot(gs[:, 1])

    for ax in [ax_core, ax_log, ax_card]:
        ax.set_facecolor("#0B132B")
        for spine in ax.spines.values():
            spine.set_color("#1E293B")
            spine.set_linewidth(1.2)

    # -------------------------------------------------------------------------
    # PANEL 1: Primary Strophic Distribution (0 - 800 words)
    # -------------------------------------------------------------------------
    bin_width = 20
    bins_core = np.arange(0, 800 + bin_width, bin_width)
    core_lengths = lengths[lengths <= 800]
    
    counts, edges = np.histogram(core_lengths, bins=bins_core)
    centers = (edges[:-1] + edges[1:]) / 2

    # Color bars: blue-cyan for <= 500 (intact), amber-rose for > 500 (chunked)
    bar_colors = [
        "#0284C7" if c <= 500 else "#F43F5E"
        for c in centers
    ]

    bars = ax_core.bar(
        centers,
        counts,
        width=bin_width * 0.88,
        color=bar_colors,
        edgecolor="#1E293B",
        linewidth=0.8,
        alpha=0.92,
        zorder=3,
    )

    # Vertical reference lines
    med = summary["median"]
    mean_val = summary["mean"]
    q25 = summary["q25"]
    q75 = summary["q75"]

    ax_core.axvline(med, color="#38BDF8", linestyle="--", linewidth=2.0, zorder=4, label=f"Median ({med:.0f}w)")
    ax_core.axvline(q25, color="#0EA5E9", linestyle=":", linewidth=1.5, zorder=4, alpha=0.75, label=f"Q1 ({q25:.0f}w)")
    ax_core.axvline(q75, color="#0EA5E9", linestyle=":", linewidth=1.5, zorder=4, alpha=0.75, label=f"Q3 ({q75:.0f}w)")
    ax_core.axvline(mean_val, color="#A855F7", linestyle="-.", linewidth=2.0, zorder=4, label=f"Mean ({mean_val:.1f}w)")
    ax_core.axvline(500, color="#F59E0B", linestyle="-", linewidth=2.5, zorder=5, label="Phase 1 Split (500w)")

    # Shaded regions
    ax_core.axvspan(0, 500, color="#0284C7", alpha=0.08, zorder=1)
    ax_core.axvspan(500, 800, color="#F43F5E", alpha=0.08, zorder=1)

    # Annotation callouts
    ax_core.annotate(
        "Standard Lyric Poems (≤ 500w)\n7,759 Poems (86.6%)\nMode: 80–120 words",
        xy=(120, max(counts) * 0.92),
        xytext=(160, max(counts) * 0.85),
        arrowprops=dict(facecolor="#38BDF8", arrowstyle="->", lw=1.5),
        color="#E2E8F0",
        fontsize=10.5,
        fontweight=600,
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#0F172A", edgecolor="#38BDF8", lw=1.2, alpha=0.95),
    )

    ax_core.annotate(
        "Phase 1 Soft-Window Split\n> 500 words chunked into\n250–400 word stanzas",
        xy=(500, max(counts) * 0.40),
        xytext=(530, max(counts) * 0.55),
        arrowprops=dict(facecolor="#F59E0B", arrowstyle="->", lw=1.5),
        color="#FDE68A",
        fontsize=10.5,
        fontweight=600,
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#0F172A", edgecolor="#F59E0B", lw=1.2, alpha=0.95),
    )

    ax_core.set_title("A. Primary Corpus Density & Lyric Core Distribution (0 – 800 Words)", fontsize=13, fontweight=700, color="#F8FAFC", pad=12, loc="left")
    ax_core.set_xlabel("Poem Word Count (words)", fontsize=11, color="#94A3B8", labelpad=8)
    ax_core.set_ylabel("Number of Poems", fontsize=11, color="#94A3B8", labelpad=8)
    ax_core.grid(axis="y", color="#1E293B", linestyle="--", linewidth=0.8, alpha=0.7, zorder=0)
    ax_core.legend(loc="upper right", frameon=True, facecolor="#0F172A", edgecolor="#334155", fontsize=9.5)
    ax_core.set_xlim(-10, 810)

    # -------------------------------------------------------------------------
    # PANEL 2: Full Heavy-Tail Distribution (Log10 scale)
    # -------------------------------------------------------------------------
    log_lengths = np.log10(np.maximum(1, lengths))
    bins_log = np.linspace(0, np.log10(max(lengths) * 1.1), 45)
    counts_log, edges_log = np.histogram(log_lengths, bins=bins_log)
    centers_log = (edges_log[:-1] + edges_log[1:]) / 2

    bar_colors_log = [
        "#0284C7" if 10**c <= 500 else "#F43F5E"
        for c in centers_log
    ]

    ax_log.bar(
        centers_log,
        counts_log,
        width=(bins_log[1] - bins_log[0]) * 0.88,
        color=bar_colors_log,
        edgecolor="#1E293B",
        linewidth=0.8,
        alpha=0.90,
        zorder=3,
    )

    log_500 = np.log10(500)
    ax_log.axvline(log_500, color="#F59E0B", linestyle="-", linewidth=2.5, zorder=5, label="500w Split")
    ax_log.axvline(np.log10(med), color="#38BDF8", linestyle="--", linewidth=1.8, zorder=4, label=f"Median ({med:.0f}w)")
    ax_log.axvline(np.log10(mean_val), color="#A855F7", linestyle="-.", linewidth=1.8, zorder=4, label=f"Mean ({mean_val:.0f}w)")

    # Custom log tick marks
    xticks_val = [10, 50, 100, 500, 1000, 5000, 20000, 100000]
    ax_log.set_xticks([np.log10(v) for v in xticks_val])
    ax_log.set_xticklabels([f"{v:,}" for v in xticks_val], fontsize=9, color="#CBD5E1")

    # Annotate epic outliers
    ax_log.annotate(
        "Narrative Epics & Volumes\n(Don Juan, Hiawatha, Prelude)\nUp to 125,056 words",
        xy=(np.log10(60000), 20),
        xytext=(np.log10(8000), 160),
        arrowprops=dict(facecolor="#FB7185", arrowstyle="->", lw=1.5),
        color="#FECDD3",
        fontsize=9.5,
        fontweight=600,
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#0F172A", edgecolor="#FB7185", lw=1.0, alpha=0.95),
    )

    ax_log.set_title("B. Complete Macro Corpus Distribution on Logarithmic Scale (1 – 125,000+ Words)", fontsize=13, fontweight=700, color="#F8FAFC", pad=12, loc="left")
    ax_log.set_xlabel("Poem Word Count (Logarithmic Scale)", fontsize=11, color="#94A3B8", labelpad=8)
    ax_log.set_ylabel("Number of Poems", fontsize=11, color="#94A3B8", labelpad=8)
    ax_log.grid(axis="y", color="#1E293B", linestyle="--", linewidth=0.8, alpha=0.7, zorder=0)
    ax_log.legend(loc="upper left", frameon=True, facecolor="#0F172A", edgecolor="#334155", fontsize=9.5)

    # -------------------------------------------------------------------------
    # PANEL 3: Executive Summary Statistics KPI Cards
    # -------------------------------------------------------------------------
    ax_card.axis("off")

    card_header = (
        "CORPUS SUMMARY METRICS\n"
        "8,955 Historical Poems (1798–1929)"
    )
    ax_card.text(0.04, 0.96, card_header, fontsize=13, fontweight=800, color="#F8FAFC", va="top")

    # KPI tiles
    kpis = [
        ("TOTAL WORDS", f"{summary['total_words']:,}", "3.71M historical tokens"),
        ("MEDIAN LENGTH", f"{summary['median']:.0f} words", f"IQR: {summary['iqr']:.0f}w (Q1: {summary['q25']:.0f}, Q3: {summary['q75']:.0f})"),
        ("MEAN ± STD", f"{summary['mean']:.1f} ± {summary['std']:.0f}", "Right-skewed by epics"),
        ("P90 / P95 / P99", f"{summary['p90']:.0f} / {summary['p95']:.0f} / {summary['p99']:,.0f}", "Heavy narrative tail"),
        ("MIN / MAX", f"{summary['min']} / {summary['max']:,} words", "1w fragment to 125k epic"),
        ("SKEW / KURTOSIS", f"+{summary['skewness']:.1f} / {summary['kurtosis']:.0f}", "Extreme Pareto power-law"),
    ]

    y_pos = 0.88
    for label, val, sub in kpis:
        rect = FancyBboxPatch((0.04, y_pos - 0.085), 0.92, 0.08, boxstyle="round,pad=0.02", facecolor="#0F172A", edgecolor="#1E293B", lw=1.2)
        ax_card.add_patch(rect)
        ax_card.text(0.08, y_pos - 0.02, label, fontsize=8.5, fontweight=700, color="#64748B", va="center")
        ax_card.text(0.08, y_pos - 0.055, val, fontsize=13.5, fontweight=800, color="#38BDF8", va="center")
        ax_card.text(0.92, y_pos - 0.055, sub, fontsize=8.5, color="#94A3B8", va="center", ha="right")
        y_pos -= 0.10

    # Phase 1 Chunking Strategy Card
    y_pos -= 0.01
    phase1_title = "PHASE 1 CHUNKING SPLIT (500-WORD THRESHOLD)"
    ax_card.text(0.04, y_pos, phase1_title, fontsize=10, fontweight=800, color="#F59E0B", va="top")

    # Intact Box
    y_pos -= 0.045
    rect_intact = FancyBboxPatch((0.04, y_pos - 0.095), 0.92, 0.09, boxstyle="round,pad=0.02", facecolor="#03203C", edgecolor="#0284C7", lw=1.2)
    ax_card.add_patch(rect_intact)
    ax_card.text(0.08, y_pos - 0.025, "POEMS ≤ 500 WORDS (KEPT INTACT)", fontsize=8.5, fontweight=700, color="#38BDF8")
    ax_card.text(0.08, y_pos - 0.065, f"{summary['short_intact_poems']['count']:,} Poems ({summary['short_intact_poems']['pct_poems']}%)", fontsize=12.5, fontweight=800, color="#F8FAFC")
    ax_card.text(0.92, y_pos - 0.065, f"{summary['short_intact_poems']['words']:,} words ({summary['short_intact_poems']['pct_words']}%)", fontsize=9.0, color="#94A3B8", ha="right")

    # Chunked Box
    y_pos -= 0.11
    rect_chunk = FancyBboxPatch((0.04, y_pos - 0.095), 0.92, 0.09, boxstyle="round,pad=0.02", facecolor="#3A0D18", edgecolor="#F43F5E", lw=1.2)
    ax_card.add_patch(rect_chunk)
    ax_card.text(0.08, y_pos - 0.025, "POEMS > 500 WORDS (STANZA CHUNKED)", fontsize=8.5, fontweight=700, color="#FB7185")
    ax_card.text(0.08, y_pos - 0.065, f"{summary['long_chunked_poems']['count']:,} Poems ({summary['long_chunked_poems']['pct_poems']}%)", fontsize=12.5, fontweight=800, color="#F8FAFC")
    ax_card.text(0.92, y_pos - 0.065, f"{summary['long_chunked_poems']['words']:,} words ({summary['long_chunked_poems']['pct_words']}%)", fontsize=9.0, color="#94A3B8", ha="right")

    # Explanatory note
    y_pos -= 0.125
    rect_note = FancyBboxPatch((0.04, y_pos - 0.075), 0.92, 0.075, boxstyle="round,pad=0.02", facecolor="#111827", edgecolor="#374151", lw=1.0)
    ax_card.add_patch(rect_note)
    note_txt = (
        "Methodology Note: The 13.4% of poems > 500 words contained 66.7% of all words\n"
        "in the corpus. Stanza-aligned chunking (250–400w) eliminates epic topic dilution\n"
        "while re-aggregation preserves exact poem-level topic distributions."
    )
    ax_card.text(0.08, y_pos - 0.038, note_txt, fontsize=8.0, color="#CBD5E1", va="center")

    fig.suptitle(
        "English Poetry Corpus (1798–1929): Empirical Poem-Length Distribution & Phase 1 Chunking Architecture",
        fontsize=16,
        fontweight=800,
        color="#F8FAFC",
        y=0.985,
    )

    fig.savefig(output_svg_path, format="svg", bbox_inches="tight", facecolor=fig.get_facecolor(), edgecolor="none")
    plt.close(fig)
    logger.info("Saved poem length histogram SVG to %s", output_svg_path)


def main():
    logger.info("Loading poems from %s ...", PARQUET_PATH)
    df = pd.read_parquet(PARQUET_PATH)
    lengths = df["poem_text"].apply(count_words).to_numpy()

    logger.info("Computing poem length distribution metrics (N=%d) ...", len(lengths))
    summary = compute_statistics(lengths)

    # 1. Save summary JSON
    json_path = DATA_DIR / "poem_length_summary_statistics.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    logger.info("Saved summary statistics JSON to %s", json_path)

    # Also mirror to outputs/topic_discovery/
    mirror_json = OUTPUT_DIR / "poem_length_summary_statistics.json"
    with open(mirror_json, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    # 2. Render SVG
    svg_out = OUTPUT_DIR / "poetry_poem_length_histogram.svg"
    render_histogram_svg(lengths, summary, svg_out)

    # Also copy to data/topics/
    data_svg = DATA_DIR / "poetry_poem_length_histogram.svg"
    data_svg.write_bytes(svg_out.read_bytes())
    logger.info("Mirrored SVG to %s", data_svg)

    print("\n=== Corpus Poem-Length Summary Statistics ===")
    print(f"Total Poems: {summary['n_poems']:,}")
    print(f"Total Words: {summary['total_words']:,}")
    print(f"Median: {summary['median']} words (IQR: {summary['iqr']} words)")
    print(f"Mean ± Std: {summary['mean']} ± {summary['std']} words")
    print(f"P90 / P95 / P99: {summary['p90']} / {summary['p95']} / {summary['p99']} words")
    print(f"Min / Max: {summary['min']} / {summary['max']:,} words")
    print(f"Short poems (<= 500w): {summary['short_intact_poems']['count']:,} ({summary['short_intact_poems']['pct_poems']}%) holding {summary['short_intact_poems']['words']:,} words ({summary['short_intact_poems']['pct_words']}%)")
    print(f"Long poems (> 500w): {summary['long_chunked_poems']['count']:,} ({summary['long_chunked_poems']['pct_poems']}%) holding {summary['long_chunked_poems']['words']:,} words ({summary['long_chunked_poems']['pct_words']}%)")


if __name__ == "__main__":
    main()
