"""Phase 1: Stanza-Aligned Chunking for Long Historical Poems.

Splits poems > 500 words along native stanza divisions (or verse paragraphs)
into [250, 400] word soft-window chunks, falling back to line breaks for
unsegmented blank verse and merging trailing orphan tails (< 60 words).
Maintains persistent poem_id and Gutenberg metadata, allowing word-count-weighted
re-aggregation of chunk-level topic distributions back to poem-level units.
"""

from __future__ import annotations

import logging
import re
from typing import Sequence

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def count_words(text: str) -> int:
    """Return the raw whitespace-delimited word count of text."""
    if not text:
        return 0
    return len(str(text).split())


def analyze_corpus_lengths(
    df: pd.DataFrame, text_col: str = "poem_text", threshold: int = 500
) -> pd.Series:
    """Audit poem-length percentiles and word-count distribution."""
    lengths = df[text_col].astype(str).apply(count_words)
    total_words = int(lengths.sum())
    long_mask = lengths > threshold

    logger.info("=== Corpus Poem-Length Distribution (Raw Words) ===")
    logger.info("Total poems: %s | Total words: %s", f"{len(df):,}", f"{total_words:,}")
    logger.info(
        "Min / Median / Max: %d / %d / %s",
        int(lengths.min()),
        int(lengths.median()),
        f"{lengths.max():,}",
    )
    p75, p90, p95, p99 = np.percentile(lengths, [75, 90, 95, 99])
    logger.info(
        "Percentiles (75th / 90th / 95th / 99th): %d / %d / %d / %d",
        int(p75),
        int(p90),
        int(p95),
        int(p99),
    )
    long_words = int(lengths[long_mask].sum())
    long_pct_poems = (long_mask.mean()) * 100
    long_pct_words = (long_words / total_words * 100) if total_words > 0 else 0
    logger.info(
        "Poems > %d words: %s (%.1f%% of poems, %.1f%% of total words)",
        threshold,
        f"{int(long_mask.sum()):,}",
        long_pct_poems,
        long_pct_words,
    )
    return lengths


def _split_oversized_block(block: str, target_min: int, target_max: int) -> list[str]:
    """Line-break fallback for unsegmented blank verse or long verse paragraphs."""
    lines = [line for line in block.split("\n") if line.strip()]
    sub_chunks: list[str] = []
    current_lines: list[str] = []
    current_wc = 0

    for line in lines:
        wc = count_words(line)
        if current_wc + wc > target_max and current_wc >= target_min:
            sub_chunks.append("\n".join(current_lines))
            current_lines = [line]
            current_wc = wc
        else:
            current_lines.append(line)
            current_wc += wc

    if current_lines:
        sub_chunks.append("\n".join(current_lines))
    return sub_chunks


def chunk_poem_by_stanza(
    text: str,
    split_threshold: int = 500,
    target_min: int = 250,
    target_max: int = 400,
    min_orphan: int = 60,
) -> list[str]:
    """Split long poems along stanza breaks into soft windows in [target_min, target_max] words.

    Short poems (<= split_threshold words) remain intact.
    For longer works:
      1. Splits on double-newline stanza boundaries.
      2. If any individual stanza exceeds target_max, splits on line breaks.
      3. Combines stanzas until reaching target window.
      4. Merges tiny orphan tails (< min_orphan) into the preceding chunk.
    """
    text = str(text or "").strip()
    if not text:
        return []

    if count_words(text) <= split_threshold:
        return [text]

    raw_stanzas = [s.strip() for s in re.split(r"\n\s*\n", text) if s.strip()]
    units: list[str] = []
    for stanza in raw_stanzas:
        if count_words(stanza) > target_max:
            units.extend(_split_oversized_block(stanza, target_min, target_max))
        else:
            units.append(stanza)

    chunks: list[str] = []
    current_units: list[str] = []
    current_wc = 0

    for unit in units:
        wc = count_words(unit)
        if current_units and (current_wc + wc > target_max) and (current_wc >= target_min):
            chunks.append("\n\n".join(current_units))
            current_units = [unit]
            current_wc = wc
        else:
            current_units.append(unit)
            current_wc += wc

    if current_units:
        chunks.append("\n\n".join(current_units))

    # Merge small trailing orphan tail into the preceding chunk
    if len(chunks) > 1 and count_words(chunks[-1]) < min_orphan:
        chunks[-2] = chunks[-2] + "\n\n" + chunks[-1]
        chunks.pop()

    return chunks


def build_chunked_corpus(
    df: pd.DataFrame,
    id_col: str = "poem_id",
    text_col: str = "poem_text",
    split_threshold: int = 500,
    target_min: int = 250,
    target_max: int = 400,
    min_orphan: int = 60,
) -> pd.DataFrame:
    """Construct chunked DataFrame from poem-level DataFrame.

    If id_col does not exist in df, generates deterministic poem_id: 'poem_{index}'.
    """
    work_df = df.copy()
    if id_col not in work_df.columns:
        work_df[id_col] = [f"poem_{i:05d}" for i in range(len(work_df))]

    rows = []
    meta_cols = [c for c in work_df.columns if c != text_col]

    for _, row in work_df.iterrows():
        raw_text = str(row[text_col])
        chunks = chunk_poem_by_stanza(
            raw_text,
            split_threshold=split_threshold,
            target_min=target_min,
            target_max=target_max,
            min_orphan=min_orphan,
        )
        base_meta = {col: row[col] for col in meta_cols}
        p_id = row[id_col]
        n_chunks = len(chunks)
        for idx, chunk_text in enumerate(chunks):
            rows.append({
                **base_meta,
                id_col: p_id,
                "chunk_id": f"{p_id}_c{idx:03d}",
                "chunk_index": idx,
                "total_chunks": n_chunks,
                "word_count": count_words(chunk_text),
                "chunk_text": chunk_text,
            })

    chunked_df = pd.DataFrame(rows)
    logger.info(
        "Built chunked corpus: %d original poems -> %d chunks (%.2f chunks/poem).",
        len(work_df),
        len(chunked_df),
        len(chunked_df) / max(1, len(work_df)),
    )
    return chunked_df


def reaggregate_chunks_to_poems(
    chunked_df: pd.DataFrame,
    topic_cols: Sequence[str],
    id_col: str = "poem_id",
    word_count_col: str = "word_count",
) -> pd.DataFrame:
    """Restores poem-level topic distributions via word-count-weighted averaging."""
    def _weighted_avg(group: pd.DataFrame) -> pd.Series:
        weights = group[word_count_col].to_numpy(dtype=float)
        if weights.sum() == 0:
            weights = np.ones_like(weights)
        vals = group[list(topic_cols)].to_numpy(dtype=float)
        avg = np.average(vals, axis=0, weights=weights)
        return pd.Series(avg, index=topic_cols)

    aggregated = (
        chunked_df.groupby(id_col)
        .apply(_weighted_avg, include_groups=False)
        .reset_index()
    )
    return aggregated
