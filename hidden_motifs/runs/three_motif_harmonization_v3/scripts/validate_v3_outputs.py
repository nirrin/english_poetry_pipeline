#!/usr/bin/env python3
"""Independently audit a completed v3 batch and its actual wire payloads."""
from __future__ import annotations

import argparse
import base64
import collections
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_three_motif_v3 import MODEL, MODEL_DIGEST, case_input_hash, load_protocol, prepare_case, protocol_signature


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--run", type=Path, required=True)
    p.add_argument("--sample-key", type=Path, required=True, help="Local only; never copy to inference host/package.")
    p.add_argument("--manifest", type=Path, required=True)
    args = p.parse_args()
    protocol = load_protocol()
    cases = {x["case_id"]: x for x in read_jsonl(args.input)}
    lock = {x["case_id"]: x for x in __import__("csv").DictReader(args.sample_key.open(encoding="utf-8"))}
    records = [json.loads(x.read_text(encoding="utf-8")) for x in sorted((args.run / "cases").glob("*.json"))]
    summary = json.loads((args.run / "run_summary.json").read_text(encoding="utf-8"))
    run_manifest = json.loads((args.run / "run_manifest.json").read_text(encoding="utf-8"))
    freeze = json.loads(args.manifest.read_text(encoding="utf-8"))
    sig = summary["protocol_signature"]
    errors: list[str] = []
    if len(cases) != 120 or len(records) != 120 or set(cases) != {r["case_id"] for r in records}:
        errors.append("case_set_not_exact_120")
    if set(cases) != set(lock):
        errors.append("case_set_differs_from_locked_local_key")
    if collections.Counter(x["family"] for x in lock.values()) != {"bells": 40, "flowers": 40, "birds": 40}:
        errors.append("locked_family_counts_mismatch")
    if sig != run_manifest.get("protocol_signature") or sig != freeze.get("protocol_signature"):
        errors.append("protocol_signature_mismatch_across_manifests")
    if sig.get("expected_model_digest") != MODEL_DIGEST or sig.get("model") != MODEL:
        errors.append("model_digest_or_tag_mismatch")
    if sig.get("stage_b_prompt_sha256") != sha((Path(__file__).resolve().parents[1] / "01_protocol/stage_b_prompt.txt").read_bytes()):
        errors.append("stage_b_prompt_hash_not_local_frozen_file")
    if sig.get("workers") != 1:
        errors.append("common_run_worker_count_not_one")
    actual_statuses = collections.Counter(r["case_status"] for r in records)
    if actual_statuses != collections.Counter(summary["status_counts"]):
        errors.append("run_summary_status_counts_mismatch")
    traceable = 0
    attempt_count = 0
    wire_count = 0
    for rec in records:
        cid = rec["case_id"]
        prepared = prepare_case(cases[cid])
        if rec["case_input_sha256"] != case_input_hash(prepared):
            errors.append(f"case_input_hash_mismatch:{cid}")
        evidence_ids = {x["evidence_id"] for x in rec.get("evidence_registry", [])}
        if len(evidence_ids) != len(rec.get("evidence_registry", [])):
            errors.append(f"duplicate_evidence_id:{cid}")
        text = cases[cid]["poem_text"]
        for ev in rec.get("evidence_ledger", []):
            if ev.get("traceability_status") in {"exact_unique", "whitespace_unique", "slash_newline_unique"}:
                traceable += 1
                a, b = ev.get("start_char"), ev.get("end_char")
                if not isinstance(a, int) or not isinstance(b, int) or text[a:b] != ev.get("canonical_quote") or not text[a:b]:
                    errors.append(f"canonical_offset_mismatch:{cid}:{ev.get('evidence_id')}")
        ann = rec.get("annotation_admitted")
        if rec["case_status"] == "quarantined" and ann is not None:
            errors.append(f"quarantine_has_admitted_annotation:{cid}")
        if ann:
            pids = set(ann.get("presence_evidence_ids", []))
            if not pids <= evidence_ids:
                errors.append(f"admitted_presence_unknown_ids:{cid}")
            for field in ("literary_themes", "symbolic_functions", "motif_theme_links"):
                for claim in ann.get(field, []):
                    if not set(claim.get("evidence_ids", [])) <= evidence_ids:
                        errors.append(f"admitted_claim_unknown_ids:{cid}:{field}")
            if ann.get("motif_presence") == "Absent" and (not rec["technical_coverage_complete"] or not rec["model_reported_coverage_complete"] or not rec["evidence_selection_complete"]):
                errors.append(f"global_absent_with_incomplete_coverage:{cid}")
        key = sha(cid.encode())[:20]
        paths = sorted(((args.run / "attempts" / key).glob("*.json")))
        if len(paths) != rec["attempt_count"]:
            errors.append(f"attempt_count_mismatch:{cid}")
        attempt_count += len(paths)
        for ap in paths:
            attempt = json.loads(ap.read_text(encoding="utf-8"))
            try:
                req_bytes = base64.b64decode(attempt["request_body_base64"], validate=True)
                resp_bytes = base64.b64decode(attempt["response_body_base64"], validate=True)
                req = json.loads(req_bytes)
            except Exception:
                errors.append(f"invalid_wire_payload:{cid}:{ap.name}")
                continue
            if sha(req_bytes) != attempt["request_sha256"] or sha(resp_bytes) != attempt["response_sha256"]:
                errors.append(f"wire_hash_mismatch:{cid}:{ap.name}")
            if req.get("model") != MODEL or req.get("options", {}).get("temperature") != 0 or req.get("options", {}).get("seed") != sig.get("seed"):
                errors.append(f"wire_settings_mismatch:{cid}:{ap.name}")
            if req.get("system") != protocol["system"]:
                errors.append(f"wire_codebook_mismatch:{cid}:{ap.name}")
            stage = attempt.get("stage", "")
            expected_prompt = protocol["stage_a_instructions"] if stage.startswith("stage_a") else protocol["stage_b_instructions"]
            if not req.get("prompt", "").startswith(expected_prompt):
                errors.append(f"wire_prompt_mismatch:{cid}:{ap.name}")
            wire_count += 1
    result = {
        "status": "PASS" if not errors else "FAIL",
        "case_count": len(records),
        "case_statuses": dict(actual_statuses),
        "traceable_evidence_rows": traceable,
        "raw_attempts": attempt_count,
        "verified_wire_payloads": wire_count,
        "protocol_stage_b_prompt_sha256": sig.get("stage_b_prompt_sha256"),
        "workers": sig.get("workers"),
        "errors": errors,
    }
    out = args.run / "final_validation.json"
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if not errors else 2


if __name__ == "__main__":
    raise SystemExit(main())
