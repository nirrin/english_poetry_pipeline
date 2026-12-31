#!/usr/bin/env python3
"""WP2.2 Stage 11 (Method D): Distributional embedding candidate discovery (Word2Vec + FastText strictly on A_discovery)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
from gensim.models import FastText, Word2Vec

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from wp2.scanner.lib.provenance import (
    atomic_write_json,
    atomic_write_parquet,
    git_commit_sha,
    load_config,
    resolve_path,
    utc_now_iso,
)
from wp2.scanner.lib.tokenizer import tokenize_with_structure


def main() -> None:
    ap = argparse.ArgumentParser(description="WP2.2 Stage 11 (Method D): CPU Word2Vec + FastText on A_discovery")
    ap.add_argument("--config", default="wp2/scanner/config/wp22.yaml")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--status", action="store_true")
    args = ap.parse_args()

    cfg = load_config(args.config)
    disc_dir = resolve_path(cfg["paths"]["discovery_dir"])
    work_dir = resolve_path(cfg["paths"]["work_dir"])
    summary_json = work_dir / "checkpoints" / "method_d_embeddings_summary.json"
    out_parquet = disc_dir / "embedding_neighbors_a_discovery.parquet"

    if args.status:
        print(summary_json.read_text(encoding="utf-8") if summary_json.exists() else json.dumps({"status": "not_run"}))
        return

    # Strictly A_discovery poems ONLY
    disc_ids = set(pd.read_csv(disc_dir / "a_discovery_ids.csv")["canonical_poem_id"].astype(str))
    corpus_df = pd.read_parquet(
        resolve_path(cfg["input"]["corpus_index_parquet"]),
        columns=["canonical_poem_id", "partition", "poem_text"],
    )
    corpus_df = corpus_df[
        (corpus_df["partition"] == "A") & (corpus_df["canonical_poem_id"].astype(str).isin(disc_ids))
    ].sort_values("canonical_poem_id")

    print(f"[11_embedding_discovery] Tokenizing {len(corpus_df)} A_discovery poems into line-level sequences...")
    sentences: list[list[str]] = []
    for body in corpus_df["poem_text"]:
        for line in str(body).splitlines():
            toks, _ = tokenize_with_structure(line)
            if len(toks) >= 2:
                sentences.append([t.key for t in toks])

    seed = int(cfg["input"]["seed"])
    topn = int(cfg["discovery"]["embedding_neighbors_per_anchor"])
    anchors = pd.read_csv(resolve_path(cfg["paths"]["config_dir"]) / "seed_senses.csv")["lemma"].astype(str).str.casefold().unique().tolist()
    # Add key historical/domain anchors present in corpus
    anchors = sorted(set(anchors) | {"linnet", "thrush", "skylark", "nightingale", "swallow", "rook", "starling", "plover", "curlew", "fowler", "plumage", "pinion", "beak", "talon", "eyrie", "roost", "flock", "fledgling", "birdsong"})

    print(f"[11_embedding_discovery] Training Word2Vec (dim=100, window=6, min_count=4) on {len(sentences)} lines...")
    w2v = Word2Vec(
        sentences=sentences,
        vector_size=100,
        window=6,
        min_count=4,
        workers=4,
        epochs=8,
        seed=seed,
    )

    print(f"[11_embedding_discovery] Training FastText (dim=100, window=6, min_count=4) on {len(sentences)} lines...")
    ft = FastText(
        sentences=sentences,
        vector_size=100,
        window=6,
        min_count=4,
        workers=4,
        epochs=6,
        seed=seed,
    )

    rows = []
    for model_name, model in [("word2vec_a_discovery", w2v), ("fasttext_a_discovery", ft)]:
        kv = model.wv
        for anc in anchors:
            if anc not in kv:
                continue
            for rank, (nbr, sim) in enumerate(kv.most_similar(anc, topn=topn), start=1):
                if len(nbr) < 3 or not any(ch.isalpha() for ch in nbr):
                    continue
                rows.append(
                    {
                        "neighbor_form": nbr,
                        "anchor_term": anc,
                        "model": model_name,
                        "rank": rank,
                        "cosine_similarity": round(float(sim), 4),
                        "discovery_partition": "A_discovery",
                        "historical_status": "unverified",
                    }
                )

    df = pd.DataFrame(rows)
    # Aggregate best similarity and anchor support per neighbor
    agg = (
        df.groupby("neighbor_form", as_index=False)
        .agg(
            max_similarity=("cosine_similarity", "max"),
            n_anchors=("anchor_term", "nunique"),
            models=("model", lambda s: "|".join(sorted(set(s)))),
            top_anchors=("anchor_term", lambda s: "|".join(sorted(set(s))[:5])),
        )
        .sort_values(["n_anchors", "max_similarity"], ascending=[False, False])
        .reset_index(drop=True)
    )
    atomic_write_parquet(df, out_parquet)
    atomic_write_parquet(agg, disc_dir / "embedding_neighbors_aggregated.parquet")

    summary = {
        "stage": "11_embedding_discovery",
        "created_at": utc_now_iso(),
        "git_commit": git_commit_sha(),
        "discovery_poems": int(len(corpus_df)),
        "line_sequences": int(len(sentences)),
        "w2v_vocab_size": int(len(w2v.wv)),
        "ft_vocab_size": int(len(ft.wv)),
        "anchors_queried": len(anchors),
        "raw_neighbor_rows": int(len(df)),
        "unique_neighbors": int(len(agg)),
        "top_30_multi_anchor_neighbors": agg.head(30)["neighbor_form"].tolist(),
    }
    atomic_write_json(summary_json, summary)
    print(f"[11_embedding_discovery] DONE | unique_neighbors={len(agg)} | top={summary['top_30_multi_anchor_neighbors'][:15]}")


if __name__ == "__main__":
    main()
