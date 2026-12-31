"""Verification tests for WP2.3 sampling manifests, design weights, isolation, and strictly masked body_only packets."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PRIV_DIR = ROOT / "wp2/work/audit_private"
PACKETS_DIR = ROOT / "wp2/work/packets"
DEV_DIR = ROOT / "wp2/work/development"
OUT_DIR = ROOT / "wp2/output/wp2_v1"

ALLOWED_MASKED_KEYS = {
    "packet_version",
    "round_id",
    "case_alias",
    "order",
    "input_condition",
    "poem_body",
    "body_sha256",
    "line_count",
    "char_count",
}

FORBIDDEN_METADATA_KEYS = {
    "canonical_poem_id",
    "text_version_id",
    "author",
    "author_id",
    "canonical_author_name",
    "poem_title",
    "title",
    "analysis_period",
    "analysis_year",
    "scanner_stratum",
    "scanner_hits",
    "n_raw_hits",
    "n_retained_hits",
    "gender_group",
    "canon_group_2",
    "norton_status",
    "two_tier_primary_macro_id",
    "design_weight",
}


def test_wp23_disjointness_quotas_and_weights():
    dev = pd.read_csv(PRIV_DIR / "development_private_map.csv")
    core = pd.read_csv(PRIV_DIR / "audit_core_private_map.csv")
    rr = pd.read_csv(PRIV_DIR / "reread_private_map.csv")
    supp = pd.read_csv(PRIV_DIR / "no_hit_supplement_private_map.csv")
    res = pd.read_parquet(PRIV_DIR / "reserve_pool.parquet")
    frame = pd.read_parquet(PRIV_DIR / "sampling_frame.parquet")

    assert len(dev) == 20
    assert len(core) == 96
    assert len(rr) == 16
    assert len(supp) == 44
    assert len(frame) == 11983

    # Exact Corpus A only (zero Corpus B)
    for df in (dev, core, rr, supp, res, frame):
        assert (df["partition"] == "A").all()

    # Reserve-first isolation: dev strictly in A_discovery; core/rr/supp/reserve strictly in A_holdout
    assert (dev["wp22_split"] == "A_discovery").all()
    assert (core["wp22_split"] == "A_holdout").all()
    assert (rr["wp22_split"] == "A_holdout").all()
    assert (supp["wp22_split"] == "A_holdout").all()
    assert (res["wp22_split"] == "A_holdout").all()

    # Zero overlap across dev, core, supp, reserve
    dev_ids = set(dev["canonical_poem_id"])
    core_ids = set(core["canonical_poem_id"])
    rr_ids = set(rr["canonical_poem_id"])
    supp_ids = set(supp["canonical_poem_id"])
    res_ids = set(res["canonical_poem_id"])

    assert len(dev_ids & core_ids) == 0
    assert len(dev_ids & supp_ids) == 0
    assert len(dev_ids & res_ids) == 0
    assert len(core_ids & supp_ids) == 0
    assert len(core_ids & res_ids) == 0
    assert len(supp_ids & res_ids) == 0
    assert rr_ids.issubset(core_ids)
    assert len(core_ids) + len(supp_ids) + len(res_ids) == 4793

    # Exact core 96 quotas: 16 clear, 4 ambiguous, 4 no_hit per period P1-P4
    for period in ("P1", "P2", "P3", "P4"):
        p_core = core[core["analysis_period"] == period]
        assert (p_core["scanner_stratum"] == "clear").sum() == 16
        assert (p_core["scanner_stratum"] == "ambiguous").sum() == 4
        assert (p_core["scanner_stratum"] == "no_hit").sum() == 4
        p_dev = dev[dev["analysis_period"] == period]
        assert len(p_dev) == 5
        p_rr = rr[rr["analysis_period"] == period]
        assert len(p_rr) == 4
        p_supp = supp[supp["analysis_period"] == period]
        assert len(p_supp) == 11 and (p_supp["scanner_stratum"] == "no_hit").all()

    # Design weights sum back to holdout N_h (4,793) exactly!
    assert abs(core["design_weight"].sum() - 4793.0) < 1e-6

    # Reread aliases must be completely distinct from core aliases
    assert len(set(rr["case_alias"]) & set(core["case_alias"])) == 0


def test_wp23_masked_packets_strict_masking_and_sha256_integrity():
    packet_paths = [
        (DEV_DIR / "dev_20_masked.jsonl", 20, "DEV-"),
        (PACKETS_DIR / "audit_96_masked.jsonl", 96, "AUD-"),
        (PACKETS_DIR / "reread_16_masked.jsonl", 16, "RRD-"),
        (PACKETS_DIR / "no_hit_supp_44_masked.jsonl", 44, "NHS-"),
    ]
    for path, expected_n, prefix in packet_paths:
        assert path.exists(), f"Missing masked packet: {path}"
        lines = [ln for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        assert len(lines) == expected_n
        orders = []
        for ln in lines:
            obj = json.loads(ln)
            keys = set(obj.keys())
            assert keys == ALLOWED_MASKED_KEYS, f"Unexpected keys in {path.name}: {keys ^ ALLOWED_MASKED_KEYS}"
            assert len(keys & FORBIDDEN_METADATA_KEYS) == 0
            assert obj["input_condition"] == "body_only"
            assert obj["case_alias"].startswith(prefix)
            assert hashlib.sha256(obj["poem_body"].encode("utf-8")).hexdigest() == obj["body_sha256"]
            orders.append(obj["order"])
        assert orders == list(range(1, expected_n + 1))

    # Public manifest & report exist and contain zero raw poem IDs
    man_text = (OUT_DIR / "wp23_sampling_manifest.json").read_text(encoding="utf-8")
    assert "cw_a_" not in man_text
    assert (OUT_DIR / "wp23_sampling_report.md").exists()
    assert (OUT_DIR / "wp23_stratum_inventory.csv").exists()
