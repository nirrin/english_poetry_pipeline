"""Phase 5: Author-Robustness & Promotion Gating (author_robustness.py).

Implements:
1. Effective Author Diversity: N_eff = exp(H_authors) (primary metric) and
   inverse-Herfindahl 1 / sum(p_a^2) (secondary diagnostic).
2. Leave-One-Author-Out (LOAO) sensitivity analysis testing whether theme
   prevalence or diachronic slope collapses without the single most prolific author.
3. Distinction between corpus-wide and author-specific themes.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from scipy import stats

logger = logging.getLogger(__name__)


@dataclass
class AuthorDiversityMetrics:
    """Quantitative metrics of author diversity among supported poems."""
    shannon_entropy: float
    effective_author_count: float  # exp(H)
    inverse_herfindahl: float  # 1 / sum(p_a^2)
    top_author_share: float
    top_author_id: str
    is_corpus_wide: bool  # N_eff >= 4.0 threshold heuristic
    author_distribution: Dict[str, float]


@dataclass
class LOAOSensitivityResult:
    """Leave-One-Author-Out sensitivity analysis report."""
    held_out_author_id: str
    baseline_theme_rate: float
    held_out_theme_rate: float
    rate_difference: float
    relative_drop: float
    baseline_temporal_slope: float
    held_out_temporal_slope: float
    slope_retained_sign: bool
    robustness_status: str  # 'robust', 'provisional', 'author_specific'


def compute_effective_author_diversity(
    evaluations_df: pd.DataFrame,
    positive_labels: Tuple[str, ...] = ("supported",),
    min_effective_author_count: float = 4.0,
) -> AuthorDiversityMetrics:
    """Compute author diversity metrics N_eff = exp(H) and inverse-Herfindahl.

    evaluations_df must have columns 'author_id' and 'final_decision'.
    """
    pos_mask = evaluations_df["final_decision"].isin(positive_labels)
    supported_df = evaluations_df[pos_mask]

    if len(supported_df) == 0:
        return AuthorDiversityMetrics(
            shannon_entropy=0.0,
            effective_author_count=0.0,
            inverse_herfindahl=0.0,
            top_author_share=0.0,
            top_author_id="",
            is_corpus_wide=False,
            author_distribution={},
        )

    # Use sampling weights if available (1 / inclusion_prob)
    if "inclusion_probability" in supported_df.columns:
        weights = 1.0 / supported_df["inclusion_probability"].clip(lower=1e-6)
        author_weights = weights.groupby(supported_df["author_id"]).sum()
    else:
        author_weights = supported_df.groupby("author_id")["final_decision"].count()

    total_weight = author_weights.sum()
    p_a = (author_weights / max(1e-12, total_weight)).to_dict()

    shares = np.array(list(p_a.values()))
    shares = shares[shares > 0]

    h = float(-np.sum(shares * np.log(shares)))
    n_eff = float(np.exp(h))
    herfindahl = float(np.sum(shares ** 2))
    inv_herf = float(1.0 / herfindahl) if herfindahl > 0 else 0.0

    sorted_authors = sorted(p_a.items(), key=lambda x: x[1], reverse=True)
    top_author_id, top_share = sorted_authors[0] if sorted_authors else ("", 0.0)

    is_corpus = bool(n_eff >= min_effective_author_count)

    return AuthorDiversityMetrics(
        shannon_entropy=round(h, 4),
        effective_author_count=round(n_eff, 4),
        inverse_herfindahl=round(inv_herf, 4),
        top_author_share=round(float(top_share), 4),
        top_author_id=top_author_id,
        is_corpus_wide=is_corpus,
        author_distribution={k: round(v, 4) for k, v in sorted_authors[:10]},
    )


def compute_loao_sensitivity(
    evaluations_df: pd.DataFrame,
    author_id_to_hold_out: Optional[str] = None,
    positive_labels: Tuple[str, ...] = ("supported",),
) -> LOAOSensitivityResult:
    """Perform Leave-One-Author-Out (LOAO) sensitivity check on theme rate and slope."""
    eval_df = evaluations_df.copy()
    eval_df["is_positive"] = eval_df["final_decision"].isin(positive_labels).astype(float)

    # Determine author to hold out
    if author_id_to_hold_out is None:
        pos_df = eval_df[eval_df["is_positive"] > 0]
        if len(pos_df) == 0:
            author_id_to_hold_out = eval_df["author_id"].value_counts().index[0]
        else:
            author_id_to_hold_out = pos_df["author_id"].value_counts().index[0]

    # Baseline rate and slope
    base_rate = float(eval_df["is_positive"].mean())
    if "decade_idx" in eval_df.columns and eval_df["decade_idx"].nunique() > 1:
        base_by_decade = eval_df.groupby("decade_idx")["is_positive"].mean()
        base_slope, _, _, _, _ = stats.linregress(base_by_decade.index.values, base_by_decade.values)
    else:
        base_slope = 0.0

    # Held out
    held_df = eval_df[eval_df["author_id"] != author_id_to_hold_out]
    if len(held_df) == 0:
        held_rate = 0.0
        held_slope = 0.0
    else:
        held_rate = float(held_df["is_positive"].mean())
        if "decade_idx" in held_df.columns and held_df["decade_idx"].nunique() > 1:
            held_by_decade = held_df.groupby("decade_idx")["is_positive"].mean()
            held_slope, _, _, _, _ = stats.linregress(held_by_decade.index.values, held_by_decade.values)
        else:
            held_slope = 0.0

    rate_diff = held_rate - base_rate
    rel_drop = (base_rate - held_rate) / max(1e-12, base_rate) if base_rate > 0 else 0.0
    same_sign = (base_slope >= 0 and held_slope >= 0) or (base_slope < 0 and held_slope < 0)

    if rel_drop > 0.50 or (not same_sign and abs(base_slope) > 0.01):
        status = "author_specific"
    elif rel_drop > 0.25:
        status = "provisional"
    else:
        status = "robust"

    return LOAOSensitivityResult(
        held_out_author_id=author_id_to_hold_out,
        baseline_theme_rate=round(base_rate, 4),
        held_out_theme_rate=round(held_rate, 4),
        rate_difference=round(rate_diff, 4),
        relative_drop=round(rel_drop, 4),
        baseline_temporal_slope=round(float(base_slope), 6),
        held_out_temporal_slope=round(float(held_slope), 6),
        slope_retained_sign=bool(same_sign),
        robustness_status=status,
    )
