"""Comprehensive tests for the Upgraded BERTopic Pipeline (Phases 1-6)."""

import numpy as np
import pandas as pd
import pytest

from src.chunking import (
    analyze_corpus_lengths,
    chunk_poem_by_stanza,
    count_words,
    build_chunked_corpus,
    reaggregate_chunks_to_poems,
)
from src.author_audit import (
    build_stratified_fit_mask,
    compute_slice_author_entropy,
    extract_decade_int,
    normalized_shannon_entropy,
)
from src.preprocessing import (
    CleanCountVectorizer,
    build_clean_vectorizer,
    get_combined_stopwords,
    remove_stopwords,
    track_a_normalize_for_jina,
    track_b_lemmatize_for_ctfidf,
)
from src.clustering import (
    compute_centered_macro_linkage,
    compute_topic_author_entropy,
)
from src.taxonomy_sync import (
    build_qwen_inspection_prompt,
    export_taxonomy_master_json,
    generate_grounded_title_from_evidence,
    most_common_surface,
)
from src.diachronic import compute_author_balanced_prevalence


# ==============================================================================
# Phase 1: Chunking Tests
# ==============================================================================
def test_count_words():
    assert count_words("The quick brown fox jumps") == 5
    assert count_words("") == 0
    assert count_words(None) == 0


def test_chunk_poem_by_stanza_short_poem():
    short_text = "Shall I compare thee to a summer's day?\nThou art more lovely and more temperate."
    chunks = chunk_poem_by_stanza(short_text, split_threshold=500)
    assert len(chunks) == 1
    assert chunks[0] == short_text


def test_chunk_poem_by_stanza_long_poem():
    # Construct a synthetic poem of ~800 words across 5 stanzas
    stanza1 = "word " * 200
    stanza2 = "word " * 150
    stanza3 = "word " * 220
    stanza4 = "word " * 210
    stanza5 = "word " * 70
    long_text = f"{stanza1}\n\n{stanza2}\n\n{stanza3}\n\n{stanza4}\n\n{stanza5}"

    chunks = chunk_poem_by_stanza(
        long_text, split_threshold=500, target_min=250, target_max=400, min_orphan=60
    )
    assert len(chunks) >= 2
    # Check that each chunk is reasonably sized
    for c in chunks:
        wc = count_words(c)
        assert wc >= 60


def test_build_chunked_corpus_and_reaggregate():
    df = pd.DataFrame({
        "poem_id": ["p1", "p2"],
        "author": ["Author A", "Author B"],
        "poem_text": ["A " * 50, ("B " * 180 + "\n\n" + "C " * 180 + "\n\n" + "D " * 180)],
        "first_publication_year": [1820, 1850],
    })
    chunked = build_chunked_corpus(df, id_col="poem_id", text_col="poem_text", split_threshold=100)
    assert len(chunked) >= 3
    assert "chunk_id" in chunked.columns
    assert "word_count" in chunked.columns

    # Add mock topic columns
    chunked["topic_0"] = [0.8, 0.2, 0.1]
    chunked["topic_1"] = [0.2, 0.8, 0.9]

    reagg = reaggregate_chunks_to_poems(chunked, topic_cols=["topic_0", "topic_1"], id_col="poem_id")
    assert len(reagg) == 2
    assert "poem_id" in reagg.columns
    assert reagg.loc[reagg["poem_id"] == "p1", "topic_0"].iloc[0] == pytest.approx(0.8)


# ==============================================================================
# Phase 2: Author Entropy & Capping Tests
# ==============================================================================
def test_normalized_shannon_entropy():
    # Perfectly even distribution -> H_norm = 1.0
    even = [10, 10, 10, 10]
    assert normalized_shannon_entropy(even) == pytest.approx(1.0, rel=1e-3)

    # Completely dominant distribution
    mono = [100, 0, 0, 0]
    assert normalized_shannon_entropy(mono) == 0.0

    # Intermediate distribution
    skewed = [90, 5, 3, 2]
    h_skew = normalized_shannon_entropy(skewed)
    assert 0.0 < h_skew < 0.6


