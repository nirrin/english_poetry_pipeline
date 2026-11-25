#!/usr/bin/env python3
"""Phase 6: Diachronic Interpretation, Topic Cards & Visual Analytics for D-ETM.

Generates:
1. Grounded Topic Inspection Cards HTML gallery (outputs/detm/topic_inspection_cards.html).
2. Author-Macro-Averaged Decadal Prevalence CSV & SVG (outputs/detm/decadal_topic_prevalence.svg).
3. Intra-Topic Lexical Drift Heatmaps SVG for selected topics.
4. Internal Thematic Arc SVG across chunks of long canonical poems.
"""

from __future__ import annotations

import argparse
import html
import json
import logging
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd

from src.author_audit import DECADE_SLICES
from src.detm import (
    DETM_TOPIC_NAMES,
    compute_detm_author_macro_prevalence,
    compute_detm_dual_perspective_prevalence,
    generate_decadal_prevalence_svg,
    generate_intra_topic_lexical_drift_heatmap_svg,
    generate_topic_inspection_card,
    load_detm_bundle,
    render_topic_inspection_cards_html,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("detm_visuals")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate D-ETM visual analytics.")
    parser.add_argument(
        "--run-dir",
        type=Path,
        required=True,
        help="Directory containing trained model outputs (theta_chunks.npy, beta_dynamic.npy)",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("data/detm"),
        help="Directory containing vocab.json and detm_chunk_metadata.parquet",
    )
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=Path("data/cache"),
        help="Directory containing lemma_to_surface.json",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs/detm"),
        help="Directory to save HTML cards and SVG visual deliverables",
    )
    return parser.parse_args()


