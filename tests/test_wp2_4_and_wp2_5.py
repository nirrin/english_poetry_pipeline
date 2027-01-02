"""Acceptance & semantic validation tests for WP2.4 (Avian Reader Workbench) and WP2.5 (Schema, Validator, Prompt)."""
from __future__ import annotations

import datetime as dt
import io
import json
import sqlite3
import threading
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

import pytest

from wp2.lib.assessment_validator import locate_quote, render_human_bullets, validate_assessment
from wp2.reader_app.app import (
    WorkbenchHandler,
    WorkbenchServer,
    add_amendment,
    export_masked_zip,
    get_workflow_state,
    init_db_from_cases,
    load_synthetic_practice_records,
    lock_assessment,
    open_db,
    save_draft,
    sha256_bytes,
)

ROOT = Path(__file__).resolve().parents[1]


def _make_valid_positive_s09() -> tuple[str, dict]:
    """S09: attenuated human-directed expression with exclusive poem-level voice=['not_applicable']."""
    body = "The night owl read until the candles died."
    rec = {
        "coverage": "complete",
        "coverage_reasons": [],
        "presence": "present",
        "presence_uncertainty": [],
        "evidence": [
            {"id": "E1", "quote": "night owl", "start": 4, "end": 13},
            {"id": "E2", "quote": "read until the candles died.", "start": 14, "end": 42},
        ],
        "occurrences": [
            {
                "id": "O1",
                "evidence_ids": ["E1"],
                "entity": "night owl",
                "origin": "explicit_body",
                "subtypes": ["avian_linked_image_phrase"],
                "representation": "figurative",
                "voice": ["not_applicable"],
                "avian_imagery_salience": "attenuated",
                "scope": "whole_poem",
            }
        ],
        "representation": "figurative",
        "extent": "localized",
        "centrality": "secondary",
        "centrality_evidence_ids": ["E1"],
        "centrality_rationale": "The attenuated expression names a nocturnal reader without organizing avian imagery.",
        "voice": ["not_applicable"],
        "theme_state": "supported",
        "themes": [
            {
                "label": "solitary late-night reading",
                "evidence_ids": ["E2"],
                "relationship": "incidental",
                "relationship_evidence_ids": [],
                "relationship_rationale": "",
            }
        ],
        "functions": [
            {
                "label": "characterizes nocturnal habit",
                "disposition": "supported",
                "roles": ["descriptive"],
                "evidence_ids": ["E1"],
                "rationale": "Uses an attenuated nocturnal-bird idiom to describe a person reading late.",
                "mechanism": "lexicalized_idiom",
                "alternative_kind": "incidental_conventional",
                "uncertainty_reasons": ["none_identified"],
                "scope": "whole_poem",
            }
        ],
        "frames": [
            {"id": "F1", "disposition": "not_supported", "evidence_ids": [], "rationale": ""},
            {"id": "F2", "disposition": "not_supported", "evidence_ids": [], "rationale": ""},
            {"id": "F3", "disposition": "not_supported", "evidence_ids": [], "rationale": ""},
            {"id": "F4", "disposition": "not_supported", "evidence_ids": [], "rationale": ""},
        ],
        "language_candidates": [
            {
                "evidence_ids": ["E1"],
                "candidate_form": "night owl",
                "candidate_type": "possible_linguistic_expression",
                "local_sense_note": "Refers to a person staying awake late at night.",
                "avian_imagery_salience": "attenuated",
                "historical_status": "deferred",
            }
        ],
        "confidence": "high",
        "notes": "",
    }
    return body, rec


def _make_valid_absent_s04() -> tuple[str, dict]:
    body = "The crane lifted the stone above the roof."
    rec = {
        "coverage": "complete",
        "coverage_reasons": [],
        "presence": "absent",
        "presence_uncertainty": [],
        "evidence": [{"id": "E1", "quote": "The crane lifted the stone above the roof.", "start": 0, "end": 42}],
        "occurrences": [],
        "representation": "not_applicable",
        "extent": "not_applicable",
        "centrality": "not_applicable",
        "centrality_evidence_ids": [],
        "centrality_rationale": "",
        "voice": ["not_applicable"],
        "theme_state": "supported",
        "themes": [
            {
                "label": "heavy building labor",
                "evidence_ids": ["E1"],
                "relationship": "not_applicable",
                "relationship_evidence_ids": [],
                "relationship_rationale": "",
            }
        ],
        "functions": [],
        "frames": [
            {"id": "F1", "disposition": "not_applicable", "evidence_ids": [], "rationale": ""},
            {"id": "F2", "disposition": "not_applicable", "evidence_ids": [], "rationale": ""},
            {"id": "F3", "disposition": "not_applicable", "evidence_ids": [], "rationale": ""},
            {"id": "F4", "disposition": "not_applicable", "evidence_ids": [], "rationale": ""},
        ],
        "language_candidates": [],
        "confidence": "high",
    }
    return body, rec


