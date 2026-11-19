#!/usr/bin/env python3
"""Execute BERTopic workflow for historical literary analysis on parsed_poems.parquet.

Implements the complete workflow outlined in bertopic_workflow_for_literary_analysis.md:
  1. Corpus loading and environment verification
  2. Dense semantic embeddings (all-MiniLM-L6-v2) + UMAP + HDBSCAN + c-TF-IDF fitting
  3. Quantitative evaluation via Gensim C_v topic coherence
  4. Outlier reduction via embedding cosine similarity (threshold=0.50)
  5. Hierarchical topic analysis and redundant micro-topic merging
  6. Model serialization via safetensors and verified reloading
  7. Exporting document-level assignments and topic catalog
"""
from __future__ import annotations

import argparse
import json
import logging
import time
from pathlib import Path

import numpy as np
import pandas as pd
from bertopic import BERTopic
from bertopic.vectorizers import ClassTfidfTransformer
from gensim.corpora import Dictionary
from gensim.models.coherencemodel import CoherenceModel
from hdbscan import HDBSCAN
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction import text
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import torch
from umap import UMAP

from src.config import POETIC_STOPWORDS

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("poetry_discovery")


def compute_cv_coherence(
    topic_model: BERTopic,
    docs: list[str],
    topics: list[int],
    tokens: list[list[str]] | None = None,
    dictionary: Dictionary | None = None,
    corpus: list | None = None,
) -> tuple[float, list[list[str]], list[list[str]], Dictionary, list]:
    """Calculate C_v topic coherence using Gensim as specified in Step 3."""
    vectorizer = topic_model.vectorizer_model
    tokenizer = vectorizer.build_tokenizer()

    if tokens is None or dictionary is None or corpus is None:
        logger.info("Tokenizing corpus for Gensim C_v Coherence evaluation...")
        tokens = [tokenizer(doc.lower()) for doc in docs]
        dictionary = Dictionary(tokens)
        corpus = [dictionary.doc2bow(token) for token in tokens]

    # Extract top 10 words per active topic (ignoring -1 noise cluster)
    unique_topics = sorted([t for t in set(topics) if t != -1])
    topic_words = []
    valid_topic_ids = []
    for t_id in unique_topics:
        words_probs = topic_model.get_topic(t_id)
        if words_probs:
            words = [w for w, _ in words_probs[:10] if w and w in dictionary.token2id]
            if len(words) >= 3:
                topic_words.append(words)
                valid_topic_ids.append(t_id)

    if not topic_words:
        logger.warning("No valid topic words found for coherence computation.")
        return 0.0, [], tokens, dictionary, corpus

    logger.info("Fitting Gensim CoherenceModel (C_v) across %d topics...", len(topic_words))
    coherence_model = CoherenceModel(
        topics=topic_words,
        texts=tokens,
        corpus=corpus,
        dictionary=dictionary,
        coherence="c_v",
        processes=4,
    )
    cv_score = float(coherence_model.get_coherence())
    return cv_score, topic_words, tokens, dictionary, corpus


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parquet", type=Path, default=Path("data/corpus/parsed_poems.parquet"))
    parser.add_argument("--cache-dir", type=Path, default=Path("data/cache"))
    parser.add_argument("--models-dir", type=Path, default=Path("models/poetry_bertopic_safetensors"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/topics"))
    parser.add_argument("--metrics-json", type=Path, default=Path("outputs/topic_discovery/metrics.json"))
    parser.add_argument("--device", type=str, default="cuda" if torch.cuda.is_available() else "cpu")
    parser.add_argument("--random-state", type=int, default=42)
    parser.add_argument("--n-neighbors", type=int, default=25)
    parser.add_argument("--n-components", type=int, default=5)
    parser.add_argument("--min-dist", type=float, default=0.0)
    parser.add_argument("--min-cluster-size", type=int, default=30)
    parser.add_argument("--min-samples", type=int, default=2)
    parser.add_argument("--cluster-selection-method", type=str, default="leaf")
    parser.add_argument("--outlier-threshold", type=float, default=0.50)
    parser.add_argument("--merge-threshold", type=float, default=0.70)
    args = parser.parse_args()

    args.cache_dir.mkdir(parents=True, exist_ok=True)
    args.models_dir.mkdir(parents=True, exist_ok=True)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.metrics_json.parent.mkdir(parents=True, exist_ok=True)

    # 1. Load corpus
    logger.info("Loading corpus from %s ...", args.parquet)
    df = pd.read_parquet(args.parquet)
    logger.info("Loaded %d poems across %d authors.", len(df), df["author"].nunique())

    docs = df["poem_text"].tolist()

    # 2. Embedding generation or loading
    embeddings_path = args.cache_dir / "parsed_poems_embeddings.npy"
    embedding_model_name = "all-MiniLM-L6-v2"
    logger.info("Initializing SentenceTransformer('%s') on %s ...", embedding_model_name, args.device)
    embedding_model = SentenceTransformer(embedding_model_name, device=args.device)
    embedding_model.max_seq_length = 512

    if embeddings_path.exists():
        logger.info("Found cached embeddings at %s. Loading...", embeddings_path)
        embeddings = np.load(embeddings_path)
        logger.info("Loaded embeddings with shape: %s", embeddings.shape)
    else:
        logger.info("Encoding %d poems using %s (batch_size=64)...", len(docs), args.device)
        t0 = time.time()
        embeddings = embedding_model.encode(
            docs,
            batch_size=64,
            show_progress_bar=True,
            normalize_embeddings=True,
        )
        np.save(embeddings_path, embeddings)
        logger.info("Computed and cached embeddings in %.2f seconds to %s", time.time() - t0, embeddings_path)

    # 3. Configure UMAP and HDBSCAN
    logger.info(
        "Configuring UMAP (n_neighbors=%d, n_components=%d, min_dist=%.2f, metric='cosine', random_state=%d)...",
        args.n_neighbors, args.n_components, args.min_dist, args.random_state
    )
    umap_model = UMAP(
        n_neighbors=args.n_neighbors,
        n_components=args.n_components,
        min_dist=args.min_dist,
        metric="cosine",
        random_state=args.random_state,
    )

    logger.info(
        "Configuring HDBSCAN (min_cluster_size=%d, min_samples=%d, cluster_selection_method='%s')...",
        args.min_cluster_size, args.min_samples, args.cluster_selection_method
    )
    hdbscan_model = HDBSCAN(
        min_cluster_size=args.min_cluster_size,
        min_samples=args.min_samples,
        metric="euclidean",
        cluster_selection_method=args.cluster_selection_method,
        prediction_data=True,
    )

    # Build enriched domain stop words
    combined_stopwords = sorted(list(text.ENGLISH_STOP_WORDS.union(POETIC_STOPWORDS)))
    vectorizer_model = CountVectorizer(
        stop_words=combined_stopwords,
        token_pattern=r"(?u)\b[a-zA-Z]{3,}\b",
        ngram_range=(1, 2),
        min_df=2,
    )
    ctfidf_model = ClassTfidfTransformer(bm25_weighting=True, reduce_frequent_words=True)

    # 4. Instantiate and fit BERTopic model
    logger.info("Instantiating and fitting BERTopic model...")
    topic_model = BERTopic(
        embedding_model=embedding_model,
        umap_model=umap_model,
        hdbscan_model=hdbscan_model,
        vectorizer_model=vectorizer_model,
        ctfidf_model=ctfidf_model,
        calculate_probabilities=False,
        verbose=True,
    )

    t0 = time.time()
    initial_topics, _ = topic_model.fit_transform(docs, embeddings=embeddings)
    fit_duration = time.time() - t0
    logger.info("BERTopic fit_transform completed in %.2f seconds.", fit_duration)

    initial_info = topic_model.get_topic_info()
    initial_nr_topics = len(initial_info[initial_info["Topic"] != -1])
    initial_outliers = sum(1 for t in initial_topics if t == -1)
    logger.info(
        "Initial discovery: %d active topics, %d outliers (%.2f%%)",
        initial_nr_topics, initial_outliers, (initial_outliers / len(docs)) * 100
    )

    # 5. Baseline Quantitative Evaluation (Step 3)
    logger.info("Calculating baseline C_v coherence score...")
    initial_cv, initial_topic_words, corpus_tokens, corpus_dict, corpus_bow = compute_cv_coherence(
        topic_model, docs, initial_topics
    )
    logger.info("Baseline C_v Coherence Score: %.4f", initial_cv)

    # 6. Outlier Reduction (Step 4)
    if initial_outliers > 0:
        logger.info("Performing Outlier Reduction (strategy='embeddings', threshold=%.2f)...", args.outlier_threshold)
        t0 = time.time()
        reduced_topics = topic_model.reduce_outliers(
            docs,
            initial_topics,
            strategy="embeddings",
            embeddings=embeddings,
            threshold=args.outlier_threshold,
        )
        logger.info("Outlier reduction completed in %.2f seconds.", time.time() - t0)

        # Update model with reduced topic assignments
        topic_model.update_topics(
            docs,
            topics=reduced_topics,
            vectorizer_model=vectorizer_model,
            ctfidf_model=ctfidf_model,
        )
    else:
        logger.info("No outliers found in initial clustering. Keeping initial assignments.")
        reduced_topics = initial_topics

    reduced_info = topic_model.get_topic_info()
    reduced_nr_topics = len(reduced_info[reduced_info["Topic"] != -1])
    reduced_outliers = sum(1 for t in reduced_topics if t == -1)
    reassigned_count = initial_outliers - reduced_outliers
    logger.info(
        "Post-reduction: %d active topics, %d remaining outliers (%.2f%%), reassigned %d texts.",
        reduced_nr_topics, reduced_outliers, (reduced_outliers / len(docs)) * 100, reassigned_count
    )

    logger.info("Calculating post-reduction C_v coherence score...")
    reduced_cv, reduced_topic_words, _, _, _ = compute_cv_coherence(
        topic_model, docs, reduced_topics, tokens=corpus_tokens, dictionary=corpus_dict, corpus=corpus_bow
    )
    logger.info("Post-reduction C_v Coherence Score: %.4f", reduced_cv)

    # 7. Topic Merging / Hierarchical Analysis (Step 5)
    logger.info("Analyzing topic similarity matrix for potential merging (threshold=%.2f)...", args.merge_threshold)
    active_topic_ids = sorted([t for t in topic_model.get_topics().keys() if t != -1])

    c_tfidf_matrix = topic_model.c_tf_idf_
    topic_id_to_index = {t: idx for idx, t in enumerate(topic_model.topic_labels_.keys())}
    active_indices = [topic_id_to_index[t] for t in active_topic_ids if t in topic_id_to_index]

    topics_to_merge = []
    if len(active_indices) > 1:
        sub_matrix = c_tfidf_matrix[active_indices]
        sim_matrix = cosine_similarity(sub_matrix)

        merged_set = set()
        for i in range(len(active_indices)):
            for j in range(i + 1, len(active_indices)):
                sim = sim_matrix[i, j]
                t_i = active_topic_ids[i]
                t_j = active_topic_ids[j]
                if sim >= args.merge_threshold:
                    logger.info("Found highly similar topic pair: Topic %d and Topic %d (cos_sim=%.3f)", t_i, t_j, sim)
                    placed = False
                    for group in topics_to_merge:
                        if t_i in group or t_j in group:
                            group.extend([t_i, t_j])
                            placed = True
                            break
                    if not placed:
                        topics_to_merge.append([t_i, t_j])

        topics_to_merge = [sorted(list(set(g))) for g in topics_to_merge]

    if topics_to_merge:
        logger.info("Merging %d topic groups: %s", len(topics_to_merge), topics_to_merge)
        topic_model.merge_topics(docs, topics_to_merge)
        final_topics = topic_model.topics_
    else:
        logger.info("No topic pairs exceeded similarity threshold %.2f. No merging required.", args.merge_threshold)
        final_topics = reduced_topics

    final_info = topic_model.get_topic_info()
    final_nr_topics = len(final_info[final_info["Topic"] != -1])
    final_outliers = sum(1 for t in final_topics if t == -1)
    logger.info(
        "Final structure: %d active topics, %d outliers (%.2f%%)",
        final_nr_topics, final_outliers, (final_outliers / len(docs)) * 100
    )

    logger.info("Calculating final C_v coherence score...")
    final_cv, final_topic_words, _, _, _ = compute_cv_coherence(
        topic_model, docs, final_topics, tokens=corpus_tokens, dictionary=corpus_dict, corpus=corpus_bow
    )
    logger.info("Final C_v Coherence Score: %.4f", final_cv)

    # 8. Save Model using safetensors (Step 6)
    logger.info("Serializing final model to %s with safetensors...", args.models_dir)
    topic_model.save(str(args.models_dir), serialization="safetensors", save_embedding_model=False)
    logger.info("Model saved successfully.")

    # Verify reloading
    logger.info("Testing reloading model from %s ...", args.models_dir)
    loaded_model = BERTopic.load(str(args.models_dir), embedding_model=embedding_model)
    logger.info("Verified loaded model: %d topics loaded successfully.", len(loaded_model.get_topic_info()))

    # 9. Build topic catalog and label summaries
    logger.info("Building thematic catalog and exporting results...")
    topic_catalog_rows = []
    topic_id_to_label = {}
    topic_id_to_keywords = {}

    for _, row in final_info.iterrows():
        t_id = int(row["Topic"])
        count = int(row["Count"])
        words_probs = topic_model.get_topic(t_id)
        if words_probs:
            top_words = [w for w, _ in words_probs[:8] if w]
            keywords_str = ", ".join(top_words)
            label = " / ".join(top_words[:3]).title() if t_id != -1 else "Unclassified Outliers"
        else:
            top_words = []
            keywords_str = ""
            label = "Unclassified Outliers" if t_id == -1 else f"Topic {t_id}"

        topic_id_to_label[t_id] = label
        topic_id_to_keywords[t_id] = keywords_str

        topic_indices = [i for i, t in enumerate(final_topics) if t == t_id]
        sample_titles = [f"{df.iloc[idx]['poem_title']} ({df.iloc[idx]['author']})" for idx in topic_indices[:3]]

        topic_catalog_rows.append({
            "topic_id": t_id,
            "topic_label": label,
            "count": count,
            "percentage": round((count / len(docs)) * 100, 2),
            "top_keywords": keywords_str,
            "sample_works": "; ".join(sample_titles),
        })

    catalog_df = pd.DataFrame(topic_catalog_rows)
    catalog_path = args.output_dir / "topic_catalog.csv"
    catalog_df.to_csv(catalog_path, index=False)
    logger.info("Saved topic catalog to %s", catalog_path)

    # 10. Enrich and export document-level assignments
    df["initial_topic"] = initial_topics
    df["reduced_topic"] = reduced_topics
    df["final_topic"] = final_topics
    df["final_topic_label"] = df["final_topic"].map(topic_id_to_label)
    df["final_topic_keywords"] = df["final_topic"].map(topic_id_to_keywords)
    df["is_outlier"] = df["final_topic"] == -1

    assignments_parquet = args.output_dir / "discovered_topics.parquet"
    assignments_csv = args.output_dir / "discovered_topics.csv"
    df.to_parquet(assignments_parquet, compression="zstd")
    df.drop(columns=["poem_text"]).to_csv(assignments_csv, index=False)
    logger.info("Saved document-level assignments to %s and %s", assignments_parquet, assignments_csv)

    # 11. Write metrics summary JSON
    metrics = {
        "corpus_size": len(docs),
        "unique_authors": int(df["author"].nunique()),
        "embedding_model": embedding_model_name,
        "fit_duration_seconds": round(fit_duration, 2),
        "baseline": {
            "nr_topics": initial_nr_topics,
            "outliers": initial_outliers,
            "outlier_pct": round((initial_outliers / len(docs)) * 100, 2),
            "cv_coherence": round(initial_cv, 4),
        },
        "post_outlier_reduction": {
            "threshold": args.outlier_threshold,
            "nr_topics": reduced_nr_topics,
            "outliers": reduced_outliers,
            "outlier_pct": round((reduced_outliers / len(docs)) * 100, 2),
            "reassigned_texts": reassigned_count,
            "cv_coherence": round(reduced_cv, 4),
        },
        "final_model": {
            "nr_topics": final_nr_topics,
            "outliers": final_outliers,
            "outlier_pct": round((final_outliers / len(docs)) * 100, 2),
            "cv_coherence": round(final_cv, 4),
            "merged_groups": topics_to_merge,
        },
        "top_15_topics": topic_catalog_rows[1:16] if len(topic_catalog_rows) > 1 else topic_catalog_rows,
    }

    with args.metrics_json.open("w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    logger.info("Saved metrics to %s", args.metrics_json)

    print("\n" + "=" * 60)
    print("TOPIC DISCOVERY COMPLETE")
    print("=" * 60)
    print(f"Total Poems: {len(docs)}")
    print(f"Initial Topics: {initial_nr_topics} (Outliers: {initial_outliers})")
    print(f"Post-Reduction Topics: {reduced_nr_topics} (Outliers: {reduced_outliers}, Reassigned: {reassigned_count})")
    print(f"Final Merged Topics: {final_nr_topics}")
    print(f"Baseline C_v Coherence: {initial_cv:.4f}")
    print(f"Post-Reduction C_v Coherence: {reduced_cv:.4f}")
    print(f"Final C_v Coherence: {final_cv:.4f}")
    print("=" * 60)


if __name__ == "__main__":
    main()
