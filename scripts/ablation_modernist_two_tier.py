#!/usr/bin/env python3
"""Targeted Modernism-Only Two-Tier Clustering Ablation (1900–1929).

Investigates whether the 40.85% (and 42.9% on the High-Modernist dyad)
abstention rate in the Global Two-Tier engine is due to:
  (H1) Outlier Hypothesis: Modernism possesses strong, cohesive aesthetic structures,
       but was relegated to a low-density boundary zone by the Victorian-dominated global center.
  (H2) Fragmentation Hypothesis: Modernist poetics is inherently atomized, polyphonic,
       and resistant to discrete manifold clustering.

Applies the identical Two-Tier architecture (UMAP -> HDBSCAN -> Outlier Reduction ->
c-TF-IDF -> Centroid Hierarchical Agglomeration -> Isotropic Affinity Scoring)
exclusively to the 1900–1929 sub-corpus (N = 4,416 poems, 46 authors).
"""

from __future__ import annotations

import argparse
import json
import logging
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
from scipy.special import softmax
from sklearn.feature_extraction import text
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import silhouette_score
from sklearn.metrics.pairwise import cosine_distances, cosine_similarity
from umap import UMAP
from hdbscan import HDBSCAN
from bertopic import BERTopic
from bertopic.vectorizers import ClassTfidfTransformer
from gensim.corpora import Dictionary
from gensim.models.coherencemodel import CoherenceModel

from src.config import POETIC_STOPWORDS

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("modernist_ablation")


STEM_SYNONYMS: dict[str, str] = {
    "sing": "sing", "song": "sing", "songs": "sing", "singing": "sing", "sang": "sing", "sung": "sing",
    "bird": "bird", "birds": "bird",
    "love": "love", "loved": "love", "lover": "love", "lovers": "love", "loving": "love",
    "rose": "rose", "roses": "rose",
    "tree": "tree", "trees": "tree",
    "dream": "dream", "dreams": "dream", "dreamed": "dream", "dreaming": "dream",
    "star": "star", "stars": "star",
    "sea": "sea", "seas": "sea",
    "ship": "ship", "ships": "ship",
    "river": "river", "rivers": "river",
    "mountain": "mountain", "mountains": "mountain",
    "poet": "poet", "poets": "poet", "poetry": "poet",
    "sonnet": "sonnet", "sonnets": "sonnet",
    "soldier": "soldier", "soldiers": "soldier",
    "flower": "flower", "flowers": "flower",
    "lady": "lady", "ladies": "lady",
    "king": "king", "kings": "king",
    "knight": "knight", "knights": "knight",
    "sword": "sword", "swords": "sword",
    "fire": "fire", "flame": "fire", "flames": "fire",
    "stone": "stone", "stones": "stone",
    "smoke": "smoke", "steel": "steel",
    "city": "city", "street": "street", "streets": "street",
}


def get_token_stem(tok: str) -> str:
    """Consolidate semantic stems to prevent keyword redundancy."""
    t = tok.lower()
    return STEM_SYNONYMS.get(t, t.rstrip("s"))


class CleanCountVectorizer(CountVectorizer):
    """Filter out repeated-unigram bigrams."""
    def build_analyzer(self):
        analyzer = super().build_analyzer()
        def clean_analyze(doc):
            tokens = analyzer(doc)
            return [t for t in tokens if len(t.split()) != 2 or t.split()[0] != t.split()[1]]
        return clean_analyze


EDITORIAL_STOPWORDS = [
    "published", "posthumous", "poetical", "works", "composed", "printed",
    "fragment", "fragments", "translation", "translated", "preface", "note",
    "notes", "author", "rhodes", "poem", "poems", "verse", "verses", "page",
    "vol", "volume", "anthology", "gutenberg", "ebook",
    "quite", "just", "got", "thing", "things", "sort", "much", "well",
    "head", "make", "sir", "leo", "bobs", "thomas",
    "think", "thought", "thoughts", "way", "ways", "town", "let", "lean",
    "look", "looked", "saw", "seen", "feel", "felt", "hear", "heard",
    "tell", "told", "came", "went", "come", "turn", "turned",
    "wish", "wishes", "wished", "want", "wants", "wanted", "says", "best",
]