def test_build_stratified_fit_mask():
    # 80 rows for Author A and 10 rows for Author B in 1820s
    data = []
    for _ in range(80):
        data.append({"author": "Author A", "first_publication_year": 1825, "word_count": 300})
    for _ in range(10):
        data.append({"author": "Author B", "first_publication_year": 1825, "word_count": 300})
    df = pd.DataFrame(data)

    # 1. Hard cap (default)
    mask = build_stratified_fit_mask(df, cap_per_author_decade=50, random_state=42, sampling_mode="hard_cap")
    # Author A should have exactly 50 selected, Author B should have all 10 selected -> total 60
    assert mask.sum() == 60
    assert df.loc[mask, "author"].value_counts()["Author A"] == 50
    assert df.loc[mask, "author"].value_counts()["Author B"] == 10

    # 2. Option A: Tanh smooth soft-saturation
    mask_tanh = build_stratified_fit_mask(df, cap_per_author_decade=50, random_state=42, sampling_mode="tanh")
    # For A: round(50 * tanh(80/50)) = round(50 * 0.92166) = 46
    # For B: round(50 * tanh(10/50)) = round(50 * 0.19737) = 10
    assert mask_tanh.sum() == 56
    assert df.loc[mask_tanh, "author"].value_counts()["Author A"] == 46
    assert df.loc[mask_tanh, "author"].value_counts()["Author B"] == 10


# ==============================================================================
# Phase 3: Dual-Track Preprocessing Tests
# ==============================================================================
def test_track_a_normalize_for_jina():
    raw = "O'er the ramparts, he burn'd with rage—'tis true; e'en so!"
    norm = track_a_normalize_for_jina(raw)
    assert "over" in norm.lower()
    assert "burned" in norm.lower()
    assert "it is" in norm.lower()
    assert "even" in norm.lower()
    # Check that punctuation is preserved
    assert ";" in norm or "," in norm or "!" in norm


def test_track_b_lemmatize_for_ctfidf():
    texts = [
        "The singing bird sang beautiful songs in the green trees.",
        "Thou art the king of noble art and sorrowful tears.",
    ]
    lemma_docs, lemma_to_surface = track_b_lemmatize_for_ctfidf(texts)
    assert len(lemma_docs) == 2

    # 'singing', 'sang', 'songs' should lemmatize to 'sing' or 'song'
    assert "sing" in lemma_docs[0] or "song" in lemma_docs[0]

    # 'thou' and archaic verb 'art' should be removed, while noun 'art' should be kept
    doc1 = lemma_docs[1]
    assert "thou" not in doc1
    assert "art" in doc1  # preserved noun 'art'
    assert "noble" in doc1
    assert "king" in doc1


def test_stopwords_removal():
    stops = get_combined_stopwords()
    assert "thou" in stops
    assert "thee" in stops
    assert "hath" in stops
    assert "canto" in stops
    assert "gutenberg" in stops
    assert "you" in stops

    raw_tokens = ["thou", "hath", "loved", "the", "bright", "star", "canto", "one"]
    filtered = remove_stopwords(raw_tokens)
    assert "thou" not in filtered
    assert "hath" not in filtered
    assert "canto" not in filtered
    assert "bright" in filtered
    assert "star" in filtered

    vec = build_clean_vectorizer()
    assert vec.stop_words is not None
    assert "thou" in vec.stop_words
    assert "canto" in vec.stop_words


def test_clean_count_vectorizer():
    vec = build_clean_vectorizer(min_df=1, max_df=1.0)
    docs = ["sing song sing song", "night night night star dream"]
    X = vec.fit_transform(docs)
    vocab = vec.get_feature_names_out()
    # Bigram 'night night' should be excluded by analyzer
    assert "night night" not in vocab


