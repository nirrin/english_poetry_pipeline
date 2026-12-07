from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


RUNNER = Path(__file__).with_name("run_three_motif_v3.py")
spec = importlib.util.spec_from_file_location("run_three_motif_v3", RUNNER)
v3 = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(v3)


def annotation_present(evidence_id: str) -> dict:
    return {
        "motif_presence": "Present", "presence_evidence_ids": [evidence_id], "occurrence_count": 1,
        "subtypes": ["bell_object"], "acoustic_statuses": ["actual"], "expression": "Literal",
        "extent": "Localized", "significance": "Incidental", "literary_themes": [],
        "symbolic_functions": [], "motif_theme_links": [], "function_status": "None_supported",
        "interpretive_coverage": "Complete", "ambiguities": [], "confidence": "Medium",
    }


def annotation_absent() -> dict:
    return {
        "motif_presence": "Absent", "presence_evidence_ids": [], "occurrence_count": 0,
        "subtypes": [], "acoustic_statuses": ["not_applicable"], "expression": "Not_applicable",
        "extent": "Not_applicable", "significance": "Not_applicable", "literary_themes": [],
        "symbolic_functions": [], "motif_theme_links": [], "function_status": "Not_assessed",
        "interpretive_coverage": "Complete", "ambiguities": [], "confidence": "High",
    }


class FakeClient:
    def __init__(self, attempts_dir: Path, case: dict):
        self.attempts_dir = attempts_dir
        self.case = case
        self.calls = []

    def call(self, case_key, stage, window_id, body, ordinal):
        self.calls.append((stage, window_id, body))
        if stage == "stage_a":
            response = {"window_presence": "Present", "evidence_candidates": [{"segment_id": "s0", "quote": "A bell rang", "purpose_suggestions": ["presence"], "subtypes": ["bell_object"], "acoustic_statuses": ["actual"]}], "ambiguities": [], "coverage_status": "Complete", "evidence_selection_incomplete": False}
        elif stage == "stage_b":
            eid = "E" + hashlib.sha256(f"{self.case['case_id']}\0{3}\0{14}\0A bell rang".encode()).hexdigest()[:12].upper()
            response = annotation_present(eid)
        else:
            raise AssertionError(stage)
        raw = json.dumps({"response": json.dumps(response), "done_reason": "stop"})
        attempt = {"case_key": case_key, "stage": stage, "window_id": window_id, "ordinal": ordinal, "request_body_base64": base64.b64encode(json.dumps(body).encode()).decode(), "transport_error": None, "http_status": 200, "parsed_response": json.loads(raw)}
        p = self.attempts_dir / case_key / f"{ordinal:04d}_{stage}_{window_id}.json"
        v3.atomic_json(p, attempt)
        return json.loads(raw), attempt


