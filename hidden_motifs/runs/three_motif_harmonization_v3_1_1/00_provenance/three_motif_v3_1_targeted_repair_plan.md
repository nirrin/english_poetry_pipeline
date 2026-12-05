# Three-motif harmonization v3.1 — targeted repair and final pre-research closure

**Implementation specification | 5 December 2026**

**Research:** Where Motifs Gather — bells and chimes, flowers and gardens, and birds and birdsong in English-language poetry, 1798–1929.

**Inputs:** `three_motif_harmonization_v3_outputs.zip`, the frozen v3 protocol and 120-case common panel, and the previous accelerated implementation plan. This document supersedes the repair recommendations in that plan, not the historical research design. It specifies work to execute; it is not a report of a completed v3.1 experiment.

## 1. Objective and stopping rule

Repair the selective loss of usable annotations in v3 while preserving its successful common Qwen model, codebook integration, exact evidence registry and remote GPU deployment. Move from whole-case rejection to dimension- and claim-specific admission. Establish comparable feasibility for the three focal families, not equal positive rates or equal symbolic-function frequencies.

The final proposal should be able to describe one common, evidence-grounded procedure for all three families, backed by a reproducible 120-case feasibility study and actual literary assessments. The primary historical question concerns changing symbolic functions; the feasibility exercise need not prove any such change. If the corrected pipeline cannot support automatic interpretation, use it for candidate retrieval and passage selection and explicitly assign symbolic interpretation to the researcher. This is a successful bounded fallback, not a reason to repeatedly tune the model.

**Out of scope:** retraining Two-Tier/HDBSCAN/D-ETM, corpus expansion, adding motifs, reselecting the common sample, optimizing thresholds, corpus-wide annotation or historical dating, and formal tests of H1–H5. Do not rerun the 20-case bridge unless a paired legacy comparison is needed and clearly separated. Do not add another full experiment merely to increase the function count.

## 2. Frozen baseline and actual defects

| Metric | v2.2 | Frozen v3 |
|---|---:|---:|
| Common cases | 120 | 120 |
| Admitted | 110 | 75 (74 valid + 1 partial coverage) |
| Present / Absent / Uncertain | 40 / 35 / 35 | 68 / 2 / 5 |
| Quarantined | 10 | 45 |
| Retained individual function proposals | 1 | 26 |
| Model calls | 368 | 304 |
| Summed server processing duration | 35,892.23 s | 2,600.03 s |

V3 uses the pinned Qwen2.5 14B Q4_K_M checkpoint on an RTX 5060 Ti (~16 GB), one worker, temperature 0, seed 1798, context 16,384. The prior review measured a 13.8× improvement in summed server processing time; this is not a pure hardware benchmark or a guaranteed wall-clock rate. The GPU is adequate; retain the selected configuration rather than optimize concurrency again.

| Family | Selected | Present | Absent | Uncertain | Quarantined | Positive cases with retained functions | Individual functions |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bells | 40 | 19 | 0 | 4 | 17 | 9 | 10 |
| Flowers | 40 | 24 | 0 | 0 | 16 | 2 | 2 |
| Birds | 40 | 25 | 2 | 1 | 12 | 12 | 14 |
| Total | 120 | 68 | 2 | 5 | 45 | 23 | 26 |

Evidence: 221 candidate rows, 117 unique exact matches, 81 unique whitespace recoveries, 23 unmatched. 198 traceable rows are not necessarily 198 distinct spans or motif-relevant quotations. Reconcile unique registry entries separately. Fifty-four traceable rows occur in quarantined cases. Stage A's 84 Present / 16 Absent / 20 Uncertain outcomes are distinct from the Stage B decisions and final admission. The `annotations_raw.jsonl` records contain 82 Present, 16 Absent, 20 Uncertain and two null annotations (including both admitted and rejected records). Do not conflate these two stages or label their aggregate difference as a transition without a case-level join.

The previous review found 11 quarantines with sole *recorded* error `absent_function_must_be_not_assessed`. A new direct replay of the archived `validate_annotation` function against the 118 non-null saved annotations found **10 mismatches between stored and recomputed error lists**, and only **10** saved annotations with that sole recomputed error. The runner retains the first annotation when the semantic repair also fails but stores errors from the rejected repair. Thus 86/120 was a conditional estimate, not a verified recovery result. The first step is to reconstruct response-specific diagnostics; even the ten otherwise simple cases must pass the strengthened absence/coverage checks. Two null annotations require inspection of raw attempts, not automatic relabeling. These checks were performed while preparing this plan; no new inference or actual v3.1 admission has been executed.

## 3. Work packages and dependencies

| ID | Work | Location | Depends on |
|---|---|---|---|
| P0 | Freeze sources, reconstruct attempts and baseline | Local | — |
| P1 | Implement dimension/claim admission and safe normalization | Local | P0 |
| P2 | Recompute coverage and evidence registry integrity | Local | P0 |
| P3 | Add dynamic schemas, short evidence aliases and tests | Local | P1–P2 |
| P4 | Offline replay all 120; produce deterministic repair queue | Local | P1–P3 |
| P5 | Bounded GPU repairs; merge and revalidate | Remote + local | P4 |
| P6 | Complete masked review and delayed reassessment | Researcher | Reader instructions frozen; parallel with P0–P5 |
| P7 | Historical/source closure and consistent summaries | Local | Parallel with P0–P6 |
| P8 | Final readiness report and proposal revision brief | Local | P4–P7 |

Run the human review in parallel, starting now. A minimum 14-day gap is a real design constraint, not computing time. If a revised codebook changes substantive literary definitions, freeze it before both reader rounds and explicitly document the comparability implications. The recommended v3.1 change is operational admission only; keep the literary codebook unchanged.

## 4. P0 — Reproducible source reconstruction

### 4.1 Archive paths and source hierarchy

Extract the supplied archive into a read-only source directory. Keep the root `three_motif_harmonization_v3/` and create a separate sibling `three_motif_harmonization_v3_1/` output. Never overwrite the v3 run. Do not use `02_benchmark/superseded_old_prompt_hash/` for evaluation.

