#!/usr/bin/env python3
"""Literary Experiment: Compare Noun+Adj vs Noun+Adj+Verb Lemmatization Models.

Evaluates the literary best practice of restricting topic modeling vocabulary
to nouns and adjectives only vs. nouns, verbs, and adjectives.
"""

from __future__ import annotations

import argparse
from collections import Counter
import logging
from pathlib import Path
from typing import Dict, List, Set, Tuple

import pandas as pd

from src.preprocessing import (
    inspect_top_frequent_vocabulary,
    track_a_normalize_for_jina,
    track_b_lemmatize_for_ctfidf,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("pos_experiment")


def run_experiment(sample_size: int = 500, min_doc_freq: int = 3) -> None:
    parquet_path = Path("data/corpus/parsed_poems.parquet")
    if not parquet_path.exists():
        logger.error("Corpus not found at %s", parquet_path)
        return

    df = pd.read_parquet(parquet_path)
    logger.info("Loaded corpus of %d poems.", len(df))

    if sample_size and sample_size < len(df):
        logger.info("Sampling %d poems for comparative evaluation...", sample_size)
        sample_df = df.sample(n=sample_size, random_state=42).copy()
    else:
        sample_df = df.copy()

    logger.info("Normalizing raw poem texts with Track A...")
    norm_texts = sample_df["poem_text"].apply(track_a_normalize_for_jina).tolist()

    # Configuration 1: NOUN + ADJ + VERB
    logger.info("\n--- Running Configuration 1: NOUN + ADJ + VERB ---")
    docs_nav, surf_nav = track_b_lemmatize_for_ctfidf(
        norm_texts,
        allowed_pos={"NOUN", "ADJ", "VERB"},
        min_doc_freq=min_doc_freq,
        min_word_len=3,
    )
    vocab_nav = set()
    for d in docs_nav:
        vocab_nav.update(d.split())
    top_50_nav = inspect_top_frequent_vocabulary(docs_nav, top_n=30)

    # Configuration 2: NOUN + ADJ Only
    logger.info("\n--- Running Configuration 2: NOUN + ADJ (Literary Thematic Focus) ---")
    docs_na, surf_na = track_b_lemmatize_for_ctfidf(
        norm_texts,
        allowed_pos={"NOUN", "ADJ"},
        min_doc_freq=min_doc_freq,
        min_word_len=3,
    )
    vocab_na = set()
    for d in docs_na:
        vocab_na.update(d.split())
    top_50_na = inspect_top_frequent_vocabulary(docs_na, top_n=30)

    print("\n" + "=" * 70)
    print("COMPARATIVE POS EXPERIMENT RESULTS")
    print("=" * 70)
    print(f"Sample Poems Processed : {len(sample_df)}")
    print(f"Config 1 (NOUN+ADJ+VERB) Vocabulary Size : {len(vocab_nav):,} unique content lemmas")
    print(f"Config 2 (NOUN+ADJ)      Vocabulary Size : {len(vocab_na):,} unique content lemmas")
    reduction = (1 - len(vocab_na) / max(len(vocab_nav), 1)) * 100
    print(f"Vocabulary Reduction in NOUN+ADJ Mode    : {reduction:.1f}%")
    print("-" * 70)
    print("Top 15 Keywords in Config 1 (NOUN+ADJ+VERB):")
    for rank, (w, count) in enumerate(top_50_nav[:15], 1):
        print(f"  {rank:2d}. {w:16s} ({count:,} occurrences)")
    print("-" * 70)
    print("Top 15 Keywords in Config 2 (NOUN+ADJ):")
    for rank, (w, count) in enumerate(top_50_na[:15], 1):
        print(f"  {rank:2d}. {w:16s} ({count:,} occurrences)")
    print("=" * 70)
    print("Core High-Frequency Poetic Words Retention Check:")
    core_thematic = ["heart", "night", "light", "love", "soul", "eye"]
    for w in core_thematic:
        in_nav = any(k == w for k, _ in top_50_nav)
        in_na = any(k == w for k, _ in top_50_na)
        print(f"  Word '{w:6s}': Retained in NAV={in_nav}, Retained in NA={in_na}")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample-size", type=int, default=500, help="Number of poems to sample")
    parser.add_argument("--min-doc-freq", type=int, default=3, help="Minimum document frequency")
    args = parser.parse_args()
    run_experiment(sample_size=args.sample_size, min_doc_freq=args.min_doc_freq)
