#!/usr/bin/env python3
"""Execute Two-Tier Topic Discovery with Macro Pillars and Detailed Topics on parsed_poems.parquet.

Architecture (Alternative A):
  1. Dense contextual embeddings (all-MiniLM-L6-v2) on CUDA.
  2. Tier 2: Unsupervised Granular Discovery (UMAP + Leaf HDBSCAN + BM25 c-TF-IDF + Poetic Stopwords).
  3. Semantic Outlier Reduction (embeddings strategy, threshold=0.55).
  4. Tier 1: Mathematical Hierarchical Agglomeration (Centroid Average Cosine Linkage -> 12 Macro Pillars).
  5. Continuous Multi-Label Scoring Engine (center-subtracted affinities, dual thresholds 0.45 / 0.55).
  6. Diagnostic Statistical Reflection Suite (Author HHI, Redundancy r > 0.65, Decadal Trajectories).
  7. Quantitative Coherence Evaluation (Gensim C_v for both Tier 2 Facets and Tier 1 Pillars).
  8. Model Serialization (safetensors) and Complete Parquet/CSV Deliverables.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import re
import time
from collections import Counter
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
from src.soft_membership import (
    aggregate_stanza_memberships,
    map_membership_vectors_to_topics,
    membership_vectors_by_topic,
    membership_vectors_for_new_items,
)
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
    0: "Victorian Nonsense, Limericks & Comic Verse",
    1: "Dialect, Oral Ballad & Vernacular Speech",
    2: "Classical Myth & Legendary Drama",
    3: "Faith, Mortality & Spiritual Reflection",
    4: "War, Abolition & American Liberty",
    5: "Romantic Love & Domestic Relations",
    6: "Song, Music & Lament",
    7: "Sonnets & Poetic Art",
    8: "Flowers, Gardens & Natural Imagery",
    9: "Night, Stars & Dream",
    10: "Seasons, Weather & Landscape",
    11: "Birds, Nests & Avian Life",
    12: "Sea Voyages & Maritime Life",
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


def load_sentence_transformer(model_name: str, device: str) -> SentenceTransformer:
    """Load the configured encoder from the local Hugging Face cache when available."""
    model_source = model_name
    cache_model_id = model_name
    if "/" not in cache_model_id and not Path(cache_model_id).exists():
        cache_model_id = f"sentence-transformers/{cache_model_id}"
    if not Path(model_source).exists() and "/" in cache_model_id:
        hub_cache = Path.home() / ".cache/huggingface/hub" / (
            "models--" + cache_model_id.replace("/", "--")
        )
        revision_file = hub_cache / "refs/main"
        if revision_file.exists():
            local_snapshot = hub_cache / "snapshots" / revision_file.read_text(encoding="utf-8").strip()
            if local_snapshot.is_dir():
                model_source = str(local_snapshot)
    if Path(model_source).is_dir():
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        return SentenceTransformer(model_source, device=device, trust_remote_code=True, local_files_only=True)
    return SentenceTransformer(model_name, device=device, trust_remote_code=True)


def stanza_units(poem_text: str, tokenizer, model_limit: int) -> list[tuple[str, int]]:
    """Split a poem into blank-line stanzas; merge short headings and safe-split long stanzas."""
    from src.embedding import split_chunks

    paragraphs = [part.strip() for part in re.split(r"\n\s*\n+", str(poem_text or "")) if part.strip()]
    merged: list[str] = []
    carry: list[str] = []
    for paragraph in paragraphs:
        words = re.findall(r"\b\w+\b", paragraph)
        lines = [line.strip() for line in paragraph.splitlines() if line.strip()]
        heading = len(words) <= 10 and len(lines) <= 3 and all(line.upper() == line for line in lines)
        if len(words) <= 2 or heading:
            carry.append(paragraph)
            continue
        merged.append("\n".join(carry + [paragraph]) if carry else paragraph)
        carry = []
    if carry:
        if merged:
            merged[-1] = merged[-1] + "\n" + "\n".join(carry)
        else:
            merged = ["\n".join(carry)]

    units: list[tuple[str, int]] = []
    for stanza in merged or [str(poem_text or "")]:
        chunks = split_chunks(
            stanza,
            tokenizer=tokenizer,
            max_tokens=192,
            overlap=0,
            model_limit=model_limit,
        )
        for chunk in chunks:
            word_count = max(1, len(re.findall(r"\b\w+\b", chunk.text)))
            units.append((chunk.text, word_count))
    return units or [(str(poem_text or ""), 1)]


def facet_display_title(words: list[str], author_counts: pd.Series) -> str:
    """Give noisy lexical labels a short, evidence-based thematic heading."""
    terms = {str(w).lower() for w in words}
    top_author = str(author_counts.index[0]) if len(author_counts) else ""
    top_share = float(author_counts.iloc[0] / author_counts.sum()) if len(author_counts) else 0.0
    if top_author == "Edward Lear" and top_share >= 0.25:
        return "Limericks & Comic Nonsense"
    rules = [
        ({"cyclops", "ulysses", "sigurd", "lancelot", "beatrice", "arthur", "brynhild", "lucretia"}, "Classical Myth & Legendary Drama"),
        ({"hyeah", "wid", "wus", "jes", "brer", "aint", "ave", "frae", "sae", "dont"}, "Dialect & Vernacular Speech"),
        ({"sonnet", "sonnets", "poet", "poets", "lyre", "poetry"}, "Sonnets & Poetic Art"),
        ({"ship", "ships", "sea", "sail", "sailor", "tide", "ocean", "harbour"}, "Sea Voyages & Maritime Life"),
        ({"bird", "birds", "nest", "robin", "sparrow", "nightingale", "skylark"}, "Birds & Avian Song"),
        ({"rose", "roses", "flower", "flowers", "garden", "bee", "butterfly", "lily"}, "Flowers & Garden Imagery"),
        ({"star", "stars", "moon", "night", "sleep", "dream", "twilight"}, "Night, Stars & Dreams"),
        ({"spring", "winter", "summer", "autumn", "season", "seasons", "wind", "rain"}, "Seasons & Landscape"),
        ({"soldier", "soldiers", "war", "battle", "freedom", "slavery", "liberty"}, "War & National Liberty"),
        ({"grave", "death", "dead", "grief", "sorrow", "faith", "christ", "god", "prayer"}, "Faith, Grief & Mortality"),
        ({"song", "songs", "music", "sing", "voice", "bells", "chorus"}, "Song & Musical Expression"),
        ({"love", "loves", "kiss", "lips", "lover", "mother", "child", "father"}, "Love & Family Relations"),
    ]
    matches = [(len(terms & keywords), title) for keywords, title in rules]
    score, title = max(matches, default=(0, ""))
    if score >= 2:
        return title
    selected = []
    seen_stems = set()
    for word in words:
        word = str(word).strip()
        stems = {get_token_stem(part) for part in word.lower().split()}
        if word and not (stems & seen_stems):
            selected.append(word)
            seen_stems.update(stems)
        if len(selected) == 3:
            break
    return " / ".join(selected) if selected else "Unclassified Lexical Theme"


def macro_display_title(pid: int, labels: dict[int, str]) -> str:
    if int(pid) < 0:
        return "Unassigned / Outlier"
    return SCHOLARLY_MACRO_TITLES.get(pid, f"Keyword Cluster — {labels.get(pid, 'Unlabeled')}")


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
    parser.add_argument("--target-macro-pillars", type=int, default=13)
    parser.add_argument("--target-submacros", type=int, default=35)
    parser.add_argument("--distance-threshold", type=float, default=0.0, help="Use an explicit macro count; set above 0 to use a natural distance cut instead")
    parser.add_argument("--outlier-threshold", type=float, default=0.55)
    parser.add_argument("--soft-membership-threshold", type=float, default=0.15,
                        help="Minimum HDBSCAN soft membership score for a multi-topic assignment")
    parser.add_argument("--soft-membership-min-confidence", type=float, default=0.05,
                        help="Below this maximum HDBSCAN membership score, leave a poem unassigned")
    parser.add_argument("--soft-membership-ambiguity-margin", type=float, default=0.05,
                        help="Flag poems whose top two HDBSCAN membership scores differ by no more than this")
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
    parser.add_argument(
        "--embedding-batch-size",
        type=int,
        default=64,
        help="Number of poem texts per embedding batch",
    )
    args = parser.parse_args()
    for name in ("soft_membership_threshold", "soft_membership_min_confidence", "soft_membership_ambiguity_margin"):
        value = getattr(args, name)
        if not 0.0 <= value <= 1.0:
            parser.error(f"--{name.replace('_', '-')} must be between 0 and 1")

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
    cache_is_aligned = False
    if embeddings_path.exists():
        cached_shape = np.load(embeddings_path, mmap_mode="r").shape
        cache_is_aligned = len(cached_shape) == 2 and cached_shape[0] == len(docs)
        if not cache_is_aligned:
            logger.warning(
                "Ignoring stale embedding cache with shape %s for %d current poems; recomputing aligned embeddings.",
                cached_shape, len(docs),
            )
    if embeddings_path.exists() and cache_is_aligned:
        logger.info("Found cached embeddings at %s. Loading...", embeddings_path)
        embeddings = np.load(embeddings_path)
        logger.info("Loaded embeddings with shape: %s", embeddings.shape)
        embedding_model = None
    else:
        logger.info("Initializing SentenceTransformer('%s') on %s ...", embedding_model_name, args.device)
        embedding_model = load_sentence_transformer(embedding_model_name, args.device)
        # Respect the selected model's positional-embedding limit. Jina-v3
        # supports long poem contexts; MiniLM is capped at 512 tokens.
        embedding_model.max_seq_length = min(8192, int(embedding_model.max_seq_length))
        logger.info("Encoding %d poems using %s...", len(docs), args.device)
        t0 = time.time()
        # Bucket by estimated token length and reduce batch size for long poems.
        # A fixed batch of long 8k-token texts can exceed consumer GPU memory.
        estimated_tokens = [
            min(8192, max(16, int(max(len(text.split()) * 1.35, len(text) / 4) + 16)))
            for text in docs
        ]
        order = sorted(range(len(docs)), key=estimated_tokens.__getitem__)
        embeddings = None
        position = 0
        encoded_count = 0
        attention_budget = 6_000_000
        while position < len(order):
            token_length = estimated_tokens[order[position]]
            safe_batch = max(1, attention_budget // (token_length * token_length))
            batch_size = min(args.embedding_batch_size, safe_batch, len(order) - position)
            indices = order[position : position + batch_size]
            batch_embeddings = embedding_model.encode(
                [docs[i] for i in indices],
                batch_size=batch_size,
                show_progress_bar=False,
                normalize_embeddings=True,
            )
            if embeddings is None:
                embeddings = np.empty((len(docs), batch_embeddings.shape[1]), dtype=batch_embeddings.dtype)
            embeddings[indices] = batch_embeddings
            position += batch_size
            encoded_count += batch_size
            if encoded_count == len(docs) or encoded_count // 500 > (encoded_count - batch_size) // 500:
                logger.info("Encoded %d / %d poems", encoded_count, len(docs))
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

    soft_membership_scores, soft_membership_facet_ids = membership_vectors_by_topic(
        topic_model.hdbscan_model,
        topic_model.hdbscan_model.labels_,
        detailed_topics,
        active_facet_ids,
    )
    fitted_poem_membership_scores = soft_membership_scores.copy()
    logger.info(
        "Computed poem-level soft memberships: %s rows × %s final facets (threshold=%.2f, min confidence=%.2f).",
        soft_membership_scores.shape[0], soft_membership_scores.shape[1],
        args.soft_membership_threshold, args.soft_membership_min_confidence,
    )

    # Extract top keywords and labels for each detailed facet
    facet_keywords = {}
    facet_labels = {}
    for fid in active_facet_ids:
        words_probs = topic_model.get_topic(fid)
        words = [w for w, _ in words_probs[:20] if w]
        facet_keywords[fid] = words
        member_rows = np.flatnonzero(np.asarray(detailed_topics) == fid)
        member_authors = df.iloc[member_rows]["author"].value_counts()
        facet_labels[fid] = facet_display_title(words, member_authors)

    # Predict each stanza/chunk against the fitted HDBSCAN model, then aggregate to poems.
    if embedding_model is None:
        embedding_model = load_sentence_transformer(embedding_model_name, args.device)
    embedding_model.max_seq_length = min(8192, int(embedding_model.max_seq_length))
    stanza_texts: list[str] = []
    stanza_poem_ids: list[str] = []
    stanza_lengths: list[int] = []
    for _, poem in df.iterrows():
        poem_units = stanza_units(
            poem.get("poem_text", ""),
            tokenizer=embedding_model.tokenizer,
            model_limit=int(embedding_model.max_seq_length),
        )
        poem_id = str(poem.get("poem_id", ""))
        for stanza_text, stanza_length in poem_units:
            stanza_texts.append(stanza_text)
            stanza_poem_ids.append(poem_id)
            stanza_lengths.append(stanza_length)
    logger.info("Segmented %d poems into %d stanza/chunk items for soft-membership prediction.", len(df), len(stanza_texts))

    stanza_hash = hashlib.sha256()
    for poem_id, stanza_text in zip(stanza_poem_ids, stanza_texts):
        stanza_hash.update(poem_id.encode("utf-8"))
        stanza_hash.update(b"\0")
        stanza_hash.update(stanza_text.encode("utf-8"))
        stanza_hash.update(b"\1")
    stanza_cache_path = args.cache_dir / f"parsed_poem_stanza_embeddings_{stanza_hash.hexdigest()[:16]}.npy"
    if stanza_cache_path.exists():
        stanza_embeddings = np.load(stanza_cache_path, mmap_mode="r")
        if stanza_embeddings.shape != (len(stanza_texts), embeddings.shape[1]):
            raise ValueError(f"Stanza embedding cache has unexpected shape {stanza_embeddings.shape}")
        logger.info("Loaded cached stanza embeddings from %s", stanza_cache_path)
    else:
        stanza_embeddings = np.empty(
            (len(stanza_texts), embeddings.shape[1]), dtype=np.float32
        )
        stanza_batch_size = max(8, min(args.embedding_batch_size, 128))
        for start in range(0, len(stanza_texts), stanza_batch_size):
            end = min(len(stanza_texts), start + stanza_batch_size)
            stanza_embeddings[start:end] = embedding_model.encode(
                stanza_texts[start:end],
                batch_size=stanza_batch_size,
                show_progress_bar=False,
                normalize_embeddings=True,
            )
            if end == len(stanza_texts) or end // 10000 > start // 10000:
                logger.info("Encoded stanza/chunk items: %d / %d", end, len(stanza_texts))
        np.save(stanza_cache_path, stanza_embeddings)
        logger.info("Cached stanza embeddings to %s", stanza_cache_path)

    stanza_umap_embeddings = topic_model.umap_model.transform(stanza_embeddings)
    raw_stanza_scores_parts = []
    stanza_cluster_labels: list[int] = []
    for start in range(0, len(stanza_umap_embeddings), 5000):
        score_part, part_labels = membership_vectors_for_new_items(
            topic_model.hdbscan_model,
            stanza_umap_embeddings[start : start + 5000],
        )
        raw_stanza_scores_parts.append(score_part)
        if not stanza_cluster_labels:
            stanza_cluster_labels = part_labels
    raw_stanza_scores = np.concatenate(raw_stanza_scores_parts, axis=0)
    stanza_topic_scores, stanza_topic_ids = map_membership_vectors_to_topics(
        raw_stanza_scores,
        stanza_cluster_labels,
        topic_model.hdbscan_model.labels_,
        detailed_topics,
        active_facet_ids,
    )
    if stanza_topic_ids != soft_membership_facet_ids:
        raise ValueError("Fitted-poem and stanza score columns do not share final facet ordering")

    poem_score_ids: list[str] = []
    poem_scores_by_method: dict[str, np.ndarray] = {}
    for aggregation_method in ("weighted_mean", "mean", "max"):
        method_poem_ids, method_scores = aggregate_stanza_memberships(
            stanza_topic_scores,
            stanza_poem_ids,
            stanza_lengths,
            method=aggregation_method,
        )
        if not poem_score_ids:
            poem_score_ids = method_poem_ids
        elif method_poem_ids != poem_score_ids:
            raise ValueError("Stanza aggregation produced inconsistent poem order across methods")
        poem_scores_by_method[aggregation_method] = method_scores
    expected_poem_ids = df["poem_id"].astype(str).tolist()
    if poem_score_ids != expected_poem_ids:
        raise ValueError("Stanza-to-poem aggregation did not preserve corpus poem order")
    soft_membership_scores = poem_scores_by_method["weighted_mean"]
    logger.info(
        "Aggregated stanza memberships to %s poems × %s final facets using weighted mean, mean, and max.",
        soft_membership_scores.shape[0], soft_membership_scores.shape[1],
    )

    soft_npz_path = args.output_dir / "two_tier_soft_membership_vectors.npz"
    np.savez_compressed(
        soft_npz_path,
        poem_ids=np.asarray(poem_score_ids, dtype="U"),
        facet_ids=np.asarray(soft_membership_facet_ids, dtype=np.int32),
        fitted_poem_membership_scores=fitted_poem_membership_scores,
        weighted_mean=poem_scores_by_method["weighted_mean"],
        mean=poem_scores_by_method["mean"],
        max=poem_scores_by_method["max"],
    )
    soft_review_rows = []
    for row_idx, row_scores in enumerate(soft_membership_scores):
        order = np.argsort(row_scores)[::-1]
        max_score = float(row_scores[order[0]]) if len(order) else 0.0
        second_score = float(row_scores[order[1]]) if len(order) > 1 else 0.0
        row_sum = float(row_scores.sum())
        abstained_soft = not len(order) or max_score < args.soft_membership_min_confidence
        selected_columns = (
            [int(col) for col in np.flatnonzero(row_scores >= args.soft_membership_threshold)]
            if not abstained_soft else []
        )
        if not abstained_soft and not selected_columns:
            selected_columns = [int(order[0])]

        source = df.iloc[row_idx]
        year = source.get("poem_first_publication_year", source.get("first_publication_year", ""))
        if pd.isna(year):
            year = ""
        poem_title = source.get("poem_title", "Untitled")
        if pd.isna(poem_title) or not str(poem_title).strip():
            poem_title = "Untitled"
        book_title = source.get("title", "")
        if pd.isna(book_title):
            book_title = ""
        soft_review_rows.append({
            "poem_id": str(source.get("poem_id", row_idx)),
            "author": str(source.get("author", "")),
            "title": str(poem_title),
            "book": str(book_title),
            "year": str(year),
            "hard_facet_id": int(detailed_topics[row_idx]),
            "residual_outlier": bool(detailed_topics[row_idx] == -1),
            "abstained": bool(abstained_soft),
            "multi_topic": bool(len(selected_columns) > 1),
            "ambiguous": bool(len(order) > 1 and (max_score - second_score) <= args.soft_membership_ambiguity_margin),
            "max_membership": round(max_score, 6),
            "second_membership": round(second_score, 6),
            "membership_margin": round(max_score - second_score, 6),
            "total_membership": round(row_sum, 6),
            "membership_scores_by_method": {
                method: [round(float(score), 4) for score in method_matrix[row_idx]]
                for method, method_matrix in poem_scores_by_method.items()
            },
        })
    soft_review_path = args.output_dir / "two_tier_soft_membership_review.json"
    summary_by_method = {}
    for method, score_matrix in poem_scores_by_method.items():
        method_multi = 0
        method_abstained = 0
        method_ambiguous = 0
        for method_row in score_matrix:
            ordered = np.sort(method_row)[::-1]
            method_max = float(ordered[0]) if len(ordered) else 0.0
            method_second = float(ordered[1]) if len(ordered) > 1 else 0.0
            is_abstained = not len(ordered) or method_max < args.soft_membership_min_confidence
            selected_count = int(np.sum(method_row >= args.soft_membership_threshold)) if not is_abstained else 0
            if not is_abstained and selected_count == 0:
                selected_count = 1
            method_multi += int(selected_count > 1)
            method_abstained += int(is_abstained)
            method_ambiguous += int(len(ordered) > 1 and method_max - method_second <= args.soft_membership_ambiguity_margin)
        summary_by_method[method] = {
            "multi_topic": method_multi,
            "abstained": method_abstained,
            "ambiguous": method_ambiguous,
        }
    soft_review_path.write_text(json.dumps({
        "n_poems": len(soft_review_rows),
        "n_facets": len(soft_membership_facet_ids),
        "n_stanza_units": len(stanza_texts),
        "aggregation_methods": ["weighted_mean", "mean", "max"],
        "default_aggregation": "weighted_mean",
        "facets": [
            {"facet_id": int(fid), "label": facet_labels.get(int(fid), "Unlabeled facet")}
            for fid in soft_membership_facet_ids
        ],
        "membership_threshold": args.soft_membership_threshold,
        "minimum_confidence": args.soft_membership_min_confidence,
        "ambiguity_margin": args.soft_membership_ambiguity_margin,
        "source": "hdbscan.membership_vector over stanza/chunk items, then aggregated by poem_id",
        "summary": {
            **summary_by_method["weighted_mean"],
            "residual_outliers": sum(bool(poem["residual_outlier"]) for poem in soft_review_rows),
        },
        "summary_by_method": summary_by_method,
        "poems": soft_review_rows,
    }, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    logger.info("Saved soft-membership review for %d poems to %s", len(soft_review_rows), soft_review_path)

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

    # HDBSCAN noise left after the configured confidence-based reduction stays
    # outside the thematic hierarchy; it is not forced into its nearest topic.
    final_outlier_mask = np.asarray(detailed_topics, dtype=int) == -1
    primary_macro_ids[final_outlier_mask] = -1
    secondary_macro_ids[final_outlier_mask] = -1
    primary_macro_scores[final_outlier_mask] = 0.0
    secondary_macro_scores[final_outlier_mask] = 0.0
    primary_macro_probs[final_outlier_mask] = 0.0
    secondary_macro_probs[final_outlier_mask] = 0.0
    primary_facet_ids = np.asarray(primary_facet_ids, dtype=int)
    secondary_facet_ids = np.asarray(secondary_facet_ids, dtype=int)
    primary_facet_ids[final_outlier_mask] = -1
    secondary_facet_ids[final_outlier_mask] = -1
    primary_facet_scores[final_outlier_mask] = 0.0
    secondary_facet_scores[final_outlier_mask] = 0.0
    primary_facet_probs[final_outlier_mask] = 0.0
    secondary_facet_probs[final_outlier_mask] = 0.0
    active_macro_counts[final_outlier_mask] = 0
    is_abstained = is_abstained | final_outlier_mask

    # Compute Conditional Facet Probability within Primary Macro Pillar
    conditional_facet_probs = []
    for i in range(len(docs)):
        if final_outlier_mask[i]:
            conditional_facet_probs.append(0.0)
            continue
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
    conditional_facet_probs[final_outlier_mask] = 0.0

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
            "title": macro_display_title(pid, macro_labels),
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
                    "title_i": macro_display_title(i, macro_labels),
                    "pillar_j": j,
                    "title_j": macro_display_title(j, macro_labels),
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
            "title": macro_display_title(pid, macro_labels),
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
            "macro_title": macro_display_title(pid, macro_labels),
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
            "parent_macro_title": macro_display_title(pid, macro_labels),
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
            "parent_macro_title": macro_display_title(pid, macro_labels),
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

    # E. Build submacros from this run's actual facet centroids. Never reuse
    # curated facet IDs from a previous corpus/model run.
    target_submacros = min(max(args.target_submacros, n_macros), n_facets)
    submacro_quota = {pid: 1 for pid in range(n_macros)}
    while sum(submacro_quota.values()) < target_submacros:
        candidates = [pid for pid in range(n_macros) if submacro_quota[pid] < len(macro_members[pid])]
        if not candidates:
            break
        pid = max(candidates, key=lambda p: len(macro_members[p]) / submacro_quota[p])
        submacro_quota[pid] += 1

    submacro_rows = []
    for pid in range(n_macros):
        member_fids = macro_members[pid]
        quota = min(submacro_quota[pid], len(member_fids))
        if quota == 1:
            groups = [member_fids]
        else:
            matrix = np.vstack([facet_centroids[fid] for fid in member_fids])
            distances = cosine_distances(matrix)
            np.fill_diagonal(distances, 0.0)
            tree = linkage(squareform(distances, checks=False), method="average")
            labels = fcluster(tree, t=quota, criterion="maxclust")
            groups = [[fid for fid, label in zip(member_fids, labels) if label == group]
                      for group in sorted(set(labels))]

        for group_index, f_ids in enumerate(groups):
            sub_cw = crosswalk_df[crosswalk_df["facet_id"].isin(f_ids)]
            poem_mask = np.isin(np.asarray(detailed_topics, dtype=int), f_ids)
            group_authors = df.loc[poem_mask, "author"].value_counts()
            word_freq = Counter(word for fid in f_ids for word in facet_keywords[fid][:12])
            group_words = [word for word, _ in word_freq.most_common(20)]
            sub_title = facet_display_title(group_words, group_authors)
            f_labels = " | ".join(facet_labels.get(fid, "Unclassified theme") for fid in f_ids)
            p_count = int(sub_cw["facet_poem_count"].sum())
            p_cond_share = round(float(sub_cw["conditional_probability_in_macro"].sum()), 4)
            p_prior_share = round(float(sub_cw["facet_corpus_probability"].sum()), 4)
            suffix = chr(ord("A") + group_index)
            submacro_rows.append({
                "submacro_id": f"M{pid + 1}.{suffix}",
                "parent_macro_id": pid,
                "parent_macro_title": macro_display_title(pid, macro_labels),
                "submacro_title": sub_title,
                "facet_ids": ", ".join(str(fid) for fid in f_ids),
                "facet_labels": f_labels,
                "poem_count": p_count,
                "submacro_share_in_macro": p_cond_share,
                "corpus_prior_probability": p_prior_share,
                "key_exemplars": "Themes: " + ", ".join(group_words[:8]),
            })

    submacro_df = pd.DataFrame(submacro_rows)
    submacro_path = args.output_dir / "two_tier_submacro_catalog.csv"
    submacro_df.to_csv(submacro_path, index=False)
    logger.info("Saved Complete Tier 1.5 Sub-Macro Catalog to %s", submacro_path)

    # Backward-compatible exports for narrative subgenres (Macro 1)
    macro0_df = submacro_df[submacro_df["parent_macro_id"] == 1].rename(columns={"submacro_id": "subgenre_id", "submacro_title": "subgenre_title"})
    macro0_path = args.output_dir / "two_tier_narrative_subgenres.csv"
    macro0_df.to_csv(macro0_path, index=False)
    macro0_df.to_csv(args.output_dir / "two_tier_macro5_subgenres.csv", index=False)
    logger.info("Saved Narrative Sub-Genre Catalog to %s", macro0_path)

    # 11. Enrich and Export Document-Level Assignments
    df["primary_macro_id"] = primary_macro_ids
    df["primary_macro_title"] = [macro_display_title(p, macro_labels) if not abst else "Theme Abstained / Unassigned" for p, abst in zip(primary_macro_ids, is_abstained)]
    df["primary_macro_keywords"] = [macro_labels.get(int(p), "") for p in primary_macro_ids]
    df["primary_macro_score"] = np.round(primary_macro_scores, 4)
    df["primary_macro_probability"] = np.round(primary_macro_probs, 4)
    df["secondary_macro_id"] = secondary_macro_ids
    df["secondary_macro_title"] = [macro_display_title(p, macro_labels) for p in secondary_macro_ids]
    df["secondary_macro_keywords"] = [macro_labels.get(int(p), "") for p in secondary_macro_ids]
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
            "outlier_reassignment_threshold": args.outlier_threshold,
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