| Actual source inside v3 archive | Purpose |
|---|---|
| `SHA256SUMS`, `manifest.json`, `00_provenance/sample_lock.json` | File and sample identity |
| `01_protocol/common_codebook_v2.md`, `codebook_v3_addendum.md`, `stage_a_prompt.txt`, `stage_b_prompt.txt`, `stage_a_schema.json`, `stage_b_schema.json` | Frozen interpretation rules |
| `03_common/inputs/cases.jsonl` | Locked 120 case texts and segments |
| `03_common/output_frozen/cases/*.json` | Per-case registry, final saved response, errors and timing |
| `03_common/output_frozen/attempts/*/*.json` | Actual raw request/response pairs, including rejected retries |
| `03_common/output_frozen/annotations_raw.jsonl`, `annotations_admitted.jsonl`, `case_dispositions.csv`, `claim_dispositions.csv`, `coverage_ledger.csv`, `evidence_registry.jsonl`, `stage_a_windows.jsonl` | Baseline exports, not independent truth |
| `03_common/output_frozen/run_manifest.json`, `run_summary.json`, `output_checksums.sha256` | Frozen protocol and completion |
| `scripts/run_three_motif_v3.py`, `validate_v3_outputs.py`, `report_three_motif_v3.py`, `test_v3_runner.py` | Existing implementation to extend |
| `05_literary_review/` | Sealed reader packets; keep model-side work separate |
| `06_historical/`, `07_readiness/` | Historical audit, claims and proposal brief |

Verify all 1,178 archived hashes, 120 case hashes, model digest and actual request signatures. Use the existing `prepare_case()` and `case_input_hash()` rather than introducing a new text-normalization rule. Use the exact source records, Unicode character offsets, and sample-lock order. Preserve 120 case IDs (119 distinct poems) and all 48 family×period×stratum sampling cells. Keep private mapping and review keys local. Do not inspect keys or identities in a reader-facing report.

### 4.2 Rebuild attempt lineage before salvage

The v3 runner's `run_case()` sometimes retains one annotation while writing errors from another attempt. Treat the recorded disposition as historical, not authoritative for the new admission decision. For every attempt, independently check transport, HTTP response, termination/truncation, JSON parse, stage schema and semantic conditions against the registry and actual payload for that attempt. Reconstruct exactly which accepted Stage A windows generated the registry. Match the saved `annotation_raw` to a raw response using canonical JSON hashing. Log ambiguity when responses are identical; do not guess a match. A truncated or failed transport response cannot be considered complete merely because a JSON prefix parses.

Maintain one row per attempt with:

```
case_id, attempt_id, stage, scope, ordinal, request_sha256,
response_sha256, parsed_annotation_sha256, transport_ok, truncated,
shape_errors, semantic_errors_recomputed, saved_annotation_match,
protocol_signature, selection_status, exclusion_reason
```

Implement a deterministic response-selection rule **before reviewing family outcomes**: replay the exact saved response if it is complete and reconstructable; otherwise use the latest complete parseable response in the same originally authorized repair sequence, including a response rejected solely for recoverable structural set duplication. For optional alternative-attempt recovery, freeze a fixed priority (latest complete parseable retry after original) applicable to all 120, report as a separate sensitivity analysis, and never choose based on positivity, function yield or reader agreement. Do not mix claims from conflicting full responses to create a preferred composite. For a missing response that cannot be reconstructed, preserve technical failure. Preserve both original and new attempt-specific error lists.

Deliver `source_integrity.json`, `attempt_lineage.jsonl`, `diagnostic_reconciliation.csv`, `baseline_reproduced.json`. Expected original outcome counts must match Section 2, independently of new admissions. If not, stop and investigate the input mismatch before proceeding.

## 5. P1 — Separate literary judgments from technical dispositions

### 5.1 Output data model

Do not use a single `valid` boolean to decide eligibility for all hypotheses. Maintain the old raw response, an immutable evidence registry, a normalized proposal, and a separate validation disposition for each dimension and claim.

| Dimension | Value vocabulary | Technical disposition |
|---|---|---|
| Presence | Present / Absent / Uncertain / null | admitted / unresolved / invalid / not_assessed |
| Subtypes | Frozen family enum, possibly Uncertain | admitted / partial / unresolved / not_applicable |
| Expression, extent, significance | Existing codebook categories | admitted / unresolved / not_applicable |
| Acoustic status | Existing enum, separate from bird presence | admitted / partial / unresolved / not_applicable |
| Themes | One or more poem-level theme proposals | per-claim disposition |
| Motif–theme links | Existing relation types | per-claim disposition with dependencies |
| Symbolic functions | Open literary proposals | per-claim disposition with dependencies |
| Function assessment | Supported_proposal / None_supported / Uncertain / Not_assessed | complete / partial / unresolved / not_assessed |

`admitted` means the model proposal meets technical and conceptual admission rules; it does not imply a reader has agreed with the interpretation. Keep separate `literary_assessment_status` (not_reviewed / supported / contested / unsupported / unclear) and the reference judgment(s) when actual reader assessment exists. Never change a model prediction to match a reader label and then score that changed prediction against the reader.

Case dispositions: `fully_admitted`, `partially_admitted`, `unresolved_presence`, `technical_failure`. These are new v3.1 concepts; do not equate them silently with old `valid`. A case with supported presence but unknown functions contributes to presence analyses only. A case with unresolved focal presence may still have an independently supported poem-level theme proposal, but is ineligible for motif-conditioned analyses. Preserve the entire 120-case frame.

Illustrative normalized record (fictional, not a masked case):

```json
{
  "case_id": "EXAMPLE_ONLY",
  "family": "birds",
  "presence": {"value": "Present", "disposition": "admitted", "evidence_ids": ["E_HASH_1"]},
  "extent": {"value": "Localized", "disposition": "admitted"},
  "function_assessment": {"value": "Uncertain", "disposition": "unresolved", "reason": "invalid_claim_reference"},
  "symbolic_functions": [],
  "case_disposition": "partially_admitted",
  "literary_assessment_status": "not_reviewed"
}
```

### 5.2 State rules (apply in fixed order)

