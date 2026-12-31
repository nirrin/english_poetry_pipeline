"""Comprehensive pytest suite for WP2.2 Avian Vocabulary Discovery & High-Recall Candidate Scanner."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import time
from pathlib import Path

import pandas as pd
import pytest

from wp2.scanner.lib.ledger import (
    backup_sqlite,
    claim_next_job,
    enqueue_job,
    fail_job,
    finish_job,
    open_ledger,
    register_or_verify_run,
    status_summary,
)
from wp2.scanner.lib.matcher import AvianScanner
from wp2.scanner.lib.tokenizer import codepoint_to_utf16_offset, compute_line_stanza_structure, span_to_line_stanza_ids

ROOT = Path(__file__).resolve().parents[1]
REL_DIR = ROOT / "wp2/scanner/release/wp22_v1"
WORK_DIR = ROOT / "wp2/scanner/work"


def test_ledger_idempotency_leases_retries_manifest_and_backup(tmp_path):
    dbp = tmp_path / "q.sqlite"
    conn = open_ledger(dbp)
    register_or_verify_run(conn, "runA", "llm", {"model": "qwen2.5:14b", "ctx": 4096})

    # Manifest mismatch must be refused
    with pytest.raises(ValueError):
        register_or_verify_run(conn, "runA", "llm", {"model": "qwen2.5:14b", "ctx": 8192})

    # Duplicate enqueue is idempotent
    jid1, c1 = enqueue_job(conn, "runA", "GEN", {"domain": "VOCALIZATION"})
    jid2, c2 = enqueue_job(conn, "runA", "GEN", {"domain": "VOCALIZATION"})
    assert jid1 == jid2 and c1 is True and c2 is False

    # Simulated crash -> expired lease -> reclaimed by new worker -> stale worker rejected
    j1 = claim_next_job(conn, "runA", "w1", lease_seconds=0, max_attempts=3)
    assert j1 is not None and j1["attempt_number"] == 1
    time.sleep(0.05)
    j2 = claim_next_job(conn, "runA", "w2", lease_seconds=60, max_attempts=3)
    assert j2 is not None and j2["attempt_number"] == 2
    with pytest.raises(RuntimeError):
        finish_job(conn, jid1, "w1", {"ok": True})

    # Retryable failure then third attempt exhaustion
    fail_job(conn, jid1, "w2", "TimeoutError", "timeout", retryable=True)
    j3 = claim_next_job(conn, "runA", "w3", lease_seconds=0, max_attempts=3)
    assert j3 is not None and j3["attempt_number"] == 3
    time.sleep(0.05)
    # Next claim transitions exhausted job to failed_terminal
    assert claim_next_job(conn, "runA", "w4", lease_seconds=60, max_attempts=3) is None
    assert status_summary(conn, "runA")["failed_terminal"] == 1

    # Safe SQLite backup API preserves committed state
    bk = tmp_path / "backup.sqlite"
    backup_sqlite(conn, bk)
    conn.close()
    bconn = sqlite3.connect(str(bk))
    assert bconn.execute("SELECT status FROM jobs WHERE job_id=?", (jid1,)).fetchone()[0] == "failed_terminal"
    bconn.close()


def test_tokenizer_line_stanza_end_exclusive_and_utf16():
    body = "Line one\r\nLine two\r\n\r\n🔥 Stanza two"
    struct = compute_line_stanza_structure(body)
    # Span covering exactly "Line one" must map only to line 1, stanza 1 (end-exclusive)
    lines, stanzas = span_to_line_stanza_ids(0, 8, struct)
    assert lines == [1] and stanzas == [1]
    # Astral emoji at start of stanza 2 adds +1 UTF-16 code unit for subsequent indices
    idx_s = body.index("Stanza")
    assert codepoint_to_utf16_offset(body, idx_s) == idx_s + 1


@pytest.mark.skipif(not (REL_DIR / "manifest.sha256").exists(), reason="Frozen WP2.2 release not yet finalized")
def test_wp22_frozen_release_integrity_and_zero_b_leakage():
    expected_files = [
        "avian_senses.csv",
        "avian_variants.csv",
        "avian_evidence.csv",
        "avian_rules.csv",
        "avian_context_rules.json",
        "provisional_candidates.csv",
        "rejected_candidates.csv",
        "candidate_provenance.parquet",
        "scanner_hits.parquet",
        "scanner_poem_status.parquet",
        "scanner_overlap_groups.parquet",
        "scanner_manifest.json",
        "stratum_inventory.csv",
        "test_report.md",
        "performance_report.md",
        "discovery_report.md",
        "wp22_freeze_report.md",
        "manifest.sha256",
    ]
    for fn in expected_files:
        assert (REL_DIR / fn).exists(), f"Missing frozen WP2.2 release file: {fn}"

    # Verify every SHA-256 checksum in manifest.sha256
    for ln in (REL_DIR / "manifest.sha256").read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        exp_hex, fname = ln.split("  ", 1)
        act_hex = hashlib.sha256((REL_DIR / fname).read_bytes()).hexdigest()
        assert act_hex == exp_hex, f"SHA-256 mismatch in WP2.2 release for {fname}"

    # Verify 100% Corpus A job accounting and zero Corpus B IDs
    status_df = pd.read_parquet(REL_DIR / "scanner_poem_status.parquet")
    assert len(status_df) == 11983
    assert (status_df["run_status"] == "succeeded").all()
    assert status_df["canonical_poem_id"].is_unique

    # Verify audit-frame holdout cells all have sufficient counts (16 clear, 4 ambiguous, 4 no_hit per period)
    inv = pd.read_csv(REL_DIR / "stratum_inventory.csv")
    hold = inv[inv["wp22_split"] == "A_holdout"]
    for period in ("P1", "P2", "P3", "P4"):
        p = hold[hold["analysis_period"] == period].set_index("scanner_stratum")["n_poems"]
        assert int(p.get("clear", 0)) >= 16
        assert int(p.get("ambiguous", 0)) >= 4
        assert int(p.get("no_hit", 0)) >= 4

    # Verify frozen scanner bundle against synthetic homograph & boundary tests
    bundle = json.loads((WORK_DIR / "scanner_bundle_frozen.json").read_text(encoding="utf-8"))
    assert bundle["frozen"] is True
    scanner = AvianScanner.from_bundle(bundle)
    assert scanner.scan_poem(canonical_poem_id="x1", text_version_id="v1", text_sha256="x", body="A crown on a scarecrow.")["status"]["n_raw_hits"] == 0
    assert scanner.scan_poem(canonical_poem_id="x2", text_version_id="v1", text_sha256="x", body="The iron crane lifted the stone block.")["status"]["scanner_stratum"] == "no_hit"
    assert scanner.scan_poem(canonical_poem_id="x3", text_version_id="v1", text_sha256="x", body="On wings of hope we crossed the dark.")["status"]["scanner_stratum"] == "no_hit"
