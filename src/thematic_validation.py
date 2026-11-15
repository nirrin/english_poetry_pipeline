"""Thematic Evidence Validation & Multi-Level Author Diversity Accounting Engine (v0.5.2).

Implements independent validation stages conforming to Section 1 & Section 3 reviews:
Gate A: Author Diversity Accounting across Hard Clusters, Facets, and Scored Multi-Label Cohorts
        with Leave-One-Author-Out (LOAO) Generalization Testing.
Gate B: Thematic Evidence Admission evaluating direct textual evidence, cross-author generalization,
        semantic distinctiveness, hierarchical coherence, and corpus integrity.
"""

from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_distances, cosine_similarity

from src.discovery import DiscoveryResult
from src.hierarchy import TwoTierTaxonomy
from src.scoring import PillarThreshold


class ThematicEvidenceValidator:
    """Orchestrates Gate A (Author Diversity Accounting) and Gate B (Thematic Evidence Admission)."""

    def __init__(self, screening_author_share_threshold: float = 0.35, loao_stability_threshold: float = 0.85):
        self.screen_threshold = screening_author_share_threshold
        self.loao_threshold = loao_stability_threshold

    def audit_author_diversity(
        self,
        df: pd.DataFrame,
        discovery: DiscoveryResult,
        taxonomy: TwoTierTaxonomy,
        macro_scores: np.ndarray,
        thresholds: List[PillarThreshold],
        embeddings: np.ndarray,
    ) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[int, float]]:
        """Gate A: Multi-level Author Diversity Accounting across Facets, Discovery Clusters, and Scored Cohorts."""
        N = len(df)
        K = len(taxonomy.macro_pillars)
        poets = df["author"].tolist() if "author" in df.columns else df["poet"].tolist()
        doc_facets = discovery.doc_assignments
        is_outlier = discovery.is_outlier
        f2m = taxonomy.facet_to_macro

        # 1. Facet-level author diversity audit
        facet_records = []
        for fid, f_title in taxonomy.facet_titles.items():
            f_indices = [i for i in range(N) if doc_facets[i] == fid and not is_outlier[i]]
            f_n = len(f_indices)
            if f_n == 0:
                continue
            f_poets = [poets[i] for i in f_indices]
            vc = pd.Series(f_poets).value_counts()
            top_poet = str(vc.index[0])
            top_share = float(vc.iloc[0] / f_n)
            hhi = float(np.sum((vc / f_n) ** 2))
            n_eff = float(1.0 / hhi) if hhi > 0 else 1.0
            parent_p_id = f2m.get(fid, -1)
            parent_p_title = taxonomy.macro_pillars[parent_p_id].title if parent_p_id in taxonomy.macro_pillars else "Unassigned"
            is_warn = bool(top_share > self.screen_threshold and f_n >= 5)

            facet_records.append({
                "facet_id": fid,
                "facet_title": f_title,
                "parent_pillar_id": parent_p_id,
                "parent_pillar_title": parent_p_title,
                "hard_members_count": f_n,
                "distinct_authors": len(vc),
                "dominant_author": top_poet,
                "facet_author_max_share": round(top_share, 4),
                "facet_effective_authors": round(n_eff, 2),
                "diagnostic_warning": "WARNING" if is_warn else "PASS",
            })
        facet_audit_df = pd.DataFrame(facet_records)

        # 2. Macro Pillar Hard Discovery Membership vs Continuous Scored Assignment
        pillar_records = []
        loao_scores: Dict[int, float] = {}

        top1_assigned_macros = np.argmax(macro_scores, axis=1)

        for p_id, pillar in taxonomy.macro_pillars.items():
            child_fids = set(pillar.facet_ids)
            hard_indices = [i for i in range(N) if doc_facets[i] in child_fids and not is_outlier[i]]
            hard_n = len(hard_indices)
            if hard_n > 0:
                hard_poets = [poets[i] for i in hard_indices]
                h_vc = pd.Series(hard_poets).value_counts()
                h_top_poet = str(h_vc.index[0])
                h_max_share = float(h_vc.iloc[0] / hard_n)
                h_hhi = float(np.sum((h_vc / hard_n) ** 2))
                h_n_eff = float(1.0 / h_hhi) if h_hhi > 0 else 1.0
            else:
                h_vc = pd.Series(dtype=float)
                h_top_poet = "None"
                h_max_share = 0.0
                h_n_eff = 1.0

            # Scored Multi-Label Active Cohort (Score >= tau_confident)
            tau_conf = thresholds[p_id].tau_confident
            scored_indices = [i for i in range(N) if macro_scores[i, p_id] >= tau_conf]
            scored_n = len(scored_indices)
            if scored_n > 0:
                scored_poets = [poets[i] for i in scored_indices]
                s_vc = pd.Series(scored_poets).value_counts()
                s_top_poet = str(s_vc.index[0])
                s_max_share = float(s_vc.iloc[0] / scored_n)
                s_hhi = float(np.sum((s_vc / scored_n) ** 2))
                s_n_eff = float(1.0 / s_hhi) if s_hhi > 0 else 1.0
            else:
                s_vc = pd.Series(dtype=float)
                s_top_poet = "None"
                s_max_share = 0.0
                s_n_eff = 1.0

            # Leave-One-Author-Out (LOAO) Generalization Test on assigned poems
            assigned_k_indices = [i for i in range(N) if top1_assigned_macros[i] == p_id]
            if len(assigned_k_indices) >= 5:
                k_poets = [poets[i] for i in assigned_k_indices]
                dominant_assigned_poet = pd.Series(k_poets).value_counts().index[0]
                rem_indices = [i for i in assigned_k_indices if poets[i] != dominant_assigned_poet]
                if rem_indices:
                    rem_centroid = np.mean(embeddings[rem_indices], axis=0)
                    rem_norm = np.linalg.norm(rem_centroid)
                    if rem_norm > 1e-9:
                        rem_centroid /= rem_norm
                    orig_centroid = pillar.centroid
                    orig_norm = np.linalg.norm(orig_centroid)
                    if orig_norm > 1e-9:
                        orig_centroid = orig_centroid / orig_norm
                    loao_sim = float(np.dot(orig_centroid, rem_centroid))
                else:
                    loao_sim = float("nan")
            else:
                loao_sim = float("nan")
            loao_scores[p_id] = round(loao_sim, 4)

            hard_warn = bool(h_max_share > self.screen_threshold and hard_n >= 5)
            # Final validation status requires scored share <= 35% AND LOAO r >= 0.85
            auth_pass = (s_max_share <= 0.35 and loao_sim >= self.loao_threshold)

            primary_poets = pd.Series([poets[i] for i in assigned_k_indices], dtype=str).value_counts()
            pillar_records.append({
                "primary_ranked_poems": len(assigned_k_indices),
                "primary_dominant_author": str(primary_poets.index[0]) if len(primary_poets) else "None",
                "primary_dominant_count": int(primary_poets.iloc[0]) if len(primary_poets) else 0,
                "primary_max_author_share": float(primary_poets.iloc[0]/len(assigned_k_indices)) if len(primary_poets) else 0.,
                "confident_dominant_count": int(s_vc.iloc[0]) if len(s_vc) else 0,
                "confident_threshold": tau_conf,
                "pillar_id": p_id,
                "pillar_title": pillar.title,
                "cluster_interpretation_type": pillar.cluster_type,
                "facet_count": len(pillar.facet_ids),
                "hard_cluster_poems": hard_n,
                "hard_cluster_distinct_authors": len(h_vc),
                "hard_cluster_dominant_author": h_top_poet,
                "pillar_cluster_author_max_share": round(h_max_share, 4),
                "pillar_effective_authors": round(h_n_eff, 2),
                "scored_confident_poems": scored_n,
                "scored_distinct_authors": len(s_vc),
                "scored_dominant_author": s_top_poet,
                "pillar_scored_author_max_share": round(s_max_share, 4),
                "scored_effective_authors": round(s_n_eff, 2),
                "leave_one_author_out_stability": round(loao_sim, 4),
                "diagnostic_warning": "WARNING" if hard_warn else "PASS",
                "author_diversity_status": ("INSUFFICIENT_DATA" if not np.isfinite(loao_sim) else "PASS" if auth_pass else "FAIL"),
            })

        pillar_audit_df = pd.DataFrame(pillar_records)
        return pillar_audit_df, facet_audit_df, loao_scores

    def evaluate_thematic_admission(
        self,
        taxonomy: TwoTierTaxonomy,
        pillar_audit_df: pd.DataFrame,
        loao_scores: Dict[int, float],
        macro_scores: np.ndarray,
        taxonomy_version: str = "0.5.2",
        bodies_dir=None,
    ) -> pd.DataFrame:
        """Gate B: Evaluates the 5 thematic evidence checks and decides admission outcome."""
        K = len(taxonomy.macro_pillars)
        centroids = np.array([taxonomy.macro_pillars[p].centroid for p in range(K)])
        dists = cosine_distances(centroids, centroids)
        np.fill_diagonal(dists, 999.0)

        admission_records = []
        for p_id, pillar in taxonomy.macro_pillars.items():
            row = pillar_audit_df.loc[pillar_audit_df["pillar_id"] == p_id].iloc[0]
            h_share = float(row["pillar_cluster_author_max_share"])
            h_top = str(row["hard_cluster_dominant_author"])
            s_share = float(row["pillar_scored_author_max_share"])
            s_top = str(row["scored_dominant_author"])
            loao_r = loao_scores.get(p_id, float("nan"))
            c_type = pillar.cluster_type

            # Neither generated excerpts nor centroid coherence establish a relationship.
            from src.relational_evidence import evaluate_dossier
            dossier = pillar.evidence_dossier.get("independent_proposition_dossier", {})
            evaluation = evaluate_dossier(dossier, bodies_dir=bodies_dir)
            evidence_status = "independently_supported" if evaluation['admission_allowed'] else evaluation['status'].lower()
            cross_author_gen = "cross_author_supported" if loao_r >= self.loao_threshold and s_share <= .35 else "not_demonstrated"
            min_dist = float(np.min(dists[p_id]))
            distinctness_status = "distinct" if min_dist >= .15 else "overlapping_caution"
            coherence_status = ("not_applicable_single_facet" if len(pillar.facet_ids)<=1 else
                "hierarchically_coherent" if pillar.cohesion_score>=.4 else "heterogeneous_grouping")
            corpus_integrity = pillar.evidence_dossier.get("source_integrity_status", "not_demonstrated")
            auth_div_status = "diagnostic_warning_flagged" if h_share > self.screen_threshold else "pass_screen"
            if c_type == "literary_theme":
                passed = (evaluation['admission_allowed'] and corpus_integrity == "PASS"
                    and cross_author_gen == "cross_author_supported" and distinctness_status == "distinct")
                admission_decision = "admitted_literary_theme" if passed else "provisional_literary_theme"
                rationale = ("Independent held-out relational evidence passed." if passed else
                    "Provisional: independent source-grounded relational propositions and motif-matched controls must pass. "
                    "Generated labels, author diversity, and cluster coherence do not demonstrate literary validity.")
            else:
                # Proposed motif/style/form labels are exploratory until independently checked too.
                admission_decision = "provisional_" + c_type if c_type in ("subject_motif","stylistic_convention","poetic_form") else "deferred_unresolved"
                rationale = "Exploratory pattern; label-specific independent passage review is pending."
            pillar.evidence_dossier['relational_evaluation'] = evaluation

            # Update evidence dossier with all 12 required decision fields
            pillar.evidence_dossier.update({
                "pillar_id": p_id,
                "proposed_title": pillar.title,
                "cluster_interpretation_type": c_type,
                "evidence_status": evidence_status,
                "author_diversity_status": auth_div_status,
                "cross_author_generalization": cross_author_gen,
                "semantic_distinctiveness": distinctness_status,
                "hierarchical_coherence": coherence_status,
                "text_integrity_status": corpus_integrity,
                "admission_decision": admission_decision,
                "admission_rationale": rationale,
                "taxonomy_version": taxonomy_version,
            })

            admission_records.append({
                "pillar_id": p_id,
                "proposed_title": pillar.title,
                "cluster_interpretation_type": c_type,
                "evidence_status": evidence_status,
                "author_diversity_status": auth_div_status,
                "cross_author_generalization": cross_author_gen,
                "semantic_distinctiveness": distinctness_status,
                "hierarchical_coherence": coherence_status,
                "text_integrity_status": corpus_integrity,
                "admission_decision": admission_decision,
                "admission_rationale": rationale,
                "taxonomy_version": taxonomy_version,
            })

        return pd.DataFrame(admission_records)