1. Verify source identity, attempt integrity, parseability and evidence registry. Reject wrong source/protocol, transport/truncation, irrecoverable parse failures. Preserve valid Stage A local proposals separately when Stage B fails; they are not silently promoted into Stage B judgments.
2. Normalize only lossless representations, recording each operation. De-duplicate unordered categorical sets (not sequences of occurrences or distinct claims); trim extraneous whitespace around labels only if an exact enum value results. No fuzzy enum or evidence-ID repair. An unknown reference never becomes a guessed valid ID.
3. Determine presence admission independently of subordinate fields. Present requires at least one traceable, explicitly cited motif-relevant model evidence proposal. Textual authenticity alone is insufficient for literary truth; mark relevance unreviewed or disputed. Unknown extra presence IDs must be logged, not silently dropped to infer support; retain a partial positive only when at least one independently valid cited occurrence survives and the judgment does not rely on the invalid one. If the valid citation concerns only a general theme, preserve the case as unresolved and queue evidence selection. Absent requires complete adequate whole-poem negative coverage and no conflicting local Present/Uncertain. Uncertain with ambiguity or coverage reason is a legitimate model judgment, not a pipeline error. Stage A/B conflicts are explicit flags requiring reconciliation, not overwritten labels.
4. Apply dependent field rules. For an admitted Absent with no focal claims or evidence, function_status is deterministically Not_assessed; subtype set empty, expression/extent/significance Not_applicable, occurrence count 0 only when a completed negative assessment supports it. Preserve independently proposed themes, because absence of a focal motif does not mean the poem has no theme. If the output contains substantive focal claims contradicting Absent, do not erase them and admit the negative; set presence unresolved and seek reconciliation. For Uncertain, do not admit focal functions or links as established motif relationships; keep them as conditional proposals in a separate ledger. For Present, missing/invalid subtype or inappropriate Not_applicable yields unresolved dependent dimension, not automatically a rejected presence. Flowers have no focal acoustic status (Not_applicable); do not infer whether the poem contains other sounds.
5. Validate theme proposals independently, then each function/link. All evidence IDs must belong to the current case, be verified and meet scope requirements; rationale non-empty; functions also require alternatives and uncertainty. Links must reference a unique admitted theme ID and focal evidence. A function must ground the focal image itself (e.g. intersection with admitted presence evidence plus contextual support; no arbitrary generic theme alone). If a linked theme fails, reject the dependent link, not unrelated claims. Multiple roles per passage remain allowed. Deterministic tests verify reference integrity, not the interpretation's meaning; the reader evaluates literary support.
6. Derive function assessment from both original intent and dispositions. `Supported_proposal` requires at least one surviving proposal; mark partial if other proposals failed or coverage incomplete. `None_supported` is allowed only after a complete adequate interpretive assessment explicitly concluded none, without lost/rejected function proposals. A rejected/empty/truncated assessment is `Uncertain` or `Not_assessed`, never a negative result. Allow a confirmed local function with partial whole-poem coverage, but do not treat it as exhaustive. Never infer an exact occurrence count from a capped candidate list; report verified lower bound and coverage.

### 5.3 Python implementation patterns

Examples below are design fragments for new scripts, not drop-in patches. Reuse the actual v3 function names and fields. Implement the richer output schema separately; do not pass it into the unchanged v3 validator as if it were an original model response.

```python
from copy import deepcopy

SET_FIELDS = ('subtypes', 'acoustic_statuses', 'presence_evidence_ids')

def normalize_sets(raw):
    result, log = deepcopy(raw), []
    for field in SET_FIELDS:
        values = result.get(field)
        if not isinstance(values, list) or not all(isinstance(v, str) for v in values):
            continue  # validator must report incorrect shape
        unique = list(dict.fromkeys(values))
        if unique != values:
            log.append({'field': field, 'before': values, 'after': unique,
                        'rule': 'deduplicate_unordered_set'})
            result[field] = unique
    return result, log


def normalize_absent_function(a, *, absence_admitted):
    # absence_admitted is the independent presence gate, not the raw label.
    if not absence_admitted or a.get('motif_presence') != 'Absent':
        return a, []
    if any(a.get(k) for k in ('presence_evidence_ids', 'subtypes',
                               'symbolic_functions', 'motif_theme_links')):
        return a, []  # contradictory substantive claims: investigate
    if a.get('function_status') == 'Not_assessed':
        return a, []
    out = deepcopy(a)
    out['function_status'] = 'Not_assessed'
    return out, [{'field': 'function_status', 'before': a.get('function_status'),
                  'after': 'Not_assessed', 'rule': 'absent_dependent_state'}]
```

```python
def claim_reference_errors(claim, verified_ids, presence_ids,
                           admitted_theme_ids, kind):
    ids = claim.get('evidence_ids')
    if not isinstance(ids, list) or not ids or not all(isinstance(x, str) for x in ids):
        return ['invalid_evidence_id_array']
    ids = set(ids)
    errors = []
    if not ids <= verified_ids:
        errors.append('unknown_or_unverified_evidence_id')
    if not isinstance(claim.get('rationale'), str) or not claim['rationale'].strip():
        errors.append('missing_rationale')
    if kind in ('function', 'link') and not ids.intersection(presence_ids):
        errors.append('no_focal_evidence_reference')
    if kind == 'link' and claim.get('theme_id') not in admitted_theme_ids:
        errors.append('theme_not_admitted')
    if kind == 'function':
        for key in ('alternative', 'uncertainty'):
            if not isinstance(claim.get(key), str) or not claim[key].strip():
                errors.append('missing_' + key)
    return errors
```

Extend this with schema shape, exact scope, coverage checks, unique theme IDs and valid focal presence dependencies. A contextual link may require additional thematic evidence; do not interpret reference intersection as a semantic entailment check. Reject whole invalid claims rather than stripping their unknown citations and admitting an altered interpretation. Document each field-level transformation in `normalization_log.jsonl` (old/new values, source response hash, rule ID, version, reason). Every rejected claim receives an explicit disposition and provenance even if the case has other admitted dimensions.

## 6. P2 — Coverage, evidence and absence certification

V3 `technical_coverage_complete` is essentially successful-window count, and `evidence_selection_complete` records model-reported selection, not actual evidence verification. Rebuild separate indicators from actual requests/segments:

