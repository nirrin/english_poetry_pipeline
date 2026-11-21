#!/usr/bin/env python3
"""Execute Two-Tier Topic Discovery with Macro Pillars and Detailed Topics on parsed_poems.parquet.

Architecture (Alternative A):
  1. Dense contextual embeddings (all-MiniLM-L6-v2) on CUDA.
  2. Tier 2: Unsupervised Granular Discovery (UMAP + Leaf HDBSCAN + BM25 c-TF-IDF + Poetic Stopwords).
  3. Semantic Outlier Reduction (embeddings strategy, threshold=0.50).
  4. Tier 1: Mathematical Hierarchical Agglomeration (Centroid Average Cosine Linkage -> 12 Macro Pillars).
  5. Continuous Multi-Label Scoring Engine (center-subtracted affinities, dual thresholds 0.45 / 0.55).
  6. Diagnostic Statistical Reflection Suite (Author HHI, Redundancy r > 0.65, Decadal Trajectories).
  7. Quantitative Coherence Evaluation (Gensim C_v for both Tier 2 Facets and Tier 1 Pillars).
  8. Model Serialization (safetensors) and Complete Parquet/CSV Deliverables.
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
from sklearn.metrics.pairwise import cosine_distances, cosine_similarity
import torch
from sentence_transformers import SentenceTransformer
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
logger = logging.getLogger("two_tier_discovery")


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
}


def get_token_stem(tok: str) -> str:
    """Return consolidated semantic stem for poetic vocabulary to prevent keyword redundancy."""
    t = tok.lower()
    return STEM_SYNONYMS.get(t, t.rstrip("s"))


class CleanCountVectorizer(CountVectorizer):
    """CountVectorizer that filters out repeated-unigram bigrams (e.g. 'love love', 'dream dream')."""
    def build_analyzer(self):
        analyzer = super().build_analyzer()
        def clean_analyze(doc):
            tokens = analyzer(doc)
            return [t for t in tokens if len(t.split()) != 2 or t.split()[0] != t.split()[1]]
        return clean_analyze


SCHOLARLY_MACRO_TITLES: dict[int, str] = {
    0: "Chivalric Romance, Epic Myth & Narrative Saga",
    1: "Dialect, Oral Ballad & Vernacular Monologue",
    2: "War, Liberty, Abolition & Pioneer Spirit",
    3: "Italian Renaissance Verse Tragedy & Mythic Drama",
    4: "Realist Epitaphs & Victorian Social Satire",
    5: "Seasonal Pastoral, Orchards & Arboreal Lyric",
    6: "Nocturne, Cosmos, Mountain Sublime & Waterways",
    7: "Oceanic Voyages & Pelagic Maritime",
    8: "Aesthetic Personas, Decadence & Theatrical Portraiture",
    9: "Romantic Passion, Roses & Aesthetic Lyricism",
    10: "Elegiac Mourning, Faith & Memento Mori",
    11: "Avian Lyric, Harmonious Music & Choral Hymns",
    12: "Sacred Devotion, Italianate Sonnets & Calvary Faith",
}


def extract_decade(year_str: str | None) -> str:
    """Parse publication year string to decadal bin (e.g. '1828' -> '1820s')."""
    if not year_str or not isinstance(year_str, str):
        return "Unknown"
    digits = "".join([c for c in year_str[:4] if c.isdigit()])
    if len(digits) == 4:
        y = int(digits)
        dec = (y // 10) * 10
        return f"{dec}s"
    return "Unknown"


def compute_cv_coherence(
    topic_words: list[list[str]],
    tokens: list[list[str]],
    dictionary: Dictionary,
    corpus: list,
) -> float:
    """Calculate C_v topic coherence score using Gensim."""
    if not topic_words:
        return 0.0
    valid_words = []
    for words in topic_words:
        w_filtered = [w for w in words if w in dictionary.token2id]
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parquet", type=Path, default=Path("data/corpus/parsed_poems.parquet"))
    parser.add_argument("--cache-dir", type=Path, default=Path("data/cache"))
    parser.add_argument("--models-dir", type=Path, default=Path("models/poetry_two_tier_safetensors"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/topics"))
    parser.add_argument("--metrics-json", type=Path, default=Path("outputs/topic_discovery/two_tier_metrics.json"))
    parser.add_argument("--device", type=str, default="cuda" if torch.cuda.is_available() else "cpu")
    parser.add_argument("--random-state", type=int, default=42)
    parser.add_argument("--n-neighbors", type=int, default=25)
    parser.add_argument("--n-components", type=int, default=5)
    parser.add_argument("--min-dist", type=float, default=0.0)
    parser.add_argument("--min-cluster-size", type=int, default=30)
    parser.add_argument("--min-samples", type=int, default=2)
    parser.add_argument("--target-macro-pillars", type=int, default=12)
    parser.add_argument("--distance-threshold", type=float, default=0.61, help="Natural distance threshold cut on centered centroids (default: 0.61 for peak silhouette in 1024D Jina-v3 space)")
    parser.add_argument("--outlier-threshold", type=float, default=0.50)
    parser.add_argument(
        "--embeddings-path",
        type=Path,
        default=None,
        help="Path to precomputed embeddings npy file (defaults to cache_dir / parsed_poems_embeddings.npy)",
    )
    parser.add_argument(
        "--embedding-model-name",
        type=str,
        default="all-MiniLM-L6-v2",
        help="Embedding model identifier for metadata and computing missing embeddings",
    )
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
    df["decade"] = df["first_publication_year"].apply(extract_decade)

    # 2. Embedding generation or loading
    embeddings_path = (
        args.embeddings_path
        if args.embeddings_path is not None
        else (args.cache_dir / "parsed_poems_embeddings.npy")
    )
    embedding_model_name = args.embedding_model_name
    if embeddings_path.exists():
        logger.info("Found cached embeddings at %s. Loading...", embeddings_path)
        embeddings = np.load(embeddings_path)
        logger.info("Loaded embeddings with shape: %s", embeddings.shape)
        embedding_model = None
    else:
        logger.info("Initializing SentenceTransformer('%s') on %s ...", embedding_model_name, args.device)
        embedding_model = SentenceTransformer(embedding_model_name, device=args.device, trust_remote_code=True)
        embedding_model.max_seq_length = 8192
        logger.info("Encoding %d poems using %s...", len(docs), args.device)
        t0 = time.time()
        embeddings = embedding_model.encode(
            docs,
            batch_size=64,
            show_progress_bar=True,
            normalize_embeddings=True,
        )
        np.save(embeddings_path, embeddings)
        logger.info("Computed and cached embeddings in %.2f seconds.", time.time() - t0)

    # 3. Fit Tier 2: Detailed Topics (Granular Facets)
    logger.info("Fitting Tier 2 Granular Discovery (UMAP + Leaf HDBSCAN + BM25 c-TF-IDF)...")
    umap_model = UMAP(
        n_neighbors=args.n_neighbors,
        n_components=args.n_components,
        min_dist=args.min_dist,
        metric="cosine",
        random_state=args.random_state,
    )
    hdbscan_model = HDBSCAN(
        min_cluster_size=args.min_cluster_size,
        min_samples=args.min_samples,
        metric="euclidean",
        cluster_selection_method="leaf",
        prediction_data=True,
    )

    EDITORIAL_STOPWORDS = [
        "published", "posthumous", "poetical", "works", "composed", "printed",
        "fragment", "fragments", "translation", "translated", "preface", "note",
        "notes", "author", "rhodes", "poem", "poems", "verse", "verses", "page",
        "vol", "volume", "anthology", "gutenberg", "ebook",
        # Conversational discourse fillers & single-poem refrains
        "quite", "just", "got", "thing", "things", "sort", "much", "well",
        "head", "make", "sir", "leo", "bobs", "thomas",
        # Cognitive verbs & spatial filler words (suppress non-thematic anchors like 'think')
        "think", "thought", "thoughts", "way", "ways", "town", "let", "lean",
        "look", "looked", "saw", "seen", "feel", "felt", "hear", "heard",
        "tell", "told", "came", "went", "come", "turn", "turned",
        "wish", "wishes", "wished", "want", "wants", "wanted", "says", "best",
    ]
    combined_stopwords = sorted(list(text.ENGLISH_STOP_WORDS.union(POETIC_STOPWORDS).union(EDITORIAL_STOPWORDS)))
    vectorizer_model = CleanCountVectorizer(
        stop_words=combined_stopwords,
        token_pattern=r"(?u)\b[a-zA-Z]{3,}\b",
        ngram_range=(1, 2),
        min_df=2,
    )
    ctfidf_model = ClassTfidfTransformer(bm25_weighting=True, reduce_frequent_words=True)

    topic_model = BERTopic(
        embedding_model=embedding_model,
        umap_model=umap_model,
        hdbscan_model=hdbscan_model,
        vectorizer_model=vectorizer_model,
        ctfidf_model=ctfidf_model,
        calculate_probabilities=False,
        verbose=False,
    )

    t0 = time.time()
    raw_detailed_topics, _ = topic_model.fit_transform(docs, embeddings=embeddings)
    logger.info("Initial Tier 2 clustering fit completed in %.2f s.", time.time() - t0)

    # Outlier reduction
    raw_outlier_count = sum(1 for t in raw_detailed_topics if t == -1)
    logger.info("Initial Tier 2: %d outliers (%.2f%%)", raw_outlier_count, 100 * raw_outlier_count / len(docs))
    if raw_outlier_count > 0:
        logger.info("Applying Outlier Reduction (threshold=%.2f)...", args.outlier_threshold)
        detailed_topics = topic_model.reduce_outliers(
            docs,
            raw_detailed_topics,
            strategy="embeddings",
            embeddings=embeddings,
            threshold=args.outlier_threshold,
        )
        topic_model.update_topics(
            docs,
            topics=detailed_topics,
            vectorizer_model=vectorizer_model,
            ctfidf_model=ctfidf_model,
        )
    else:
        detailed_topics = raw_detailed_topics

    detailed_info = topic_model.get_topic_info()
    active_facet_ids = sorted([t for t in detailed_info["Topic"].tolist() if t != -1])
    n_facets = len(active_facet_ids)
    remaining_outliers = sum(1 for t in detailed_topics if t == -1)
    logger.info("Tier 2 Granular Facets: %d active topics, %d remaining outliers (%.2f%%)",
                n_facets, remaining_outliers, 100 * remaining_outliers / len(docs))

    # Extract top keywords and labels for each detailed facet
    facet_keywords = {}
    facet_labels = {}
    for fid in active_facet_ids:
        words_probs = topic_model.get_topic(fid)
        words = [w for w, _ in words_probs[:20] if w]
        facet_keywords[fid] = words
        distinct_f_words = []
        seen_f_stems = set()
        for w in words:
            stems = {get_token_stem(p) for p in w.lower().split()}
            if not (stems & seen_f_stems):
                distinct_f_words.append(w)
                seen_f_stems.update(stems)
            if len(distinct_f_words) == 3:
                break
        facet_labels[fid] = " / ".join(distinct_f_words if len(distinct_f_words) == 3 else words[:3]).title()

    # 4. Compute Facet Centroids
    logger.info("Computing normalized centroids for all %d Tier 2 granular facets...", n_facets)
    raw_centroids = []
    for fid in active_facet_ids:
        indices = [i for i, t in enumerate(detailed_topics) if t == fid]
        if indices:
            centroid = np.mean(embeddings[indices], axis=0)
            raw_centroids.append(centroid / (np.linalg.norm(centroid) + 1e-9))
        else:
            raw_centroids.append(np.zeros(embeddings.shape[1], dtype=np.float32))
    raw_matrix = np.vstack(raw_centroids)

    # Refine centroids with complete corpus affinity to incorporate boundary poems
    corpus_mean = np.mean(embeddings, axis=0, keepdims=True)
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
        if len(indices) > 0:
            c = np.mean(embeddings[indices], axis=0)
            facet_centroids[fid] = c / (np.linalg.norm(c) + 1e-9)
        else:
            facet_centroids[fid] = raw_centroids[i]

    # 5. Tier 1: Mathematical Hierarchical Agglomeration (Centered Average Linkage + Natural Distance Cut d_cut = 0.61)
    centroid_matrix = np.vstack([facet_centroids[fid] for fid in active_facet_ids])
    corpus_mean = np.mean(embeddings, axis=0, keepdims=True)
    centered_facet_centroids = (centroid_matrix - corpus_mean) / np.maximum(
        1e-9, np.linalg.norm(centroid_matrix - corpus_mean, axis=-1, keepdims=True)
    )
    dist_matrix = cosine_distances(centered_facet_centroids)
    np.fill_diagonal(dist_matrix, 0.0)

    condensed_dist = squareform(dist_matrix, checks=False)
    linkage_mat = linkage(condensed_dist, method="average")

    if args.distance_threshold is not None and args.distance_threshold > 0:
        logger.info("Applying Natural Distance Threshold Cut (d_cut = %.2f) on Centered Centroids...", args.distance_threshold)
        cluster_assignments = fcluster(
            linkage_mat,
            t=args.distance_threshold,
            criterion="distance",
        )
    else:
        logger.info("Performing Mathematical Hierarchical Agglomeration with maxclust = %d...", args.target_macro_pillars)
        cluster_assignments = fcluster(
            linkage_mat,
            t=args.target_macro_pillars,
            criterion="maxclust",
        )

    unique_macro_ids = sorted(list(set(cluster_assignments)))
    macro_id_map = {c: idx for idx, c in enumerate(unique_macro_ids)}
    facet_to_macro = {active_facet_ids[idx]: macro_id_map[cluster_assignments[idx]] for idx in range(n_facets)}

    # Build Macro Pillars
    n_macros = len(unique_macro_ids)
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

        # Intra-pillar cohesion: mean pairwise cosine similarity between constituent facets
        if len(member_fids) > 1:
            member_matrix = np.vstack(p_centroids)
            sim_m = cosine_similarity(member_matrix)
            upper_tri = sim_m[np.triu_indices(len(member_fids), k=1)]
            macro_cohesion[pid] = float(np.mean(upper_tri))
        else:
            macro_cohesion[pid] = 1.0

        # Combine keywords from constituent facets, ranked by recurrence and prominence
        kw_freq = {}
        for fid in member_fids:
            for rank, w in enumerate(facet_keywords[fid]):
                kw_freq[w] = kw_freq.get(w, 0.0) + (1.0 / (rank + 1.0))
        sorted_kw = sorted(kw_freq.items(), key=lambda x: x[1], reverse=True)
        top_macro_kw = [w for w, _ in sorted_kw[:25]]
        macro_keywords[pid] = top_macro_kw
        distinct_m_words = []
        seen_m_stems = set()
        for w in top_macro_kw:
            stems = {get_token_stem(p) for p in w.lower().split()}
            if not (stems & seen_m_stems):
                distinct_m_words.append(w)
                seen_m_stems.update(stems)
            if len(distinct_m_words) == 3:
                break
        macro_labels[pid] = " / ".join(distinct_m_words if len(distinct_m_words) == 3 else top_macro_kw[:3]).title()

    # Nearest competing pillar distance
    macro_matrix = np.vstack([macro_centroids[p] for p in range(n_macros)])
    macro_sim_matrix = cosine_similarity(macro_matrix)
    macro_comp_dist = {}
    for pid in range(n_macros):
        other_sims = [macro_sim_matrix[pid, q] for q in range(n_macros) if q != pid]
        nearest_sim = max(other_sims) if other_sims else 0.0
        macro_comp_dist[pid] = round(float(1.0 - nearest_sim), 4)

    logger.info("Tier 1 Agglomeration constructed %d Macro Pillars.", n_macros)
    for pid in range(n_macros):
        logger.info("  Macro %d: '%s' (%d facets, Cohesion=%.3f, CompDist=%.3f)",
                    pid, macro_labels[pid], len(macro_members[pid]), macro_cohesion[pid], macro_comp_dist[pid])

    # 6. Continuous Multi-Label Scoring Engine (Isotropic Center-Subtraction)
    logger.info("Computing Center-Subtracted Continuous Thematic Affinities...")
    corpus_mean = np.mean(embeddings, axis=0, keepdims=True)
    norm_centered_emb = (embeddings - corpus_mean) / np.maximum(
        1e-9, np.linalg.norm(embeddings - corpus_mean, axis=-1, keepdims=True)
    )

    norm_centered_macro = (macro_matrix - corpus_mean) / np.maximum(
        1e-9, np.linalg.norm(macro_matrix - corpus_mean, axis=-1, keepdims=True)
    )

    signed_macro_sim = norm_centered_emb @ norm_centered_macro.T
    macro_scores = np.clip(0.20 + 1.25 * signed_macro_sim, 0.0, 1.0)

    # Granular facet affinities
    facet_matrix = np.vstack([facet_centroids[fid] for fid in active_facet_ids])
    norm_centered_facets = (facet_matrix - corpus_mean) / np.maximum(
        1e-9, np.linalg.norm(facet_matrix - corpus_mean, axis=-1, keepdims=True)
    )
    signed_facet_sim = norm_centered_emb @ norm_centered_facets.T
    facet_scores = np.clip(0.20 + 1.25 * signed_facet_sim, 0.0, 1.0)

    # Calibrated Probability Distributions via Softmax Temperature Scaling
    tau_macro = 0.10
    tau_facet = 0.08
    macro_probs = softmax(signed_macro_sim / tau_macro, axis=1)
    facet_probs = softmax(signed_facet_sim / tau_facet, axis=1)

    macro_prior_probs = np.mean(macro_probs, axis=0)
    facet_prior_probs = np.mean(facet_probs, axis=0)

    # Rank Primary & Secondary Macro Pillars
    top2_macro_indices = np.argsort(-macro_scores, axis=1)[:, :2]
    primary_macro_ids = top2_macro_indices[:, 0]
    secondary_macro_ids = top2_macro_indices[:, 1]
    primary_macro_scores = np.take_along_axis(macro_scores, top2_macro_indices[:, 0:1], axis=1).squeeze()
    secondary_macro_scores = np.take_along_axis(macro_scores, top2_macro_indices[:, 1:2], axis=1).squeeze()

    primary_macro_probs = np.take_along_axis(macro_probs, top2_macro_indices[:, 0:1], axis=1).squeeze()
    secondary_macro_probs = np.take_along_axis(macro_probs, top2_macro_indices[:, 1:2], axis=1).squeeze()
    macro_entropy = -np.sum(macro_probs * np.log2(np.clip(macro_probs, 1e-12, 1.0)), axis=1)

    active_macro_counts = np.sum(macro_scores >= 0.55, axis=1)
    is_abstained = primary_macro_scores < 0.45

    # Rank Primary & Secondary Detailed Facets
    top2_facet_indices = np.argsort(-facet_scores, axis=1)[:, :2]
    primary_facet_ids = [active_facet_ids[idx] for idx in top2_facet_indices[:, 0]]
    secondary_facet_ids = [active_facet_ids[idx] for idx in top2_facet_indices[:, 1]]
    primary_facet_scores = np.take_along_axis(facet_scores, top2_facet_indices[:, 0:1], axis=1).squeeze()
    secondary_facet_scores = np.take_along_axis(facet_scores, top2_facet_indices[:, 1:2], axis=1).squeeze()

    primary_facet_probs = np.take_along_axis(facet_probs, top2_facet_indices[:, 0:1], axis=1).squeeze()
    secondary_facet_probs = np.take_along_axis(facet_probs, top2_facet_indices[:, 1:2], axis=1).squeeze()

    # Compute Conditional Facet Probability within Primary Macro Pillar
    conditional_facet_probs = []
    for i in range(len(docs)):
        p_macro = primary_macro_ids[i]
        member_fids = macro_members[p_macro]
        if len(member_fids) == 1:
            conditional_facet_probs.append(1.0)
        else:
            m_indices = [active_facet_ids.index(f) for f in member_fids]
            m_sims = signed_facet_sim[i, m_indices]
            cond_softmax = softmax(m_sims / tau_facet)
            p_fid = primary_facet_ids[i]
            if p_fid in member_fids:
                idx_in_m = member_fids.index(p_fid)
                conditional_facet_probs.append(float(cond_softmax[idx_in_m]))
            else:
                conditional_facet_probs.append(float(np.max(cond_softmax)))
    conditional_facet_probs = np.array(conditional_facet_probs, dtype=np.float32)
    secondary_facet_ids = [active_facet_ids[idx] for idx in top2_facet_indices[:, 1]]
    primary_facet_scores = np.take_along_axis(facet_scores, top2_facet_indices[:, 0:1], axis=1).squeeze()
    secondary_facet_scores = np.take_along_axis(facet_scores, top2_facet_indices[:, 1:2], axis=1).squeeze()

    # 7. Diagnostic Reflection Suite
    logger.info("Executing Diagnostic Reflection Suite...")

    # A. Author Capture Audit (HHI & N_effective)
    author_counts_macro = {}
    macro_author_metrics = []
    for pid in range(n_macros):
        p_mask = primary_macro_ids == pid
        p_df = df[p_mask]
        n_p = len(p_df)
        if n_p > 0:
            auth_vc = p_df["author"].value_counts()
            top_author = auth_vc.index[0]
            top_share = auth_vc.iloc[0] / n_p
            shares = auth_vc.values / n_p
            hhi = float(np.sum(shares**2))
            n_eff = float(1.0 / hhi)
        else:
            top_author = "None"
            top_share = 0.0
            hhi = 0.0
            n_eff = 0.0

        is_captured = bool(top_share > 0.35 and n_eff < 2.0 and n_p >= 10)
        macro_author_metrics.append({
            "pillar_id": pid,
            "title": SCHOLARLY_MACRO_TITLES.get(pid, f"Macro Pillar {pid}: {macro_labels.get(pid, '')}"),
            "keywords": macro_labels[pid],
            "poems": n_p,
            "top_author": top_author,
            "top_author_share": round(float(top_share), 4),
            "hhi": round(float(hhi), 4),
            "n_effective": round(float(n_eff), 2),
            "is_author_captured": is_captured,
        })

    # B. Semantic Redundancy Audit across Macro Pillars (r > 0.65)
    macro_redundancy_pairs = []
    for i in range(n_macros):
        for j in range(i + 1, n_macros):
            r = float(macro_sim_matrix[i, j])
            if r > 0.65:
                macro_redundancy_pairs.append({
                    "pillar_i": i,
                    "title_i": SCHOLARLY_MACRO_TITLES.get(i, f"Macro Pillar {i}"),
                    "pillar_j": j,
                    "title_j": SCHOLARLY_MACRO_TITLES.get(j, f"Macro Pillar {j}"),
                    "cosine_similarity": round(r, 4),
                })
    logger.info("Semantic Redundancy Audit: %d pairs exceeded r > 0.65", len(macro_redundancy_pairs))

    # C. Decadal Trajectories & Relative Enrichment
    decades_sorted = sorted([d for d in df["decade"].unique() if d != "Unknown"])
    decadal_trends = []
    corpus_dec_counts = df["decade"].value_counts()
    total_valid_dec = sum(corpus_dec_counts[d] for d in decades_sorted)

    for pid in range(n_macros):
        p_mask = (primary_macro_ids == pid) & (df["decade"] != "Unknown")
        p_dec_counts = df[p_mask]["decade"].value_counts()
        n_p_dec = len(df[p_mask])

        dec_row = {
            "pillar_id": pid,
            "title": SCHOLARLY_MACRO_TITLES.get(pid, f"Macro Pillar {pid}: {macro_labels.get(pid, '')}"),
            "keywords": macro_labels[pid],
            "total_poems": int(np.sum(primary_macro_ids == pid)),
        }
        for d in decades_sorted:
            c_kd = p_dec_counts.get(d, 0)
            pct = (c_kd / n_p_dec * 100.0) if n_p_dec > 0 else 0.0
            dec_row[f"pct_{d}"] = round(pct, 2)

            # Compute Relative Enrichment Lift R_{k, d}
            p_d_given_k = (c_kd / n_p_dec) if n_p_dec > 0 else 0.0
            p_d = (corpus_dec_counts.get(d, 0) / total_valid_dec) if total_valid_dec > 0 else 0.0
            lift = (p_d_given_k / p_d) if p_d > 0 else 0.0
            dec_row[f"lift_{d}"] = round(lift, 2)

        decadal_trends.append(dec_row)
    decadal_trends_df = pd.DataFrame(decadal_trends)

    # 8. Quantitative Evaluation: Gensim C_v Topic Coherence
    logger.info("Computing Gensim C_v Coherence for both Detailed Facets and Macro Pillars...")
    tokenizer = vectorizer_model.build_tokenizer()
    tokens = [tokenizer(doc.lower()) for doc in docs]
    dictionary = Dictionary(tokens)
    corpus = [dictionary.doc2bow(t) for t in tokens]

    facet_words_list = [facet_keywords[fid] for fid in active_facet_ids]
    facet_cv = compute_cv_coherence(facet_words_list, tokens, dictionary, corpus)
    logger.info("Tier 2 Granular Facets C_v Coherence: %.4f", facet_cv)

    macro_words_list = [macro_keywords[pid] for pid in range(n_macros)]
    macro_cv = compute_cv_coherence(macro_words_list, tokens, dictionary, corpus)
    logger.info("Tier 1 Macro Pillars C_v Coherence: %.4f", macro_cv)

    # 9. Model Serialization with safetensors
    logger.info("Serializing model to %s ...", args.models_dir)
    topic_model.save(str(args.models_dir), serialization="safetensors", save_embedding_model=False)

    # 10. Build and Export Topic Catalogs & Hierarchy Crosswalk
    # A. Macro Catalog
    macro_catalog_rows = []
    for pid in range(n_macros):
        member_fids = macro_members[pid]
        p_mask = primary_macro_ids == pid
        p_poems = int(np.sum(p_mask))
        mean_p = float(np.mean(primary_macro_probs[p_mask])) if p_poems > 0 else 0.0
        macro_catalog_rows.append({
            "macro_id": pid,
            "macro_title": SCHOLARLY_MACRO_TITLES.get(pid, f"Macro Pillar {pid}: {macro_labels.get(pid, '')}"),
            "macro_keywords_summary": macro_labels[pid],
            "poem_count": p_poems,
            "percentage": round(100.0 * p_poems / len(docs), 2),
            "corpus_prior_probability": round(float(macro_prior_probs[pid]), 4),
            "mean_primary_probability": round(mean_p, 4),
            "cohesion_score": round(macro_cohesion[pid], 4),
            "nearest_competing_distance": macro_comp_dist[pid],
            "member_facet_count": len(member_fids),
            "top_keywords": ", ".join(macro_keywords[pid]),
            "member_facet_ids": ", ".join(map(str, member_fids)),
        })
    macro_catalog_df = pd.DataFrame(macro_catalog_rows)
    macro_catalog_path = args.output_dir / "two_tier_macro_catalog.csv"
    macro_catalog_df.to_csv(macro_catalog_path, index=False)
    logger.info("Saved Macro Catalog to %s", macro_catalog_path)

    # B. Detailed Facet Catalog
    facet_catalog_rows = []
    for fid in active_facet_ids:
        pid = facet_to_macro[fid]
        f_idx = active_facet_ids.index(fid)
        f_poems = int(sum(1 for t in detailed_topics if t == fid))
        member_fids = macro_members[pid]
        member_indices = [active_facet_ids.index(f) for f in member_fids]
        cond_prior = float(facet_prior_probs[f_idx] / np.sum(facet_prior_probs[member_indices]))
        f_mask = np.array(primary_facet_ids) == fid
        mean_fp = float(np.mean(primary_facet_probs[f_mask])) if np.sum(f_mask) > 0 else 0.0
        facet_catalog_rows.append({
            "facet_id": fid,
            "facet_label": facet_labels[fid],
            "parent_macro_id": pid,
            "parent_macro_title": SCHOLARLY_MACRO_TITLES.get(pid, f"Macro Pillar {pid}: {macro_labels.get(pid, '')}"),
            "parent_macro_keywords": macro_labels[pid],
            "poem_count": f_poems,
            "percentage": round(100.0 * f_poems / len(docs), 2),
            "corpus_prior_probability": round(float(facet_prior_probs[f_idx]), 4),
            "conditional_probability_in_macro": round(cond_prior, 4),
            "mean_primary_probability": round(mean_fp, 4),
            "top_keywords": ", ".join(facet_keywords[fid]),
        })
    facet_catalog_df = pd.DataFrame(facet_catalog_rows)
    facet_catalog_path = args.output_dir / "two_tier_detailed_catalog.csv"
    facet_catalog_df.to_csv(facet_catalog_path, index=False)
    logger.info("Saved Detailed Facet Catalog to %s", facet_catalog_path)

    # C. Hierarchy Crosswalk
    crosswalk_rows = []
    for fid in active_facet_ids:
        pid = facet_to_macro[fid]
        f_idx = active_facet_ids.index(fid)
        member_fids = macro_members[pid]
        member_indices = [active_facet_ids.index(f) for f in member_fids]
        cond_prior = float(facet_prior_probs[f_idx] / np.sum(facet_prior_probs[member_indices]))
        crosswalk_rows.append({
            "facet_id": fid,
            "facet_label": facet_labels[fid],
            "parent_macro_id": pid,
            "parent_macro_title": SCHOLARLY_MACRO_TITLES.get(pid, f"Macro Pillar {pid}: {macro_labels.get(pid, '')}"),
            "parent_macro_keywords": macro_labels[pid],
            "facet_poem_count": int(sum(1 for t in detailed_topics if t == fid)),
            "facet_corpus_probability": round(float(facet_prior_probs[f_idx]), 4),
            "conditional_probability_in_macro": round(cond_prior, 4),
            "parent_macro_probability": round(float(macro_prior_probs[pid]), 4),
            "parent_cohesion": round(macro_cohesion[pid], 4),
            "parent_comp_distance": macro_comp_dist[pid],
        })
    crosswalk_df = pd.DataFrame(crosswalk_rows)
    crosswalk_path = args.output_dir / "two_tier_hierarchy_crosswalk.csv"
    crosswalk_df.to_csv(crosswalk_path, index=False)
    logger.info("Saved Hierarchy Crosswalk to %s", crosswalk_path)

    # D. Save Decadal Trends
    trends_path = args.output_dir / "two_tier_decadal_trends.csv"
    decadal_trends_df.to_csv(trends_path, index=False)
    logger.info("Saved Decadal Trends to %s", trends_path)

    # E. Tier 1.5 Sub-Macro Architecture Decomposition (All 13 Macros)
    all_submacros_def = [
        # Macro 0
        {"submacro_id": "M0.A", "parent_macro_id": 0, "submacro_title": "Chivalric Romance, Heroic Epic & Ballad Saga", "facet_ids": [1, 8, 9], "key_exemplars": "Sir Walter Scott (Marmion), William Morris (Sigurd the Volsung), chivalric battle balladry"},
        {"submacro_id": "M0.B", "parent_macro_id": 0, "submacro_title": "Classical Hellenic Myth, Romantic Idealism & Celestial Odes", "facet_ids": [22, 33], "key_exemplars": "John Keats (Endymion), P. B. Shelley (Prometheus Unbound / Celestial Vision)"},
        {"submacro_id": "M0.C", "parent_macro_id": 0, "submacro_title": "Victorian Verse Novel & Dramatic Persona", "facet_ids": [26, 28, 38], "key_exemplars": "Elizabeth Barrett Browning (Aurora Leigh), Shelley (Panthea), narrative verse monologues"},
        # Macro 1
        {"submacro_id": "M1.A", "parent_macro_id": 1, "submacro_title": "Colloquial Dramatic Monologue", "facet_ids": [0], "key_exemplars": "Robert Frost, Thomas Hood, Victorian dramatic monologues"},
        {"submacro_id": "M1.B", "parent_macro_id": 1, "submacro_title": "African-American Folk Dialect", "facet_ids": [4], "key_exemplars": "Paul Laurence Dunbar (Lyrics of Lowly Life), dialect narratives"},
        {"submacro_id": "M1.C", "parent_macro_id": 1, "submacro_title": "Barrack-Room Soldier Balladry", "facet_ids": [25], "key_exemplars": "Rudyard Kipling (Barrack-Room Ballads), cockney slang, army verses"},
        # Macro 2
        {"submacro_id": "M2.A", "parent_macro_id": 2, "submacro_title": "Abolition, Freedom & Pioneer Spirit", "facet_ids": [10], "key_exemplars": "John Greenleaf Whittier (Voices of Freedom), Walt Whitman (Pioneers! O Pioneers!)"},
        {"submacro_id": "M2.B", "parent_macro_id": 2, "submacro_title": "Martial Conflict & Battlefield Balladry", "facet_ids": [12], "key_exemplars": "Felicia Hemans, William Wordsworth, martial ballads"},
        # Macro 3
        {"submacro_id": "M3.A", "parent_macro_id": 3, "submacro_title": "Classical Verse Drama & Mythic Tragedy", "facet_ids": [14], "key_exemplars": "Percy Bysshe Shelley (The Cenci), Matthew Arnold (Sohrab and Rustum)"},
        # Macro 4
        {"submacro_id": "M4.A", "parent_macro_id": 4, "submacro_title": "Midwestern Cemetery Realism & Epitaphs", "facet_ids": [6], "key_exemplars": "Edgar Lee Masters (Spoon River Anthology), gravestone realism"},
        {"submacro_id": "M4.B", "parent_macro_id": 4, "submacro_title": "Victorian Nonsense & Social Satire", "facet_ids": [7], "key_exemplars": "Edward Lear (Book of Nonsense), Emily Dickinson, Victorian society rhymes"},
        # Macro 5
        {"submacro_id": "M5.A", "parent_macro_id": 5, "submacro_title": "Seasonal Rural Cycle & Harvest", "facet_ids": [2, 37], "key_exemplars": "John Keats (To Autumn), Robert Frost, seasonal farm lyrics"},
        {"submacro_id": "M5.B", "parent_macro_id": 5, "submacro_title": "Arboreal Birdsong & Orchard Reverie", "facet_ids": [29, 34], "key_exemplars": "Christina Rossetti, Emily Dickinson, orchard lyrics"},
        # Macro 6
        {"submacro_id": "M6.A", "parent_macro_id": 6, "submacro_title": "Celestial Night, Starlight & Infinity", "facet_ids": [5, 30], "key_exemplars": "Sara Teasdale (Stars), Percy Bysshe Shelley (The Cloud), celestial nocturnes"},
        {"submacro_id": "M6.B", "parent_macro_id": 6, "submacro_title": "Oneiric Visions & Shadowy Twilight", "facet_ids": [20, 43], "key_exemplars": "W. B. Yeats (Aedh Wishes for the Cloths of Heaven), Walter de la Mare"},
        {"submacro_id": "M6.C", "parent_macro_id": 6, "submacro_title": "Mountain Sublime & River Waterways", "facet_ids": [39, 40], "key_exemplars": "Percy Bysshe Shelley (Mont Blanc), S. T. Coleridge, mountain and river odes"},
        # Macro 7
        {"submacro_id": "M7.A", "parent_macro_id": 7, "submacro_title": "Pelagic Maritime & Ocean Voyages", "facet_ids": [3], "key_exemplars": "Walt Whitman (Sea-Drift / Out of the Cradle), sea chanteys, coastal lyrics"},
        # Macro 8
        {"submacro_id": "M8.A", "parent_macro_id": 8, "submacro_title": "Sunlit Youth & Familial Portraiture", "facet_ids": [32], "key_exemplars": "Austin Dobson, Coventry Patmore, Victorian domestic portraits"},
        {"submacro_id": "M8.B", "parent_macro_id": 8, "submacro_title": "Decadent Ornamental Aestheticism", "facet_ids": [36], "key_exemplars": "Edgar Allan Poe (Eulalie), Arthur Symons, aesthetic decadence"},
        {"submacro_id": "M8.C", "parent_macro_id": 8, "submacro_title": "Bohemian Pierrot & Theatrical Harlequinade", "facet_ids": [42], "key_exemplars": "Ernest Dowson (The Pierrot of the Minute), Arthur Symons, 1890s bohemian verses"},
        # Macro 9
        {"submacro_id": "M9.A", "parent_macro_id": 9, "submacro_title": "Romantic Passion & Enduring Love Songs", "facet_ids": [17, 19], "key_exemplars": "Sara Teasdale (Love Songs), Edna St. Vincent Millay, lyric love verse"},
        {"submacro_id": "M9.B", "parent_macro_id": 9, "submacro_title": "Roses, Petals & Garden Floral Lyric", "facet_ids": [21], "key_exemplars": "Dante Gabriel Rossetti, Paul Laurence Dunbar, Victorian rose lyrics"},
        # Macro 10
        {"submacro_id": "M10.A", "parent_macro_id": 10, "submacro_title": "Elegiac Mourning, Bereavement & Memento Mori", "facet_ids": [11, 35], "key_exemplars": "Ella Wheeler Wilcox, Felicia Hemans, funeral elegies"},
        {"submacro_id": "M10.B", "parent_macro_id": 10, "submacro_title": "Transcendental Dawn & Immortality of Soul", "facet_ids": [23, 41], "key_exemplars": "Emily Dickinson, Lionel Johnson, transcendental faith"},
        {"submacro_id": "M10.C", "parent_macro_id": 10, "submacro_title": "Whitmanesque Comradeship & Democratic Soul", "facet_ids": [31], "key_exemplars": "Walt Whitman (Leaves of Grass / Camerado)"},
        # Macro 11
        {"submacro_id": "M11.A", "parent_macro_id": 11, "submacro_title": "Romantic Birdsong & Avian Odes", "facet_ids": [24], "key_exemplars": "Percy Bysshe Shelley (To a Skylark), John Keats (Ode to a Nightingale)"},
        {"submacro_id": "M11.B", "parent_macro_id": 11, "submacro_title": "Choral Anthems, Sacred Choirs & Banners", "facet_ids": [15, 27], "key_exemplars": "Felicia Hemans (Hymns for Childhood), sacred church anthems"},
        {"submacro_id": "M11.C", "parent_macro_id": 11, "submacro_title": "Communal Song & Ballad Refrains", "facet_ids": [44], "key_exemplars": "Traditional choral refrains, festive ballads, communal singing"},
        # Macro 12
        {"submacro_id": "M12.A", "parent_macro_id": 12, "submacro_title": "Sacred Devotion, Divine Grace & Calvary Prayer", "facet_ids": [13, 18], "key_exemplars": "Christina Rossetti, Emily Dickinson, devotional prayers"},
        {"submacro_id": "M12.B", "parent_macro_id": 12, "submacro_title": "Italianate Sonnets & Dantean Poetics", "facet_ids": [16], "key_exemplars": "Dante Gabriel Rossetti (The House of Life), Elizabeth Barrett Browning"}
    ]

    submacro_rows = []
    for s in all_submacros_def:
        f_ids = s["facet_ids"]
        sub_cw = crosswalk_df[crosswalk_df["facet_id"].isin(f_ids)]
        f_labels = " | ".join([facet_labels.get(fid, f"Facet {fid}") for fid in f_ids])
        p_count = int(sub_cw["facet_poem_count"].sum())
        p_cond_share = round(float(sub_cw["conditional_probability_in_macro"].sum()), 4)
        p_prior_share = round(float(sub_cw["facet_corpus_probability"].sum()), 4)
        parent_title = SCHOLARLY_MACRO_TITLES.get(s["parent_macro_id"], f"Macro Pillar {s['parent_macro_id']}")

        submacro_rows.append({
            "submacro_id": s["submacro_id"],
            "parent_macro_id": s["parent_macro_id"],
            "parent_macro_title": parent_title,
            "submacro_title": s["submacro_title"],
            "facet_ids": ", ".join(str(fid) for fid in f_ids),
            "facet_labels": f_labels,
            "poem_count": p_count,
            "submacro_share_in_macro": p_cond_share,
            "corpus_prior_probability": p_prior_share,
            "key_exemplars": s["key_exemplars"],
        })

    submacro_df = pd.DataFrame(submacro_rows)
    submacro_path = args.output_dir / "two_tier_submacro_catalog.csv"
    submacro_df.to_csv(submacro_path, index=False)
    logger.info("Saved Complete Tier 1.5 Sub-Macro Catalog to %s", submacro_path)

    # Backward-compatible exports for narrative subgenres (Macro 0)
    macro0_df = submacro_df[submacro_df["parent_macro_id"] == 0].rename(columns={"submacro_id": "subgenre_id", "submacro_title": "subgenre_title"})
    macro0_path = args.output_dir / "two_tier_narrative_subgenres.csv"
    macro0_df.to_csv(macro0_path, index=False)
    macro0_df.to_csv(args.output_dir / "two_tier_macro5_subgenres.csv", index=False)
    logger.info("Saved Narrative Sub-Genre Catalog to %s", macro0_path)

    # 11. Enrich and Export Document-Level Assignments
    df["primary_macro_id"] = primary_macro_ids
    df["primary_macro_title"] = [SCHOLARLY_MACRO_TITLES.get(p, f"Macro Pillar {p}") if not abst else "Theme Abstained / Unassigned" for p, abst in zip(primary_macro_ids, is_abstained)]
    df["primary_macro_keywords"] = [macro_labels[p] for p in primary_macro_ids]
    df["primary_macro_score"] = np.round(primary_macro_scores, 4)
    df["primary_macro_probability"] = np.round(primary_macro_probs, 4)
    df["secondary_macro_id"] = secondary_macro_ids
    df["secondary_macro_title"] = [SCHOLARLY_MACRO_TITLES.get(p, f"Macro Pillar {p}") for p in secondary_macro_ids]
    df["secondary_macro_keywords"] = [macro_labels[p] for p in secondary_macro_ids]
    df["secondary_macro_score"] = np.round(secondary_macro_scores, 4)
    df["secondary_macro_probability"] = np.round(secondary_macro_probs, 4)

    df["primary_facet_id"] = primary_facet_ids
    df["primary_facet_label"] = [facet_labels.get(f, "Unclassified") for f in primary_facet_ids]
    df["primary_facet_score"] = np.round(primary_facet_scores, 4)
    df["primary_facet_probability"] = np.round(primary_facet_probs, 4)
    df["secondary_facet_id"] = secondary_facet_ids
    df["secondary_facet_label"] = [facet_labels.get(f, "Unclassified") for f in secondary_facet_ids]
    df["secondary_facet_score"] = np.round(secondary_facet_scores, 4)
    df["secondary_facet_probability"] = np.round(secondary_facet_probs, 4)
    df["conditional_facet_probability"] = np.round(conditional_facet_probs, 4)
    df["macro_entropy"] = np.round(macro_entropy, 4)

    df["active_macro_count"] = active_macro_counts
    df["is_theme_abstained"] = is_abstained
    df["assigned_hdbscan_cluster"] = detailed_topics
    df["is_outlier"] = df["assigned_hdbscan_cluster"] == -1

    assignments_parquet = args.output_dir / "two_tier_assignments_all.parquet"
    assignments_csv = args.output_dir / "two_tier_assignments_all.csv"
    df.to_parquet(assignments_parquet, compression="zstd")
    df.drop(columns=["poem_text"]).to_csv(assignments_csv, index=False)
    logger.info("Saved document assignments to %s and %s", assignments_parquet, assignments_csv)

    # 12. Save Complete Metrics JSON
    metrics = {
        "corpus_size": len(docs),
        "unique_authors": int(df["author"].nunique()),
        "embedding_model": embedding_model_name,
        "coherence": {
            "tier2_granular_facets_cv": round(facet_cv, 4),
            "tier1_macro_pillars_cv": round(macro_cv, 4),
        },
        "tier2_detailed": {
            "active_facets": n_facets,
            "raw_outliers": raw_outlier_count,
            "final_outliers": remaining_outliers,
            "outlier_pct": round(100.0 * remaining_outliers / len(docs), 2),
        },
        "tier1_macro": {
            "active_pillars": n_macros,
            "target_pillars": args.target_macro_pillars,
            "mean_cohesion": round(float(np.mean(list(macro_cohesion.values()))), 4),
            "mean_competing_distance": round(float(np.mean(list(macro_comp_dist.values()))), 4),
        },
        "scoring_distribution": {
            "abstained_poems": int(np.sum(is_abstained)),
            "abstained_pct": round(float(np.mean(is_abstained) * 100.0), 2),
            "mean_active_themes_per_poem": round(float(np.mean(active_macro_counts)), 2),
            "mean_primary_macro_probability": round(float(np.mean(primary_macro_probs)), 4),
            "mean_primary_facet_probability": round(float(np.mean(primary_facet_probs)), 4),
            "mean_macro_entropy": round(float(np.mean(macro_entropy)), 4),
        },
        "reflection_audits": {
            "author_captured_pillars": [m for m in macro_author_metrics if m["is_author_captured"]],
            "author_metrics": macro_author_metrics,
            "semantic_redundancy_pairs": macro_redundancy_pairs,
        },
        "macro_pillars": macro_catalog_rows,
    }

    with args.metrics_json.open("w", encoding="utf-8") as f:
        json.dump(
            metrics,
            f,
            indent=2,
            default=lambda x: bool(x) if isinstance(x, (np.bool_, bool)) else (
                float(x) if isinstance(x, np.floating) else (
                    int(x) if isinstance(x, np.integer) else str(x)
                )
            ),
        )
    logger.info("Saved Two-Tier metrics to %s", args.metrics_json)

    print("\n" + "=" * 65)
    print("TWO-TIER TOPIC DISCOVERY COMPLETE")
    print("=" * 65)
    print(f"Total Poems: {len(docs):,}")
    print(f"Tier 1 Macro Thematic Pillars: {n_macros}")
    print(f"Tier 2 Granular Facets: {n_facets}")
    print(f"Tier 1 Macro Coherence (C_v): {macro_cv:.4f}")
    print(f"Tier 2 Facet Coherence (C_v): {facet_cv:.4f}")
    print(f"Mean Intra-Pillar Cohesion: {np.mean(list(macro_cohesion.values())):.4f}")
    print(f"Mean Competing Pillar Distance: {np.mean(list(macro_comp_dist.values())):.4f}")
    print(f"Abstained Rate (<0.45): {metrics['scoring_distribution']['abstained_pct']}%")
    print(f"Mean Active Themes / Poem (>=0.55): {metrics['scoring_distribution']['mean_active_themes_per_poem']}")
    print("=" * 65)


if __name__ == "__main__":
    main()
