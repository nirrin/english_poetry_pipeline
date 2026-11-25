"""Unit tests for the Intrinsic Dynamic Embedded Topic Model (D-ETM) pipeline."""

import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import torch

from src.author_audit import (
    DECADE_SLICES,
    compute_document_weights,
    year_to_time_idx,
)
from src.detm import (
    CORE_POETIC_ANCHORS,
    DETM,
    DETMDataset,
    DETMTrainer,
    build_detm_vocabulary,
    collate_detm_batch,
    compute_detm_author_macro_prevalence,
    compute_post_training_topic_author_entropy,
    compute_topic_diversity,
    export_detm_bundle,
    extract_aligned_word_embeddings,
    generate_decadal_prevalence_svg,
    generate_intra_topic_lexical_drift_heatmap_svg,
    generate_topic_inspection_card,
    load_detm_bundle,
    prepare_detm_corpus,
    tokenize_sentences_for_word2vec,
)


# ==============================================================================
# Phase 1 & 2: Temporal Slicing & Document Weighting Tests
# ==============================================================================
def test_year_to_time_idx():
    # 1798 and 1799 folded into 1800s slice -> index 0
    assert year_to_time_idx(1798) == 0
    assert year_to_time_idx(1799) == 0
    assert year_to_time_idx(1800) == 0
    assert year_to_time_idx(1805) == 0
    # 1810s -> index 1
    assert year_to_time_idx(1812) == 1
    # 1920s -> index 12
    assert year_to_time_idx(1925) == 12
    # Upper bound clamping
    assert year_to_time_idx(1935) == 12


def test_compute_document_weights():
    # 80 rows for Author A and 10 rows for Author B in the 1820s
    data = []
    for _ in range(80):
        data.append({"author": "Author A", "first_publication_year": 1825})
    for _ in range(10):
        data.append({"author": "Author B", "first_publication_year": 1825})
    df = pd.DataFrame(data)

    # 1. Option A: Hyperbolic Soft-Saturation (default: weight_func="tanh")
    weights_tanh = compute_document_weights(df, cap_per_author_decade=50, weight_func="tanh")
    assert len(weights_tanh) == 90
    expected_a = float(np.tanh(80.0 / 50.0) / (80.0 / 50.0))
    expected_b = float(np.tanh(10.0 / 50.0) / (10.0 / 50.0))
    assert weights_tanh[0] == pytest.approx(expected_a, rel=1e-4)
    assert weights_tanh[79] == pytest.approx(expected_a, rel=1e-4)
    assert weights_tanh[80] == pytest.approx(expected_b, rel=1e-4)
    assert weights_tanh[89] == pytest.approx(expected_b, rel=1e-4)

    # 2. Hard Cap: Piecewise ceiling (weight_func="hard_cap")
    weights_hard = compute_document_weights(df, cap_per_author_decade=50, weight_func="hard_cap")
    assert len(weights_hard) == 90
    assert weights_hard[0] == pytest.approx(50.0 / 80.0)
    assert weights_hard[79] == pytest.approx(50.0 / 80.0)
    assert weights_hard[80] == pytest.approx(1.0)
    assert weights_hard[89] == pytest.approx(1.0)


# ==============================================================================
# Phase 3 & 4: Vocabulary, Corpus Preparation & Sparse BoW Bundle
# ==============================================================================
def test_build_detm_vocabulary():
    docs = [
        "heart night light rose meadow brook",
        "heart night love brook star stream",
        "heart night light love soul eye rareword1",
        "heart night light love soul eye",
        "heart night light love soul eye rareword2",
    ]
    # min_df = 2, max_df = 0.8
    vocab, word2id = build_detm_vocabulary(docs, min_df=2, max_df=0.8)
    assert "heart" in word2id  # Core anchor preserved despite max_df
    assert "night" in word2id  # Core anchor preserved despite max_df
    assert "light" in word2id  # Core anchor
    assert "rareword1" not in word2id  # Below min_df=2


def test_prepare_detm_corpus_and_bundle_export():
    # Construct mock chunk DataFrame
    words_25 = "heart night light love soul eye meadow brook star tree rose wind sun god time day life earth sky song water field flame shadow stone"
    words_5 = "short snippet"

    df = pd.DataFrame({
        "chunk_id": ["c1", "c2", "c3"],
        "poem_id": ["p1", "p1", "p2"],
        "author": ["Author X", "Author X", "Author Y"],
        "first_publication_year": [1810, 1810, 1915],
        "lemma_chunk_text": [words_25, words_25, words_5],
        "chunk_text": ["Raw 1", "Raw 2", "Raw 3"],
    })

    filtered_df, vocab, word2id = prepare_detm_corpus(
        df,
        text_col="lemma_chunk_text",
        year_col="first_publication_year",
        author_col="author",
        min_df=1,
        min_doc_length=20,
    )
    # c3 has only 2 words, should be filtered out
    assert len(filtered_df) == 2
    assert "time_idx" in filtered_df.columns
    assert "doc_weight" in filtered_df.columns
    assert filtered_df["time_idx"].iloc[0] == 1  # 1810s -> index 1

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        bow_path, vocab_path = export_detm_bundle(filtered_df, vocab, word2id, tmp_path)
        assert bow_path.exists()
        assert vocab_path.exists()

        bundle, loaded_vocab, meta_df = load_detm_bundle(tmp_path)
        assert len(bundle["timestamps"]) == 2
        assert len(bundle["tokens"]) == 2
        assert len(bundle["counts"]) == 2
        assert len(bundle["doc_weights"]) == 2
        assert len(loaded_vocab) == len(vocab)
        assert len(meta_df) == 2


