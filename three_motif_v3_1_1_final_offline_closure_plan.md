# Three-motif v3.1.1 — final offline correction and closure plan

**Scope:** Bells and Chimes; Flowers and Gardens; Birds and Birdsong.  
**Input:** `three_motif_harmonization_v3_1_outputs.zip` and the frozen `three_motif_harmonization_v3_outputs.zip`.  
**Decision:** qualified GO for evidence-grounded retrieval and researcher-led literary interpretation; no claim of independently validated automatic symbolic interpretation.  
**Execution budget:** zero new LLM requests, zero GPU time, no model retraining, no corpus or sample changes. All engineering steps run locally. The masked reader study is a separate human activity, not an engineering test.

## 1. Objective and stopping rule

Complete the small corrections identified in the v3.1 review. Preserve the successful common Qwen2.5 14B experiment and the five bounded targeted repairs. Do not optimize function yield, force agreement between motif families, resolve genuine uncertainty by repeated model calls, or begin another comprehensive pre-research cycle. Once the corrected offline outputs pass the invariant checks and their limitations are documented, close computational pre-research and revise the proposal. Literary validation may be completed in parallel or explicitly scheduled as research-phase work; it is required before stronger interpretive accuracy claims, not before submitting a qualified researcher-led proposal.

The patch is a versioned **admission/reporting correction**, not a new annotation model or a new inference protocol. Distinguish the uniform offline replay (principal comparative result) from the adaptive repaired result (supplementary feasibility result). Do not pool these as independent samples. Technical admission verifies consistency and textual references; it does not establish literary relevance.

### Source-grounded baseline

Rechecked both annotation files, coverage CSV, executable policy, replay, merge, validation, reporting and smoke scripts in the v3.1 archive. No new model inference was run when preparing this plan.

| Quantity | Uniform offline v3.1 | Post-repair v3.1 |
|---|---:|---:|
| Selected poem–family pairs | 120 | 120 |
| Present, admitted | 79 | 82 |
| Absent, admitted | 16 | 16 |
| Unresolved presence | 25 | 22 |
| Technical failure | 0 | 0 |
| Fully admitted (old, erroneous case-level rule) | 71 | 71 |
| Partially admitted (old rule) | 24 | 27 |
| Retained function proposals | 30 | 31 |
| Cases with at least one retained function | 27 | 28 |
| Complete function assessments | 72 | 72 |
| None_supported (old gate) | 46 | 46 |
| Fully admitted cases with unresolved dimensions | 7 | 7 |
| None_supported with incomplete evidence verification | 4 | 4 |

The four questionable `None_supported` cases comprise three floral and one avian case in both versions. The seven case-status defects occur in both versions. The groups may overlap; never add error counts as if they were distinct cases. The source archive also contains 198 baseline verified registry rows, six new repair spans, five queued cases and ten repair requests. There are 48 locked masked reader cases; zero assessments are supplied. The original 65 regression tests (45 v3.1 + 20 v3) passed the previous review; rerun them rather than assume they still pass.

**Additional bounded issue discovered while preparing this plan:** the acoustic branch in `replay_v31.py` admits some values from the generic acoustic enum even for flowers or admitted absences. In the final dataset, three floral positives have an admitted non-floral acoustic classification (unspecified, actual, or actual/imagined_recalled), and twelve admitted negative bell/bird cases have an admitted acoustic classification. This also affects the denominator quoted in the previous review: the correct eligible population for a bell/bird acoustic-status assessment is 23 + 31 = 54 admitted positive bell/bird cases, not 57. There are 51 of those 54 with an admitted status under the existing classification, and three unresolved. This is not a birdsong prevalence estimate; a valid status can be `not_applicable` or `unspecified`. Correct this dependency in the same offline patch, preserving the original raw responses.

## 2. Work packages and dependencies

| ID | Work | Required outputs | Dependency |
|---|---|---|---|
| C0 | Freeze source archives and reproduce baseline | source hashes, baseline counts | none |
| C1 | Correct dependent dimension states, function gate and case disposition | shared closure helper, audit log | C0 |
| C2 | Apply identical correction to both complete panels; strengthen validator | corrected records, strict audit | C1 |
| C3 | Correct smoke payload construction and replay archived responses | semantic smoke audit, deterministic tests | C1 |
| C4 | Rebuild summaries, tables, manifests and readiness documents | immutable offline summary and separate post-repair summary | C2–C3 |
| C5 | Complete masked literary review and document historical/bibliographic limitations | reader lock status, eventual agreement analysis | parallel, independent |
| C6 | Final review package and stopping decision | new archive, readiness matrix, proposal revision brief | C4, documented C5 status |

C0–C4 and C6 are entirely local. C5 may proceed concurrently; do not send model outputs or private sample keys to the reader. No remote GPU workload is required. The previous five targeted repairs remain final; the two unresolved repairs remain unresolved.

## 3. C0 — preserve sources and reproduce the current results

Create a new sibling output root, for example `three_motif_harmonization_v3_1_1`. Keep both source ZIPs and extracted directories immutable. Verify outer ZIP SHA-256 hashes, and each internal manifest against the extracted bytes (the previous audit reported 139 v3.1 checksum entries and 1,178 v3 entries). Do not modify archived scripts or `SHA256SUMS` in place. Exclude generated Python caches from the new derived artifact manifest; do not quietly omit any other file. Record source paths, hashes, software versions and the precise new policy version.

