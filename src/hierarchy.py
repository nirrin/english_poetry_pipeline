"""Mathematical Hierarchical Agglomeration Engine (Tier 1 Macro Pillars)."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.metrics.pairwise import cosine_distances

from src.config import PipelineConfig
from src.discovery import DiscoveryResult


@dataclass
class MacroPillar:
    """Container for a high-level epoch-spanning thematic pillar with cohesion metrics."""

    pillar_id: int
    facet_ids: List[int]
    top_keywords: List[str]
    centroid: np.ndarray
    title: str = ""
    description: str = ""
    cluster_type: str = "literary_theme"  # literary_theme, subject_matter, poetic_form, stylistic_convention, author_specific, editorial_artifact
    title_rationale: str = ""
    evidence_dossier: Dict[str, Any] = field(default_factory=dict)
    poem_count: int = 0
    cohesion_score: float = 1.0  # intra-pillar mean cosine similarity
    nearest_competing_pillar_id: int = -1
    nearest_competing_distance: float = 1.0


@dataclass
class TwoTierTaxonomy:
    """Container for the complete two-tier hierarchical taxonomy."""

    macro_pillars: Dict[int, MacroPillar]
    facet_to_macro: Dict[int, int]
    facet_titles: Dict[int, str] = field(default_factory=dict)
    facet_synthesis_source: Dict[int, str] = field(default_factory=dict)
    pillar_synthesis_source: Dict[int, str] = field(default_factory=dict)
    linkage_matrix: Optional[np.ndarray] = None
    pairwise_distances: Optional[np.ndarray] = None


class HierarchicalTopicAgglomerator:
    """Builds Tier 1 Macro Pillars from Tier 2 Granular Facets without prior assumptions."""

    def __init__(self, config: Optional[PipelineConfig] = None):
        self.config = config or PipelineConfig()

    def build_hierarchy(
        self,
        discovery: DiscoveryResult,
        target_macro_pillars: Optional[int] = None,
    ) -> TwoTierTaxonomy:
        """Group granular facet centroids into macro pillars using mathematical agglomeration."""
        topic_ids = discovery.topic_ids
        n_facets = len(topic_ids)

        target_pillars = target_macro_pillars or self.config.target_nr_macro_pillars
        target_pillars = max(1, min(target_pillars, n_facets))

        # Handle trivial case (1 or 2 facets)
        if n_facets <= target_pillars:
            macro_pillars = {}
            facet_to_macro = {}
            for idx, t_id in enumerate(topic_ids):
                pillar = MacroPillar(
                    pillar_id=idx,
                    facet_ids=[t_id],
                    top_keywords=discovery.top_keywords.get(t_id, []),
                    centroid=discovery.centroids[t_id],
                    poem_count=discovery.topic_sizes.get(t_id, 0),
                )
                macro_pillars[idx] = pillar
                facet_to_macro[t_id] = idx

            return TwoTierTaxonomy(
                macro_pillars=macro_pillars,
                facet_to_macro=facet_to_macro,
            )

        # 1. Build matrix of facet centroids
        centroid_matrix = np.vstack([discovery.centroids[t_id] for t_id in topic_ids])

        # 2. Compute pairwise cosine distances
        dist_matrix = cosine_distances(centroid_matrix)
        np.fill_diagonal(dist_matrix, 0.0)

        # 3. Compute hierarchical linkage using average cosine linkage
        # Convert squareform to condensed distance vector
        from scipy.spatial.distance import squareform

        condensed_dist = squareform(dist_matrix, checks=False)
        linkage_mat = linkage(condensed_dist, method="average")

        # 4. Form flat clusters (Macro Pillars)
        cluster_assignments = fcluster(
            linkage_mat,
            t=target_pillars,
            criterion="maxclust",
        )

        # Map back to 0-indexed pillar IDs
        unique_clusters = sorted(list(set(cluster_assignments)))
        cluster_to_pillar_id = {c: idx for idx, c in enumerate(unique_clusters)}

        macro_pillars: Dict[int, MacroPillar] = {}
        facet_to_macro: Dict[int, int] = {}

        for pillar_idx in range(len(unique_clusters)):
            macro_pillars[pillar_idx] = MacroPillar(
                pillar_id=pillar_idx,
                facet_ids=[],
                top_keywords=[],
                centroid=np.zeros(centroid_matrix.shape[1], dtype=np.float32),
                poem_count=0,
            )

        for facet_idx, t_id in enumerate(topic_ids):
            c_label = cluster_assignments[facet_idx]
            p_id = cluster_to_pillar_id[c_label]
            macro_pillars[p_id].facet_ids.append(t_id)
            macro_pillars[p_id].poem_count += discovery.topic_sizes.get(t_id, 0)
            facet_to_macro[t_id] = p_id

        # Aggregate centroids and keywords for each pillar
        for p_id, pillar in macro_pillars.items():
            if pillar.facet_ids:
                p_centroids = [discovery.centroids[fid] for fid in pillar.facet_ids]
                mean_c = np.mean(p_centroids, axis=0)
                norm = np.linalg.norm(mean_c)
                pillar.centroid = mean_c / (norm + 1e-9)

                # Combine keywords from facets, preserving order & uniqueness
                combined_kw = []
                for fid in pillar.facet_ids:
                    for w in discovery.top_keywords.get(fid, []):
                        if w not in combined_kw:
                            combined_kw.append(w)
                pillar.top_keywords = combined_kw[:15]

        # 5. Compute intra-pillar cohesion and nearest competing pillar distance
        from sklearn.metrics.pairwise import cosine_similarity
        p_ids = list(macro_pillars.keys())
        if len(p_ids) > 1:
            p_centroids = np.vstack([macro_pillars[p].centroid for p in p_ids])
            p_dist_matrix = cosine_distances(p_centroids)
            np.fill_diagonal(p_dist_matrix, np.inf)

            for idx, p_id in enumerate(p_ids):
                nearest_idx = int(np.argmin(p_dist_matrix[idx]))
                macro_pillars[p_id].nearest_competing_pillar_id = p_ids[nearest_idx]
                macro_pillars[p_id].nearest_competing_distance = float(p_dist_matrix[idx, nearest_idx])

                f_ids = macro_pillars[p_id].facet_ids
                if len(f_ids) > 1:
                    f_centroids = np.vstack([discovery.centroids[fid] for fid in f_ids])
                    f_sims = cosine_similarity(f_centroids)
                    triu_indices = np.triu_indices(len(f_ids), k=1)
                    macro_pillars[p_id].cohesion_score = float(np.mean(f_sims[triu_indices]))
                else:
                    macro_pillars[p_id].cohesion_score = float('nan')

        return TwoTierTaxonomy(
            macro_pillars=macro_pillars,
            facet_to_macro=facet_to_macro,
            linkage_matrix=linkage_mat,
            pairwise_distances=dist_matrix,
        )
