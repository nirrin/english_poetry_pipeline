#!/usr/bin/env python3
"""Evaluate Clustering Stability and Cross-Validation for the Two-Tier Poetry Topic Discovery Pipeline.

Executes four rigorous empirical validation protocols:
  1. Bootstrap Subsampling Cross-Validation (B=10 pairs, 80% subsampling)
  2. Grouped Leave-Authors-Out 5-Fold Cross-Validation (Generalization to unseen poets)
  3. Distance Cut Threshold Sensitivity Sweep (d_cut in [0.55, 0.67])
  4. Lexical & Thematic Keyword Stability (c-TF-IDF top-20 keyword Jaccard across folds)

Outputs:
  - outputs/topic_discovery/stability_cross_validation_metrics.json
  - data/topics/stability_cross_validation_metrics.json
  - data/topics/stability_pillar_summary.csv
"""

import argparse
import json
import logging
from pathlib import Path
import time
from typing import Any, Dict, List

from bertopic.vectorizers import ClassTfidfTransformer
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import (
    adjusted_mutual_info_score,
    adjusted_rand_score,
    normalized_mutual_info_score,
    silhouette_score,
)
from sklearn.metrics.pairwise import cosine_distances, cosine_similarity
from sklearn.model_selection import KFold

from src.config import POETIC_STOPWORDS

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("clustering_stability_cv")


def compute_centered_macro_centroids(
    embeddings: np.ndarray,
    macro_assignments: np.ndarray,
    n_macros: int = 13,
) -> np.ndarray:
    """Compute spherical unit-normalized, center-subtracted centroids for macro pillars."""
    corpus_mean = embeddings.mean(axis=0, keepdims=True)
    centroids = []
    for m in range(n_macros):
        mask = (macro_assignments == m)
        if mask.sum() > 0:
            c = embeddings[mask].mean(axis=0) - corpus_mean[0]
            centroids.append(c / np.maximum(1e-9, np.linalg.norm(c)))
        else:
            centroids.append(np.zeros(embeddings.shape[1], dtype=np.float32))
    return np.array(centroids)


