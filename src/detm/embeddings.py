"""In-Domain Word2Vec (Skip-gram) Embeddings for D-ETM.

Phase 4.2:
Trains in-domain continuous word embeddings (rho in R^{V x L}, L=300) directly
on Track A normalized text across the 150-book English poetry corpus using gensim.
Preserves poetic semantic associations (e.g. vale, glen, bower, meadow) that
out-of-domain modern news/web embeddings miss.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple, Union

import numpy as np
import torch
from gensim.models import Word2Vec

logger = logging.getLogger(__name__)


def tokenize_sentences_for_word2vec(
    texts: Iterable[str],
) -> List[List[str]]:
    """Tokenize Track A normalized texts into sentence word lists for Word2Vec training.

    Splits along line breaks and major sentence punctuation while retaining
    poetic vocabulary. Lowercases and strips punctuation from word boundaries.
    """
    sentence_tokens: List[List[str]] = []
    # Pattern to split on sentence terminators or line breaks
    split_pattern = re.compile(r"[\n\r.?!;:]+")

    for text in texts:
        if not text:
            continue
        raw_sentences = split_pattern.split(str(text))
        for raw_s in raw_sentences:
            words = [
                re.sub(r"[^\w'-]", "", w).lower()
                for w in raw_s.split()
            ]
            words = [w for w in words if w and any(c.isalpha() for c in w)]
            if len(words) >= 2:
                sentence_tokens.append(words)

    logger.info("Prepared %d sentence units for Word2Vec training.", len(sentence_tokens))
    return sentence_tokens


def train_in_domain_word2vec(
    sentences: List[List[str]],
    vector_size: int = 300,
    window: int = 5,
    min_count: int = 2,
    sg: int = 1,  # 1 for Skip-gram, 0 for CBOW
    negative: int = 5,
    epochs: int = 15,
    workers: int = 4,
    seed: int = 42,
    save_path: Optional[Path] = None,
) -> Word2Vec:
    """Train in-domain Skip-gram Word2Vec embeddings on poetry sentences.

    Args:
        sentences: List of tokenized sentence lists.
        vector_size: Dimensionality of word embeddings L (default: 300).
        window: Maximum skip distance between current and predicted word (default: 5).
        min_count: Ignores words with total frequency lower than this.
        sg: Architecture: 1 for Skip-gram (better for infrequent words/poetry).
        negative: Negative sampling rate (default: 5).
        epochs: Number of training epochs (default: 15).
        workers: Worker threads for parallel processing.
        seed: Random seed for reproducibility.
        save_path: Optional path to save the trained Word2Vec model.

    Returns:
        Trained gensim Word2Vec model.
    """
    logger.info(
        "Training in-domain Skip-gram Word2Vec (L=%d, window=%d, sg=%d, epochs=%d, sentences=%d)...",
        vector_size,
        window,
        sg,
        epochs,
        len(sentences),
    )
    model = Word2Vec(
        sentences=sentences,
        vector_size=vector_size,
        window=window,
        min_count=min_count,
        sg=sg,
        negative=negative,
        epochs=epochs,
        workers=workers,
        seed=seed,
    )
    logger.info(
        "Word2Vec training complete: vocabulary of %d words trained.",
        len(model.wv),
    )
    if save_path:
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        model.save(str(save_path))
        logger.info("Saved Word2Vec model to %s.", save_path)

    return model


def extract_aligned_word_embeddings(
    w2v_model: Union[Word2Vec, Path, str],
    vocab: List[str],
    vector_size: int = 300,
    random_state: int = 42,
) -> np.ndarray:
    """Extract and align word embedding matrix rho in R^{V x L} with target vocabulary.

    Args:
        w2v_model: Trained Word2Vec model or path to saved model file.
        vocab: Target D-ETM vocabulary list of length V.
        vector_size: Embedding dimension L (300).
        random_state: Seed for random initialization of rare words not in Word2Vec.

    Returns:
        rho: Float32 array of shape (V, L).
    """
    if isinstance(w2v_model, (str, Path)):
        w2v_model = Word2Vec.load(str(w2v_model))

    wv = w2v_model.wv
    v_size = len(vocab)
    rho = np.empty((v_size, vector_size), dtype=np.float32)

    rng = np.random.default_rng(random_state)
    found_count = 0

    for i, word in enumerate(vocab):
        if word in wv:
            rho[i] = wv[word]
            found_count += 1
        else:
            # Initialize missing words with small uniform noise
            rho[i] = rng.normal(scale=0.01, size=vector_size).astype(np.float32)

    logger.info(
        "Aligned word embeddings matrix rho: %d / %d (%.1f%%) vocabulary words found in Word2Vec.",
        found_count,
        v_size,
        (found_count / v_size) * 100,
    )
    return rho
