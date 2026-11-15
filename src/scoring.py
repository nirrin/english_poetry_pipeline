"""Thematic Candidate Ranking, Empirical Null Background, and Theme-Specific Threshold Calibration (v0.5.0).

Guarantees 100% two-candidate coverage for every eligible poem while rigorously separating
continuous candidate ranking from confident thematic classification via theme-specific empirical nulls.
"""

from __future__ import annotations
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from scipy.stats import scoreatpercentile


@dataclass
class PillarThreshold:
    """Empirical threshold parameters for a specific macro pillar with documented floor constraints."""

    pillar_id: int
    title: str
    tau_tentative: float
    tau_confident: float
    background_mean: float
    background_std: float
    background_p50: float
    background_p85: float
    background_p95: float
    background_n: int
    threshold_basis: str = "empirical_p95"  # "empirical_p95" or "floor_constrained"
    separation_margin: float = 0.0


@dataclass
class ThematicScoringOutput:
    """Complete scoring and threshold calibration results container."""

    assignments_df: pd.DataFrame
    thresholds_df: pd.DataFrame
    sensitivity_df: pd.DataFrame
    background_diagnostics_df: pd.DataFrame


class EmpiricalThresholdCalibrator:
    """Calibrates theme-specific presence thresholds using automated empirical null distributions."""

    def __init__(
        self,
        tentative_percentile: float = 85.0,
        confident_percentile: float = 95.0,
        random_state: int = 1798,
    ):
        self.tentative_percentile = tentative_percentile
        self.confident_percentile = confident_percentile
        self.rng = np.random.RandomState(random_state)

    def calibrate_thresholds(
        self,
        macro_scores: np.ndarray,  # shape (N, K)
        macro_titles: List[str],
        cluster_assignments: List[int],  # shape (N,), facet or macro cluster IDs
        facet_to_macro: Dict[int, int],
        is_outlier: List[bool],
    ) -> List[PillarThreshold]:
        """Build empirical background distribution for each pillar from out-of-cluster & randomized pairings."""
        N, K = macro_scores.shape
        thresholds: List[PillarThreshold] = []

        for k in range(K):
            # 1. Negative control pool: poems whose primary cluster does not map to pillar k
            neg_indices = [
                i for i in range(N)
                if is_outlier[i] or facet_to_macro.get(cluster_assignments[i], -1) != k
            ]

            if len(neg_indices) >= 20:
                bg_scores = macro_scores[neg_indices, k]
            else:
                # Fallback to lower 75% of scores for pillar k if cluster membership is small
                p75_val = float(np.percentile(macro_scores[:, k], 75.0))
                bg_scores = macro_scores[macro_scores[:, k] <= p75_val, k]

            # Empirical out-of-cluster background; not a lexical permutation control.
            combined_bg = bg_scores
            if len(combined_bg) == 0:
                raise ValueError("Insufficient background observations for threshold calibration")

            bg_mean = float(np.mean(combined_bg))
            bg_std = float(np.std(combined_bg))
            p50 = float(np.percentile(combined_bg, 50.0))
            p85 = float(np.percentile(combined_bg, self.tentative_percentile))
            p95 = float(np.percentile(combined_bg, self.confident_percentile))

            # Bound thresholds to meaningful literary range:
            # tau_tentative in [0.42, 0.50], tau_confident in [0.47, 0.62]
            tau_tent = max(0.42, min(0.50, p85))
            raw_tau_conf = max(tau_tent + 0.05, min(0.62, p95))
            tau_conf = max(0.47, raw_tau_conf)

            basis = "empirical_p95" if tau_conf == p95 else ("cap_constrained_0.62" if p95 > .62 else "floor_or_margin_constrained")
            sep_margin = round(tau_conf - bg_mean, 4)

            thresholds.append(
                PillarThreshold(
                    pillar_id=k,
                    title=macro_titles[k],
                    tau_tentative=round(tau_tent, 4),
                    tau_confident=round(tau_conf, 4),
                    background_mean=round(bg_mean, 4),
                    background_std=round(bg_std, 4),
                    background_p50=round(p50, 4),
                    background_p85=round(p85, 4),
                    background_p95=round(p95, 4),
                    background_n=len(combined_bg),
                    threshold_basis=basis,
                    separation_margin=sep_margin,
                )
            )

        return thresholds

    def compute_sensitivity_grid(
        self,
        macro_scores: np.ndarray,
        threshold_levels: Optional[List[float]] = None,
    ) -> pd.DataFrame:
        """Compute coverage sensitivity curve across candidate threshold cuts."""
        if threshold_levels is None:
            threshold_levels = [0.30, 0.35, 0.40, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70]

        N = macro_scores.shape[0]
        records = []
        for tau in threshold_levels:
            has_at_least_1 = int(np.sum(np.any(macro_scores >= tau, axis=1)))
            has_at_least_2 = int(np.sum(np.sum(macro_scores >= tau, axis=1) >= 2))
            mean_active = float(np.mean(np.sum(macro_scores >= tau, axis=1)))
            records.append({
                "threshold": tau,
                "poems_with_ge_1_theme": has_at_least_1,
                "pct_with_ge_1_theme": round((has_at_least_1 / N) * 100.0, 2),
                "poems_with_ge_2_themes": has_at_least_2,
                "pct_with_ge_2_themes": round((has_at_least_2 / N) * 100.0, 2),
                "mean_active_themes_per_poem": round(mean_active, 3),
            })
        return pd.DataFrame(records)