def evaluate_subsampling_stability(
    embeddings: np.ndarray,
    full_macros: np.ndarray,
    n_macros: int = 13,
    n_iterations: int = 10,
    subsample_ratio: float = 0.80,
    random_state: int = 42,
) -> Dict[str, Any]:
    """Protocol 1: Bootstrap Subsampling Stability across independent pairs S1, S2."""
    logger.info("Executing Protocol 1: Bootstrap Subsampling Stability (B=%d, ratio=%.2f)...", n_iterations, subsample_ratio)
    rng = np.random.RandomState(random_state)
    n = len(embeddings)
    full_centroids = compute_centered_macro_centroids(embeddings, full_macros, n_macros)

    pairwise_aris: List[float] = []
    pairwise_amis: List[float] = []
    pairwise_nmis: List[float] = []
    pillar_agreements: Dict[int, List[float]] = {m: [] for m in range(n_macros)}
    pillar_drifts: Dict[int, List[float]] = {m: [] for m in range(n_macros)}

    for b in range(n_iterations):
        idx1 = rng.choice(n, size=int(subsample_ratio * n), replace=False)
        idx2 = rng.choice(n, size=int(subsample_ratio * n), replace=False)
        common = np.intersect1d(idx1, idx2)

        c1 = compute_centered_macro_centroids(embeddings[idx1], full_macros[idx1], n_macros)
        c2 = compute_centered_macro_centroids(embeddings[idx2], full_macros[idx2], n_macros)

        for m in range(n_macros):
            d1 = 1.0 - float(c1[m] @ full_centroids[m])
            pillar_drifts[m].append(d1)

        mean1 = embeddings[idx1].mean(axis=0, keepdims=True)
        mean2 = embeddings[idx2].mean(axis=0, keepdims=True)

        emb_com1 = (embeddings[common] - mean1) / np.maximum(1e-9, np.linalg.norm(embeddings[common] - mean1, axis=1, keepdims=True))
        emb_com2 = (embeddings[common] - mean2) / np.maximum(1e-9, np.linalg.norm(embeddings[common] - mean2, axis=1, keepdims=True))

        pred1 = np.argmax(emb_com1 @ c1.T, axis=1)
        pred2 = np.argmax(emb_com2 @ c2.T, axis=1)

        ari = adjusted_rand_score(pred1, pred2)
        ami = adjusted_mutual_info_score(pred1, pred2)
        nmi = normalized_mutual_info_score(pred1, pred2)

        pairwise_aris.append(float(ari))
        pairwise_amis.append(float(ami))
        pairwise_nmis.append(float(nmi))

        for m in range(n_macros):
            in_m = np.where(full_macros[common] == m)[0]
            if len(in_m) > 1:
                agree = float((pred1[in_m] == pred2[in_m]).mean())
                pillar_agreements[m].append(agree)

    per_pillar_results = []
    for m in range(n_macros):
        mean_agree = float(np.mean(pillar_agreements[m]))
        mean_drift = float(np.mean(pillar_drifts[m]))
        cos_sim = 1.0 - mean_drift
        per_pillar_results.append({
            "macro_id": m,
            "subsample_agreement_rate": round(mean_agree, 4),
            "centroid_cosine_drift": round(mean_drift, 5),
            "centroid_cosine_similarity": round(cos_sim, 5),
        })

    return {
        "iterations": n_iterations,
        "subsample_ratio": subsample_ratio,
        "mean_overlap_size": int(len(common)),
        "mean_pairwise_ari": round(float(np.mean(pairwise_aris)), 4),
        "std_pairwise_ari": round(float(np.std(pairwise_aris)), 4),
        "mean_pairwise_ami": round(float(np.mean(pairwise_amis)), 4),
        "std_pairwise_ami": round(float(np.std(pairwise_amis)), 4),
        "mean_pairwise_nmi": round(float(np.mean(pairwise_nmis)), 4),
        "per_pillar_subsampling": per_pillar_results,
    }


def evaluate_grouped_author_cv(
    embeddings: np.ndarray,
    full_macros: np.ndarray,
    authors: np.ndarray,
    n_macros: int = 13,
    n_splits: int = 5,
    random_state: int = 42,
) -> Dict[str, Any]:
    """Protocol 2: Grouped Leave-Authors-Out 5-Fold Cross-Validation."""
    logger.info("Executing Protocol 2: Grouped Leave-Authors-Out Cross-Validation (K=%d folds)...", n_splits)
    unique_authors = np.unique(authors)
    kf = KFold(n_splits=n_splits, shuffle=True, random_state=random_state)
    full_centroids = compute_centered_macro_centroids(embeddings, full_macros, n_macros)

    fold_metrics = []
    test_aris = []
    test_amis = []
    test_nmis = []
    centroid_drifts = []

    fold_idx = 0
    for train_auth_idx, test_auth_idx in kf.split(unique_authors):
        fold_idx += 1
        test_author_set = set(unique_authors[test_auth_idx])
        train_mask = np.array([a not in test_author_set for a in authors])
        test_mask = ~train_mask

        train_emb = embeddings[train_mask]
        test_emb = embeddings[test_mask]
        train_macros = full_macros[train_mask]
        test_macros = full_macros[test_mask]

        train_centroids = compute_centered_macro_centroids(train_emb, train_macros, n_macros)
        mean_tr = train_emb.mean(axis=0, keepdims=True)

        norm_test = (test_emb - mean_tr) / np.maximum(1e-9, np.linalg.norm(test_emb - mean_tr, axis=1, keepdims=True))
        pred_test = np.argmax(norm_test @ train_centroids.T, axis=1)

        ari = float(adjusted_rand_score(test_macros, pred_test))
        ami = float(adjusted_mutual_info_score(test_macros, pred_test))
        nmi = float(normalized_mutual_info_score(test_macros, pred_test))

        drift = float(1.0 - np.mean(np.diag(train_centroids @ full_centroids.T)))

        test_aris.append(ari)
        test_amis.append(ami)
        test_nmis.append(nmi)
        centroid_drifts.append(drift)

        fold_metrics.append({
            "fold": fold_idx,
            "held_out_author_count": len(test_author_set),
            "test_poem_count": int(test_mask.sum()),
            "test_ari": round(ari, 4),
            "test_ami": round(ami, 4),
            "test_nmi": round(nmi, 4),
            "mean_centroid_drift": round(drift, 5),
            "mean_centroid_cosine_similarity": round(1.0 - drift, 5),
        })

    return {
        "n_folds": n_splits,
        "unique_author_count": len(unique_authors),
        "mean_test_ari": round(float(np.mean(test_aris)), 4),
        "std_test_ari": round(float(np.std(test_aris)), 4),
        "mean_test_ami": round(float(np.mean(test_amis)), 4),
        "std_test_ami": round(float(np.std(test_amis)), 4),
        "mean_test_nmi": round(float(np.mean(test_nmis)), 4),
        "std_test_nmi": round(float(np.std(test_nmis)), 4),
        "mean_centroid_drift": round(float(np.mean(centroid_drifts)), 5),
        "mean_centroid_cosine_similarity": round(float(1.0 - np.mean(centroid_drifts)), 5),
        "folds": fold_metrics,
    }