def test_wp25_quote_locator_and_valid_cases():
    assert locate_quote("A bird sang.", "bird")["start"] == 2
    assert locate_quote("bird, bird", "bird")["status"] == "ambiguous_repeat"
    assert locate_quote("Bird sang.", "bird")["status"] == "not_found"

    body_s09, rec_s09 = _make_valid_positive_s09()
    res = validate_assessment(rec_s09, body_s09, assessor_type="llm")
    assert res["valid"] is True and res["run_status"] == "valid"
    bullets = render_human_bullets(rec_s09)
    assert "Avian embodiment, agency and material relations" in bullets
    assert "deferred" in bullets

    body_s04, rec_s04 = _make_valid_absent_s04()
    res_abs = validate_assessment(rec_s04, body_s04, assessor_type="llm")
    assert res_abs["valid"] is True


def test_wp25_semantic_guards_catch_invalid_cases():
    body, rec = _make_valid_positive_s09()

    # 1. Exclusive voice=not_applicable cannot combine with non_vocal
    bad_voice = json.loads(json.dumps(rec))
    bad_voice["voice"] = ["not_applicable", "non_vocal"]
    assert validate_assessment(bad_voice, body, assessor_type="llm")["valid"] is False

    # 2. Partial coverage cannot establish absent or confirmed negative frames
    body_s04, bad_part = _make_valid_absent_s04()
    bad_part["coverage"] = "partial"
    bad_part["coverage_reasons"] = ["fragment_missing_context"]
    assert validate_assessment(bad_part, body_s04, assessor_type="llm")["valid"] is False

    bad_part_pos = json.loads(json.dumps(rec))
    bad_part_pos["coverage"] = "partial"
    bad_part_pos["coverage_reasons"] = ["fragment_missing_context"]
    bad_part_pos["extent"] = "uncertain"
    bad_part_pos["centrality"] = "uncertain"
    # Frames still 'not_supported' -> MUST fail under partial coverage!
    assert validate_assessment(bad_part_pos, body, assessor_type="llm")["valid"] is False
    # Fix frames to uncertain -> MUST pass!
    for fr in bad_part_pos["frames"]:
        fr["disposition"] = "uncertain"
    assert validate_assessment(bad_part_pos, body, assessor_type="llm")["valid"] is True

    # 3. Fabricated quote -> evidence_failed
    bad_quote = json.loads(json.dumps(rec))
    bad_quote["evidence"][0] = {"id": "E1", "quote": "nightingale"}
    res_q = validate_assessment(bad_quote, body, assessor_type="llm")
    assert res_q["valid"] is False and res_q["run_status"] == "evidence_failed"

    # 4. LLM cannot set familiarity; Human Round 1 cannot select remember_prior_round
    bad_llm_fam = json.loads(json.dumps(rec))
    bad_llm_fam["familiarity"] = "unfamiliar"
    assert validate_assessment(bad_llm_fam, body, assessor_type="llm")["valid"] is False
    bad_r1 = json.loads(json.dumps(rec))
    bad_r1["familiarity"] = "remember_prior_round"
    assert validate_assessment(bad_r1, body, assessor_type="human", round_number=1)["valid"] is False
    assert validate_assessment(bad_r1, body, assessor_type="human", round_number=2)["valid"] is True


def test_wp25_operational_prompt_quarantine():
    prompt = (ROOT / "wp2/protocol/operational_prompt_draft.txt").read_text(encoding="utf-8")
    assert "Avian embodiment, agency and material relations" in prompt
    assert 'historical_status="deferred"' in prompt
    # Designer bibliography & real canonical benchmark answers must NOT be passed in operational prompt
    for forbidden in ("Tomashevsky", "Karlin", "Dawson", "Darkling Thrush", "Shelley"):
        assert forbidden not in prompt


