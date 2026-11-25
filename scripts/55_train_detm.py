#!/usr/bin/env python3
"""Phase 4 & Phase 5: Train & Evaluate Dynamic Embedded Topic Model (D-ETM).

Trains D-ETM with PyTorch and author-weighted ELBO on the sparse BoW bundle.
Evaluates:
1. Dynamic Topic Coherence (C_v and NPMI) per decade.
2. Topic Diversity (TD >= 0.75).
3. Topic Author Entropy H_norm(k) (detecting author-topic hijacking).
4. Saves fitted parameters (theta, beta, alpha) and validation metrics.
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd
import torch

from src.author_audit import DECADE_SLICES
from src.detm import (
    DETM,
    DETMDataset,
    DETMTrainer,
    load_detm_bundle,
    run_full_detm_evaluation,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger("train_detm")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train and evaluate D-ETM.")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("data/detm"),
        help="Directory containing detm_bow.npz, vocab.json, and word_embeddings_rho.npy",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/detm/runs"),
        help="Directory to save model checkpoints and inference outputs",
    )
    parser.add_argument(
        "--num-topics",
        "-k",
        type=int,
        default=30,
        help="Number of topics K (default: 30; recommended: 25-35)",
    )
    parser.add_argument(
        "--delta",
        type=float,
        default=0.005,
        help="Temporal drift variance parameter delta (default: 0.005)",
    )
    parser.add_argument(
        "--sigma-0",
        type=float,
        default=1.0,
        help="Initial topic embedding variance sigma_0 (default: 1.0)",
    )
    parser.add_argument(
        "--epochs",
        type=int,
        default=60,
        help="Number of training epochs (default: 60)",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=128,
        help="Mini-batch size (default: 128)",
    )
    parser.add_argument(
        "--lr",
        type=float,
        default=1e-3,
        help="Learning rate for AdamW optimizer (default: 1e-3)",
    )
    parser.add_argument(
        "--hidden-dim",
        type=int,
        default=800,
        help="Variational encoder hidden dimension (default: 800)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducibility (default: 42)",
    )
    parser.add_argument(
        "--device",
        type=str,
        default="cuda" if torch.cuda.is_available() else "cpu",
        help="Compute device (cuda/cpu)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    # Set random seeds for reproducibility
    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(args.seed)

    logger.info("=================================================================")
    logger.info("Starting D-ETM Training & Evaluation (K=%d, delta=%.4f)", args.num_topics, args.delta)
    logger.info("=================================================================")

    # 1. Load preprocessed corpus bundle and in-domain word embeddings
    logger.info("Loading D-ETM bundle from %s ...", args.data_dir)
    bundle, vocab, meta_df = load_detm_bundle(args.data_dir)
    vocab_size = len(vocab)
    num_times = len(DECADE_SLICES)
    logger.info("Corpus: %d chunks across %d time slices; Vocabulary V=%d.", len(meta_df), num_times, vocab_size)

    rho_path = args.data_dir / "word_embeddings_rho.npy"
    if rho_path.exists():
        logger.info("Loading in-domain Word2Vec embeddings from %s ...", rho_path)
        word_embeddings = np.load(rho_path)
        embed_dim = word_embeddings.shape[1]
    else:
        logger.warning("No precomputed word embeddings found at %s. Using random initialization.", rho_path)
        word_embeddings = None
        embed_dim = 300

    # 2. Build Dataset
    dataset = DETMDataset(
        tokens=bundle["tokens"],
        counts=bundle["counts"],
        timestamps=bundle["timestamps"],
        doc_weights=bundle["doc_weights"],
        vocab_size=vocab_size,
    )

    # 3. Initialize D-ETM model
    logger.info(
        "Initializing D-ETM (K=%d, T=%d, V=%d, L=%d, hidden=%d, delta=%.4f) on %s ...",
        args.num_topics,
        num_times,
        vocab_size,
        embed_dim,
        args.hidden_dim,
        args.delta,
        args.device,
    )
    model = DETM(
        num_topics=args.num_topics,
        num_times=num_times,
        vocab_size=vocab_size,
        embed_dim=embed_dim,
        hidden_dim=args.hidden_dim,
        delta=args.delta,
        sigma_0=args.sigma_0,
        word_embeddings=word_embeddings,
        train_embeddings=False,
    )

    trainer = DETMTrainer(
        model=model,
        lr=args.lr,
        device=args.device,
    )

    # 4. Train model with author-weighted ELBO
    history = trainer.fit(
        dataset=dataset,
        batch_size=args.batch_size,
        epochs=args.epochs,
        log_interval=10,
    )

    # 5. Infer representations across entire corpus
    logger.info("Inferring topic proportions theta and extracting dynamic topics beta...")
    theta_chunks = trainer.infer_topics(dataset, batch_size=args.batch_size * 2)
    beta = trainer.get_beta_matrix()       # (T, K, V)
    alpha = trainer.get_alpha_matrix()     # (T, K, L)

    # 6. Evaluation: Dynamic Coherence, Diversity, and Author Entropy
    logger.info("Preparing reference texts for dynamic coherence calculation...")
    # Tokenized reference texts from metadata
    meta_df_reset = meta_df.reset_index(drop=True)
    reference_texts = []
    for tok_indices in bundle["tokens"]:
        tok_words = [vocab[int(i)] for i in tok_indices if int(i) < len(vocab)]
        reference_texts.append(tok_words)

    # Evaluation: Dynamic Coherence, Diversity, and Author Entropy
    eval_results = run_full_detm_evaluation(
        beta=beta,
        theta=theta_chunks,
        vocab=vocab,
        reference_texts=reference_texts,
        poem_df=meta_df_reset,
        time_slices=DECADE_SLICES,
        top_n_coherence=10,
        top_n_diversity=25,
        author_top_n=50,
    )
    metrics = eval_results["metrics"]
    logger.info("=== Evaluation Metrics (K=%d) ===", args.num_topics)
    logger.info("Dynamic Topic Coherence (C_v):    %.4f", metrics["mean_dynamic_cv"])
    logger.info("Dynamic Topic Coherence (NPMI):   %.4f", metrics["mean_dynamic_npmi"])
    logger.info("Topic Diversity (TD@25):           %.4f (Target >= 0.75)", metrics["topic_diversity"])
    logger.info("Author-Topics Flagged:            %d / %d", metrics["flagged_author_topics_count"], args.num_topics)
    logger.info("Mean Topic Author Entropy:        %.4f", metrics["mean_topic_author_entropy"])

    # 7. Save model checkpoint and deliverables
    run_name = f"detm_k{args.num_topics}_delta{args.delta}_seed{args.seed}"
    run_dir = args.output_dir / run_name
    run_dir.mkdir(parents=True, exist_ok=True)

    # Save model checkpoint
    model_ckpt_path = run_dir / "detm_model.pt"
    torch.save({
        "model_state_dict": model.state_dict(),
        "config": vars(args),
        "history": history,
        "metrics": metrics,
    }, model_ckpt_path)
    logger.info("Saved model checkpoint to %s.", model_ckpt_path)

    # Save arrays
    np.save(run_dir / "theta_chunks.npy", theta_chunks)
    np.save(run_dir / "beta_dynamic.npy", beta)
    np.save(run_dir / "alpha_trajectory.npy", alpha)

    # Save metrics JSON
    with open(run_dir / "metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    # Save author audit CSV
    eval_results["author_audit"].to_csv(run_dir / "topic_author_entropy_audit.csv", index=False)

    logger.info("=== D-ETM Training and Evaluation Complete! Deliverables saved to %s ===", run_dir)


if __name__ == "__main__":
    main()