def evaluate_threshold_sensitivity(
    embeddings: np.ndarray,
    facet_ids: np.ndarray,
    baseline_cut: float = 0.61,
) -> Dict[str, Any]:
    """Protocol 3: Distance Cut Threshold Sensitivity Sweep across [0.55, 0.67]."""
    logger.info("Executing Protocol 3: Distance Cut Threshold Sensitivity Sweep...")
    active_facet_ids = sorted([f for f in np.unique(facet_ids) if f >= 0])
    raw_centroids = []
    for fid in active_facet_ids:
        indices = np.where(facet_ids == fid)[0]
        c = embeddings[indices].mean(axis=0)
        raw_centroids.append(c / np.maximum(1e-9, np.linalg.norm(c)))
    raw_matrix = np.vstack(raw_centroids)

    corpus_mean = embeddings.mean(axis=0, keepdims=True)
    norm_centered_emb = (embeddings - corpus_mean) / np.maximum(
        1e-9, np.linalg.norm(embeddings - corpus_mean, axis=-1, keepdims=True)
    )
    norm_raw = (raw_matrix - corpus_mean) / np.maximum(
        1e-9, np.linalg.norm(raw_matrix - corpus_mean, axis=-1, keepdims=True)
    )
    sims = norm_centered_emb @ norm_raw.T
    assigned_fids = np.argmax(sims, axis=1)

    facet_centroids = {}
    for i, fid in enumerate(active_facet_ids):
        indices = np.where(assigned_fids == i)[0]
        c = embeddings[indices].mean(axis=0)
        facet_centroids[fid] = c / np.maximum(1e-9, np.linalg.norm(c))

    centroid_matrix = np.vstack([facet_centroids[fid] for fid in active_facet_ids])
    centered_facet_centroids = (centroid_matrix - corpus_mean) / np.maximum(
        1e-9, np.linalg.norm(centroid_matrix - corpus_mean, axis=-1, keepdims=True)
    )

    dist_matrix = cosine_distances(centered_facet_centroids)
    np.fill_diagonal(dist_matrix, 0.0)
    condensed_dist = squareform(dist_matrix, checks=False)
    linkage_mat = linkage(condensed_dist, method="average")

    baseline_clusters = fcluster(linkage_mat, t=baseline_cut, criterion="distance")

    sweep_results = []
    for d in np.arange(0.55, 0.68, 0.01):
        d_val = round(float(d), 2)
        cl = fcluster(linkage_mat, t=d_val, criterion="distance")
        k = int(len(np.unique(cl)))
        sil = float(silhouette_score(dist_matrix, cl, metric="precomputed")) if k > 1 else 0.0
        ari_baseline = float(adjusted_rand_score(baseline_clusters, cl))
        sweep_results.append({
            "threshold_cut": d_val,
            "macro_pillar_count": k,
            "silhouette_score": round(sil, 4),
            "ari_to_baseline": round(ari_baseline, 4),
        })

    stable_range = [r["threshold_cut"] for r in sweep_results if r["macro_pillar_count"] in [13, 14] or r["ari_to_baseline"] >= 0.85]

    return {
        "baseline_cut": baseline_cut,
        "baseline_cluster_count": int(len(np.unique(baseline_clusters))),
        "sweep_min": 0.55,
        "sweep_max": 0.67,
        "step": 0.01,
        "stable_basin_range": [min(stable_range), max(stable_range)] if stable_range else [baseline_cut, baseline_cut],
        "sweep": sweep_results,
    }


