"""Utilities for extracting HDBSCAN soft memberships aligned to BERTopic topics."""

from __future__ import annotations

from typing import Sequence

import hdbscan
import numpy as np


def membership_vectors_by_topic(
    clusterer,
    raw_topic_labels: Sequence[int],
    final_topic_labels: Sequence[int],
    final_topic_ids: Sequence[int],
) -> tuple[np.ndarray, list[int]]:
    """Return HDBSCAN membership scores aggregated to final BERTopic topic IDs.

    HDBSCAN's membership vector columns follow selected condensed-tree cluster
    IDs, while BERTopic may merge/relabel those clusters. We map each selected
    HDBSCAN label to the final BERTopic topic most represented by its fitted
    members, then sum scores when multiple HDBSCAN clusters were merged.
    """
    raw_labels = np.asarray(raw_topic_labels, dtype=int)
    final_labels = np.asarray(final_topic_labels, dtype=int)
    if raw_labels.shape != final_labels.shape:
        raise ValueError("Raw HDBSCAN labels and final topic labels must be row-aligned")

    fitted_scores = np.asarray(hdbscan.all_points_membership_vectors(clusterer), dtype=np.float32)
    selected_cluster_ids = sorted(clusterer.condensed_tree_._select_clusters())
    if fitted_scores.ndim == 1:
        if fitted_scores.shape[0] == len(raw_labels) and not selected_cluster_ids:
            fitted_scores = np.zeros((len(raw_labels), 0), dtype=np.float32)
        elif len(raw_labels) == 1 and fitted_scores.shape[0] == len(selected_cluster_ids):
            fitted_scores = fitted_scores.reshape(1, -1)
        else:
            raise ValueError(f"Unexpected HDBSCAN membership vector shape: {fitted_scores.shape}")
    if fitted_scores.shape != (len(raw_labels), len(selected_cluster_ids)):
        raise ValueError(
            "HDBSCAN membership matrix does not align with fitted rows and selected clusters: "
            f"{fitted_scores.shape} vs ({len(raw_labels)}, {len(selected_cluster_ids)})"
        )

    prediction_map = clusterer.prediction_data_.cluster_map
    hdbscan_labels = [int(prediction_map[cluster_id]) for cluster_id in selected_cluster_ids]
    return map_membership_vectors_to_topics(
        fitted_scores, hdbscan_labels, raw_labels, final_labels, final_topic_ids
    )


def map_membership_vectors_to_topics(
    scores: np.ndarray,
    hdbscan_column_labels: Sequence[int],
    training_hdbscan_labels: Sequence[int],
    training_topic_labels: Sequence[int],
    final_topic_ids: Sequence[int],
) -> tuple[np.ndarray, list[int]]:
    """Map HDBSCAN score columns through fitted BERTopic topic merges."""
    scores = np.asarray(scores, dtype=np.float32)
    hdbscan_column_labels = [int(label) for label in hdbscan_column_labels]
    raw_labels = np.asarray(training_hdbscan_labels, dtype=int)
    final_labels = np.asarray(training_topic_labels, dtype=int)
    if raw_labels.shape != final_labels.shape:
        raise ValueError("Training HDBSCAN and final topic labels must be row-aligned")
    if scores.ndim != 2 or scores.shape[1] != len(hdbscan_column_labels):
        raise ValueError("Membership score columns must align with HDBSCAN cluster labels")

    topic_ids = [int(topic_id) for topic_id in final_topic_ids]
    topic_column = {topic_id: column for column, topic_id in enumerate(topic_ids)}
    result = np.zeros((scores.shape[0], len(topic_ids)), dtype=np.float32)

    for score_column, hdbscan_label in enumerate(hdbscan_column_labels):
        member_topics = final_labels[raw_labels == hdbscan_label]
        member_topics = member_topics[member_topics >= 0]
        if member_topics.size == 0:
            continue
        topic_values, topic_counts = np.unique(member_topics, return_counts=True)
        final_topic_id = int(topic_values[np.argmax(topic_counts)])
        target_column = topic_column.get(final_topic_id)
        if target_column is not None:
            result[:, target_column] += scores[:, score_column]

    return result, topic_ids


def membership_vectors_for_new_items(clusterer, reduced_embeddings: np.ndarray) -> tuple[np.ndarray, list[int]]:
    """Return soft scores for unseen points in the fitted HDBSCAN input space.

    ``reduced_embeddings`` must already be transformed into the same space that
    was passed to ``clusterer.fit`` (for this project, the fitted UMAP space).
    The returned column IDs are the original HDBSCAN hard-label IDs.
    """
    if getattr(clusterer, "prediction_data_", None) is None:
        clusterer.generate_prediction_data()
    scores = np.asarray(hdbscan.membership_vector(clusterer, reduced_embeddings), dtype=np.float32)
    selected_cluster_ids = sorted(clusterer.condensed_tree_._select_clusters())
    labels = [int(clusterer.prediction_data_.cluster_map[cluster_id]) for cluster_id in selected_cluster_ids]
    if scores.ndim == 1:
        if scores.shape[0] == len(selected_cluster_ids):
            scores = scores.reshape(1, -1)
        elif not selected_cluster_ids:
            scores = np.zeros((len(reduced_embeddings), 0), dtype=np.float32)
    if scores.ndim != 2 or scores.shape[1] != len(labels):
        raise ValueError(f"Unexpected new-item HDBSCAN membership shape: {scores.shape}")
    return scores, labels


def aggregate_stanza_memberships(
    stanza_scores: np.ndarray,
    poem_ids: Sequence[str],
    stanza_lengths: Sequence[float],
    method: str = "weighted_mean",
) -> tuple[list[str], np.ndarray]:
    """Aggregate stanza membership rows into poem scores by token length, mean, or max."""
    scores = np.asarray(stanza_scores, dtype=np.float32)
    ids = np.asarray(poem_ids, dtype=str)
    lengths = np.maximum(np.asarray(stanza_lengths, dtype=np.float64), 1.0)
    if scores.ndim != 2 or len(ids) != scores.shape[0] or len(lengths) != scores.shape[0]:
        raise ValueError("Stanza scores, poem IDs, and stanza lengths must align by row")
    if method not in {"weighted_mean", "mean", "max"}:
        raise ValueError(f"Unsupported stanza aggregation method: {method}")

    grouped: dict[str, list[int]] = {}
    for index, poem_id in enumerate(ids):
        grouped.setdefault(str(poem_id), []).append(index)

    ordered_ids = list(grouped)
    poem_scores = np.zeros((len(ordered_ids), scores.shape[1]), dtype=np.float32)
    for row, poem_id in enumerate(ordered_ids):
        indices = grouped[poem_id]
        matrix = scores[indices]
        if method == "max":
            poem_scores[row] = matrix.max(axis=0)
        elif method == "mean":
            poem_scores[row] = matrix.mean(axis=0)
        else:
            weights = lengths[indices]
            poem_scores[row] = np.average(matrix, axis=0, weights=weights)
    return ordered_ids, poem_scores
