"""Diachronic Interpretation, Topic Inspection Cards & Visual Analytics for D-ETM.

Phase 6:
1. Grounded Topic Inspection Cards: Top 15 lemmas + authentic surface forms,
   top 3-5 original poem excerpts, early vs late lexical comparisons.
2. Author-Macro-Averaged Prevalence theta_{t,k} (poem-level word-count reaggregation,
   author average per decade, macro average across authors per decade).
3. Decadal Prevalence Trajectories (rise and fall of themes 1798-1929).
4. Intra-Topic Lexical Drift Heatmaps (word probability trajectories beta_{k,t}(w)).
5. Internal Arc of Long Poems (progression across chunks 0 ... M).
"""

from __future__ import annotations

import html
import json
import logging
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from src.author_audit import DECADE_SLICES
from src.chunking import reaggregate_chunks_to_poems
from src.taxonomy_sync import most_common_surface

logger = logging.getLogger(__name__)

DETM_TOPIC_NAMES = {
    0: "T01: Sensory Color & Verdant Nature",
    1: "T02: Chivalric Romance & Verse Saga",
    2: "T03: Domestic Affection, Childhood & Maternal Ties",
    3: "T04: Vernacular Portraiture & Antique Vignettes",
    4: "T05: Maritime Shore & Coastal Solace",
    5: "T06: Mortal Transience, Grave & Somber Horizons",
    6: "T07: Narrative Memory, Song & Pastoral Return",
    7: "T08: Lyrical Atmosphere, Spring Breeze & Music",
    8: "T09: Dialect, Colloquial Voice & Hearth Vignettes",
    9: "T10: Dynamic Motion, Cyclical Passage & Ascent",
    10: "T11: Pastoral Topography, Forest, River & Hills",
    11: "T12: Vocal Release, Flight & Joyful Exultation",
    12: "T13: Human Presence, Kinship, Hands & Eyes",
    13: "T14: Affective Gaze, Smiles, Sighs & Yearning",
    14: "T15: Emotional Inwardness, Heart Sorrow & Hope",
    15: "T16: Celestial Cosmos, Sun, Stars & Floral Dawn",
    16: "T17: Nocturnal Elegy, Love, Night & Mortality",
    17: "T18: Rupture, Resonant Chimes & Open Thresholds",
    18: "T19: Corporeal Gesture, Stature, Hair & Motion",
    19: "T20: Mythic Antiquity, Sublime Majesty & Wild Realm",
    20: "T21: Quiet Resting, Earthly Slumber & Repose",
    21: "T22: Modern City, Street Realism & Urban Labor",
    22: "T23: Interpersonal Discourse, Speech & Living Voice",
    23: "T24: Martial Valor, Battlefield Flame & Conflict",
    24: "T25: Moral Dilemma, Conscience, Fear & Shame",
    25: "T26: Imagist Objecthood, Fire, Gold & Texture",
    26: "T27: Intellectual Reflection, Work & Human Mind",
    27: "T28: Glacial Winter, Pale Skies & Bleak Shores",
    28: "T29: Sensual Ferocity, Modernist Pulse & Smoke",
    29: "T30: Transcendental Spirit, Silence & Shadows",
}


