"""Phase 2: Pre-Training Author & Posthumous Dominance Audit.

Provides quantitative entropy audits (H_norm) across decades by chunk counts
and word counts, flags single-author volume dominance (> 20%), and generates
a stratified fit mask (cap=50 chunks/author/decade) for UMAP/HDBSCAN fitting.
Held-out chunks are projected via topic_model.transform() so 100% of the corpus
receives topic assignments without letting prolific authors hijack the cluster geometry.
"""

from __future__ import annotations

import logging
from typing import Optional

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def normalized_shannon_entropy(
    counts: np.ndarray | list[float], max_categories: Optional[int] = None
) -> float:
    """Compute Normalized Shannon Entropy H_norm in [0.0, 1.0].

    H_norm = - (1 / log(K)) * sum(p_i * log(p_i))
    where K is max_categories (or number of positive bins).
    Returns 0.0 if total count is 0 or only one category is present.
    """
    arr = np.asarray(counts, dtype=float)
    arr = arr[arr > 0]
    total = arr.sum()
    if total == 0 or len(arr) <= 1:
        return 0.0

    probs = arr / total
    entropy = -float(np.sum(probs * np.log(probs)))
    k = max_categories if max_categories is not None else len(arr)
    if k <= 1:
        return 0.0
    return float(entropy / np.log(k))


def extract_decade_int(year_val: object) -> int:
    """Parse publication year to integer decade floor (e.g. 1824 -> 1820)."""
    if year_val is None or pd.isna(year_val):
        return 1800
    digits = "".join([c for c in str(year_val)[:4] if c.isdigit()])
    if len(digits) == 4:
        y = int(digits)
        if y < 1800:
            return 1800
        return (y // 10) * 10
    return 1800


def compute_slice_author_entropy(
    df: pd.DataFrame,
    year_col: str = "first_publication_year",
    author_col: str = "author",
    word_count_col: str = "word_count",
    dominance_threshold: float = 0.20,
) -> pd.DataFrame:
    """Compute H_norm(t) per decade by chunks and words to flag dominant authors."""
    work = df.copy()
    work["decade_int"] = work[year_col].apply(extract_decade_int)

    records = []
    for decade, group in work.groupby("decade_int", sort=True):
        doc_counts = group[author_col].value_counts()
        word_counts = (
            group.groupby(author_col)[word_count_col].sum().sort_values(ascending=False)
        )
        n_authors = len(doc_counts)
        top_doc_author = doc_counts.index[0]
        top_doc_share = float(doc_counts.iloc[0] / doc_counts.sum())
        top_word_author = word_counts.index[0]
        top_word_share = float(word_counts.iloc[0] / word_counts.sum())

        h_chunks = normalized_shannon_entropy(doc_counts.values, n_authors)
        h_words = normalized_shannon_entropy(word_counts.values, n_authors)

        records.append({
            "decade": f"{decade}s",
            "decade_int": int(decade),
            "n_chunks": len(group),
            "n_authors": n_authors,
            "H_norm_chunks": round(h_chunks, 4),
            "H_norm_words": round(h_words, 4),
            "top_doc_author": str(top_doc_author),
            "top_doc_share": round(top_doc_share, 4),
            "top_word_author": str(top_word_author),
            "top_word_share": round(top_word_share, 4),
            "flag_imbalanced": bool(
                (top_doc_share > dominance_threshold) or (top_word_share > dominance_threshold)
            ),
        })

    audit_df = pd.DataFrame(records)
    logger.info("Computed decade author entropy across %d decades.", len(audit_df))
    imbalanced = audit_df[audit_df["flag_imbalanced"]]
    if not imbalanced.empty:
        logger.warning(
            "Found %d decades with author dominance > %.0f%%: %s",
            len(imbalanced),
            dominance_threshold * 100,
            imbalanced["decade"].tolist(),
        )
    return audit_df


def build_stratified_fit_mask(
    df: pd.DataFrame,
    author_col: str = "author",
    year_col: str = "first_publication_year",
    cap_per_author_decade: int = 50,
    random_state: int = 42,
) -> np.ndarray:
    """Return boolean mask capping prolific authors at cap_per_author_decade chunks per decade.

    Fitting UMAP/HDBSCAN on this subset prevents cluster capture while retaining
    sufficient representations for projection via transform().
    """
    work = df.copy()
    work["_decade_bin"] = work[year_col].apply(extract_decade_int)

    rng = np.random.default_rng(random_state)
    fit_indices: list[int] = []

    for _, group in work.groupby(["_decade_bin", author_col]):
        idx = group.index.to_numpy()
        if len(idx) > cap_per_author_decade:
            selected = rng.choice(idx, size=cap_per_author_decade, replace=False)
            fit_indices.extend(selected)
        else:
            fit_indices.extend(idx)

    mask = np.zeros(len(df), dtype=bool)
    mask[fit_indices] = True

    logger.info(
        "Stratified fit mask: selected %d / %d chunks (%.1f%%) for UMAP/HDBSCAN fit. "
        "%d held-out chunks will be projected via .transform().",
        int(mask.sum()),
        len(df),
        (mask.sum() / len(df)) * 100,
        int((~mask).sum()),
    )
    return mask
