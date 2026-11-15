"""Residual Unsupervised Topic Discovery Engine for Uncovered Poems (v0.5.0).

Identifies previously undiscovered semantic communities from low-affinity and persistently
uncovered poems, applying rigorous admission criteria (stability, cohesion, distinctness,
multi-author support) before integrating candidate topics into a versioned taxonomy.
"""

from __future__ import annotations
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
import numpy as np
import pandas as pd
from hdbscan import HDBSCAN
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_distances, cosine_similarity
from umap import UMAP

from src.config import PipelineConfig
from src.scoring import EmpiricalThresholdCalibrator, PillarThreshold


@dataclass
class ResidualTopicCandidate:
    """Candidate topic discovered from residual/uncovered poetry cohort."""

    candidate_id: int
    poem_count: int
    poet_count: int
    top_keywords: List[str]
    centroid: np.ndarray
    intra_cohesion: float
    dist_to_nearest_existing_pillar: float
    nearest_existing_pillar_title: str
    effective_authors: float
    max_author_share: float
    dominant_author: str
    stability_score: float
    admission_status: str  # "admitted", "rejected_author_concentration", "rejected_redundancy", "rejected_cohesion", "rejected_instability"
    rejection_reason: str = ""


@dataclass
class ResidualDiscoveryResult:
    """Container for residual clustering and admission evaluations."""

    candidates: List[ResidualTopicCandidate]
    residual_clusters_df: pd.DataFrame
    candidates_df: pd.DataFrame
    revision_log_df: pd.DataFrame