Suggested local commands (adapt the workspace path):

```bash
export WORK=/path/to/workspace/hidden_motifs/runs
export V3="$WORK/three_motif_harmonization_v3"
export V31="$WORK/three_motif_harmonization_v3_1"
export PATCH="$WORK/three_motif_harmonization_v3_1_1"
(cd "$V3" && sha256sum -c SHA256SUMS)
(cd "$V31" && sha256sum -c SHA256SUMS)
python "$V31/scripts/test_v31.py"
python "$V3/scripts/test_v3_runner.py"
python "$V31/scripts/replay_v31.py" --source "$V3" \
  --out /tmp/v31_closure_baseline --strict-provenance
```

The archived `02_offline/offline_summary.json` was updated after GPU repair, so it is not byte-identical to a fresh replay. Compare semantic baseline counts and the other deterministic outputs rather than asserting all old files are identical. Preserve that historical file exactly; the fresh replay is the uncontaminated uniform summary. Verify 120 unique case keys, 40 cases per family, 48 family×period×stratum cells, and the original input/sample hashes. Use opaque case IDs locally; do not export poem identities or reveal the masked sample crosswalk in the public summary.

Files used in the closure:

- `02_offline/annotations_dimensionwise.jsonl`, `claim_dispositions.jsonl`, `coverage_v31.csv`, `evidence_registry_v31.jsonl`, `normalization_log.jsonl`, `repair_queue.jsonl`.
- `04_comparison/final_annotations.jsonl` and existing transition tables.
- `03_gpu_repair/repair_evidence_registry.jsonl`, `repair_claim_dispositions.jsonl`, `remote_output/repair_results.jsonl` and original request/response logs.
- `scripts/replay_v31.py`, `merge_v31_repairs.py`, `validate_v31.py`, `report_v31.py`, `v31_policy.py`, `smoke_v31.py`, `smoke_v31_targeted.py`.
- `01_protocol/admission_policy_v31.md`, `dimension_schema.json`, `protocol_signature.json`; reader status and instructions in `05_literary_review`; historical and readiness reports in `06_historical` and `07_readiness`.

## 4. C1 — shared finalization policy

Implement a pure function in a new `scripts/closure_policy_v311.py` (or a clearly versioned addition to the common policy), called after initial replay admission **and again after merging the existing repairs**. It must be idempotent on annotation contents and must not touch raw responses, evidence registries, presence values/evidence IDs, selected sample, theme/function/link text, or queue eligibility. Use a single implementation; do not apply one set of rules to the original offline records and another to repaired records. A small standalone overlay applying this function to the two archived annotation files is sufficient for this closure, provided future replay and merge entry points also call it or are explicitly followed by the overlay. The patch output must be reproducible from frozen inputs; manual CSV edits are not sufficient.

### C1.1 — normalize acoustic applicability

The existing acoustic branch uses a generic enum fallback after its floral check. Make applicability a first-order dependency rather than an optional enum check.

| Presence / family | Acoustic policy |
|---|---|
| Admitted Absent, any family | not applicable; no focal sound judgment |
| Flowers, any presence | not applicable to focal floral motif; retain raw values in provenance |
| Admitted Present, bells or birds | validate the recorded status under the shared codebook; preserve uncertainty and non-acoustic status |
| Unresolved presence, bells or birds | unresolved, no definite focal acoustic claim |

For an admitted negative or a floral case, do not delete the raw value from the source. In the derived record, use a canonical `value: ['not_applicable']`, `disposition: 'not_applicable'` and record the before/after field, rule ID and source. For a positive bird or bell, `not_applicable` may be a meaningful answer (e.g. avian imagery without vocalization). It is not evidence of acoustic absence across the whole poem. Keep `unspecified` distinct from `explicitly_silenced_absent`. Mixed statuses may describe different occurrences and are not automatically errors. Do not turn a nonempty list of allowed values into proof of sound; preserve the existing valid statuses and mark an empty/unknown/uncertain-only value unresolved if encountered. No new subtype or acoustic judgment should be invented.

Report separate denominators: all selected pairs; admitted positive pairs; applicable bell/bird positive pairs; admitted acoustic-status assessments; unresolved acoustic assessments. For the post-repair panel the eligible denominator is 54 (23 bells + 31 birds), and the current admitted count within that denominator is 51. Any change to that count should be explained, not optimized. The 28 admitted positive floral cases are outside this denominator. Do not call the admitted acoustic count the number of poems with sound.

### C1.2 — stricter completed `None_supported` assessment

The active gate in `replay_v31.py` uses technical coverage, model-reported coverage and model selection, but omits `evidence_verification_complete`; `validate_v31.py` repeats the omission. For closure use the conservative rule: when a proposed passage fails verification, a `None_supported` assessment is unresolved unless a separate, documented independent whole-poem adjudication establishes adequate interpretation. No such adjudications are supplied, so apply the conservative rule uniformly. Do not reopen model inference or use hand-selected exemptions.