# ==============================================================================
# Phase 4: Clustering & Topic Entropy Tests
# ==============================================================================
def test_compute_topic_author_entropy():
    df = pd.DataFrame({
        "facet_id": [1] * 20 + [2] * 20,
        "author": ["Solo Author"] * 18 + ["Other"] * 2 + [f"Author_{i}" for i in range(20)],
    })
    audit = compute_topic_author_entropy(df, topic_col="facet_id", author_col="author", top_n=20)
    assert len(audit) == 2

    # Facet 1 is dominated by Solo Author (90% share)
    f1_row = audit[audit["facet_id"] == 1].iloc[0]
    assert bool(f1_row["flag_author_topic"]) is True
    assert f1_row["top_author"] == "Solo Author"

    # Facet 2 is diverse (20 unique authors)
    f2_row = audit[audit["facet_id"] == 2].iloc[0]
    assert bool(f2_row["flag_author_topic"]) is False


def test_compute_centered_macro_linkage():
    # 4 facets in 4D space arranged into two clear semantic pairs
    facet_ids = [0, 1, 2, 3]
    facet_topics = np.array([0, 0, 1, 1, 2, 2, 3, 3])
    # Cluster 1: [1, 0, 0, 0] and [0.9, 0.1, 0, 0]
    # Cluster 2: [0, 0, 1, 0] and [0, 0, 0.9, 0.1]
    v0 = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)
    v1 = np.array([0.9, 0.1, 0.0, 0.0], dtype=np.float32)
    v2 = np.array([0.0, 0.0, 1.0, 0.0], dtype=np.float32)
    v3 = np.array([0.0, 0.0, 0.9, 0.1], dtype=np.float32)
    embs = np.vstack([v0, v0, v1, v1, v2, v2, v3, v3])

    linkage_mat, f_to_m, centered = compute_centered_macro_linkage(
        facet_ids=facet_ids,
        facet_topics=facet_topics,
        embeddings=embs,
        target_macro_pillars=2,
    )
    assert linkage_mat.shape[0] == 3
    assert len(f_to_m) == 4
    # Facet to macro mapping should have 2 unique macros
    assert len(set(f_to_m.values())) == 2


# ==============================================================================
# Phase 5: Taxonomy Sync Tests
# ==============================================================================
def test_taxonomy_master_export(tmp_path):
    macros = [
        {"macro_id": 0, "title": "Nature & Pastoral", "facet_count": 2},
        {"macro_id": 1, "title": "Devotion & Faith", "facet_count": 1},
    ]
    facets = [
        {"facet_id": 10, "parent_macro_id": 0, "title": "Forest Trees", "flag_author_topic": False},
        {"facet_id": 11, "parent_macro_id": 0, "title": "River Meadows", "flag_author_topic": False},
        {"facet_id": 12, "parent_macro_id": 1, "title": "Calvary Faith", "flag_author_topic": False},
    ]
    out_json = tmp_path / "taxonomy_master.json"
    res = export_taxonomy_master_json(macros, facets, output_path=out_json)
    assert out_json.exists()
    assert res["summary_counts"]["n_macro_pillars"] == 2
    assert res["summary_counts"]["n_facets"] == 3


def test_taxonomy_master_referential_integrity(tmp_path):
    macros = [{"macro_id": 0, "title": "Nature"}]
    facets = [{"facet_id": 10, "parent_macro_id": 999, "title": "Orphan Facet"}]
    with pytest.raises(AssertionError):
        export_taxonomy_master_json(macros, facets, output_path=tmp_path / "bad.json")


# ==============================================================================
# Phase 6: Diachronic Analysis Tests
# ==============================================================================
def test_compute_author_balanced_prevalence():
    df = pd.DataFrame({
        "decade": ["1820s"] * 10 + ["1830s"] * 10,
        "author": ["Author A"] * 8 + ["Author B"] * 2 + ["Author A"] * 5 + ["Author B"] * 5,
        "facet_id": [0] * 8 + [1] * 2 + [0] * 5 + [1] * 5,
    })
    prev = compute_author_balanced_prevalence(df)
    assert "decade" in prev.columns
    assert "topic_0" in prev.columns
    assert "topic_1" in prev.columns
    # In 1820s: Author A has 100% topic 0; Author B has 100% topic 1 -> balanced mean = 50% each
    row_1820 = prev[prev["decade"] == "1820s"].iloc[0]
    assert row_1820["topic_0"] == pytest.approx(0.5)
    assert row_1820["topic_1"] == pytest.approx(0.5)
