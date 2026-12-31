"""Verification tests for WP2.1 companion files synced to avian_codebook_draft.md (v0.4-draft)."""
from __future__ import annotations

import csv
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WP2_PROTO = ROOT / "wp2/protocol"
WP0_PROTO = ROOT / "wp0/protocol"


def test_wp2_1_expected_files_exist():
    expected = [
        "avian_codebook_draft.md",
        "applicability_matrix.csv",
        "legacy_to_wp2_field_map.csv",
        "dimension_admission_rules.yaml",
        "codebook_change_log.csv",
        "synthetic_practice_cases.json",
    ]
    for name in expected:
        assert (WP2_PROTO / name).exists(), f"Missing WP2.1 file: {name}"


def test_applicability_matrix_v04_invariants():
    with (WP2_PROTO / "applicability_matrix.csv").open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    assert len(rows) == 9
    by_pair = {(r["coverage"], r["presence"]): r for r in rows}
    assert set(by_pair.keys()) == {
        (cov, pres)
        for cov in ("complete", "partial", "uncertain")
        for pres in ("present", "absent", "uncertain")
    }

    # Partial or uncertain coverage must NEVER allow presence=absent
    for cov in ("partial", "uncertain"):
        assert by_pair[(cov, "absent")]["occurrences_allowed"] == "FORBIDDEN"
        assert by_pair[(cov, "absent")]["frames_allowed"] == "FORBIDDEN"

    # Section 9 item 2: voice=not_applicable admitted for motif-positive cases (e.g., S09)
    for cov in ("complete", "partial", "uncertain"):
        assert "not_applicable" in by_pair[(cov, "present")]["voice_allowed"]
        assert by_pair[(cov, "present")]["historical_status_blind"] == "deferred"

    # Section 9 item 3: partial/uncertain coverage forbids global centrality/extent and confirmed not_supported frames
    for cov in ("partial", "uncertain"):
        row = by_pair[(cov, "present")]
        assert row["extent_allowed"] == "uncertain"
        assert row["centrality_allowed"] == "uncertain"
        assert "not_supported" not in row["frames_allowed"]

    # Complete absent keeps motif fields not_applicable and themes independent
    ca = by_pair[("complete", "absent")]
    assert ca["occurrences_allowed"] == "0"
    assert ca["centrality_allowed"] == "not_applicable"
    assert ca["voice_allowed"] == "not_applicable"
    assert "supported" in ca["themes_allowed"]


def test_legacy_field_map_v04_sync():
    with (WP2_PROTO / "legacy_to_wp2_field_map.csv").open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    by_field = {r["wp2_field"]: r for r in rows}
    assert "frames" in by_field
    assert "F4_living_being" in by_field["frames"]["wp2_values"]
    assert "Avian embodiment, agency and material relations" in by_field["frames"]["notes"]

    # Section 9 item 4: T1 admits explicit OR implicit independent body evidence
    tier_row = by_field["title_evidence_tier"]
    assert "T1_independent_body" in tier_row["wp2_values"]
    assert "T2_clarified_body_plus_title" in tier_row["wp2_values"]
    assert "T3_authorial_title_only" in tier_row["wp2_values"]
    assert "T4_editorial_or_uncertain" in tier_row["wp2_values"]
    assert "T1_explicit_body" not in tier_row["wp2_values"]

    # Voice & subtypes reflect v0.4 rules
    assert "not_applicable" in by_field["voice"]["wp2_values"]
    assert "avian_vocalization" in by_field["voice"]["notes"]
    assert "fictional" in by_field["subtypes"]["notes"].lower()


