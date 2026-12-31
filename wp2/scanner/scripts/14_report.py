#!/usr/bin/env python3
"""WP2.2 Stage 14: Generate scanner_manifest.json, stratum_inventory.csv, performance_report.md, discovery_report.md, and WP3 handoff."""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from wp2.scanner.lib.provenance import (
    atomic_write_json,
    atomic_write_text,
    git_commit_sha,
    load_config,
    resolve_path,
    utc_now_iso,
)


def main() -> None:
    ap = argparse.ArgumentParser(description="WP2.2 Stage 14: Generate release reports, stratum inventory, and WP3 handoff")
    ap.add_argument("--config", default="wp2/scanner/config/wp22.yaml")
    ap.add_argument("--scan-run-id", default="wp22_scan_A_frozen_v1")
    args = ap.parse_args()

    cfg = load_config(args.config)
    work_dir = resolve_path(cfg["paths"]["work_dir"])
    rel_dir = resolve_path(cfg["paths"]["release_dir"])
    rel_dir.mkdir(parents=True, exist_ok=True)

    input_man = json.loads((work_dir / "input_manifest.json").read_text(encoding="utf-8"))
    part_df = pd.read_parquet(resolve_path(cfg["paths"]["private_partitions_dir"]) / "a_partition.parquet")
    scan_dir = work_dir / "scans" / args.scan_run_id
    scan_sum = json.loads((scan_dir / "scan_run_summary.json").read_text(encoding="utf-8"))
    status_df = pd.read_parquet(scan_dir / "scanner_poem_status.parquet")
    hits_df = pd.read_parquet(scan_dir / "scanner_hits.parquet")

    # 1. Stratum inventory by split (A_discovery vs A_holdout) and analysis_period (P1-P4)
    merged = status_df.merge(
        part_df[["canonical_poem_id", "analysis_period", "wp22_split", "author_id", "holdout_inclusion_prob"]],
        on="canonical_poem_id",
        how="left",
    )
    inv_rows = []
    for (split, period, stratum), grp in merged.groupby(["wp22_split", "analysis_period", "scanner_stratum"], sort=True):
        inv_rows.append(
            {
                "wp22_split": split,
                "analysis_period": period,
                "scanner_stratum": stratum,
                "n_poems": int(len(grp)),
                "n_authors": int(grp["author_id"].nunique()),
                "total_raw_hits": int(grp["n_raw_hits"].sum()),
                "total_retained_hits": int(grp["n_retained_hits"].sum()),
                "total_suppressed_hits": int(grp["n_suppressed_hits"].sum()),
                "poems_with_suppressed_only": int(((grp["n_retained_hits"] == 0) & (grp["n_suppressed_hits"] > 0)).sum()),
            }
        )
    inv_df = pd.DataFrame(inv_rows)
    inv_df.to_csv(rel_dir / "stratum_inventory.csv", index=False)

    # 2. Scanner manifest
    merge_sum = json.loads((work_dir / "checkpoints" / "merge_summary.json").read_text(encoding="utf-8"))
    qa_sum = json.loads((work_dir / "qa_review" / "qa_governance_summary.json").read_text(encoding="utf-8"))
    scanner_manifest = {
        "created_at": utc_now_iso(),
        "git_commit": git_commit_sha(),
        "wp1_release_id": cfg["wp1_release_id"],
        "codebook_version": cfg["codebook_version"],
        "scanner_version": scan_sum["scanner_version"],
        "lexicon_version": scan_sum["lexicon_version"],
        "bundle_sha256": scan_sum["bundle_sha256"],
        "corpus_a_manifest_sha256": input_man["corpus_a_manifest_sha256"],
        "corpus_a_eligible_works": input_man["counts"]["corpus_a_eligible_works"],
        "corpus_b_sealed_works": input_man["counts"]["corpus_b_sealed_works"],
        "corpus_b_exposed": False,
        "lexicon_summary": merge_sum,
        "qa_governance": {
            "traceability_rate": qa_sum["traceability_rate"],
            "stratified_qa_sample_size": qa_sum["stratified_qa_sample_size"],
        },
        "frozen_scan_summary": scan_sum,
    }
    atomic_write_json(rel_dir / "scanner_manifest.json", scanner_manifest)

    # 3. Performance report
    bench_files = sorted(resolve_path(cfg["paths"]["benchmarks_dir"]).glob("scanner_benchmark_*.json"))
    llm_bench_files = sorted(resolve_path(cfg["paths"]["benchmarks_dir"]).glob("llm_benchmark_*.json"))
    perf_lines = [
        "# WP2.2 Performance & Scaling Report",
        "",
        f"**Generated:** {utc_now_iso()}  ",
        f"**Full Eligible Corpus A Frozen Scan ({scan_sum['completed_poems']} poems):** {scan_sum['wall_seconds']}s "
        f"({scan_sum['poems_per_sec']} poems/s)",
        "",
        "## CPU Scanner Worker Scaling Benchmarks (`A_discovery`, incl. longest poems)",
        "",
        "| Bundle | Subset | Workers | Wall (s) | Poems/s | Words/s | Raw Hits | Retained | Suppressed | RSS (MB) | Determinism Hash |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for bf in bench_files:
        bdata = json.loads(bf.read_text(encoding="utf-8"))
        for row in bdata["benchmarks"]:
            perf_lines.append(
                f"| `{bdata['lexicon_version']}` | {row['subset']} | {row['workers']} | {row['wall_seconds']} | "
                f"{row['poems_per_sec']} | {row['words_per_sec']:.0f} | {row['raw_hits']} | {row['retained_hits']} | "
                f"{row['suppressed_hits']} | {row['rss_mb']} | `{row['deterministic_hash']}` |"
            )

    perf_lines.extend(["", "## Remote GPU LLM Benchmark (`qwen2.5:14b` Q4_K_M on 192.168.1.129)", ""])
    if llm_bench_files:
        perf_lines.append("| Task | Processed | Wall (s) | Mean (s/job) | p50 (s) | p95 (s) |")
        perf_lines.append("|---|---:|---:|---:|---:|---:|")
        for lf in llm_bench_files:
            ld = json.loads(lf.read_text(encoding="utf-8"))
            perf_lines.append(
                f"| `{ld['task_filter']}` | {ld['processed_this_session']} | {ld['wall_seconds']} | "
                f"{ld['mean_latency_s']} | {ld['p50_latency_s']} | {ld['p95_latency_s']} |"
            )
    atomic_write_text(rel_dir / "performance_report.md", "\n".join(perf_lines) + "\n")

    # 4. Discovery yield & method overlap report
    sum_a = json.loads((work_dir / "checkpoints" / "method_a_dictionaries_summary.json").read_text(encoding="utf-8"))
    sum_b = json.loads((work_dir / "checkpoints" / "method_b_wordnet_summary.json").read_text(encoding="utf-8"))
    sum_d = json.loads((work_dir / "checkpoints" / "method_d_corpus_summary.json").read_text(encoding="utf-8"))
    sum_e = json.loads((work_dir / "checkpoints" / "method_d_embeddings_summary.json").read_text(encoding="utf-8"))
    senses_df = pd.read_csv(work_dir / "tables" / "avian_senses.csv")

    method_counts = {}
    for m in ("P0_seed", "dictionary", "semantic_network", "local_llm", "corpus"):
        method_counts[m] = int(senses_df["methods"].astype(str).str.contains(m, na=False).sum())

    # Compare v0 seed A_discovery coverage vs frozen v1 A_discovery coverage
    v0_sum = json.loads((work_dir / "scans" / "wp22_scan_discovery_v0" / "scan_run_summary.json").read_text(encoding="utf-8"))
    disc_v1 = merged[merged["wp22_split"] == "A_discovery"]
    hold_v1 = merged[merged["wp22_split"] == "A_holdout"]

    disc_lines = [
        "# WP2.2 Multi-Method Discovery & Saturation Report",
        "",
        f"**Generated:** {utc_now_iso()}  ",
        "",
        "## Method-by-Method Discovery Yields",
        "",
        "| Method | Raw / Extracted Records | Unique Candidate Forms | Active Senses Supported |",
        "|---|---:|---:|---:|",
        f"| **P0 Seed (`motif_expansion_lexicon.json`)** | 36 | 36 | {method_counts['P0_seed']} |",
        f"| **Method A (Historical Dictionaries + IOC 15.1)** | {sum_a['total_candidate_rows']} | {sum_a['unique_normalized_forms']} | {method_counts['dictionary']} |",
        f"| **Method B (Offline WordNet 3.0)** | {sum_b['total_sense_rows']} | {sum_b['unique_normalized_forms']} | {method_counts['semantic_network']} |",
        f"| **Method C (Remote Qwen2.5-14B GENERATE/TRIAGE/CONTEXT)** | {merge_sum['llm_generate_candidates_ingested']} gen / {merge_sum['llm_triage_decisions_ingested']} triaged / {merge_sum['llm_context_terms_ingested']} ctx | — | {method_counts['local_llm']} |",
        f"| **Method D (`A_discovery` Collocations + spaCy + Word2Vec/FastText)** | {sum_d['priority_collocations']} colloc / {sum_e['unique_neighbors']} emb / {sum_d['spacy_relations_extracted']} dep | {sum_d['candidate_phrases_wp3']} phrases | {method_counts['corpus']} |",
        "",
        "## Governed Lexicon Composition (`wp22_lexicon_v1.0`)",
        "",
        f"- **Active senses:** {merge_sum['active_senses']} ({merge_sum['active_in_a_discovery']} observed in `A_discovery`)",
        f"- **Active variants / rules:** {merge_sum['active_variants']} variants / {merge_sum['active_rules']} rules ({merge_sum['clear_rules']} clear, {merge_sum['weak_rules']} weak)",
        f"- **Provisional (parked) / Rejected candidates:** {merge_sum['provisional_candidates']} / {merge_sum['rejected_candidates']}",
        f"- **By association class:** `{merge_sum['active_by_class']}`",
        f"- **By historical status:** `{merge_sum['active_by_historical_status']}`",
        f"- **By matching policy:** `{merge_sum['active_by_policy']}`",
        "",
        "## Coverage Lift (`A_discovery`: v0 Seed vs. Frozen v1) & Unseen `A_holdout` Strata",
        "",
        f"- **`A_discovery` v0 seed (7,190 poems):** `{v0_sum['strata_counts']}`",
        f"- **`A_discovery` frozen v1 (7,190 poems):** `{ {str(k): int(v) for k, v in disc_v1['scanner_stratum'].value_counts().sort_index().items()} }`",
        f"- **Unseen `A_holdout` frozen v1 (4,793 poems — WP2.3 Audit Frame):** `{ {str(k): int(v) for k, v in hold_v1['scanner_stratum'].value_counts().sort_index().items()} }`",
        "",
        "## WP2.3 Audit-Frame Feasibility Check (`A_holdout` per Period vs. 16 clear / 4 ambiguous / 4 no_hit Needed)",
        "",
        "| Period | Holdout Clear | Holdout Ambiguous | Holdout No-Hit | Audit Cell Feasibility |",
        "|---|---:|---:|---:|---|",
    ]
    for per, grp in hold_v1.groupby("analysis_period", sort=True):
        vc = grp["scanner_stratum"].value_counts()
        c_n, a_n, nh_n = int(vc.get("clear", 0)), int(vc.get("ambiguous", 0)), int(vc.get("no_hit", 0))
        ok = "PASS (ample reserve)" if (c_n >= 16 and a_n >= 4 and nh_n >= 4) else "SHORTFALL"
        disc_lines.append(f"| `{per}` | {c_n} | {a_n} | {nh_n} | {ok} |")

    atomic_write_text(rel_dir / "discovery_report.md", "\n".join(disc_lines) + "\n")

    # 5. WP3 Cultural/Idiomatic Phrase Handoff (strictly unverified/deferred)
    phrases_df = pd.read_parquet(resolve_path(cfg["paths"]["discovery_dir"]) / "candidate_phrases_a_discovery.parquet")
    e_senses = senses_df[senses_df["association_class"] == "E"][["sense_id", "lemma", "a_discovery_count", "historical_status"]].copy()
    phrases_df.to_csv(rel_dir / "wp3_phrase_candidates.csv", index=False)
    print(
        f"[14_report] Wrote reports + stratum_inventory.csv + wp3_phrase_candidates.csv ({len(phrases_df)} phrases) -> {rel_dir.relative_to(REPO_ROOT)}"
    )


if __name__ == "__main__":
    main()
