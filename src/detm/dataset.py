"""Dataset structuring and Bag-of-Words sparse bundle exporter for D-ETM.

Phase 1 & Phase 3:
- Enforces vocabulary pruning (min_df = 5-10, max_df = 0.85-0.95).
- Guards core poetic anchors (heart, night, light, love, soul, eye).
- Filters chunks with < 20 content tokens after cleaning.
- Maps timestamps to contiguous integer indices time_idx in {0, ..., 12}.
- Computes per-chunk author weights w_d = min(1, C / N_{a,t}).
- Exports sparse Bag-of-Words bundle (detm_bow.npz), vocab.json, and metadata.
"""

from __future__ import annotations

import json
import logging
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

import numpy as np
import pandas as pd
import torch
from torch.utils.data import Dataset

from src.author_audit import DECADE_SLICES, compute_document_weights, year_to_time_idx

logger = logging.getLogger(__name__)

# Core poetic anchors that must NEVER be clipped by upper-bound vocabulary pruning
CORE_POETIC_ANCHORS: Set[str] = {
    "heart", "night", "light", "love", "soul", "eye", "life", "world",
    "death", "day", "time", "earth", "sky", "wind", "sun", "god",
}


def build_detm_vocabulary(
    chunk_docs: List[str],
    min_df: int = 5,
    max_df: float = 0.90,
    core_anchors: Optional[Set[str]] = None,
) -> Tuple[List[str], Dict[str, int]]:
    """Build vocabulary from lemmatized chunk texts with conservative pruning.

    Args:
        chunk_docs: List of whitespace-delimited lemmatized document strings.
        min_df: Minimum document frequency threshold (clears OCR typos, hapax legomena).
        max_df: Maximum document frequency threshold (e.g. 0.90).
        core_anchors: Essential poetic vocabulary to always preserve.

    Returns:
        vocab: Sorted list of vocabulary words (length V).
        word2id: Mapping from word to integer index 0 ... V-1.
    """
    if core_anchors is None:
        core_anchors = CORE_POETIC_ANCHORS

    total_docs = len(chunk_docs)
    doc_freq: Counter[str] = Counter()

    for doc in chunk_docs:
        tokens = set(doc.split())
        for tok in tokens:
            doc_freq[tok] += 1

    max_count = int(max_df * total_docs) if max_df < 1.0 else int(max_df)
    vocab_words: List[str] = []

    for word, count in doc_freq.items():
        # Always retain core poetic anchors
        if word in core_anchors:
            vocab_words.append(word)
            continue

        if count < min_df:
            continue
        if count > max_count:
            continue
        vocab_words.append(word)

    vocab = sorted(vocab_words)
    word2id = {w: i for i, w in enumerate(vocab)}

    logger.info(
        "Built D-ETM vocabulary: %d words (min_df=%d, max_df=%.2f, total_docs=%d).",
        len(vocab),
        min_df,
        max_df,
        total_docs,
    )
    # Verify core anchors
    preserved_anchors = [w for w in core_anchors if w in word2id]
    logger.info("Preserved core poetic anchors: %d / %d", len(preserved_anchors), len(core_anchors))
    return vocab, word2id


