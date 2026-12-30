"""Pytest Gate G1 verification tests for frozen WP1 release wp1/output/wp1_v1."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RELEASE_DIR = ROOT / "wp1/output/wp1_v1"

EXPECTED_FILES = [
    "corpus_manifest.json",
    "corpus_index.parquet",
    "poem_record_crosswalk.csv",
    "corpus_exclusions.csv",
    "corpus_overlap_audit.csv",
    "date_evidence.csv",
    "date_provenance.csv",
    "date_assignments.parquet",
    "author_metadata.csv",
    "author_alias_map.csv",
    "norton_representation_register.csv",
    "analysis_partition.csv",
    "structural_metrics_coverage_report.csv",
    "topic_coverage_report.csv",
    "corpus_descriptives.csv",
    "gender_canon_period_matrix.csv",
    "author_concentration_by_period.csv",
    "date_sensitivity_report.md",
    "metadata_audit.md",
    "validation_report.json",
    "manifest.sha256",
]


def test_wp1_all_deliverables_and_sha256_manifest():
    for fname in EXPECTED_FILES:
        assert (RELEASE_DIR / fname).exists(), f"Missing WP1 deliverable: {fname}"
    sha_lines = [ln.strip() for ln in (RELEASE_DIR / "manifest.sha256").read_text().splitlines() if ln.strip()]
    assert len(sha_lines) == len(EXPECTED_FILES) - 1
    for ln in sha_lines:
        expected_hex, fname = ln.split("  ", 1)
        actual_hex = hashlib.sha256((RELEASE_DIR / fname).read_bytes()).hexdigest()
        assert actual_hex == expected_hex, f"SHA-256 mismatch for {fname}"


def test_wp1_gate_g1_verdict_pass():
    rep = json.loads((RELEASE_DIR / "validation_report.json").read_text())
    assert rep["gate_g1_verdict"] == "PASS"
    assert rep["checks_failed"] == 0
    assert rep["primary_scenario_id"] == "C2_creation_extended"


def test_wp1_canonical_index_and_partitions_invariants():
    idx = pd.read_parquet(RELEASE_DIR / "corpus_index.parquet")
    assign = pd.read_parquet(RELEASE_DIR / "date_assignments.parquet")
    assert idx["canonical_poem_id"].is_unique
    assert not assign.duplicated(["canonical_poem_id", "scenario_id"]).any()
    assert set(assign["canonical_poem_id"]) == set(idx["canonical_poem_id"])
    assert idx.loc[idx["partition"] == "B2", "author_exposed_in_a"].eq(False).all()
    assert idx.loc[idx["partition"] == "B1", "author_exposed_in_a"].eq(True).all()
    assert set(idx["partition"].unique()) == {"A", "B1", "B2"}
    assert (idx["word_count"] > 0).all()
    assert (idx["line_count"] > 0).all()


def test_wp1_norton_and_date_scenario_rules():
    idx = pd.read_parquet(RELEASE_DIR / "corpus_index.parquet")
    assign = pd.read_parquet(RELEASE_DIR / "date_assignments.parquet")
    for threshold in (2, 3, 4):
        known = idx["norton_count"].notna()
        expected = idx.loc[known, "norton_count"] >= threshold
        assert (idx.loc[known, f"canon_group_{threshold}"].eq("higher") == expected).all()

    pub_v = assign[assign["scenario_id"] == "P2_pub_verified"]
    assert not pub_v["date_basis"].isin(
        ["death_year_proxy", "death_capped_proxy", "composition", "earlier_work_proxy"]
    ).any()
    pub_w = assign[assign["scenario_id"] == "P1_pub_working"]
    assert not pub_w["date_basis"].isin(["death_year_proxy", "death_capped_proxy", "composition"]).any()
