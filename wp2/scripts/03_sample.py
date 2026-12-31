#!/usr/bin/env python3
"""WP2.3 Stage 03: Construct development (20), core audit (96), delayed reread (16), no-hit supplement (44), and reserve samples.

Strictly enforces the WP2.2 reserve-first isolation:
- Development set (n=20): purposively stratified from A_discovery ONLY (5 per period P1-P4).
- Independent core audit (n=96): probability sample without replacement from unseen A_holdout ONLY
  (16 clear, 4 ambiguous, 4 no_hit per period P1-P4; zero author cap; exact weights recorded).
- Delayed blind reread (n=16): preselected from core audit (4 per period: 2 clear, 1 ambiguous, 1 no_hit)
  with independent opaque case aliases and independent randomized order.
- Optional no-hit supplement (n=44): probability sample from remaining unseen A_holdout no_hit works
  (11 per period -> 16 + 44 = 60 total no_hit) with exact weights recorded separately.
- Revalidation reserve: all remaining unseen A_holdout works (4,653 poems).
- Corpus B (11,959 works): NEVER read or sampled.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from wp2.scanner.lib.provenance import (
    atomic_write_json,
    atomic_write_parquet,
    atomic_write_text,
    git_commit_sha,
    sha256_file,
    sha256_json,
    utc_now_iso,
)

SEED_CORE = 17981929
SEED_DEV = 17981930
SEED_REREAD = 17981931
SEED_NOHIT_SUPP = 17981932
SEED_ORDER_BASE = 17981940

PERIODS = ["P1", "P2", "P3", "P4"]
CORE_QUOTAS = {"clear": 16, "ambiguous": 4, "no_hit": 4}
REREAD_QUOTAS = {"clear": 2, "ambiguous": 1, "no_hit": 1}
NOHIT_SUPP_PER_PERIOD = 11  # 4 * 11 = 44 (+ 16 core = 60 total no_hit)
PACKET_VERSION = "wp2_packets_v1.0"


def _assign_aliases_and_order(df: pd.DataFrame, prefix: str, round_id: str, seed: int) -> pd.DataFrame:
    out = df.copy().reset_index(drop=True)
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(out))
    out = out.iloc[perm].reset_index(drop=True)
    out["order"] = np.arange(1, len(out) + 1, dtype=int)
    out["round_id"] = round_id
    out["case_alias"] = [f"{prefix}-{i:03d}" for i in range(1, len(out) + 1)]
    out["packet_version"] = PACKET_VERSION
    return out


def select_purposive_dev_20(disc_frame: pd.DataFrame, hits_df: pd.DataFrame) -> pd.DataFrame:
    """Select 20 purposive development poems (5 per period P1-P4) strictly from non-prior-exposed A_discovery.

    Per period targets (5 poems):
      1. Clear hit, vocalization/song or multi-hit with refrain or medium-long length
      2. Clear hit, distinct species/non-vocal or short-medium length
      3. Clear hit, distinct author (diverse domain/length)
      4. Ambiguous stratum (homograph / weak / contextual cue)
      5. No-hit stratum (alternating suppressed-context no-hit and pure no-hit across periods)
    """
    # Prefer fresh A_discovery poems (not previously in motif_expansion pilot)
    pool = disc_frame[~disc_frame["prior_pilot_exposed"]].copy()
    # Attach hit domain summary for purposive diversity
    ret_hits = hits_df[hits_df["context_status"] == "retained"]
    dom_by_poem = (
        ret_hits.groupby("canonical_poem_id")["domains"]
        .apply(lambda s: "|".join(sorted(set("|".join(s.astype(str)).split("|")))))
        .to_dict()
    )
    pool["retained_domains"] = pool["canonical_poem_id"].map(lambda x: dom_by_poem.get(x, ""))
    pool["has_vocal"] = pool["retained_domains"].str.contains("VOCALIZATION", na=False)
    pool["is_suppressed_only"] = (pool["n_retained_hits"] == 0) & (pool["n_suppressed_hits"] > 0)
    # Keep dev poems readable (exclude extreme 10,000+ word epics from the 20-poem calibration panel, while including long ~300-1200w poems)
    pool_read = pool[pool["word_count"].between(25, 1200)].copy()

    rng = np.random.default_rng(SEED_DEV)
    selected_rows = []
    used_authors: set[str] = set()
    used_ids: set[str] = set()

    def pick_one(cands: pd.DataFrame, reason: str) -> pd.Series:
        c = cands[~cands["canonical_poem_id"].isin(used_ids)].copy()
        # Prefer unseen author in dev set for maximum author diversity
        c_new_auth = c[~c["author_id"].isin(used_authors)]
        if len(c_new_auth) > 0:
            c = c_new_auth
        c = c.sort_values("canonical_poem_id").reset_index(drop=True)
        if len(c) == 0:
            raise RuntimeError(f"Empty candidate pool for dev selection: {reason}")
        idx = int(rng.integers(0, len(c)))
        row = c.iloc[idx].copy()
        row["selection_reason"] = reason
        used_ids.add(str(row["canonical_poem_id"]))
        used_authors.add(str(row["author_id"]))
        return row

    for p_idx, period in enumerate(PERIODS):
        p_df = pool_read[pool_read["analysis_period"] == period]
        # Slot 1: clear + vocalization or refrain
        s1 = p_df[(p_df["scanner_stratum"] == "clear") & (p_df["has_vocal"] | p_df["stanza_refrain_flag"])]
        if len(s1) == 0:
            s1 = p_df[p_df["scanner_stratum"] == "clear"]
        selected_rows.append(pick_one(s1, f"purposive_dev_{period}_clear_vocal_or_refrain"))

        # Slot 2: clear + non-vocal / short-medium (<=250w)
        s2 = p_df[(p_df["scanner_stratum"] == "clear") & (~p_df["has_vocal"]) & (p_df["word_count"] <= 250)]
        if len(s2) == 0:
            s2 = p_df[p_df["scanner_stratum"] == "clear"]
        selected_rows.append(pick_one(s2, f"purposive_dev_{period}_clear_concise_nonvocal"))

        # Slot 3: clear + longer/multi-hit (>200w or >=2 overlap groups)
        s3 = p_df[(p_df["scanner_stratum"] == "clear") & ((p_df["word_count"] > 200) | (p_df["n_overlap_groups"] >= 2))]
        if len(s3) == 0:
            s3 = p_df[p_df["scanner_stratum"] == "clear"]
        selected_rows.append(pick_one(s3, f"purposive_dev_{period}_clear_extended_or_multihit"))

        # Slot 4: ambiguous stratum
        s4 = p_df[p_df["scanner_stratum"] == "ambiguous"]
        selected_rows.append(pick_one(s4, f"purposive_dev_{period}_ambiguous_cue"))

        # Slot 5: no_hit (alternate suppressed-only no-hit vs pure no-hit across periods to test both!)
        if p_idx % 2 == 0:
            s5 = p_df[(p_df["scanner_stratum"] == "no_hit") & (p_df["is_suppressed_only"])]
            reason5 = f"purposive_dev_{period}_no_hit_suppressed_homograph"
        else:
            s5 = p_df[(p_df["scanner_stratum"] == "no_hit") & (~p_df["is_suppressed_only"])]
            reason5 = f"purposive_dev_{period}_no_hit_clean_control"
        if len(s5) == 0:
            s5 = p_df[p_df["scanner_stratum"] == "no_hit"]
        selected_rows.append(pick_one(s5, reason5))

    dev_df = pd.DataFrame(selected_rows).reset_index(drop=True)
    dev_df["sample_id"] = "wp2_dev_20"
    dev_df["N_h"] = np.nan
    dev_df["n_h"] = np.nan
    dev_df["inclusion_probability"] = np.nan
    dev_df["design_weight"] = np.nan
    dev_df["two_phase_inclusion_probability"] = np.nan
    dev_df["two_phase_design_weight"] = np.nan
    dev_df["seed"] = SEED_DEV
    dev_df["prior_exposure_status"] = "discovery_only_unexposed_prior_pilot"
    return _assign_aliases_and_order(dev_df, prefix="DEV", round_id="development_pilot", seed=SEED_ORDER_BASE + 1)


def select_core_audit_96(holdout_frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Random stratified sample without replacement from unseen A_holdout (16 clear, 4 ambiguous, 4 no_hit per period)."""
    rng = np.random.default_rng(SEED_CORE)
    samples = []
    inv_rows = []
    for period in PERIODS:
        for stratum, target in CORE_QUOTAS.items():
            cell = (
                holdout_frame[
                    holdout_frame["analysis_period"].eq(period) & holdout_frame["scanner_stratum"].eq(stratum)
                ]
                .sort_values("canonical_poem_id")
                .reset_index(drop=True)
            )
            N_h = len(cell)
            n_h = min(target, N_h)
            inv_rows.append(
                {
                    "sample_id": "wp2_audit_core_96",
                    "period": period,
                    "scanner_stratum": stratum,
                    "N_h_holdout": N_h,
                    "target_n": target,
                    "n_h": n_h,
                    "shortfall": target - n_h,
                    "holdout_inclusion_probability": round(n_h / N_h, 6) if N_h else 0.0,
                    "holdout_design_weight": round(N_h / n_h, 6) if n_h else 0.0,
                }
            )
            if n_h > 0:
                pos = rng.choice(N_h, size=n_h, replace=False)
                sel = cell.iloc[pos].copy()
                sel["sample_id"] = "wp2_audit_core_96"
                sel["N_h"] = N_h
                sel["n_h"] = n_h
                sel["inclusion_probability"] = n_h / N_h
                sel["design_weight"] = N_h / n_h
                sel["two_phase_inclusion_probability"] = sel["holdout_inclusion_prob"] * (n_h / N_h)
                sel["two_phase_design_weight"] = 1.0 / sel["two_phase_inclusion_probability"]
                sel["seed"] = SEED_CORE
                sel["selection_reason"] = f"core_audit_{period}_{stratum}"
                sel["prior_exposure_status"] = "unseen_a_holdout"
                samples.append(sel)

    audit_df = pd.concat(samples, ignore_index=True)
    audit_df = _assign_aliases_and_order(audit_df, prefix="AUD", round_id="audit_round1", seed=SEED_ORDER_BASE + 2)
    return audit_df, pd.DataFrame(inv_rows)


