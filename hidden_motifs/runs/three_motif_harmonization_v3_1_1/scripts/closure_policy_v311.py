"""Pure, deterministic v3.1.1 finalization rules for both annotation panels."""
from __future__ import annotations
from copy import deepcopy

VERSION = "v3.1.1"
CORE_FIELDS = ("subtypes", "expression", "extent", "significance")
COVERAGE_FLAGS = (
    "source_interval_coverage",
    "technical_coverage_complete",
    "model_reported_coverage_complete",
    "model_selection_complete",
    "evidence_verification_complete",
)
ACOUSTIC_VALUES = {
    "actual", "imagined_recalled", "explicitly_silenced_absent",
    "unspecified", "not_applicable", "uncertain",
}


def is_true(value):
    """Accept real booleans and the CSV string 'True', never truthy strings."""
    return value is True or value == "True"


def derive_case_disposition(record):
    p = record["presence"]
    if p.get("disposition") == "technical_failure":
        return "technical_failure"
    if p.get("disposition") != "admitted" or p.get("value") not in {"Present", "Absent"}:
        return "unresolved_presence"

    fs = record["function_assessment"]
    acoustic = record["acoustic_status"].get("disposition")
    if p["value"] == "Absent":
        complete = (
            all(record[k].get("disposition") == "not_applicable" for k in CORE_FIELDS)
            and acoustic == "not_applicable"
            and fs.get("value") == "Not_assessed"
            and fs.get("disposition") == "not_assessed"
        )
    else:
        acoustic_ok = acoustic == ("not_applicable" if record.get("family") == "flowers" else "admitted")
        complete = (
            all(record[k].get("disposition") == "admitted" for k in CORE_FIELDS)
            and acoustic_ok
            and fs.get("disposition") == "complete"
            and fs.get("value") in {"Supported_proposal", "None_supported"}
        )
    return "fully_admitted" if complete else "partially_admitted"


def close_record(
    record,
    coverage,
    *,
    panel,
    proposed_function_count,
    interpretive_complete,
    source_record_sha256,
    source_response_sha256s,
    coverage_sha256,
):
    """Apply acoustic, completed-negative, and case-state rules idempotently.

    Raw model responses, presence, citation IDs, and literary claim text are not
    rewritten. Every changed derived field gets a deterministic audit event.
    """
    out = deepcopy(record)
    events = []

    def replace(field, value, rule_id, reason):
        before = deepcopy(out[field])
        if before != value:
            out[field] = deepcopy(value)
            events.append({
                "version": VERSION,
                "panel": panel,
                "case_id": out["case_id"],
                "field": field,
                "before": before,
                "after": deepcopy(value),
                "rule_id": rule_id,
                "reason": reason,
                "source_record_sha256": source_record_sha256,
                "source_response_sha256s": list(source_response_sha256s),
                "coverage_sha256": coverage_sha256,
            })

    p = out["presence"]
    positive = p.get("disposition") == "admitted" and p.get("value") == "Present"
    absent = p.get("disposition") == "admitted" and p.get("value") == "Absent"
    acoustic = out.get("acoustic_status", {"value": [], "disposition": "unresolved"})

    if absent or out.get("family") == "flowers":
        replace(
            "acoustic_status",
            {"value": ["not_applicable"], "disposition": "not_applicable"},
            "acoustic_applicability_v311",
            "focal acoustic status is inapplicable for an admitted absence or any floral case",
        )
    elif not positive:
        replace(
            "acoustic_status",
            {**acoustic, "disposition": "unresolved"},
            "acoustic_presence_dependency_v311",
            "focal presence is not admitted Present",
        )
    else:
        values = acoustic.get("value")
        valid = (
            isinstance(values, list)
            and len(values) > 0
            and all(isinstance(x, str) and x in ACOUSTIC_VALUES for x in values)
            and not all(x == "uncertain" for x in values)
        )
        if valid and acoustic.get("disposition") == "admitted":
            replace(
                "acoustic_status",
                {**acoustic, "disposition": "admitted"},
                "acoustic_enum_validation_v311",
                "nonempty positive bell/bird status list contains only permitted determinate or mixed values",
            )
        else:
            replace(
                "acoustic_status",
                {**acoustic, "disposition": "unresolved"},
                "acoustic_enum_validation_v311",
                "positive bell/bird acoustic value is empty, unknown, malformed, uncertain-only, or was not admitted by the source policy",
            )

    fs = out["function_assessment"]
    if fs.get("value") == "None_supported":
        failed = [key for key in COVERAGE_FLAGS if not is_true(coverage.get(key))]
        if not interpretive_complete:
            failed.append("selected_response_interpretive_scope")
        if not positive:
            failed.append("admitted_positive_presence")
        if fs.get("raw_value") != "None_supported":
            failed.append("selected_response_explicit_none_supported")
        if proposed_function_count != 0 or out.get("symbolic_functions"):
            failed.append("selected_response_function_proposals_or_claims")
        if failed:
            replace(
                "function_assessment",
                {**fs, "value": "Uncertain", "disposition": "unresolved"},
                "conservative_none_supported_gate_v311",
                "failed conditions: " + "|".join(failed),
            )

    replace(
        "case_disposition",
        derive_case_disposition(out),
        "derived_final_disposition_v311",
        "all applicable focal dimension states after closure rules",
    )
    return out, events
