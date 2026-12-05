"""Coverage-aware prompt payload adapters used by production and smoke contracts.

This module performs no network I/O. Unknown historical coverage stays unknown;
registry length is never used as a proxy for successful selection.
"""
from __future__ import annotations
from copy import deepcopy


def build_context_fields(context):
    required = (
        "source_interval_coverage",
        "technical_coverage_complete",
        "model_reported_coverage_complete",
        "model_selection_complete",
        "evidence_verification_complete",
        "interpretive_scope",
        "window_observations",
    )
    missing = [x for x in required if x not in context]
    if missing:
        raise ValueError("fixture context missing required fields: " + ",".join(missing))
    flags = {x: context[x] for x in required[:-2]}
    for name, value in flags.items():
        if value not in (True, False, "True", "False", "unknown", None):
            raise ValueError(f"invalid three-state coverage value for {name}")
    windows = context["window_observations"]
    if windows is not None and not isinstance(windows, list):
        raise ValueError("window_observations must be a list or unknown/null")
    source_complete = flags["source_interval_coverage"] in (True, "True")
    if source_complete and not windows:
        raise ValueError("source-complete context requires explicit source window observations")
    return {
        "coverage_flags": flags,
        "source_interval_coverage": context["source_interval_coverage"],
        "technical_coverage": context["technical_coverage_complete"],
        "model_reported_coverage": context["model_reported_coverage_complete"],
        "evidence_selection_complete": context["model_selection_complete"],
        "evidence_verification_complete": context["evidence_verification_complete"],
        "interpretive_scope": context["interpretive_scope"],
        "window_observations": deepcopy(windows),
        "context_provenance": context.get("context_provenance", "fixture_context"),
    }


def build_smoke_payload(case, fixture_context, *, targeted=False, requested_dimensions=None,
                        original_function_claims=None, invalid_claim_ids=None):
    """Build either archived-driver contract payload with explicit scope evidence."""
    fields = build_context_fields(fixture_context)
    common = {
        "case_id": case["case_id"],
        "family": case["family"],
        **fields,
        "verified_evidence_registry": deepcopy(case.get("verified_evidence_registry", [])),
        "whole_poem_text": case["poem_text"],
    }
    if targeted:
        if requested_dimensions is None:
            raise ValueError("targeted payload requires requested_dimensions")
        common.update({
            "requested_dimensions": list(requested_dimensions),
            "invalid_claim_ids": list(invalid_claim_ids or []),
            "original_function_claims": deepcopy(original_function_claims or []),
        })
    return common


def build_production_repair_context(case, queue_entry, stage_a_observations,
                                   evidence_verification_complete, *, prompt_tokens,
                                   context_limit):
    """Derive repair request scope from actual source and Stage A evidence.

    The caller must supply the measured serialized prompt token count and local
    evidence verification result. Queue flags alone cannot assert source scope.
    """
    if not isinstance(prompt_tokens, int) or not isinstance(context_limit, int):
        raise ValueError("measured prompt_tokens and context_limit are required")
    segments = case.get("segments", [])
    requested_scope = set(queue_entry.get("scope_segment_ids", []))
    supplied_scope = {x.get("segment_id") for x in segments}
    scope_matches = bool(requested_scope) and requested_scope == supplied_scope
    token_ok = prompt_tokens <= context_limit
    windows = deepcopy(stage_a_observations) if isinstance(stage_a_observations, list) else []
    stage_complete = bool(windows) and all(x.get("status") == "complete" for x in windows)
    source_complete = bool(case.get("technical_source_complete")) and scope_matches
    technical_complete = source_complete and token_ok and stage_complete
    return {
        "source_interval_coverage": source_complete,
        "technical_coverage_complete": technical_complete,
        "model_reported_coverage_complete": bool(windows) and all(x.get("coverage_status") == "Complete" for x in windows),
        "model_selection_complete": bool(windows) and all(x.get("evidence_selection_incomplete") is False for x in windows),
        "evidence_verification_complete": bool(evidence_verification_complete),
        "interpretive_scope": "complete_poem" if technical_complete and source_complete else "unknown",
        "window_observations": windows,
        "prompt_tokens": prompt_tokens,
        "context_limit": context_limit,
        "source_scope_match": scope_matches,
    }