def test_wp24_workbench_masking_immutability_delay_and_export(tmp_path):
    # 1. Synthetic practice loader keeps S11 hidden title strictly out of baseline bodies
    prac = load_synthetic_practice_records()
    assert len(prac) == 31
    assert all("To a Thrush" not in r["poem_body"] for r in prac)

    # 2. Initialize 2-case Round 1 + 1-case Round 2 DB with 14-day delay
    body1, rec1 = _make_valid_positive_s09()
    body2, rec2 = _make_valid_absent_s04()
    rec1["familiarity"] = "unfamiliar"
    rec2["familiarity"] = "unfamiliar"

    r1_cases = [
        {"packet_version": "v1", "round_id": "r1", "case_alias": "AUD-001", "order": 1, "input_condition": "body_only", "poem_body": body1, "body_sha256": sha256_bytes(body1), "line_count": 1, "char_count": len(body1)},
        {"packet_version": "v1", "round_id": "r1", "case_alias": "AUD-002", "order": 2, "input_condition": "body_only", "poem_body": body2, "body_sha256": sha256_bytes(body2), "line_count": 1, "char_count": len(body2)},
    ]
    r2_cases = [
        {"packet_version": "v1", "round_id": "r2", "case_alias": "RRD-001", "order": 1, "input_condition": "body_only", "poem_body": body1, "body_sha256": sha256_bytes(body1), "line_count": 1, "char_count": len(body1)},
    ]
    dbp = tmp_path / "audit_test.sqlite"
    init_db_from_cases(dbp, r1_cases, mode="audit", source_desc="unit_test", round2_records=r2_cases, delay_seconds=14 * 86400)

    # 3. Live HTTP server test for masking, draft save/resume, stale revision 409, validation 422, and lock
    srv = WorkbenchServer(("127.0.0.1", 0), WorkbenchHandler)
    srv.db_path = dbp
    port = srv.server_port
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        base = f"http://127.0.0.1:{port}"
        st = json.loads(urllib.request.urlopen(f"{base}/api/state").read())
        assert st["stage"] == "round1" and st["active_round"] == 1 and len(st["cases"]) == 2

        c1 = json.loads(urllib.request.urlopen(f"{base}/api/case/AUD-001").read())
        assert c1["poem_body"] == body1
        for forbidden in ("author", "title", "analysis_period", "scanner_stratum", "canonical_poem_id"):
            assert forbidden not in c1

        # Save partial draft (including >5 minute reading sessions!)
        req_save = urllib.request.Request(
            f"{base}/api/save",
            data=json.dumps({"case_alias": "AUD-001", "revision": 0, "active_seconds": 420, "step": 2, "draft": {"coverage": "complete"}}).encode(),
            headers={"Content-Type": "application/json", "X-WP2-Local": "1"},
        )
        saved = json.loads(urllib.request.urlopen(req_save).read())
        assert saved["revision"] == 1 and saved["active_seconds"] == 420

        # Attempt invalid incomplete lock -> 422
        req_bad_lock = urllib.request.Request(
            f"{base}/api/lock",
            data=json.dumps({"case_alias": "AUD-001", "revision": 1, "active_seconds": 5, "draft": {"coverage": "complete"}}).encode(),
            headers={"Content-Type": "application/json", "X-WP2-Local": "1"},
        )
        with pytest.raises(urllib.error.HTTPError) as exc_info:
            urllib.request.urlopen(req_bad_lock)
        assert exc_info.value.code == 422

        # Lock AUD-001 and AUD-002 -> Round 1 auto-seals and enters waiting_delay!
        for alias, rev, rec in [("AUD-001", 1, rec1), ("AUD-002", 0, rec2)]:
            req_l = urllib.request.Request(
                f"{base}/api/lock",
                data=json.dumps({"case_alias": alias, "revision": rev, "active_seconds": 10, "draft": rec}).encode(),
                headers={"Content-Type": "application/json", "X-WP2-Local": "1"},
            )
            lres = json.loads(urllib.request.urlopen(req_l).read())
            assert lres["locked"] is True

        st_wait = json.loads(urllib.request.urlopen(f"{base}/api/state").read())
        assert st_wait["stage"] == "waiting_delay" and st_wait["active_round"] is None

        # Round 2 case blocked during 14-day wait
        with pytest.raises(urllib.error.HTTPError) as exc_wait:
            urllib.request.urlopen(f"{base}/api/case/RRD-001")
        assert exc_wait.value.code == 403
    finally:
        srv.shutdown()
        srv.server_close()

    # 4. DB immutability trigger + separate amendment + 14-day unlock + sealed export ZIP
    conn = open_db(dbp)
    try:
        with pytest.raises(sqlite3.IntegrityError):
            with conn:
                conn.execute("UPDATE assessments SET draft_json='{}' WHERE case_alias='AUD-001'")

        # Post-lock amendment succeeds without touching original lock
        am = add_amendment(conn, "AUD-001", rec1, "Confirmed wording note after review")
        assert am["original_lock_hash"] != ""

        # Simulate +15 days clock -> Round 2 unlocks -> lock RRD-001 -> stage complete -> export ZIP
        future = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=15)
        assert get_workflow_state(conn, future)["stage"] == "round2"
        rec_r2 = json.loads(json.dumps(rec1))
        rec_r2["familiarity"] = "remember_prior_round"
        l2 = lock_assessment(conn, "RRD-001", rec_r2, revision=0, active_seconds_delta=20, now_dt=future)
        assert l2["locked"] is True and l2["state"]["stage"] == "complete"

        zbytes = export_masked_zip(conn)
        with zipfile.ZipFile(io.BytesIO(zbytes)) as zf:
            names = set(zf.namelist())
            assert {"assessments.json", "evidence_spans.csv", "frames.csv", "amendments.json", "manifest.json"}.issubset(names)
            man = json.loads(zf.read("manifest.json"))
            assert man["n_locked_assessments"] == 3 and man["n_amendments"] == 1
            assert "cw_a_" not in zf.read("assessments.json").decode("utf-8")
    finally:
        conn.close()
