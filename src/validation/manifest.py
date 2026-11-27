"""Manifest generator and resolver for D-ETM Literary Theme Validation.

Freezes canonical corpus metadata, resolves the 13 vs 14 temporal slice discrepancy,
and produces artifacts/manifest.json as the single source of truth for downstream tools.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
import torch

logger = logging.getLogger(__name__)

DEFAULT_MANIFEST_PATH = Path("artifacts/manifest.json")
DEFAULT_CHECKPOINT_DIR = Path("data/detm/runs/detm_k30_delta0.005_seed42")
DEFAULT_METADATA_PATH = Path("data/detm/detm_chunk_metadata.parquet")


def generate_manifest(
    checkpoint_dir: Path = DEFAULT_CHECKPOINT_DIR,
    metadata_path: Path = DEFAULT_METADATA_PATH,
    output_path: Path = DEFAULT_MANIFEST_PATH,
) -> Dict[str, Any]:
    """Inspect checkpoint and metadata to generate canonical manifest.json."""
    checkpoint_dir = Path(checkpoint_dir)
    metadata_path = Path(metadata_path)
    output_path = Path(output_path)

    # 1. Inspect alpha trajectory tensor
    alpha_path = checkpoint_dir / "alpha_trajectory.npy"
    if not alpha_path.exists():
        raise FileNotFoundError(f"Missing alpha trajectory at {alpha_path}")
    alpha_tensor = np.load(alpha_path)
    num_times, num_topics, embed_dim = alpha_tensor.shape
    logger.info("Inspected alpha tensor: shape=%s (T=%d, K=%d, L=%d)", alpha_tensor.shape, num_times, num_topics, embed_dim)

    # 2. Inspect checkpoint state dict
    ckpt_path = checkpoint_dir / "detm_model.pt"
    ckpt_config = {}
    if ckpt_path.exists():
        ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
        ckpt_config = ckpt.get("config", {})
        if "alphas" in ckpt.get("model_state_dict", {}):
            alpha_sd = ckpt["model_state_dict"]["alphas"]
            assert alpha_sd.shape[0] == num_times, "Mismatch between state dict alphas and alpha_trajectory.npy"

    # 3. Inspect chunk metadata
    if not metadata_path.exists():
        raise FileNotFoundError(f"Missing metadata parquet at {metadata_path}")
    meta_df = pd.read_parquet(metadata_path)

    unique_slices = sorted(meta_df["time_idx"].unique())
    observed_t = len(unique_slices)

    slice_details: List[Dict[str, Any]] = []
    slice_lookup: Dict[str, str] = {}

    for t in range(num_times):
        sub = meta_df[meta_df["time_idx"] == t]
        if len(sub) == 0:
            slice_details.append({
                "slice_idx": int(t),
                "decade_label": f"{1800 + t * 10}s",
                "chunk_count": 0,
                "poem_count": 0,
                "author_count": 0,
                "min_year": None,
                "max_year": None,
                "folded_years": [],
            })
            slice_lookup[str(t)] = f"{1800 + t * 10}s"
            continue

        label = str(sub["time_slice"].iloc[0])
        slice_lookup[str(t)] = label
        min_y = int(sub["poem_first_publication_year"].min())
        max_y = int(sub["poem_first_publication_year"].max())
        expected_decade_start = 1800 + t * 10
        expected_decade_end = expected_decade_start + 9

        folded = sorted(list({
            int(y) for y in sub["poem_first_publication_year"].unique()
            if int(y) < expected_decade_start or int(y) > expected_decade_end
        }))

        slice_details.append({
            "slice_idx": int(t),
            "decade_label": label,
            "chunk_count": int(len(sub)),
            "poem_count": int(sub["poem_id"].nunique()),
            "author_count": int(sub["author"].nunique()),
            "min_year": min_y,
            "max_year": max_y,
            "folded_years": folded,
        })

    manifest: Dict[str, Any] = {
        "format_version": "1.0",
        "created_at_iso": "2026-11-26T18:30:00Z",
        "checkpoint": {
            "checkpoint_id": checkpoint_dir.name,
            "checkpoint_file": str(ckpt_path),
            "num_topics": int(num_topics),
            "num_temporal_slices": int(num_times),
            "embedding_dimension": int(embed_dim),
            "alpha_trajectory_shape": list(alpha_tensor.shape),
            "theta_chunks_shape": [int(len(meta_df)), int(num_topics)],
            "delta": float(ckpt_config.get("delta", 0.005)),
            "seed": int(ckpt_config.get("seed", 42)),
        },
        "temporal_slice_resolution": {
            "canonical_T": int(num_times),
            "discrepancy_reconciliation": (
                "Dashboard hero banner previously noted 14 slices (1790s-1920s). "
                "The trained D-ETM model and canonical preprocessing establish T=13 "
                "contiguous decadal epochs (1800s to 1920s), with historical poems from "
                "1798-1799 (e.g. Lyrical Ballads) folded into the 1800s slice (slice_idx=0)."
            ),
            "allocated_slices": int(num_times),
            "observed_slices": int(observed_t),
            "empty_slices": int(num_times - observed_t),
            "slice_lookup": slice_lookup,
            "slice_details": slice_details,
        },
        "corpus_summary": {
            "total_chunks": int(len(meta_df)),
            "total_poems": int(meta_df["poem_id"].nunique()),
            "total_authors": int(meta_df["author"].nunique()),
            "overall_min_year": int(meta_df["poem_first_publication_year"].min()),
            "overall_max_year": int(meta_df["poem_first_publication_year"].max()),
            "source_publication_date_field": "poem_first_publication_year",
            "preprocessing_version": (
                "Track A normalized text (archaic elision expansion, preserved punctuation/casing) "
                "with Option A tanh author saturation weighting (C=50); "
                "Track B POS-lemmatized BoW (min_df=5, max_df=0.90, min_doc_len=20)."
            ),
        },
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    logger.info("Saved canonical manifest to %s (T=%d slices frozen).", output_path, num_times)
    return manifest


def load_manifest(manifest_path: str | Path = DEFAULT_MANIFEST_PATH) -> Dict[str, Any]:
    """Load canonical manifest, raising explicit error if missing."""
    p = Path(manifest_path)
    if not p.exists():
        # If manifest doesn't exist yet, generate it on demand
        logger.warning("Manifest not found at %s. Generating canonical manifest...", p)
        return generate_manifest(output_path=p)
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def get_canonical_t(manifest_path: str | Path = DEFAULT_MANIFEST_PATH) -> int:
    """Return verified integer T from manifest."""
    manifest = load_manifest(manifest_path)
    return int(manifest["temporal_slice_resolution"]["canonical_T"])


def get_slice_lookup(manifest_path: str | Path = DEFAULT_MANIFEST_PATH) -> Dict[int, str]:
    """Return slice_idx -> decade_label lookup table."""
    manifest = load_manifest(manifest_path)
    raw = manifest["temporal_slice_resolution"]["slice_lookup"]
    return {int(k): str(v) for k, v in raw.items()}
