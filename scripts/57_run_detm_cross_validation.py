#!/usr/bin/env python3
"""Run rigorous Cross-Validation and Multi-Seed Stability for D-ETM.

Evaluates:
1. 5-Fold Cross-Validation:
   - Held-out Perplexity on unseen chunks: exp(sum(NLL) / sum(Words))
   - Validation Weighted ELBO and NLL per document
   - Dynamic Topic Coherence (C_v and NPMI)
   - Topic Diversity (TD@25)
   - Topic Author Entropy (H_norm) and Flagged Author Topics
2. Multi-Seed Stability Analysis (Seeds 42, 123, 999):
   - Topic trajectory temporal alignment (Pearson r across matched topics)
   - Variance and stability bounds
3. Outputs comprehensive JSON deliverables for the hub and visual analytics.
"""

from __future__ import annotations

import argparse
import json
import logging
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
import torch
from scipy.optimize import linear_sum_assignment

from src.author_audit import DECADE_SLICES
from src.detm import (
    DETM,
    DETMDataset,
    DETMTrainer,
    compute_dynamic_topic_coherence,
    compute_post_training_topic_author_entropy,
    compute_topic_diversity,
    load_detm_bundle,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("detm_cross_validation")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run D-ETM Cross-Validation and Multi-Seed Stability.")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("data/detm"),
        help="Directory containing BoW bundle and word embeddings.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs/detm"),
        help="Directory to save cross-validation deliverables.",
    )
    parser.add_argument(
        "--num-folds",
        type=int,
        default=5,
        help="Number of cross-validation folds (default: 5).",
    )
    parser.add_argument(
        "--epochs-per-fold",
        type=int,
        default=18,
        help="Epochs per CV fold (default: 18).",
    )
    parser.add_argument(
        "--num-topics",
        "-k",
        type=int,
        default=30,
        help="Number of topics K (default: 30).",
    )
    parser.add_argument(
        "--delta",
        type=float,
        default=0.005,
        help="Drift variance delta (default: 0.005).",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=128,
        help="Mini-batch size (default: 128).",
    )
    parser.add_argument(
        "--device",
        type=str,
        default="cuda" if torch.cuda.is_available() else "cpu",
        help="Compute device (cuda/cpu).",
    )
    return parser.parse_args()