def rank_and_classify_poems(
    df: pd.DataFrame,
    macro_scores: np.ndarray,  # shape (N, K)
    facet_scores: np.ndarray,  # shape (N, F)
    macro_titles: List[str],
    facet_titles: List[str],
    thresholds: List[PillarThreshold],
    discovery_assignments: List[int],
    discovery_outliers: List[bool],
    poem_chunk_summaries: Optional[List[Dict[str, Any]]] = None,
    facet_synthesis_source: Optional[Dict[int, str]] = None,
    pillar_synthesis_source: Optional[Dict[int, str]] = None,
    facet_to_macro: Optional[Dict[int, int]] = None,
    taxonomy_version: str = "0.5.0",
    scoring_version: str = "v0.5.0-two-tier-calibrated",
    threshold_version: str = "v0.5.0-empirical-null",
) -> pd.DataFrame:
    """Format final enriched dataset strictly conforming to Section 9 schema specification."""
    N, K = macro_scores.shape
    _, F = facet_scores.shape

    tau_tent_map = {t.pillar_id: t.tau_tentative for t in thresholds}
    tau_conf_map = {t.pillar_id: t.tau_confident for t in thresholds}
    facet_source_map = facet_synthesis_source or {}
    pillar_source_map = pillar_synthesis_source or {}
    f2m_map = facet_to_macro or {}

    records = []
    for idx, row in df.iterrows():
        cid = str(row.get("canonical_poem_id", f"P-{idx}"))
        p_text = str(row.get("poem_text", ""))
        p_macro = macro_scores[idx]
        p_facet = facet_scores[idx]
        clust_f_id = discovery_assignments[idx] if idx < len(discovery_assignments) else -1
        clust_m_id = f2m_map.get(clust_f_id, -1)
        is_out = bool(discovery_outliers[idx]) if idx < len(discovery_outliers) else False

        # 1. Tier 1 Macro Candidates (100% complete ranking)
        sorted_m_indices = np.argsort(p_macro)[::-1]
        top1_m_id = int(sorted_m_indices[0])
        top1_m_title = macro_titles[top1_m_id]
        top1_m_score = float(p_macro[top1_m_id])

        top2_m_id = int(sorted_m_indices[1]) if len(sorted_m_indices) > 1 else -1
        top2_m_title = macro_titles[top2_m_id] if top2_m_id >= 0 else "None"
        top2_m_score = float(p_macro[top2_m_id]) if top2_m_id >= 0 else 0.0

        score_margin = round(top1_m_score - top2_m_score, 4)

        all_macro_dict = {
            macro_titles[m]: round(float(p_macro[m]), 4)
            for m in sorted_m_indices
        }

        # 2. Tier 2 Facet Candidates
        sorted_f_indices = np.argsort(p_facet)[::-1]
        top1_f_id = int(sorted_f_indices[0])
        top1_f_title = facet_titles[top1_f_id]
        top1_f_score = float(p_facet[top1_f_id])

        top2_f_id = int(sorted_f_indices[1]) if len(sorted_f_indices) > 1 else -1
        top2_f_title = facet_titles[top2_f_id] if top2_f_id >= 0 else "None"
        top2_f_score = float(p_facet[top2_f_id]) if top2_f_id >= 0 else 0.0

        all_facet_dict = {
            facet_titles[f]: round(float(p_facet[f]), 4)
            for f in sorted_f_indices
        }

        # 3. Confident & Tentative Theme Classification via Theme-Specific Thresholds (4-decimal consistent rounding)
        r_top1_score = round(top1_m_score, 4)
        r_top1_conf_tau = round(tau_conf_map.get(top1_m_id, 0.55), 4)
        r_top1_tent_tau = round(tau_tent_map.get(top1_m_id, 0.45), 4)

        top1_is_conf = bool(r_top1_score >= r_top1_conf_tau)
        top1_is_tent = bool(not top1_is_conf and r_top1_score >= r_top1_tent_tau)

        # Confident active macros under theme-specific confident thresholds
        confident_macros = [
            int(m) for m in range(K)
            if round(float(p_macro[m]), 4) >= round(tau_conf_map.get(m, 0.55), 4)
        ]
        confident_active_theme_count = len(confident_macros)
        any_theme_is_conf = bool(confident_active_theme_count > 0)

        # Tentative active macros under theme-specific tentative thresholds
        tentative_macros = [
            int(m) for m in range(K)
            if round(float(p_macro[m]), 4) >= round(tau_tent_map.get(m, 0.45), 4)
        ]
        tentative_active_theme_count = len(tentative_macros)

        if any_theme_is_conf or top1_is_conf:
            status = "confident"
            is_abstained = False
        elif tentative_active_theme_count > 0:
            status = "tentative"
            is_abstained = False
        else:
            status = "unassigned"
            is_abstained = True

        active_macros = confident_macros
        active_theme_count = confident_active_theme_count

        # Active macros under universal 0.55 cutoff (for backwards reproducibility)
        active_macros_055 = [
            int(m) for m in range(K)
            if round(float(p_macro[m]), 4) >= 0.5500
        ]
        active_theme_count_at_055 = len(active_macros_055)

        # Active facets (exceeding top1 facet tentative cutoff)
        active_facets = [
            int(f) for f in range(F)
            if round(float(p_facet[f]), 4) >= 0.5000
        ]

        # Chunk summary metadata
        chunk_info = {"chunk_count": 1, "chunk_support_summary": "single_chunk"}
        if poem_chunk_summaries and idx < len(poem_chunk_summaries):
            chunk_info = poem_chunk_summaries[idx]

        records.append({
            "canonical_poem_id": cid,
            # Metadata
            "poem_title": row.get("poem_title", "Untitled"),
            "author": row.get("poet", row.get("author", "Unknown")),
            "first_publication_year": row.get("first_publication_year", row.get("year", "N/A")),
            "source_edition_year": row.get("source_edition_year", "N/A"),
            "composition_year": row.get("composition_year", "N/A"),
            "date_confidence": row.get("date_confidence", "medium"),
            "decade": row.get("decade", "N/A"),
            "country_association": row.get("country", row.get("country_association", "Unknown")),
            "location": row.get("country", row.get("country_association", "Unknown")),
            "book_title": row.get("book_title", row.get("book", "Unknown")),
            "book": row.get("book_title", row.get("book", "Unknown")),
            "gutenberg_id": str(row.get("gutenberg_id", "")),
            # Tier 1 Macro Candidates
            "top1_macro_id": top1_m_id,
            "top1_macro_title": top1_m_title,
            "top1_macro_score": round(top1_m_score, 4),
            "top2_macro_id": top2_m_id,
            "top2_macro_title": top2_m_title,
            "top2_macro_score": round(top2_m_score, 4),
            "top1_is_confident": top1_is_conf,
            "top1_is_tentative": top1_is_tent,
            "any_theme_is_confident": any_theme_is_conf,
            "confident_active_theme_count": confident_active_theme_count,
            "tentative_active_theme_count": tentative_active_theme_count,
            "all_macro_scores_json": json.dumps(all_macro_dict),
            # Tier 2 Facet Candidates
            "top1_facet_id": top1_f_id,
            "top1_facet_title": top1_f_title,
            "top1_facet_score": round(top1_f_score, 4),
            "top2_facet_id": top2_f_id,
            "top2_facet_title": top2_f_title,
            "top2_facet_score": round(top2_f_score, 4),
            "all_facet_scores_json": json.dumps(all_facet_dict),
            # Classification & Uncertainty
            "theme_assignment_status": status,
            "active_theme_count": active_theme_count,
            "active_theme_count_at_055": active_theme_count_at_055,
            "active_macro_ids": json.dumps(active_macros),
            "active_facet_ids": json.dumps(active_facets),
            "score_margin": score_margin,
            "is_theme_abstained": is_abstained,
            "is_outlier": is_out,
            # Cluster, Synthesis & Outlier Provenance
            "cluster_macro_title": macro_titles[clust_m_id] if 0 <= clust_m_id < K and not is_out else "Unclassified / Outlier",
            "cluster_facet_title": facet_titles[clust_f_id] if 0 <= clust_f_id < F and not is_out else "Unclassified / Outlier",
            "facet_synthesis_source": facet_source_map.get(clust_f_id, "heuristic_fallback" if is_out else "unknown"),
            "macro_synthesis_source": pillar_source_map.get(clust_m_id, "heuristic_fallback" if is_out else "unknown"),
            "raw_hdbscan_cluster": clust_f_id,
            # Legacy compatible columns for continuity
            "primary_macro_pillar": "Theme Abstained / Unassigned" if is_abstained else top1_m_title,
            "primary_macro_score": round(top1_m_score, 4),
            "secondary_macro_pillar": top2_m_title,
            "secondary_macro_score": round(top2_m_score, 4),
            "abstained_at_assignment_threshold": bool(active_theme_count == 0),
            # Evidence and Provenance
            "chunk_count": chunk_info.get("chunk_count", 1),
            "chunk_support_summary": chunk_info.get("chunk_support_summary", "single_chunk"),
            "taxonomy_version": taxonomy_version,
            "embedding_model_version": "all-MiniLM-L6-v2",
            "scoring_version": scoring_version,
            "threshold_version": threshold_version,
            "poem_text": p_text,
        })

    result = pd.DataFrame(records)
    for name in df.columns:
        if name not in result.columns:
            result[name] = df[name].to_numpy()
    result['all_macro_scores_by_id_json'] = [json.dumps({str(k): round(float(v),4) for k,v in enumerate(values)}) for values in macro_scores]
    result['all_facet_scores_by_id_json'] = [json.dumps({str(k): round(float(v),4) for k,v in enumerate(values)}) for values in facet_scores]
    return result