- `source_interval_coverage`: union of processed canonical intervals versus expected poem intervals. Exclude only explicitly documented formatting gaps; do not ignore text gaps because a segment list omits them. Validate successful windows were actually processed, within context budget, with complete responses. Use prepared split segments and parent IDs.
- `technical_coverage_complete`: all required source content processed, no unresolved window failures/truncations. Validate the real wire payload (including full Stage B input, registry, codebook, schemas and output allowance), not merely the character-based `full_text_fits` estimate. If token coverage cannot be demonstrated, mark unknown; do not infer from the model's Complete flag.
- `model_reported_coverage_complete`: per-window explicit report and successful processing.
- `model_selection_complete`: every applicable window reports complete candidate selection.
- `evidence_verification_complete`: all proposed evidence rows verified uniquely, with zero unresolved candidates; distinguish no candidates proposed from no candidates verified.
- `interpretive_scope`: local passage / complete poem / partial / unknown. `interpretive_adequacy` is dimension-specific, not automatically true because Stage B claims Complete. Actual adequacy for exhaustive literary interpretation remains a judgment, not provable from offsets alone.

Reverify each registry entry against canonical sample text and the declared segment/window: exact unique match, case-sensitive whitespace-only recovery, or constrained slash-to-real-linebreak recovery. Do not change case/punctuation or freely fuzzy-match. Preserve original model quote and recovered canonical quote, start/end, parent segment, source attempt(s). Validate internal ID using original runner's stable case_id/start/end/quote hash; do not mutate IDs. Deduplicate by canonical span, not by quotation text across poems. Verify evidence registry scope and raw candidates (221 rows, 198 locatable baseline). Repeated ambiguous matches remain unresolved until a model or reader supplies discriminating context. Strictly separate `traceable`, `motif_relevant`, and `claim_supported`.

```python
def absence_gate(*, technical_complete, reported_complete,
                 selection_complete, verification_complete,
                 windows, focal_conflict, synthesis_absent):
    return (technical_complete and reported_complete and selection_complete
            and verification_complete and bool(windows)
            and all(w.get('status') == 'complete' and
                    w.get('window_presence') == 'Absent' for w in windows)
            and not focal_conflict and synthesis_absent)
```

This is deliberately conservative; if Stage A has missing/ambiguous candidate passages or a local conflict, do not manufacture absence. An explicit Uncertain is a usable abstention. For a whole-poem negative to be recovered from a conflict, use a bounded new assessment that resolves the conflict using source evidence; retain both assessments. Positive local occurrence can survive incomplete coverage; extent/global significance and comprehensive function assessment may remain unknown. Revisit the 12 reported selection-complete cases with rejected quotations, five Stage A positives lacking registry evidence and seven admitted `None_supported` cases flagged by the previous review. Recompute these categories rather than hardcoding counts. No need to recover all 23 unmatched quotes if irrelevant; preserve each disposition.

Output `coverage_v31.csv`, `evidence_ledger_v31.jsonl`, `evidence_registry_v31.jsonl` and `coverage_discrepancies.csv`. All rows used by admitted claims must pass canonical slice checks and case scope.

## 7. P3 — Constrained repair output and regression testing

### 7.1 Family schemas and compact evidence aliases

Use existing family enum names from `FAMILY_SUBTYPES`: bells `bell_object`, `ringing_sound`, `bell_setting`; flowers `botanical_flower`, `garden_setting`; birds `avian_creature`, `avian_vocalization`, `flight`, `nesting`, `plumage`; plus `Uncertain` for each. Acoustic enums: `actual`, `imagined_recalled`, `explicitly_silenced_absent`, `unspecified`, `not_applicable`, `uncertain`; flowers restrict to `not_applicable` or `uncertain`. Preserve substantive codebook definitions. Provide case-local short aliases E01, E02… assigned deterministically by sorted canonical spans; map them to the existing immutable evidence IDs. Include only the aliases available in that request. For a request with no verified evidence, constrain ID lists to empty arrays and forbid supported claims (or require new Stage A evidence). Never use an empty enum, which is invalid JSON Schema. Distinguish scope-specific aliases from original historical IDs and never translate across cases.

```python
from copy import deepcopy

def make_alias_map(registry):
    ordered = sorted(registry, key=lambda x: (x['start_char'], x['end_char'], x['evidence_id']))
    return {f'E{i:02d}': x['evidence_id'] for i, x in enumerate(ordered, 1)}


def constrained_schema(base, family, allowed_subtypes, aliases):
    schema = deepcopy(base)
    schema['properties']['subtypes']['items'] = {'enum': sorted(allowed_subtypes[family])}
    if family == 'flowers':
        schema['properties']['acoustic_statuses']['items'] = {'enum': ['not_applicable', 'uncertain']}
    arrays = [schema['properties']['presence_evidence_ids']]
    arrays += [schema['$defs'][kind]['properties']['evidence_ids']
               for kind in ('theme', 'function', 'link')]
    if aliases:
        for item in arrays:
            item['items'] = {'enum': list(aliases)}
    else:
        schema['properties']['presence_evidence_ids']['maxItems'] = 0
        for field in ('literary_themes', 'symbolic_functions', 'motif_theme_links'):
            schema['properties'][field]['maxItems'] = 0
    return schema
```

Test actual structured-output compatibility with the pinned Ollama runtime. Keep independent validators even if generation is constrained. For repair requests targeting a single field or claim, use a minimal task-specific schema instead of rewriting the full record. If the task needs whole-poem context, supply it (or explicitly report partial). Codebook + addendum must be included in every actual request; hash the rendered prompt/schema/alias map and payload. Keep common family-independent instructions; only approved family scope/enums differ.

### 7.2 Offline tests (required before any GPU work)

Retain existing 20 v3 tests, add the following regression tests using synthetic examples or exposed smoke material only. Do not expose the masked cases or review keys.