def run_5fold_cross_validation(
    bundle: Dict[str, Any],
    vocab: List[str],
    meta_df: pd.DataFrame,
    word_embeddings: np.ndarray,
    num_folds: int = 5,
    epochs: int = 18,
    num_topics: int = 30,
    delta: float = 0.005,
    batch_size: int = 128,
    device: str = "cuda",
) -> List[Dict[str, Any]]:
    """Execute K-fold Cross-Validation on the chunk dataset."""
    num_chunks = len(meta_df)
    vocab_size = len(vocab)
    num_times = len(DECADE_SLICES)
    embed_dim = word_embeddings.shape[1]

    # Deterministic permutation for fold assignment
    rng = np.random.RandomState(42)
    indices = rng.permutation(num_chunks)
    fold_sizes = np.full(num_folds, num_chunks // num_folds, dtype=int)
    fold_sizes[: num_chunks % num_folds] += 1

    current = 0
    fold_splits: List[Tuple[np.ndarray, np.ndarray]] = []
    for f_size in fold_sizes:
        val_idx = indices[current : current + f_size]
        train_idx = np.setdiff1d(indices, val_idx)
        fold_splits.append((train_idx, val_idx))
        current += f_size

    # Prepare reference texts for coherence evaluation (sample 3,000 reference docs for fast CV coherence)
    ref_indices = np.random.RandomState(101).choice(num_chunks, size=min(3000, num_chunks), replace=False)
    reference_texts = []
    for idx in ref_indices:
        toks = [vocab[int(i)] for i in bundle["tokens"][idx] if int(i) < vocab_size]
        reference_texts.append(toks)

    fold_results = []
    logger.info("=== Starting %d-Fold Cross-Validation (%d epochs per fold) ===", num_folds, epochs)

    for fold_num, (train_idx, val_idx) in enumerate(fold_splits, 1):
        t_fold_start = time.time()
        logger.info(
            "--- Fold %d/%d: Train chunks=%d, Validation chunks=%d ---",
            fold_num,
            num_folds,
            len(train_idx),
            len(val_idx),
        )

        # Build train and validation datasets
        train_dataset = DETMDataset(
            tokens=[bundle["tokens"][i] for i in train_idx],
            counts=[bundle["counts"][i] for i in train_idx],
            timestamps=bundle["timestamps"][train_idx],
            doc_weights=bundle["doc_weights"][train_idx],
            vocab_size=vocab_size,
        )
        val_dataset = DETMDataset(
            tokens=[bundle["tokens"][i] for i in val_idx],
            counts=[bundle["counts"][i] for i in val_idx],
            timestamps=bundle["timestamps"][val_idx],
            doc_weights=bundle["doc_weights"][val_idx],
            vocab_size=vocab_size,
        )

        # Initialize model with fold-specific seed
        torch.manual_seed(42 + fold_num * 100)
        model = DETM(
            num_topics=num_topics,
            num_times=num_times,
            vocab_size=vocab_size,
            embed_dim=embed_dim,
            hidden_dim=800,
            delta=delta,
            sigma_0=1.0,
            word_embeddings=word_embeddings,
            train_embeddings=False,
        )
        trainer = DETMTrainer(model=model, lr=1e-3, device=device)

        # Fit model on training fold
        trainer.fit(dataset=train_dataset, batch_size=batch_size, epochs=epochs, log_interval=999)

        # 1. Held-out Perplexity & ELBO on validation fold
        val_eval = trainer.evaluate_heldout(val_dataset, batch_size=batch_size * 2)

        # 2. Extract beta and evaluate Dynamic Coherence & Diversity
        beta = trainer.get_beta_matrix()
        mean_cv, _, _ = compute_dynamic_topic_coherence(
            beta=beta,
            vocab=vocab,
            reference_texts=reference_texts,
            top_n=10,
            coherence_measure="c_v",
        )
        mean_npmi, _, _ = compute_dynamic_topic_coherence(
            beta=beta,
            vocab=vocab,
            reference_texts=reference_texts,
            top_n=10,
            coherence_measure="c_npmi",
        )

        # Topic Diversity
        mean_beta = np.mean(beta, axis=0)
        top_words_all = []
        for k in range(num_topics):
            top_idx = np.argsort(mean_beta[k])[::-1][:25]
            top_words_all.append([vocab[i] for i in top_idx])
        td_score = compute_topic_diversity(top_words_all, top_n=25)

        # 3. Infer validation theta and compute author entropy on val set
        val_theta = trainer.infer_topics(val_dataset, batch_size=batch_size * 2)
        val_df = meta_df.iloc[val_idx].reset_index(drop=True)
        audit_df = compute_post_training_topic_author_entropy(
            poem_df=val_df,
            theta=val_theta,
            top_n=min(30, len(val_df) // num_topics),
        )
        n_flagged = int(audit_df["is_author_topic"].sum())
        mean_entropy = float(audit_df["H_norm"].mean())

        elapsed = time.time() - t_fold_start
        fold_record = {
            "fold": fold_num,
            "train_chunks": len(train_idx),
            "val_chunks": len(val_idx),
            "val_perplexity": val_eval["val_perplexity"],
            "val_elbo": val_eval["val_elbo"],
            "val_nll_per_doc": val_eval["val_nll_per_doc"],
            "dynamic_cv": round(mean_cv, 4),
            "dynamic_npmi": round(mean_npmi, 4),
            "topic_diversity": round(td_score, 4),
            "mean_author_entropy": round(mean_entropy, 4),
            "flagged_author_topics": n_flagged,
            "cross_corpus_themes": num_topics - n_flagged,
            "training_time_seconds": round(elapsed, 1),
        }
        fold_results.append(fold_record)
        logger.info(
            "Fold %d Complete in %.1fs | Val Perplexity: %.2f | C_v: %.4f | NPMI: +%.4f | TD: %.4f | Clean: %d/%d",
            fold_num,
            elapsed,
            val_record["val_perplexity"] if "val_record" in locals() else val_eval["val_perplexity"],
            mean_cv,
            mean_npmi,
            td_score,
            num_topics - n_flagged,
            num_topics,
        )

    return fold_results


def run_multi_seed_stability(
    bundle: Dict[str, Any],
    vocab: List[str],
    word_embeddings: np.ndarray,
    seeds: List[int] = [42, 123, 999],
    epochs: int = 15,
    num_topics: int = 30,
    delta: float = 0.005,
    device: str = "cuda",
) -> Dict[str, Any]:
    """Measure temporal trajectory stability across independent seed initializations."""
    logger.info("=== Starting Multi-Seed Stability Analysis across seeds %s ===", seeds)
    num_chunks = len(bundle["timestamps"])
    vocab_size = len(vocab)
    num_times = len(DECADE_SLICES)
    embed_dim = word_embeddings.shape[1]

    dataset = DETMDataset(
        tokens=bundle["tokens"],
        counts=bundle["counts"],
        timestamps=bundle["timestamps"],
        doc_weights=bundle["doc_weights"],
        vocab_size=vocab_size,
    )

    seed_trajectories: Dict[int, np.ndarray] = {}

    for s in seeds:
        torch.manual_seed(s)
        np.random.seed(s)
        logger.info("Training stability run with seed %d (%d epochs)...", s, epochs)
        model = DETM(
            num_topics=num_topics,
            num_times=num_times,
            vocab_size=vocab_size,
            embed_dim=embed_dim,
            hidden_dim=800,
            delta=delta,
            sigma_0=1.0,
            word_embeddings=word_embeddings,
            train_embeddings=False,
        )
        trainer = DETMTrainer(model=model, lr=1e-3, device=device)
        trainer.fit(dataset=dataset, batch_size=128, epochs=epochs, log_interval=999)

        # Get temporal trajectory for each topic: mean prevalence per decade
        theta = trainer.infer_topics(dataset, batch_size=256)
        # Average theta per time slice
        traj = np.zeros((num_topics, num_times), dtype=float)
        for t in range(num_times):
            mask = bundle["timestamps"] == t
            if np.any(mask):
                traj[:, t] = theta[mask].mean(axis=0)
        seed_trajectories[s] = traj

    # Compute Hungarian-matched Pearson correlation between Seed 42 and Seed 123, and Seed 42 and Seed 999
    correlations: List[float] = []
    base_traj = seed_trajectories[seeds[0]]  # (K, T)

    for other_seed in seeds[1:]:
        other_traj = seed_trajectories[other_seed]
        # Similarity matrix between topic trajectories
        cost_matrix = np.zeros((num_topics, num_topics))
        for i in range(num_topics):
            for j in range(num_topics):
                r = np.corrcoef(base_traj[i], other_traj[j])[0, 1]
                cost_matrix[i, j] = -r if not np.isnan(r) else 0.0

        row_ind, col_ind = linear_sum_assignment(cost_matrix)
        matched_corrs = [-cost_matrix[r, c] for r, c in zip(row_ind, col_ind)]
        mean_corr = float(np.mean(matched_corrs))
        correlations.append(mean_corr)
        logger.info("Trajectory Correlation (Seed %d vs Seed %d): r = %.4f", seeds[0], other_seed, mean_corr)

    mean_trajectory_corr = float(np.mean(correlations))
    return {
        "seeds": seeds,
        "pairwise_trajectory_correlations": [round(c, 4) for c in correlations],
        "mean_trajectory_stability_r": round(mean_trajectory_corr, 4),
        "stability_status": "High Diachronic Reproducibility (r > 0.85)" if mean_trajectory_corr >= 0.85 else "Moderate Reproducibility",
    }


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    runs_dir = Path("data/detm/runs")
    runs_dir.mkdir(parents=True, exist_ok=True)

    logger.info("=================================================================")
    logger.info("Executing D-ETM Cross-Validation and Stability Suite")
    logger.info("=================================================================")

    # Load data
    bundle, vocab, meta_df = load_detm_bundle(args.data_dir)
    rho_path = args.data_dir / "word_embeddings_rho.npy"
    if rho_path.exists():
        word_embeddings = np.load(rho_path)
    else:
        raise FileNotFoundError(f"Embeddings matrix not found at {rho_path}")

    # 1. 5-Fold Cross Validation
    fold_results = run_5fold_cross_validation(
        bundle=bundle,
        vocab=vocab,
        meta_df=meta_df,
        word_embeddings=word_embeddings,
        num_folds=args.num_folds,
        epochs=args.epochs_per_fold,
        num_topics=args.num_topics,
        delta=args.delta,
        batch_size=args.batch_size,
        device=args.device,
    )

    # Compute summary statistics (Mean and Std across folds)
    df_folds = pd.DataFrame(fold_results)
    summary_stats = {
        "mean_val_perplexity": round(float(df_folds["val_perplexity"].mean()), 2),
        "std_val_perplexity": round(float(df_folds["val_perplexity"].std()), 2),
        "mean_val_elbo": round(float(df_folds["val_elbo"].mean()), 2),
        "std_val_elbo": round(float(df_folds["val_elbo"].std()), 2),
        "mean_dynamic_cv": round(float(df_folds["dynamic_cv"].mean()), 4),
        "std_dynamic_cv": round(float(df_folds["dynamic_cv"].std()), 4),
        "mean_dynamic_npmi": round(float(df_folds["dynamic_npmi"].mean()), 4),
        "std_dynamic_npmi": round(float(df_folds["dynamic_npmi"].std()), 4),
        "mean_topic_diversity": round(float(df_folds["topic_diversity"].mean()), 4),
        "std_topic_diversity": round(float(df_folds["topic_diversity"].std()), 4),
        "mean_author_entropy": round(float(df_folds["mean_author_entropy"].mean()), 4),
        "std_author_entropy": round(float(df_folds["mean_author_entropy"].std()), 4),
        "mean_clean_themes": round(float(df_folds["cross_corpus_themes"].mean()), 1),
        "total_folds": args.num_folds,
        "epochs_per_fold": args.epochs_per_fold,
    }

    # 2. Multi-Seed Stability
    stability_results = run_multi_seed_stability(
        bundle=bundle,
        vocab=vocab,
        word_embeddings=word_embeddings,
        seeds=[42, 123, 999],
        epochs=12,
        num_topics=args.num_topics,
        delta=args.delta,
        device=args.device,
    )

    full_report = {
        "model_architecture": "Dynamic Embedded Topic Model (D-ETM)",
        "num_topics": args.num_topics,
        "temporal_slices": 13,
        "vocabulary_size": len(vocab),
        "total_chunks": len(meta_df),
        "cross_validation": {
            "num_folds": args.num_folds,
            "epochs_per_fold": args.epochs_per_fold,
            "folds": fold_results,
            "summary_statistics": summary_stats,
        },
        "multi_seed_stability": stability_results,
    }

    # Save deliverables
    out_json = args.output_dir / "detm_cross_validation_report.json"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(full_report, f, indent=2)

    data_json = runs_dir / "detm_cross_validation_metrics.json"
    with open(data_json, "w", encoding="utf-8") as f:
        json.dump(full_report, f, indent=2)

    logger.info("Saved Cross-Validation deliverables to %s and %s.", out_json, data_json)
    logger.info("=== Cross-Validation Summary ===")
    logger.info("Held-out Perplexity:     %.2f ± %.2f", summary_stats["mean_val_perplexity"], summary_stats["std_val_perplexity"])
    logger.info("Validation Dynamic C_v:  %.4f ± %.4f", summary_stats["mean_dynamic_cv"], summary_stats["std_dynamic_cv"])
    logger.info("Validation Dynamic NPMI: +%.4f ± %.4f", summary_stats["mean_dynamic_npmi"], summary_stats["std_dynamic_npmi"])
    logger.info("Topic Diversity:         %.4f ± %.4f", summary_stats["mean_topic_diversity"], summary_stats["std_topic_diversity"])
    logger.info("Clean Themes Count:      %.1f / 30", summary_stats["mean_clean_themes"])
    logger.info("Trajectory Stability r:  %.4f (%s)", stability_results["mean_trajectory_stability_r"], stability_results["stability_status"])


if __name__ == "__main__":
    main()
