"""WP2.5 Canonical Assessment Semantic Validator, Exact Quote Resolver, and Human-Readable Renderer.

Shared identically by:
- WP2.4 Avian Reader Workbench (server-side validation before draft save and lock)
- WP2.6/WP2.8 LLM assessment runner (post-JSON-schema semantic & exact-evidence verification)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import jsonschema

from wp2.scanner.lib.tokenizer import compute_line_stanza_structure, span_to_line_stanza_ids

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = REPO_ROOT / "wp2/protocol/annotation_schema.json"
_CACHED_SCHEMA: dict[str, Any] | None = None

FRAME_DISPLAY_LABELS = {
    "F1": "Poetic voice and metapoetics",
    "F2": "Freedom and confinement",
    "F3": "Mourning, memory and transience",
    "F4": "Avian embodiment, agency and material relations",
}


def load_annotation_schema() -> dict[str, Any]:
    global _CACHED_SCHEMA
    if _CACHED_SCHEMA is None:
        _CACHED_SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    return _CACHED_SCHEMA


def locate_quote(body: str, quote: str) -> dict[str, Any]:
    """Exact verbatim substring resolver (never fuzzy-corrects!)."""
    if not isinstance(quote, str) or not quote.strip():
        return {"status": "invalid_empty", "candidates": []}
    positions: list[tuple[int, int]] = []
    start = 0
    while True:
        idx = body.find(quote, start)
        if idx < 0:
            break
        positions.append((idx, idx + len(quote)))
        start = idx + 1
    if len(positions) == 1:
        a, b = positions[0]
        assert body[a:b] == quote
        return {"status": "resolved", "start": a, "end": b, "exact_text": quote, "candidates": positions}
    return {
        "status": "ambiguous_repeat" if positions else "not_found",
        "start": None,
        "end": None,
        "exact_text": quote,
        "candidates": positions,
    }


def resolve_evidence_spans(evidence_list: list[dict[str, Any]], body: str) -> tuple[list[dict[str, Any]], list[str]]:
    """Resolve every evidence span against immutable body and compute 1-indexed line/stanza IDs."""
    struct = compute_line_stanza_structure(body)
    resolved: list[dict[str, Any]] = []
    errors: list[str] = []
    seen_ids: set[str] = set()

    for ev in evidence_list:
        eid = str(ev.get("id", ""))
        quote = str(ev.get("quote", ""))
        if eid in seen_ids:
            errors.append(f"Duplicate evidence id: {eid}")
            continue
        seen_ids.add(eid)

        s = ev.get("start")
        e = ev.get("end")
        if isinstance(s, int) and isinstance(e, int):
            if not (0 <= s < e <= len(body)) or body[s:e] != quote:
                errors.append(f"{eid}: explicit offsets [{s}:{e}] do not match verbatim quote in body")
                resolved.append({"id": eid, "quote": quote, "start": s, "end": e, "status": "offset_mismatch", "line_ids": [], "stanza_ids": []})
            else:
                lids, sids = span_to_line_stanza_ids(s, e, struct)
                resolved.append({"id": eid, "quote": quote, "start": s, "end": e, "status": "resolved", "line_ids": lids, "stanza_ids": sids})
        else:
            loc = locate_quote(body, quote)
            if loc["status"] == "resolved":
                lids, sids = span_to_line_stanza_ids(loc["start"], loc["end"], struct)
                resolved.append({"id": eid, "quote": quote, "start": loc["start"], "end": loc["end"], "status": "resolved", "line_ids": lids, "stanza_ids": sids})
            else:
                errors.append(f"{eid}: quote resolution failed ({loc['status']}): {quote[:80]!r}")
                resolved.append({"id": eid, "quote": quote, "start": None, "end": None, "status": loc["status"], "line_ids": [], "stanza_ids": []})

    return resolved, errors


def validate_assessment(
    record: dict[str, Any],
    body: str,
    *,
    assessor_type: str = "llm",
    round_number: int = 1,
    strict_evidence_resolution: bool = True,
) -> dict[str, Any]:
    """Validate canonical JSON Schema + all WP2.1 v0.4-draft applicability & semantic rules."""
    schema_errors: list[str] = []
    semantic_errors: list[str] = []

    schema = load_annotation_schema()
    validator = jsonschema.Draft202012Validator(schema)
    for err in sorted(validator.iter_errors(record), key=lambda e: list(e.path)):
        path = ".".join(str(p) for p in err.path) or "<root>"
        schema_errors.append(f"{path}: {err.message}")

    if schema_errors:
        return {
            "valid": False,
            "run_status": "schema_failed",
            "schema_errors": schema_errors,
            "semantic_errors": [],
            "evidence_resolved": [],
        }

    # Resolve all evidence spans against verbatim body
    ev_resolved, ev_errors = resolve_evidence_spans(record["evidence"], body)
    ev_ids = {e["id"] for e in record["evidence"]}

    def check_refs(ref_list: list[str], ctx: str, required: bool = False) -> None:
        missing = [r for r in ref_list if r not in ev_ids]
        if missing:
            semantic_errors.append(f"{ctx}: unknown evidence_ids {missing}")
        if required and not ref_list:
            semantic_errors.append(f"{ctx}: requires at least one evidence_id")

    cov = record["coverage"]
    cov_reasons = record["coverage_reasons"]
    pres = record["presence"]
    pres_unc = record["presence_uncertainty"]
    fam = record.get("familiarity")

    # 1. Assessor-type & familiarity guards
    if assessor_type == "llm" and fam not in (None, ""):
        semantic_errors.append("familiarity must be omitted or null for LLM assessments")
    if assessor_type == "human":
        if not fam:
            semantic_errors.append("human assessment requires familiarity choice")
        if round_number == 1 and fam == "remember_prior_round":
            semantic_errors.append("Round 1 cannot select familiarity='remember_prior_round'")

    # 2. Coverage & presence coherence (applicability_matrix.csv)
    if cov == "complete" and cov_reasons:
        semantic_errors.append("coverage_reasons must be empty when coverage='complete'")
    if cov in ("partial", "uncertain") and not cov_reasons:
        semantic_errors.append(f"coverage='{cov}' requires at least one coverage_reason")
    if cov in ("partial", "uncertain") and pres == "absent":
        semantic_errors.append(f"INVALID: coverage='{cov}' can NEVER support presence='absent'")

    if pres != "uncertain" and pres_unc:
        semantic_errors.append("presence_uncertainty must be empty unless presence='uncertain'")
    if pres == "uncertain" and not pres_unc:
        semantic_errors.append("presence='uncertain' requires at least one presence_uncertainty reason")
    if pres == "uncertain" and cov in ("partial", "uncertain") and "incomplete_coverage" not in pres_unc:
        semantic_errors.append("presence='uncertain' under incomplete coverage should include 'incomplete_coverage'")

    # 3. Four exact distinct frames F1-F4
    frame_ids = [f["id"] for f in record["frames"]]
    if set(frame_ids) != {"F1", "F2", "F3", "F4"} or len(frame_ids) != 4:
        semantic_errors.append(f"frames must contain exactly one entry each for F1, F2, F3, F4; got {frame_ids}")

    # 4. Voice exclusivity rule (§3.2: not_applicable is exclusive at poem level)
    poem_voice = record["voice"]
    if "not_applicable" in poem_voice and len(poem_voice) > 1:
        semantic_errors.append("poem-level voice='not_applicable' is exclusive and cannot be combined with other voice values")

    # 5. Presence-specific applicability branches
    if pres == "absent":
        if record["occurrences"]:
            semantic_errors.append("presence='absent' requires empty occurrences")
        if record["functions"]:
            semantic_errors.append("presence='absent' requires empty functions")
        if record["language_candidates"]:
            semantic_errors.append("presence='absent' requires empty language_candidates")
        for fld in ("representation", "extent", "centrality"):
            if record[fld] != "not_applicable":
                semantic_errors.append(f"presence='absent' requires {fld}='not_applicable' (got {record[fld]!r})")
        if poem_voice != ["not_applicable"]:
            semantic_errors.append("presence='absent' requires voice=['not_applicable']")
        for fr in record["frames"]:
            if fr["disposition"] != "not_applicable":
                semantic_errors.append(f"presence='absent' requires frame {fr['id']}='not_applicable'")
        for ti, th in enumerate(record["themes"], start=1):
            if th["relationship"] != "not_applicable":
                semantic_errors.append(f"theme {ti}: presence='absent' requires relationship='not_applicable'")

    elif pres == "uncertain":
        for fn in record["functions"]:
            if fn["disposition"] == "supported":
                semantic_errors.append("presence='uncertain' forbids supported functions")
        for fr in record["frames"]:
            if fr["disposition"] not in ("uncertain", "not_applicable"):
                semantic_errors.append(f"presence='uncertain' requires frame {fr['id']} to be uncertain or not_applicable")
        for fld in ("representation", "extent", "centrality"):
            if record[fld] not in ("uncertain", "not_applicable"):
                semantic_errors.append(f"presence='uncertain' forbids definite {fld}={record[fld]!r}")

    else:  # presence == "present"
        if not record["evidence"]:
            semantic_errors.append("presence='present' requires >=1 exact body evidence span")
        if not record["occurrences"]:
            semantic_errors.append("presence='present' requires >=1 occurrence")
        if record["representation"] == "not_applicable":
            semantic_errors.append("presence='present' forbids representation='not_applicable'")

        if cov in ("partial", "uncertain"):
            if record["extent"] != "uncertain":
                semantic_errors.append(f"coverage='{cov}' requires global extent='uncertain'")
            if record["centrality"] != "uncertain":
                semantic_errors.append(f"coverage='{cov}' requires global centrality='uncertain'")
            for fr in record["frames"]:
                if fr["disposition"] == "not_supported":
                    semantic_errors.append(f"coverage='{cov}' forbids confirmed frame negative {fr['id']}='not_supported'")
            for ti, th in enumerate(record["themes"], start=1):
                if th["relationship"] == "none":
                    semantic_errors.append(f"theme {ti}: coverage='{cov}' forbids relationship='none'")
        else:  # complete + present
            if record["extent"] == "not_applicable":
                semantic_errors.append("complete+present forbids extent='not_applicable'")
            if record["centrality"] == "not_applicable":
                semantic_errors.append("complete+present forbids centrality='not_applicable'")
            if record["centrality"] in ("secondary", "significant", "organizing"):
                check_refs(record["centrality_evidence_ids"], "centrality", required=True)
                if not record["centrality_rationale"].strip():
                    semantic_errors.append("centrality requires a concise centrality_rationale")
            for fr in record["frames"]:
                if fr["disposition"] == "not_applicable":
                    semantic_errors.append(f"complete+present requires explicit disposition for {fr['id']} (not not_applicable)")

        # Occurrence checks
        seen_occ_ids: set[str] = set()
        for occ in record["occurrences"]:
            oid = occ["id"]
            if oid in seen_occ_ids:
                semantic_errors.append(f"Duplicate occurrence id: {oid}")
            seen_occ_ids.add(oid)
            check_refs(occ["evidence_ids"], f"occurrence {oid}", required=True)
            if "not_applicable" in occ["voice"] and len(occ["voice"]) > 1:
                semantic_errors.append(f"occurrence {oid}: voice='not_applicable' is exclusive")
            if occ["representation"] in ("figurative", "mixed") and occ["avian_imagery_salience"] == "not_applicable":
                semantic_errors.append(f"occurrence {oid}: figurative/mixed requires active/attenuated/unclear avian_imagery_salience")

        # Frame checks
        for fr in record["frames"]:
            if fr["disposition"] == "supported":
                check_refs(fr["evidence_ids"], f"frame {fr['id']}", required=True)
                if not fr["rationale"].strip():
                    semantic_errors.append(f"frame {fr['id']}='supported' requires concise rationale")
            else:
                check_refs(fr["evidence_ids"], f"frame {fr['id']}", required=False)

        # Function checks
        for fi, fn in enumerate(record["functions"], start=1):
            check_refs(fn["evidence_ids"], f"function {fi}", required=(fn["disposition"] == "supported"))
            if fn["disposition"] == "supported" and not fn["rationale"].strip():
                semantic_errors.append(f"function {fi}: supported function requires concise rationale")
            if fn["alternative_kind"] == "specific_competing" and not fn.get("alternative_note", "").strip():
                semantic_errors.append(f"function {fi}: alternative_kind='specific_competing' requires alternative_note")
            ur = fn["uncertainty_reasons"]
            if "none_identified" in ur and len(ur) > 1:
                semantic_errors.append(f"function {fi}: 'none_identified' is exclusive in uncertainty_reasons")

        # Language candidates checks (strictly deferred in blind WP2!)
        for ci, cand in enumerate(record["language_candidates"], start=1):
            check_refs(cand["evidence_ids"], f"language_candidate {ci}", required=True)
            if cand["historical_status"] != "deferred":
                semantic_errors.append(f"language_candidate {ci}: historical_status must be 'deferred' in blind WP2")

    # 6. Independent theme checks (apply even when presence='absent')
    t_state = record["theme_state"]
    if t_state == "supported" and not record["themes"]:
        semantic_errors.append("theme_state='supported' requires >=1 theme")
    if t_state == "none_supported" and record["themes"]:
        semantic_errors.append("theme_state='none_supported' forbids populated themes list")
    if cov in ("partial", "uncertain") and t_state == "none_supported":
        semantic_errors.append(f"coverage='{cov}' forbids theme_state='none_supported'")
    for ti, th in enumerate(record["themes"], start=1):
        check_refs(th["evidence_ids"], f"theme {ti}", required=True)
        rel = th["relationship"]
        if rel in ("direct", "contextual", "uncertain"):
            check_refs(th["relationship_evidence_ids"], f"theme {ti} relationship", required=(rel in ("direct", "contextual")))
            if not th["relationship_rationale"].strip():
                semantic_errors.append(f"theme {ti}: relationship='{rel}' requires relationship_rationale")

    if strict_evidence_resolution and ev_errors:
        return {
            "valid": False,
            "run_status": "evidence_failed" if not semantic_errors else "schema_failed",
            "schema_errors": [],
            "semantic_errors": semantic_errors + ev_errors,
            "evidence_resolved": ev_resolved,
        }

    if semantic_errors:
        return {
            "valid": False,
            "run_status": "schema_failed",
            "schema_errors": [],
            "semantic_errors": semantic_errors,
            "evidence_resolved": ev_resolved,
        }

    return {
        "valid": True,
        "run_status": "valid",
        "schema_errors": [],
        "semantic_errors": [],
        "evidence_resolved": ev_resolved,
    }


def render_human_bullets(record: dict[str, Any]) -> str:
    """Render canonical structured assessment into concise human-readable Markdown bullets."""
    lines = [
        f"- **Coverage:** `{record['coverage']}`" + (f" ({', '.join(record['coverage_reasons'])})" if record["coverage_reasons"] else ""),
        f"- **Avian Presence:** `{record['presence']}`" + (f" ({', '.join(record['presence_uncertainty'])})" if record["presence_uncertainty"] else ""),
    ]
    if record["presence"] == "present":
        lines.append(
            f"- **Representation / Extent / Centrality:** `{record['representation']}` / `{record['extent']}` / `{record['centrality']}` — {record['centrality_rationale']}"
        )
        lines.append(f"- **Voice Summary:** {', '.join(f'`{v}`' for v in record['voice'])}")
        for occ in record["occurrences"]:
            lines.append(
                f"  - Occurrence `{occ['id']}` (`{occ['entity']}`, `{occ['origin']}`, `{occ['representation']}`, "
                f"subtypes={occ['subtypes']}, voice={occ['voice']}, salience=`{occ['avian_imagery_salience']}`, refs={occ['evidence_ids']})"
            )
    lines.append(f"- **Themes (`{record['theme_state']}`):**")
    for th in record["themes"]:
        lines.append(f"  - *{th['label']}* (motif link: `{th['relationship']}`; refs={th['evidence_ids']})")
    if record["functions"]:
        lines.append("- **Literary Functions:**")
        for fn in record["functions"]:
            mech = f" [mechanism: {fn['mechanism']}]" if fn.get("mechanism") else ""
            lines.append(f"  - *{fn['label']}* (`{fn['disposition']}`, roles={fn['roles']}{mech}): {fn['rationale']}")
    lines.append("- **Interpretive Frames (F1–F4):**")
    for fr in record["frames"]:
        lbl = FRAME_DISPLAY_LABELS.get(fr["id"], fr["id"])
        rat = f" — {fr['rationale']}" if fr.get("rationale") else ""
        lines.append(f"  - **{fr['id']} ({lbl}):** `{fr['disposition']}`{rat}")
    if record["language_candidates"]:
        lines.append("- **Language/Culture Candidates (WP3 Deferred):**")
        for c in record["language_candidates"]:
            lines.append(f"  - `{c['candidate_form']}` (`{c['candidate_type']}`, salience=`{c['avian_imagery_salience']}`, status=`{c['historical_status']}`): {c['local_sense_note']}")
    return "\n".join(lines)
