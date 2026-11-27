"""Phase 7: Unbiased Population Prevalence Estimation (prevalence.py).

Implements:
1. Horvitz-Thompson (HT) and Hajek ratio estimators from finalized poem outcomes.
2. Tracking unresolved_weight_share without silently coding insufficient_context as 0.
3. Decadal author-balanced prevalence pi_hat_{h,t} via macro-averaging across authors.
4. Primary vs. sensitivity runs across positive_labels definitions.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from src.validation.manifest import get_canonical_t, get_slice_lookup, load_manifest

logger = logging.getLogger(__name__)


def prevalence_estimators(
    sample: pd.DataFrame,
    known_population_poems: int,
    positive_labels: Tuple[str, ...] = ("supported",),
    exclude_unresolved: bool = True,
) -> Dict[str, float]:
    """Compute HT and Hajek prevalence estimators from finalized poem outcomes.

    Primary run: positive_labels=("supported",)
    Sensitivity run: positive_labels=("supported", "partial")
    Do not silently code 'insufficient_context' as 0; track its weighted share separately.
    """
    if len(sample) == 0:
        return {
            "horvitz_thompson": 0.0,
            "hajek": 0.0,
            "unresolved_weight_share": 0.0,
        }

    # Ensure inclusion_probability column exists and is strictly positive
    prob_col = "inclusion_probability" if "inclusion_probability" in sample.columns else "poem_inclusion_prob"
    inc_prob = sample[prob_col].clip(lower=1e-7)

    unresolved_mask = sample["final_decision"] == "insufficient_context"
    inv_prob = 1.0 / inc_prob
    total_weight = inv_prob.sum()

    unresolved_weight_share = float(
        (unresolved_mask.astype(float) * inv_prob).sum() / max(1e-12, total_weight)
    )

    eval_df = sample[~unresolved_mask] if exclude_unresolved else sample
    if len(eval_df) == 0:
        return {
            "horvitz_thompson": 0.0,
            "hajek": 0.0,
            "unresolved_weight_share": unresolved_weight_share,
        }

    eval_inc_prob = eval_df[prob_col].clip(lower=1e-7)
    theme_present = eval_df["final_decision"].isin(positive_labels).astype(float)

    weighted_positive = float((theme_present / eval_inc_prob).sum())
    estimated_population = float((1.0 / eval_inc_prob).sum())

    ht_est = weighted_positive / max(1, known_population_poems)
    hajek_est = weighted_positive / max(1e-12, estimated_population)

    return {
        "horvitz_thompson": float(ht_est),
        "hajek": float(hajek_est),
        "unresolved_weight_share": unresolved_weight_share,
    }


def compute_author_balanced_prevalence(
    sample: pd.DataFrame,
    decade_idx: int,
    positive_labels: Tuple[str, ...] = ("supported",),
) -> Dict[str, Any]:
    """Compute author-balanced prevalence pi_hat_{h,t} in decade t.

    Macro-averages design-weighted poem rates across distinct active authors.
    """
    dec_sample = sample[sample["decade_idx"] == decade_idx]
    if len(dec_sample) == 0:
        return {
            "author_balanced_prevalence": 0.0,
            "active_authors_count": 0,
            "sparse_author_strata_count": 0,
            "within_author_rates": {},
        }

    # Remove unresolved if any
    valid_sample = dec_sample[dec_sample["final_decision"] != "insufficient_context"].copy()
    if len(valid_sample) == 0:
        return {
            "author_balanced_prevalence": 0.0,
            "active_authors_count": 0,
            "sparse_author_strata_count": 0,
            "within_author_rates": {},
        }

    prob_col = "inclusion_probability" if "inclusion_probability" in valid_sample.columns else "poem_inclusion_prob"
    valid_sample["is_positive"] = valid_sample["final_decision"].isin(positive_labels).astype(float)
    valid_sample["weight"] = 1.0 / valid_sample[prob_col].clip(lower=1e-7)

    author_rates: Dict[str, float] = {}
    sparse_strata = 0

    for auth_id, group in valid_sample.groupby("author_id"):
        if len(group) == 1:
            sparse_strata += 1
        rate = float((group["is_positive"] * group["weight"]).sum() / group["weight"].sum())
        author_rates[auth_id] = rate

    macro_avg = float(np.mean(list(author_rates.values()))) if author_rates else 0.0

    return {
        "author_balanced_prevalence": round(macro_avg, 4),
        "active_authors_count": len(author_rates),
        "sparse_author_strata_count": sparse_strata,
        "within_author_rates": {k: round(v, 4) for k, v in author_rates.items()},
    }


def compute_comprehensive_prevalence_trajectory(
    evaluations_df: pd.DataFrame,
    manifest_path: Path = Path("artifacts/manifest.json"),
    positive_labels: Tuple[str, ...] = ("supported",),
    sensitivity_labels: Tuple[str, ...] = ("supported", "partial"),
) -> pd.DataFrame:
    """Compute decadal diachronic trajectories for HT, Hajek, and author-balanced prevalence."""
    manifest = load_manifest(manifest_path)
    canonical_t = manifest["temporal_slice_resolution"]["canonical_T"]
    slice_lookup = get_slice_lookup(manifest_path)
    slice_details = {s["slice_idx"]: s["poem_count"] for s in manifest["temporal_slice_resolution"]["slice_details"]}

    rows: List[Dict[str, Any]] = []

    for t in range(canonical_t):
        dec_label = slice_lookup.get(t, f"slice_{t}")
        n_pop = slice_details.get(t, 100)
        dec_sample = evaluations_df[evaluations_df["decade_idx"] == t]

        # Primary run (supported)
        prim_est = prevalence_estimators(
            sample=dec_sample,
            known_population_poems=n_pop,
            positive_labels=positive_labels,
        )
        # Sensitivity run (supported + partial)
        sens_est = prevalence_estimators(
            sample=dec_sample,
            known_population_poems=n_pop,
            positive_labels=sensitivity_labels,
        )
        # Author-balanced
        auth_bal = compute_author_balanced_prevalence(
            sample=dec_sample,
            decade_idx=t,
            positive_labels=positive_labels,
        )

        rows.append({
            "decade_idx": t,
            "decade_label": dec_label,
            "population_poems": n_pop,
            "sample_poems": len(dec_sample),
            "primary_ht": round(prim_est["horvitz_thompson"], 4),
            "primary_hajek": round(prim_est["hajek"], 4),
            "primary_author_balanced": auth_bal["author_balanced_prevalence"],
            "sensitivity_ht": round(sens_est["horvitz_thompson"], 4),
            "sensitivity_hajek": round(sens_est["hajek"], 4),
            "unresolved_weight_share": round(prim_est["unresolved_weight_share"], 4),
            "active_authors": auth_bal["active_authors_count"],
            "sparse_authors": auth_bal["sparse_author_strata_count"],
        })

    return pd.DataFrame(rows)
