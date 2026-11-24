"""Phase 4: Clustering, Outlier Reduction & Post-Training Entropy Validation.

Fits UMAP + HDBSCAN on author-capped Jina-v3 embeddings, projects held-out chunks,
reduces noise (-1) chunks via embedding cosine similarity, recomputes clean
c-TF-IDF keywords on Track B lemmatized text, and executes Centered Average-Linkage
Agglomeration into Macro Pillars. Audits each facet using Post-Training Topic
Author Entropy H_norm(k).
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from bertopic import BERTopic
from bertopic.vectorizers import ClassTfidfTransformer
from hdbscan import HDBSCAN
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
from sklearn.metrics.pairwise import cosine_distances
from umap import UMAP

from src.author_audit import normalized_shannon_entropy
from src.preprocessing import build_clean_vectorizer

logger = logging.getLogger(__name__)


def fit_and_update_bertopic(
    df: pd.DataFrame,
    embeddings: np.ndarray,
    fit_mask: np.ndarray,
    track_b_col: str = "lemma_text",
    n_neighbors: int = 25,
    n_components: int = 5,
    min_dist: float = 0.0,
    min_cluster_size: int = 30,
    min_samples: Optional[int] = 2,
    cluster_selection_method: str = "leaf",
    outlier_threshold: float = 0.50,
    random_state: int = 42,
    verbose: bool = True,
) -> Tuple[BERTopic, pd.DataFrame]:
    """Fit UMAP + HDBSCAN on author-capped embeddings, project holdouts, and update c-TF-IDF.

    Args:
        df: DataFrame containing at least track_b_col.
        embeddings: Dense unit-normalized embeddings matrix (Track A) for all rows.
        fit_mask: Boolean mask indicating which rows are in the author-capped fit subset.
        track_b_col: Column name containing pre-lemmatized Track B strings.
        n_neighbors: UMAP n_neighbors.
        n_components: UMAP dimension reduction components.
        min_dist: UMAP min_dist.
        min_cluster_size: HDBSCAN min_cluster_size.
        min_samples: HDBSCAN min_samples.
        cluster_selection_method: 'eom' or 'leaf'.
        outlier_threshold: Embedding similarity threshold for outlier reduction.
        random_state: Random state for UMAP reproducibility.
        verbose: Print progress.

    Returns:
        (topic_model, df_with_facet_id)
    """
    work_df = df.copy()
    all_docs = work_df[track_b_col].fillna("").astype(str).tolist()

    umap_model = UMAP(
        n_neighbors=n_neighbors,
        n_components=n_components,
        min_dist=min_dist,
        metric="cosine",
        random_state=random_state,
    )
    hdbscan_model = HDBSCAN(
        min_cluster_size=min_cluster_size,
        min_samples=min_samples,
        metric="euclidean",
        cluster_selection_method=cluster_selection_method,
        prediction_data=True,
    )
    vectorizer_model = build_clean_vectorizer()
    logger.info(
        "Configured CleanCountVectorizer with %d explicit stopwords (max_df=%.2f, min_df=%d)...",
        len(vectorizer_model.stop_words) if vectorizer_model.stop_words else 0,
        vectorizer_model.max_df,
        vectorizer_model.min_df,
    )
    ctfidf_model = ClassTfidfTransformer(reduce_frequent_words=True, bm25_weighting=True)

    topic_model = BERTopic(
        umap_model=umap_model,
        hdbscan_model=hdbscan_model,
        vectorizer_model=vectorizer_model,
        ctfidf_model=ctfidf_model,
        calculate_probabilities=False,
        verbose=verbose,
    )

    # 1. Fit on author-capped subset
    fit_indices = np.where(fit_mask)[0]
    fit_docs = [all_docs[i] for i in fit_indices]
    fit_embs = embeddings[fit_mask]

    logger.info("Fitting BERTopic on author-capped subset (%d chunks)...", len(fit_docs))
    fit_topics, _ = topic_model.fit_transform(fit_docs, embeddings=fit_embs)

    # 2. Project held-out chunks into learned space
    all_topics = np.full(len(df), -1, dtype=int)
    all_topics[fit_mask] = fit_topics

    holdout_indices = np.where(~fit_mask)[0]
    if len(holdout_indices) > 0:
        logger.info("Projecting %d held-out chunks via .transform()...", len(holdout_indices))
        holdout_docs = [all_docs[i] for i in holdout_indices]
        holdout_embs = embeddings[~fit_mask]
        holdout_topics, _ = topic_model.transform(holdout_docs, embeddings=holdout_embs)
        all_topics[~fit_mask] = holdout_topics

    raw_outliers = int((all_topics == -1).sum())
    logger.info("Raw cluster assignments: %d outliers (%.1f%%)", raw_outliers, 100 * raw_outliers / len(df))

    # 3. Reassign noise (-1) chunks via embedding cosine similarity
    if raw_outliers > 0:
        logger.info("Reducing outliers with embeddings cosine similarity (threshold=%.2f)...", outlier_threshold)
        all_topics = topic_model.reduce_outliers(
            all_docs,
            all_topics.tolist(),
            strategy="embeddings",
            embeddings=embeddings,
            threshold=outlier_threshold,
        )
        all_topics = np.asarray(all_topics, dtype=int)
        final_outliers = int((all_topics == -1).sum())
        logger.info("Outliers reduced: %d -> %d (%.1f%%)", raw_outliers, final_outliers, 100 * final_outliers / len(df))

    # 4. Recompute c-TF-IDF representations across 100% of corpus using Track B
    logger.info("Updating topic representations across full corpus with Track B lemmatized text...")
    topic_model.update_topics(
        all_docs,
        topics=all_topics.tolist(),
        vectorizer_model=vectorizer_model,
        ctfidf_model=ctfidf_model,
    )

    work_df["facet_id"] = all_topics
    return topic_model, work_df


def compute_topic_author_entropy(
    df: pd.DataFrame,
    topic_col: str = "facet_id",
    author_col: str = "author",
    top_n: int = 50,
    entropy_threshold: float = 0.40,
    share_threshold: float = 0.50,
) -> pd.DataFrame:
    """Post-training validation: flag facets hijacked by a single author or book."""
    total_authors = df[author_col].nunique()
    max_possible_authors = min(top_n, total_authors)
    records = []

    for topic_id, group in df.groupby(topic_col):
        if int(topic_id) == -1:
            continue
        sample = group.head(top_n) if len(group) >= top_n else group
        author_counts = sample[author_col].value_counts()
        h_topic = normalized_shannon_entropy(author_counts.values, max_possible_authors)
        top_author = author_counts.index[0]
        top_share = float(author_counts.iloc[0] / len(sample))

        is_flagged = bool((h_topic < entropy_threshold) or (top_share > share_threshold))

        records.append({
            "facet_id": int(topic_id),
            "n_chunks": len(group),
            "unique_authors_in_sample": len(author_counts),
            "H_norm_topic": round(h_topic, 4),
            "top_author": str(top_author),
            "top_author_share": round(top_share, 4),
            "flag_author_topic": is_flagged,
        })

    audit_df = pd.DataFrame(records).sort_values("H_norm_topic", ascending=True).reset_index(drop=True)
    n_flagged = int(audit_df["flag_author_topic"].sum())
    logger.info("Topic Author Entropy Audit: %d / %d facets flagged as author-dominant.", n_flagged, len(audit_df))
    return audit_df


def compute_centered_macro_linkage(
    facet_ids: List[int],
    facet_topics: np.ndarray,
    embeddings: np.ndarray,
    target_macro_pillars: int = 13,
    distance_threshold: Optional[float] = None,
) -> Tuple[np.ndarray, Dict[int, int], np.ndarray]:
    """Perform Centered Average-Linkage Agglomeration on normalized facet centroids.

    Args:
        facet_ids: Sorted list of active facet IDs (excluding -1).
        facet_topics: Array of facet IDs per document/chunk.
        embeddings: Unit-norm embeddings matrix.
        target_macro_pillars: Number of macro pillars to cut if distance_threshold is None.
        distance_threshold: Optional distance threshold cut (e.g. 0.61).

    Returns:
        (linkage_matrix, facet_to_macro_map, centered_facet_centroids)
    """
    raw_centroids = []
    for fid in facet_ids:
        indices = np.where(facet_topics == fid)[0]
        if len(indices) > 0:
            c = np.mean(embeddings[indices], axis=0)
            norm = np.linalg.norm(c)
            raw_centroids.append(c / norm if norm > 0 else c)
        else:
            raw_centroids.append(np.zeros(embeddings.shape[1], dtype=np.float32))

    raw_matrix = np.vstack(raw_centroids)
    corpus_mean = np.mean(embeddings, axis=0, keepdims=True)

    centered = raw_matrix - corpus_mean
    norms = np.maximum(1e-9, np.linalg.norm(centered, axis=-1, keepdims=True))
    centered_normed = centered / norms

    dist_matrix = cosine_distances(centered_normed)
    np.fill_diagonal(dist_matrix, 0.0)

    condensed_dist = squareform(dist_matrix, checks=False)
    linkage_mat = linkage(condensed_dist, method="average")

    if distance_threshold is not None:
        clusters = fcluster(linkage_mat, t=distance_threshold, criterion="distance")
    else:
        clusters = fcluster(linkage_mat, t=target_macro_pillars, criterion="maxclust")

    # Map cluster numbers to zero-indexed macro IDs
    unique_clusters = sorted(list(set(clusters)))
    cluster_to_macro = {c: i for i, c in enumerate(unique_clusters)}

    facet_to_macro: Dict[int, int] = {}
    for fid, clust in zip(facet_ids, clusters):
        facet_to_macro[int(fid)] = int(cluster_to_macro[clust])

    logger.info(
        "Hierarchical Agglomeration: %d facets grouped into %d macro pillars.",
        len(facet_ids),
        len(unique_clusters),
    )
    return linkage_mat, facet_to_macro, centered_normed