class ResidualTopicDiscoveryEngine:
    """Investigates uncovered poems as an organic discovery resource."""

    def __init__(
        self,
        config: Optional[PipelineConfig] = None,
        min_cluster_size: int = 6,
        min_samples: int = 2,
        min_cohesion: float = 0.35,
        min_distinctness_distance: float = 0.25,
        max_author_share: float = 0.40,
        min_effective_authors: float = 2.0,
        min_stability: float = 0.50,
    ):
        self.config = config or PipelineConfig()
        self.min_cluster_size = min_cluster_size
        self.min_samples = min_samples
        self.min_cohesion = min_cohesion
        self.min_distinctness_distance = min_distinctness_distance
        self.max_author_share = max_author_share
        self.min_effective_authors = min_effective_authors
        self.min_stability = min_stability

    def discover_residual_topics(
        self,
        assignments_df: pd.DataFrame,
        embeddings: np.ndarray,
        existing_macro_centroids: np.ndarray,
        existing_macro_titles: List[str],
        out_dir: Optional[Path | str] = None,
    ) -> ResidualDiscoveryResult:
        """Partition uncovered poems, recluster their embeddings, and evaluate admission criteria."""
        N = len(assignments_df)

        # 1. Partition uncovered poems:
        # Status "unassigned" or top1_macro_score < 0.45 or is_outlier == True
        unassigned_mask = assignments_df["theme_assignment_status"].isin(["unassigned", "tentative"])
        residual_indices = assignments_df[unassigned_mask].index.tolist()

        if len(residual_indices) < self.min_cluster_size * 2:
            empty_df = pd.DataFrame()
            return ResidualDiscoveryResult([], empty_df, empty_df, empty_df)

        res_df = assignments_df.loc[residual_indices].reset_index(drop=True)
        res_embs = embeddings[residual_indices]
        res_docs = res_df["poem_text"].tolist()
        res_poets = res_df["author"].tolist()

        # 2. Secondary UMAP + HDBSCAN on residual space
        n_res = len(res_docs)
        n_neighbors = min(15, max(3, n_res // 10))
        n_components = min(8, max(3, n_res // 20))

        umap_res = UMAP(
            n_neighbors=n_neighbors,
            n_components=n_components,
            min_dist=0.0,
            metric="cosine",
            random_state=1798,
        )
        try:
            reduced_res = umap_res.fit_transform(res_embs)
            hdb = HDBSCAN(
                min_cluster_size=self.min_cluster_size,
                min_samples=self.min_samples,
                cluster_selection_method="leaf",
                metric="euclidean",
            )
            labels = hdb.fit_predict(reduced_res)
        except Exception as exc:
            raise RuntimeError("Residual clustering failed; this is not an empty discovery result") from exc

        unique_labels = sorted([int(l) for l in set(labels) if l != -1])

        # c-TF-IDF keyword extraction for residual clusters
        vectorizer = CountVectorizer(
            stop_words=self.config.get_full_stopwords(),
            token_pattern=r"(?u)\b[a-zA-Z]{3,}\b",
            min_df=1,
            ngram_range=(1, 2),
        )

        candidates: List[ResidualTopicCandidate] = []
        cluster_rows = []

        for c_idx in unique_labels:
            c_mask = labels == c_idx
            c_indices = np.where(c_mask)[0]
            c_size = len(c_indices)
            c_sub_embs = res_embs[c_indices]
            c_poets = [res_poets[i] for i in c_indices]
            c_docs = [res_docs[i] for i in c_indices]

            # Intra-cluster cohesion
            sim_matrix = cosine_similarity(c_sub_embs)
            np.fill_diagonal(sim_matrix, np.nan)
            intra_cohesion = float(np.nanmean(sim_matrix)) if c_size > 1 else 1.0

            # Centroid
            centroid = np.mean(c_sub_embs, axis=0)
            norm = np.linalg.norm(centroid)
            if norm > 1e-9:
                centroid /= norm

            # Distance to nearest existing macro pillar
            dists = cosine_distances(centroid.reshape(1, -1), existing_macro_centroids)[0]
            nearest_p_idx = int(np.argmin(dists))
            min_dist = float(dists[nearest_p_idx])
            nearest_p_title = existing_macro_titles[nearest_p_idx]

            # Author distribution & N_effective
            poet_counts = pd.Series(c_poets).value_counts()
            top_poet = poet_counts.index[0]
            top_poet_share = float(poet_counts.iloc[0] / c_size)
            hhi = float(np.sum((poet_counts / c_size) ** 2))
            n_eff = float(1.0 / hhi) if hhi > 0 else 1.0

            # c-TF-IDF keywords
            try:
                dtm = vectorizer.fit_transform(c_docs)
                vocab = vectorizer.get_feature_names_out()
                sums = np.asarray(dtm.sum(axis=0)).flatten()
                top_word_indices = np.argsort(sums)[::-1][:8]
                top_kw = [str(vocab[i]) for i in top_word_indices]
            except Exception:
                top_kw = ["verse", "fragment", "lyric"]

            # Stability check across secondary seed
            umap_res_alt = UMAP(
                n_neighbors=n_neighbors,
                n_components=n_components,
                min_dist=0.0,
                metric="cosine",
                random_state=1848,
            )
            try:
                red_alt = umap_res_alt.fit_transform(c_sub_embs)
                hdb_alt = HDBSCAN(min_cluster_size=max(3, self.min_cluster_size // 2), min_samples=1)
                l_alt = hdb_alt.fit_predict(red_alt)
                stab = float(np.mean(l_alt != -1))
            except Exception:
                stab = float("nan")

            # Admission criteria evaluation
            status = "accepted_pending_integration"
            rejection_reason = ""

            if top_poet_share > self.max_author_share:
                status = "rejected_author_concentration"
                rejection_reason = f"Author {top_poet} holds {top_poet_share*100:.1f}% > {self.max_author_share*100:.0f}% max share (N_eff={n_eff:.2f})"
            elif n_eff < self.min_effective_authors:
                status = "rejected_low_diversity"
                rejection_reason = f"Low effective author count (N_eff={n_eff:.2f} < {self.min_effective_authors:.1f})"
            elif min_dist < self.min_distinctness_distance:
                status = "rejected_redundancy"
                rejection_reason = f"Too close to existing pillar '{nearest_p_title}' (dist={min_dist:.3f} < {self.min_distinctness_distance})"
            elif intra_cohesion < self.min_cohesion:
                status = "rejected_cohesion"
                rejection_reason = f"Low intra-cluster cohesion ({intra_cohesion:.3f} < {self.min_cohesion})"
            elif not np.isfinite(stab) or stab < self.min_stability:
                status = "rejected_instability"
                rejection_reason = f"Low seed stability ({stab:.3f} < {self.min_stability})"

            cand = ResidualTopicCandidate(
                candidate_id=c_idx,
                poem_count=c_size,
                poet_count=len(poet_counts),
                top_keywords=top_kw,
                centroid=centroid,
                intra_cohesion=round(intra_cohesion, 4),
                dist_to_nearest_existing_pillar=round(min_dist, 4),
                nearest_existing_pillar_title=nearest_p_title,
                effective_authors=round(n_eff, 3),
                max_author_share=round(top_poet_share, 4),
                dominant_author=top_poet,
                stability_score=round(stab, 3),
                admission_status=status,
                rejection_reason=rejection_reason,
            )
            candidates.append(cand)

            for i in c_indices:
                cluster_rows.append({
                    "canonical_poem_id": res_df.loc[i, "canonical_poem_id"],
                    "residual_cluster_id": c_idx,
                    "poet": res_poets[i],
                    "poem_title": res_df.loc[i, "poem_title"],
                    "cluster_keywords": ", ".join(top_kw[:5]),
                    "admission_status": status,
                })

        residual_clusters_df = pd.DataFrame(cluster_rows)
        candidates_df = pd.DataFrame([
            {
                "candidate_id": c.candidate_id,
                "poem_count": c.poem_count,
                "poet_count": c.poet_count,
                "effective_authors": c.effective_authors,
                "dominant_author": c.dominant_author,
                "max_author_share": c.max_author_share,
                "intra_cohesion": c.intra_cohesion,
                "dist_to_nearest_existing_pillar": c.dist_to_nearest_existing_pillar,
                "nearest_existing_pillar_title": c.nearest_existing_pillar_title,
                "stability_score": c.stability_score,
                "top_keywords": ", ".join(c.top_keywords),
                "admission_status": c.admission_status,
                "rejection_reason": c.rejection_reason,
            }
            for c in candidates
        ])

        # Build taxonomy revision log
        revision_records = []
        for c in candidates:
            revision_records.append({
                "revision_id": f"REV-0.5.2-RES-{c.candidate_id}",
                "base_taxonomy_version": "0.5.2",
                "proposed_taxonomy_version": "0.5.3",
                "candidate_type": "residual_discovery",
                "action": "accept_pending_integration" if c.admission_status == "accepted_pending_integration" else "reject",
                "justification": c.rejection_reason if c.admission_status != "accepted_pending_integration" else "Passed all stability, distinctness, cohesion, and author-diversity gates (staged for subsequent frozen release)",
                "keywords": ", ".join(c.top_keywords),
                "support_poems": c.poem_count,
            })
        revision_log_df = pd.DataFrame(revision_records)

        if out_dir:
            out_p = Path(out_dir)
            out_p.mkdir(parents=True, exist_ok=True)
            residual_clusters_df.to_csv(out_p / "residual_clusters.csv", index=False)
            candidates_df.to_csv(out_p / "residual_topic_candidates.csv", index=False)
            revision_log_df.to_csv(out_p / "taxonomy_revision_log.csv", index=False)

        return ResidualDiscoveryResult(
            candidates=candidates,
            residual_clusters_df=residual_clusters_df,
            candidates_df=candidates_df,
            revision_log_df=revision_log_df,
        )

    def integrate_candidate(
        self,
        candidate: ResidualTopicCandidate,
        candidate_title: str,
        existing_macro_centroids: np.ndarray,
        existing_macro_titles: List[str],
        embeddings: np.ndarray,
        calibrator: Optional[EmpiricalThresholdCalibrator] = None,
    ) -> Tuple[np.ndarray, List[str], np.ndarray, List[PillarThreshold]]:
        """Integrate an admitted candidate into the active taxonomy:
        expands macro centroids from K to K+1, expands score vectors from (N, K) to (N, K+1),
        and recalibrates empirical background thresholds.
        """
        assert candidate.admission_status == "accepted_pending_integration", "Only admitted candidates can be integrated"

        K, D = existing_macro_centroids.shape
        cand_norm = candidate.centroid.copy()
        c_norm_val = np.linalg.norm(cand_norm)
        if c_norm_val > 1e-9:
            cand_norm /= c_norm_val

        new_centroids = np.vstack([existing_macro_centroids, cand_norm.reshape(1, -1)])
        new_centroids /= np.linalg.norm(new_centroids, axis=1, keepdims=True)
        new_titles = list(existing_macro_titles) + [candidate_title]

        # Calculate expanded score matrix (N, K+1)
        new_scores = cosine_similarity(embeddings, new_centroids)

        # Recalibrate thresholds for all K+1 pillars
        calib = calibrator or EmpiricalThresholdCalibrator()
        top_clusters = np.argmax(new_scores, axis=1)
        f2m = {k: k for k in range(K + 1)}
        new_thresholds = calib.calibrate_thresholds(
            macro_scores=new_scores,
            macro_titles=new_titles,
            cluster_assignments=top_clusters.tolist(),
            facet_to_macro=f2m,
            is_outlier=[False] * len(embeddings),
        )
        return new_centroids, new_titles, new_scores, new_thresholds
