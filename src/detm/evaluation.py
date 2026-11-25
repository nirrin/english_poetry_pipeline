"""Comprehensive Multi-Metric Evaluation for D-ETM.

Phase 5:
1. Dynamic Topic Coherence (C_v and NPMI) per time slice t and overall average.
2. Topic Diversity (TD) among top 25 words of all K topics (target >= 0.75).
3. Topic Author Entropy H_norm(k) on top N=50 poems per topic to flag author hijack.
4. Multi-seed stability comparison across independent initializations.
"""

from __future__ import annotations

import logging
from collections import Counter
from typing import Dict, List, Optional, Sequence, Tuple, Union

import numpy as np
import pandas as pd
from gensim.corpora.dictionary import Dictionary
from gensim.models.coherencemodel import CoherenceModel

from src.author_audit import normalized_shannon_entropy

logger = logging.getLogger(__name__)


def compute_topic_diversity(
    topic_words_list: List[List[str]],
    top_n: int = 25,
) -> float:
    """Compute Topic Diversity (TD) across all K topics.

    TD is the fraction of unique words among the top N words of all topics:
    TD = |unique(top_N_words)| / (K * top_N).
    Target: TD >= 0.75 (indicates clean, non-redundant thematic coverage).
    """
    all_top_words: List[str] = []
    k = len(topic_words_list)
    if k == 0:
        return 0.0

    for words in topic_words_list:
        all_top_words.extend(words[:top_n])

    unique_words = set(all_top_words)
    total_words = len(all_top_words)
    if total_words == 0:
        return 0.0

    td = float(len(unique_words) / total_words)
    return td


def compute_dynamic_topic_coherence(
    beta: np.ndarray,
    vocab: List[str],
    reference_texts: List[List[str]],
    top_n: int = 10,
    coherence_measure: str = "c_v",
    time_slices: Optional[List[str]] = None,
) -> Tuple[float, List[float], Dict[int, List[List[str]]]]:
    """Compute Dynamic Topic Coherence (C_v or NPMI) per time slice and overall average.

    Args:
        beta: Topic-word distribution tensor of shape (T, K, V).
        vocab: Vocabulary list of length V.
        reference_texts: List of tokenized documents for co-occurrence statistics.
        top_n: Number of top words per topic to evaluate (default: 10).
        coherence_measure: "c_v" or "c_npmi".
        time_slices: Optional list of decade labels of length T.

    Returns:
        mean_coherence: Average coherence score across all K topics and T time slices.
        slice_coherences: List of average coherence per time slice.
        top_words_per_slice: Dictionary mapping time_idx -> list of top word lists for each topic.
    """
    t_slices, k_topics, v_size = beta.shape
    dictionary = Dictionary(reference_texts)

    slice_coherences: List[float] = []
    top_words_per_slice: Dict[int, List[List[str]]] = {}

    for t in range(t_slices):
        topics_t: List[List[str]] = []
        for k in range(k_topics):
            top_indices = np.argsort(beta[t, k])[::-1][:top_n]
            words = [vocab[idx] for idx in top_indices]
            topics_t.append(words)

        top_words_per_slice[t] = topics_t

        try:
            cm = CoherenceModel(
                topics=topics_t,
                texts=reference_texts,
                dictionary=dictionary,
                coherence=coherence_measure,
                processes=1,
            )
            score = float(cm.get_coherence())
        except Exception as e:
            logger.warning("Coherence computation failed for slice %d (%s): %s", t, coherence_measure, e)
            score = 0.0

        slice_coherences.append(score)
        label = time_slices[t] if time_slices and t < len(time_slices) else f"Slice {t}"
        logger.info("Dynamic Coherence [%s] %s: %.4f", coherence_measure, label, score)

    mean_coherence = float(np.mean(slice_coherences)) if slice_coherences else 0.0
    logger.info(
        "Mean Dynamic Coherence (%s) across %d slices & %d topics: %.4f",
        coherence_measure,
        t_slices,
        k_topics,
        mean_coherence,
    )
    return mean_coherence, slice_coherences, top_words_per_slice