def prepare_detm_corpus(
    df: pd.DataFrame,
    text_col: str = "lemma_chunk_text",
    raw_text_col: str = "chunk_text",
    year_col: str = "poem_first_publication_year",
    author_col: str = "author",
    cap_per_author_decade: int = 50,
    min_df: int = 5,
    max_df: float = 0.90,
    min_doc_length: int = 20,
) -> Tuple[pd.DataFrame, List[str], Dict[str, int]]:
    """Clean, filter, and structure chunked DataFrame for D-ETM.

    Args:
        df: Chunked poetry DataFrame.
        text_col: Lemmatized content words column (Track B).
        raw_text_col: Original uncleaned chunk text column.
        year_col: Publication year column.
        author_col: Author column.
        cap_per_author_decade: Cap C for document weights w_d = min(1, C / N_{a,t}).
        min_df: Minimum document frequency for vocabulary.
        max_df: Maximum document frequency for vocabulary.
        min_doc_length: Minimum number of vocabulary tokens per document (default: 20).

    Returns:
        filtered_df: DataFrame with filtered chunks, time_idx, doc_weights, and token lists.
        vocab: List of vocabulary words.
        word2id: Word-to-index dictionary.
    """
    work = df.copy()

    # Fallback for year column
    if year_col not in work.columns and "first_publication_year" in work.columns:
        year_col = "first_publication_year"

    # Map publication year to contiguous integer time_idx in {0, ..., 12}
    work["time_idx"] = work[year_col].apply(year_to_time_idx).astype(np.int32)
    work["time_slice"] = work["time_idx"].apply(lambda idx: DECADE_SLICES[idx])

    # Initial vocabulary build
    all_docs = work[text_col].fillna("").astype(str).tolist()
    vocab, word2id = build_detm_vocabulary(all_docs, min_df=min_df, max_df=max_df)
    vocab_set = set(vocab)

    # Filter document tokens to vocabulary and enforce minimum document length >= 20
    doc_tokens: List[List[str]] = []
    token_counts: List[int] = []

    for doc_str in all_docs:
        tokens = [w for w in doc_str.split() if w in vocab_set]
        doc_tokens.append(tokens)
        token_counts.append(len(tokens))

    work["detm_tokens"] = doc_tokens
    work["detm_token_count"] = token_counts

    valid_mask = work["detm_token_count"] >= min_doc_length
    filtered_df = work[valid_mask].copy().reset_index(drop=True)
    logger.info(
        "Filtered corpus by min_doc_length >= %d: retained %d / %d chunks (%.1f%%).",
        min_doc_length,
        len(filtered_df),
        len(work),
        (len(filtered_df) / len(work)) * 100,
    )

    # Compute document author weights w_d = min(1, C / N_{a,t}) on the filtered corpus
    filtered_df["doc_weight"] = compute_document_weights(
        filtered_df,
        author_col=author_col,
        year_col=year_col,
        cap_per_author_decade=cap_per_author_decade,
    )

    return filtered_df, vocab, word2id