class V3RunnerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol = v3.load_protocol()
        cls.signature = v3.protocol_signature(cls.protocol)

    def test_both_schemas_are_valid_draft_2020_12(self):
        v3.Draft202012Validator.check_schema(self.protocol["stage_a_schema"])
        v3.Draft202012Validator.check_schema(self.protocol["stage_b_schema"])

    def test_model_digest_is_matched_to_exact_tag_not_its_prefix(self):
        digest = "a" * 64
        self.assertEqual(v3.model_digest_from_tags({"models": [{"name": "qwen2.5:14b", "digest": digest}]}), digest)
        self.assertIsNone(v3.model_digest_from_tags({"models": [{"name": "qwen2.5:7b", "digest": digest}]}))

    def test_every_stage_request_injects_complete_codebook(self):
        for stage, key in [("stage_a", "stage_a_schema"), ("stage_b", "stage_b_schema")]:
            body = v3.build_request(stage, "instructions", {"case_id": "x"}, self.protocol[key], 100, self.protocol, self.signature)
            self.assertEqual(body["system"], self.protocol["system"])
            self.assertIn("## 9. Coverage", body["system"])
            self.assertIn("<POEM_AND_EVIDENCE_DATA>", body["prompt"])

    def test_repair_request_retains_the_original_evidence_scope(self):
        payload = {"case_id": "x", "window_id": "w0", "segments": [{"segment_id": "s0", "segment_text": "a bell"}]}
        prompt = v3.repair_prompt("Stage A", ["invalid_json"])
        body = v3.build_request("stage_a", prompt, payload, self.protocol["stage_a_schema"], 100, self.protocol, self.signature)
        self.assertIn('"window_id":"w0"', body["prompt"])
        self.assertEqual(body["system"], self.protocol["system"])

    def test_output_length_termination_is_detected_for_initial_and_repair(self):
        self.assertTrue(v3.response_truncated({"done_reason": "length"}))
        self.assertTrue(v3.response_truncated({"done_reason": "max_tokens"}))
        self.assertFalse(v3.response_truncated({"done_reason": "stop"}))

    def test_exact_quote_and_canonical_offsets(self):
        poem = "xx A bell rang yy"
        seg = {"segment_id": "s0", "start_char": 0, "end_char": len(poem), "segment_text": poem}
        got = v3.verify_candidate({"segment_id": "s0", "quote": "A bell rang"}, [seg], poem)
        self.assertEqual(got["traceability_status"], "exact_unique")
        self.assertEqual(poem[got["start_char"]:got["end_char"]], "A bell rang")

    def test_unique_whitespace_match_preserves_source(self):
        poem = "A bell\n rang"
        seg = {"segment_id": "s0", "start_char": 0, "end_char": len(poem), "segment_text": poem}
        got = v3.verify_candidate({"segment_id": "s0", "quote": "A bell rang"}, [seg], poem)
        self.assertEqual(got["traceability_status"], "whitespace_unique")
        self.assertEqual(got["canonical_quote"], poem[got["start_char"]:got["end_char"]])

    def test_spaced_slash_maps_only_to_actual_linebreak(self):
        poem = "A bell\nrang"
        seg = {"segment_id": "s0", "start_char": 0, "end_char": len(poem), "segment_text": poem}
        got = v3.verify_candidate({"segment_id": "s0", "quote": "A bell / rang"}, [seg], poem)
        self.assertEqual(got["traceability_status"], "linebreak_slash_unique")
        same_line = "A bell rang"
        bad = v3.verify_candidate({"segment_id": "s0", "quote": "A bell / rang"}, [{**seg, "segment_text": same_line, "end_char": len(same_line)}], same_line)
        self.assertEqual(bad["traceability_status"], "unmatched")

    def test_capitalization_is_not_repaired_and_repeated_quote_is_ambiguous(self):
        poem = "A bell rang. A bell rang."
        seg = {"segment_id": "s0", "start_char": 0, "end_char": len(poem), "segment_text": poem}
        repeated = v3.verify_candidate({"segment_id": "s0", "quote": "A bell rang"}, [seg], poem)
        self.assertEqual(repeated["traceability_status"], "exact_ambiguous")
        changed = v3.verify_candidate({"segment_id": "s0", "quote": "a bell rang"}, [seg], poem)
        self.assertEqual(changed["traceability_status"], "unmatched")

    def test_invalid_segment_is_rejected(self):
        seg = {"segment_id": "s0", "start_char": 0, "end_char": 4, "segment_text": "text"}
        got = v3.verify_candidate({"segment_id": "missing", "quote": "text"}, [seg], "text")
        self.assertEqual(got["traceability_status"], "invalid_segment_or_empty_quote")

    def test_long_segment_split_preserves_exact_source_offsets(self):
        text = ("line of text\n" * 2500)
        source = {"segment_id": "long", "start_char": 41, "end_char": 41 + len(text), "segment_text": text}
        children = v3.split_oversized_segments([source], max_chars=2000)
        self.assertGreater(len(children), 1)
        for child in children:
            a, b = child["start_char"] - 41, child["end_char"] - 41
            self.assertEqual(text[a:b], child["segment_text"])

    def test_segment_gaps_with_substantive_text_fail_closed(self):
        case = {"case_id": "g", "family": "bells", "poem_text": "red blue", "segments": [{"segment_id": "s", "start_char": 0, "end_char": 3, "segment_text": "red"}]}
        with self.assertRaises(ValueError):
            v3.prepare_case(case)

    def test_positive_case_can_use_same_id_for_presence_and_function(self):
        ann = annotation_present("E1")
        ann["literary_themes"] = [{"theme_id": "T1", "label": "memory", "evidence_ids": ["E1"], "rationale": "The ring recalls a past event."}]
        ann["symbolic_functions"] = [{"label": "memory cue", "evidence_ids": ["E1"], "rationale": "The sound recalls an earlier event.", "alternative": "It may be merely temporal marking.", "uncertainty": "Context is brief."}]
        ann["motif_theme_links"] = [{"theme_id": "T1", "relationship": "Direct", "evidence_ids": ["E1"], "rationale": "The sound directly frames the recollection."}]
        ann["function_status"] = "Supported_proposal"
        registry = {"E1": {"canonical_quote": "A bell rang"}}
        self.assertEqual(v3.validate_annotation(ann, "bells", registry, True, True, True), [])

    def test_unknown_ids_wrong_theme_and_missing_rationale_fail(self):
        ann = annotation_present("E404")
        ann["literary_themes"] = [{"theme_id": "T1", "label": "memory", "evidence_ids": ["E1"], "rationale": ""}]
        ann["motif_theme_links"] = [{"theme_id": "T9", "relationship": "Direct", "evidence_ids": ["E1"], "rationale": "A reason."}]
        errors = v3.validate_annotation(ann, "bells", {"E1": {}}, True, True, True)
        self.assertTrue(any("unknown_presence_evidence_id" == x for x in errors))
        self.assertTrue(any("unknown_theme_id" in x for x in errors))
        self.assertTrue(any("literary_themes[0]:missing_rationale" in x for x in errors))

    def test_positive_na_absent_with_claims_and_uncertain_function_fail(self):
        positive = annotation_present("E1"); positive["expression"] = "Not_applicable"
        self.assertTrue(any("positive_expression_not_applicable" in e for e in v3.validate_annotation(positive, "bells", {"E1": {}}, True, True, True)))
        absent = annotation_absent(); absent["symbolic_functions"] = [{"label": "x", "evidence_ids": ["E1"], "rationale": "r", "alternative": "a", "uncertainty": "u"}]
        self.assertTrue(any("absent_with_focal_claims" in e for e in v3.validate_annotation(absent, "bells", {"E1": {}}, True, True, True)))
        uncertain = annotation_present("E1"); uncertain["motif_presence"] = "Uncertain"; uncertain["symbolic_functions"] = [{"label": "x", "evidence_ids": ["E1"], "rationale": "r", "alternative": "a", "uncertainty": "u"}]; uncertain["function_status"] = "Supported_proposal"
        self.assertTrue(any("uncertain_presence_with_focal_interpretation" in e for e in v3.validate_annotation(uncertain, "bells", {"E1": {}}, True, True, True)))

    def test_partial_coverage_allows_local_positive_but_not_global_negative(self):
        positive = annotation_present("E1")
        self.assertEqual(v3.validate_annotation(positive, "bells", {"E1": {}}, False, False, False), [])
        absent = annotation_absent()
        errors = v3.validate_annotation(absent, "bells", {}, False, False, False)
        self.assertTrue(any("global_negative_without_complete_coverage" in e for e in errors))

    def test_absent_conflicts_with_local_present_and_family_enum_is_enforced(self):
        absent = annotation_absent()
        summaries = [{"window_presence": "Present"}]
        errors = v3.validate_annotation(absent, "bells", {}, True, True, True, summaries)
        self.assertTrue(any("conflicts_with_local_present" in e for e in errors))
        positive = annotation_present("E1"); positive["subtypes"] = ["plumage"]
        self.assertTrue(any("subtype_outside_family" in e for e in v3.validate_annotation(positive, "bells", {"E1": {}}, True, True, True)))

    def test_resume_signature_and_missing_case_checks(self):
        v3.verify_resume_manifest({"protocol_signature": self.signature, "input_sha256": "abc"}, self.signature, "abc")
        with self.assertRaises(ValueError):
            v3.verify_resume_manifest({"protocol_signature": self.signature, "input_sha256": "abc"}, {**self.signature, "workers": 2}, "abc")
        with self.assertRaises(ValueError):
            v3.verify_case_set([{"case_id": "one"}], {"one", "two"})

    def test_atomic_checkpoint_and_duplicate_lock(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); target = root / "record.json"
            v3.atomic_json(target, {"ok": True})
            self.assertEqual(json.loads(target.read_text()), {"ok": True})
            self.assertEqual(list(root.glob("*.tmp")), [])
            lock = root / "one.lock"
            v3.acquire_lock(lock)
            with self.assertRaises(RuntimeError):
                v3.acquire_lock(lock)
            lock.unlink()

    def test_end_to_end_offline_case_writes_immutable_attempts_and_registry(self):
        protocol = self.protocol
        signature = self.signature
        case = {"case_id": "offline-one", "family": "bells", "poem_text": "xx A bell rang yy", "segments": [{"segment_id": "s0", "start_char": 0, "end_char": 17, "segment_text": "xx A bell rang yy"}]}
        with tempfile.TemporaryDirectory() as td:
            out = Path(td); client = FakeClient(out / "attempts", case)
            result = v3.run_case(case, "smoke", client, protocol, signature, out, 3)
            self.assertEqual(result["status"], "valid")
            record = json.loads(next((out / "cases").glob("*.json")).read_text())
            self.assertEqual(record["case_status"], "valid")
            self.assertEqual(record["evidence_registry"][0]["canonical_quote"], "A bell rang")
            self.assertEqual(len(list((out / "attempts").rglob("*.json"))), 2)
            self.assertTrue(all(body["system"] == protocol["system"] for _, _, body in client.calls))
            resumed = v3.run_case(case, "smoke", client, protocol, signature, out, 3)
            self.assertTrue(resumed["resumed"])
            self.assertEqual(len(client.calls), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