def compute_post_training_topic_author_entropy(
    poem_df: pd.DataFrame,
    theta: np.ndarray,
    top_n: int = 50,
    author_col: str = "author",
    id_col: str = "poem_id",
    entropy_threshold: float = 0.40,
    dominance_threshold: float = 0.50,
) -> pd.DataFrame:
    """Evaluate topic author entropy H_norm(k) on top N poems per topic.

    Formula:
    H_norm(k) = - (1 / log(min(N, A_total))) * sum_a p_{k,a} log(p_{k,a})

    Flags any topic where H_norm(k) < 0.40 or single author share > 50%
    as an Author-Topic rather than a cross-corpus theme.
    """
    k_topics = theta.shape[1]

    # If chunk-level DataFrame is passed, re-aggregate to poem-level theta
    work_df = poem_df.copy().reset_index(drop=True)
    if id_col in work_df.columns and work_df[id_col].nunique() < len(work_df):
        from src.chunking import reaggregate_chunks_to_poems

        topic_cols = [f"t_{k}" for k in range(k_topics)]
        for k in range(k_topics):
            work_df[topic_cols[k]] = theta[:, k]

        poem_meta = work_df.groupby(id_col).first()[[author_col]].reset_index()
        wc_col = "word_count" if "word_count" in work_df.columns else "word_count"
        if wc_col not in work_df.columns:
            work_df[wc_col] = 100

        reagg = reaggregate_chunks_to_poems(
            work_df, topic_cols=topic_cols, id_col=id_col, word_count_col=wc_col
        )
        merged = pd.merge(poem_meta, reagg, on=id_col, how="inner")
        eval_df = merged
        eval_theta = merged[topic_cols].to_numpy()
    else:
        eval_df = work_df
        eval_theta = theta

    total_authors = eval_df[author_col].nunique()
    records = []

    for k in range(k_topics):
        topic_scores = eval_theta[:, k]
        # Top N poems for topic k
        top_indices = np.argsort(topic_scores)[::-1][:top_n]
        top_authors = eval_df.iloc[top_indices][author_col].tolist()

        counts = Counter(top_authors)
        top_author, max_count = counts.most_common(1)[0]
        max_share = max_count / float(len(top_authors))

        # Normalized entropy
        k_cats = min(len(top_authors), total_authors)
        h_norm = normalized_shannon_entropy(list(counts.values()), max_categories=k_cats)

        is_author_topic = bool((h_norm < entropy_threshold) or (max_share > dominance_threshold))

        records.append({
            "topic_id": k,
            "H_norm": round(h_norm, 4),
            "top_author": str(top_author),
            "top_author_share": round(max_share, 4),
            "is_author_topic": is_author_topic,
            "top_author_counts": dict(counts.most_common(3)),
        })

    audit_df = pd.DataFrame(records)
    n_flagged = audit_df["is_author_topic"].sum()
    logger.info(
        "Post-training topic author audit: %d / %d topics flagged as Author-Topics (H_norm < %.2f or share > %.0f%%).",
        n_flagged,
        k_topics,
        entropy_threshold,
        dominance_threshold * 100,
    )
    return audit_df


def run_full_detm_evaluation(
    beta: np.ndarray,
    theta: np.ndarray,
    vocab: List[str],
    reference_texts: List[List[str]],
    poem_df: pd.DataFrame,
    time_slices: Optional[List[str]] = None,
    top_n_coherence: int = 10,
    top_n_diversity: int = 25,
    author_top_n: int = 50,
) -> Dict[str, Any]:
    """Execute complete 4-metric evaluation pipeline for a fitted D-ETM model."""
    logger.info("=== Running Full D-ETM Evaluation ===")

    # 1. Dynamic Topic Coherence (C_v and NPMI)
    mean_cv, slice_cv, top_words_per_slice = compute_dynamic_topic_coherence(
        beta=beta,
        vocab=vocab,
        reference_texts=reference_texts,
        top_n=top_n_coherence,
        coherence_measure="c_v",
        time_slices=time_slices,
    )
    mean_npmi, slice_npmi, _ = compute_dynamic_topic_coherence(
        beta=beta,
        vocab=vocab,
        reference_texts=reference_texts,
        top_n=top_n_coherence,
        coherence_measure="c_npmi",
        time_slices=time_slices,
    )

    # 2. Topic Diversity (computed on static / overall vocabulary representation)
    # Average beta across time slices to get corpus-wide top words for diversity
    mean_beta = np.mean(beta, axis=0)  # (K, V)
    corpus_top_words: List[List[str]] = []
    for k in range(mean_beta.shape[0]):
        top_idx = np.argsort(mean_beta[k])[::-1][:top_n_diversity]
        corpus_top_words.append([vocab[i] for i in top_idx])

    td_score = compute_topic_diversity(corpus_top_words, top_n=top_n_diversity)
    logger.info("Topic Diversity (TD@%d): %.4f (Target >= 0.75)", top_n_diversity, td_score)

    # 3. Post-Training Topic Author Entropy
    author_audit_df = compute_post_training_topic_author_entropy(
        poem_df=poem_df,
        theta=theta,
        top_n=author_top_n,
    )

    metrics = {
        "mean_dynamic_cv": round(mean_cv, 4),
        "mean_dynamic_npmi": round(mean_npmi, 4),
        "topic_diversity": round(td_score, 4),
        "slice_cv": [round(s, 4) for s in slice_cv],
        "slice_npmi": [round(s, 4) for s in slice_npmi],
        "flagged_author_topics_count": int(author_audit_df["is_author_topic"].sum()),
        "mean_topic_author_entropy": round(float(author_audit_df["H_norm"].mean()), 4),
    }

    return {
        "metrics": metrics,
        "author_audit": author_audit_df,
        "top_words_per_slice": top_words_per_slice,
    }
