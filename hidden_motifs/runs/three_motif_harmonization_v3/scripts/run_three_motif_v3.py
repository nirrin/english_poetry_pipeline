#!/usr/bin/env python3
"""Resumable, evidence-grounded three-motif v3 runner for Ollama generate API."""
from __future__ import annotations

import argparse
import base64
import concurrent.futures
import hashlib
import json
import os
import re
import socket
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[4]
RUN = Path(__file__).resolve().parents[1]
PROTOCOL = RUN / "01_protocol"
MODEL = "qwen2.5:14b"
MODEL_DIGEST = "7cdf5a0187d5c58cc5d369b255592f7841d1c4696d45a8c8a9489440385b22f6"
SEED = 1798
NUM_CTX = 16384
MAX_REPAIR = 1
FAMILY_SUBTYPES = {
    "bells": {"bell_object", "ringing_sound", "bell_setting", "Uncertain"},
    "flowers": {"botanical_flower", "garden_setting", "Uncertain"},
    "birds": {"avian_creature", "avian_vocalization", "flight", "nesting", "plumage", "Uncertain"},
}
ACOUSTIC = {"actual", "imagined_recalled", "explicitly_silenced_absent", "unspecified", "not_applicable", "uncertain"}
_write_lock = threading.Lock()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha(path: Path) -> str:
    return sha(path.read_bytes())


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def load_protocol() -> dict[str, Any]:
    codebook = (PROTOCOL / "common_codebook_v2.md").read_text(encoding="utf-8") + "\n\n" + (PROTOCOL / "codebook_v3_addendum.md").read_text(encoding="utf-8")
    return {
        "system": codebook,
        "codebook_sha256": sha(codebook.encode("utf-8")),
        "stage_a_instructions": (PROTOCOL / "stage_a_prompt.txt").read_text(encoding="utf-8"),
        "stage_b_instructions": (PROTOCOL / "stage_b_prompt.txt").read_text(encoding="utf-8"),
        "stage_a_schema": json.loads((PROTOCOL / "stage_a_schema.json").read_text(encoding="utf-8")),
        "stage_b_schema": json.loads((PROTOCOL / "stage_b_schema.json").read_text(encoding="utf-8")),
    }


def protocol_signature(protocol: dict[str, Any], workers: int = 1) -> dict[str, Any]:
    return {
        "protocol": "three_motif_v3",
        "model": MODEL,
        "expected_model_digest": MODEL_DIGEST,
        "temperature": 0,
        "seed": SEED,
        "num_ctx": NUM_CTX,
        "max_repair_per_scope": MAX_REPAIR,
        "codebook_sha256": protocol["codebook_sha256"],
        "stage_a_prompt_sha256": sha(protocol["stage_a_instructions"].encode()),
        "stage_b_prompt_sha256": sha(protocol["stage_b_instructions"].encode()),
        "stage_a_schema_sha256": sha(canonical_json(protocol["stage_a_schema"])),
        "stage_b_schema_sha256": sha(canonical_json(protocol["stage_b_schema"])),
        "workers": workers,
    }


def model_digest_from_tags(data: dict[str, Any], model: str = MODEL) -> str | None:
    for item in data.get("models", []):
        names = [str(item.get(k, "")) for k in ("name", "model")]
        if any(name == model or name.startswith(model + ":") for name in names):
            return str(item.get("digest", "")).removeprefix("sha256:") or None
    return None


def validate_shape(value: dict[str, Any], schema: dict[str, Any]) -> list[str]:
    return [f"{list(e.absolute_path)}: {e.message}" for e in Draft202012Validator(schema).iter_errors(value)]


