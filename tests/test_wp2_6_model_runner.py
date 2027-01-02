"""Tests for WP2.6/WP2.8 crash-safe sealed LLM assessment runner (wp2/scripts/05_run_models.py)."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
RUNNER_PATH = REPO_ROOT / "wp2/scripts/05_run_models.py"


def _load_runner():
    spec = importlib.util.spec_from_file_location("wp2_run_models", RUNNER_PATH)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _valid_present_record(quote: str) -> dict[str, Any]:
    return {
        "coverage": "complete",
        "coverage_reasons": [],
        "familiarity": None,
        "presence": "present",
        "presence_uncertainty": [],
        "evidence": [{"id": "E1", "quote": quote}],
        "occurrences": [
            {
                "id": "O1",
                "evidence_ids": ["E1"],
                "entity": "nightingale",
                "origin": "explicit_body",
                "subtypes": ["avian_creature", "identifiable_species_group", "avian_vocalization"],
                "representation": "literal",
                "voice": ["audible_represented"],
                "avian_imagery_salience": "not_applicable",
            }
        ],
        "representation": "literal",
        "extent": "localized",
        "centrality": "significant",
        "centrality_evidence_ids": ["E1"],
        "centrality_rationale": "The nightingale's song anchors the poem's central turn.",
        "voice": ["audible_represented"],
        "theme_state": "supported",
        "themes": [
            {
                "label": "nocturnal song and solitude",
                "evidence_ids": ["E1"],
                "relationship": "direct",
                "relationship_evidence_ids": ["E1"],
                "relationship_rationale": "The bird's singing directly embodies the speaker's solitude.",
            }
        ],
        "functions": [
            {
                "label": "expresses nocturnal longing",
                "disposition": "supported",
                "mechanism": "auditory scene",
                "roles": ["thematic"],
                "evidence_ids": ["E1"],
                "rationale": "The song voices the speaker's longing in the dark.",
                "alternative_kind": "none_identified",
                "alternative_note": "",
                "uncertainty_reasons": ["none_identified"],
            }
        ],
        "frames": [
            {"id": "F1", "disposition": "not_supported", "evidence_ids": [], "rationale": ""},
            {"id": "F2", "disposition": "not_supported", "evidence_ids": [], "rationale": ""},
            {"id": "F3", "disposition": "not_supported", "evidence_ids": [], "rationale": ""},
            {"id": "F4", "disposition": "not_supported", "evidence_ids": [], "rationale": ""},
        ],
        "language_candidates": [],
    }


def _valid_absent_record(quote: str) -> dict[str, Any]:
    return {
        "coverage": "complete",
        "coverage_reasons": [],
        "familiarity": None,
        "presence": "absent",
        "presence_uncertainty": [],
        "evidence": [{"id": "E1", "quote": quote}],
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
                "label": "winter stillness",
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
    }


def test_runner_valid_retry_repair_context_and_seal(tmp_path: Path) -> None:
    mod = _load_runner()
    db_path = tmp_path / "pilot.sqlite"
    conn = mod.open_model_ledger(db_path)

    manifest = {"run_id": "test_run", "model": "qwen2.5:14b", "seed": 42}
    mod.register_or_verify_manifest(conn, "test_run", manifest, sealed=True)
    # Mixed-run manifest guard
    with pytest.raises(ValueError, match="Manifest mismatch"):
        mod.register_or_verify_manifest(conn, "test_run", {**manifest, "seed": 99}, sealed=True)

    cases = [
        {
            "case_alias": "DEV-001",
            "order": 1,
            "input_condition": "body_only",
            "poem_body": "A nightingale sang softly in the dark wood.\nThe hills were silent.",
        },
        {
            "case_alias": "DEV-002",
            "order": 2,
            "input_condition": "body_only",
            "poem_body": "Cold frost lay white upon the silent road.\nNo leaf stirred.",
        },
        {
            "case_alias": "DEV-003",
            "order": 3,
            "input_condition": "body_only",
            "poem_body": "A nightingale sang clearly by the window.\nI listened till dawn.",
        },
        {
            "case_alias": "DEV-004",
            "order": 4,
            "input_condition": "body_only",
            "poem_body": "Long poem " * 4000,
        },
    ]
    inserted = mod.enqueue_packet(conn, "test_run", cases, "System prompt.")
    assert inserted == 4

    jobs = {
        r["case_alias"]: r
        for r in conn.execute("SELECT * FROM model_jobs WHERE run_id='test_run' ORDER BY case_order")
    }

    # 1. DEV-001: Valid on first attempt
    def chat_valid(messages):
        rec = _valid_present_record("A nightingale sang softly in the dark wood.")
        return {"message": {"content": json.dumps(rec)}, "prompt_eval_count": 200, "eval_count": 300, "done_reason": "stop"}

    st1 = mod.run_single_job(
        conn, jobs["DEV-001"], system_prompt="System prompt.", chat_fn=chat_valid,
        num_ctx=4096, reserve_output_tokens=1024, worker_token="w-test",
    )
    assert st1 == "valid"

    # 2. DEV-002: Transient runtime_failed -> transient_retry succeeds
    calls_2 = {"n": 0}
    def chat_transient(messages):
        calls_2["n"] += 1
        if calls_2["n"] == 1:
            raise TimeoutError("simulated transient timeout")
        rec = _valid_absent_record("Cold frost lay white upon the silent road.")
        return {"message": {"content": json.dumps(rec)}, "prompt_eval_count": 180, "eval_count": 210, "done_reason": "stop"}

    st2 = mod.run_single_job(
        conn, jobs["DEV-002"], system_prompt="System prompt.", chat_fn=chat_transient,
        num_ctx=4096, reserve_output_tokens=1024, worker_token="w-test",
    )
    assert st2 == "valid"
    row2 = conn.execute("SELECT first_attempt_status, final_status, transient_retries FROM model_jobs WHERE case_alias='DEV-002'").fetchone()
    assert row2["first_attempt_status"] == "runtime_failed"
    assert row2["final_status"] == "valid"
    assert row2["transient_retries"] == 1

    # 3. DEV-003: Hallucinated quote (evidence_failed) -> syntax_repair succeeds, preserving initial failure
    calls_3 = {"n": 0}
    def chat_repair(messages):
        calls_3["n"] += 1
        if calls_3["n"] == 1:
            rec = _valid_present_record("A nightingale sang loudly by the door.")  # not verbatim!
        else:
            rec = _valid_present_record("A nightingale sang clearly by the window.")
        return {"message": {"content": json.dumps(rec)}, "prompt_eval_count": 220, "eval_count": 310, "done_reason": "stop"}

    st3 = mod.run_single_job(
        conn, jobs["DEV-003"], system_prompt="System prompt.", chat_fn=chat_repair,
        num_ctx=4096, reserve_output_tokens=1024, worker_token="w-test",
    )
    assert st3 == "valid"
    row3 = conn.execute("SELECT first_attempt_status, final_status, repair_retries FROM model_jobs WHERE case_alias='DEV-003'").fetchone()
    assert row3["first_attempt_status"] == "evidence_failed"
    assert row3["final_status"] == "valid"
    assert row3["repair_retries"] == 1
    atts3 = conn.execute("SELECT attempt_kind, operational_status FROM model_attempts WHERE case_alias='DEV-003' ORDER BY attempt_number").fetchall()
    assert [(a["attempt_kind"], a["operational_status"]) for a in atts3] == [
        ("primary", "evidence_failed"),
        ("syntax_repair", "valid"),
    ]

    # 4. DEV-004: Pre-flight context_exceeded without invoking model
    def chat_should_not_be_called(messages):
        raise AssertionError("Model must not be called when pre-flight context budget is exceeded")

    st4 = mod.run_single_job(
        conn, jobs["DEV-004"], system_prompt="System prompt.", chat_fn=chat_should_not_be_called,
        num_ctx=4096, reserve_output_tokens=1024, worker_token="w-test",
    )
    assert st4 == "context_exceeded"

    # 5. Summary exposes operational accounting only
    summary = mod.summarize_ledger(conn, "test_run")
    assert summary["sealed"] is True
    assert summary["intended_cases"] == 4
    assert summary["final_status_counts"]["valid"] == 3
    assert summary["final_status_counts"]["context_exceeded"] == 1
    assert summary["first_attempt_status_counts"]["valid"] == 1
    assert summary["first_attempt_status_counts"]["runtime_failed"] == 1
    assert summary["first_attempt_status_counts"]["evidence_failed"] == 1
    assert summary["transient_retries"] == 1
    assert summary["syntax_repairs"] == 1

    # 6. Export refuses while sealed, succeeds only with force_unseal=True
    with pytest.raises(RuntimeError, match="SEALED"):
        mod.export_run(conn, "test_run", tmp_path / "out", force_unseal=False)

    out_jsonl = mod.export_run(conn, "test_run", tmp_path / "out", force_unseal=True)
    exported = [json.loads(l) for l in out_jsonl.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(exported) == 4
    assert exported[0]["evidence_resolved"][0]["status"] == "resolved"
    assert exported[3]["final_status"] == "context_exceeded"
    conn.close()