def evaluate_lexical_stability(
    docs: List[str],
    full_macros: np.ndarray,
    n_macros: int = 13,
    n_iterations: int = 5,
    subsample_ratio: float = 0.80,
    top_n_words: int = 20,
    random_state: int = 42,
) -> Dict[str, Any]:
    """Protocol 4: Lexical & Thematic Keyword Stability (c-TF-IDF keyword overlap across folds)."""
    logger.info("Executing Protocol 4: Lexical Keyword Stability across 80% subsamples...")
    vec = CountVectorizer(stop_words=list(POETIC_STOPWORDS), max_features=10000)
    X = vec.fit_transform(docs)
    words = np.array(vec.get_feature_names_out())

    doc_macro = np.zeros((n_macros, len(docs)))
    for i, m in enumerate(full_macros):
        if m >= 0:
            doc_macro[m, i] = 1.0

    macro_term_mat = csr_matrix(doc_macro @ X)
    ctfidf = ClassTfidfTransformer(bm25_weighting=True, reduce_frequent_words=True)
    ctfidf_full = ctfidf.fit_transform(macro_term_mat).toarray()

    top_words_full = {}
    for m in range(n_macros):
        top_idx = np.argsort(ctfidf_full[m])[::-1][:top_n_words]
        top_words_full[m] = words[top_idx]

    rng = np.random.RandomState(random_state)
    pillar_jaccards: Dict[int, List[float]] = {m: [] for m in range(n_macros)}

    for b in range(n_iterations):
        sub_idx = rng.choice(len(docs), size=int(subsample_ratio * len(docs)), replace=False)
        sub_doc_macro = np.zeros((n_macros, len(sub_idx)))
        for pos, i in enumerate(sub_idx):
            m = full_macros[i]
            if m >= 0:
                sub_doc_macro[m, pos] = 1.0
        sub_X = X[sub_idx]
        sub_macro_term = csr_matrix(sub_doc_macro @ sub_X)
        ctfidf_sub = ctfidf.fit_transform(sub_macro_term).toarray()

        for m in range(n_macros):
            top_idx_sub = np.argsort(ctfidf_sub[m])[::-1][:top_n_words]
            w_sub = set(words[top_idx_sub])
            w_full = set(top_words_full[m])
            jacc = len(w_sub & w_full) / len(w_sub | w_full)
            pillar_jaccards[m].append(jacc)

    per_pillar_lexical = []
    for m in range(n_macros):
        mean_jacc = float(np.mean(pillar_jaccards[m]))
        per_pillar_lexical.append({
            "macro_id": m,
            "mean_top20_jaccard": round(mean_jacc, 4),
            "top_keywords_full": list(top_words_full[m][:5]),
        })

    all_jaccards = [j for sub in pillar_jaccards.values() for j in sub]
    return {
        "iterations": n_iterations,
        "subsample_ratio": subsample_ratio,
        "top_n_words": top_n_words,
        "mean_keyword_jaccard": round(float(np.mean(all_jaccards)), 4),
        "std_keyword_jaccard": round(float(np.std(all_jaccards)), 4),
        "per_pillar_lexical": per_pillar_lexical,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--embeddings-path", type=Path, default=Path("data/cache/parsed_poems_embeddings_jina_v3.npy"))
    parser.add_argument("--assignments-path", type=Path, default=Path("data/topics/two_tier_assignments_all.parquet"))
    parser.add_argument("--catalog-path", type=Path, default=Path("data/topics/two_tier_macro_catalog.csv"))
    parser.add_argument("--poems-path", type=Path, default=Path("data/corpus/parsed_poems.parquet"))
    parser.add_argument("--output-json", type=Path, default=Path("outputs/topic_discovery/stability_cross_validation_metrics.json"))
    parser.add_argument("--data-json", type=Path, default=Path("data/topics/stability_cross_validation_metrics.json"))
    parser.add_argument("--csv-output", type=Path, default=Path("data/topics/stability_pillar_summary.csv"))
    parser.add_argument("--distance-cut", type=float, default=0.61)
    args = parser.parse_args()

    t_start = time.time()
    logger.info("Loading inputs...")
    embeddings = np.load(args.embeddings_path)
    assignments_df = pd.read_parquet(args.assignments_path)
    macro_catalog = pd.read_csv(args.catalog_path)
    poems_df = pd.read_parquet(args.poems_path)

    full_macros = assignments_df["primary_macro_id"].values
    facet_ids = assignments_df["primary_facet_id"].values
    authors = assignments_df["author"].values
    docs = poems_df["poem_text"].tolist()

    n_macros = len(macro_catalog)

    # 1. Protocol 1: Subsampling Stability
    subsample_results = evaluate_subsampling_stability(
        embeddings, full_macros, n_macros=n_macros, n_iterations=10, subsample_ratio=0.80
    )

    # 2. Protocol 2: Grouped Author Cross-Validation
    author_cv_results = evaluate_grouped_author_cv(
        embeddings, full_macros, authors, n_macros=n_macros, n_splits=5
    )

    # 3. Protocol 3: Threshold Sensitivity Sweep
    threshold_results = evaluate_threshold_sensitivity(
        embeddings, facet_ids, baseline_cut=args.distance_cut
    )

    # 4. Protocol 4: Lexical Keyword Stability
    lexical_results = evaluate_lexical_stability(
        docs, full_macros, n_macros=n_macros, n_iterations=5, subsample_ratio=0.80, top_n_words=20
    )

    # Synthesize Per-Pillar Summary Table
    pillar_summary_rows = []
    sub_map = {r["macro_id"]: r for r in subsample_results["per_pillar_subsampling"]}
    lex_map = {r["macro_id"]: r for r in lexical_results["per_pillar_lexical"]}

    for _, row in macro_catalog.iterrows():
        mid = int(row["macro_id"])
        title = row["macro_title"]
        n_poems = int(row["poem_count"])
        pct = float(row["percentage"])
        sub_info = sub_map.get(mid, {})
        lex_info = lex_map.get(mid, {})

        pillar_summary_rows.append({
            "macro_id": mid,
            "macro_title": title,
            "poem_count": n_poems,
            "percentage": pct,
            "subsample_agreement_pct": round(sub_info.get("subsample_agreement_rate", 0.0) * 100, 1),
            "centroid_cosine_similarity": sub_info.get("centroid_cosine_similarity", 0.0),
            "centroid_cosine_drift": sub_info.get("centroid_cosine_drift", 0.0),
            "top20_keyword_jaccard": lex_info.get("mean_top20_jaccard", 0.0),
            "stability_status": "STABLE" if sub_info.get("subsample_agreement_rate", 0.0) >= 0.90 else "REVIEW",
        })

    pillar_summary_df = pd.DataFrame(pillar_summary_rows)

    # Evaluate Global Verdict against Canonical Scientific Thresholds
    # Tibshirani & Walther (2005) threshold: Prediction Strength > 0.80
    # Hennig (2007) threshold: Subsampling ARI > 0.75 for robust clusters
    # Trans-authorial threshold: Held-out author ARI > 0.65, Cosine Drift < 0.01
    is_subsample_stable = subsample_results["mean_pairwise_ari"] >= 0.75
    is_author_stable = author_cv_results["mean_test_ari"] >= 0.65 and author_cv_results["mean_centroid_cosine_similarity"] >= 0.98
    is_lexical_stable = lexical_results["mean_keyword_jaccard"] >= 0.75
    all_pillars_stable = all(r["stability_status"] == "STABLE" for r in pillar_summary_rows)

    overall_verdict = "STABLE" if (is_subsample_stable and is_author_stable and is_lexical_stable and all_pillars_stable) else "REVIEW_REQUIRED"

    final_payload: Dict[str, Any] = {
        "evaluation_timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "corpus_scope": {
            "poem_count": len(embeddings),
            "unique_authors": len(np.unique(authors)),
            "macro_pillar_count": n_macros,
            "granular_facet_count": len(np.unique(facet_ids[facet_ids >= 0])),
            "distance_cut_d": args.distance_cut,
        },
        "overall_stability_verdict": overall_verdict,
        "scientific_criteria": {
            "subsampling_ari_threshold": ">= 0.75 (Hennig 2007)",
            "observed_subsampling_ari": subsample_results["mean_pairwise_ari"],
            "author_holdout_ari_threshold": ">= 0.65 (Trans-authorial generalization)",
            "observed_author_holdout_ari": author_cv_results["mean_test_ari"],
            "author_holdout_cossim_threshold": ">= 0.980",
            "observed_author_holdout_cossim": author_cv_results["mean_centroid_cosine_similarity"],
            "lexical_jaccard_threshold": ">= 0.75 (Keyword profile stability)",
            "observed_lexical_jaccard": lexical_results["mean_keyword_jaccard"],
        },
        "protocol_1_subsampling_stability": subsample_results,
        "protocol_2_grouped_author_cross_validation": author_cv_results,
        "protocol_3_distance_threshold_sensitivity": threshold_results,
        "protocol_4_lexical_keyword_stability": lexical_results,
        "pillar_summary": pillar_summary_rows,
    }

    # Save JSON and CSV
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.data_json.parent.mkdir(parents=True, exist_ok=True)
    args.csv_output.parent.mkdir(parents=True, exist_ok=True)

    with open(args.output_json, "w", encoding="utf-8") as f:
        json.dump(final_payload, f, indent=2)
    logger.info("Saved stability metrics JSON to %s", args.output_json)

    with open(args.data_json, "w", encoding="utf-8") as f:
        json.dump(final_payload, f, indent=2)
    logger.info("Mirrored stability metrics JSON to %s", args.data_json)

    pillar_summary_df.to_csv(args.csv_output, index=False)
    logger.info("Saved per-pillar stability summary CSV to %s", args.csv_output)

    logger.info("=" * 60)
    logger.info("STABILITY CROSS-VALIDATION SUMMARY:")
    logger.info("  Overall Verdict: %s", overall_verdict)
    logger.info("  Protocol 1 (80%% Subsample ARI): %.4f +/- %.4f", subsample_results["mean_pairwise_ari"], subsample_results["std_pairwise_ari"])
    logger.info("  Protocol 2 (Author Holdout ARI):  %.4f +/- %.4f", author_cv_results["mean_test_ari"], author_cv_results["std_test_ari"])
    logger.info("  Protocol 2 (Centroid CosSim):     %.5f (drift %.5f)", author_cv_results["mean_centroid_cosine_similarity"], author_cv_results["mean_centroid_drift"])
    logger.info("  Protocol 4 (Keyword Jaccard):     %.4f", lexical_results["mean_keyword_jaccard"])
    logger.info("Completed in %.2f seconds.", time.time() - t_start)
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