def test_detm_dataset_and_collate():
    tokens = np.array([np.array([0, 2], dtype=np.int32), np.array([1, 2], dtype=np.int32)], dtype=object)
    counts = np.array([np.array([3.0, 1.0], dtype=np.float32), np.array([2.0, 4.0], dtype=np.float32)], dtype=object)
    timestamps = np.array([0, 5], dtype=np.int32)
    doc_weights = np.array([0.5, 1.0], dtype=np.float32)

    dataset = DETMDataset(tokens, counts, timestamps, doc_weights, vocab_size=4)
    assert len(dataset) == 2

    batch = [dataset[0], dataset[1]]
    collated = collate_detm_batch(batch, vocab_size=4)
    assert collated["bow"].shape == (2, 4)
    assert collated["normalized_bow"].shape == (2, 4)
    assert collated["timestamps"].shape == (2,)
    assert collated["doc_weights"].shape == (2,)

    # Verify normalization sums to 1.0
    row_sums = collated["normalized_bow"].sum(dim=1)
    assert torch.allclose(row_sums, torch.tensor([1.0, 1.0]))


# ==============================================================================
# Phase 4: Model Architecture & Gradient Step Tests
# ==============================================================================
def test_detm_model_forward_and_backward():
    torch.manual_seed(42)
    vocab_size = 50
    embed_dim = 16
    hidden_dim = 32
    num_topics = 5
    num_times = 4

    model = DETM(
        num_topics=num_topics,
        num_times=num_times,
        vocab_size=vocab_size,
        embed_dim=embed_dim,
        hidden_dim=hidden_dim,
        delta=0.01,
        sigma_0=1.0,
    )

    alpha = model.get_alpha()
    assert alpha.shape == (num_times, num_topics, embed_dim)

    beta = model.get_beta()
    assert beta.shape == (num_times, num_topics, vocab_size)
    # Check that beta probabilities sum to 1.0 across vocab
    beta_sums = beta.sum(dim=-1)
    assert torch.allclose(beta_sums, torch.ones_like(beta_sums), atol=1e-5)

    # Mini-batch of 3 documents
    batch_size = 3
    bow = torch.randint(0, 5, (batch_size, vocab_size)).float()
    norm_bow = bow / (bow.sum(dim=1, keepdim=True) + 1e-8)
    timestamps = torch.tensor([0, 1, 3], dtype=torch.long)
    doc_weights = torch.tensor([1.0, 0.5, 0.8], dtype=torch.float32)

    out = model(
        bow=bow,
        normalized_bow=norm_bow,
        timestamps=timestamps,
        doc_weights=doc_weights,
        num_docs_total=10,
    )

    loss = out["loss"]
    assert loss.item() > 0
    assert not torch.isnan(loss)

    # Backward pass
    loss.backward()
    assert model.fc_mu.weight.grad is not None
    assert model.alpha_0.grad is not None
    if model.delta_alpha is not None:
        assert model.delta_alpha.grad is not None


def test_detm_trainer_step():
    torch.manual_seed(42)
    vocab_size = 30
    dataset = DETMDataset(
        tokens=np.array([np.array([0, 1], dtype=np.int32), np.array([2, 3], dtype=np.int32)], dtype=object),
        counts=np.array([np.array([1.0, 2.0], dtype=np.float32), np.array([3.0, 1.0], dtype=np.float32)], dtype=object),
        timestamps=np.array([0, 1], dtype=np.int32),
        doc_weights=np.array([1.0, 1.0], dtype=np.float32),
        vocab_size=vocab_size,
    )

    model = DETM(num_topics=3, num_times=2, vocab_size=vocab_size, embed_dim=8, hidden_dim=16)
    trainer = DETMTrainer(model, lr=1e-3, device="cpu")

    history = trainer.fit(dataset, batch_size=2, epochs=3, log_interval=1)
    assert len(history) == 3
    assert history[-1]["loss"] < history[0]["loss"] + 5.0  # Stable loss progression

    thetas = trainer.infer_topics(dataset, batch_size=2)
    assert thetas.shape == (2, 3)
    assert np.allclose(thetas.sum(axis=1), np.array([1.0, 1.0]), atol=1e-5)