| Test | Expected behavior |
|---|---|
| Saved first response and rejected retry have different errors | Each attempt independently validated; no misattribution |
| Otherwise valid whole-poem Absent + wrong function status | Normalize dependent field; preserve absence and audit |
| Absent + partial window / local Uncertain / local Present | Reject absence, preserve conflict |
| Absent with positive focal claim | Do not normalize into a clean negative |
| Absent with valid independent theme | Theme preserved |
| Uncertain with focal function | Preserve uncertainty, function conditional/unadmitted |
| Present with valid presence, invalid subtype | Presence survives; subtype unresolved |
| Present with valid presence, invalid unrelated claim ID | Presence survives; bad claim rejected |
| Present with unknown-only presence IDs | Unresolved; no guessed IDs |
| Two valid functions + one rejected function | Two survive; partial assessment |
| All functions rejected | Uncertain, never None_supported |
| Complete incidental motif, explicit no function | None_supported can survive |
| None_supported with insufficient scope | Uncertain; preserve original |
| Local positive with partial whole-poem coverage | Presence may survive; global extent unknown |
| Duplicate unordered categories | Lossless normalized set, logged |
| Cross-family subtype / floral acoustic mismatch | Field-level disposition |
| Unknown theme ID / duplicate ambiguous theme ID | Dependent link rejected |
| Alias round trip / wrong case or stale alias | Exact restoration / rejected |
| Empty registry in constrained schema | No valid ID citations or supported claims |
| Actual payload gap, failed window, truncated response | Technical coverage false/unknown |
| Slash not representing real source line break | Reject; no case change |
| Repeated canonical quote without unique location | Ambiguous |
| All 120 cases incl. null responses | Key set preserved, denominator fixed |
| Idempotent replay and stable hashes | Two offline runs identical except declared timestamps |
| Reader metadata/key separation | No private key or reader judgment in remote bundle |

Run tests in the existing isolated environment; use `pytest` or existing unittest convention. New scripts should resolve their protocol root explicitly, not assume a fixed number of parent directories (the archived runner uses `Path(__file__).resolve().parents[4]`, which can fail when extracted into a shallower directory). Pin requirements and store test output. A passing unit suite alone does not establish literary feasibility.

## 8. P4 — Offline replay and repair queue

Implement new `scripts/replay_v31.py` with no network client. Proposed CLI (to implement, not an existing command):

```bash
python scripts/replay_v31.py \
  --source /path/three_motif_harmonization_v3 \
  --out /path/three_motif_harmonization_v3_1/02_offline \
  --strict-provenance
```

Apply the same frozen selection, normalization and admission rules to **all 120 cases**, including the previously admitted 75. New rules can also downgrade a previously admitted but inadequate global negative/None_supported; report this honestly. First reproduce v3 baseline, then process v3.1 offline. Preserve raw judgments and record reasons for each change. Reconcile case-specific transitions, not aggregate Stage A counts alone. Separate counts of unique cases, dimensions, claims, verified spans and raw candidate rows. Maintain one disposition per input and one per original claim. Include stage provenance for every recovered item.

Create `repair_queue.jsonl` only after offline results. One entry per case/scope, grouping errors that can be addressed in one request. Required fields:

```
case_id, input_sha256, parent_attempt_sha256, family, repair_type,
requested_dimensions, invalid_claim_ids, reason_codes, scope_segment_ids,
registry_hash, allowed_aliases, coverage_flags, priority,
max_attempts, protocol_signature, status
```

Do not include sampling strata, authors, historical dates, model affinity scores or human assessments in the remote payload. Keep case/stratum mapping locally. Choose repairs by failure reason, never by a desired number of positives/functions or a desire to increase flower yield. Apply the same eligibility rules across families. Priority:

| Priority | Repair type | Scope |
|---|---|---|
| 1 | Missing/invalid focal evidence, presence conflict, unreconstructed Stage B | Presence and evidence selection; failed windows only where possible |
| 2 | Invalid subtype/expression/extent/significance | Only missing or inconsistent dimensions; use complete scope where needed |
| 3 | Unknown evidence ID or theme dependency in an existing claim | Reassess the original claim with allowed references; no fabricated matches |
| 4 | Invalid exhaustive function assessment | Reassess when coverage adequate; otherwise remain uncertain |

An explicit, valid Uncertain or None_supported is not an error requiring another attempt. Do not repair all flower cases simply because they have fewer functions. If a literary assessment has no valid function proposal and adequate coverage, leave the negative result intact. The five unsupported Stage A positives, two null saved responses and 45 old quarantines are diagnostic starting points, not necessarily final queue size.

Report raw model presence, admitted presence, unresolved/technical outcomes, every dimension's coverage, proposed/retained/rejected function counts, and transitions by family, period and retrieval stratum. Preserve all 120 denominators. The `neither` stratum (15/24 previously quarantined) must remain represented; it is not a known negative population. The four-period boundaries stay 1798–1839, 1840–1869, 1870–1899, 1900–1929. No reselection based on results.

**Offline gate:** source/attempt reconstruction reconciled; zero dangling admitted references; zero unsupported global negatives; no false None_supported due to rejected claims; all 120 dispositions; repeat run deterministic. If repair queue is empty, skip P5.

## 9. P5 — Bounded remote GPU repair

### 9.1 Deployment

Reuse verified remote RTX 5060 Ti environment, Docker/NVIDIA runtime and pinned Qwen2.5 14B digest from `run_manifest.json`:

```
7cdf5a0187d5c58cc5d369b255592f7841d1c4696d45a8c8a9489440385b22f6
```

Keep temperature 0, seed 1798, `num_ctx=16384`, one worker, same quantization, model residency and no smaller-model fallback. The old one-worker six-case benchmark was 197.38 seconds versus 180.41 for two workers, with one extent discrepancy. No new concurrency experiment is needed. Do not expose an unauthenticated Ollama endpoint on a public network. Prefer executing the repair runner on the remote host, or SSH tunnel to a loopback-bound service. Verify actual `ollama ps` GPU offload and model digest at startup; save actual runtime, container image digest and hardware information.

Build an immutable repair bundle with codebook/addendum, repair prompts and schemas, scripts, opaque case IDs and only required canonical text/segments and evidence registries. Verify complete SHA-256 manifest on both machines, validate actual rendered request hashes. Copy using your existing secure SSH account (replace placeholders):

```bash
# Local: package only the reviewed model-side input directory.
# Generate SHA256SUMS over the files before adding SHA256SUMS itself.
(cd repair_bundle && sha256sum -c SHA256SUMS)
rsync -av --checksum repair_bundle/ user@remote:/path/v31_repair_bundle/
ssh user@remote 'cd /path/v31_repair_bundle && sha256sum -c SHA256SUMS && ollama ps'
```

Do not transfer blind review keys, completed reader judgments or the whole corpus. Use a new isolated versioned workspace; no stale scripts or previous prompt variants. On the GPU, smoke-test at most six exposed cases covering actual negative, uncertain, positive, alias, invalid subtype and function failure pathways. Include at least one incidental control; confirm it can return no function. Existing synthetic smoke controls can be reused. Do not inspect or tune to masked common cases or family output rates. If the smoke exposes a material literary protocol change, stop and follow Section 9.3.