def compute_detm_author_macro_prevalence(
    chunk_df: pd.DataFrame,
    theta_chunks: np.ndarray,
    topic_names: Optional[List[str]] = None,
    id_col: str = "poem_id",
    author_col: str = "author",
    time_slice_col: str = "time_slice",
    word_count_col: str = "word_count",
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Compute author-macro-averaged prevalence per decade.

    Step 1: Re-aggregate chunk-level theta to poem level via word-count-weighted average.
    Step 2: Group by [time_slice, author] -> mean topic distribution per author per decade.
    Step 3: Group by time_slice -> unweighted mean across authors per decade.

    Returns:
        (poem_topic_df, balanced_decadal_trends)
    """
    k_topics = theta_chunks.shape[1]
    topic_cols = [f"topic_{k:02d}" for k in range(k_topics)]
    if topic_names and len(topic_names) == k_topics:
        col_name_map = dict(zip(topic_cols, topic_names))
    else:
        col_name_map = {}

    work_df = chunk_df.copy()
    for idx, col in enumerate(topic_cols):
        work_df[col] = theta_chunks[:, idx]

    # Step 1: Re-aggregate to poem level
    # Keep metadata for each unique poem
    poem_meta = work_df.groupby(id_col).first()[[author_col, time_slice_col]].reset_index()

    reaggregated = reaggregate_chunks_to_poems(
        work_df,
        topic_cols=topic_cols,
        id_col=id_col,
        word_count_col=word_count_col if word_count_col in work_df.columns else "word_count",
    )
    poem_topic_df = pd.merge(poem_meta, reaggregated, on=id_col, how="inner")

    # Step 2: Average topic proportions per author within each decade
    author_decade_means = poem_topic_df.groupby([time_slice_col, author_col])[topic_cols].mean()

    # Step 3: Average equally across authors within each decade
    balanced_decadal_trends = (
        author_decade_means.groupby(time_slice_col)[topic_cols]
        .mean()
        .reindex(DECADE_SLICES)
        .fillna(0.0)
        .reset_index()
    )

    if col_name_map:
        balanced_decadal_trends = balanced_decadal_trends.rename(columns=col_name_map)
        poem_topic_df = poem_topic_df.rename(columns=col_name_map)

    logger.info(
        "Computed author-macro-averaged decadal trends across %d decades and %d topics.",
        len(balanced_decadal_trends),
        k_topics,
    )
    return poem_topic_df, balanced_decadal_trends


def compute_detm_dual_perspective_prevalence(
    chunk_df: pd.DataFrame,
    theta_chunks: np.ndarray,
    topic_names: Optional[List[str]] = None,
    id_col: str = "poem_id",
    author_col: str = "author",
    time_slice_col: str = "time_slice",
    word_count_col: str = "word_count",
    cap_c: float = 50.0,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Compute decadal topic prevalence across multiple methodological perspectives:

    1. Author-Balanced (Cultural Voice Diversity):
       Macro-averaged equally across all active authors in each decade.
    2. Poem-Weighted (Print Market Volume):
       Direct mean of poem-level proportions reflecting raw circulating publication volume.
    3. Hyperbolic Soft-Saturation (Option A Tanh):
       Loss-weighted / volume-saturated via w_d = (C / N_{a,t}) * tanh(N_{a,t} / C).

    Returns:
        (poem_topic_df, balanced_decadal_trends, market_decadal_trends, tanh_decadal_trends)
    """
    k_topics = theta_chunks.shape[1]
    topic_cols = [f"topic_{k:02d}" for k in range(k_topics)]
    if topic_names and len(topic_names) == k_topics:
        col_name_map = dict(zip(topic_cols, topic_names))
    else:
        col_name_map = {}

    work_df = chunk_df.copy()
    for idx, col in enumerate(topic_cols):
        work_df[col] = theta_chunks[:, idx]

    poem_meta = work_df.groupby(id_col).first()[[author_col, time_slice_col]].reset_index()

    reaggregated = reaggregate_chunks_to_poems(
        work_df,
        topic_cols=topic_cols,
        id_col=id_col,
        word_count_col=word_count_col if word_count_col in work_df.columns else "word_count",
    )
    poem_topic_df = pd.merge(poem_meta, reaggregated, on=id_col, how="inner")

    # Perspective 1: Author-Balanced (Cultural Voice)
    author_decade_means = poem_topic_df.groupby([time_slice_col, author_col])[topic_cols].mean()
    balanced_decadal_trends = (
        author_decade_means.groupby(time_slice_col)[topic_cols]
        .mean()
        .reindex(DECADE_SLICES)
        .fillna(0.0)
        .reset_index()
    )

    # Perspective 2: Poem-Weighted (Print Market Volume)
    market_decadal_trends = (
        poem_topic_df.groupby(time_slice_col)[topic_cols]
        .mean()
        .reindex(DECADE_SLICES)
        .fillna(0.0)
        .reset_index()
    )

    # Perspective 3: Option A Hyperbolic Soft-Saturation (Tanh Weighted)
    # Compute chunk/poem counts per author per decade
    counts = poem_topic_df.groupby([time_slice_col, author_col]).size().to_dict()
    weights = []
    for _, r in poem_topic_df.iterrows():
        n_at = float(counts.get((r[time_slice_col], r[author_col]), 1))
        x = n_at / cap_c
        w = float(np.tanh(x) / x) if x > 0 else 1.0
        weights.append(w)
    poem_topic_df["_opt_a_weight"] = weights

    tanh_rows = []
    for t_slice in DECADE_SLICES:
        sub = poem_topic_df[poem_topic_df[time_slice_col] == t_slice]
        if sub.empty:
            tanh_rows.append([t_slice] + [0.0] * k_topics)
            continue
        w = sub["_opt_a_weight"].values
        th = sub[topic_cols].values
        w_sum = max(1e-9, float(w.sum()))
        avg = (th * w[:, None]).sum(axis=0) / w_sum
        tanh_rows.append([t_slice] + list(avg))
    tanh_decadal_trends = pd.DataFrame(tanh_rows, columns=[time_slice_col] + topic_cols)

    if col_name_map:
        balanced_decadal_trends = balanced_decadal_trends.rename(columns=col_name_map)
        market_decadal_trends = market_decadal_trends.rename(columns=col_name_map)
        tanh_decadal_trends = tanh_decadal_trends.rename(columns=col_name_map)
        poem_topic_df = poem_topic_df.rename(columns=col_name_map)

    logger.info(
        "Computed dual-perspective decadal trends across %d decades: balanced, market, and tanh.",
        len(DECADE_SLICES),
    )
    return poem_topic_df, balanced_decadal_trends, market_decadal_trends, tanh_decadal_trends


def generate_topic_inspection_card(
    topic_idx: int,
    beta: np.ndarray,
    theta_chunks: np.ndarray,
    chunk_df: pd.DataFrame,
    vocab: List[str],
    lemma_to_surface: Optional[Dict[str, Counter]] = None,
    top_n_words: int = 15,
    top_n_excerpts: int = 4,
    early_slices: Tuple[int, ...] = (0, 1, 2),    # 1800s-1820s
    late_slices: Tuple[int, ...] = (10, 11, 12),  # 1900s-1920s
) -> Dict[str, Any]:
    """Generate comprehensive Topic Inspection Card data structure for topic topic_idx.

    Features:
    - Top 15 lemmas + authentic poetic surface forms.
    - Top 3-5 original poem excerpts with metadata.
    - Early vs. Late lexical drift (1800s-1820s vs. 1900s-1920s).
    """
    t_slices, k_topics, v_size = beta.shape

    # 1. Overall top lemmas across all decades
    mean_beta_k = np.mean(beta[:, topic_idx, :], axis=0)  # (V,)
    top_indices = np.argsort(mean_beta_k)[::-1][:top_n_words]

    top_lemmas_with_surface: List[Dict[str, Any]] = []
    for idx in top_indices:
        lemma = vocab[idx]
        prob = float(mean_beta_k[idx])
        if lemma_to_surface and lemma in lemma_to_surface:
            surf = most_common_surface(lemma, lemma_to_surface)
        else:
            surf = lemma
        top_lemmas_with_surface.append({
            "lemma": lemma,
            "surface": surf,
            "probability": round(prob, 5),
        })

    # 2. Early vs. Late lexical comparison
    early_beta = np.mean(beta[list(early_slices), topic_idx, :], axis=0)
    late_beta = np.mean(beta[list(late_slices), topic_idx, :], axis=0)

    early_top_idx = np.argsort(early_beta)[::-1][:10]
    late_top_idx = np.argsort(late_beta)[::-1][:10]

    early_words = [vocab[i] for i in early_top_idx]
    late_words = [vocab[i] for i in late_top_idx]

    # Emerging vs Declining words
    drift_diff = late_beta - early_beta
    emerging_idx = np.argsort(drift_diff)[::-1][:6]
    declining_idx = np.argsort(drift_diff)[:6]
    emerging_words = [vocab[i] for i in emerging_idx if late_beta[i] > 1e-4]
    declining_words = [vocab[i] for i in declining_idx if early_beta[i] > 1e-4]

    # 3. Top poem excerpts
    topic_weights = theta_chunks[:, topic_idx]
    top_chunk_indices = np.argsort(topic_weights)[::-1][:top_n_excerpts]

    excerpts: List[Dict[str, Any]] = []
    for c_idx in top_chunk_indices:
        row = chunk_df.iloc[c_idx]
        raw_text = str(row.get("chunk_text", ""))
        # Truncate text nicely for excerpt display (first 300 chars or 4 lines)
        lines = [line.strip() for line in raw_text.split("\n") if line.strip()][:5]
        excerpt_snippet = "\n".join(lines)

        excerpts.append({
            "chunk_id": str(row.get("chunk_id", f"c_{c_idx}")),
            "poem_title": str(row.get("poem_title", "Untitled")),
            "author": str(row.get("author", "Unknown")),
            "publication_year": str(row.get("poem_first_publication_year", row.get("first_publication_year", ""))),
            "time_slice": str(row.get("time_slice", "")),
            "theta_score": round(float(topic_weights[c_idx]), 4),
            "text": excerpt_snippet,
        })

    card = {
        "topic_id": topic_idx,
        "top_lemmas": top_lemmas_with_surface,
        "early_words_1800s_1820s": early_words,
        "late_words_1900s_1920s": late_words,
        "emerging_words": emerging_words,
        "declining_words": declining_words,
        "top_excerpts": excerpts,
    }
    return card


def render_topic_inspection_cards_html(
    cards: List[Dict[str, Any]],
    output_path: Path,
    title: str = "D-ETM Topic Inspection Cards (1798–1929)",
) -> None:
    """Render standalone interactive HTML gallery of grounded Topic Inspection Cards."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    cards_html = []
    for card in cards:
        k = card["topic_id"]
        lemmas_pills = "".join(
            f'<span class="lemma-pill" title="P={w["probability"]:.4f}">{html.escape(w["surface"])} <small>({html.escape(w["lemma"])})</small></span>'
            for w in card["top_lemmas"]
        )
        early_pills = ", ".join(f'<span class="early-word">{html.escape(w)}</span>' for w in card["early_words_1800s_1820s"])
        late_pills = ", ".join(f'<span class="late-word">{html.escape(w)}</span>' for w in card["late_words_1900s_1920s"])
        emerging_pills = ", ".join(f'<span class="emerging-word">+{html.escape(w)}</span>' for w in card["emerging_words"])
        declining_pills = ", ".join(f'<span class="declining-word">-{html.escape(w)}</span>' for w in card["declining_words"])

        excerpts_html = []
        for exc in card["top_excerpts"]:
            excerpts_html.append(f"""
            <div class="excerpt-box">
                <div class="excerpt-meta">
                    <strong>{html.escape(exc["author"])}</strong> — <em>"{html.escape(exc["poem_title"])}"</em>
                    <span class="badge year-badge">{html.escape(exc["publication_year"])} ({html.escape(exc["time_slice"])})</span>
                    <span class="badge theta-badge">&theta; = {exc["theta_score"]:.3f}</span>
                </div>
                <pre class="excerpt-text">{html.escape(exc["text"])}</pre>
            </div>
            """)

        cards_html.append(f"""
        <div class="topic-card" id="topic-{k}">
            <div class="topic-header">
                <h3>{html.escape(DETM_TOPIC_NAMES.get(k, f"Topic {k:02d}"))}</h3>
            </div>
            <div class="section-label">Top Distinctive Vocabulary (Surface & Lemma):</div>
            <div class="lemma-container">{lemmas_pills}</div>

            <div class="diachronic-comparison">
                <div class="col-early">
                    <h4>Early Era (1800s–1820s)</h4>
                    <p>{early_pills}</p>
                </div>
                <div class="col-late">
                    <h4>Late Era (1900s–1920s)</h4>
                    <p>{late_pills}</p>
                </div>
            </div>

            <div class="drift-shifts">
                <strong>Emerging Modernist Diction:</strong> {emerging_pills or 'None'} &nbsp;|&nbsp;
                <strong>Declining Romantic Diction:</strong> {declining_pills or 'None'}
            </div>

            <div class="section-label" style="margin-top: 14px;">Exemplary Original Poetry Excerpts:</div>
            <div class="excerpts-container">
                {"".join(excerpts_html)}
            </div>
        </div>
        """)

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(title)}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background-color: #0d1117;
            color: #c9d1d9;
            margin: 0;
            padding: 24px;
        }}
        h1 {{
            color: #58a6ff;
            margin-bottom: 8px;
        }}
        .subtitle {{
            color: #8b949e;
            margin-bottom: 24px;
            font-size: 15px;
        }}
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(560px, 1fr));
            gap: 20px;
        }}
        .topic-card {{
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 18px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        }}
        .topic-header h3 {{
            margin: 0 0 12px 0;
            color: #79c0ff;
            font-size: 18px;
        }}
        .section-label {{
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            color: #8b949e;
            margin-bottom: 6px;
        }}
        .lemma-container {{
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            margin-bottom: 12px;
        }}
        .lemma-pill {{
            background: #21262d;
            border: 1px solid #388bfd33;
            border-radius: 14px;
            padding: 3px 10px;
            font-size: 13px;
            color: #e6edf3;
        }}
        .lemma-pill small {{
            color: #8b949e;
        }}
        .diachronic-comparison {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 12px;
            background: #0d1117;
            padding: 10px 14px;
            border-radius: 6px;
            margin-bottom: 10px;
        }}
        .diachronic-comparison h4 {{
            margin: 0 0 4px 0;
            font-size: 12px;
            text-transform: uppercase;
        }}
        .col-early h4 {{ color: #d2a8ff; }}
        .col-late h4 {{ color: #ffa657; }}
        .early-word {{ color: #e2c5ff; font-size: 13px; }}
        .late-word {{ color: #ffc680; font-size: 13px; }}
        .emerging-word {{ color: #7ee787; font-weight: 500; font-size: 12px; }}
        .declining-word {{ color: #f85149; font-weight: 500; font-size: 12px; }}
        .drift-shifts {{
            font-size: 12px;
            color: #8b949e;
            padding: 4px 0;
            margin-bottom: 8px;
        }}
        .excerpt-box {{
            background: #0d1117;
            border-left: 3px solid #1f6feb;
            padding: 8px 12px;
            margin-bottom: 8px;
            border-radius: 0 6px 6px 0;
        }}
        .excerpt-meta {{
            font-size: 12px;
            color: #8b949e;
            margin-bottom: 4px;
        }}
        .excerpt-meta strong {{
            color: #58a6ff;
        }}
        .badge {{
            padding: 2px 6px;
            border-radius: 10px;
            font-size: 10px;
            font-weight: 600;
            margin-left: 6px;
        }}
        .year-badge {{ background: #238636; color: #fff; }}
        .theta-badge {{ background: #1f6feb; color: #fff; }}
        .excerpt-text {{
            margin: 0;
            font-family: Georgia, serif;
            font-size: 13px;
            line-height: 1.45;
            color: #e6edf3;
            white-space: pre-wrap;
        }}
    </style>
</head>
<body>
    <h1>{html.escape(title)}</h1>
    <div class="subtitle">
        Intrinsic Dynamic Embedded Topic Model (D-ETM) Inspection Cards. Grounded thematic titling combining
        continuous semantic embeddings (&rho; &middot; &alpha;), authentic poetic surface forms, and early-vs-late lexical drift across 1798–1929.
    </div>
    <div class="grid">
        {"".join(cards_html)}
    </div>
</body>
</html>
"""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(full_html)
    logger.info("Saved Topic Inspection Cards HTML to %s.", output_path)


# 30-topic high-contrast color palette optimized for dark backgrounds (#0A0E1A)
DETM_TOPIC_COLORS = [
    "#38BDF8", "#34D399", "#FBBF24", "#F87171", "#A78BFA",
    "#2DD4BF", "#FB923C", "#4ADE80", "#E879F9", "#818CF8",
    "#60A5FA", "#A3E635", "#F472B6", "#FACC15", "#C084FC",
    "#388BFD", "#56D364", "#E3B341", "#EC6547", "#DB61A2",
    "#0EA5E9", "#10B981", "#D97706", "#EF4444", "#9333EA",
    "#14B8A6", "#EA580C", "#16A34A", "#C026D3", "#4F46E5",
]


def generate_decadal_prevalence_svg(
    trends_df: pd.DataFrame,
    topic_cols: List[str],
    output_path: Path,
    title: str = "D-ETM Author-Macro-Averaged Decadal Topic Prevalence Streamgraph (1798–1929)",
    subtitle: Optional[str] = None,
    include_legend: bool = False,
) -> None:
    """Generate high-resolution publication-grade SVG Streamgraph of decadal topic prevalence."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    decades = trends_df["time_slice"].tolist()
    n_decades = len(decades)
    n_topics = len(topic_cols)

    # Chart dimensions
    width = 1100
    height = 540
    margin_left = 65
    margin_right = 240 if include_legend else 45
    margin_top = 60
    margin_bottom = 50

    plot_width = width - margin_left - margin_right
    plot_height = height - margin_top - margin_bottom

    colors = DETM_TOPIC_COLORS
    sub_text = subtitle or "Longitudinal thematic streamgraph balanced across 89 authors (13 decades: 1798–1929)"

    # Precompute cumulative stacked bounds for all topics across all decades
    # matrix[d][k] = value of topic k at decade d
    cum_bot = [[0.0] * n_topics for _ in range(n_decades)]
    cum_top = [[0.0] * n_topics for _ in range(n_decades)]

    for d in range(n_decades):
        running = 0.0
        for k_idx, col in enumerate(topic_cols):
            val = float(trends_df[col].iloc[d])
            cum_bot[d][k_idx] = running
            running += val
            cum_top[d][k_idx] = running

    max_stack = max(1.0, max(cum_top[d][-1] for d in range(n_decades)))

    # Build SVG
    svg_parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%" style="background-color: #0A0E1A; font-family: -apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, sans-serif;">',
        f'<text x="{margin_left}" y="32" fill="#38BDF8" font-size="18" font-weight="600">{html.escape(title)}</text>',
        f'<text x="{margin_left}" y="50" fill="#94A3B8" font-size="12">{html.escape(sub_text)}</text>',
    ]

    # Gridlines and X-axis (Decades)
    for i, dec in enumerate(decades):
        x = margin_left + (i / max(1, n_decades - 1)) * plot_width
        svg_parts.append(f'<line x1="{x:.1f}" y1="{margin_top}" x2="{x:.1f}" y2="{margin_top + plot_height}" stroke="#1E293B" stroke-dasharray="3,3" stroke-width="1"/>')
        svg_parts.append(f'<text x="{x:.1f}" y="{margin_top + plot_height + 22}" fill="#94A3B8" font-size="11" text-anchor="middle">{html.escape(dec)}</text>')

    # Y-axis ticks & gridlines (0% to 100% cumulative share)
    for ratio in [0.0, 0.25, 0.50, 0.75, 1.0]:
        y_pos = margin_top + plot_height - ratio * plot_height
        svg_parts.append(f'<line x1="{margin_left}" y1="{y_pos:.1f}" x2="{margin_left + plot_width}" y2="{y_pos:.1f}" stroke="#162032" stroke-width="1"/>')
        svg_parts.append(f'<text x="{margin_left - 8}" y="{y_pos + 4:.1f}" fill="#94A3B8" font-size="10" text-anchor="end">{ratio * 100:.0f}%</text>')

    # Plot each topic as a smooth Streamgraph ribbon
    for k_idx, col in enumerate(topic_cols):
        color = colors[k_idx % len(colors)]
        raw_topic_num = int(col.replace("topic_", "")) if col.replace("topic_", "").isdigit() else k_idx
        topic_title = DETM_TOPIC_NAMES.get(raw_topic_num, f"T{raw_topic_num+1:02d}: Topic {raw_topic_num+1}")

        top_pts = []
        bot_pts = []
        mid_pts = []

        for d in range(n_decades):
            x = margin_left + (d / max(1, n_decades - 1)) * plot_width
            y_t = margin_top + plot_height - (cum_top[d][k_idx] / max_stack) * plot_height
            y_b = margin_top + plot_height - (cum_bot[d][k_idx] / max_stack) * plot_height
            y_m = (y_t + y_b) / 2.0

            top_pts.append((x, y_t))
            bot_pts.append((x, y_b))
            mid_pts.append(f"{x:.1f},{y_m:.1f}")

        # Construct smooth cubic bezier stream path
        path_cmds = [f"M {top_pts[0][0]:.1f},{top_pts[0][1]:.1f}"]
        for d in range(n_decades - 1):
            xc = (top_pts[d][0] + top_pts[d + 1][0]) / 2.0
            path_cmds.append(f"C {xc:.1f},{top_pts[d][1]:.1f} {xc:.1f},{top_pts[d+1][1]:.1f} {top_pts[d+1][0]:.1f},{top_pts[d+1][1]:.1f}")
        
        path_cmds.append(f"L {bot_pts[-1][0]:.1f},{bot_pts[-1][1]:.1f}")
        for d in range(n_decades - 1, 0, -1):
            xc = (bot_pts[d][0] + bot_pts[d - 1][0]) / 2.0
            path_cmds.append(f"C {xc:.1f},{bot_pts[d][1]:.1f} {xc:.1f},{bot_pts[d-1][1]:.1f} {bot_pts[d-1][0]:.1f},{bot_pts[d-1][1]:.1f}")
        
        path_cmds.append("Z")
        stream_d = " ".join(path_cmds)
        midline_pts = " ".join(mid_pts)

        # Stream ribbon path
        svg_parts.append(
            f'<path id="detm-static-prev-area-{raw_topic_num}" class="detm-prev-area detm-prev-stream" '
            f'data-topic-id="{raw_topic_num}" data-color="{color}" '
            f'd="{stream_d}" fill="{color}" fill-opacity="0.80" stroke="{color}" stroke-width="1.2">'
            f'<title>{html.escape(topic_title)}</title>'
            f'</path>'
        )

        # Midline spine (for spotlighting)
        svg_parts.append(
            f'<polyline id="detm-static-prev-line-{raw_topic_num}" class="detm-prev-line" '
            f'data-topic-id="{raw_topic_num}" data-color="{color}" '
            f'fill="none" stroke="{color}" stroke-width="2.5" opacity="0" points="{midline_pts}">'
            f'<title>{html.escape(topic_title)}</title>'
            f'</polyline>'
        )

        # Optional in-graph legend
        if include_legend:
            leg_x = margin_left + plot_width + 20
            leg_y = margin_top + 10 + k_idx * 17
            if leg_y < height - 10:
                svg_parts.append(f'<circle cx="{leg_x}" cy="{leg_y - 3}" r="4" fill="{color}"/>')
                svg_parts.append(f'<text x="{leg_x + 10}" y="{leg_y}" fill="#E2E8F0" font-size="11">{html.escape(topic_title[:24])}</text>')

    svg_parts.append('</svg>')
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(svg_parts))
    logger.info("Saved Decadal Prevalence Streamgraph SVG to %s (include_legend=%s).", output_path, include_legend)


def generate_intra_topic_lexical_drift_heatmap_svg(
    topic_idx: int,
    beta: np.ndarray,
    vocab: List[str],
    output_path: Path,
    words: Optional[List[str]] = None,
    title: Optional[str] = None,
) -> None:
    """Generate Intra-Topic Lexical Drift Heatmap SVG across 13 decades for topic topic_idx.

    Visualizes probability trajectories beta_{k,t}(w) of signature words across 1798–1929.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    t_slices, k_topics, v_size = beta.shape
    word2idx = {w: i for i, w in enumerate(vocab)}

    if words is None:
        # Automatically choose signature words with highest decadal swing or frequency
        topic_beta = beta[:, topic_idx, :]  # (T, V)
        word_swings = np.ptp(topic_beta, axis=0)  # max - min per word
        top_swing_idx = np.argsort(word_swings)[::-1][:10]
        words = [vocab[i] for i in top_swing_idx]

    words_in_vocab = [w for w in words if w in word2idx]
    if not words_in_vocab:
        logger.warning("No words found in vocabulary for lexical drift heatmap.")
        return

    matrix = np.zeros((len(words_in_vocab), t_slices), dtype=float)
    for row_idx, w in enumerate(words_in_vocab):
        v_idx = word2idx[w]
        matrix[row_idx, :] = beta[:, topic_idx, v_idx]

    # Normalize each word row to [0, 1] relative intensity for visual clarity
    row_max = matrix.max(axis=1, keepdims=True)
    row_max[row_max == 0] = 1.0
    norm_matrix = matrix / row_max

    # SVG layout
    width = 960
    height = 50 + len(words_in_vocab) * 32 + 50
    margin_left = 140
    margin_right = 40
    margin_top = 60
    cell_width = (width - margin_left - margin_right) / t_slices
    cell_height = 26

    svg_parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="100%" style="background-color: #0A0E1A; font-family: -apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, sans-serif;">',
        f'<text x="{margin_left}" y="32" fill="#38BDF8" font-size="16" font-weight="600">{html.escape(title or f"Intra-Topic Lexical Drift: Topic {topic_idx:02d} (1798–1929)")}</text>',
    ]

    # Decade headers
    for t_idx, dec in enumerate(DECADE_SLICES):
        x = margin_left + t_idx * cell_width + cell_width / 2
        svg_parts.append(f'<text x="{x:.1f}" y="{margin_top - 10}" fill="#94A3B8" font-size="11" text-anchor="middle">{html.escape(dec)}</text>')

    # Heatmap rows
    for r_idx, w in enumerate(words_in_vocab):
        y = margin_top + r_idx * (cell_height + 4)
        # Word label
        svg_parts.append(f'<text x="{margin_left - 12}" y="{y + 17:.1f}" fill="#E2E8F0" font-size="13" text-anchor="end" font-weight="500">{html.escape(w)}</text>')

        for t_idx in range(t_slices):
            x = margin_left + t_idx * cell_width
            intensity = float(norm_matrix[r_idx, t_idx])
            raw_val = float(matrix[r_idx, t_idx])

            # Color interpolation: navy/slate to amber/orange matching dark theme
            # Low: #0e1626, Medium: #0284c7, High: #f97316
            r = int(14 + intensity * 235)
            g = int(22 + intensity * 93)
            b = int(38 + intensity * (22 - 38))
            color_hex = f"#{max(0, min(255, r)):02x}{max(0, min(255, g)):02x}{max(0, min(255, b)):02x}"

            svg_parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell_width - 2:.1f}" height="{cell_height:.1f}" rx="3" fill="{color_hex}"><title>{html.escape(w)} in {DECADE_SLICES[t_idx]}: {raw_val:.4f}</title></rect>')
            if intensity > 0.4:
                svg_parts.append(f'<text x="{x + cell_width/2:.1f}" y="{y + 17:.1f}" fill="#ffffff" font-size="10" text-anchor="middle">{raw_val * 100:.2f}%</text>')

    svg_parts.append('</svg>')
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(svg_parts))
    logger.info("Saved Lexical Drift Heatmap SVG to %s.", output_path)
