"""Phase 6: Author-Balanced Diachronic Analysis.

Provides temporal smoothing across consecutive decades (global_tuning=True,
evolution_tuning=True in BERTopic's topics_over_time) and computes
Author-Macro-Averaged Prevalence per decade to prevent prolific authors
(e.g., Masters in the 1910s, Hemans in the 1820s) from creating artificial
volume spikes in longitudinal trendlines.
"""

from __future__ import annotations

import logging
from typing import Optional, Tuple

import numpy as np
import pandas as pd
from bertopic import BERTopic

logger = logging.getLogger(__name__)


def compute_author_balanced_prevalence(
    df: pd.DataFrame,
    topic_col: str = "facet_id",
    decade_col: str = "decade",
    author_col: str = "author",
    exclude_outliers: bool = True,
) -> pd.DataFrame:
    """Macro-averages topic prevalence by author first, then across authors per decade.
    (Cultural Voice Diversity Perspective)

    Args:
        df: DataFrame containing at least topic_col, decade_col, and author_col.
        topic_col: Name of topic/facet ID column.
        decade_col: Decade bin column (e.g. '1820s').
        author_col: Author identifier column.
        exclude_outliers: Whether to exclude outlier topic (-1).

    Returns:
        DataFrame with decade as rows and mean author-level topic share as columns.
    """
    valid = df.copy()
    if exclude_outliers:
        valid = valid[valid[topic_col] != -1]

    dummies = pd.get_dummies(valid[topic_col], prefix="topic", dtype=float)
    combined = pd.concat(
        [valid[[decade_col, author_col]].reset_index(drop=True), dummies.reset_index(drop=True)],
        axis=1,
    )
    topic_cols = list(dummies.columns)

    # 1. Compute mean topic distribution for each author in each decade
    author_means = combined.groupby([decade_col, author_col])[topic_cols].mean()

    # 2. Average across authors within each decade (author-macro average)
    balanced_prevalence = author_means.groupby(decade_col).mean().reset_index()

    logger.info(
        "Computed author-balanced prevalence across %d decades and %d topics.",
        len(balanced_prevalence),
        len(topic_cols),
    )
    return balanced_prevalence


def compute_poem_weighted_prevalence(
    df: pd.DataFrame,
    topic_col: str = "facet_id",
    decade_col: str = "decade",
    exclude_outliers: bool = True,
) -> pd.DataFrame:
    """Computes raw poem-weighted decadal topic prevalence without author normalization.
    (Print Market Volume Perspective)

    Reflects the actual aggregate volume of circulating poems printed in each decade.
    """
    valid = df.copy()
    if exclude_outliers:
        valid = valid[valid[topic_col] != -1]

    dummies = pd.get_dummies(valid[topic_col], prefix="topic", dtype=float)
    combined = pd.concat(
        [valid[[decade_col]].reset_index(drop=True), dummies.reset_index(drop=True)],
        axis=1,
    )
    topic_cols = list(dummies.columns)

    poem_weighted = combined.groupby(decade_col)[topic_cols].mean().reset_index()
    logger.info(
        "Computed poem-weighted (market volume) prevalence across %d decades and %d topics.",
        len(poem_weighted),
        len(topic_cols),
    )
    return poem_weighted


def compute_smooth_author_weighted_prevalence(
    df: pd.DataFrame,
    topic_col: str = "facet_id",
    decade_col: str = "decade",
    author_col: str = "author",
    cap_c: float = 50.0,
    exclude_outliers: bool = True,
) -> pd.DataFrame:
    """Computes decadal topic prevalence weighted by Option A Hyperbolic Soft-Saturation.
    w_d = (C / N_{a,t}) * tanh(N_{a,t} / C).
    """
    valid = df.copy()
    if exclude_outliers:
        valid = valid[valid[topic_col] != -1]

    # Compute chunk counts per author per decade
    counts = valid.groupby([decade_col, author_col]).size().to_dict()
    weights = []
    for _, r in valid.iterrows():
        n_at = float(counts.get((r[decade_col], r[author_col]), 1))
        x = n_at / cap_c
        w = float(np.tanh(x) / x) if x > 0 else 1.0
        weights.append(w)
    valid["_opt_a_weight"] = weights

    dummies = pd.get_dummies(valid[topic_col], prefix="topic", dtype=float)
    topic_cols = list(dummies.columns)
    for c in topic_cols:
        dummies[c] = dummies[c] * valid["_opt_a_weight"]

    dummies[decade_col] = valid[decade_col].values
    dummies["_weight"] = valid["_opt_a_weight"].values

    grouped = dummies.groupby(decade_col)
    sum_w = grouped["_weight"].sum()
    sum_topics = grouped[topic_cols].sum()
    smooth_prev = sum_topics.div(sum_w, axis=0).reset_index()

    logger.info(
        "Computed Option A hyperbolic-weighted prevalence across %d decades and %d topics.",
        len(smooth_prev),
        len(topic_cols),
    )
    return smooth_prev


def run_diachronic_analysis(
    topic_model: BERTopic,
    df: pd.DataFrame,
    track_b_col: str = "lemma_text",
    decade_col: str = "decade",
    topic_col: str = "facet_id",
    author_col: str = "author",
) -> Tuple[Optional[pd.DataFrame], pd.DataFrame]:
    """Compute temporally smoothed lexical evolution and author-balanced decadal trendlines.

    Args:
        topic_model: Fitted BERTopic model.
        df: DataFrame containing at least track_b_col, decade_col, topic_col, and author_col.
        track_b_col: Document text column for c-TF-IDF evolution.
        decade_col: Decade column.
        topic_col: Facet ID column.
        author_col: Author column.

    Returns:
        (topics_over_time, author_balanced_prevalence)
    """
    docs = df[track_b_col].fillna("").astype(str).tolist()
    raw_timestamps = df[decade_col].tolist()
    # Normalize timestamps: if strings like '1820s', strip 's' and convert to integer year
    timestamps = [
        int(str(t).rstrip("s")) if str(t).rstrip("s").isdigit() else t
        for t in raw_timestamps
    ]

    topics_over_time = None
    try:
        logger.info("Running topics_over_time with temporal smoothing (evolution_tuning=True)...")
        topics_over_time = topic_model.topics_over_time(
            docs=docs,
            timestamps=timestamps,
            global_tuning=True,
            evolution_tuning=True,
        )
    except Exception as e:
        logger.warning("BERTopic topics_over_time failed with error: %s. Continuing with author-balanced prevalence.", e)

    balanced_prevalence = compute_author_balanced_prevalence(
        df,
        topic_col=topic_col,
        decade_col=decade_col,
        author_col=author_col,
    )

    return topics_over_time, balanced_prevalence
