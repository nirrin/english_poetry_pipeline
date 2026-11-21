#!/usr/bin/env python3
"""Execute Polythematic Margin Modeling & Author Thematic Radar Profiles (Option 4).

Generates:
  1. data/topics/polythematic_hybrid_poems.csv (& .parquet)
  2. data/topics/author_thematic_profiles.csv
  3. outputs/topic_discovery/author_thematic_radars.png (300 DPI publication composite)
  4. outputs/topic_discovery/author_thematic_radars.svg (& data/topics/author_thematic_radars.svg)
"""
from __future__ import annotations

import argparse
import html
import json
import logging
from pathlib import Path
import xml.etree.ElementTree as ET

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.special import softmax

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("author_radar")


def compute_author_profiles_and_hybrids(
    df: pd.DataFrame,
    embs: np.ndarray,
    macro_cat: pd.DataFrame,
    output_dir: Path,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Calculate 12-dimensional continuous macro posteriors and author signatures."""
    logger.info("Computing isotropic centered macro affinities and posteriors...")
    corpus_mean = np.mean(embs, axis=0, keepdims=True)
    macro_ids = sorted(macro_cat["macro_id"].unique().tolist())
    n_macros = len(macro_ids)

    # Compute normalized macro centroids
    macro_centroids = []
    for mid in macro_ids:
        idx = df[df["primary_macro_id"] == mid].index
        c = embs[idx].mean(axis=0) if len(idx) > 0 else np.zeros(embs.shape[1], dtype=np.float32)
        macro_centroids.append(c / (np.linalg.norm(c) + 1e-9))
    macro_matrix = np.vstack(macro_centroids)

    norm_macro = (macro_matrix - corpus_mean) / np.linalg.norm(macro_matrix - corpus_mean, axis=1, keepdims=True)
    norm_emb = (embs - corpus_mean) / np.linalg.norm(embs - corpus_mean, axis=1, keepdims=True)

    sims = norm_emb @ norm_macro.T
    tau_macro = 0.10
    macro_probs = softmax(sims / tau_macro, axis=1)

    # Titles mapping
    macro_titles = dict(zip(macro_cat["macro_id"], macro_cat["macro_title"]))
    macro_keywords = dict(zip(macro_cat["macro_id"], macro_cat["macro_keywords_summary"]))

    # 1. Polythematic Hybrid Detection
    logger.info("Classifying polythematic hybrid poems...")
    score_gap = df["primary_macro_score"] - df["secondary_macro_score"]
    prob_gap = df["primary_macro_probability"] - df["secondary_macro_probability"]

    is_dual_active = (df["primary_macro_score"] >= 0.55) & (df["secondary_macro_score"] >= 0.55)
    is_boundary_margin = (score_gap <= 0.05) & (df["primary_macro_score"] >= 0.45) & (~df["is_theme_abstained"])
    is_polythematic = is_dual_active | is_boundary_margin

    hybrid_categories = []
    for _, row in df.iterrows():
        p_t = row["primary_macro_title"]
        s_t = row["secondary_macro_title"]
        if row["is_theme_abstained"]:
            hybrid_categories.append("Abstained / Unassigned")
        else:
            sorted_t = sorted([p_t, s_t])
            hybrid_categories.append(f"{sorted_t[0]} ⟷ {sorted_t[1]}")

    df_poly = df.copy()
    df_poly["is_dual_active"] = is_dual_active
    df_poly["is_boundary_margin"] = is_boundary_margin
    df_poly["is_polythematic_hybrid"] = is_polythematic
    df_poly["hybrid_tradition_pair"] = hybrid_categories
    df_poly["score_margin_gap"] = score_gap.round(4)
    df_poly["probability_margin_gap"] = prob_gap.round(4)
    df_poly["thematic_entropy_normalized"] = (df["macro_entropy"] / np.log2(n_macros)).round(4)

    # Filter strictly to hybrid poems for the focused catalog
    hybrids_only = df_poly[is_polythematic].copy().reset_index(drop=True)
    hybrid_cols = [
        "gutenberg_id", "title", "author", "poem_title", "decade",
        "primary_macro_id", "primary_macro_title", "primary_macro_score", "primary_macro_probability",
        "secondary_macro_id", "secondary_macro_title", "secondary_macro_score", "secondary_macro_probability",
        "is_dual_active", "is_boundary_margin", "score_margin_gap", "probability_margin_gap",
        "hybrid_tradition_pair", "macro_entropy", "thematic_entropy_normalized"
    ]
    hybrids_export = hybrids_only[hybrid_cols].sort_values("macro_entropy", ascending=False)
    
    hybrids_export_path = output_dir / "polythematic_hybrid_poems.csv"
    hybrids_export.to_csv(hybrids_export_path, index=False)
    try:
        hybrids_export.to_parquet(output_dir / "polythematic_hybrid_poems.parquet", index=False)
    except Exception:
        pass
    logger.info("Exported %d polythematic hybrid poems to %s", len(hybrids_export), hybrids_export_path)

    # 2. Author-Level Thematic Signatures
    logger.info("Computing author-level thematic radar profiles across all 89 poets...")
    authors = sorted(df["author"].unique())
    author_records = []

    for a in authors:
        idx = df[df["author"] == a].index
        n = len(idx)
        if n == 0:
            continue
        mean_p = macro_probs[idx].mean(axis=0)
        
        # Dominant & Secondary Macro
        ranked_indices = np.argsort(-mean_p)
        top1_idx = int(ranked_indices[0])
        top2_idx = int(ranked_indices[1])
        top1_mid = int(macro_ids[top1_idx])
        top2_mid = int(macro_ids[top2_idx])
        top1_share = float(mean_p[top1_idx])
        top2_share = float(mean_p[top2_idx])

        # Shannon Entropy across 13 macros (bits)
        ent = float(-np.sum(mean_p * np.log2(np.clip(mean_p, 1e-12, 1.0))))
        norm_ent = float(ent / np.log2(n_macros))

        # Stylistic Breadth Classification
        if top1_share >= 0.40:
            breadth_tier = "Specialist / Monographic"
        elif (top1_share + top2_share) >= 0.55:
            breadth_tier = "Bicultural / Dual-Core"
        elif ent >= 3.35:
            breadth_tier = "Universalist / Pan-Thematic"
        else:
            breadth_tier = "Multi-Tradition Lyricist"

        # Percentage of author's poems that are hybrid
        author_hybrids_count = int(is_polythematic[idx].sum())
        hybrid_rate = float(author_hybrids_count / n)

        rec = {
            "author": a,
            "poem_count": n,
            "author_thematic_entropy": round(ent, 4),
            "author_entropy_normalized": round(norm_ent, 4),
            "breadth_tier": breadth_tier,
            "dominant_macro_id": top1_mid,
            "dominant_macro_title": macro_titles[top1_mid],
            "dominant_macro_share": round(top1_share, 4),
            "secondary_macro_id": top2_mid,
            "secondary_macro_title": macro_titles[top2_mid],
            "secondary_macro_share": round(top2_share, 4),
            "hybrid_poems_count": author_hybrids_count,
            "hybrid_poems_percentage": round(hybrid_rate * 100, 2),
        }
        for p_idx, mid in enumerate(macro_ids):
            rec[f"M{mid}_prob"] = round(float(mean_p[p_idx]), 4)
            rec[f"M{mid}_title"] = macro_titles[mid]

        author_records.append(rec)

    author_df = pd.DataFrame(author_records).sort_values("poem_count", ascending=False).reset_index(drop=True)
    author_profiles_path = output_dir / "author_thematic_profiles.csv"
    author_df.to_csv(author_profiles_path, index=False)
    logger.info("Exported %d author thematic profiles to %s", len(author_df), author_profiles_path)

    return hybrids_export, author_df


def render_radar_png(author_df: pd.DataFrame, macro_cat: pd.DataFrame, out_path: Path):
    """Generate high-resolution 300 DPI multi-panel radar chart composite figure."""
    logger.info("Rendering 300 DPI Radar Chart PNG figure...")
    n_macros = len(macro_cat)
    angles = np.linspace(0, 2 * np.pi, n_macros, endpoint=False).tolist()
    angles += angles[:1]  # Complete the circle

    # Axis short labels generated dynamically
    short_labels = []
    for _, r in macro_cat.sort_values("macro_id").iterrows():
        mid = int(r["macro_id"])
        t = str(r["macro_title"]).split(",")[0].split("&")[0].strip()
        short_labels.append(f"M{mid}: {t}")

    fig = plt.figure(figsize=(20, 12), dpi=300, facecolor="#0B0F19")
    gs = fig.add_gridspec(2, 4, wspace=0.35, hspace=0.38, top=0.90, bottom=0.08, left=0.06, right=0.96)

    # 1. Main Feature Panel (Top Left 2x2): 4 Contrasting Canonical Archetypes
    ax_main = fig.add_subplot(gs[0:2, 0:2], polar=True, facecolor="#111827")
    ax_main.set_theta_offset(np.pi / 2)
    ax_main.set_theta_direction(-1)

    archetypes = [
        ("Walt Whitman", "#10B981", "Whitman (Universalist, H=3.52)"),
        ("Sara Teasdale", "#38BDF8", "Teasdale (Pure Lyricist, H=3.27)"),
        ("Paul Laurence Dunbar", "#F59E0B", "Dunbar (Dialect/Ballad, H=3.17)"),
        ("Emily Dickinson", "#EC4899", "Dickinson (Pithy Persona, H=3.28)"),
    ]

    prob_cols = [f"M{i}_prob" for i in macro_cat.sort_values("macro_id")["macro_id"]]

    for poet_name, color, label in archetypes:
        p_row = author_df[author_df["author"] == poet_name]
        if not p_row.empty:
            vals = p_row[prob_cols].values[0].tolist()
            vals += vals[:1]
            ax_main.plot(angles, vals, color=color, linewidth=2.5, label=label)
            ax_main.fill(angles, vals, color=color, alpha=0.15)

    ax_main.set_xticks(angles[:-1])
    ax_main.set_xticklabels(short_labels, color="#E2E8F0", fontsize=9, fontweight="bold")
    ax_main.tick_params(colors="#64748B", pad=12)
    ax_main.set_ylim(0, 0.40)
    ax_main.set_yticks([0.10, 0.20, 0.30])
    ax_main.set_yticklabels(["10%", "20%", "30%"], color="#94A3B8", fontsize=8)
    ax_main.grid(color="#334155", linestyle="--", alpha=0.7)
    ax_main.spines["polar"].set_color("#475569")
    ax_main.set_title("Panel A: Archetypal Poet Radar Overlay\n(Universalist vs. Pure Lyricist vs. Dialect vs. Persona)",
                      color="#F8FAFC", fontsize=13, fontweight="bold", pad=20)
    ax_main.legend(loc="upper right", bbox_to_anchor=(1.35, 1.15), frameon=True, facecolor="#1E293B",
                   edgecolor="#334155", fontsize=8, labelcolor="#F1F5F9")

    # 2. Small Multiples Grid (Right 2x2): 4 Additional Canonical Masters
    masters = [
        ("Percy Bysshe Shelley", "#A855F7", "P. B. Shelley (Myth/Sublime)"),
        ("Alfred, Lord Tennyson", "#EAB308", "A. Tennyson (Chivalric Epic)"),
        ("Edgar Lee Masters", "#EF4444", "E. L. Masters (Spoon River 47%)"),
        ("Thomas Hardy", "#6366F1", "Thomas Hardy (Philosophical)"),
    ]

    grid_positions = [(0, 2), (0, 3), (1, 2), (1, 3)]
    for idx, (poet_name, color, label) in enumerate(masters):
        r, c = grid_positions[idx]
        ax_sub = fig.add_subplot(gs[r, c], polar=True, facecolor="#111827")
        ax_sub.set_theta_offset(np.pi / 2)
        ax_sub.set_theta_direction(-1)

        p_row = author_df[author_df["author"] == poet_name]
        if not p_row.empty:
            vals = p_row[prob_cols].values[0].tolist()
            vals += vals[:1]
            ax_sub.plot(angles, vals, color=color, linewidth=2.0)
            ax_sub.fill(angles, vals, color=color, alpha=0.25)
            h_val = p_row["author_thematic_entropy"].values[0]
            ax_sub.set_title(f"{poet_name}\n(H = {h_val:.2f} bits)", color="#F1F5F9", fontsize=10, fontweight="bold", pad=12)

        ax_sub.set_xticks(angles[:-1])
        ax_sub.set_xticklabels(short_labels, color="#94A3B8", fontsize=6)
        ax_sub.tick_params(colors="#475569", pad=6)
        ax_sub.set_ylim(0, 0.45)
        ax_sub.set_yticks([0.15, 0.30])
        ax_sub.set_yticklabels(["", ""], color="#64748B", fontsize=6)
        ax_sub.grid(color="#1E293B", linestyle=":", alpha=0.8)
        ax_sub.spines["polar"].set_color("#334155")

    fig.suptitle(f"Historical English Poetry (1798–1929): {n_macros}-Axis Author Thematic Radar Profiles",
                 color="#FFFFFF", fontsize=18, fontweight="bold", y=0.98)
    
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, facecolor=fig.get_facecolor(), edgecolor="none", bbox_inches="tight")
    plt.close()
    logger.info("Saved Radar Chart PNG to %s", out_path)


def render_radar_svg(author_df: pd.DataFrame, macro_cat: pd.DataFrame, out_path: Path):
    """Generate interactive publication-grade vector SVG dashboard with dark-mode styling."""
    logger.info("Rendering interactive standalone SVG Radar dashboard...")
    n_macros = len(macro_cat)
    width = 1600
    height = 950
    cx = 500
    cy = 480
    r_max = 320

    short_titles = []
    for _, r in macro_cat.sort_values("macro_id").iterrows():
        mid = int(r["macro_id"])
        t = str(r["macro_title"]).split(",")[0].split("&")[0].strip()
        short_titles.append(f"M{mid}: {html.escape(t)}")

    angles = [i * 2 * np.pi / n_macros - np.pi / 2 for i in range(n_macros)]

    svg_lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%">',
        '<defs>',
        '  <style>',
        '    @import url("https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&amp;family=Inter:wght@400;500;600;700&amp;display=swap");',
        '    text { font-family: "Inter", sans-serif; }',
        '    .title { font-family: "Cinzel", serif; font-size: 26px; font-weight: 700; fill: #F8FAFC; }',
        '    .subtitle { font-size: 13px; fill: #94A3B8; }',
        '    .axis-label { font-size: 11px; font-weight: 600; fill: #E2E8F0; text-anchor: middle; dominant-baseline: middle; }',
        '    .grid-circle { fill: none; stroke: #334155; stroke-dasharray: 4,4; stroke-width: 1; }',
        '    .spoke { stroke: #334155; stroke-width: 1; }',
        '    .radar-polygon { fill-opacity: 0.22; stroke-width: 2.5; transition: all 0.3s ease; }',
        '    .radar-polygon:hover { fill-opacity: 0.45; stroke-width: 4; filter: drop-shadow(0 0 8px rgba(255,255,255,0.4)); }',
        '    .card { fill: #111827; stroke: #1E293B; rx: 10px; }',
        '  </style>',
        '</defs>',
        f'<rect width="{width}" height="{height}" fill="#0B0F19"/>',
        f'<text x="50" y="55" class="title">{n_macros}-Axis Author Thematic Radar Profiles (1798–1929)</text>',
        f'<text x="50" y="80" class="subtitle">Continuous Kolmogorov Posteriors Pr(M | Poet) across {n_macros} Scholarly Traditions</text>',
    ]

    # Draw Concentric Grid Rings
    for level, pct in [(0.10, "10%"), (0.20, "20%"), (0.30, "30%"), (0.40, "40%")]:
        r = r_max * (level / 0.40)
        svg_lines.append(f'<circle cx="{cx}" cy="{cy}" r="{r:.1f}" class="grid-circle"/>')
        svg_lines.append(f'<text x="{cx + 5}" y="{cy - r + 12}" fill="#64748B" font-size="9">{pct}</text>')

    # Draw Spokes & Labels
    macro_ids = macro_cat.sort_values("macro_id")["macro_id"].tolist()
    for mid in range(n_macros):
        ang = angles[mid]
        actual_mid = macro_ids[mid]
        x_end = cx + r_max * np.cos(ang)
        y_end = cy + r_max * np.sin(ang)
        svg_lines.append(f'<line x1="{cx}" y1="{cy}" x2="{x_end:.1f}" y2="{y_end:.1f}" class="spoke" data-macro-id="{actual_mid}"/>')
        
        # Label offset
        x_lbl = cx + (r_max + 38) * np.cos(ang)
        y_lbl = cy + (r_max + 38) * np.sin(ang)
        svg_lines.append(f'<text x="{x_lbl:.1f}" y="{y_lbl:.1f}" class="axis-label" data-macro-id="{actual_mid}">{short_titles[mid]}</text>')

    # 4 Canonical Overlaid Poets
    active_poets = [
        ("Walt Whitman", "#10B981", "Walt Whitman (Universalist)"),
        ("Sara Teasdale", "#38BDF8", "Sara Teasdale (Pure Lyricist)"),
        ("Paul Laurence Dunbar", "#F59E0B", "Paul Laurence Dunbar (Dialect)"),
        ("Emily Dickinson", "#EC4899", "Emily Dickinson (Pithy Persona)"),
    ]

    prob_cols = [f"M{i}_prob" for i in macro_cat.sort_values("macro_id")["macro_id"]]

    for poet_name, color, label in active_poets:
        p_row = author_df[author_df["author"] == poet_name]
        if not p_row.empty:
            vals = p_row[prob_cols].values[0]
            pts = []
            for mid in range(n_macros):
                val = vals[mid]
                r = r_max * min(1.0, (val / 0.40))
                px = cx + r * np.cos(angles[mid])
                py = cy + r * np.sin(angles[mid])
                pts.append(f"{px:.1f},{py:.1f}")
            pts_str = " ".join(pts)
            raw_title = p_row["dominant_macro_title"].values[0]
            esc_label = html.escape(label)
            esc_title = html.escape(raw_title)
            svg_lines.append(f'<polygon points="{pts_str}" fill="{color}" stroke="{color}" class="radar-polygon">')
            svg_lines.append(f'  <title>{esc_label}\nPeak: {esc_title} ({p_row["dominant_macro_share"].values[0]*100:.1f}%)\nEntropy: {p_row["author_thematic_entropy"].values[0]:.2f} bits</title>')
            svg_lines.append('</polygon>')

    # Center Origin Dot
    svg_lines.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="#64748B"/>')

    # Right Side Summary Cards & Metrics Table
    card_x = 980
    card_w = 570
    svg_lines.append(f'<rect x="{card_x}" y="110" width="{card_w}" height="780" class="card"/>')
    svg_lines.append(f'<text x="{card_x + 25}" y="145" fill="#F8FAFC" font-size="16" font-weight="700">Poet Thematic Archetypes &amp; Entropy Metrics</text>')
    svg_lines.append(f'<text x="{card_x + 25}" y="170" fill="#94A3B8" font-size="12">Normalized Shannon Entropy H(M) measures multi-tradition breadth</text>')

    # Table Header
    y_t = 210
    svg_lines.append(f'<rect x="{card_x + 20}" y="{y_t - 20}" width="{card_w - 40}" height="30" fill="#1E293B" rx="6"/>')
    svg_lines.append(f'<text x="{card_x + 30}" y="{y_t}" fill="#94A3B8" font-size="11" font-weight="600">Poet</text>')
    svg_lines.append(f'<text x="{card_x + 180}" y="{y_t}" fill="#94A3B8" font-size="11" font-weight="600">Dominant Macro</text>')
    svg_lines.append(f'<text x="{card_x + 370}" y="{y_t}" fill="#94A3B8" font-size="11" font-weight="600">Entropy</text>')
    svg_lines.append(f'<text x="{card_x + 460}" y="{y_t}" fill="#94A3B8" font-size="11" font-weight="600">Archetype</text>')

    showcase_poets = [
        "Walt Whitman", "Thomas Hardy", "Percy Bysshe Shelley", "W. B. Yeats",
        "Sara Teasdale", "Paul Laurence Dunbar", "Emily Dickinson", "Alfred, Lord Tennyson",
        "Edgar Lee Masters", "Edward Lear"
    ]

    for idx, p_name in enumerate(showcase_poets):
        p_row = author_df[author_df["author"] == p_name]
        if p_row.empty:
            continue
        y_r = y_t + 42 + idx * 42
        r_data = p_row.iloc[0]
        dom_mid = int(r_data.get("dominant_macro_id", 0))
        
        # Highlight color for overlaid poets
        p_color = "#38BDF8"
        for oname, ocol, _ in active_poets:
            if oname == p_name:
                p_color = ocol
                break

        svg_lines.append(f'<g class="author-row" data-macro-id="{dom_mid}">')
        svg_lines.append(f'  <circle cx="{card_x + 35}" cy="{y_r - 4}" r="5" fill="{p_color}"/>')
        svg_lines.append(f'  <text x="{card_x + 48}" y="{y_r}" fill="#F1F5F9" font-size="12" font-weight="600">{p_name[:16]}</text>')
        dom_title = r_data["dominant_macro_title"]
        if "Chivalric" in dom_title: dom_title = "Chivalric Saga"
        elif "Nocturne" in dom_title: dom_title = "Nocturne Sublime"
        elif "Dialect" in dom_title: dom_title = "Dialect Ballad"
        elif "Sonnets" in dom_title: dom_title = "Italianate Sonnets"
        elif "Midwestern" in dom_title: dom_title = "Spoon River Realism"
        elif "Victorian" in dom_title: dom_title = "Nonsense / Satire"
        elif "Seasonal" in dom_title: dom_title = "Seasonal Pastoral"

        svg_lines.append(f'  <text x="{card_x + 180}" y="{y_r}" fill="#CBD5E1" font-size="11">{dom_title} ({r_data["dominant_macro_share"]*100:.0f}%)</text>')
        svg_lines.append(f'  <text x="{card_x + 370}" y="{y_r}" fill="#38BDF8" font-size="11" font-weight="600">{r_data["author_thematic_entropy"]:.2f} b</text>')
        tier_short = r_data["breadth_tier"].split()[0]
        svg_lines.append(f'  <text x="{card_x + 460}" y="{y_r}" fill="#A855F7" font-size="11">{tier_short}</text>')
        svg_lines.append('</g>')

    # Footer note in Card
    svg_lines.append(f'<text x="{card_x + 25}" y="710" fill="#64748B" font-size="11">Legend:</text>')
    for l_idx, (p_name, col, desc) in enumerate(active_poets):
        lx = card_x + 25 + (l_idx % 2) * 260
        ly = 735 + (l_idx // 2) * 26
        svg_lines.append(f'<rect x="{lx}" y="{ly - 10}" width="14" height="14" fill="{col}" rx="3"/>')
        svg_lines.append(f'<text x="{lx + 22}" y="{ly + 2}" fill="#E2E8F0" font-size="11">{desc}</text>')

    svg_lines.append('</svg>')

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(svg_lines), encoding="utf-8")
    logger.info("Saved Radar Chart SVG to %s", out_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=Path("data/corpus/parsed_poems.parquet"))
    parser.add_argument("--embeddings", type=Path, default=Path("data/cache/parsed_poems_embeddings.npy"))
    parser.add_argument("--assignments", type=Path, default=Path("data/topics/two_tier_assignments_all.parquet"))
    parser.add_argument("--macro-catalog", type=Path, default=Path("data/topics/two_tier_macro_catalog.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/topics"))
    parser.add_argument("--figures-dir", type=Path, default=Path("outputs/topic_discovery"))
    args = parser.parse_args()

    logger.info("Loading corpus, embeddings, and macro catalog...")
    df = pd.read_parquet(args.assignments)
    embs = np.load(args.embeddings)
    macro_cat = pd.read_csv(args.macro_catalog)

    hybrids_df, author_df = compute_author_profiles_and_hybrids(df, embs, macro_cat, args.output_dir)

    # Render Visualizations
    png_path = args.figures_dir / "author_thematic_radars.png"
    render_radar_png(author_df, macro_cat, png_path)

    svg_path = args.figures_dir / "author_thematic_radars.svg"
    render_radar_svg(author_df, macro_cat, svg_path)

    # Mirror SVG to data/topics for distribution
    mirror_svg = args.output_dir / "author_thematic_radars.svg"
    mirror_svg.write_text(svg_path.read_text(encoding="utf-8"), encoding="utf-8")
    logger.info("Mirrored Radar SVG to %s", mirror_svg)


if __name__ == "__main__":
    main()