Required conditions for `None_supported/complete`:

1. Admitted Present (not merely an admitted presence disposition).
2. Source interval and technical coverage complete, model-reported coverage complete, evidence selection complete, evidence verification complete, and complete interpretive scope under the frozen procedure.
3. Original model explicitly returned `None_supported`, with zero proposed/retained/lost function claims. Audit the selected response and attempt/claim ledger rather than assume an empty final list means zero proposals.
4. No failed function assessment, conditional claim or missing required evidence disguised as a negative interpretation.

If any condition is not satisfied, keep the positive presence and other valid dimensions; set `function_assessment.value='Uncertain'` and `disposition='unresolved'` and preserve `raw_value`. Record precise failed conditions. In the four currently identified cases this is expected to move the function status from `None_supported` to `Uncertain`. Conditional expectation, if no further failures emerge: `None_supported` 46→42, complete function assessments 72→68, with 30/31 retained proposals unchanged. Recompute the actual result; never hard-code these numbers as the output. The four are the same cases in both versions and should not be counted twice as independent observations.

For an admitted Absent case, functions are `Not_assessed/not_assessed`. For uncertain presence, focal functions cannot be admitted; preserve conditional proposals in the audit ledger, not in the supported-function population. Do not require a function in every positive case. A valid supported proposal can remain partially assessed if coverage is incomplete; do not label it complete merely because the claim references resolve.

### C1.3 — derive case disposition from final dimensions

The existing `fully_admitted` expression in `replay_v31.py` uses raw values, and `merge_v31_repairs.py` partly inherits the original status. Replace both with a common final-state calculation. Define `fully_admitted` explicitly as **all applicable focal assessment dimensions complete**, not an assertion of literary validity. Theme and link claims have their own independent admission counts; rejected individual claims stay in a claim ledger and must not be disguised as completed interpretations.

| Case condition | Derived case disposition |
|---|---|
| Presence technical failure | technical_failure |
| Presence unresolved/invalid/partial, or not definitively Present/Absent | unresolved_presence (retain distinct presence disposition) |
| Admitted Absent, applicable negative gate satisfied; focal fields not applicable, function not assessed | fully_admitted |
| Admitted Present, all required focal dimensions admitted or genuinely not applicable; function assessment complete | fully_admitted |
| Admitted Present, any applicable dimension unresolved/partial/invalid/not assessed | partially_admitted |

Use `not_applicable` only where permitted by the applicability matrix. A positive subtype, expression, extent or significance cannot be excused by a generic not-applicable value. An admitted positive with no proposed function may be fully admitted if `None_supported` is genuinely complete. Do not confuse an empty rejected function array with that outcome. Admitted absences can become fully admitted under the explicit new rule; consequently the net number of fully admitted cases need not simply fall by seven. Report the old-to-new transition matrix and why each changed. If an implementation prefers to keep a separate `fully_assessed_absence` flag, document the mapping and maintain the four original case dispositions for the comparative report.

### Reference implementation sketch

Use actual v3.1 field names (`presence`, `subtypes`, `expression`, `extent`, `significance`, `acoustic_status`, `function_assessment`), not the raw model schema. The following is illustrative; integrate with the existing validators, source response lineage and exact claim ledger.

```python
from copy import deepcopy

CORE = ('subtypes', 'expression', 'extent', 'significance')
COVERAGE_FLAGS = (
    'source_interval_coverage', 'technical_coverage_complete',
    'model_reported_coverage_complete', 'model_selection_complete',
    'evidence_verification_complete',
)


def is_true(x):
    # CSV values are strings; bool('False') is True and is forbidden here.
    return x is True or x == 'True'


def derive_case_disposition(a):
    p = a['presence']
    if p['disposition'] == 'technical_failure':
        return 'technical_failure'
    if p['disposition'] != 'admitted' or p['value'] not in ('Present', 'Absent'):
        return 'unresolved_presence'
    fs = a['function_assessment']
    acoustic = a['acoustic_status']['disposition']
    if p['value'] == 'Absent':
        complete = (all(a[k]['disposition'] == 'not_applicable' for k in CORE)
                    and acoustic == 'not_applicable'
                    and fs['value'] == 'Not_assessed'
                    and fs['disposition'] == 'not_assessed')
    else:
        acoustic_ok = (acoustic == 'not_applicable' if a['family'] == 'flowers'
                       else acoustic == 'admitted')
        complete = (all(a[k]['disposition'] == 'admitted' for k in CORE)
                    and acoustic_ok and fs['disposition'] == 'complete'
                    and fs['value'] in ('Supported_proposal', 'None_supported'))
    return 'fully_admitted' if complete else 'partially_admitted'


def close_record(record, cov, *, proposed_function_count, interpretive_complete):
    a = deepcopy(record)
    p, fs = a['presence'], a['function_assessment']
    events = []
    def replace(key, new, rule, reason):
        old = a[key]
        if old != new:
            events.append({'case_id': a['case_id'], 'field': key,
                           'before': deepcopy(old), 'after': deepcopy(new),
                           'rule_id': rule, 'reason': reason})
            a[key] = new
    positive = p['disposition'] == 'admitted' and p['value'] == 'Present'
    absent = p['disposition'] == 'admitted' and p['value'] == 'Absent'
    if absent or a['family'] == 'flowers':
        replace('acoustic_status', {'value': ['not_applicable'],
                'disposition': 'not_applicable'}, 'acoustic_applicability',
                'absent focal motif or floral family')
    elif not positive:
        replace('acoustic_status', {**a['acoustic_status'],
                'disposition': 'unresolved'}, 'acoustic_presence_dependency',
                'no admitted focal presence')
    # Validate positive acoustic values separately against the frozen enum;
    # retain the actual values and do not turn non-acoustic status into sound.
    if fs['value'] == 'None_supported':
        failed = [k for k in COVERAGE_FLAGS if not is_true(cov.get(k))]
        if not interpretive_complete:
            failed.append('interpretive_scope')
        if not positive:
            failed.append('positive_presence')
        if fs.get('raw_value') != 'None_supported':
            failed.append('original_explicit_none')
        if proposed_function_count != 0 or a['symbolic_functions']:
            failed.append('proposed_or_retained_function')
        if failed:
            replace('function_assessment', {**fs, 'value': 'Uncertain',
                    'disposition': 'unresolved'}, 'conservative_none_gate',
                    '|'.join(failed))
    # Absence and uncertainty must also be checked against dependent fields;
    # the source v3.1 records already have the correct absent function status.
    replace('case_disposition', derive_case_disposition(a),
            'derived_final_disposition', 'final applicable dimension states')
    return a, events
```