def test_dimension_admission_rules_v04_sync_and_thresholds_preserved():
    rules = yaml.safe_load((WP2_PROTO / "dimension_admission_rules.yaml").read_text(encoding="utf-8"))
    assert rules["version"] == "wp2_admission_v0.4"
    assert rules["codebook_version"] == "v0.4-draft"
    assert rules["input_condition_baseline"] == "body_only"
    assert rules["reconciled_protocol_version"] == "wp0_v1.0"
    assert rules["reconciled_wp1_release"] == "wp1_v1"

    # F4 ID unchanged, display label synced to v0.3/v0.4
    assert rules["frame_display_labels"]["F4_living_being"] == "Avian embodiment, agency and material relations"
    assert "F4_living_being" in rules["provisional_targets"]["interpretive_frames_and_labels"]["applies_to"]

    # Pre-outcome numeric targets must NOT be silently lowered
    targets = rules["provisional_targets"]
    assert targets["accepted_span_integrity"]["target"] == 1.00
    assert targets["intended_run_accounting"]["target"] == 1.00
    assert targets["lexical_candidate_precision"]["target"] == 0.90
    assert targets["presence"]["metrics"]["precision_paired"] == 0.85
    assert targets["presence"]["metrics"]["recall_paired"] == 0.85
    assert targets["centrality"]["target"] == 0.80
    assert targets["interpretive_frames_and_labels"]["target"] == 0.80
    assert targets["interpretive_frames_and_labels"]["min_reviewed_reference_positives"] == 15
    assert targets["human_stability"]["subset_target_n"] == 16
    assert targets["human_stability"]["min_delay_days"] == 14

    # v0.4 diagnostics present
    assert "attenuated_only_vs_active_or_literal_breakdown" in targets["presence"]["additional_required_diagnostics"]
    assert "voice_call_song_vs_fictional_dialogue_separation" in targets["interpretive_frames_and_labels"]["additional_required_diagnostics"]
    assert set(rules["title_evidence_tiers"].keys()) == {
        "T1_independent_body",
        "T2_clarified_body_plus_title",
        "T3_authorial_title_only",
        "T4_editorial_or_uncertain",
    }


def test_synthetic_practice_cases_structure_and_masking():
    data = json.loads((WP2_PROTO / "synthetic_practice_cases.json").read_text(encoding="utf-8"))
    assert data["codebook_version"] == "v0.4-draft"
    cases = data["numbered_cases"]

    # 30 numbered cases (S01-S30), with S11 expanded into S11A and S11B -> 31 records
    assert len(cases) == 31
    numbered_ids = {c["numbered_id"] for c in cases}
    assert numbered_ids == {f"S{i:02d}" for i in range(1, 31)}
    case_ids = {c["case_id"] for c in cases}
    assert "S11A" in case_ids and "S11B" in case_ids

    # Optional contrasts are kept strictly outside numbered_cases
    assert len(data["optional_paired_contrasts"]) >= 5
    contrast_ids = {c["contrast_id"] for c in data["optional_paired_contrasts"]}
    assert "C_S08_seasonal_silence" in contrast_ids

    # Masking & exact line breaks checks
    for c in cases:
        body = c["baseline_body_text"]
        assert body.strip() != ""
        assert "To a Thrush" not in body, f"Hidden title leaked into baseline body of {c['case_id']}"
        assert " / " not in body, f"Slash placeholder not expanded to newline in {c['case_id']}"
        if c["format"] == "complete":
            assert c["expected_coverage"] == "complete"
        else:
            assert c["format"] == "local_excerpt"
            assert c["expected_coverage"] == "partial"

    by_id = {c["case_id"]: c for c in cases}
    assert by_id["S09"]["reference_guidance"]["voice"] == ["not_applicable"]
    assert by_id["S11A"]["post_lock_title_audit"]["expected_title_tier"] == "T3_authorial_title_only"
    assert by_id["S11B"]["post_lock_title_audit"]["expected_title_tier"] == "T2_clarified_body_plus_title"


def test_codebook_and_changelog_reconciled_with_wp0_bibliography():
    codebook = (WP2_PROTO / "avian_codebook_draft.md").read_text(encoding="utf-8")
    wp0_bib = (WP0_PROTO / "bibliography.bib").read_text(encoding="utf-8")

    # Curtius and Denisoff reconciled against WP0 bibliography
    assert "curtius2013european" in wp0_bib and "curtius2013european" in codebook
    assert "denisoff2026cambridge" in wp0_bib and "denisoff2026cambridge" in codebook
    assert "remain unverified inherited pointers" not in codebook
    assert "synthetic_practice_cases.json" in codebook

    with (WP2_PROTO / "codebook_change_log.csv").open(newline="", encoding="utf-8") as fh:
        log_rows = list(csv.DictReader(fh))
    assert len(log_rows) >= 31
    assert log_rows[-1]["version"] == "v0.4-draft"
    assert log_rows[-1]["status"] == "draft_for_dev_pilot"
    assert "synthetic_practice_cases.json" in log_rows[-1]["affected_artifacts"]
