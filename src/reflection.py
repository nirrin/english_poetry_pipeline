"""Diagnostic Reflection Engine: Bias, Redundancy, and Temporal Auditing."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

from src.config import PipelineConfig
from src.discovery import DiscoveryResult
from src.hierarchy import TwoTierTaxonomy


@dataclass
class ReflectionAuditReport:
    """Diagnostic audit results evaluating author capture, redundancy, and temporal validity."""

    author_capture_flags: List[Dict[str, Any]] = field(default_factory=list)
    redundancy_flags: List[Dict[str, Any]] = field(default_factory=list)
    temporal_monopoly_flags: List[Dict[str, Any]] = field(default_factory=list)
    facet_diagnostics: Dict[int, Dict[str, Any]] = field(default_factory=dict)
    pillar_diagnostics: Dict[int, Dict[str, Any]] = field(default_factory=dict)
    exemplars: Dict[int, List[Dict[str, Any]]] = field(default_factory=dict)


class DiagnosticReflectionEngine:
    """Executes systematic critique audits on discovered clusters to detect distortions."""

    def __init__(self, config: Optional[PipelineConfig] = None):
        self.config = config or PipelineConfig()

    def audit(
        self,
        df: pd.DataFrame,
        discovery: DiscoveryResult,
        taxonomy: TwoTierTaxonomy,
    ) -> ReflectionAuditReport:
        """Run author capture, redundancy, and temporal dispersion audits."""
        report = ReflectionAuditReport()
        assignments = np.array(discovery.doc_assignments)
        embeddings = discovery.embeddings

        # Compute baseline decadal distribution for relative enrichment calculation
        corpus_decade_dist = df["decade"].value_counts(normalize=True).to_dict() if "decade" in df.columns else {}

        # 1. Audit Tier 2 Granular Facets
        for t_id in discovery.topic_ids:
            mask = assignments == t_id
            cluster_df = df[mask]
            n_poems = len(cluster_df)

            if n_poems == 0:
                continue

            # Author analysis
            author_counts = cluster_df["poet"].value_counts(normalize=True)
            top_author = author_counts.index[0]
            top_author_share = float(author_counts.iloc[0])
            hhi = float(np.sum(author_counts.values ** 2))
            n_effective_authors = float(1.0 / hhi) if hhi > 0 else 1.0

            # Temporal analysis and relative enrichment R_{k,d} = Pr(d|k) / Pr(d)
            decades = cluster_df["decade"].value_counts(normalize=True) if "decade" in cluster_df.columns else pd.Series()
            top_decade = str(decades.index[0]) if not decades.empty else "N/A"
            top_decade_share = float(decades.iloc[0]) if not decades.empty else 0.0

            temporal_enrichments = {}
            for dec, share in decades.items():
                base_share = corpus_decade_dist.get(dec, 1e-4)
                temporal_enrichments[str(dec)] = float(share / base_share)

            max_enrichment_decade = max(temporal_enrichments, key=temporal_enrichments.get) if temporal_enrichments else "N/A"
            max_enrichment_val = temporal_enrichments.get(max_enrichment_decade, 1.0)

            diag = {
                "facet_id": t_id,
                "n_poems": n_poems,
                "top_author": top_author,
                "top_author_share": top_author_share,
                "hhi": hhi,
                "n_effective_authors": n_effective_authors,
                "top_decade": top_decade,
                "top_decade_share": top_decade_share,
                "max_enrichment_decade": max_enrichment_decade,
                "max_enrichment_val": max_enrichment_val,
                "keywords": discovery.top_keywords.get(t_id, [])[:6],
            }
            report.facet_diagnostics[t_id] = diag

            # Flag author capture using strict specification: share > 0.35 AND N_eff < 2.0 AND N_poems >= 10
            if (top_author_share > self.config.author_capture_threshold and n_effective_authors < self.config.min_effective_authors and n_poems >= 10):
                report.author_capture_flags.append({
                    "level": "facet",
                    "id": t_id,
                    "poet": top_author,
                    "share": top_author_share,
                    "n_effective_authors": n_effective_authors,
                    "n_poems": n_poems,
                    "keywords": discovery.top_keywords.get(t_id, [])[:5],
                })

            # Flag temporal monopoly or significant enrichment R_{k,d}
            if (top_decade_share > self.config.temporal_monopoly_threshold or max_enrichment_val > self.config.temporal_enrichment_threshold) and n_poems >= 5:
                flagged_decade = max_enrichment_decade if max_enrichment_val > self.config.temporal_enrichment_threshold else top_decade
                flagged_share = float(decades.get(flagged_decade, 0.0))
                flagged_enrichment = float(temporal_enrichments.get(flagged_decade, 1.0))
                report.temporal_monopoly_flags.append({
                    "level": "facet",
                    "id": t_id,
                    "decade": flagged_decade,
                    "share": flagged_share,
                    "relative_enrichment": flagged_enrichment,
                    "n_poems": n_poems,
                })

            # Extract top 3 exemplar poems (nearest to centroid)
            if t_id in discovery.centroids:
                centroid = discovery.centroids[t_id].reshape(1, -1)
                cluster_embs = embeddings[mask]
                sims = cosine_similarity(cluster_embs, centroid).flatten()
                top_indices = np.argsort(sims)[::-1][:3]

                exemplar_list = []
                for idx in top_indices:
                    row = cluster_df.iloc[idx]
                    exemplar_list.append({
                        "canonical_poem_id": row.get("canonical_poem_id", ""),
                        "poet": row.get("poet", ""),
                        "poem_title": row.get("poem_title", ""),
                        "decade": row.get("decade", ""),
                        "similarity": float(sims[idx]),
                    })
                report.exemplars[t_id] = exemplar_list

        # 2. Semantic Redundancy Audit across Facets
        topic_ids = discovery.topic_ids
        if len(topic_ids) > 1:
            centroids = np.vstack([discovery.centroids[t] for t in topic_ids])
            sim_matrix = cosine_similarity(centroids)
            np.fill_diagonal(sim_matrix, 0.0)

            for i in range(len(topic_ids)):
                for j in range(i + 1, len(topic_ids)):
                    sim = float(sim_matrix[i, j])
                    if sim > self.config.redundancy_cosine_threshold:
                        report.redundancy_flags.append({
                            "facet_a": topic_ids[i],
                            "facet_b": topic_ids[j],
                            "cosine_similarity": sim,
                            "keywords_a": discovery.top_keywords.get(topic_ids[i], [])[:4],
                            "keywords_b": discovery.top_keywords.get(topic_ids[j], [])[:4],
                        })

        # 3. Audit Tier 1 Macro Pillars
        for p_id, pillar in taxonomy.macro_pillars.items():
            pillar_facets = pillar.facet_ids
            mask = np.isin(assignments, pillar_facets)
            pillar_df = df[mask]
            n_poems = len(pillar_df)

            if n_poems == 0:
                continue

            author_counts = pillar_df["poet"].value_counts(normalize=True)
            top_author = author_counts.index[0]
            top_author_share = float(author_counts.iloc[0])
            hhi = float(np.sum(author_counts.values ** 2))
            n_effective_authors = float(1.0 / hhi) if hhi > 0 else 1.0

            decades = pillar_df["decade"].value_counts(normalize=True) if "decade" in pillar_df.columns else pd.Series()
            top_decade = str(decades.index[0]) if not decades.empty else "N/A"
            top_decade_share = float(decades.iloc[0]) if not decades.empty else 0.0

            temporal_enrichments = {}
            for dec, share in decades.items():
                base_share = corpus_decade_dist.get(dec, 1e-4)
                temporal_enrichments[str(dec)] = float(share / base_share)

            max_enrichment_decade = max(temporal_enrichments, key=temporal_enrichments.get) if temporal_enrichments else "N/A"
            max_enrichment_val = temporal_enrichments.get(max_enrichment_decade, 1.0)

            report.pillar_diagnostics[p_id] = {
                "pillar_id": p_id,
                "n_facets": len(pillar_facets),
                "n_poems": n_poems,
                "top_author": top_author,
                "top_author_share": top_author_share,
                "hhi": hhi,
                "n_effective_authors": n_effective_authors,
                "top_decade": top_decade,
                "top_decade_share": top_decade_share,
                "max_enrichment_decade": max_enrichment_decade,
                "max_enrichment_val": max_enrichment_val,
                "cohesion_score": pillar.cohesion_score,
                "nearest_competing_pillar_id": pillar.nearest_competing_pillar_id,
                "nearest_competing_distance": pillar.nearest_competing_distance,
                "top_keywords": pillar.top_keywords[:6],
            }

            if (top_author_share > self.config.author_capture_threshold and n_effective_authors < self.config.min_effective_authors) and n_poems >= 10:
                report.author_capture_flags.append({
                    "level": "macro_pillar",
                    "id": p_id,
                    "poet": top_author,
                    "share": top_author_share,
                    "n_effective_authors": n_effective_authors,
                    "n_poems": n_poems,
                    "keywords": pillar.top_keywords[:5],
                })

        return report