Implementation notes: `interpretive_complete` must be derived from the actual selected synthesis response (`interpretive_coverage`) and coverage ledger; do not infer it from a valid JSON response or set it unconditionally. `proposed_function_count` must be obtained from the selected-response claim ledger, including rejected claims, with repair lineage where relevant. The post-repair five records use separate evidence/coverage provenance; never substitute repaired local coverage for the original whole-poem coverage unless the archived request proves that scope. When a needed flag is absent, use unknown/false for the completed-negative gate. If an unexpected record contradicts the assumed invariants, report it and fail the audit, rather than silently fix semantic content. Preserve raw values and source response hashes in a separate closure ledger (the example omits the outer lineage wrapper). Store each event with version, panel (`offline`/`post_repair`), source record hash, coverage hash and reason. No timestamps in deterministic output rows; put run timestamps only in a separate execution manifest.

## 5. C2 — replay and validate both panels offline

Write `scripts/apply_v311_closure.py` (new) with explicit arguments `--source-v31`, `--source-v3`, `--out`, `--strict`. It should read the immutable annotation files and existing ledgers, join one-to-one by opaque `case_id`, call the shared closure helper for each of the 120 offline records and each of the 120 post-repair records, and write corrected copies to a new root. It should not contact an inference endpoint. The two panels have the same sample; 240 records here are two versions of 120 cases, not 240 independent observations.

Preserve the original repair queue and actual responses as historical records. The closure correction must not regenerate or enlarge the queue. If desired, also rerun the patched replay/merge against the original v3 and archived GPU responses in a temporary directory; confirm that their derived output matches the overlay. Do not re-issue the ten calls. The actual executed prompt/model signatures remain v3/v3.1; label only the derived admission policy v3.1.1.

Strengthen `validate_v31.py` in the new root (or create `validate_v311.py`) so that the same checks cover both panels. Existing strict validation of registry spans, stable IDs, absence windows and claim references remains in place. Add:

- Exact case key set, uniqueness, family/sample allocation and all source/response hashes unchanged. No new inference records or queue entries.
- Case disposition equals the function derived from final dimension states; no fully admitted case with an unresolved applicable field; no false completion of a partial function assessment.
- Every admitted absence has adequate coverage and no focal presence evidence, supported function or focal link. All focal dimensions inapplicable; function not assessed. Themes independent of the focal motif remain separately usable.
- Every `None_supported/complete` meets the explicit coverage, original-status and no-lost-proposal conditions. Verify all evidence candidates (not only retained registry entries), and interpretive scope. Test missing flags as failures.
- Floral and admitted-negative acoustic fields not applicable; acoustic denominator equals eligible positive bells/birds only. Unresolved presence has no admitted focal acoustic claim. Validate positive statuses against family scope without requiring sound.
- Focal functions/links require admitted positive presence, nonempty same-case verified evidence IDs and intersection with focal evidence. Links reference an admitted unique theme. Preserve the rationale, alternative and uncertainty requirements. Themes themselves can be admitted independently if supported. Check the final case arrays and claim ledger together; no ledger-only admitted claim with a rejected dependency. Distinguish rejected raw proposals from admitted final claims.
- Scope changes limited to an explicit allowlist (`acoustic_status`, `function_assessment`, `case_disposition`, plus audit provenance); raw annotation arrays and presence values/evidence references invariant. If the strengthened audit reveals a genuine pre-existing claim dependency failure, mark the affected claim unresolved with a logged reason, report the changed count, and keep the rest of the case. Do not silently promote any rejected claim or invent a supporting passage.
- Idempotence: applying the closure to its own output yields the same annotation bytes after canonical serialization and no further changes. Two independent runs from frozen source yield equal deterministic outputs; compare normalized manifests excluding runtime/absolute-path fields.

