#!/usr/bin/env python3
"""WP2.2 Stage 01: Stratified reserve-first Corpus A split (A_discovery / A_holdout) protecting WP2.3 audit."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from wp2.scanner.lib.provenance import (
    atomic_write_json,
    atomic_write_parquet,
    git_commit_sha,
    load_config,
    resolve_path,
    sha256_json,
    utc_now_iso,
)


def main() -> None:
    ap = argparse.ArgumentParser(description="WP2.2 Stage 01: Freeze Corpus A discovery/holdout split")
    ap.add_argument("--config", default="wp2/scanner/config/wp22.yaml")
    ap.add_argument("--freeze", action="store_true", help="Freeze the split immutably")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    cfg = load_config(args.config)
    priv_dir = resolve_path(cfg["paths"]["private_partitions_dir"])
    disc_dir = resolve_path(cfg["paths"]["discovery_dir"])
    part_parquet = priv_dir / "a_partition.parquet"
    summary_json = priv_dir / "a_partition_summary.json"
    disc_ids_csv = disc_dir / "a_discovery_ids.csv"
    prior_file = priv_dir / "prior_exposed_a_ids.json"

    if args.status:
        if summary_json.exists():
            print(summary_json.read_text(encoding="utf-8"))
        else:
            print(json.dumps({"status": "not_run"}))
        return

    if not prior_file.exists():
        raise FileNotFoundError(f"Run 00_inventory.py first; missing {prior_file}")

    prior_ids = set(json.loads(prior_file.read_text(encoding="utf-8"))["canonical_poem_ids"])
    seed = int(cfg["input"]["seed"])
    target_disc_frac = float(cfg["input"]["a_discovery_fraction"])

    corpus_parquet = resolve_path(cfg["input"]["corpus_index_parquet"])
    cols = [
        "canonical_poem_id",
        "text_version_id",
        "text_sha256",
        "author_id",
        "canonical_author_name",
        "partition",
        "analysis_period",
        "text_eligible",
        "period_eligible",
        "word_count",
        "duplicate_group_id",
    ]
    df = pd.read_parquet(corpus_parquet, columns=cols)
    # Strictly Corpus A eligible works only; Corpus B is never touched.
    a_df = (
        df[(df["partition"] == "A") & (df["text_eligible"] == True)]
        .sort_values("canonical_poem_id")
        .reset_index(drop=True)
    )
    assert len(a_df) > 0 and set(a_df["partition"].unique()) == {"A"}

    a_df["prior_pilot_exposed"] = a_df["canonical_poem_id"].astype(str).isin(prior_ids)

    rng = np.random.default_rng(seed)
    assignments = []
    period_stats = {}

    for period, grp in a_df.groupby("analysis_period", sort=True):
        grp = grp.sort_values("canonical_poem_id").copy()
        n_total = len(grp)
        target_disc_n = int(round(n_total * target_disc_frac))

        # Force prior-exposed poems into A_discovery so A_holdout stays strictly unseen
        forced = grp[grp["prior_pilot_exposed"]].copy()
        unexposed = grp[~grp["prior_pilot_exposed"]].copy()
        n_forced = len(forced)
        n_unexposed = len(unexposed)

        need_more_disc = max(0, target_disc_n - n_forced)
        if need_more_disc > n_unexposed:
            need_more_disc = n_unexposed

        perm = rng.permutation(n_unexposed)
        disc_idx = set(perm[:need_more_disc].tolist())
        holdout_prob = (n_unexposed - need_more_disc) / n_unexposed if n_unexposed > 0 else 0.0
        disc_prob = need_more_disc / n_unexposed if n_unexposed > 0 else 1.0

        forced["wp22_split"] = "A_discovery"
        forced["split_reason"] = "prior_pilot_or_dev_exposure"
        forced["holdout_inclusion_prob"] = 0.0
        forced["discovery_inclusion_prob"] = 1.0

        unexposed["wp22_split"] = [
            "A_discovery" if i in disc_idx else "A_holdout" for i in range(n_unexposed)
        ]
        unexposed["split_reason"] = "stratified_random_split"
        unexposed["holdout_inclusion_prob"] = holdout_prob
        unexposed["discovery_inclusion_prob"] = disc_prob

        combined = pd.concat([forced, unexposed], ignore_index=True)
        assignments.append(combined)

        n_disc = int((combined["wp22_split"] == "A_discovery").sum())
        n_hold = int((combined["wp22_split"] == "A_holdout").sum())
        period_stats[str(period)] = {
            "total": n_total,
            "prior_exposed_forced_discovery": n_forced,
            "unexposed_pool": n_unexposed,
            "A_discovery": n_disc,
            "A_holdout": n_hold,
            "holdout_fraction": round(n_hold / n_total, 4),
            "holdout_inclusion_prob_among_unexposed": round(holdout_prob, 6),
        }

    out_df = pd.concat(assignments, ignore_index=True).sort_values("canonical_poem_id").reset_index(drop=True)

    # Integrity checks
    assert len(out_df) == len(a_df)
    assert out_df["canonical_poem_id"].is_unique
    assert (out_df.loc[out_df["prior_pilot_exposed"], "wp22_split"] == "A_discovery").all()

    split_records = [
        [str(r.canonical_poem_id), str(r.text_version_id), str(r.text_sha256), str(r.wp22_split)]
        for r in out_df.itertuples(index=False)
    ]
    split_sha256 = sha256_json(split_records)

    # Refuse overwriting a frozen partition with different hash
    if summary_json.exists():
        prev = json.loads(summary_json.read_text(encoding="utf-8"))
        if prev.get("frozen") and prev.get("split_sha256") != split_sha256:
            raise RuntimeError(
                f"Frozen partition mismatch: existing={prev.get('split_sha256')} vs current={split_sha256}"
            )

    summary = {
        "stage": "01_partition_a",
        "created_at": utc_now_iso(),
        "git_commit": git_commit_sha(),
        "seed": seed,
        "target_discovery_fraction": target_disc_frac,
        "frozen": bool(args.freeze),
        "split_sha256": split_sha256,
        "total_corpus_a_eligible": int(len(out_df)),
        "A_discovery_total": int((out_df["wp22_split"] == "A_discovery").sum()),
        "A_holdout_total": int((out_df["wp22_split"] == "A_holdout").sum()),
        "A_discovery_authors": int(out_df.loc[out_df["wp22_split"] == "A_discovery", "author_id"].nunique()),
        "A_holdout_authors": int(out_df.loc[out_df["wp22_split"] == "A_holdout", "author_id"].nunique()),
        "prior_exposed_forced_to_discovery": int(out_df["prior_pilot_exposed"].sum()),
        "by_period": period_stats,
        "corpus_b_exposed": False,
    }

    if args.dry_run:
        print(json.dumps(summary, indent=2))
        return

    atomic_write_parquet(out_df, part_parquet)
    atomic_write_json(summary_json, summary)

    # Discovery-safe ID list (strictly NO holdout IDs, NO B IDs)
    disc_only = out_df[out_df["wp22_split"] == "A_discovery"][
        ["canonical_poem_id", "text_version_id", "text_sha256", "analysis_period", "author_id", "word_count"]
    ].sort_values("canonical_poem_id")
    disc_dir.mkdir(parents=True, exist_ok=True)
    disc_only.to_csv(disc_ids_csv, index=False)

    print(
        f"[01_partition_a] Split frozen={args.freeze} | A_discovery={summary['A_discovery_total']} "
        f"| A_holdout={summary['A_holdout_total']} | sha256={split_sha256[:12]}..."
    )


if __name__ == "__main__":
    main()
