#!/usr/bin/env python3
"""Phase 1-4: Prepare Corpus, Bag-of-Words Bundle & In-Domain Word2Vec for D-ETM.

1. Loads chunked corpus (data/corpus/chunked_poems.parquet).
2. Prunes vocabulary conservatively (min_df=5, max_df=0.90), preserving core poetic anchors.
3. Filters chunks with < 20 content tokens.
4. Computes author-capped document weights w_d = min(1, C / N_{a,t}) (C=50).
5. Trains in-domain Word2Vec Skip-gram embeddings (rho in R^{V x 300}) on Track A text.
6. Exports detm_bow.npz, vocab.json, word_embeddings_rho.npy, and chunk metadata.
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

import numpy as np
import pandas as pd

from src.author_audit import DECADE_SLICES
from src.detm import (
    export_detm_bundle,
    extract_aligned_word_embeddings,
    prepare_detm_corpus,
    tokenize_sentences_for_word2vec,
    train_in_domain_word2vec,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("prepare_detm")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare D-ETM corpus and word embeddings.")
    parser.add_argument(
        "--input-parquet",
        type=Path,
        default=Path("data/corpus/chunked_poems.parquet"),
        help="Path to chunked poems parquet file",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/detm"),
        help="Directory to save D-ETM bundles and Word2Vec models",
    )
    parser.add_argument(
        "--min-df",
        type=int,
        default=5,
        help="Minimum document frequency for vocabulary pruning (default: 5)",
    )
    parser.add_argument(
        "--max-df",
        type=float,
        default=0.90,
        help="Maximum document frequency threshold (default: 0.90)",
    )
    parser.add_argument(
        "--min-doc-length",
        type=int,
        default=20,
        help="Minimum tokens per chunk after vocabulary pruning (default: 20)",
    )
    parser.add_argument(
        "--cap-per-author-decade",
        type=int,
        default=50,
        help="Chunk cap C per author per decade for document weights w_d (default: 50)",
    )
    parser.add_argument(
        "--vector-size",
        type=int,
        default=300,
        help="Word embedding dimension L (default: 300)",
    )
    parser.add_argument(
        "--w2v-epochs",
        type=int,
        default=15,
        help="Training epochs for in-domain Word2Vec Skip-gram model (default: 15)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    logger.info("Loading chunked corpus from %s ...", args.input_parquet)
    if not args.input_parquet.exists():
        raise FileNotFoundError(f"Input file not found: {args.input_parquet}")

    df = pd.read_parquet(args.input_parquet)
    logger.info("Loaded %d raw chunks across %d unique poems.", len(df), df["poem_id"].nunique())

    # Step 1: Prepare D-ETM corpus, filter vocabulary, compute author document weights
    logger.info(
        "Preparing D-ETM corpus (min_df=%d, max_df=%.2f, min_doc_len=%d, cap=%d)...",
        args.min_df,
        args.max_df,
        args.min_doc_length,
        args.cap_per_author_decade,
    )
    filtered_df, vocab, word2id = prepare_detm_corpus(
        df=df,
        text_col="lemma_chunk_text",
        raw_text_col="chunk_text",
        year_col="poem_first_publication_year",
        author_col="author",
        cap_per_author_decade=args.cap_per_author_decade,
        min_df=args.min_df,
        max_df=args.max_df,
        min_doc_length=args.min_doc_length,
    )

    # Step 2: Export BoW bundle (detm_bow.npz, vocab.json, metadata)
    logger.info("Exporting sparse Bag-of-Words bundle to %s ...", args.output_dir)
    bow_path, vocab_path = export_detm_bundle(
        df=filtered_df,
        vocab=vocab,
        word2id=word2id,
        output_dir=args.output_dir,
    )

    # Step 3: Train in-domain Word2Vec Skip-gram embeddings on Track A normalized text
    w2v_model_path = args.output_dir / "word2vec_poetry_300d.model"
    rho_npy_path = args.output_dir / "word_embeddings_rho.npy"

    logger.info("Tokenizing Track A normalized texts for Word2Vec training...")
    # Use norm_chunk_text if available, else chunk_text
    track_a_texts = (
        filtered_df["norm_chunk_text"].tolist()
        if "norm_chunk_text" in filtered_df.columns
        else filtered_df["chunk_text"].tolist()
    )
    sentences = tokenize_sentences_for_word2vec(track_a_texts)

    logger.info("Training in-domain Word2Vec (L=%d, Skip-gram, epochs=%d)...", args.vector_size, args.w2v_epochs)
    w2v_model = train_in_domain_word2vec(
        sentences=sentences,
        vector_size=args.vector_size,
        window=5,
        min_count=2,
        sg=1,
        negative=5,
        epochs=args.w2v_epochs,
        workers=4,
        seed=42,
        save_path=w2v_model_path,
    )

    # Step 4: Extract aligned embedding matrix rho in R^{V x L}
    logger.info("Extracting and aligning word embeddings matrix rho with vocabulary (V=%d)...", len(vocab))
    rho = extract_aligned_word_embeddings(
        w2v_model=w2v_model,
        vocab=vocab,
        vector_size=args.vector_size,
        random_state=42,
    )
    np.save(rho_npy_path, rho)
    logger.info("Saved aligned word embeddings matrix rho to %s (shape: %s).", rho_npy_path, rho.shape)

    logger.info("=== D-ETM Corpus & Embeddings Preparation Complete! ===")
    logger.info("Retained documents: %d", len(filtered_df))
    logger.info("Vocabulary size: %d", len(vocab))
    logger.info("Time slices: %d (%s to %s)", len(DECADE_SLICES), DECADE_SLICES[0], DECADE_SLICES[-1])


if __name__ == "__main__":
    main()