Expected invariant counts unless an independently documented validation failure requires a conservative downgrade:

| Measure | Uniform | Adaptive |
|---|---:|---:|
| Selected | 120 | 120 |
| Usable presence (Present + Absent admitted) | 95 | 98 |
| Present | 79 | 82 |
| Absent | 16 | 16 |
| Unresolved | 25 | 22 |
| Function proposals | 30 | 31 |
| Cases with proposals | 27 | 28 |
| Actual new GPU requests for this patch | 0 | 0 |

Do not make unchanged counts a target if the evidence contradicts them. No positive outcome should be forced for parity across families. Corrected case-level dispositions and completed-function counts are expected to change.

## 6. C3 — correct smoke harness without rerunning inference

The archived `03_gpu_repair/smoke_bundle/smoke_v31.py` still sets `evidence_selection_complete=bool(registry)` and hard-codes three complete coverage declarations. `smoke_v31_targeted.py` still omits coverage and window observations in the prompt payload. The archived responses are useful as structural compatibility evidence (6/6 general, 3/3 targeted), not proof that these corrected payloads have been tested by Qwen. One general uncertainty fixture returns `Uncertain` with `None_supported`; it should fail the raw semantic test and normalize to a non-completed interpretation under production admission. Do not rewrite that raw output to make the smoke test pass.

### C3.1 — one shared fixture context builder

Add a `fixture_context.jsonl` or explicit fixture fields, using the existing exposed/synthetic cases only. Define factual input coverage, recorded window observations (if available), evidence-selection status, verification completeness and context scope. A synthetic test can have a declared fixture ground state (e.g. completed negative with no evidence candidates), but distinguish it from real model observations. Do not send expected verdicts to the model. Use `unknown` where a historical request did not provide a condition. Both smoke drivers must call the same payload builder or adapter used by the production repair policy, with independently sourced coverage flags, not registry cardinality. Include `window_observations` and coverage values in targeted requests; map field names to the actual prompt template and schema. Keep raw historical bundle unchanged and put corrected smoke code in the new root.

For the long synthetic fixture record actual archived `prompt_eval_count=9021`, output completion, scope and 16,384 context setting. This supports a completed request within the configured budget, not by itself proof that every source passage was assessed. The corrected builder must measure serialized token budget and source-segment coverage, and leave unsupported coverage unknown. Do not claim actual execution of the corrected request.

### C3.2 — replay all nine archived smoke request/response pairs

Verify recorded request and response hashes; decode the base64 bodies; recover the actual prompt and schema from the historical request, not the corrected template. Parse the original response, restore compact aliases to stable IDs only when the recorded mapping is valid, validate against the actual original schema, and evaluate semantic assertions against the frozen codebook/production policy. Use a separate local `audit_v311_smoke_replay.py` with **no network import or API call**. Distinguish four statuses:

| Layer | Output |
|---|---|
| Historical structural test | pass/fail from original response and schema |
| Historical raw semantic test | pass/fail/indeterminate with reason |
| Normalized production-policy test | pass/fail after deterministic correction; preserve raw failure |
| Corrected payload contract test | pass/fail for new builder offline; new inference not executed |

Record `not_tested_by_model` for corrected prompts; unknown historical coverage stays unknown. Include both negative/uncertain fixtures, positive evidence, function claim reassessment, family subtype, incidental imagery, and long-poem scope. Route B was actually exercised by the five production repairs; preserve those records as separate execution evidence. No need to create new LLM smoke requests. If the raw fixture fails a literary expectation, classify it as a limitation, not as a reason to keep tuning or to claim an unperformed successful test. Gate closure on correct handling of the failure and honest reporting, not on favorable raw answers.

### C3.3 — regression tests

Retain the 65 existing tests. Add focused deterministic assertions, preferably in `test_v311_closure.py` and `test_v311_smoke_contract.py`:

| ID | Scenario | Expected result |
|---|---|---|
| T01 | All applicable positive dimensions admitted, complete function proposal | fully_admitted |
| T02 | Raw extent Localized but dimension unresolved | partially_admitted |
| T03 | Function partial or unassessed for positive | partially_admitted |
| T04 | Complete valid absence with not-applicable fields | fully_admitted, no focal assessment |
| T05 | Uncertain or invalid presence | unresolved_presence |
| T06 | Technical failure | technical_failure |
| T07 | False CSV string `False` | not treated as true |
| T08 | None_supported with unverified candidate | Uncertain/unresolved; presence unchanged |
| T09 | None_supported with complete scope and zero proposals | preserved |
| T10 | Rejected function proposals but empty retained list | not None_supported |
| T11 | Missing coverage or selected-response scope | incomplete negative interpretation |
| T12 | Floral positive with actual acoustic status | not applicable, raw retained |
| T13 | Admitted absent with acoustic value | not applicable, raw retained |
| T14 | Avian positive without birdsong | valid non-acoustic/unspecified status retained |
| T15 | Unresolved presence with acoustic status | no admitted focal acoustic value |
| T16 | Valid function references but partial assessment | not falsely complete |
| T17 | Link to absent theme ID or unrelated case evidence | rejected, logged, independent presence preserved |
| T18 | Empty registry, successful negative selection | complete selection can be true |
| T19 | Empty registry, failed selection/verification | distinguish from successful negative |
| T20 | Targeted builder missing coverage/windows | contract failure |
| T21 | Archived uncertainty plus None_supported | raw semantic failure, normalized not complete |
| T22 | Long request under token budget but source scope unproven | coverage not asserted |
| T23 | Same case finalized offline and after repair | identical applicability policy |
| T24 | Two successive finalizations | idempotent; no new normalization changes |
| T25 | Missing/duplicate locked case or changed evidence IDs | fail closure audit |
| T26 | Report generated twice | deterministic summary bytes; source summaries immutable |

