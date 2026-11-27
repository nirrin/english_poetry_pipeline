"""Phase 1: Blind Topic Evidence Profiles.

Constructs an auditable, label-free evidence dossier for each of the 30 topics
(T00-T29), recording top evolving terms, author-stratified high-loading exemplars,
and paired (theta, option_a_weight) audit values.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

from src.validation.manifest import get_slice_lookup, load_manifest
from src.validation.text_registry import DualOffsetRegistry

logger = logging.getLogger(__name__)

DEFAULT_RUN_DIR = Path("data/detm/runs/detm_k30_delta0.005_seed42")
DEFAULT_PROFILES_JSON = Path("artifacts/topic_evidence_profiles.json")


def build_topic_evidence_profiles(
    run_dir: Path = DEFAULT_RUN_DIR,
    manifest_path: Path = Path("artifacts/manifest.json"),
    output_path: Path = DEFAULT_PROFILES_JSON,
    exemplars_per_author: int = 2,
    max_exemplars_per_topic: int = 15,
) -> Dict[str, Any]:
    """Generate blinded topic evidence profiles for all K topics."""
    run_dir = Path(run_dir)
    output_path = Path(output_path)

    # 1. Load manifest and verify T
    manifest = load_manifest(manifest_path)
    canonical_t = manifest["temporal_slice_resolution"]["canonical_T"]
    slice_lookup = get_slice_lookup(manifest_path)

    # 2. Load D-ETM matrices and vocabulary
    beta_path = run_dir / "beta_dynamic.npy"
    theta_path = run_dir / "theta_chunks.npy"
    vocab_path = Path("data/detm/vocab.json")

    if not beta_path.exists() or not theta_path.exists() or not vocab_path.exists():
        raise FileNotFoundError("Missing beta_dynamic.npy, theta_chunks.npy, or vocab.json")

    beta = np.load(beta_path)  # (T, K, V)
    theta = np.load(theta_path)  # (N, K)

    with open(vocab_path, "r", encoding="utf-8") as f:
        vocab = json.load(f)

    num_times, num_topics, vocab_size = beta.shape
    assert num_times == canonical_t, f"Beta shape T={num_times} != manifest canonical T={canonical_t}"

    # 3. Load Dual Offset Registry
    registry = DualOffsetRegistry()
    reg_df = registry.df.copy()
    assert len(reg_df) == len(theta), f"Registry rows {len(reg_df)} != theta rows {len(theta)}"

    profiles: Dict[str, Any] = {}

    logger.info("Building blinded evidence profiles for %d topics...", num_topics)
    for k in range(num_topics):
        topic_id = f"T{k:02d}"

        # Dynamic top words per time slice
        dynamic_words: Dict[str, List[str]] = {}
        for t_idx in range(canonical_t):
            decade_label = slice_lookup.get(t_idx, f"slice_{t_idx}")
            top_word_indices = np.argsort(beta[t_idx, k])[::-1][:15]
            dynamic_words[decade_label] = [vocab[idx] for idx in top_word_indices]

        # Static overall top words (mean across time)
        mean_beta_k = beta[:, k, :].mean(axis=0)
        top_static_indices = np.argsort(mean_beta_k)[::-1][:25]
        static_top_terms = [vocab[idx] for idx in top_static_indices]

        # Early (1800s-1820s) vs Late (1900s-1920s) lexical drift
        early_beta = beta[:3, k, :].mean(axis=0)
        late_beta = beta[-3:, k, :].mean(axis=0)
        drift_diff = late_beta - early_beta

        emerging_indices = np.argsort(drift_diff)[::-1][:10]
        declining_indices = np.argsort(drift_diff)[:10]

        emerging_words = [vocab[idx] for idx in emerging_indices if late_beta[idx] > 0.001]
        declining_words = [vocab[idx] for idx in declining_indices if early_beta[idx] > 0.001]

        # Author concentration and Shannon entropy on chunk-level posterior loading
        theta_k = theta[:, k]
        reg_df["theta_k"] = theta_k

        author_totals = reg_df.groupby("author_id")["theta_k"].sum()
        total_author_mass = author_totals.sum()
        author_shares = (author_totals / max(1e-12, total_author_mass)).values
        author_shares = author_shares[author_shares > 0]

        shannon_h = float(-np.sum(author_shares * np.log(author_shares)))
        num_active_authors = len(author_shares)
        max_h = float(np.log(max(1, num_active_authors)))
        h_norm = float(shannon_h / max(1e-12, max_h)) if max_h > 0 else 0.0
        exp_shannon = float(np.exp(shannon_h))
        herfindahl = float(np.sum(author_shares ** 2))
        inv_herfindahl = float(1.0 / herfindahl) if herfindahl > 0 else 0.0

        top_authors = [
            {"author_id": a_id, "mass": round(float(mass), 4), "share": round(float(mass / total_author_mass), 4)}
            for a_id, mass in author_totals.sort_values(ascending=False).head(5).items()
        ]

        # Author-stratified exemplars with Option A weights audited
        sorted_chunks = reg_df.sort_values(by="theta_k", ascending=False)
        exemplars: List[Dict[str, Any]] = []
        author_seen: Dict[str, int] = {}

        for _, row in sorted_chunks.iterrows():
            a_id = row["author_id"]
            if author_seen.get(a_id, 0) >= exemplars_per_author:
                continue

            raw_txt = str(row["raw_text"])
            clean_txt = str(row["cleaned_text"])
            preview_len = min(300, len(raw_txt))

            exemplars.append({
                "chunk_id": str(row["chunk_id"]),
                "poem_id": str(row["poem_id"]),
                "poem_title": str(row["poem_title"]),
                "author": str(row["author"]),
                "author_id": a_id,
                "decade_idx": int(row["decade_idx"]),
                "decade_label": str(row["decade_label"]),
                "publication_year": int(row["publication_year"]),
                "theta_loading": round(float(row["theta_k"]), 4),
                "option_a_weight": round(float(row["option_a_weight"]), 4),
                "raw_stanza_ref": str(row["raw_stanza_ref"]),
                "raw_text_excerpt": raw_txt[:preview_len] + ("..." if len(raw_txt) > preview_len else ""),
                "cleaned_text_excerpt": clean_txt[:preview_len] + ("..." if len(clean_txt) > preview_len else ""),
            })

            author_seen[a_id] = author_seen.get(a_id, 0) + 1
            if len(exemplars) >= max_exemplars_per_topic:
                break

        profiles[topic_id] = {
            "topic_id": topic_id,
            "numeric_id": k,
            "is_blinded": True,
            "top_terms_static": static_top_terms,
            "top_terms_dynamic": dynamic_words,
            "lexical_drift": {
                "emerging_words": emerging_words,
                "declining_words": declining_words,
            },
            "author_diversity_diagnostics": {
                "shannon_entropy": round(shannon_h, 4),
                "h_norm": round(h_norm, 4),
                "exp_shannon": round(exp_shannon, 4),
                "inverse_herfindahl": round(inv_herfindahl, 4),
                "top_authors": top_authors,
            },
            "exemplars": exemplars,
        }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(profiles, f, indent=2)

    logger.info("Saved %d blinded topic profiles to %s.", len(profiles), output_path)
    return profiles


def get_topic_profile(topic_id: str, profiles_path: Path = DEFAULT_PROFILES_JSON) -> Dict[str, Any]:
    """Retrieve evidence profile for specific topic ID (e.g. 'T25')."""
    p = Path(profiles_path)
    if not p.exists():
        build_topic_evidence_profiles(output_path=p)
    with open(p, "r", encoding="utf-8") as f:
        profiles = json.load(f)
    if topic_id not in profiles:
        raise KeyError(f"Topic {topic_id} not found in profiles (available: {list(profiles.keys())})")
    return profiles[topic_id]