def compute_cv_coherence(
    topic_words: list[list[str]],
    tokens: list[list[str]],
    dictionary: Dictionary,
    corpus: list[list[tuple[int, int]]],
) -> float:
    """Compute Gensim C_v topic coherence score."""
    valid_words = []
    vocab_set = set(dictionary.token2id.keys())
    for tw in topic_words:
        w_filtered = [w for w in tw if w in vocab_set]
        if len(w_filtered) >= 3:
            valid_words.append(w_filtered)

    if not valid_words:
        return 0.0

    coherence_model = CoherenceModel(
        topics=valid_words,
        texts=tokens,
        corpus=corpus,
        dictionary=dictionary,
        coherence="c_v",
        processes=4,
    )
    return float(coherence_model.get_coherence())


def run_modernist_ablation(
    assignments_path: Path = Path("data/topics/two_tier_assignments_all.parquet"),
    embeddings_path: Path = Path("data/cache/parsed_poems_embeddings_jina_v3.npy"),
    output_dir: Path = Path("outputs/ablation"),
    random_state: int = 42,
    n_neighbors: int = 25,
    n_components: int = 5,
    min_dist: float = 0.0,
    min_cluster_size: int = 25,
    min_samples: int = 2,
    outlier_threshold: float = 0.50,
    distance_threshold: float = 0.60,
):
    output_dir.mkdir(parents=True, exist_ok=True)
    t_start = time.time()

    # 1. Load full assignments and embeddings
    logger.info("Loading assignments from %s and embeddings from %s...", assignments_path, embeddings_path)
    df_all = pd.read_parquet(assignments_path)
    emb_all = np.load(embeddings_path)
    assert len(df_all) == len(emb_all), f"Length mismatch: {len(df_all)} vs {len(emb_all)}"

    # 2. Filter Modernist subset (1900s, 1910s, 1920s)
    modern_mask = df_all["decade"].isin(["1900s", "1910s", "1920s"]).values
    df_mod = df_all[modern_mask].copy().reset_index(drop=True)
    emb_mod = emb_all[modern_mask].copy()

    n_mod = len(df_mod)
    n_authors_mod = df_mod["author"].nunique()
    logger.info("Modernist subset extracted: %d poems across %d authors.", n_mod, n_authors_mod)

    # Record baseline Global Two-Tier behavior on this exact subset
    baseline_abstained_count = int(df_mod["is_theme_abstained"].sum())
    baseline_abstained_pct = float(df_mod["is_theme_abstained"].mean() * 100.0)
    baseline_mean_entropy = float(df_mod["macro_entropy"].mean())
    baseline_macro_dist = df_mod["primary_macro_title"].value_counts().to_dict()

    logger.info("Baseline Global Two-Tier on Modernist Subset:")
    logger.info("  Abstained Poems: %d / %d (%.2f%%)", baseline_abstained_count, n_mod, baseline_abstained_pct)
    logger.info("  Mean Macro Entropy: %.4f", baseline_mean_entropy)

    docs = df_mod["poem_text"].tolist()

    # 3. Fit Isolated Tier 2: UMAP + Leaf HDBSCAN + c-TF-IDF
    logger.info("Fitting Tier 2 on isolated Modernist manifold (UMAP n_comp=5, HDBSCAN min_size=%d)...", min_cluster_size)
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
        cluster_selection_method="leaf",
        prediction_data=True,
    )

    combined_stopwords = sorted(list(text.ENGLISH_STOP_WORDS.union(POETIC_STOPWORDS).union(EDITORIAL_STOPWORDS)))
    vectorizer_model = CleanCountVectorizer(
        stop_words=combined_stopwords,
        token_pattern=r"(?u)\b[a-zA-Z]{3,}\b",
        ngram_range=(1, 2),
        min_df=2,
    )
    ctfidf_model = ClassTfidfTransformer(bm25_weighting=True, reduce_frequent_words=True)

    topic_model = BERTopic(
        embedding_model=None,
        umap_model=umap_model,
        hdbscan_model=hdbscan_model,
        vectorizer_model=vectorizer_model,
        ctfidf_model=ctfidf_model,
        calculate_probabilities=False,
        verbose=False,
    )

    t0 = time.time()
    raw_topics, _ = topic_model.fit_transform(docs, embeddings=emb_mod)
    logger.info("Initial Modernist Tier 2 fit completed in %.2f s.", time.time() - t0)

    # Outlier reduction
    raw_outlier_count = sum(1 for t in raw_topics if t == -1)
    logger.info("Initial Modernist Tier 2 outliers: %d (%.2f%%)", raw_outlier_count, 100.0 * raw_outlier_count / n_mod)

    if raw_outlier_count > 0:
        logger.info("Applying Outlier Reduction (threshold=%.2f)...", outlier_threshold)
        detailed_topics = topic_model.reduce_outliers(
            docs,
            raw_topics,
            strategy="embeddings",
            embeddings=emb_mod,
            threshold=outlier_threshold,
        )
        topic_model.update_topics(
            docs,
            topics=detailed_topics,
            vectorizer_model=vectorizer_model,
            ctfidf_model=ctfidf_model,
        )
    else:
        detailed_topics = raw_topics

    detailed_info = topic_model.get_topic_info()
    active_facet_ids = sorted([t for t in detailed_info["Topic"].tolist() if t != -1])
    n_facets = len(active_facet_ids)
    remaining_outliers = sum(1 for t in detailed_topics if t == -1)
    logger.info("Modernist Tier 2 Facets: %d active topics, %d remaining outliers (%.2f%%)",
                n_facets, remaining_outliers, 100.0 * remaining_outliers / n_mod)

    # Extract keywords and labels for each detailed facet
    facet_keywords = {}
    facet_labels = {}
    facet_catalog_rows = []
    for fid in active_facet_ids:
        words_probs = topic_model.get_topic(fid)
        words = [w for w, _ in words_probs[:20] if w]
        facet_keywords[fid] = words
        distinct_f = []
        seen_stems = set()
        for w in words:
            stems = {get_token_stem(p) for p in w.lower().split()}
            if not (stems & seen_stems):
                distinct_f.append(w)
                seen_stems.update(stems)
            if len(distinct_f) == 3:
                break
        f_label = " / ".join(distinct_f if len(distinct_f) == 3 else words[:3]).title()
        facet_labels[fid] = f_label
        p_count = sum(1 for t in detailed_topics if t == fid)
        facet_catalog_rows.append({
            "facet_id": fid,
            "facet_label": f_label,
            "poem_count": p_count,
            "share_pct": round(100.0 * p_count / n_mod, 2),
            "top_keywords": ", ".join(words[:10]),
        })

    # 4. Compute Normalized Centroids for Tier 2 Facets
    raw_centroids = []
    for fid in active_facet_ids:
        indices = [i for i, t in enumerate(detailed_topics) if t == fid]
        if indices:
            centroid = np.mean(emb_mod[indices], axis=0)
            raw_centroids.append(centroid / (np.linalg.norm(centroid) + 1e-9))
        else:
            raw_centroids.append(np.zeros(emb_mod.shape[1], dtype=np.float32))
    raw_matrix = np.vstack(raw_centroids)

    # Refine centroids with complete Modernist corpus affinity
    mod_corpus_mean = np.mean(emb_mod, axis=0, keepdims=True)
    norm_centered_emb = (emb_mod - mod_corpus_mean) / np.maximum(
        1e-9, np.linalg.norm(emb_mod - mod_corpus_mean, axis=-1, keepdims=True)
    )
    norm_raw = (raw_matrix - mod_corpus_mean) / np.maximum(
        1e-9, np.linalg.norm(raw_matrix - mod_corpus_mean, axis=-1, keepdims=True)
    )
    sims = norm_centered_emb @ norm_raw.T
    assigned_fids = np.argmax(sims, axis=1)

    facet_centroids = {}
    for i, fid in enumerate(active_facet_ids):
        indices = np.where(assigned_fids == i)[0]
        if len(indices) > 0:
            c = np.mean(emb_mod[indices], axis=0)
            facet_centroids[fid] = c / (np.linalg.norm(c) + 1e-9)
        else:
            facet_centroids[fid] = raw_centroids[i]

    # 5. Tier 1: Mathematical Hierarchical Agglomeration on Modernist Space
    centroid_matrix = np.vstack([facet_centroids[fid] for fid in active_facet_ids])
    centered_facet_centroids = (centroid_matrix - mod_corpus_mean) / np.maximum(
        1e-9, np.linalg.norm(centroid_matrix - mod_corpus_mean, axis=-1, keepdims=True)
    )
    dist_matrix = cosine_distances(centered_facet_centroids)
    np.fill_diagonal(dist_matrix, 0.0)

    condensed_dist = squareform(dist_matrix, checks=False)
    linkage_mat = linkage(condensed_dist, method="average")

    # Evaluate silhouette across distance cuts
    logger.info("Evaluating agglomeration thresholds...")
    sweep_results = []
    for d_cut in np.arange(0.45, 0.75, 0.05):
        cl = fcluster(linkage_mat, t=d_cut, criterion="distance")
        k = len(set(cl))
        sil = float(silhouette_score(dist_matrix, cl, metric="precomputed")) if 1 < k < n_facets else 0.0
        sweep_results.append({"d_cut": round(d_cut, 2), "k_macros": k, "silhouette": round(sil, 4)})
        logger.info("  d_cut=%.2f -> %d macros (silhouette=%.4f)", d_cut, k, sil)

    # Use specified distance threshold cut
    cluster_assignments = fcluster(linkage_mat, t=distance_threshold, criterion="distance")
    unique_macro_ids = sorted(list(set(cluster_assignments)))
    macro_id_map = {c: idx for idx, c in enumerate(unique_macro_ids)}
    facet_to_macro = {active_facet_ids[idx]: macro_id_map[cluster_assignments[idx]] for idx in range(n_facets)}

    n_macros = len(unique_macro_ids)
    logger.info("Modernist Tier 1 Agglomeration yielded %d Macro Pillars (at d_cut=%.2f).", n_macros, distance_threshold)

    macro_members: dict[int, list[int]] = {p: [] for p in range(n_macros)}
    for fid, pid in facet_to_macro.items():
        macro_members[pid].append(fid)

    macro_centroids = {}
    macro_cohesion = {}
    macro_keywords = {}
    macro_labels = {}

    for pid in range(n_macros):
        member_fids = macro_members[pid]
        p_centroids = [facet_centroids[fid] for fid in member_fids]
        mean_c = np.mean(p_centroids, axis=0)
        macro_centroids[pid] = mean_c / (np.linalg.norm(mean_c) + 1e-9)

        if len(member_fids) > 1:
            member_matrix = np.vstack(p_centroids)
            sim_m = cosine_similarity(member_matrix)
            upper_tri = sim_m[np.triu_indices(len(member_fids), k=1)]
            macro_cohesion[pid] = float(np.mean(upper_tri))
        else:
            macro_cohesion[pid] = 1.0

        kw_freq = {}
        for fid in member_fids:
            for rank, w in enumerate(facet_keywords[fid]):
                kw_freq[w] = kw_freq.get(w, 0.0) + (1.0 / (rank + 1.0))
        sorted_kw = sorted(kw_freq.items(), key=lambda x: x[1], reverse=True)
        top_macro_kw = [w for w, _ in sorted_kw[:25]]
        macro_keywords[pid] = top_macro_kw
        distinct_m = []
        seen_stems = set()
        for w in top_macro_kw:
            stems = {get_token_stem(p) for p in w.lower().split()}
            if not (stems & seen_stems):
                distinct_m.append(w)
                seen_stems.update(stems)
            if len(distinct_m) == 3:
                break
        macro_labels[pid] = " / ".join(distinct_m if len(distinct_m) == 3 else top_macro_kw[:3]).title()

    # Nearest competing pillar distance
    macro_matrix = np.vstack([macro_centroids[p] for p in range(n_macros)])
    macro_sim_matrix = cosine_similarity(macro_matrix)
    macro_comp_dist = {}
    for pid in range(n_macros):
        other_sims = [macro_sim_matrix[pid, q] for q in range(n_macros) if q != pid]
        nearest_sim = max(other_sims) if other_sims else 0.0
        macro_comp_dist[pid] = round(float(1.0 - nearest_sim), 4)

    # 6. Continuous Multi-Label Scoring Engine on Modernist Space
    logger.info("Computing Center-Subtracted Affinities on Modernist Space...")
    norm_centered_macro = (macro_matrix - mod_corpus_mean) / np.maximum(
        1e-9, np.linalg.norm(macro_matrix - mod_corpus_mean, axis=-1, keepdims=True)
    )
    signed_macro_sim = norm_centered_emb @ norm_centered_macro.T
    macro_scores = np.clip(0.20 + 1.25 * signed_macro_sim, 0.0, 1.0)

    tau_macro = 0.10
    macro_probs = softmax(signed_macro_sim / tau_macro, axis=1)
    macro_entropy = -np.sum(macro_probs * np.log2(np.clip(macro_probs, 1e-12, 1.0)), axis=1)

    top2_macro_indices = np.argsort(-macro_scores, axis=1)[:, :2]
    primary_macro_ids = top2_macro_indices[:, 0]
    primary_macro_scores = np.take_along_axis(macro_scores, top2_macro_indices[:, 0:1], axis=1).squeeze()
    primary_macro_probs = np.take_along_axis(macro_probs, top2_macro_indices[:, 0:1], axis=1).squeeze()

    is_abstained_mod = primary_macro_scores < 0.45
    active_macro_counts_mod = np.sum(macro_scores >= 0.55, axis=1)

    isolated_abstained_count = int(np.sum(is_abstained_mod))
    isolated_abstained_pct = float(np.mean(is_abstained_mod) * 100.0)
    isolated_mean_entropy = float(np.mean(macro_entropy))

    logger.info("=" * 60)
    logger.info("ABLATION EXPERIMENT KEY RESULT:")
    logger.info("  Baseline Global Abstention on Modernist Poems: %.2f%% (%d poems)", baseline_abstained_pct, baseline_abstained_count)
    logger.info("  Isolated Modernist Abstention:                 %.2f%% (%d poems)", isolated_abstained_pct, isolated_abstained_count)
    logger.info("  Delta in Abstention Rate:                      %+.2f percentage points", isolated_abstained_pct - baseline_abstained_pct)
    logger.info("  Baseline Mean Entropy:                         %.4f", baseline_mean_entropy)
    logger.info("  Isolated Modernist Mean Entropy:               %.4f", isolated_mean_entropy)
    logger.info("=" * 60)

    # 7. Topic Coherence (Gensim C_v)
    logger.info("Computing Topic Coherence (C_v) for Modernist Model...")
    tokenizer = vectorizer_model.build_tokenizer()
    tokens = [tokenizer(doc.lower()) for doc in docs]
    dictionary = Dictionary(tokens)
    corpus = [dictionary.doc2bow(t) for t in tokens]

    facet_words_list = [facet_keywords[fid] for fid in active_facet_ids]
    facet_cv = compute_cv_coherence(facet_words_list, tokens, dictionary, corpus)

    macro_words_list = [macro_keywords[pid] for pid in range(n_macros)]
    macro_cv = compute_cv_coherence(macro_words_list, tokens, dictionary, corpus)

    logger.info("Modernist Tier 2 Facet Coherence (C_v): %.4f", facet_cv)
    logger.info("Modernist Tier 1 Macro Coherence (C_v): %.4f", macro_cv)

    # 8. Cross-Tabulation against Global Two-Tier Macro Pillars
    df_mod["isolated_macro_id"] = primary_macro_ids
    df_mod["isolated_macro_label"] = [macro_labels[pid] for pid in primary_macro_ids]
    df_mod["isolated_macro_score"] = np.round(primary_macro_scores, 4)
    df_mod["isolated_macro_prob"] = np.round(primary_macro_probs, 4)
    df_mod["isolated_macro_entropy"] = np.round(macro_entropy, 4)
    df_mod["isolated_is_abstained"] = is_abstained_mod

    crosswalk = pd.crosstab(
        df_mod["isolated_macro_label"],
        df_mod["primary_macro_title"],
        margins=True,
    )
    crosswalk.to_csv(output_dir / "modernist_vs_global_crosswalk.csv")

    # Author representation across isolated macros
    macro_catalog_rows = []
    for pid in range(n_macros):
        p_mask = primary_macro_ids == pid
        p_df = df_mod[p_mask]
        n_p = len(p_df)
        if n_p > 0:
            auth_vc = p_df["author"].value_counts()
            top_author = auth_vc.index[0]
            top_share = auth_vc.iloc[0] / n_p
            shares = auth_vc.values / n_p
            hhi = float(np.sum(shares**2))
            n_eff = float(1.0 / hhi)
            top_authors_str = ", ".join([f"{a} ({c})" for a, c in auth_vc.head(3).items()])
        else:
            top_author, top_share, hhi, n_eff, top_authors_str = "None", 0.0, 0.0, 0.0, ""

        macro_catalog_rows.append({
            "macro_id": pid,
            "macro_label": macro_labels[pid],
            "poems": n_p,
            "share_pct": round(100.0 * n_p / n_mod, 2),
            "facets_count": len(macro_members[pid]),
            "cohesion": round(macro_cohesion[pid], 4),
            "competing_distance": macro_comp_dist[pid],
            "top_author": top_author,
            "top_author_share": round(top_share, 4),
            "hhi": round(hhi, 4),
            "n_effective": round(n_eff, 2),
            "top_exemplar_authors": top_authors_str,
            "keywords": ", ".join(macro_keywords[pid][:12]),
        })

    macro_df = pd.DataFrame(macro_catalog_rows)
    macro_df.to_csv(output_dir / "modernist_macro_catalog.csv", index=False)
    pd.DataFrame(facet_catalog_rows).to_csv(output_dir / "modernist_facet_catalog.csv", index=False)

    # Save detailed assignment parquet
    df_mod.to_parquet(output_dir / "modernist_ablation_assignments.parquet", compression="zstd")

    # 9. Save Complete Metrics JSON
    metrics = {
        "experiment": "Targeted Modernism-Only Two-Tier Clustering Ablation (1900-1929)",
        "sample_size": n_mod,
        "authors_count": int(n_authors_mod),
        "coherence": {
            "tier1_macro_cv": round(macro_cv, 4),
            "tier2_facet_cv": round(facet_cv, 4),
        },
        "baseline_global_on_modernist": {
            "abstained_poems": baseline_abstained_count,
            "abstained_pct": round(baseline_abstained_pct, 2),
            "mean_macro_entropy": round(baseline_mean_entropy, 4),
        },
        "isolated_modernist_two_tier": {
            "active_facets": n_facets,
            "active_macros": n_macros,
            "abstained_poems": isolated_abstained_count,
            "abstained_pct": round(isolated_abstained_pct, 2),
            "mean_macro_entropy": round(isolated_mean_entropy, 4),
            "mean_cohesion": round(float(np.mean(list(macro_cohesion.values()))), 4),
            "mean_competing_distance": round(float(np.mean(list(macro_comp_dist.values()))), 4),
        },
        "threshold_sweep": sweep_results,
        "macro_pillars": macro_catalog_rows,
    }

    with open(output_dir / "modernist_clustering_metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    logger.info("Saved all ablation deliverables to %s in %.2f seconds.", output_dir, time.time() - t_start)
    return metrics


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--distance-cut", type=float, default=0.60)
    parser.add_argument("--min-cluster-size", type=int, default=25)
    args = parser.parse_args()

    run_modernist_ablation(
        distance_threshold=args.distance_cut,
        min_cluster_size=args.min_cluster_size,
    )
