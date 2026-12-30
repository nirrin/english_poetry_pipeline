"""Pytest Gate G0 verification tests for frozen WP0 protocol wp0/protocol."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
PROTO_DIR = ROOT / "wp0/protocol"

EXPECTED_FILES = [
    "research_protocol.md",
    "analytical_definitions.md",
    "research_question_matrix.csv",
    "protocol_config.yaml",
    "expected_outputs.csv",
    "literature_notes.md",
    "bibliography.bib",
    "research_decisions.csv",
    "protocol_deviations.csv",
    "risk_register.csv",
    "g0_validation_report.md",
    "manifest.sha256",
]


def test_wp0_all_12_deliverables_and_sha256_manifest():
    for fname in EXPECTED_FILES:
        assert (PROTO_DIR / fname).exists(), f"Missing WP0 deliverable: {fname}"
    lines = [ln.strip() for ln in (PROTO_DIR / "manifest.sha256").read_text().splitlines() if ln.strip()]
    assert len(lines) == len(EXPECTED_FILES) - 1
    for ln in lines:
        expected_hex, fname = ln.split("  ", 1)
        actual_hex = hashlib.sha256((PROTO_DIR / fname).read_bytes()).hexdigest()
        assert actual_hex == expected_hex, f"SHA-256 mismatch for {fname}"


def test_wp0_protocol_config_reconciles_with_wp1():
    p_cfg = yaml.safe_load((PROTO_DIR / "protocol_config.yaml").read_text())
    w_cfg = yaml.safe_load((ROOT / "wp1/config/wp1_config.yaml").read_text())
    assert p_cfg["chronology"]["primary"] == w_cfg["primary_scenario_id"] == "C2_creation_extended"
    assert p_cfg["research_period"]["start_year"] == w_cfg["study_window"]["min_year"] == 1798
    assert p_cfg["research_period"]["end_year"] == w_cfg["study_window"]["max_year"] == 1929
    assert p_cfg["topic_anchor_rq1c"]["primary_avian_macro_id"] == 11
    assert p_cfg["scope"]["expose_b_for_discovery"] is False
    assert p_cfg["scope"]["rerun_topic_modeling"] is False


def test_wp0_rq_matrix_and_bibliography_integrity():
    rq = pd.read_csv(PROTO_DIR / "research_question_matrix.csv")
    assert set(rq["rq_id"].unique()) == {"RQ1", "RQ2", "RQ3", "RQ4", "RQ5"}
    assert rq["analysis_id"].is_unique

    bib = (PROTO_DIR / "bibliography.bib").read_text()
    lit = (PROTO_DIR / "literature_notes.md").read_text()
    bib_keys = set(re.findall(r"@\w+\{([^,\s]+),", bib))
    note_keys = set(re.findall(r"^### \[([^\]]+)\]", lit, flags=re.M))
    assert bib_keys == note_keys
    assert len(bib_keys) >= 15


def test_wp0_gate_g0_decision_recorded():
    rep = (PROTO_DIR / "g0_validation_report.md").read_text()
    assert "## Decision: **CONDITIONAL PASS**" in rep or "## Decision: **PASS**" in rep
    assert "**FAIL**" not in rep
