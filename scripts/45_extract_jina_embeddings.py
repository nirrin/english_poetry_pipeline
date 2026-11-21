"""Extract 8k long-context embeddings using jinaai/jina-embeddings-v3.

Encodes full poetic texts (up to 8,192 tokens) using SentenceTransformers with
the 'text-matching' LoRA adapter tuned specifically for symmetric semantic similarity
and density clustering. Employs adaptive length-bucketed batching to eliminate
padding overhead and prevent vRAM exhaustion on long historical narratives.
"""

from __future__ import annotations

import argparse
import logging
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sentence_transformers import SentenceTransformer
from tqdm import tqdm

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--parquet",
        type=Path,
        default=Path("data/corpus/parsed_poems.parquet"),
        help="Path to input parsed poems parquet file",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/cache/parsed_poems_embeddings_jina_v3.npy"),
        help="Path to output numpy embeddings file",
    )
    parser.add_argument(
        "--model-name",
        type=str,
        default="jinaai/jina-embeddings-v3",
        help="HuggingFace model ID or local directory",
    )
    parser.add_argument(
        "--task",
        type=str,
        default="text-matching",
        choices=[
            "text-matching",
            "separation",
            "retrieval.passage",
            "retrieval.query",
            "classification",
        ],
        help="Task-specific LoRA adapter (text-matching is optimal for symmetric clustering)",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=16,
        help="Base batch size for short poems",
    )
    parser.add_argument(
        "--max-length",
        type=int,
        default=8192,
        help="Maximum token sequence length (up to 8,192)",
    )
    parser.add_argument(
        "--dimensions",
        type=int,
        default=1024,
        help="Embedding dimensions (Matryoshka representation: 1024, 768, 512, etc.)",
    )
    parser.add_argument(
        "--device",
        type=str,
        default="cuda" if torch.cuda.is_available() else "cpu",
        help="Device to run inference on",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if not args.parquet.exists():
        logger.error("Corpus file %s not found!", args.parquet)
        sys.exit(1)

    args.output.parent.mkdir(parents=True, exist_ok=True)

    logger.info("Loading corpus from %s ...", args.parquet)
    df = pd.read_parquet(args.parquet)
    total_poems = len(df)
    logger.info("Loaded %d poems across %d authors.", total_poems, df["author"].nunique())

    docs = df["poem_text"].tolist()

    logger.info(
        "Loading SentenceTransformer('%s') on device '%s' (task='%s', max_length=%d, dim=%d) ...",
        args.model_name,
        args.device,
        args.task,
        args.max_length,
        args.dimensions,
    )

    t_start = time.time()
    model = SentenceTransformer(
        args.model_name,
        trust_remote_code=True,
        device=args.device,
    )
    model.max_seq_length = args.max_length

    # Use half-precision on CUDA for speed and lower vRAM footprint
    if "cuda" in args.device and torch.cuda.is_available():
        dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        model.to(dtype)
        logger.info("Cast model to %s for accelerated GPU inference.", dtype)

    # Sort documents by approximate word length to prevent wasteful padding and OOMs
    logger.info("Sorting %d poems by length for adaptive bucketed batching ...", total_poems)
    lengths = [len(p.split()) for p in docs]
    indices = sorted(range(total_poems), key=lambda i: lengths[i])
    sorted_texts = [docs[i] for i in indices]

    logger.info("Starting embedding encoding for %d poems ...", total_poems)
    t0 = time.time()
    embeddings_list = []
    i = 0
    pbar = tqdm(total=total_poems, desc="Encoding Jina-v3 8k embeddings")

    while i < total_poems:
        cur_len = lengths[indices[i]]
        if cur_len < 300:
            bs = args.batch_size
        elif cur_len < 1000:
            bs = max(1, args.batch_size // 2)
        elif cur_len < 2500:
            bs = max(1, args.batch_size // 4)
        elif cur_len < 5000:
            bs = max(1, args.batch_size // 8)
        else:
            bs = 1

        chunk = sorted_texts[i : i + bs]
        encode_kwargs = {
            "batch_size": len(chunk),
            "show_progress_bar": False,
            "normalize_embeddings": True,
            "task": args.task,
        }
        if args.dimensions < 1024:
            encode_kwargs["truncate_dim"] = args.dimensions

        with torch.no_grad():
            emb = model.encode(chunk, **encode_kwargs)

        if isinstance(emb, torch.Tensor):
            emb = emb.cpu().numpy()
        embeddings_list.append(emb)

        i += len(chunk)
        pbar.update(len(chunk))

    pbar.close()

    # Reassemble and invert sorting back to original parquet index order
    logger.info("Reassembling embeddings matrix into original corpus order ...")
    all_sorted = np.vstack(embeddings_list)
    inv_indices = [0] * total_poems
    for pos, orig in enumerate(indices):
        inv_indices[orig] = pos
    embeddings = np.asarray(all_sorted[inv_indices], dtype=np.float32)

    # Ensure strict spherical unit norm (essential for cosine distance metrics in UMAP/HDBSCAN)
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    embeddings = embeddings / norms

    elapsed = time.time() - t0
    logger.info(
        "Encoded %d poems in %.1fs (%.1f poems/sec). Final matrix shape: %s",
        total_poems,
        elapsed,
        total_poems / elapsed if elapsed > 0 else 0,
        embeddings.shape,
    )

    np.save(args.output, embeddings)
    logger.info("Saved normalized embeddings matrix to %s", args.output)

    # Sanity checks
    nan_count = int(np.isnan(embeddings).sum())
    inf_count = int(np.isinf(embeddings).sum())
    mean_norm = float(np.mean(np.linalg.norm(embeddings, axis=1)))
    logger.info(
        "Quality sanity check: NaNs=%d, Infs=%d, Mean L2 Norm=%.4f",
        nan_count,
        inf_count,
        mean_norm,
    )
    if nan_count > 0 or inf_count > 0 or abs(mean_norm - 1.0) > 1e-3:
        logger.error("Sanity check failed: embeddings matrix corrupted!")
        sys.exit(1)

    print("\n" + "=" * 65)
    print("JINA-V3 8K EMBEDDING EXTRACTION COMPLETE")
    print("=" * 65)
    print(f"Model: {args.model_name}")
    print(f"Task Adapter: {args.task}")
    print(f"Max Sequence Length: {args.max_length} tokens (8,192 long-context)")
    print(f"Poems Encoded: {embeddings.shape[0]:,}")
    print(f"Embedding Dimensions: {embeddings.shape[1]}")
    print(f"Output File: {args.output}")
    print(f"Total Elapsed Time: {time.time() - t_start:.2f}s")
    print("=" * 65 + "\n")


if __name__ == "__main__":
    main()
