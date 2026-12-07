#!/usr/bin/env python3
"""Build local, deterministic case-level tables from a completed v3 run."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_three_motif_v3 import case_input_hash, prepare_case


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def compact(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--run", type=Path, required=True)
    p.add_argument("--sample-key", type=Path, required=True, help="Local-only join; never transfer this file.")
    args = p.parse_args()
    inputs = {x["case_id"]: x for x in load_jsonl(args.input)}
    join = {x["case_id"]: x for x in csv.DictReader(args.sample_key.open(encoding="utf-8"))}
    case_files = sorted((args.run / "cases").glob("*.json"))
    records = [json.loads(x.read_text(encoding="utf-8")) for x in case_files]
    record_map = {x["case_id"]: x for x in records}
    if len(record_map) != len(records) or set(record_map) != set(inputs):
        print(f"case set mismatch: input={len(inputs)} outputs={len(record_map)}", file=sys.stderr)
        return 2
    for case_id, rec in record_map.items():
        expected = case_input_hash(prepare_case(inputs[case_id]))
        if rec["case_input_sha256"] != expected:
            print(f"input hash mismatch: {case_id}", file=sys.stderr)
            return 2
        for evidence in rec.get("evidence_ledger", []):
            a, b = evidence.get("start_char"), evidence.get("end_char")
            if evidence.get("traceability_status") in {"exact_unique", "whitespace_unique", "slash_newline_unique"}:
                quote = inputs[case_id]["poem_text"][a:b]
                if quote != evidence.get("canonical_quote") or not quote:
                    print(f"canonical offset mismatch: {case_id}/{evidence.get('evidence_id')}", file=sys.stderr)
                    return 2
    out = args.run
    disposition_rows = []
    stage_rows, registry_rows, claim_rows, coverage_rows, timing_rows = [], [], [], [], []
    raw_annotations, admitted_annotations = [], []
    for rec in records:
        cid = rec["case_id"]
        sk = join.get(cid, {})
        ann = rec.get("annotation_admitted")
        disposition_rows.append({
            "case_id": cid, "family": rec["family"], "period": sk.get("period", ""), "stratum": sk.get("stratum", ""),
            "case_input_sha256": rec["case_input_sha256"], "case_status": rec["case_status"],
            "motif_presence": ann.get("motif_presence", "") if ann else "", "window_count": rec["window_count"],
            "technical_coverage_complete": rec["technical_coverage_complete"], "model_reported_coverage_complete": rec["model_reported_coverage_complete"],
            "evidence_selection_complete": rec["evidence_selection_complete"], "schema_errors": compact(rec["schema_errors"]),
            "semantic_validation_errors": compact(rec["semantic_validation_errors"]), "attempt_count": rec["attempt_count"],
        })
        raw_annotations.append({"case_id": cid, "family": rec["family"], "case_status": rec["case_status"], "annotation_raw": rec.get("annotation_raw")})
        admitted_annotations.append({"case_id": cid, "family": rec["family"], "case_status": rec["case_status"], "annotation_admitted": ann})
        coverage_rows.append({"case_id": cid, "family": rec["family"], "period": sk.get("period", ""), "stratum": sk.get("stratum", ""),
            "technical_coverage_complete": rec["technical_coverage_complete"], "model_reported_coverage_complete": rec["model_reported_coverage_complete"],
            "evidence_selection_complete": rec["evidence_selection_complete"], "interpretive_scope": ann.get("interpretive_scope", "") if ann else "",
            "window_observations": compact(rec["window_observations"]), "stage_a_errors": compact(rec["stage_a_errors"])})
        for row in rec["window_observations"]:
            stage_rows.append({"case_id": cid, **row})
        for row in rec["evidence_registry"]:
            registry_rows.append({"case_id": cid, **row})
        for row in rec["claim_dispositions"]:
            claim_rows.append({"case_id": cid, **row})
        attempt_dir = args.run / "attempts" / __import__("hashlib").sha256(cid.encode()).hexdigest()[:20]
        for attempt_path in sorted(attempt_dir.glob("*.json")):
            a = json.loads(attempt_path.read_text(encoding="utf-8"))
            timing_rows.append({"case_id": cid, "family": rec["family"], "period": sk.get("period", ""), "stratum": sk.get("stratum", ""),
                "stage": a.get("stage"), "window_id": a.get("window_id"), "attempt": a.get("ordinal"), "wall_seconds": a.get("wall_seconds"),
                "server_total_duration_ns": a.get("server_total_duration_ns"), "server_load_duration_ns": a.get("server_load_duration_ns"),
                "server_prompt_eval_duration_ns": a.get("server_prompt_eval_duration_ns"), "server_eval_duration_ns": a.get("server_eval_duration_ns"),
                "prompt_eval_count": a.get("prompt_eval_count"), "eval_count": a.get("eval_count"), "done_reason": a.get("done_reason"),
                "http_status": a.get("http_status"), "transport_error": a.get("transport_error")})
    write_csv(out / "case_dispositions.csv", disposition_rows, list(disposition_rows[0]))
    (out / "stage_a_windows.jsonl").write_text("".join(compact(x) + "\n" for x in stage_rows), encoding="utf-8")
    (out / "evidence_registry.jsonl").write_text("".join(compact(x) + "\n" for x in registry_rows), encoding="utf-8")
    write_csv(out / "claim_dispositions.csv", claim_rows, list(claim_rows[0]) if claim_rows else ["case_id"])
    write_csv(out / "coverage_ledger.csv", coverage_rows, list(coverage_rows[0]))
    write_csv(out / "run_timing.csv", timing_rows, list(timing_rows[0]) if timing_rows else ["case_id"])
    for name, rows in [("annotations_raw.jsonl", raw_annotations), ("annotations_admitted.jsonl", admitted_annotations)]:
        (out / name).write_text("".join(compact(x) + "\n" for x in rows), encoding="utf-8")
    grouped: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in disposition_rows:
        grouped[(row["family"], row["period"], row["stratum"])].append(row)
    summary = []
    for (family, period, stratum), group in sorted(grouped.items()):
        counts = Counter(x["case_status"] for x in group)
        presents = Counter(x["motif_presence"] for x in group)
        summary.append({"family": family, "period": period, "stratum": stratum, "selected": len(group),
            "valid": counts.get("valid", 0), "valid_partial_coverage": counts.get("valid_partial_coverage", 0), "quarantined": counts.get("quarantined", 0),
            "present": presents.get("Present", 0), "absent": presents.get("Absent", 0), "uncertain": presents.get("Uncertain", 0), "missing": len(group)-sum(presents.values())})
    write_csv(out / "family_stratum_summary.csv", summary, list(summary[0]) if summary else ["family"])
    family_period: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in disposition_rows:
        family_period[(row["family"], row["period"])].append(row)
    def summary_row(family: str, period: str, group: list[dict[str, Any]]) -> dict[str, Any]:
        counts = Counter(x["case_status"] for x in group)
        pres = Counter(x["motif_presence"] for x in group)
        anns = [record_map[x["case_id"]].get("annotation_admitted") for x in group]
        function_cases = sum(bool(a and a.get("symbolic_functions")) for a in anns)
        function_proposals = sum(len(a.get("symbolic_functions", [])) for a in anns if a)
        function_status = Counter(a.get("function_status") for a in anns if a)
        return {"family": family, "period": period, "selected": len(group), "valid": counts.get("valid", 0),
            "valid_partial_coverage": counts.get("valid_partial_coverage", 0), "quarantined": counts.get("quarantined", 0),
            "present": pres.get("Present", 0), "absent": pres.get("Absent", 0), "uncertain": pres.get("Uncertain", 0),
            "missing_or_quarantined": len(group)-sum(pres.values()),
            "technical_complete": sum(x["technical_coverage_complete"] is True for x in group),
            "model_coverage_complete": sum(x["model_reported_coverage_complete"] is True for x in group),
            "cases_with_function_proposal": function_cases, "function_proposals": function_proposals,
            "function_status_supported_proposal": function_status.get("Supported_proposal", 0),
            "function_status_none_supported": function_status.get("None_supported", 0),
            "function_status_uncertain": function_status.get("Uncertain", 0),
            "function_status_not_assessed": function_status.get("Not_assessed", 0)}
    fp_rows = [summary_row(family, period, group) for (family, period), group in sorted(family_period.items())]
    write_csv(out / "family_period_summary.csv", fp_rows, list(fp_rows[0]) if fp_rows else ["family"])
    family_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in disposition_rows:
        family_groups[row["family"]].append(row)
    f_rows = [summary_row(family, "ALL", group) for family, group in sorted(family_groups.items())]
    write_csv(out / "family_summary.csv", f_rows, list(f_rows[0]) if f_rows else ["family"])
    output_files = sorted(x for x in out.iterdir() if x.is_file() and x.name != "output_checksums.sha256")
    (out / "output_checksums.sha256").write_text("".join(f"{sha(x.read_bytes())}  {x.name}\n" for x in output_files), encoding="utf-8")
    print(f"reported and verified {len(records)} cases, {len(registry_rows)} evidence rows, {len(timing_rows)} calls")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