Tests should import the same finalization helper and payload builder used in the derived pipeline; do not implement simplified logic exclusively in the test harness. Tests should run without a GPU or Ollama service. The smoke replay output must report the raw semantic failure even when the corrected policy handles it correctly.

## 7. C4 — regenerate tables and documentation

### C4.1 Separate immutable offline and post-repair reports

`02_offline/offline_summary.json` must describe only the uniform offline replay and closure policy. Keep historical GPU status out of this file; use a separate `04_comparison/postrepair_summary.json` and `07_readiness/closure_summary.json`. The earlier archive's overwritten summary is immutable source evidence, not a file to silently correct. Generate the new summary from the corrected records. Record original archive digest and prior summary digest; independently generate the new offline summary twice and compare canonical bytes. The manifest can carry runtime metadata separately.

`report_v31.py` currently derives many summary values from a mixture of raw, offline and final records and uses `max(0, proposed-retained)` for rejected functions; that can obscure differing proposal populations. Use stable claim/attempt IDs and separate counts for original proposals, original admitted/rejected/conditional claims, targeted proposals and targeted admitted/rejected claims, and final active function claims. Do not subtract targeted admissions from the original proposal denominator. Report retained proposals as claims, and the number of cases with at least one proposal as a separate measure. Do not count a repaired claim twice if it replaces an original claim. The same rule applies to coverage: preserve original coverage fields as baseline, and label repair evidence/coverage separately rather than replacing whole-poem coverage with local repair success.

### C4.2 Required derived tables

| Output | Contents |
|---|---|
| `02_offline/annotations_dimensionwise.jsonl` | corrected uniform annotations, 120 rows |
| `02_offline/offline_summary.json` | uniform counts only |
| `02_offline/case_dispositions.csv` | case key and final dimension dispositions |
| `04_comparison/final_annotations.jsonl` | corrected adaptive results, 120 rows |
| `04_comparison/final_case_dispositions.csv` | post-repair dispositions |
| `04_comparison/postrepair_summary.json` | separate adaptive counts and actual five historical repairs |
| `04_comparison/comparative_feasibility_table.csv` | v3 original, v3.1 original and corrected results, version/layer explicit |
| `04_comparison/dimension_coverage_by_family_period_stratum.csv` | 48 cells per comparison layer, each with selected denominator and dimension-specific eligible/admitted/unresolved/N/A |
| `04_comparison/case_status_transitions.csv` | prior→corrected status, both panels, reason codes |
| `04_comparison/function_assessment_transitions.csv` | prior→corrected status incl. four verification failures |
| `04_comparison/acoustic_applicability.csv` | family denominator, applicable/admitted/unresolved/N/A; sound statuses separate |
| `04_comparison/function_dispositions.csv` | original and targeted claim provenance; final active status |
| `04_comparison/unresolved_register.csv` | explicit remaining uncertainties, no forced resolution |
| `04_comparison/postrepair_acceptance_audit.json` | both panels' strict audits |
| `00_provenance/closure_normalization_log.jsonl` | field-level before/after/rule/lineage, both panels |
| `03_gpu_repair/smoke_replay_semantic_audit.json` | nine actual archived responses, raw versus normalized test results |
| `03_gpu_repair/smoke_payload_contract_tests.json` | corrected builder offline results, no GPU calls |

For dimension usability, give all selected N=120, admitted-positive N (79/82) and dimension-specific eligible N, plus usable/partial/unresolved/not-applicable counts. Never include an admitted negative's non-applicable extent in an admitted-positive extent denominator. Avoid presenting v3 quarantine and v3.1 unresolved presence as equivalent metrics. Aggregate by family, historical period and stratum; keep the 48 fixed sampling cells even if all cases in a cell are unresolved. Check that family counts sum to 40 and all cells sum to 120 per layer. A selected sample enriched by retrieval strata cannot estimate corpus prevalence without a justified sampling/weighting design.

### C4.3 Readiness documents

Revise `FINAL_V31_SUMMARY.md` as a new `FINAL_V311_CLOSURE_SUMMARY.md`, and update copies of `07_readiness/acceptance_matrix.md`, `final_readiness_decision.md`, `proposal_revision_brief.md`, `06_historical/proposal_claim_register.csv`. Remove the obsolete claim that all nine old outputs were byte-identical (one old summary was overwritten), distinguish 6/6 and 3/3 structural smoke from actual semantic checks, and avoid asserting new prompts were executed. Reconcile every count to the new tables. Keep qualified GO for retrieval, evidence selection and researcher-led interpretation; independent literary validation remains a separate status. Do not say all technical gates pass until tests and audit actually pass.

