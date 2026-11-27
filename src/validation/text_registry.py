"""Phase 0: Dual-Offset Text Registry.

Maintains deterministic alignment between cleaned/normalized text (used for LLM
prompting and embedding representations) and unmodified Project Gutenberg raw
stanzas, storing checksums, character spans, token counts, and Option A weights.
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
from tqdm import tqdm

from src.validation.manifest import get_canonical_t, get_slice_lookup, load_manifest
from src.validation.quote_verifier import QuoteVerifier

logger = logging.getLogger(__name__)

DEFAULT_DETM_META_PATH = Path("data/detm/detm_chunk_metadata.parquet")
DEFAULT_CHUNKED_CORPUS_PATH = Path("data/corpus/chunked_poems.parquet")
DEFAULT_REGISTRY_PARQUET = Path("artifacts/dual_offset_registry.parquet")
DEFAULT_REGISTRY_JSON = Path("artifacts/dual_offset_registry.json")


def slugify_author(name: str) -> str:
    """Generate deterministic, canonical author_id slug from author display name."""
    s = re.sub(r"[^a-zA-Z0-9]+", "_", name.strip().lower()).strip("_")
    return s or "unknown_author"


def compute_sha256(text: str) -> str:
    """Compute SHA-256 hex digest of UTF-8 encoded text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_dual_offset_registry(
    detm_meta_path: Path = DEFAULT_DETM_META_PATH,
    chunked_corpus_path: Path = DEFAULT_CHUNKED_CORPUS_PATH,
    output_parquet: Path = DEFAULT_REGISTRY_PARQUET,
    output_json: Path = DEFAULT_REGISTRY_JSON,
    manifest_path: Path = Path("artifacts/manifest.json"),
) -> pd.DataFrame:
    """Build canonical dual-offset text registry merging cleaned and raw texts."""
    detm_meta_path = Path(detm_meta_path)
    chunked_corpus_path = Path(chunked_corpus_path)
    output_parquet = Path(output_parquet)
    output_json = Path(output_json)

    # Verify manifest exists and read canonical T
    manifest = load_manifest(manifest_path)
    canonical_t = manifest["temporal_slice_resolution"]["canonical_T"]
    slice_lookup = get_slice_lookup(manifest_path)

    logger.info("Loading metadata from %s ...", detm_meta_path)
    detm_df = pd.read_parquet(detm_meta_path)

    logger.info("Loading chunked corpus from %s ...", chunked_corpus_path)
    corpus_df = pd.read_parquet(chunked_corpus_path)

    # Merge norm_chunk_text if not in detm_df
    if "norm_chunk_text" not in detm_df.columns:
        norm_sub = corpus_df[["chunk_id", "norm_chunk_text"]]
        detm_df = detm_df.merge(norm_sub, on="chunk_id", how="left")
        # Fallback if any missing
        detm_df["norm_chunk_text"] = detm_df["norm_chunk_text"].fillna(detm_df["chunk_text"])

    # Compute poem-level total token counts N_d = sum_{c in C(d)} N_c
    token_col = "detm_token_count" if "detm_token_count" in detm_df.columns else "word_count"
    poem_token_sums = detm_df.groupby("poem_id")[token_col].sum().to_dict()
    poem_word_sums = detm_df.groupby("poem_id")["word_count"].sum().to_dict()

    verifier = QuoteVerifier()
    records: List[Dict[str, Any]] = []

    logger.info("Building dual-offset registry records for %d chunks...", len(detm_df))
    for _, row in tqdm(detm_df.iterrows(), total=len(detm_df), desc="Dual-Offset Registry"):
        c_id = str(row["chunk_id"])
        p_id = str(row["poem_id"])
        author = str(row["author"])
        author_id = slugify_author(author)
        t_idx = int(row["time_idx"])
        raw_text = str(row["chunk_text"])
        cleaned_text = str(row["norm_chunk_text"])
        c_idx = int(row.get("chunk_index", 0))

        nc = int(row.get("detm_token_count", row.get("word_count", 0)))
        nd = int(poem_token_sums.get(p_id, nc))
        wc = int(row.get("word_count", 0))
        poem_wc = int(poem_word_sums.get(p_id, wc))

        opt_a_weight = float(row.get("doc_weight", 1.0))
        raw_stanza_ref = f"{p_id}:chunk_{c_idx:03d}"
        sha = compute_sha256(raw_text)

        # Basic span of raw text
        raw_char_len = len(raw_text)
        cleaned_char_len = len(cleaned_text)

        records.append({
            "chunk_id": c_id,
            "poem_id": p_id,
            "poem_title": str(row.get("poem_title", "")),
            "author": author,
            "author_id": author_id,
            "decade_idx": t_idx,
            "decade_label": slice_lookup.get(t_idx, f"slice_{t_idx}"),
            "publication_year": int(row.get("poem_first_publication_year", 1800)),
            "token_count": nc,
            "poem_token_count": nd,
            "word_count": wc,
            "poem_word_count": poem_wc,
            "option_a_weight": opt_a_weight,
            "cleaned_text": cleaned_text,
            "raw_text": raw_text,
            "raw_stanza_ref": raw_stanza_ref,
            "source_checksum": sha,
            "raw_char_span": [0, raw_char_len],
            "cleaned_char_span": [0, cleaned_char_len],
        })

    registry_df = pd.DataFrame(records)

    output_parquet.parent.mkdir(parents=True, exist_ok=True)
    registry_df.to_parquet(output_parquet, index=False)
    logger.info("Saved registry parquet to %s (%d records).", output_parquet, len(registry_df))

    # Also export compact JSON summary for easy inspection
    sample_records = records[:100]  # First 100 for inspection
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump({
            "total_records": len(records),
            "canonical_T": canonical_t,
            "unique_poems": int(registry_df["poem_id"].nunique()),
            "unique_authors": int(registry_df["author_id"].nunique()),
            "sample": sample_records,
        }, f, indent=2)
    logger.info("Saved registry summary JSON to %s.", output_json)

    return registry_df


class DualOffsetRegistry:
    """In-memory accessor for the dual-offset text registry."""

    def __init__(self, parquet_path: Path = DEFAULT_REGISTRY_PARQUET) -> None:
        p = Path(parquet_path)
        if not p.exists():
            logger.info("Registry parquet not found at %s. Building registry...", p)
            self.df = build_dual_offset_registry(output_parquet=p)
        else:
            self.df = pd.read_parquet(p)
        self._by_chunk: Dict[str, Dict[str, Any]] = {
            row["chunk_id"]: row for row in self.df.to_dict("records")
        }

    def get_chunk(self, chunk_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve full registry record by chunk_id."""
        return self._by_chunk.get(chunk_id)

    def get_poem_chunks(self, poem_id: str) -> List[Dict[str, Any]]:
        """Retrieve all chunk records for a poem, ordered by chunk_id."""
        return sorted(
            [r for r in self._by_chunk.values() if r["poem_id"] == poem_id],
            key=lambda r: r["chunk_id"],
        )

    def __len__(self) -> int:
        return len(self.df)