def export_detm_bundle(
    df: pd.DataFrame,
    vocab: List[str],
    word2id: Dict[str, int],
    output_dir: Path,
) -> Tuple[Path, Path]:
    """Export preprocessed corpus to detm_bow.npz, vocab.json, and metadata.

    The detm_bow.npz file contains:
    - tokens: Object array of 1D int32 arrays (unique vocabulary indices per chunk).
    - counts: Object array of 1D float32 arrays (frequency of each unique token).
    - timestamps: 1D int32 array of time slice indices in {0, ..., 12}.
    - doc_weights: 1D float32 array of author-capped weights w_d.

    Returns:
        (bow_npz_path, vocab_json_path)
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    tokens_list = []
    counts_list = []

    for token_words in df["detm_tokens"]:
        counts = Counter(token_words)
        unique_ids = []
        unique_counts = []
        for w, c in counts.items():
            if w in word2id:
                unique_ids.append(word2id[w])
                unique_counts.append(float(c))

        if not unique_ids:
            # Fallback for empty
            unique_ids = [0]
            unique_counts = [1.0]

        tokens_list.append(np.array(unique_ids, dtype=np.int32))
        counts_list.append(np.array(unique_counts, dtype=np.float32))

    tokens_arr = np.empty(len(tokens_list), dtype=object)
    counts_arr = np.empty(len(counts_list), dtype=object)
    for i in range(len(tokens_list)):
        tokens_arr[i] = tokens_list[i]
        counts_arr[i] = counts_list[i]

    timestamps = df["time_idx"].to_numpy(dtype=np.int32)
    doc_weights = df["doc_weight"].to_numpy(dtype=np.float32)

    bow_npz_path = output_dir / "detm_bow.npz"
    np.savez_compressed(
        bow_npz_path,
        tokens=tokens_arr,
        counts=counts_arr,
        timestamps=timestamps,
        doc_weights=doc_weights,
    )
    logger.info("Saved sparse Bag-of-Words bundle to %s (size: %d documents).", bow_npz_path, len(df))

    # Save vocab.json
    vocab_json_path = output_dir / "vocab.json"
    with open(vocab_json_path, "w", encoding="utf-8") as f:
        json.dump(vocab, f, indent=2)
    logger.info("Saved vocabulary (V=%d) to %s.", len(vocab), vocab_json_path)

    # Save metadata
    meta_cols = [
        c for c in [
            "chunk_id", "poem_id", "gutenberg_id", "author", "title",
            "poem_title", "first_publication_year", "poem_first_publication_year",
            "time_idx", "time_slice", "doc_weight", "word_count", "detm_token_count",
            "chunk_index", "total_chunks", "chunk_text",
        ] if c in df.columns
    ]
    meta_path = output_dir / "detm_chunk_metadata.parquet"
    df[meta_cols].to_parquet(meta_path, index=False)
    logger.info("Saved chunk metadata to %s.", meta_path)

    return bow_npz_path, vocab_json_path


def load_detm_bundle(
    data_dir: Path,
) -> Tuple[Dict[str, np.ndarray], List[str], pd.DataFrame]:
    """Load detm_bow.npz, vocab.json, and metadata from disk."""
    data_dir = Path(data_dir)
    npz_data = np.load(data_dir / "detm_bow.npz", allow_pickle=True)
    bundle = {
        "tokens": npz_data["tokens"],
        "counts": npz_data["counts"],
        "timestamps": npz_data["timestamps"],
        "doc_weights": npz_data["doc_weights"],
    }
    with open(data_dir / "vocab.json", "r", encoding="utf-8") as f:
        vocab = json.load(f)

    meta_path = data_dir / "detm_chunk_metadata.parquet"
    meta_df = pd.read_parquet(meta_path) if meta_path.exists() else pd.DataFrame()
    return bundle, vocab, meta_df


class DETMDataset(Dataset):
    """PyTorch Dataset yielding individual documents for D-ETM training."""

    def __init__(
        self,
        tokens: np.ndarray,
        counts: np.ndarray,
        timestamps: np.ndarray,
        doc_weights: np.ndarray,
        vocab_size: int,
    ) -> None:
        self.tokens = tokens
        self.counts = counts
        self.timestamps = timestamps
        self.doc_weights = doc_weights
        self.vocab_size = vocab_size

    def __len__(self) -> int:
        return len(self.timestamps)

    def __getitem__(self, idx: int) -> Dict[str, Any]:
        return {
            "tokens": self.tokens[idx],
            "counts": self.counts[idx],
            "timestamp": int(self.timestamps[idx]),
            "doc_weight": float(self.doc_weights[idx]),
        }


def collate_detm_batch(batch: List[Dict[str, Any]], vocab_size: int) -> Dict[str, torch.Tensor]:
    """Custom collator converting sparse token lists into dense Bag-of-Words count vectors.

    Vectorized on the fly per mini-batch for memory efficiency.
    Returns:
        bow: FloatTensor of shape (batch_size, vocab_size) containing raw token counts.
        normalized_bow: FloatTensor of shape (batch_size, vocab_size) normalized to sum=1.
        timestamps: LongTensor of shape (batch_size,).
        doc_weights: FloatTensor of shape (batch_size,).
    """
    batch_size = len(batch)
    bow = torch.zeros((batch_size, vocab_size), dtype=torch.float32)
    timestamps = torch.empty(batch_size, dtype=torch.long)
    doc_weights = torch.empty(batch_size, dtype=torch.float32)

    for i, item in enumerate(batch):
        tok_ids = np.asarray(item["tokens"], dtype=np.int64)
        tok_cnt = np.asarray(item["counts"], dtype=np.float32)
        bow[i, tok_ids] = torch.from_numpy(tok_cnt)
        timestamps[i] = int(item["timestamp"])
        doc_weights[i] = float(item["doc_weight"])

    # Compute normalized BoW (avoid divide by zero)
    sums = bow.sum(dim=1, keepdim=True)
    sums[sums == 0] = 1.0
    normalized_bow = bow / sums

    return {
        "bow": bow,
        "normalized_bow": normalized_bow,
        "timestamps": timestamps,
        "doc_weights": doc_weights,
    }