## 8. C5 — literary and historical closure (parallel)

### 8.1 Masked literary assessment

The v3.1 archive includes reader instructions and `review_status.json` (0/48); obtain the existing full masked packets from the frozen v3 archive or the original project workspace. Do not build a new sample. Use 16 cases per family; one per period×stratum cell. Verify the two packets contain the same poem–family pairs in randomized order with different opaque IDs. The researcher receives only the poem, focal family, source segment identifiers, independent reader form and codebook. No model evidence registry, predictions, sampling strata, prior ratings or private crosswalk. Log familiarity/recognition and previous exposure rather than claim perfect blinding. Keep keys outside the reader workspace.

Complete actual Round 1 (48) independently with separate presence, subtype, expression, extent, significance, acoustic status where appropriate, themes, links, function/alternative/uncertainty and exact quotations/segment IDs. Use the existing independent reader-evidence ledger. Verify and lock completed responses with hashes and actual UTC date. Preserve any corrections as a new version, not a retroactive edit. Round 2 starts at least 14 days after the actual Round 1 lock, not after the blank packet date; no access to Round 1 or model judgments. Hash and lock the second round before revealing alignment. If the researcher cannot complete it now, report actual counts and treat it as an R1 research-phase deliverable. A second independent reader is useful where feasible but is not manufactured by repeated self-assessment or LLM judgments.

Once both rounds are locked, join by protected crosswalk. Compare Round 1 versus Round 2 (intra-rater consistency), and model versus reader separately, using the uniform panel as principal comparison and adaptive panel as sensitivity. Report counts and denominators including unresolved/not-applicable, raw agreement and confusion matrices for presence; weighted agreement for ordered extent/significance where defensible; set overlap for multi-label subtypes; claim-level human support and disagreement for themes/links/functions. If sample size or empty cells make kappa/intervals unstable, report that explicitly. Do not collapse uncertainty into absence or call intra-rater consistency independent validation. Align common theme/function categories through a transparent human-reviewed crosswalk, preserve family-specific interpretations and alternatives; no mandatory equality of function frequencies. Keep this small development panel distinct from held-out research evaluation. No corpus-wide accuracy or historical claims from the enriched pilot.

### 8.2 Historical and bibliography documentation

Keep the 24-case bounded source audit, 16-entry bibliography verification record and D-ETM availability (112/120) documented; distinguish operational years from verified first publication, composition and analyzed text-version publication. Unresolved dates remain unknown. Original English-language poems form the proposed principal historical population; translations are separately flagged, not silently reclassified. Do not replace locked sample dates or drop cases in this feasibility report. Preserve source witness and date confidence fields. Comprehensive edition/date verification belongs to research, not another computational closure gate. Check the readiness prose for stale status or unsupported claims; do not claim independent authentication of all 16 references or date witnesses unless it has been done. Choose contextual examples from previously exposed development material, or from the masked sample only after reader locks. No new external historical inference is necessary for this patch.

## 9. C6 — execution and acceptance sequence

Suggested commands for new scripts to implement (these are interfaces, not existing executable files):

```bash
# After C0 and implementing the shared policy:
python "$PATCH/scripts/test_v311_closure.py"
python "$PATCH/scripts/test_v311_smoke_contract.py"
python "$PATCH/scripts/apply_v311_closure.py" --source-v31 "$V31" \
  --source-v3 "$V3" --out "$PATCH" --strict
python "$PATCH/scripts/audit_v311_smoke_replay.py" --source "$V31" --out "$PATCH/03_gpu_repair"
python "$PATCH/scripts/validate_v311.py" --source-v3 "$V3" --source-v31 "$V31" --root "$PATCH"
python "$PATCH/scripts/report_v311.py" --source-v3 "$V3" --source-v31 "$V31" --root "$PATCH"
# Run an independent second replay into a temporary directory; compare derived outputs.
# Regenerate the readiness brief and manifest only after the audits pass.
```

Use explicit arguments rather than assuming `report_v31.py`'s sibling-directory hard-coded path. Avoid overwriting source files or mixing newly corrected files with stale tables. Run the original tests against the original source and patched tests against the new policy. All derived outputs must be regenerated after the policy change. Use offline network-disabled execution where feasible. No Ollama API requests. If a new substantive model prompt is later adopted in the actual research, it must be frozen and evaluated separately across the three families; do not retroactively claim it was used for this common panel.

### Acceptance matrix