### 9.2 Execute repairs and resume

Implement `run_v31_repairs.py` by extending the archived Ollama client, atomic checkpoint writer, `build_request` and exact evidence verification. Proposed commands (new script/arguments to implement):

```bash
python scripts/run_v31_repairs.py --bundle repair_bundle \
  --base-url http://127.0.0.1:11434 --workers 1 \
  --out gpu_repair_output
# Resume ONLY with identical bundle and protocol signatures:
python scripts/run_v31_repairs.py --bundle repair_bundle \
  --base-url http://127.0.0.1:11434 --workers 1 \
  --out gpu_repair_output --resume
```

Use one semantic repair attempt per unresolved case/scope; where new presence evidence is necessary, one Stage A evidence request followed by one interpretation request, with one bounded transport retry if needed. Limit the total to at most two substantive new requests per affected case, excluding one documented technical retry; if a long poem requires additional windows, declare a separate cap before execution or preserve partial coverage. These are proposed workload limits, not optimal statistical thresholds. Keep existing complete evidence/claims unchanged unless their dependency changes. If presence flips or becomes unresolved, invalidate dependent focal fields and revalidate all claims. A repaired link may not reference a rejected theme; a new quote must pass deterministic verification before use. Never rewrite unrequested dimensions or harvest alternative interpretations after repeated failures. No reader labels in prompts.

Persist attempts and case records atomically, with parent raw hash, queue entry ID, source scope, alias map and actual request/response. On resume skip only completed compatible work; abort on hash mismatch. No silent CPU fallback, model substitution or repeated unrestricted generation. Export `repair_attempts`, `repair_results.jsonl`, `repair_dispositions.csv`, `run_manifest.json`, `timing.csv`, `output_checksums.sha256`. Transfer back and verify hashes. Merge locally with a deterministic dependency-aware rule: original valid fields retained, authorized repaired fields replace only matching target scope, unresolved remain unresolved. Report before/after for all affected dimensions and claims.

### 9.3 Comparability decision: targeted versus full rerun

The main result should be the **uniform offline replay** of all 120 using the same original v3 predictions and new admission rules. Targeted inference is a second, explicitly adaptive feasibility layer, not identical one-shot predictions. Report original v3, offline v3.1, and post-repair v3.1 separately, including repair rate by family/stratum. Dynamic aliases and constrained schemas alter generation behavior; do not present repaired results as if all 120 were generated by identical one-shot v3.1 prompts.

If a substantive change to codebook definitions, focal criteria, context-window policy, model or interpretation prompt is required, freeze the new protocol and reprocess the entire same 120-case panel under that protocol, after exposed smoke tests. If a strictly uniform generative experiment is necessary for the final comparative claim, also prefer that full run instead of pooling adaptively repaired records. The prior 43 min 20 sec is summed server processing for v3; not a promise about the next run. A full rerun is now practical but is an explicit methodological decision, not a default. Allow at most one such full rerun in this closure cycle. If it still fails literary feasibility, narrow the automation claim rather than start v3.2/v4 development.

## 10. P6 — Literary review (start immediately, independent of compute)

Use `05_literary_review/round1_form.csv`, `round2_form.csv`, `reader_evidence_ledger.csv`, `reader_instructions_v3.md` and `review_status.json`. The existing 48-case panel is 16 per family, one per historical-period × stratum cell, same poem–family keys in two differently ordered rounds. The archive has **0/48 completed assessments in either round**. The researcher is the default reader, not an LLM. Keep all model outputs, private sample mappings, individual case identities beyond the masked text, and provisional crosswalks away from the reader. Record familiarity and any remembered model judgments; the researcher is not automatically independent of prior development exposure. No new annotations should be fabricated. If the researcher has seen common-panel outputs, disclose it and treat affected cases as nonblind rather than claim independence.

Round 1: independently read complete poem and focal family using unchanged base codebook + v3 addendum. Record presence, subtypes, acoustic status, expression, extent, significance, themes, relationships, functions, evidence quotes and segment IDs, rationale, alternative, uncertainty and coverage. Preserve `[]` for explicitly assessed no functions, blank for missing/unassessed, explicit Uncertain for ambiguity. For each function, capture separate supporting quotations and context. Use reader evidence ledger (not model evidence IDs). Verify canonical quotes/offsets after lock; correct only transcription with logged source check and do not change locked interpretations. Lock actual timestamp UTC, codebook hash, form/evidence hashes and reviewer pseudonym. Round 2: start at least 14 days after the actual completed Round 1 lock, with new case order/IDs; no first answers or model outputs. Lock again. The 14-day interval cannot be replaced by two immediate rounds. Keep crosswalk and private join key sealed until both rounds locked. If a second reader is available, use a balanced subset independently; report inter-rater separately from intra-rater. Legacy 28 principal-family review cases are historical development material; explicitly archive/defer them rather than claim they were completed or silently add them to the common denominators. The comparable 48-case panel is the essential closure target.

### 10.1 Agreement calculations and literary function crosswalk

Once both rounds and model outputs are frozen, map reader keys locally. Report three model comparisons: original v3, uniform offline v3.1, and adaptive post-repair v3.1 (if used). Report Round 1 vs Round 2 separately. Keep 48 cases in the accounting. For presence produce 3×3 paired matrix on usable judgments (Present/Absent/Uncertain); extend with unresolved, invalid/missing counts outside the matrix, include coverage denominator and exact agreement. Report determinate-only binary agreement/precision/recall against reader **only with sample-specific denominators**; enriched sample not a population estimate. Uncertain is a real category, invalid and missing are not negative. For expression, extent, significance, subtypes and acoustics, compare only paired applicable assessments (usually shared positives), give denominator and disagreement patterns. Report raw agreement and optionally Cohen kappa where class support permits; no automatic kappa gate and no forced equivalence of disagreement with error in interpretive fields.

Themes and functions are different open-label sets. Construct a crosswalk from actual judgments after lock, by literary meaning, not by similar words alone or target facet label. Preserve original label, contextual rationale, passage, mapping justification, `ambiguous/unmapped` status. Where possible have a second reader review mapping. Do not merge mourning/remembrance/mortality indiscriminately. Retain family-specific categories and multiple plausible functions. On paired complete assessments, compute set intersection/union Jaccard with both-empty tracked separately. `None_supported` vs missing or uncertain must remain distinct; do not award agreement for two unassessed empty lists. For each admitted model function on reviewed positives, record reader support/contestation/uncertainty, plus reader-supported functions missed by model. Qualitative close reading of disagreements is essential: literal/figurative ambiguity, acoustic versus non-acoustic, local versus central, generic theme versus focal function, lost evidence and author recognition. No crosswalk to equalize family distributions.