def select_reread_16(audit_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Preselect 16 delayed blind reread poems from core audit (4/period: 2 clear, 1 ambiguous, 1 no_hit)."""
    rng = np.random.default_rng(SEED_REREAD)
    picks = []
    inv_rows = []
    for period in PERIODS:
        for stratum, target in REREAD_QUOTAS.items():
            cell = (
                audit_df[audit_df["analysis_period"].eq(period) & audit_df["scanner_stratum"].eq(stratum)]
                .sort_values("canonical_poem_id")
                .reset_index(drop=True)
            )
            N_c = len(cell)
            n_c = min(target, N_c)
            inv_rows.append(
                {
                    "sample_id": "wp2_reread_16",
                    "period": period,
                    "scanner_stratum": stratum,
                    "N_core_cell": N_c,
                    "target_n": target,
                    "n_selected": n_c,
                    "shortfall": target - n_c,
                }
            )
            if n_c > 0:
                pos = rng.choice(N_c, size=n_c, replace=False)
                sel = cell.iloc[pos].copy()
                sel["source_audit_alias"] = sel["case_alias"]
                sel["sample_id"] = "wp2_reread_16"
                sel["seed"] = SEED_REREAD
                sel["selection_reason"] = f"preselected_delayed_reread_{period}_{stratum}"
                picks.append(sel)

    rr_df = pd.concat(picks, ignore_index=True)
    rr_df = _assign_aliases_and_order(rr_df, prefix="RRD", round_id="audit_reread_delayed", seed=SEED_ORDER_BASE + 3)
    return rr_df, pd.DataFrame(inv_rows)


def select_no_hit_supplement_44(holdout_frame: pd.DataFrame, core_ids: set[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Preselect 44 additional no_hit poems from remaining unseen A_holdout (11/period -> 16+44=60 total no_hit)."""
    rng = np.random.default_rng(SEED_NOHIT_SUPP)
    rem = holdout_frame[
        (~holdout_frame["canonical_poem_id"].isin(core_ids)) & (holdout_frame["scanner_stratum"] == "no_hit")
    ].copy()
    picks = []
    inv_rows = []
    for period in PERIODS:
        cell = rem[rem["analysis_period"].eq(period)].sort_values("canonical_poem_id").reset_index(drop=True)
        N_rem = len(cell)
        n_h = min(NOHIT_SUPP_PER_PERIOD, N_rem)
        # Note: unconditional pool size among A_holdout no_hit for combined 60-case estimator is N_rem + 4
        N_total_nohit = N_rem + CORE_QUOTAS["no_hit"]
        inv_rows.append(
            {
                "sample_id": "wp2_no_hit_supplement_44",
                "period": period,
                "scanner_stratum": "no_hit",
                "N_h_holdout_remaining": N_rem,
                "N_h_holdout_total_nohit": N_total_nohit,
                "target_n": NOHIT_SUPP_PER_PERIOD,
                "n_h": n_h,
                "shortfall": NOHIT_SUPP_PER_PERIOD - n_h,
                "combined_60_inclusion_prob": round((n_h + CORE_QUOTAS["no_hit"]) / N_total_nohit, 6),
            }
        )
        if n_h > 0:
            pos = rng.choice(N_rem, size=n_h, replace=False)
            sel = cell.iloc[pos].copy()
            sel["sample_id"] = "wp2_no_hit_supplement_44"
            sel["N_h"] = N_rem
            sel["n_h"] = n_h
            sel["inclusion_probability"] = n_h / N_rem
            sel["design_weight"] = N_rem / n_h
            sel["two_phase_inclusion_probability"] = sel["holdout_inclusion_prob"] * (n_h / N_rem)
            sel["two_phase_design_weight"] = 1.0 / sel["two_phase_inclusion_probability"]
            sel["seed"] = SEED_NOHIT_SUPP
            sel["selection_reason"] = f"no_hit_supplement_{period}"
            sel["prior_exposure_status"] = "unseen_a_holdout"
            picks.append(sel)

    supp_df = pd.concat(picks, ignore_index=True)
    supp_df = _assign_aliases_and_order(
        supp_df, prefix="NHS", round_id="no_hit_supplement", seed=SEED_ORDER_BASE + 4
    )
    return supp_df, pd.DataFrame(inv_rows)


PRIVATE_MANIFEST_COLS = [
    "sample_id",
    "round_id",
    "case_alias",
    "order",
    "canonical_poem_id",
    "text_version_id",
    "text_sha256",
    "partition",
    "wp22_split",
    "analysis_period",
    "scanner_stratum",
    "author_id",
    "word_count",
    "line_count",
    "stanza_count",
    "gender_group",
    "canon_group_2",
    "N_h",
    "n_h",
    "inclusion_probability",
    "design_weight",
    "two_phase_inclusion_probability",
    "two_phase_design_weight",
    "seed",
    "selection_reason",
    "prior_exposure_status",
    "packet_version",
]


def main() -> None:
    ap = argparse.ArgumentParser(description="WP2.3 Stage 03: Create development, audit, reread, no-hit supplement, and reserve samples")
    ap.add_argument("--force", action="store_true", help="Overwrite existing private sampling manifests")
    args = ap.parse_args()

    priv_dir = REPO_ROOT / "wp2/work/audit_private"
    out_dir = REPO_ROOT / "wp2/output/wp2_v1"
    priv_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Load frozen G1 Corpus A metadata ONLY (never touch Corpus B!)
    g1_cols = [
        "canonical_poem_id",
        "text_version_id",
        "text_sha256",
        "partition",
        "analysis_period",
        "text_eligible",
        "period_eligible",
        "author_id",
        "canonical_author_name",
        "word_count",
        "line_count",
        "stanza_count",
        "stanza_refrain_flag",
        "length_band",
        "gender_group",
        "canon_group_2",
        "duplicate_group_id",
    ]
    g1 = pd.read_parquet(REPO_ROOT / "wp1/output/wp1_v1/corpus_index.parquet", columns=g1_cols)
    g1_a = g1[(g1["partition"] == "A") & (g1["text_eligible"] == True) & (g1["period_eligible"] == True)].copy()
    assert len(g1_a) == 11983 and g1_a["canonical_poem_id"].is_unique

    # Join WP2.2 frozen scan status & WP2.2 frozen A_discovery/A_holdout partition
    scan_status = pd.read_parquet(REPO_ROOT / "wp2/scanner/release/wp22_v1/scanner_poem_status.parquet")
    scan_hits = pd.read_parquet(REPO_ROOT / "wp2/scanner/release/wp22_v1/scanner_hits.parquet")
    a_part = pd.read_parquet(REPO_ROOT / "wp2/scanner/work/private_partitions/a_partition.parquet")[
        ["canonical_poem_id", "wp22_split", "prior_pilot_exposed", "holdout_inclusion_prob", "discovery_inclusion_prob"]
    ]

    frame = (
        g1_a.merge(
            scan_status[
                [
                    "canonical_poem_id",
                    "text_version_id",
                    "text_sha256",
                    "scanner_version",
                    "run_status",
                    "scanner_stratum",
                    "n_raw_hits",
                    "n_retained_hits",
                    "n_suppressed_hits",
                    "n_overlap_groups",
                ]
            ],
            on=["canonical_poem_id", "text_version_id", "text_sha256"],
            how="inner",
        )
        .merge(a_part, on="canonical_poem_id", how="inner")
        .sort_values("canonical_poem_id")
        .reset_index(drop=True)
    )
    assert len(frame) == 11983, f"Expected 11983 joined Corpus A rows, got {len(frame)}"
    assert (frame["run_status"] == "succeeded").all()
    assert set(frame["analysis_period"].unique()) == set(PERIODS)

    disc_frame = frame[frame["wp22_split"] == "A_discovery"].copy()
    holdout_frame = frame[frame["wp22_split"] == "A_holdout"].copy()
    assert len(disc_frame) == 7190 and len(holdout_frame) == 4793
    assert (~holdout_frame["prior_pilot_exposed"]).all(), "LEAKAGE: prior-exposed poem in A_holdout!"

    # 1. Development set (20 from A_discovery)
    dev_df = select_purposive_dev_20(disc_frame, scan_hits)
    dev_ids = set(dev_df["canonical_poem_id"].astype(str))

    # 2. Core audit (96 from unseen A_holdout)
    audit_df, core_inv = select_core_audit_96(holdout_frame)
    core_ids = set(audit_df["canonical_poem_id"].astype(str))

    # 3. Preselected delayed blind reread (16 from core audit)
    reread_df, reread_inv = select_reread_16(audit_df)
    reread_ids = set(reread_df["canonical_poem_id"].astype(str))

    # 4. Preselected no-hit supplement (44 from remaining A_holdout no_hit -> 60 total no_hit)
    supp_df, supp_inv = select_no_hit_supplement_44(holdout_frame, core_ids)
    supp_ids = set(supp_df["canonical_poem_id"].astype(str))

    # 5. Untouched revalidation reserve (remaining A_holdout)
    reserve_df = holdout_frame[~holdout_frame["canonical_poem_id"].isin(core_ids | supp_ids)].copy()

    # Non-negotiable disjointness & isolation assertions
    assert len(dev_ids) == 20
    assert len(core_ids) == 96
    assert len(reread_ids) == 16 and reread_ids.issubset(core_ids)
    assert len(supp_ids) == 44
    assert len(dev_ids & core_ids) == 0
    assert len(dev_ids & supp_ids) == 0
    assert len(core_ids & supp_ids) == 0
    assert len(dev_ids & set(holdout_frame["canonical_poem_id"])) == 0
    assert len(reserve_df) == len(holdout_frame) - len(core_ids) - len(supp_ids)
    # Reread aliases must be distinct from core aliases and presentation order must differ
    assert len(set(reread_df["case_alias"]) & set(audit_df["case_alias"])) == 0

    # Save confidential private sampling tables under wp2/work/audit_private/ (gitignored!)
    atomic_write_parquet(frame, priv_dir / "sampling_frame.parquet")
    atomic_write_parquet(reserve_df, priv_dir / "reserve_pool.parquet")
    dev_df[PRIVATE_MANIFEST_COLS].to_csv(priv_dir / "development_private_map.csv", index=False)
    audit_df[PRIVATE_MANIFEST_COLS].to_csv(priv_dir / "audit_core_private_map.csv", index=False)
    reread_cols = PRIVATE_MANIFEST_COLS + ["source_audit_alias"]
    reread_df[reread_cols].to_csv(priv_dir / "reread_private_map.csv", index=False)
    supp_df[PRIVATE_MANIFEST_COLS].to_csv(priv_dir / "no_hit_supplement_private_map.csv", index=False)

    # Save safe aggregate outputs (NO poem-level mapping or alias->metadata leakage!) under wp2/output/wp2_v1/
    core_inv.to_csv(out_dir / "wp23_stratum_inventory.csv", index=False)
    supp_inv.to_csv(out_dir / "wp23_no_hit_supplement_inventory.csv", index=False)

    # Author clustering & composition diagnostics (aggregate only!)
    core_author_counts = audit_df["author_id"].value_counts()
    top_author_share_core = round(float(core_author_counts.max() / len(audit_df)), 4)

    manifest = {
        "stage": "WP2.3_sampling",
        "created_at": utc_now_iso(),
        "git_commit": git_commit_sha(),
        "wp1_release_id": "wp1_v1",
        "wp22_release_id": "wp22_v1",
        "packet_version": PACKET_VERSION,
        "seeds": {
            "core_audit_96": SEED_CORE,
            "development_20": SEED_DEV,
            "delayed_reread_16": SEED_REREAD,
            "no_hit_supplement_44": SEED_NOHIT_SUPP,
            "presentation_order_base": SEED_ORDER_BASE,
        },
        "population_accounting": {
            "corpus_a_eligible_total": int(len(frame)),
            "a_discovery_pool": int(len(disc_frame)),
            "a_holdout_audit_frame": int(len(holdout_frame)),
            "prior_pilot_exposed_excluded_from_holdout": int(disc_frame["prior_pilot_exposed"].sum()),
            "corpus_b_exposed": False,
        },
        "samples": {
            "development_20": {
                "n": int(len(dev_df)),
                "source_pool": "A_discovery (non-prior-pilot)",
                "distinct_authors": int(dev_df["author_id"].nunique()),
                "by_period": {str(k): int(v) for k, v in dev_df["analysis_period"].value_counts().sort_index().items()},
                "by_stratum": {str(k): int(v) for k, v in dev_df["scanner_stratum"].value_counts().sort_index().items()},
            },
            "audit_core_96": {
                "n": int(len(audit_df)),
                "source_pool": "A_holdout (unseen)",
                "shortfall_total": int(core_inv["shortfall"].sum()),
                "distinct_authors": int(audit_df["author_id"].nunique()),
                "max_poems_single_author": int(core_author_counts.max()),
                "max_single_author_share": top_author_share_core,
                "by_period": {str(k): int(v) for k, v in audit_df["analysis_period"].value_counts().sort_index().items()},
                "by_stratum": {str(k): int(v) for k, v in audit_df["scanner_stratum"].value_counts().sort_index().items()},
                "by_gender": {str(k): int(v) for k, v in audit_df["gender_group"].value_counts().sort_index().items()},
                "by_canon": {str(k): int(v) for k, v in audit_df["canon_group_2"].value_counts().sort_index().items()},
            },
            "delayed_reread_16": {
                "n": int(len(reread_df)),
                "source_pool": "audit_core_96 (preselected pre-outcome)",
                "min_calendar_delay_days": 14,
                "by_period": {str(k): int(v) for k, v in reread_df["analysis_period"].value_counts().sort_index().items()},
                "by_stratum": {str(k): int(v) for k, v in reread_df["scanner_stratum"].value_counts().sort_index().items()},
            },
            "no_hit_supplement_44": {
                "n": int(len(supp_df)),
                "source_pool": "A_holdout remaining no_hit (combined 60 no_hit with core 16)",
                "distinct_authors": int(supp_df["author_id"].nunique()),
                "suppressed_only_included": int(((supp_df["n_retained_hits"] == 0) & (supp_df["n_suppressed_hits"] > 0)).sum()),
                "by_period": {str(k): int(v) for k, v in supp_df["analysis_period"].value_counts().sort_index().items()},
            },
            "revalidation_reserve": {
                "n": int(len(reserve_df)),
                "source_pool": "A_holdout untouched remainder",
                "by_period": {str(k): int(v) for k, v in reserve_df["analysis_period"].value_counts().sort_index().items()},
                "by_stratum": {str(k): int(v) for k, v in reserve_df["scanner_stratum"].value_counts().sort_index().items()},
            },
        },
        "private_manifest_sha256": {
            "development_private_map.csv": sha256_file(priv_dir / "development_private_map.csv"),
            "audit_core_private_map.csv": sha256_file(priv_dir / "audit_core_private_map.csv"),
            "reread_private_map.csv": sha256_file(priv_dir / "reread_private_map.csv"),
            "no_hit_supplement_private_map.csv": sha256_file(priv_dir / "no_hit_supplement_private_map.csv"),
        },
    }
    atomic_write_json(out_dir / "wp23_sampling_manifest.json", manifest)

    # Human-readable aggregate report (zero poem-level info!)
    rep_lines = [
        "# WP2.3 Sampling Design & Audit-Frame Report (`wp2_v1`)",
        "",
        f"**Generated:** {utc_now_iso()}  ",
        f"**Upstream Frozen Releases:** `wp1_v1` (11,983 eligible Corpus A works), `wp22_v1` (frozen scanner)  ",
        f"**Corpus B Exposure:** None (`0` Corpus B works read or sampled)",
        "",
        "## Population & Reserve-First Frame Accounting",
        "",
        "| Pool | Works | Role |",
        "|---|---:|---|",
        f"| Eligible Corpus A (`C2_creation_extended`, P1–P4) | {len(frame)} | Full Corpus A population |",
        f"| `A_discovery` (incl. 120 prior pilot/dev works) | {len(disc_frame)} | Scanner/vocabulary discovery + 20-poem development panel |",
        f"| `A_holdout` (strictly unseen pre-freeze) | {len(holdout_frame)} | Independent WP2.3 audit frame + revalidation reserve |",
        f"| **WP2.3 Development Panel (`DEV-001`..`DEV-020`)** | **20** | Purposive calibration from non-prior-pilot `A_discovery` (5/period, {dev_df['author_id'].nunique()} distinct authors) |",
        f"| **WP2.3 Core Audit (`AUD-001`..`AUD-096`)** | **96** | Stratified probability sample from unseen `A_holdout` (0 shortfalls, {audit_df['author_id'].nunique()} distinct authors, max single-author share {top_author_share_core:.1%}) |",
        f"| **WP2.3 Delayed Blind Reread (`RRD-001`..`RRD-016`)** | **16** | Preselected from core audit (4/period: 2 clear, 1 ambiguous, 1 no_hit; ≥14-day delay; fresh opaque aliases) |",
        f"| **WP2.3 No-Hit Supplement (`NHS-001`..`NHS-044`)** | **44** | Preselected from remaining `A_holdout` no-hit (11/period → 60 total no-hit with core 16) |",
        f"| **Untouched Revalidation Reserve** | **{len(reserve_df)}** | Reserved unseen `A_holdout` pool for any post-change revalidation |",
        "",
        "## Core 96-Poem Audit Stratum Inventory & Exact Design Weights (`A_holdout` Frame)",
        "",
        "| Period | Stratum | `N_h` (Holdout) | `n_h` | Shortfall | Inclusion Prob (`n_h/N_h`) | Design Weight (`N_h/n_h`) |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for r in core_inv.itertuples(index=False):
        rep_lines.append(
            f"| `{r.period}` | `{r.scanner_stratum}` | {r.N_h_holdout} | {r.n_h} | {r.shortfall} | "
            f"{r.holdout_inclusion_probability:.6f} | {r.holdout_design_weight:.2f} |"
        )
    rep_lines.extend(
        [
            "",
            "## Masking & Confidentiality Safeguard",
            "",
            "- Private ID/metadata/stratum/weight maps are stored exclusively under `wp2/work/audit_private/` (gitignored; never served to the Reader Workbench or annotation LLMs).",
            "- Masked `body_only` packets contain strictly `packet_version`, `round_id`, `case_alias`, `order`, `input_condition`, `poem_body`, `body_sha256`, `line_count`, and `char_count`.",
        ]
    )
    atomic_write_text(out_dir / "wp23_sampling_report.md", "\n".join(rep_lines) + "\n")
    print(
        f"[03_sample] DONE | dev=20 ({dev_df['author_id'].nunique()} authors) | core_audit=96 ({audit_df['author_id'].nunique()} authors, 0 shortfalls) | "
        f"reread=16 | no_hit_supp=44 | reserve={len(reserve_df)}"
    )


if __name__ == "__main__":
    main()