| Gate | Pass criterion | If not met |
|---|---|---|
| G0 Source | both archives intact, 120 keys and input hashes unchanged | stop; resolve provenance |
| G1 Case disposition | zero fully admitted cases with unresolved applicable dimensions; absence semantics explicit | fix deterministic rule |
| G2 Function assessment | zero unsupported completed None_supported; affected cases logged | mark unresolved, do not infer |
| G3 Applicability | no floral/absent focal acoustic admissions; correct denominator | fix dependent field/report |
| G4 Evidence/dependencies | original 198 + 6 repair spans verified; no dangling or invalid admitted focal claims | conservatively reject invalid claim, log |
| G5 Replay | identical policy on both panels, idempotence, reproducible summaries, no source edits | fix implementation |
| G6 Smoke | original structural and semantic outcomes honestly separated; new payload contract tests pass; failures safely handled | correct harness locally |
| G7 Reporting | all 120 cases retained, 48 cells per layer, original/adaptive and case/claim denominators distinct | regenerate tables |
| G8 Literary | actual masked status recorded; independent interpretive claim only after real assessment | researcher-led design; literary gate pending |
| G9 Historical | uncertainty and eligibility policy explicit; no operational-date historical claim | retain limitations |
| G10 Closure | signed readiness decision and checksums; no new inference | close computational pre-research |

The six earlier engineering corrections are mandatory for closing this patch. G8 and G9 are conditional for stronger research claims, not reasons to keep rewriting the software. A non-favorable literary result is a legitimate outcome.

## 10. Final review archive and deliverable checklist

Export `three_motif_harmonization_v3_1_1_closure.zip` with a new root and the following minimum structure. Existing source ZIPs need not be duplicated if their exact digests and prior archive references are recorded. Preserve unchanged source evidence for audit; include enough derived data and code for independent replay. Keep confidential reader keys and poem-level masked assignments in the protected workspace, not the public-facing summary.

```text
three_motif_harmonization_v3_1_1/
  FINAL_V311_CLOSURE_SUMMARY.md
  manifest.json
  SHA256SUMS
  00_provenance/   source_hashes.json, baseline_reproduced.json,
                   closure_normalization_log.jsonl, execution_commands.txt
  01_protocol/     admission_policy_v311.md, dimension_schema_v311.json,
                   test_results.txt, protocol_lineage.json
  02_offline/      corrected annotations, case dispositions, offline_summary.json,
                   references to unchanged evidence/claim/coverage ledgers
  03_gpu_repair/   archived repair provenance (references/hashes),
                   smoke_replay_semantic_audit.json, smoke_payload_contract_tests.json
  04_comparison/   corrected final annotations, postrepair_summary.json,
                   comparative tables, transition tables, unresolved register,
                   postrepair_acceptance_audit.json
  05_literary_review/ review_status.json, reader instructions (no private keys)
  06_historical/   updated historical_readiness.md, proposal_claim_register.csv,
                   references to unchanged historical/bibliographic audit
  07_readiness/    acceptance_matrix.md, final_readiness_decision.md,
                   proposal_revision_brief.md, closure_summary.json
  scripts/         shared finalizer, apply/replay, validation, reporting,
                   smoke payload builder/replay and tests
```

Include deterministic manifests for every derived file except the self-referential manifest/checksum entries. Specify the exclusion convention explicitly, verify checksums from a fresh extraction and exclude generated bytecode. The prior 139-checksum archive and its original raw responses must remain unchanged. Record software versions and exact commands. Provide the closure summary as an independently readable Markdown file and include it in the archive.

- [ ] C0: Verify both source archives and baseline.
- [ ] C1: Fix case disposition, four incomplete negative function assessments and acoustic applicability.
- [ ] C2: Apply to both full panels, verify strict claim/coverage dependencies and invariants.
- [ ] C3: Correct shared smoke builder; audit archived outputs and pass offline tests.
- [ ] C4: Regenerate separate immutable offline/adaptive summaries, all reports and checksums.
- [ ] C5: Begin or document actual masked reader assessments and historical status; no fabricated results.
- [ ] C6: Export closure archive and final decision; stop computational development.

## 11. Proposal revision after successful closure

Retain the three principal families, four periods (1798–1839, 1840–1869, 1870–1899, 1900–1929), H1–H5 and the central question of changing symbolic functions. Use the **corrected uniform 120-case panel** as the main preliminary comparative basis. Present the adaptive layer in a short supplementary sentence. The common frozen Qwen2.5 14B pipeline, codebook and verified evidence provide a consistent basis for all three families. Do not present the earlier unequal pilots as the current method; keep them in development provenance. Report the observed differences in usable dimensions and retain uncertainty. In the proposal do not equate technical admission with model accuracy or a real literary function. Explain that symbolic functions are researcher-led, with model proposals as evidence-grounded assistance. If masked assessments remain pending, say so and schedule them for R1. Earlier requested editorial principles still apply: concise literary-centered writing, no elementary glossary or LLM definition, no unnecessary engineering details.

Suggested provisional wording after the patch passes, with actual corrected figures inserted from the tables:

> A harmonized stratified feasibility study of 120 poem–motif pairs (40 per family) used a common Qwen2.5 14B pipeline, literary codebook and deterministic evidence verification. Uniform offline admission retained [actual count] usable presence judgments; a separately reported bounded repair layer examined five unresolved cases. Model-generated symbolic-function proposals were preserved as interpretive aids rather than independently established literary readings. Researcher-led contextual assessment will evaluate their relevance and support, with unresolved evidence and dates retained explicitly.

The patch should end here. No additional avian pilot, new GPU smoke calls, full-panel rerun, model change, additional motif or topic-model training is necessary. The remaining substantive work is literary investigation, not pipeline optimization.