```python
from collections import Counter

def paired_presence(rows):
    allowed = {'Present', 'Absent', 'Uncertain'}
    pairs = Counter(); unavailable = Counter()
    for r in rows:
        x, y = r['reader_presence'], r['model_admitted_presence']
        if x in allowed and y in allowed:
            pairs[x, y] += 1
        else:
            unavailable[(x or 'Missing', y or 'Unresolved')] += 1
    n = sum(pairs.values())
    return {'paired_n': n, 'all_n': len(rows), 'matrix': pairs,
            'exact_agreement': sum(v for (x,y),v in pairs.items() if x == y)/n if n else None,
            'unavailable': unavailable}
```

Use serializable table exports rather than directly serializing tuple-key dictionaries. Include each family/stratum support count; 16 cases per family is a feasibility check, not power for H4. Do not use these 48 to tune prompts after labels are revealed and then call the same results held-out accuracy. Future research must use separate author-held-out samples and prospective rules.

**Human gate:** actual locks and verified evidence, meaningful consistency and documented disagreements. If completion is impossible, explicitly choose exploratory/researcher-led conditional scope; no independently validated or delayed-agreement claim. If presence support is weak, restrict to explicit passage-based retrieval; if function support is weak or ambiguous, use researcher-led contextual interpretation. Do not set a quota for functions per family. To claim automated symbolic-function feasibility across all three, require actual contextually supported function examples in each and report uncertainty and support rates. A lack of floral proposals or reader support is a finding about feasibility, not a reason to force interpretations.

## 11. P7 — Historical and reporting closure

Complete bounded existing 24-case audit using `06_historical/date_audit_24_cases_public.csv` and `date_audit_existing_findings.md`; distinguish source witness, first publication, composition and version-specific publication. Verify relevant edition/text match; date conflict and translation status explicit. No need to verify all 12,123 poems. Keep original English composition as principal eligibility rule; translations separate. Sourced dates drive later research; operational corpus dates remain exploratory sampling variables. Do not move locked cases between strata after dating. A case unresolved for historical analysis may still contribute to methodological feasibility. Record source URL/bibliographic reference, evidence type, version match, confidence and adjudication; unknown remains unknown, no guesses. Distinguish author labels from unique individual authors; preserve provenance gaps for research phase. D-ETM common panel coverage is already computed: 38 bells, 39 flowers, 35 birds, 112/120 total. No missing-as-zero or further D-ETM run. Preserve corpus counts and three-family retrieval baseline: 989 / 3,747 / 3,273 lexical candidates; 8,009 pairs across 5,581 distinct poems; direct occurrence recurrence in eligible multi-segment poems 200/849, 1,022/2,765, 682/2,271; candidate rates are not validated motif prevalence.

Correct stale `07_readiness/proposal_revision_brief.md` statement on forced incidental-control functions: frozen smoke reports none for the three incidental controls; do not infer accuracy from that result. In `06_historical/historical_readiness.md` remove superseded instructions saying D-ETM join outstanding; retain completed availability counts. Verify core bibliography metadata/claims using actual source records, record unresolved references. Use authentic examples from exposed development material or locked literary review (3–4 per family if suitable; never require manufactured examples or disclose masked excerpts early). Contextualize interpretations and distinguish actual historical date evidence from conjecture. Keep proposal concise, literary-centered, with no internal drafting logs. No glossary reintroduction. Update work plan to reflect completed feasibility, remaining independent validation and historical sourcing in the research phase.

## 12. P8 — Reporting and claim-specific readiness

Produce one consolidated result table with columns for Bells, Flowers, Birds and total, separately for original v3, uniform offline v3.1, and optional post-repair results:

| Measurement | Denominator / interpretation |
|---|---|
| Cases selected, parseable, technical failures | 40 per family, 120 total |
| Raw model Present/Absent/Uncertain/invalid | All selected; Stage A and B separate |
| Admitted presence, unresolved presence | All selected; include abstentions |
| Presence evidence supported by reader | Reviewed cases, eligible paired subset; counts |
| Subtypes/expression/extent/significance usable | Both all selected and admitted positives |
| Acoustic assessment usable | Relevant bell/bird positive cases; flowers N/A |
| Functions proposed/retained/rejected | Individual claims separately from number of positive cases |
| Function status Supported_proposal / None_supported / Uncertain / Not_assessed | Explicit denominators, coverage, incomplete assessments |
| Reader-supported/contested model function proposals | Actual reviewed proposals; never treat unreviewed as supported |
| Repair attempts and transitions | Per family/stratum, technical versus model repairs |
| Quarantine or unresolved rate | All selected, not just successful outputs |
| First/delayed review coverage and agreement | 16 per family plus paired eligible denominators |

Map eligibility to research questions: H1/H5 need reliable motif presence and explicit retrieval comparisons, not function classification; H2 needs supported extent and coverage; H3 needs grounded themes and focal links; H4 needs meaningful function evidence and sourced historical eligibility, and sufficient research-phase sampling. A case can be usable for one hypothesis but not another. The common 120 panel is enriched, with fixed strata; do not estimate population prevalence or run definitive diachronic significance tests using its raw positive rates. Report selection bias: compare usability/missingness across all family × stratum cells and periods; do not assume missing at random. Record raw and admitted distributions; do not interpret changes in admission as model accuracy improvements.

### Acceptance matrix