def estimate_tokens(text: str) -> int:
    # Conservative English-text estimate; remote server token counters are retained for the audit.
    return max(1, (len(text) + 2) // 3)


def split_oversized_segments(segments: list[dict[str, Any]], max_chars: int = 15000) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for seg in segments:
        txt = seg["segment_text"]
        if len(txt) <= max_chars:
            result.append(dict(seg))
            continue
        start = 0
        child_n = 0
        while start < len(txt):
            stop = min(start + max_chars, len(txt))
            if stop < len(txt):
                boundary = txt.rfind("\n", start + max_chars // 2, stop)
                if boundary > start:
                    stop = boundary + 1
            child = dict(seg)
            child.update({"parent_segment_id": seg["segment_id"], "segment_id": f"{seg['segment_id']}.c{child_n:03d}", "start_char": int(seg["start_char"]) + start, "end_char": int(seg["start_char"]) + stop, "segment_text": txt[start:stop]})
            result.append(child)
            child_n += 1
            if stop == len(txt):
                break
            # Deterministic 120-character overlap; overlapping spans are deduplicated downstream.
            start = max(start + 1, stop - 120)
    return result


def make_windows(segments: list[dict[str, Any]], max_input_tokens: int = 6000, overlap_segments: int = 1) -> list[list[dict[str, Any]]]:
    packed: list[list[dict[str, Any]]] = []
    current: list[dict[str, Any]] = []
    used = 0
    for seg in segments:
        cost = estimate_tokens(seg["segment_text"]) + 12
        if current and used + cost > max_input_tokens:
            packed.append(current)
            carry = current[-overlap_segments:] if overlap_segments else []
            current = list(carry)
            used = sum(estimate_tokens(x["segment_text"]) + 12 for x in current)
        if cost > max_input_tokens:
            # Segments should already have been split; fail closed rather than drop text.
            raise ValueError(f"single segment exceeds window budget: {seg['segment_id']}")
        current.append(seg)
        used += cost
    if current:
        packed.append(current)
    return packed


def verify_candidate(candidate: dict[str, Any], segments: list[dict[str, Any]], poem_text: str) -> dict[str, Any]:
    sid = str(candidate.get("segment_id", ""))
    quote = candidate.get("quote", "")
    found = [s for s in segments if s["segment_id"] == sid]
    base = {"segment_id": sid, "model_quote": quote, "purpose_suggestions": candidate.get("purpose_suggestions", []), "subtypes": candidate.get("subtypes", []), "acoustic_statuses": candidate.get("acoustic_statuses", [])}
    if len(found) != 1 or not isinstance(quote, str) or not quote.strip():
        return {**base, "traceability_status": "invalid_segment_or_empty_quote"}
    seg = found[0]
    text = seg["segment_text"]
    starts: list[int] = []
    pos = 0
    while True:
        at = text.find(quote, pos)
        if at < 0:
            break
        starts.append(at)
        pos = at + 1
    method = "exact_unique"
    span: tuple[int, int] | None = None
    if len(starts) == 1:
        span = (starts[0], starts[0] + len(quote))
    elif len(starts) > 1:
        return {**base, "traceability_status": "exact_ambiguous"}
    else:
        pieces = quote.strip().split()
        if pieces:
            pattern = r"\s+".join(map(re.escape, pieces))
            matches = list(re.finditer(pattern, text))
            if len(matches) == 1:
                span = matches[0].span()
                method = "whitespace_unique"
            elif len(matches) > 1:
                return {**base, "traceability_status": "whitespace_ambiguous"}
        # Slash recovery is permitted only when each slash corresponds to a real source line break.
        if span is None and "/" in quote:
            parts = quote.split("/")
            if len(parts) > 1 and all(x.strip() for x in parts):
                normalized = r"\s*\n\s*".join(r"\s+".join(map(re.escape, x.strip().split())) for x in parts)
                matches = list(re.finditer(normalized, text))
                if len(matches) == 1:
                    span = matches[0].span()
                    method = "linebreak_slash_unique"
    if span is None:
        return {**base, "traceability_status": "unmatched"}
    start, end = int(seg["start_char"]) + span[0], int(seg["start_char"]) + span[1]
    canonical = poem_text[start:end]
    if canonical != text[span[0]:span[1]] or not canonical:
        return {**base, "traceability_status": "canonical_slice_mismatch"}
    if method == "exact_unique" and canonical != quote:
        return {**base, "traceability_status": "exact_quote_mismatch"}
    return {**base, "traceability_status": method, "start_char": start, "end_char": end, "canonical_quote": canonical, "parent_segment_id": seg.get("parent_segment_id", sid)}


def validate_annotation(annotation: dict[str, Any], family: str, registry: dict[str, dict[str, Any]], technical_complete: bool, model_coverage_complete: bool, evidence_selection_complete: bool, window_summaries: list[dict[str, Any]] | None = None) -> list[str]:
    errors: list[str] = []
    presence = annotation["motif_presence"]
    pids = annotation["presence_evidence_ids"]
    valid_ids = set(registry)
    if not set(pids) <= valid_ids:
        errors.append("unknown_presence_evidence_id")
    if presence == "Present":
        if not pids:
            errors.append("positive_without_presence_evidence")
        for field in ("expression", "extent", "significance"):
            if annotation[field] == "Not_applicable":
                errors.append(f"positive_{field}_not_applicable")
        if not annotation["subtypes"]:
            errors.append("positive_without_subtype_or_uncertain")
        if annotation["function_status"] == "Not_assessed":
            errors.append("positive_function_assessment_marked_not_assessed")
    if presence == "Absent":
        if not technical_complete or not model_coverage_complete or not evidence_selection_complete:
            errors.append("global_negative_without_complete_coverage_and_evidence_selection")
        if any(x.get("window_presence") in {"Present", "Uncertain"} for x in (window_summaries or [])):
            errors.append("whole_poem_absent_conflicts_with_local_present_or_uncertain_assessment")
        if pids or annotation["subtypes"] or annotation["symbolic_functions"] or annotation["motif_theme_links"]:
            errors.append("absent_with_focal_claims")
        if annotation["function_status"] != "Not_assessed":
            errors.append("absent_function_must_be_not_assessed")
        for field in ("expression", "extent", "significance"):
            if annotation[field] != "Not_applicable":
                errors.append(f"absent_{field}_must_be_not_applicable")
    if presence == "Uncertain" and (annotation["symbolic_functions"] or annotation["motif_theme_links"]):
        errors.append("uncertain_presence_with_focal_interpretation")
    allowed = FAMILY_SUBTYPES.get(family, set())
    if any(s not in allowed for s in annotation["subtypes"]):
        errors.append("subtype_outside_family_enumeration")
    if family == "flowers" and any(s not in {"not_applicable", "uncertain"} for s in annotation["acoustic_statuses"]):
        errors.append("flower_acoustic_status_not_applicable")
    if any(s not in ACOUSTIC for s in annotation["acoustic_statuses"]):
        errors.append("unknown_acoustic_status")
    for field in ("literary_themes", "symbolic_functions", "motif_theme_links"):
        for i, claim in enumerate(annotation[field]):
            if not set(claim["evidence_ids"]) <= valid_ids:
                errors.append(f"{field}[{i}]:unknown_evidence_id")
            if not claim.get("rationale", "").strip():
                errors.append(f"{field}[{i}]:missing_rationale")
            if field == "symbolic_functions":
                if not claim.get("alternative", "").strip():
                    errors.append(f"{field}[{i}]:missing_alternative")
                if not claim.get("uncertainty", "").strip():
                    errors.append(f"{field}[{i}]:missing_uncertainty")
    theme_ids = {x["theme_id"] for x in annotation["literary_themes"]}
    for i, claim in enumerate(annotation["motif_theme_links"]):
        if claim["theme_id"] not in theme_ids:
            errors.append(f"motif_theme_links[{i}]:unknown_theme_id")
    for i, claim in enumerate(annotation["symbolic_functions"]):
        if not set(claim["evidence_ids"]).intersection(pids):
            errors.append(f"symbolic_functions[{i}]:no_presence_evidence_support")
    has_function = bool(annotation["symbolic_functions"])
    if has_function != (annotation["function_status"] == "Supported_proposal"):
        errors.append("function_status_inconsistent_with_claims")
    if annotation["function_status"] == "None_supported" and annotation["interpretive_coverage"] != "Complete":
        errors.append("none_supported_without_complete_interpretive_assessment")
    return errors


def build_request(stage: str, prompt: str, payload: dict[str, Any], schema: dict[str, Any], num_predict: int, protocol: dict[str, Any], signature: dict[str, Any]) -> dict[str, Any]:
    if stage not in {"stage_a", "stage_b"}:
        raise ValueError(f"unrecognized stage: {stage}")
    body = {
        "model": MODEL,
        "system": protocol["system"],
        "prompt": prompt + "\n\n<POEM_AND_EVIDENCE_DATA>\n" + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n</POEM_AND_EVIDENCE_DATA>",
        "stream": False,
        "format": schema,
        "options": {"temperature": 0, "seed": SEED, "num_ctx": NUM_CTX, "num_predict": num_predict},
        "keep_alive": "30m",
    }
    assert body["system"] == protocol["system"] and protocol["codebook_sha256"] in signature.values()
    return body


def atomic_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def acquire_lock(lock: Path) -> None:
    lock.parent.mkdir(parents=True, exist_ok=True)
    for _ in range(2):
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            os.write(fd, json.dumps({"pid": os.getpid(), "host": socket.gethostname(), "created": time.time()}).encode())
            os.close(fd)
            return
        except FileExistsError:
            try:
                record = json.loads(lock.read_text())
                if record.get("host") == socket.gethostname():
                    os.kill(int(record.get("pid", -1)), 0)
                    raise RuntimeError(f"case is locked by live pid {record.get('pid')}")
            except ProcessLookupError:
                lock.unlink(missing_ok=True)
                continue
            except (ValueError, json.JSONDecodeError, OSError):
                pass
            raise RuntimeError(f"case lock exists and is not safely stale: {lock}")


class OllamaClient:
    def __init__(self, base_url: str, timeout: int, attempts_dir: Path):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.attempts_dir = attempts_dir
        self.counter_lock = threading.Lock()
        self.counter = 0

    def call(self, case_key: str, stage: str, window_id: str, body: dict[str, Any], ordinal: int) -> tuple[dict[str, Any], dict[str, Any]]:
        raw_request = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        req = urllib.request.Request(self.base_url + "/api/generate", data=raw_request, headers={"Content-Type": "application/json"}, method="POST")
        t0 = time.monotonic()
        response_bytes = b""
        status_code = None
        error = None
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                status_code = resp.status
                response_bytes = resp.read()
        except urllib.error.HTTPError as exc:
            status_code = exc.code
            response_bytes = exc.read()
            error = f"http_error:{exc.code}"
        except Exception as exc:  # retain transport failures as attempt artifacts
            error = f"transport_error:{type(exc).__name__}:{exc}"
        elapsed = time.monotonic() - t0
        try:
            parsed = json.loads(response_bytes) if response_bytes else {}
        except Exception:
            parsed = {}
            error = error or "invalid_response_json"
        attempt = {
            "case_key": case_key,
            "stage": stage,
            "window_id": window_id,
            "ordinal": ordinal,
            "request_body_base64": base64.b64encode(raw_request).decode("ascii"),
            "request_sha256": sha(raw_request),
            "response_body_base64": base64.b64encode(response_bytes).decode("ascii"),
            "response_sha256": sha(response_bytes),
            "http_status": status_code,
            "transport_error": error,
            "wall_seconds": round(elapsed, 6),
            "server_total_duration_ns": parsed.get("total_duration"),
            "server_load_duration_ns": parsed.get("load_duration"),
            "server_prompt_eval_duration_ns": parsed.get("prompt_eval_duration"),
            "server_eval_duration_ns": parsed.get("eval_duration"),
            "prompt_eval_count": parsed.get("prompt_eval_count"),
            "eval_count": parsed.get("eval_count"),
            "done_reason": parsed.get("done_reason"),
            "parsed_response": parsed,
        }
        attempt_path = self.attempts_dir / case_key / f"{ordinal:04d}_{stage}_{window_id}.json"
        if attempt_path.exists():
            raise FileExistsError(f"refusing to overwrite raw attempt: {attempt_path}")
        atomic_json(attempt_path, attempt)
        return parsed, attempt

    def verify_model(self) -> dict[str, Any]:
        req = urllib.request.Request(self.base_url + "/api/tags", method="GET")
        with urllib.request.urlopen(req, timeout=min(self.timeout, 30)) as resp:
            data = json.loads(resp.read())
        digest = model_digest_from_tags(data)
        if digest != MODEL_DIGEST:
            raise RuntimeError(f"required model digest unavailable: expected {MODEL_DIGEST}; found {digest or 'no matching tag'}")
        return {"model": MODEL, "digest": digest}


def parse_model_json(parsed: dict[str, Any]) -> dict[str, Any] | None:
    try:
        return json.loads(parsed.get("response", ""))
    except Exception:
        return None


def response_truncated(parsed: dict[str, Any]) -> bool:
    return parsed.get("done_reason") in {"length", "max_tokens"}


def repair_prompt(original_prompt: str, validation_errors: list[str]) -> str:
    return original_prompt + "\n\nOne bounded correction is allowed. Return the complete JSON again, fixing only these validation problems: " + json.dumps(validation_errors, ensure_ascii=False)


def prepare_case(case: dict[str, Any]) -> dict[str, Any]:
    text = case["poem_text"]
    segments = sorted(case["segments"], key=lambda s: (int(s["start_char"]), int(s["end_char"]), s["segment_id"]))
    previous_end = -1
    nonspace_gaps = []
    for seg in segments:
        a, b = int(seg["start_char"]), int(seg["end_char"])
        if a < previous_end or a < 0 or b < a or b > len(text) or text[a:b] != seg["segment_text"]:
            raise ValueError(f"source offset/text mismatch for {case['case_id']}:{seg['segment_id']}")
        if previous_end >= 0 and text[previous_end:a].strip():
            nonspace_gaps.append([previous_end, a])
        previous_end = b
    if segments:
        if text[:int(segments[0]["start_char"])].strip() or text[int(segments[-1]["end_char"]):].strip():
            nonspace_gaps.append([0, len(text)])
    if nonspace_gaps:
        raise ValueError(f"analysis segments omit substantive text in {case['case_id']}: {nonspace_gaps[:5]}")
    expanded = split_oversized_segments(segments)
    return {**case, "segments": expanded, "technical_source_complete": True, "source_gap_policy": "all uncovered intervals are whitespace only"}


def case_input_hash(case: dict[str, Any]) -> str:
    return sha(canonical_json({k: case[k] for k in ("case_id", "family", "poem_text", "segments")}))


def verify_resume_manifest(prior: dict[str, Any], signature: dict[str, Any], input_sha256: str) -> None:
    if prior.get("protocol_signature") != signature or prior.get("input_sha256") != input_sha256:
        raise ValueError("resume refused: protocol signature or input hash differs")


def verify_case_set(records: list[dict[str, Any]], expected_ids: set[str]) -> None:
    actual = {r["case_id"] for r in records}
    missing, extra = expected_ids - actual, actual - expected_ids
    if missing or extra:
        raise ValueError(f"case set mismatch: missing={sorted(missing)[:5]} extra={sorted(extra)[:5]}")


def run_case(case: dict[str, Any], phase: str, client: OllamaClient, protocol: dict[str, Any], signature: dict[str, Any], out_dir: Path, timeout: int) -> dict[str, Any]:
    c = prepare_case(case)
    ckey = sha(c["case_id"].encode())[:20]
    input_hash = case_input_hash(c)
    result_path = out_dir / "cases" / f"{ckey}.json"
    lock = out_dir / "locks" / f"{ckey}.lock"
    if result_path.exists():
        old = json.loads(result_path.read_text())
        if old.get("protocol_signature") == signature and old.get("case_input_sha256") == input_hash:
            return {"case_id": c["case_id"], "status": old["case_status"], "resumed": True}
        raise ValueError(f"completed record has incompatible signature/input: {c['case_id']}")
    acquire_lock(lock)
    started = time.monotonic()
    attempts = []
    attempts_dir = client.attempts_dir / ckey
    ordinal = 1 + (len(list(attempts_dir.glob("*.json"))) if attempts_dir.exists() else 0)
    ledger: list[dict[str, Any]] = []
    window_summaries = []
    stage_a_errors = []
    try:
        segment_lookup = {s["segment_id"]: s for s in c["segments"]}
        windows = make_windows(c["segments"])
        for wi, group in enumerate(windows):
            window_id = f"w{wi:03d}"
            prompt = protocol["stage_a_instructions"]
            payload = {"case_id": c["case_id"], "family": c["family"], "window_id": window_id, "window_scope": [s["segment_id"] for s in group], "segments": group}
            body = build_request("stage_a", prompt, payload, protocol["stage_a_schema"], 1024, protocol, signature)
            parsed, attempt = client.call(ckey, "stage_a", window_id, body, ordinal)
            ordinal += 1
            attempts.append(attempt)
            obj = parse_model_json(parsed)
            errors = ["invalid_json"] if obj is None else validate_shape(obj, protocol["stage_a_schema"])
            if attempt.get("transport_error") or attempt.get("http_status") not in (200, None):
                errors = [attempt.get("transport_error") or f"http_status_{attempt.get('http_status')}"]
            if response_truncated(parsed):
                errors.append("output_truncated")
            if errors:
                if attempt.get("transport_error") or attempt.get("http_status") not in (200, None):
                    obj = None
                    stage_a_errors.extend([f"{window_id}:{x}" for x in errors])
                else:
                    repair_body = build_request("stage_a", repair_prompt(prompt, errors), payload, protocol["stage_a_schema"], 1024, protocol, signature)
                    parsed2, attempt2 = client.call(ckey, "stage_a_repair", window_id, repair_body, ordinal)
                    ordinal += 1
                    attempts.append(attempt2)
                    obj2 = parse_model_json(parsed2)
                    errors2 = ["invalid_json"] if obj2 is None else validate_shape(obj2, protocol["stage_a_schema"])
                    if response_truncated(parsed2):
                        errors2.append("output_truncated")
                    if attempt2.get("transport_error") or attempt2.get("http_status") not in (200, None):
                        errors2 = [attempt2.get("transport_error") or f"http_status_{attempt2.get('http_status')}"]
                    if not errors2:
                        obj = obj2
                    else:
                        obj = None
                        stage_a_errors.extend([f"{window_id}:{x}" for x in errors + errors2])
            if obj is None:
                window_summaries.append({"window_id": window_id, "status": "failed", "scope": payload["window_scope"]})
                continue
            window_summaries.append({"window_id": window_id, "status": "complete", "scope": payload["window_scope"], "window_presence": obj["window_presence"], "coverage_status": obj["coverage_status"], "evidence_selection_incomplete": obj["evidence_selection_incomplete"], "ambiguities": obj["ambiguities"]})
            for ci, candidate in enumerate(obj["evidence_candidates"]):
                verified = verify_candidate(candidate, group, c["poem_text"])
                verified.update({"window_id": window_id, "candidate_index": ci})
                if verified.get("traceability_status") in {"exact_unique", "whitespace_unique", "linebreak_slash_unique"}:
                    eid = "E" + sha(f"{c['case_id']}\0{verified['start_char']}\0{verified['end_char']}\0{verified['canonical_quote']}".encode())[:12].upper()
                    verified["evidence_id"] = eid
                ledger.append(verified)

        # Deduplicate verified spans irrespective of overlapping source windows.
        by_span: dict[tuple[int, int], dict[str, Any]] = {}
        for item in ledger:
            if "evidence_id" not in item:
                continue
            key = (item["start_char"], item["end_char"])
            if key not in by_span:
                by_span[key] = item
            else:
                prior = by_span[key]
                prior["purpose_suggestions"] = sorted(set(prior["purpose_suggestions"]) | set(item["purpose_suggestions"]))
                prior["source_windows"] = sorted(set(prior.get("source_windows", [prior["window_id"]])) | {item["window_id"]})
        registry_records = sorted(by_span.values(), key=lambda x: (x["start_char"], x["end_char"], x["evidence_id"]))
        registry = {x["evidence_id"]: x for x in registry_records}
        technical_complete = len(window_summaries) == len(windows) and all(x["status"] == "complete" for x in window_summaries)
        model_coverage_complete = technical_complete and all(x["coverage_status"] == "Complete" for x in window_summaries)
        evidence_selection_complete = technical_complete and all(not x["evidence_selection_incomplete"] for x in window_summaries)

        # Give B full ordered source text when conservatively estimated to fit; otherwise send verified contexts.
        system_tokens = estimate_tokens(protocol["system"])
        full_text_fits = estimate_tokens(c["poem_text"]) + system_tokens + 1800 < NUM_CTX - 300
        context_segments: list[dict[str, Any]] = []
        if full_text_fits:
            b_context: dict[str, Any] = {"whole_poem_text": c["poem_text"]}
            interpretive_scope = "Complete"
        else:
            selected_ids = {x["segment_id"] for x in registry_records}
            ordered_ids = [s["segment_id"] for s in c["segments"]]
            selected_idx = {ordered_ids.index(sid) for sid in selected_ids if sid in ordered_ids}
            context_idx = sorted({j for i in selected_idx for j in (i - 1, i, i + 1) if 0 <= j < len(c["segments"])})
            context_segments = [c["segments"][i] for i in context_idx]
            b_context = {"ordered_verified_evidence_registry": registry_records, "ordered_local_window_observations": window_summaries, "context_segments_around_verified_candidates": context_segments}
            interpretive_scope = "Partial"
        b_payload = {"case_id": c["case_id"], "family": c["family"], "technical_coverage": "Complete" if technical_complete else "Partial", "model_reported_coverage": "Complete" if model_coverage_complete else "Partial", "evidence_selection_complete": evidence_selection_complete, "interpretive_scope": interpretive_scope, "verified_evidence_registry": registry_records, "window_observations": window_summaries, **b_context}
        prompt = protocol["stage_b_instructions"]
        b_body = build_request("stage_b", prompt, b_payload, protocol["stage_b_schema"], 2400, protocol, signature)
        parsed_b, attempt_b = client.call(ckey, "stage_b", "synthesis", b_body, ordinal)
        ordinal += 1
        attempts.append(attempt_b)
        annotation = parse_model_json(parsed_b)
        schema_errors = ["invalid_json"] if annotation is None else validate_shape(annotation, protocol["stage_b_schema"])
        b_repair_used = False
        if attempt_b.get("transport_error") or attempt_b.get("http_status") not in (200, None):
            schema_errors = [attempt_b.get("transport_error") or f"http_status_{attempt_b.get('http_status')}"]
        if response_truncated(parsed_b):
            schema_errors.append("output_truncated")
        if schema_errors:
            if attempt_b.get("transport_error") or attempt_b.get("http_status") not in (200, None):
                annotation = None
            else:
                b_repair = build_request("stage_b", repair_prompt(prompt, schema_errors), b_payload, protocol["stage_b_schema"], 2400, protocol, signature)
                b_repair_used = True
                parsed_b2, attempt_b2 = client.call(ckey, "stage_b_repair", "synthesis", b_repair, ordinal)
                ordinal += 1
                attempts.append(attempt_b2)
                annotation2 = parse_model_json(parsed_b2)
                schema_errors2 = ["invalid_json"] if annotation2 is None else validate_shape(annotation2, protocol["stage_b_schema"])
                if response_truncated(parsed_b2):
                    schema_errors2.append("output_truncated")
                if attempt_b2.get("transport_error") or attempt_b2.get("http_status") not in (200, None):
                    schema_errors2 = [attempt_b2.get("transport_error") or f"http_status_{attempt_b2.get('http_status')}"]
                if not schema_errors2:
                    annotation = annotation2
                else:
                    annotation = None
                    schema_errors.extend(schema_errors2)
        semantic_errors = [] if annotation is None else validate_annotation(annotation, c["family"], registry, technical_complete, model_coverage_complete, evidence_selection_complete, window_summaries)
        if annotation is not None and semantic_errors and not b_repair_used and not attempt_b.get("transport_error") and attempt_b.get("http_status") in (200, None):
            semantic_repair_prompt = repair_prompt(prompt, semantic_errors)
            b_repair = build_request("stage_b", semantic_repair_prompt, b_payload, protocol["stage_b_schema"], 2400, protocol, signature)
            parsed_b2, attempt_b2 = client.call(ckey, "stage_b_repair", "synthesis", b_repair, ordinal)
            ordinal += 1
            attempts.append(attempt_b2)
            annotation2 = parse_model_json(parsed_b2)
            schema_errors2 = ["invalid_json"] if annotation2 is None else validate_shape(annotation2, protocol["stage_b_schema"])
            if response_truncated(parsed_b2):
                schema_errors2.append("output_truncated")
            if not attempt_b2.get("transport_error") and attempt_b2.get("http_status") in (200, None) and not schema_errors2:
                repaired_semantic_errors = validate_annotation(annotation2, c["family"], registry, technical_complete, model_coverage_complete, evidence_selection_complete, window_summaries)
                if not repaired_semantic_errors:
                    annotation = annotation2
                    semantic_errors = []
                else:
                    semantic_errors = repaired_semantic_errors
            else:
                semantic_errors.extend(schema_errors2 or [attempt_b2.get("transport_error") or f"http_status_{attempt_b2.get('http_status')}"])
        status = "quarantined" if annotation is None or semantic_errors else ("valid" if technical_complete else "valid_partial_coverage")
        disposition_rows = []
        for field in ("literary_themes", "symbolic_functions", "motif_theme_links"):
            claims = annotation.get(field, []) if annotation else []
            for i, claim in enumerate(claims):
                reasons = []
                ids = set(claim.get("evidence_ids", []))
                if not ids <= set(registry):
                    reasons.append("unknown_evidence_id")
                if field == "symbolic_functions" and not ids.intersection(annotation.get("presence_evidence_ids", [])):
                    reasons.append("no_presence_evidence_support")
                if semantic_errors:
                    reasons.extend("case_level:" + e for e in semantic_errors)
                disposition_rows.append({"claim_type": field, "claim_index": i, "label": claim.get("label", claim.get("theme_id", "")), "evidence_ids": sorted(ids), "disposition": ("not_admitted_case_quarantined" if semantic_errors else ("admit" if not reasons else "reject")), "reasons": reasons})
        record = {
            "case_id": c["case_id"], "family": c["family"], "phase": phase,
            "protocol_signature": signature, "case_input_sha256": input_hash,
            "case_status": status, "technical_coverage_complete": technical_complete,
            "model_reported_coverage_complete": model_coverage_complete,
            "evidence_selection_complete": evidence_selection_complete,
            "window_count": len(windows), "window_observations": window_summaries,
            "stage_a_errors": stage_a_errors,
            "evidence_registry": registry_records, "evidence_ledger": ledger,
            "annotation_raw": annotation, "annotation_admitted": annotation if status in {"valid", "valid_partial_coverage"} else None, "schema_errors": schema_errors,
            "semantic_validation_errors": semantic_errors,
            "claim_dispositions": disposition_rows,
            "attempt_count": len(list(attempts_dir.glob("*.json"))), "wall_seconds": round(time.monotonic() - started, 4),
            "model_proposals_not_human_labels": True,
            "completed_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        atomic_json(result_path, record)
        with _write_lock:
            print(json.dumps({"case_id": c["case_id"], "phase": phase, "family": c["family"], "status": status, "windows": len(windows), "attempts": len(attempts), "seconds": record["wall_seconds"]}), flush=True)
        return {"case_id": c["case_id"], "status": status, "resumed": False}
    finally:
        lock.unlink(missing_ok=True)


def load_cases(path: Path) -> list[dict[str, Any]]:
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    ids = [x["case_id"] for x in cases]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate case IDs in input list")
    return cases


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=["smoke", "common", "bridge"], required=True)
    parser.add_argument("--base-url", default=os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434"))
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--manifest", type=Path, default=None)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--case-list", type=Path, default=None)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()
    if args.workers < 1 or args.workers > 4:
        parser.error("--workers must be 1..4 and should be set from the remote GPU benchmark")
    defaults = {"smoke": RUN / "02_benchmark/smoke_cases.jsonl", "common": RUN / "03_common/inputs/cases.jsonl", "bridge": RUN / "04_bridge/inputs/cases.jsonl"}
    input_path = args.case_list or defaults[args.phase]
    out_dir = args.out or RUN / {"smoke": "02_benchmark/smoke_output", "common": "03_common/output", "bridge": "04_bridge/output"}[args.phase]
    manifest_path = args.manifest or (out_dir / "run_manifest.json")
    protocol = load_protocol()
    signature = protocol_signature(protocol, args.workers)
    cases = load_cases(input_path)
    if args.dry_run:
        for c in cases:
            prepared = prepare_case(c)
            windows = make_windows(prepared["segments"])
            print(json.dumps({"case_id": c["case_id"], "family": c["family"], "text_chars": len(c["poem_text"]), "segments": len(c["segments"]), "windows": len(windows), "input_sha256": case_input_hash(prepared)}))
        return 0
    out_dir.mkdir(parents=True, exist_ok=True)
    client = OllamaClient(args.base_url, args.timeout, out_dir / "attempts")
    expected_input_hash = file_sha(input_path)
    run_state_exists = (out_dir / "cases").exists() or (out_dir / "attempts").exists()
    if run_state_exists and not args.resume:
        parser.error("output already contains run state; pass --resume to continue it")
    if manifest_path.exists():
        prior = json.loads(manifest_path.read_text())
        if args.resume:
            try:
                verify_resume_manifest(prior, signature, expected_input_hash)
            except ValueError as exc:
                parser.error(str(exc))
    elif args.resume:
        parser.error("--resume requested but no matching run manifest exists")
    observed_model = client.verify_model()
    atomic_json(manifest_path, {"phase": args.phase, "model": MODEL, "expected_model_digest": MODEL_DIGEST, "observed_model": observed_model, "base_url": args.base_url, "workers": args.workers, "num_ctx": NUM_CTX, "seed": SEED, "protocol_signature": signature, "input_path": str(input_path), "input_sha256": expected_input_hash, "output_directory": str(out_dir), "private_keys_transferred": False, "model_proposals_not_human_labels": True})
    results = []
    if args.workers == 1:
        for case in cases:
            results.append(run_case(case, args.phase, client, protocol, signature, out_dir, args.timeout))
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(run_case, case, args.phase, client, protocol, signature, out_dir, args.timeout) for case in cases]
            for future in concurrent.futures.as_completed(futures):
                results.append(future.result())
    complete_records = [json.loads(p.read_text()) for p in sorted((out_dir / "cases").glob("*.json"))]
    try:
        verify_case_set(complete_records, {c["case_id"] for c in cases})
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    counts: dict[str, int] = {}
    for rec in complete_records:
        counts[rec["case_status"]] = counts.get(rec["case_status"], 0) + 1
    summary = {"phase": args.phase, "attempted": len(complete_records), "status_counts": counts, "expected_cases": len(cases), "protocol_signature": signature, "outputs_are_model_proposals_not_human_labels": True}
    atomic_json(out_dir / "run_summary.json", summary)
    return 0 if len(complete_records) == len(cases) else 2


if __name__ == "__main__":
    sys.exit(main())
