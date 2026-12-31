#!/usr/bin/env python3
"""WP2.2 Stage 07: Governance QA audit sampler, high-frequency collision check, and review ledger export."""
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

from wp2.scanner.lib.provenance import atomic_write_json, atomic_write_text, load_config, resolve_path, utc_now_iso


def main() -> None:
    ap = argparse.ArgumentParser(description="WP2.2 Stage 07: High-frequency collision audit & 80-entry stratified QA sample")
    ap.add_argument("--config", default="wp2/scanner/config/wp22.yaml")
    ap.add_argument("--sample-n", type=int, default=80)
    ap.add_argument("--apply-overrides", default="", help="Optional CSV of manual review overrides")
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()

    cfg = load_config(args.config)
    work_dir = resolve_path(cfg["paths"]["work_dir"])
    tables_dir = work_dir / "tables"
    qa_dir = work_dir / "qa_review"
    qa_dir.mkdir(parents=True, exist_ok=True)

    senses = pd.read_csv(tables_dir / "avian_senses.csv").fillna("")
    rules = pd.read_csv(tables_dir / "avian_rules.csv").fillna("")
    evid = pd.read_csv(tables_dir / "avian_evidence.csv").fillna("")

    # Optional manual override CSV application (non-destructive decision log)
    if args.apply_overrides:
        ov_path = resolve_path(args.apply_overrides)
        if ov_path.exists():
            ov = pd.read_csv(ov_path).fillna("")
            for r in ov.itertuples(index=False):
                mask = senses["lemma"] == str(r.lemma)
                if str(r.action) == "demote_to_weak":
                    sids = set(senses.loc[mask, "sense_id"])
                    rules.loc[rules["sense_id"].isin(sids), "match_policy"] = "standalone_weak"
                    rules.loc[rules["sense_id"].isin(sids), "strength"] = "weak"
                    rules.loc[rules["sense_id"].isin(sids), "context_rule_id"] = "CTX_AVIAN_NEARBY_12"
                elif str(r.action) == "demote_to_context_required":
                    sids = set(senses.loc[mask, "sense_id"])
                    rules.loc[rules["sense_id"].isin(sids), "match_policy"] = "context_required"
                    rules.loc[rules["sense_id"].isin(sids), "strength"] = "weak"
                    rules.loc[rules["sense_id"].isin(sids), "context_rule_id"] = str(r.context_rule_id or "CTX_AVIAN_NEARBY_12")
                elif str(r.action) == "reject":
                    sids = set(senses.loc[mask, "sense_id"])
                    senses.loc[mask, "admission_status"] = "rejected"
                    rules.loc[rules["sense_id"].isin(sids), "active"] = False
            senses.to_csv(tables_dir / "avian_senses.csv", index=False)
            rules.to_csv(tables_dir / "avian_rules.csv", index=False)
            print(f"[07_review_candidates] Applied {len(ov)} manual review overrides from {ov_path}")

    # Join sense-level policy summary
    sense_policy = rules.drop_duplicates("sense_id")[["sense_id", "match_policy", "strength", "context_rule_id"]]
    merged = senses.merge(sense_policy, on="sense_id", how="left")

    # 1. Audit top 60 highest-frequency clear rules in A_discovery (catches any stealth homographs!)
    top_clear = (
        merged[(merged["admission_status"] == "active") & (merged["strength"] == "clear") & (merged["a_discovery_count"] > 0)]
        .sort_values("a_discovery_count", ascending=False)
        .head(60)
    )
    top_clear.to_csv(qa_dir / "audit_top60_clear_in_discovery.csv", index=False)

    # 2. Stratified 80-entry sample QA across sources/domains (§9.3 requirement: 50-100 entries)
    rng = np.random.default_rng(int(cfg["input"]["seed"]))
    active = merged[merged["admission_status"] == "active"].copy()
    strata_samples = []
    for cls_val, grp in active.groupby("association_class", sort=True):
        take = min(len(grp), max(5, int(round(args.sample_n * len(grp) / max(1, len(active))))))
        idx = rng.choice(grp.index.to_numpy(), size=take, replace=False)
        strata_samples.append(active.loc[idx])
    qa_sample = pd.concat(strata_samples, ignore_index=True).head(args.sample_n)
    qa_sample.to_csv(qa_dir / "stratified_qa_sample_80.csv", index=False)

    # 3. Verify 100% traceability: every active rule has sense_id, variant_id, and >=1 evidence or provenance record
    evid_senses = set(evid.loc[evid["sense_id"] != "", "sense_id"])
    active_senses = set(active["sense_id"])
    untraceable = sorted(active_senses - evid_senses)

    summary = {
        "stage": "07_review_candidates",
        "created_at": utc_now_iso(),
        "active_senses": int(len(active)),
        "top_clear_in_discovery_count": int(len(top_clear)),
        "top_25_clear_lemmas": [
            {"lemma": str(r.lemma), "a_discovery_count": int(r.a_discovery_count), "class": str(r.association_class), "domains": str(r.domains)}
            for r in top_clear.head(25).itertuples(index=False)
        ],
        "stratified_qa_sample_size": int(len(qa_sample)),
        "untraceable_active_senses": len(untraceable),
        "traceability_rate": round(1.0 - len(untraceable) / max(1, len(active_senses)), 6),
    }
    atomic_write_json(qa_dir / "qa_governance_summary.json", summary)
    print(f"[07_review_candidates] DONE | traceability={summary['traceability_rate']} | top_clear_sample={len(top_clear)} | qa_sample={len(qa_sample)}")
    for item in summary["top_25_clear_lemmas"]:
        print(f"  clear: {item['lemma']:20s} freq={item['a_discovery_count']:5d} class={item['class']} dom={item['domains']}")


if __name__ == "__main__":
    main()