# ==============================================================================
# Phase 5: Evaluation Metric Tests
# ==============================================================================
def test_compute_topic_diversity():
    topics = [
        ["rose", "bloom", "flower", "garden"],
        ["sword", "shield", "banner", "knight"],
        ["rose", "bloom", "sword", "shield"],  # Overlapping
    ]
    td = compute_topic_diversity(topics, top_n=4)
    # Total unique words: {rose, bloom, flower, garden, sword, shield, banner, knight} = 8
    # Total positions: 3 * 4 = 12
    # TD = 8 / 12 = 0.6667
    assert td == pytest.approx(8.0 / 12.0)


def test_compute_post_training_topic_author_entropy():
    # 10 poems, 2 topics
    poem_df = pd.DataFrame({
        "poem_id": [f"p{i}" for i in range(10)],
        "author": ["Author A"] * 8 + ["Author B"] * 2,
    })
    # Topic 0 dominated by Author A (rows 0-4)
    # Topic 1 split evenly
    theta = np.zeros((10, 2))
    theta[:5, 0] = 0.9
    theta[5:, 0] = 0.1
    theta[:5, 1] = 0.1
    theta[5:, 1] = 0.9

    audit_df = compute_post_training_topic_author_entropy(poem_df, theta, top_n=5)
    assert len(audit_df) == 2
    assert audit_df.loc[0, "top_author"] == "Author A"
    assert bool(audit_df.loc[0, "is_author_topic"]) is True


# ==============================================================================
# Phase 6: Diachronic Visualizations & Interpretation Tests
# ==============================================================================
def test_compute_detm_author_macro_prevalence():
    chunk_df = pd.DataFrame({
        "chunk_id": ["c1", "c2", "c3", "c4"],
        "poem_id": ["p1", "p2", "p3", "p4"],
        "author": ["Author A", "Author A", "Author B", "Author B"],
        "time_slice": ["1800s", "1800s", "1800s", "1810s"],
        "word_count": [100, 200, 150, 100],
    })
    theta = np.array([
        [0.8, 0.2],
        [0.6, 0.4],
        [0.2, 0.8],
        [0.1, 0.9],
    ])
    poem_df, balanced_df = compute_detm_author_macro_prevalence(
        chunk_df, theta, id_col="poem_id", author_col="author", time_slice_col="time_slice"
    )
    assert len(poem_df) == 4
    assert len(balanced_df) == len(DECADE_SLICES)
    assert "topic_00" in balanced_df.columns
    assert "topic_01" in balanced_df.columns


def test_generate_topic_inspection_card_and_svgs():
    beta = np.random.uniform(0.001, 0.1, (13, 3, 20))
    # Normalize beta
    beta = beta / beta.sum(axis=-1, keepdims=True)
    theta = np.random.uniform(0.1, 0.9, (10, 3))
    theta = theta / theta.sum(axis=-1, keepdims=True)

    vocab = [f"word_{i}" for i in range(20)]
    chunk_df = pd.DataFrame({
        "chunk_id": [f"c{i}" for i in range(10)],
        "poem_title": [f"Poem {i}" for i in range(10)],
        "author": [f"Author {i % 3}" for i in range(10)],
        "first_publication_year": [1810 + i * 10 for i in range(10)],
        "time_slice": [f"{1810 + i * 10}s" for i in range(10)],
        "chunk_text": ["Line 1\nLine 2\nLine 3" for _ in range(10)],
    })

    card = generate_topic_inspection_card(
        topic_idx=0,
        beta=beta,
        theta_chunks=theta,
        chunk_df=chunk_df,
        vocab=vocab,
        top_n_words=5,
        top_n_excerpts=2,
    )
    assert card["topic_id"] == 0
    assert len(card["top_lemmas"]) == 5
    assert len(card["top_excerpts"]) == 2

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        svg_prev = tmp_path / "prevalence.svg"
        trends_df = pd.DataFrame({
            "time_slice": DECADE_SLICES,
            "topic_00": np.linspace(0.1, 0.3, len(DECADE_SLICES)),
            "topic_01": np.linspace(0.4, 0.1, len(DECADE_SLICES)),
        })
        generate_decadal_prevalence_svg(trends_df, ["topic_00", "topic_01"], svg_prev)
        assert svg_prev.exists()

        svg_drift = tmp_path / "drift.svg"
        generate_intra_topic_lexical_drift_heatmap_svg(
            topic_idx=0,
            beta=beta,
            vocab=vocab,
            output_path=svg_drift,
            words=["word_0", "word_1", "word_2"],
        )
        assert svg_drift.exists()