| Gate | Acceptance criteria | Failure handling |
|---|---|---|
| G0 — Provenance | 120 exact locked case keys, validated attempt lineage and signatures, all hashes; no superseded run | Stop processing until corrected |
| G1 — Deterministic admission | All regression tests pass; same rules replayed across all 120; no dangling IDs, unsupported global absence or false None_supported; audit trails | Repair validator offline; no GPU until pass |
| G2 — Evidence | 100% of admitted spans exact canonical source slices; ambiguous/unmatched explicitly retained outside admitted registry | Reject affected spans/claims only; unresolved where necessary |
| G3 — Comparative execution | Common model/protocol for original panel; targeted adaptations logged and reported separately; no unequal family tuning | Restrict comparisons to common replay or perform one frozen full run |
| G4 — Completeness | Every case and original claim has disposition; all dimensions and denominators reported; unresolved allowed | Correct reporting; no artificial target admission percentage |
| G5 — Literary feasibility | Completed locked masked reader rounds; contextual support, uncertainty and cross-family coverage documented | Conditional research design; researcher-led interpretation if automatic functions weak; no human-validation claim if review absent |
| G6 — Historical/proposal | Bounded audit and explicit unresolved decisions; D-ETM intersection corrected; bibliography and scope consistent | Restrict date-verified claims; complete research-phase source verification later |
| G7 — Closure | Claim-specific decision and immutable reproducible package | Stop development; revise proposal according to evidence |

**Final decisions:** GO for common retrieval/engineering if G0–G4 pass. GO for model-assisted symbolic interpretation only with adequate G5 support; no automatic population-level accuracy claim. Qualified GO for researcher-led symbolic interpretation if model functions weak or uneven. If human review not completed, proposal can honestly describe exploratory retrieval and a planned validation dependency, but cannot claim completed literary harmonization. Historical conclusions require research-phase verified populations and appropriate inference, not merely a successful bounded audit. No acceptance condition demands more floral functions, equal rates or a particular historical trend. Avoid inventing a numerical accuracy threshold on a tiny development panel.

## 13. Deliverables for the next review

Suggested compact directory structure (include machine-readable files, not merely prose; archive all raw attempts or reference their immutable archived parent with hashes):

```text
three_motif_harmonization_v3_1/
  FINAL_V31_SUMMARY.md
  manifest.json
  SHA256SUMS
  00_provenance/
    source_integrity.json
    attempt_lineage.jsonl
    diagnostic_reconciliation.csv
    baseline_reproduced.json
  01_protocol/
    admission_policy_v31.md
    dimension_schema.json
    repair_prompt_templates/
    test_results.txt
    protocol_signature.json
  02_offline/
    case_dispositions.csv
    annotations_dimensionwise.jsonl
    claim_dispositions.jsonl
    normalization_log.jsonl
    coverage_v31.csv
    coverage_discrepancies.csv
    evidence_registry_v31.jsonl
    evidence_ledger_v31.jsonl
    repair_queue.jsonl
    offline_summary.json
  03_gpu_repair/                 # optional; reason if skipped
    bundle_manifest.json
    run_manifest.json
    repair_attempts/
    repair_results.jsonl
    repair_dispositions.csv
    timing.csv
    output_checksums.sha256
  04_comparison/
    final_annotations.jsonl
    v3_offline_repaired_transitions.csv
    dimension_coverage_by_family_period_stratum.csv
    function_dispositions.csv
    comparative_feasibility_table.csv
    unresolved_register.csv
  05_literary_review/            # keep keys private; export after locks
    round1_completed.csv
    round2_completed.csv
    reader_evidence_ledger.csv
    reader_lock_manifest.json
    agreement_by_dimension.csv
    presence_confusion_matrices.csv
    literary_theme_function_crosswalk.csv
    disagreement_summary.md
  06_historical/
    date_audit_adjudicated.csv
    historical_readiness.md
    bibliography_check.csv
    proposal_claim_register.csv
  07_readiness/
    acceptance_matrix.md
    final_readiness_decision.md
    proposal_revision_brief.md
  scripts/
    replay_v31.py
    validate_v31.py
    run_v31_repairs.py
    report_v31.py
    test_v31.py
```

Do not include blank reader forms disguised as completed. If review still pending, provide status and reason instead of empty metrics. Do not send private review keys to inference host or reviewer. When sharing a review archive before locks, omit private join keys and identifiable model/reader disagreements from user-facing report. Save the full source plus derived outputs with stable hashes. Include actual commands, versions, runtime, skipped work and deviations in `FINAL_V31_SUMMARY.md`.

## 14. Practical execution checklist

- [ ] P0: verify archive and sample; reconstruct attempt-specific errors and select raw responses by fixed rule.
- [ ] P1: implement dimension dispositions, dependent-state normalization and claim dependencies.
- [ ] P2: recompute real coverage/evidence flags and strict absence/None_supported rules.
- [ ] P3: build constrained repair schemas and evidence aliases; pass old and new regression tests.
- [ ] P4: replay all 120 offline, including admitted cases; reconcile counts and construct bounded repair queue.
- [ ] P5: if necessary, smoke-test and execute only authorized repairs on remote GPU; export and verify; merge without overwriting originals.
- [ ] P6: independently complete masked 48-case Round 1; lock; wait actual 14-day interval; complete Round 2; lock before any join or comparison.
- [ ] P6: after locks, compare original/offline/repaired predictions separately; create literary crosswalk and review disagreements.
- [ ] P7: adjudicate bounded dates, correct stale reports, confirm source citations and eligibility; prepare authentic examples.
- [ ] P8: finalize claim-level acceptance and one consolidated proposal revision brief. Close pre-research without new pipeline redesign.

**Execution limits:** all 120 cases replayed offline; at most one bounded targeted repair campaign (or one uniform full rerun if necessary), no larger-model fallback, no new retrieval/taxonomy experiments. Human review and historical audit can proceed while the remote machine works. The existing bridge is optional. Neither favorable findings nor equal family distributions are required.

## 15. What has been verified and what is still to execute

This plan is grounded in the actual v3 archive, runner code, frozen schemas, per-case outputs, reader instructions, and the preceding review. In preparing it, the saved annotation states were independently counted and the archived semantic validator was replayed against all 118 non-null stored records, revealing ten diagnostic-list mismatches and ten sole recomputed absence-state errors. The earlier recorded-error count of eleven is retained as historical, not a recovery guarantee. The code snippets and new CLI commands are proposed implementation patterns, not a fully implemented or tested v3.1 runner. No remote access, new Qwen inference, source-corpus reconstruction, human annotation, date adjudication or final admission repair was performed in this drafting step.

**Next review:** return the completed v3.1 package. The key decision will be whether the common procedure yields interpretable, accurately qualified evidence across all three families, or should be used for retrieval with researcher-led symbolic interpretation. Either evidence-based outcome permits closure; neither justifies another endless implementation cycle.