def generate_long_poem_internal_arc_svg(
    chunk_df: pd.DataFrame,
    theta_chunks: np.ndarray,
    target_poem_titles: List[str],
    output_path: Path,
) -> None:
    """Plot internal thematic progression across chunks 0 ... M for canonical long works."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Find matching poems
    matched_poems = []
    for title_query in target_poem_titles:
        sub = chunk_df[chunk_df["poem_title"].astype(str).str.contains(title_query, case=False, na=False)]
        if not sub.empty:
            p_id = sub["poem_id"].iloc[0]
            matched_poems.append((p_id, sub["poem_title"].iloc[0], sub["author"].iloc[0]))

    if not matched_poems:
        # Fallback to poems with the highest chunk count
        top_long_poems = chunk_df["poem_id"].value_counts().head(3).index.tolist()
        for p_id in top_long_poems:
            sub = chunk_df[chunk_df["poem_id"] == p_id]
            matched_poems.append((p_id, sub["poem_title"].iloc[0], sub["author"].iloc[0]))

    width = 1100
    panel_height = 200
    total_height = 60 + len(matched_poems) * panel_height + 40
    margin_left = 60
    margin_right = 280
    plot_width = width - margin_left - margin_right

    colors = ["#58a6ff", "#3fb950", "#f85149", "#d29922", "#bc8cff"]

    svg_parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {total_height}" width="100%" height="100%" style="background-color: #0A0E1A; font-family: -apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, sans-serif;">',
        f'<text x="{margin_left}" y="32" fill="#38BDF8" font-size="16" font-weight="600">Internal Thematic Arc of Canonical Long Poems Across Chunks</text>',
    ]

    for p_idx, (p_id, p_title, author) in enumerate(matched_poems):
        p_mask = (chunk_df["poem_id"] == p_id).to_numpy()
        p_chunks = chunk_df[p_mask].sort_values(by="chunk_index")
        p_indices = p_chunks.index.to_numpy()
        p_theta = theta_chunks[p_indices]  # (M, K)
        n_chunks = len(p_theta)

        top_topics = np.argsort(p_theta.mean(axis=0))[::-1][:3]

        top_y = 60 + p_idx * panel_height
        svg_parts.append(f'<text x="{margin_left}" y="{top_y + 18}" fill="#38BDF8" font-size="13" font-weight="600">{author} — "{p_title[:50]}" ({n_chunks} chunks)</text>')
        svg_parts.append(f'<rect x="{margin_left}" y="{top_y + 26}" width="{plot_width}" height="{panel_height - 55}" fill="#0E1626" stroke="#1E293B" stroke-width="1" rx="4"/>')

        for c_idx, k in enumerate(top_topics):
            color = colors[c_idx % len(colors)]
            points = []
            for i in range(n_chunks):
                x = margin_left + (i / max(1, n_chunks - 1)) * plot_width
                y = (top_y + 26 + panel_height - 55) - float(p_theta[i, k]) * (panel_height - 65)
                points.append(f"{x:.1f},{y:.1f}")
            polyline = " ".join(points)
            svg_parts.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.5" points="{polyline}"/>')

            # Legend with canonical topic names
            leg_x = margin_left + plot_width + 12
            leg_y = top_y + 40 + c_idx * 20
            t_name = DETM_TOPIC_NAMES.get(k, f"Topic {k:02d}")
            svg_parts.append(f'<circle cx="{leg_x}" cy="{leg_y - 3}" r="4" fill="{color}"/>')
            svg_parts.append(f'<text x="{leg_x + 10}" y="{leg_y}" fill="#E2E8F0" font-size="10.5">{html.escape(t_name[:36])}</text>')

    svg_parts.append('</svg>')
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(svg_parts))
    logger.info("Saved Long Poem Internal Arc SVG to %s.", output_path)


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    logger.info("Loading trained D-ETM outputs from %s ...", args.run_dir)
    theta_chunks = np.load(args.run_dir / "theta_chunks.npy")
    beta = np.load(args.run_dir / "beta_dynamic.npy")

    with open(args.data_dir / "vocab.json", "r", encoding="utf-8") as f:
        vocab = json.load(f)

    meta_df = pd.read_parquet(args.data_dir / "detm_chunk_metadata.parquet")
    logger.info("Loaded metadata for %d chunks; Theta shape: %s; Beta shape: %s.", len(meta_df), theta_chunks.shape, beta.shape)

    # Load authentic surface mapping if present
    surface_path = args.cache_dir / "lemma_to_surface.json"
    lemma_to_surface = None
    if surface_path.exists():
        logger.info("Loading lemma-to-surface dictionary from %s ...", surface_path)
        with open(surface_path, "r", encoding="utf-8") as f:
            lemma_to_surface = {k: Counter(v) for k, v in json.load(f).items()}

    # 1. Grounded Topic Inspection Cards
    logger.info("Generating Topic Inspection Cards for all %d topics...", beta.shape[1])
    cards = []
    for k in range(beta.shape[1]):
        card = generate_topic_inspection_card(
            topic_idx=k,
            beta=beta,
            theta_chunks=theta_chunks,
            chunk_df=meta_df,
            vocab=vocab,
            lemma_to_surface=lemma_to_surface,
            top_n_words=15,
            top_n_excerpts=3,
        )
        cards.append(card)

    cards_json_path = args.output_dir / "topic_inspection_cards.json"
    with open(cards_json_path, "w", encoding="utf-8") as f:
        json.dump(cards, f, indent=2)
    logger.info("Saved Topic Inspection Cards JSON to %s.", cards_json_path)

    cards_html_path = args.output_dir / "topic_inspection_cards.html"
    render_topic_inspection_cards_html(cards, cards_html_path)

    # 2. Dual-Perspective Decadal Topic Prevalence (Author-Balanced vs. Poem-Weighted)
    logger.info("Computing Dual-Perspective Decadal Topic Prevalence...")
    (
        poem_topic_df,
        balanced_decadal_trends,
        market_decadal_trends,
        tanh_decadal_trends,
    ) = compute_detm_dual_perspective_prevalence(
        chunk_df=meta_df,
        theta_chunks=theta_chunks,
        id_col="poem_id",
        author_col="author",
        time_slice_col="time_slice",
    )
    trends_csv_path = args.output_dir / "author_balanced_decadal_trends.csv"
    balanced_decadal_trends.to_csv(trends_csv_path, index=False)
    logger.info("Saved balanced decadal trends CSV to %s.", trends_csv_path)

    market_csv_path = args.output_dir / "poem_weighted_decadal_trends.csv"
    market_decadal_trends.to_csv(market_csv_path, index=False)
    logger.info("Saved poem-weighted decadal trends CSV to %s.", market_csv_path)

    tanh_csv_path = args.output_dir / "option_a_tanh_decadal_trends.csv"
    tanh_decadal_trends.to_csv(tanh_csv_path, index=False)
    logger.info("Saved option A tanh decadal trends CSV to %s.", tanh_csv_path)

    topic_cols = [c for c in balanced_decadal_trends.columns if c.startswith("topic_")]
    
    # SVG 1: Author-Balanced (Default)
    prevalence_svg_path = args.output_dir / "decadal_topic_prevalence.svg"
    generate_decadal_prevalence_svg(
        trends_df=balanced_decadal_trends,
        topic_cols=topic_cols,  # All 30 topics with selectable HTML table legend
        output_path=prevalence_svg_path,
        title="D-ETM Author-Balanced Decadal Topic Prevalence (Cultural Voice Diversity)",
        subtitle="Longitudinal thematic trajectories balanced across 89 authors (13 decades: 1798–1929)",
        include_legend=False,
    )
    # Also save author-specific named copy
    author_svg_path = args.output_dir / "decadal_topic_prevalence_author.svg"
    generate_decadal_prevalence_svg(
        trends_df=balanced_decadal_trends,
        topic_cols=topic_cols,
        output_path=author_svg_path,
        title="D-ETM Author-Balanced Decadal Topic Prevalence (Cultural Voice Diversity)",
        subtitle="Longitudinal thematic trajectories balanced across 89 authors (13 decades: 1798–1929)",
        include_legend=False,
    )

    # SVG 2: Poem-Weighted (Market Volume)
    market_svg_path = args.output_dir / "decadal_topic_prevalence_market.svg"
    generate_decadal_prevalence_svg(
        trends_df=market_decadal_trends,
        topic_cols=topic_cols,
        output_path=market_svg_path,
        title="D-ETM Poem-Weighted Decadal Topic Prevalence (Print Market Volume)",
        subtitle="Raw publication prevalence across 8,955 poems / 13,871 strophic chunks (1798–1929)",
        include_legend=False,
    )

    # 3. Intra-Topic Lexical Drift Heatmaps
    logger.info("Generating Lexical Drift Heatmaps for representative topics...")
    for k in range(min(5, beta.shape[1])):
        drift_svg_path = args.output_dir / f"lexical_drift_topic_{k:02d}.svg"
        generate_intra_topic_lexical_drift_heatmap_svg(
            topic_idx=k,
            beta=beta,
            vocab=vocab,
            output_path=drift_svg_path,
        )

    # 4. Long Poem Internal Thematic Arc
    logger.info("Generating Internal Arc of Long Canonical Poems...")
    arc_svg_path = args.output_dir / "long_poem_internal_arc.svg"
    generate_long_poem_internal_arc_svg(
        chunk_df=meta_df,
        theta_chunks=theta_chunks,
        target_poem_titles=["Ancient Mariner", "Prelude", "Idylls of the King", "Don Juan"],
        output_path=arc_svg_path,
    )

    logger.info("=== Visual Analytics Generation Complete! Check outputs at %s ===", args.output_dir)


if __name__ == "__main__":
    main()
