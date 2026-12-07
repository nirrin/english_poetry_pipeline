# Three-motif annotation pipeline v3
## Final pre-research repair, accelerated evaluation and remote execution plan

**Purpose.** Establish a comparable, evidence-grounded literary feasibility experiment for bells/chimes, flowers/gardens and birds/birdsong. Repair the existing Qwen2.5 14B pipeline, move inference to the stronger remote CPU/GPU machine, and finish the outstanding literary and historical checks. This specification supersedes the annotation-execution portions of `three_motif_final_pre_research_plan.md`; the agreed corpus, research questions, four decade-based periods and locked 120-case panel remain unchanged.

**Status.** This is a plan for implementation, not a completed v3 experiment. No access to the remote machine or new model inference was available during preparation. Remote GPU model, VRAM, driver, OS and achieved speed remain unknown. All performance choices below are provisional until benchmarked. The proposed sample sizes, engineering gates and retry budgets are pragmatic design choices, not evidence of statistical power or optimal annotation accuracy.

## 1. Audit findings and scope

The supplied `common_codebook_v2.md` is byte-for-byte identical to the archived codebook in `02_protocol` (SHA-256 `929fd42547517667d60fd810ba9722efa91bcb9f6a02fab040e4c445ec511923`). It already correctly separates presence, extent, significance, theme, motif–theme relationship and symbolic function, permits incidental motifs, and requires exact evidence and alternative readings. Its family boundaries are sensible. Preserve it as the base literary document. The missing piece is operational enforcement: the v2.2 runner loads the stage templates and schema, but not the codebook text. The request signature does not include the codebook hash, although the model manifest does.

### 1.1 Existing run baseline (recalculated from 140 per-case raw records)

| Metric | Common panel | Original avian bridge | Combined |
|---|---:|---:|---:|
| Cases | 120 | 20 | 140 |
| Recorded case duration sum, seconds | 35,893.626 | 5,132.608 | 41,026.234 |
| Approximate duration | 9 h 58 min | 1 h 26 min | 11 h 24 min |
| Median case duration, seconds | 182.119 | 211.1645 | — |
| Longest case, seconds | 2,247.577 | 1,025.025 | — |
| Stage A windows recorded | 181 | 25 | 206 |
| Stage B initial windows recorded | 142 | 23 | 165 |

The combined manifest elapsed time is 41,027.01 s. Recorded windows are not synonymous with total requests: repair, splitting and synthesis also generate requests. Actual successful HTTP response records: 206 Stage A, 217 Stage B, 423 total. Ten Stage A and one Stage B responses ended with `done_reason=length`. The ten slowest cases account for 30.5% of summed case time.

| Server timing category | Total | Share of recorded server total |
|---|---:|---:|
| Output generation | 30,270.99 s (8.41 h) | 73.8% |
| Prompt evaluation | 10,418.22 s (2.89 h) | 25.4% |
| Model loading | 0.23 s | <0.01% |
| Other recorded overhead | approximately 335 s | 0.8% |

The archived run generated 166,958 output tokens and evaluated 554,378 prompt tokens (as reported by the API). Aggregate rates were about 5.52 output tokens/s and 53.21 prompt tokens/s. These are descriptive sums over the CPU run, not peak hardware specifications. Loading was already negligible: keeping the model resident is good hygiene but not the principal speed opportunity.

### 1.2 Substantive failures to fix

- Final common panel: 40 Present, 35 Absent, 35 Uncertain and 10 quarantined. Only one retained symbolic-function proposal, from bells, despite 19 proposals before admission. This is a feasibility problem, not evidence that most motifs have no literary function.
- Stage A rarely supplies the `function` role. Stage B and the sanitizer then prohibit interpreting any other verified passage as function evidence. Remove the exclusive role dependency, not evidence requirements.
- Positive records permit `Not_applicable` expression, extent and significance and empty subtypes. The current schema has no acoustic-status field. Add explicit unknown/uncertain states and positive-state consistency checks.
- `stage_b_case` overwrites the final presence with Stage A's presence without necessarily reconciling the other fields. Preserve both judgments and resolve conflicts explicitly. A local Stage B window must not receive a global Present instruction and be expected to cite local presence evidence when none exists there.
- Current repairs reuse the last Stage B request (`b['requests'][-1]`) even when the rejected result was synthesized across windows. Repair using the scope and evidence registry of the rejected claim, not whichever request happened to run last.
- `coverage_complete=not errors` ignores model-reported coverage and does not demonstrate text coverage. Fixed 16-segment windows are not token-aware. Single oversized segments and synthesis prompts can still overflow. Checking `prompt_eval_count` after the call is not sufficient to detect silent truncation.
- The sanitizer drops unsupported IDs and changes some statuses. Preserve the original claim, reason and disposition. Losing a claim's evidence is not proof that its function is absent. The deterministic validator cannot establish the literary relevance of a quotation.
- The existing evidence verification is useful: 415/457 common and 54/58 bridge quotations are locatable. Unmatched, repeated and ambiguous text must remain explicitly unresolved; no case folding or fuzzy recovery is to be silently accepted.
- Human review has not been completed. A faster model cannot replace it.

### 1.3 Fixed research design

Keep the 12,123 poem records and 89 author labels as the working baseline; retain all three families (989 bell, 3,747 floral and 3,273 avian lexical candidate poems; 8,009 pairs across 5,581 distinct poems). Preserve the period bins 1798–1839, 1840–1869, 1870–1899, 1900–1929. Use the existing common panel: 40 cases/family, 10/family/period, drawn as 4 direct, 2 ambiguous-only, 2 model-only, 2 neither. Do not select replacement poems to improve results. The panel is developmental and enriched, not representative of corpus prevalence. Keep the original 20 avian bridge cases separate. Do not retrain topic models, change vocabularies or add motifs.

## 2. Work packages and order

| ID | Work | Where | Gate |
|---|---|---|---|
| V0 | Freeze inputs and archive v2.2 | Local | Hashes and panel IDs reconcile |
| V1 | Codebook addendum, prompts, schema, deterministic tests | Local CPU | All regression tests pass |
| V2 | Remote provisioning, hardware benchmark | Remote GPU | Same checkpoint, suitable memory, stable requests |
| V3 | Exposed 12-case literary/technical smoke test | Remote GPU + local assessment | Correct architecture and usable outputs |
| V4 | Freeze v3 and rerun locked common panel | Remote GPU | All 120 dispositions, one protocol |
| V5 | Reader review and agreement | Local, human | Locked assessments, documented uncertainty |
| V6 | Date/provenance, crosswalk, examples and report | Local; concurrent with V2–V5 | Bounded audit complete |
| V7 | Final readiness and proposal revision brief | Local | Claim-specific decision, stop |

V5's first assessment can begin after the codebook addendum is frozen, before V4 results are opened by the reader. V6 can run concurrently with GPU inference and the delayed reassessment interval. No need to hold the CPU/GPU machine idle while literature or date checks are performed.

## 3. V0 — Freeze and protect the experiment

Create a new run directory (for example `hidden_motifs/runs/three_motif_harmonization_v3/`) rather than overwriting `three_motif_harmonization_final`. Record source archive SHA-256, original sample lock hash, canonical text/segment hashes, common panel and bridge opaque case IDs, codebook and addendum, schema for each stage, inference and validator code hashes, model weights/manifest digest, Modelfile/template, tokenizer version, runtime version, context/generation/window parameters, and hardware/parallelism configuration. Use `protocol_signature` for all settings that can change model outputs and `case_input_sha256` for each masked input. Hardware/environment belongs in the execution manifest even when protocol stays constant.

Verify that every segment's `[start_char:end_char]` equals its canonical source, spans are ordered and the union covers the text required for a complete reading. Document separator whitespace and any uncovered text. If a canonical segment is too long, split it into stable child segments with exact offsets; map children to parent IDs. Include original poem text and its hash. Do not infer offsets from model output. Keep provenance and private key files local; send only opaque case ID, focal family, poem text, segment IDs/offsets and the necessary protocol. No author, publication year, retrieval stratum, affinity score, model prediction history or reader answer should appear in the inference input. Poems may self-identify; masking is not perfect anonymity. Verify no reader forms/keys are in the transfer bundle.

## 4. V1 — Operational addendum to the existing codebook

Keep `common_codebook_v2.md` unchanged. Add `codebook_v3_addendum.md` (version both files together). The following rules are the proposed addendum; freeze them before any new reader labels or evaluation predictions.

1. **Units and presence.** A case is one poem and one focal family. Separate occurrence-level observations from global judgments. Present requires at least one relevant textually supported instance. Absent requires complete adequate coverage and no relevant occurrence. Uncertain is legitimate for ambiguity or insufficient coverage. An incidental image remains Present.
2. **Expression.** Literal, Figurative, Implicit, Mixed, Uncertain; Not_applicable only when Absent. Implicit means context establishes the image without a direct name, not that any associated theme implies the motif.
3. **Extent.** Localized = confined to one bounded passage; Recurring = distinct supported occurrences in separated passages; Pervasive = distributed and sustained throughout substantial parts of the poem. The qualitative category is not identical to the numerical segment coverage. Keep exact occurrence/segment counts separately. Uncertain when evidence is incomplete. Do not equate recurrence with centrality.
4. **Significance.** Incidental = descriptive/background use; Supporting = meaningfully contributes to a broader concern; Central = essential to a principal literary development; Uncertain when not resolvable. Presence can be incidental or central independently of extent.
5. **Subtypes.** Use family-specific enumerations (bell_object, ringing_sound, bell_setting; botanical_flower, garden_setting; avian_creature, avian_vocalization, flight, nesting, plumage). Multiple can apply. Use `Uncertain` explicitly if positive subtype cannot be identified. Subtype is about the image, not a presumed literary function.
6. **Acoustic status.** Record `actual`, `imagined_recalled`, `explicitly_silenced_absent`, `unspecified`, `not_applicable`, `uncertain`; define actual as sound represented as occurring in the poem's scene, not real-world sound. Apply to avian occurrences and bell occurrences under the same rules. Flower-only cases may be not_applicable. Several acoustic statuses may occur in one poem; store occurrence-level values, aggregate as a set. A bird can be Present even when explicitly silent. No bird is inferred from generic sound or wings alone.
7. **Claims.** Literary themes describe concerns of the poem, even in a motif-absent control. Motif–theme links and symbolic functions are separate focal-motif claims. A theme can occur without a meaningful link. A symbolic function needs a relevant motif occurrence, supporting context, rationale, an alternative reading and uncertainty. A single passage may support presence, theme, function and link, with a distinct rationale for each. A quotation's earlier retrieval role is not a restriction on later interpretation.
8. **Function assessment status.** `Supported_proposal` means at least one admitted model interpretation, not human-validated truth. `None_supported` means a completed assessment found no defensible function; `Uncertain` means an interpretation could not be resolved or evidence/coverage was inadequate; `Not_assessed` means no assessment occurred or the motif is absent. A rejected or truncated output must not be transformed into `None_supported`. Record nonexhaustive scope when a claim limit is reached. Do not force a positive case to have a symbolic function.
9. **Coverage.** Technical coverage (all source windows accounted for), model-reported coverage (per-window) and literary/interpretive coverage (claim-dependent) are different. A supported local occurrence may remain Present when the whole poem is incomplete; global extent and significance may be unknown. No confident global negative from partial windows. Preserve alternative readings and do not treat confidence as calibrated probability.

These are operational definitions for the study, not a universal literary taxonomy. Theme/function labels initially remain open; normalize only clearly equivalent labels in a versioned crosswalk after reader locks. Do not impose identical distributions or collapse meaningfully different family-specific interpretations.

## 5. V1 — Correct the model architecture

### 5.1 Render and audit every request

Read and concatenate the complete base codebook and addendum into the system message or prompt of every Stage A, Stage B, synthesis and repair call. Use a single request-builder for all paths. Avoid a vague instruction to use a codebook that is not present. Put literary rules before poem text, clearly mark the poem as data rather than instructions. Ensure prompt assembly cannot omit them after splitting or on retry. Version and hash rendered templates. Store the exact request payload and response before any cleaning, including unsuccessful attempts when possible.

```python
# Integration sketch; adapt to project paths and actual stage schemas.
from pathlib import Path
import hashlib, json

base = Path('protocol/common_codebook_v2.md').read_text(encoding='utf-8')
add = Path('protocol/codebook_v3_addendum.md').read_text(encoding='utf-8')
codebook = base + '\n\n' + add
codebook_sha = hashlib.sha256(codebook.encode()).hexdigest()

def request_for(stage, instructions, masked_payload, schema, options):
    body = {
        'model': 'qwen2.5:14b', 'stream': False,
        'system': codebook,
        'prompt': instructions + '\n\nDATA:\n' + json.dumps(masked_payload, ensure_ascii=False),
        'format': schema, 'options': options, 'keep_alive': '30m'
    }
    assert body['system'] == codebook
    return body
```

Pin actual model digest `7cdf5a0187d5c58cc5d369b255592f7841d1c4696d45a8c8a9489440385b22f6`, GGUF Q4_K_M, archived model size 8,988,124,069 bytes, runtime if available (archived Ollama 0.40.20). Verify installed tag/weights/template instead of assuming a new pull is identical. If exact runtime or weights cannot be restored, record the discrepancy and freeze a single new environment before evaluating all families. Retain temperature 0 and seed 1798 initially; do not claim bitwise deterministic inference across devices. Do not use fallback smaller models.

### 5.2 Stage A: occurrence and context evidence selection

Return compact JSON for each token-bounded window: local presence, exact evidence candidates (segment ID, short quote, suggested purpose(s)), proposed occurrence subtype, acoustic status where appropriate, local ambiguity and coverage. Purpose suggestions are advisory, not permissions. Do not emit literary interpretations yet or copy full stanzas unnecessarily. Distinguish absence from a local window from absence in the whole poem. Start with 3–5 short candidates per window as an output-control guideline, not an exhaustive count or a cap that implies no further occurrence. If output limit is reached, set `evidence_selection_incomplete`; use a split or one bounded continuation. Preserve explicit evidence of recurring imagery and important contexts even when many repeated instances occur.

Stage A verification: use the already tested deterministic locator. Unique exact match first; unique whitespace-only match preserving case/wording/punctuation next; optionally spaced slash-to-actual-line-break recovery with strict newline verification; canonical slice equality always required. For repeated matches, resolve via independently supplied longer context or reject the location. Keep both raw and canonical quote, parent segment, offsets and recovery method. Deduplicate overlap-window evidence by canonical span (retain source window/provenance and purpose suggestions). Assign stable case-scoped evidence IDs based on source span and text hash; deterministic sort. Distinguish traceability from motif relevance. Rejected candidate claims remain in raw ledger.

### 5.3 Stage B: evidence-grounded interpretation, not quote transcription

Supply complete poem where it fits, or the ordered window plus relevant verified IDs and contextual passage(s). For each local window, infer local claims, not global absence or significance. The final poem-level interpretation must cite the case's entire verified registry. **Do not require the model to reproduce the evidence registry.** It returns IDs only; Python joins the canonical quote/offsets. This reduces output tokens and prevents altered quotes from causing automatic claim loss. A presence passage can support a literary function, with explicit reasoning; no role check beyond the claim's own purpose and relevant evidence. No auto-promotion from quote validity to literary validity.

Proposed compact schema structure (example values illustrate structure, not observed results):

```json
{
  "motif_presence": "Present",
  "presence_evidence_ids": ["E001"],
  "subtypes": ["avian_creature", "avian_vocalization"],
  "acoustic_statuses": ["actual"],
  "expression": "Literal",
  "extent": "Localized",
  "significance": "Supporting",
  "literary_themes": [
    {"theme_id": "T1", "label": "memory", "evidence_ids": ["E002"], "rationale": "..."}
  ],
  "symbolic_functions": [
    {"label": "recalling a lost home", "evidence_ids": ["E001", "E002"],
     "rationale": "...", "alternative": "...", "uncertainty": "..."}
  ],
  "motif_theme_links": [
    {"theme_id": "T1", "relationship": "Direct", "evidence_ids": ["E001", "E002"], "rationale": "..."}
  ],
  "function_status": "Supported_proposal",
  "interpretive_coverage": "Complete",
  "ambiguities": [],
  "confidence": "Medium"
}
```

An actual record must have meaningful rationales rather than ellipses. A function must refer to at least one contextually supported motif occurrence and supporting passage(s); an independent theme claim may cite non-motif context. For theme base-rate comparisons use the same independent theme task on motif-negative and positive cases. If Stage A returned a fully covered, evidence-supported negative, the focal function task may be skipped deterministically (`Not_assessed`); the independent theme task must still be run if the research design requires it. Do not use a shortcut for one family only. For uncertain presence, allow limited ambiguous readings in a separate tentative ledger; do not admit them as supported functions.

If Stage B needs a missing passage, allow one supplementary evidence-selection round (exact quote and segment ID); revalidate; one revised interpretation. If still insufficient, mark uncertain. A repair must carry the same evidence scope and the specific failed fields, including all relevant evidence for a synthesized result. Preserve raw prior output; never ask a local last-window prompt to repair a whole-poem synthesis. Do not mechanically overwrite Stage B presence with Stage A's presence. Resolve conflicts using verified evidence and coverage or record Uncertain. Local positive claims with traceable relevant evidence may survive a partial global case; separate claim admission from case-level interpretive completeness.

### 5.4 Context and long-poem policy

Compute token counts using the actual frozen tokenizer and chat template (including codebook, schema-in-prompt if used, system prompt, evidence and output overhead). A mismatched Hugging Face tokenizer is only an estimate; if exact local tokenizer isn't accessible, use conservative bounds and validate with observed server counters. Start with 16,384 total context (same as archived), reserve sufficient completion budget (e.g. 1,500–2,500 tokens for B, 768–1,200 for A; benchmark), and safety margin. Do not assume 16 segments fit, or that token counts close to the maximum prove completeness. Split oversized segments with exact-offset children, and use deterministic, small overlap. Include all substantive text, record planned and processed intervals and failures. Bound synthesis by tokens, compress repeated local findings without losing evidence IDs, and use ordered hierarchical synthesis if required. If global synthesis cannot cover the poem, admit local supported claims only; global extent/theme/function remain uncertain. For long poems use the same window policy for all families. Preserve whole-poem context where possible. Do not accelerate by dropping apparently uninteresting text or forcing negative from lexical absence.

## 6. V1 — Strong validation and offline testing

Use `jsonschema.Draft202012Validator` (pin version) rather than a limited home-grown subset when adding conditional rules. Use JSON Schema for shape/enums/required keys/minItems and Python for cross-record checks. Avoid trusting structured output as evidence of correct interpretation. Validate output against the exact registry and case family; record raw, repaired, admitted and rejected claim rows with reason codes.

```python
# Illustrative cross-field checks, not a complete validator.
def check_semantics(a, registry, technical_complete, presence_scope):
    errors = []
    p = a['motif_presence']
    pids = a['presence_evidence_ids']
    if p == 'Present':
        if not pids or not set(pids) <= registry.keys():
            errors.append('positive_missing_verified_ids')
        for field in ('expression', 'extent', 'significance'):
            if a[field] == 'Not_applicable':
                errors.append('positive_inapplicable_' + field)
        if not a['subtypes']:
            errors.append('positive_missing_subtype_or_uncertain')
    if p == 'Absent':
        if not technical_complete or presence_scope != 'whole_poem':
            errors.append('negative_without_whole_poem_coverage')
        if pids or a['subtypes'] or a['symbolic_functions'] or a['motif_theme_links']:
            errors.append('negative_with_focal_claims')
        if a['function_status'] != 'Not_assessed':
            errors.append('absent_function_status')
        for field in ('expression', 'extent', 'significance'):
            if a[field] != 'Not_applicable':
                errors.append('absent_' + field)
    if p == 'Uncertain' and (a['symbolic_functions'] or a['motif_theme_links']):
        errors.append('uncertain_presence_with_admitted_focal_claim')
    for field in ('literary_themes', 'symbolic_functions', 'motif_theme_links'):
        for claim in a[field]:
            ids = claim['evidence_ids']
            if not ids or not set(ids) <= registry.keys():
                errors.append('invalid_claim_evidence_' + field)
            if not claim['rationale'].strip():
                errors.append('missing_rationale_' + field)
    if bool(a['symbolic_functions']) != (a['function_status'] == 'Supported_proposal'):
        errors.append('function_status_inconsistent')
    return errors
```

Extend with family subtype enumerations, acoustic values, unique IDs, theme links referencing actual theme IDs, nonempty alternatives and uncertainty, consistency with coverage, stage conflicts, explicit assessment status and exact canonical source verification. Distinguish `None_supported` (completed interpretive assessment) from evidence loss/truncation/unknown. Do not repair semantic content by filling guessed defaults. Use explicit Unknown/Uncertain only when justified, otherwise quarantine the affected claim with reason. Do not silently delete invalid evidence IDs from a multi-evidence claim if its rationale depended on them; reassess the claim or reject it. A mechanically valid record remains a model proposal; literary review establishes relevance and interpretive support.

**Run without any GPU:** create unit and integration tests for (a) injected codebook across normal A/B, split, synthesis and repair requests; (b) exact, whitespace, actual slash-newline, capitalization rejection, repeated and invalid segment cases; (c) same span legitimately cited for presence and function; (d) missing/unknown IDs, empty rationale, wrong theme links; (e) positive with N/A fields or absent with focal functions; (f) uncertain presence and genuinely incidental present motifs; (g) local positive with incomplete global coverage, no global negative from partial windows; (h) long single segment, incomplete or overlapping window coverage, output length termination in any retry/synthesis; (i) Stage A/B contradiction, repair against correct scope; (j) atomic checkpoint recovery and duplicate jobs; (k) manifest/checksum mismatch and missing case. Use fabricated fixture texts and the already exposed development data; no tuning on the common reader subset. Run the complete deterministic test suite on both machines before inference. Replay v2.2 raw outputs only to reproduce old defects; replay cannot substitute for v3 inference since prompt and schema have changed.

## 7. V2 — Remote GPU execution

### 7.1 Discover actual resources first

Assume a Linux SSH-accessible host for command examples; adapt for Windows/WSL or AMD GPU if needed. The remote hardware has not been inspected. Run on the remote host:

```bash
lscpu
free -h
df -h
nvidia-smi   # NVIDIA only; use the appropriate vendor tool otherwise
ollama --version
ollama list
ollama show qwen2.5:14b
ollama show --modelfile qwen2.5:14b
curl -s http://127.0.0.1:11434/api/tags
```

Record GPU model, VRAM, RAM, CPU, driver, runtime, actual digest and quantization. Q4_K_M model weights occupy about 9 GB on disk; runtime additionally needs KV cache and workspace memory. 12 GB may be tight at 16k context; 16–24 GB may permit more GPU work/concurrency, but no capacity claim is established until measured. Check `ollama ps` during warm inference and GPU memory/utilization. Prefer full GPU offload where possible; do not assume that a GPU-enabled machine means Ollama is using it. If 16k context or concurrency exceeds capacity, reduce simultaneous requests first; use documented common token-window policy or a mixed CPU/GPU configuration if necessary. Do not silently shorten poems, swap checkpoints or lower quantization for one motif. Select the fastest stable common setup.

### 7.2 Recommended arrangement: inference runner on remote host

Local computer prepares masked job bundle and tests, transfers immutable inputs, and handles reader work and final analysis. Run the Python orchestrator and Ollama on the remote machine over localhost, minimizing network overhead and making it robust to SSH disconnection. Remote results are checkpointed per case and copied back. Do not transfer private sampling keys, reader answers or unrelated corpus files. No need to copy the full corpus if the masked packet already contains complete source text and offsets.

```bash
# On local machine; change placeholders to your actual SSH configuration.
ssh research-gpu 'mkdir -p ~/motif_v3/input ~/motif_v3/output'
rsync -av --checksum ./masked_v3_bundle/ research-gpu:~/motif_v3/input/
ssh research-gpu
cd ~/motif_v3
# Run the pinned environment installation and checksum/test commands here.
sha256sum -c input/SHA256SUMS  # generate paths relative to the chosen working directory
```

If using systemd, configure the Ollama service rather than starting a competing server. Example Linux service override (`sudo systemctl edit ollama.service`, requires owner approval):

```ini
[Service]
Environment="OLLAMA_HOST=127.0.0.1:11434"
Environment="OLLAMA_NUM_PARALLEL=1"
Environment="OLLAMA_MAX_LOADED_MODELS=1"
```

Restart with `sudo systemctl daemon-reload` and `sudo systemctl restart ollama`. Start with one parallel request, benchmark two and possibly four if memory permits. Ollama's parallel context memory requirements increase with concurrent requests. Check installed-version behavior; see official documentation below. Keep endpoint private; do not expose port 11434 directly to the internet. Alternative if local runner must call remote Ollama: `ssh -N -L 11435:127.0.0.1:11434 research-gpu` and use `http://127.0.0.1:11435/api/generate`. API URLs, timeouts, outputs and concurrency must be configurable rather than hardcoded. No public endpoint or credentials in manifests.

### 7.3 Efficient scheduler and checkpoints

Implement `--phase smoke|common|bridge`, `--base-url`, `--workers`, `--resume`, `--manifest`, `--out`, `--case-list` and `--dry-run` in a new v3 runner; these options are required implementation targets, not currently available commands. Keep v2 runner immutable. Use a bounded `ThreadPoolExecutor` or worker queue to overlap independent poem cases; Stage A -> verify -> B -> optional synthesis remains sequential within a case. One model request per worker at a time initially. Randomize case order with frozen seed, balance families/length in benchmark, optionally schedule longest jobs early to avoid tail latency. Record completion independently of order. Do not split by family across hardware; default all 120 on same remote configuration. CPU can run deterministic validation, retrieval summaries, date work, literature checks and aggregation concurrently. If remote capacity is insufficient, use CPU inference only after a small equivalence/quality check with the same frozen model/runtime/prompt settings, balanced assignment by family and length, recorded hardware and sensitivity analysis; prefer not to mix inference environments at all.

Use immutable raw attempt files and atomic checkpoint commit (`.tmp` then atomic rename under a single-owner case lock). Verify expected case key, protocol signature and input hash before resuming. Reuse completed cases only within the identical v3 signature. Record all attempts with stage/window ID and error, even when a connection fails. Distinguish retryable network failure, server resource failure, invalid JSON, length truncation and semantic inconsistency. At most one format/semantic repair per affected scope, one bounded split/continuation policy with a hard per-case cap, one extra evidence selection pass; no indefinite retries. Set explicit ceilings and report the exhaustion disposition. Do not count duplicate responses or combine incompatible protocol runs. Write reports after jobs complete from verified committed records; no shared concurrent CSV append. Retry only failed/transient jobs under the frozen signature; if any material rule changes, start a new version and reprocess the whole principal panel.

Run in a remote `tmux` session or job scheduler, logging progress and safely disconnecting SSH. Example invocation *after implementing the CLI*:

```bash
tmux new -s motif-v3
python -u scripts/run_three_motif_v3.py \
  --phase common --base-url http://127.0.0.1:11434 \
  --manifest input/run_manifest.json --workers 2 \
  --out output/common --resume 2>&1 | tee output/common.log
# Ctrl-b d detaches tmux, later tmux attach -t motif-v3
# Choose --workers from the benchmark, not automatically 2.
```

Use `set -o pipefail` if relying on the pipeline's shell exit status; verify committed case totals and final manifest independently of the log. Copy results back without deleting either source:

```bash
rsync -av --checksum research-gpu:~/motif_v3/output/ ./v3_remote_results/
```

### 7.4 Benchmark speed before the expensive evaluation

Measure on the same *exposed* smoke subset with identical input, checkpoint and options. Record cold load separately from warm calls. Test sequential CPU baseline where practical and remote GPU with 1 worker, then 2, optionally 4 if stable. Use a balanced subset of six of the 12 smoke cases (two/family, with short and long examples), and repeat the same requests for each configuration. Do not use evaluation labels to select settings. If benchmarking concurrency generates different interpretations despite same seed, measure disagreement and use the more stable configuration when material. Benchmark results are development-only, never pooled with common panel annotations.

| Metric | Record |
|---|---|
| Hardware | CPU, GPU, VRAM, RAM, offload fraction, peak memory |
| Per call | request ID, stage, context/window length, input/output tokens, queue/network time, API `total_duration`, `load_duration`, `prompt_eval_duration`, `eval_duration`, done reason |
| Per case | end-to-end wall time, calls, retries, valid fields, traceable passages, coverage, claim dispositions |
| Per batch | wall seconds, completed cases/hour, output tokens/s aggregate, failure rate, p50/p95 latency |

Use monotonic wall clock for actual batch throughput; server duration sums over concurrent requests are not elapsed wall time. API duration values are nanoseconds. Compute `sum(eval_count)/batch_elapsed_seconds` for aggregate generated throughput, and separate prefill from generation. Compare with archived CPU baseline (5.52 generation tokens/s; 11.4h for 140 cases). The v3 prompt/codebook and output schema change, so old run versus v3 GPU is an end-to-end comparison, not a pure GPU speedup. The controlled same-input CPU/GPU benchmark estimates hardware improvement. Estimate full-panel runtime after the benchmark using weighted short/long case groups and retry overhead; report uncertainty. Do not promise a particular speedup. For illustration only, if the same total generated tokens took 25 rather than 5.52 tokens/s, generation alone would take ~1.86 h rather than 8.41 h; prompt processing and all other costs still need measurement. The production workload will differ.

**Primary optimization order:** full GPU offload if feasible; ID-only output (do not echo evidence); compact A/B schema and bounded evidence candidates; token-aware windows with controlled synthesis; bounded concurrent cases; checkpoint/resume. Avoid new inference server migrations unless existing Ollama cannot run the checkpoint reliably. Keeping model resident is reasonable but v2 loading was already negligible. Do not sacrifice whole-poem coverage, semantic evidence, alternative readings or fair sampling to shorten runtime.

## 8. V3 — Bounded end-to-end smoke test

Use 12 previously exposed development cases (four per family), including explicit imagery with a clearly plausible function, genuinely incidental positive, ambiguous/negative, and a long/context-stress case in each family. Choose cases and expected qualitative properties before running. At least one bird case with a bird but no sound, one with actual/imagined birdsong, one flower/garden distinction, one bell near-miss such as bellows/payment toll. Use original available development material where suitable and synthetic fixture for rare technical edge cases; separate invented fixtures from real literary outcomes. Do not expose the 48 reader cases or use their judgments for tuning. Previously exposed bridge cases may be used for smoke, but mark any later bridge comparison as developmental.

**Pass conditions:** 100% deterministic unit tests; every request includes the codebook/addendum; each completed case has explicit disposition; no admitted invalid spans or IDs; no positive N/A dimensions; no global negative from incomplete coverage; no silent case loss or unlogged truncation; capable of producing a plausible supported function from a verified span even if A did not label it `function`; incidental control not forced into symbolism; no systematically discarded floral/avian functions due to infrastructure; successful bounded handling of long/context stress. Review actual claims on exposed smoke cases for literary plausibility; passing schema alone is not enough. Aim for usable results for at least 10/12 cases with no systemic failure; this is an engineering readiness target, not an accuracy statistic. Investigate failures even if numerical target met. One bounded implementation correction and repeated smoke test allowed; if function assessment remains unreliable, adopt researcher-led interpretation rather than indefinitely optimizing outputs.

Freeze all v3 files and hardware options after smoke/benchmark; capture hashes and versioned acceptance report. No threshold or prompt tuning after common results or reader labels are examined. Separate smoke, benchmark, common and bridge directories and flags.

## 9. V4 — Evaluate common panel once

Rerun all 120 locked cases under v3; do not selectively repair only failed cases or birds because the protocol changed for everyone. Preserve all 120 keys regardless of runtime or annotation failures. The 20-case avian bridge is optional, run only after common-panel completion if the revised proposal requires a paired historical development comparison. The common panel is sufficient for the principal comparability claim and deferring bridge saves time. Old bridge was already Qwen and is not comparable to v3. If rerun, same frozen pipeline; report separately as a paired pipeline comparison, not an isolated model-size effect. No additional full-panel reruns to chase desirable function rates.

Write `case_dispositions.csv`, `stage_a_windows.jsonl`, `evidence_registry.jsonl`, `claim_dispositions.csv`, `annotations_raw.jsonl`, `annotations_admitted.jsonl`, `coverage_ledger.csv`, `run_timing.csv`, `family_stratum_summary.csv`, `run_manifest.json`, `output_checksums.sha256`. Keep missing/invalid/quarantined separate from Absent/Uncertain. For each family show selected 40; attempted; complete/partial technical coverage; stage A presence; final presence; runtime/schema status; traceable positives; confirmed by reader where available; subtype/expression/extent/significance completeness and uncertainty; proposed/admitted/rejected functions and *cases* with functions; `None_supported` vs `Uncertain` vs `Not_assessed`; theme/link evidence; calls, truncation, repairs, duration. Distinguish numbers of spans, proposals, cases and unique poems. Report both numerator and denominator. Compare v2.2 and v3 using same 120 IDs, with change reasons; do not treat more functions as automatically better.

Hard technical gates: all 120 have a disposition, exact canonical offsets for every admitted evidence row, same protocol, all admitted claims cite correct IDs, no inconsistent positive fields, no unqualified global negatives from partial coverage. For literary utility report rate of interpretable and uncertain cases separately by family and dimension; require actual examples of each family's supported literary functions for a claim of function-analysis feasibility, not a fabricated quota. If model cannot produce supported interpretations, narrow claim to retrieval plus reader-led symbolic interpretation. No requirement that all motif-positive poems have functions or that families have similar rates.

## 10. V5 — Complete literary review in parallel

Freeze the new addendum before assessment. Preserve the 48 common masked cases (16/family, one per period/stratum). Complete first assessments and lock before revealing model results; then reassess after at least 14 days **from actual first assessment** (per case or entire round), with randomized order and no access to previous judgments. The previous 28 legacy principal-family cases can be completed as originally planned or explicitly deferred/archived if needed; do not combine them with the matched 48 for comparative agreement. Record previous exposure, poem familiarity and possible metadata recognition. An optional second reader assesses a balanced subset independently; distinguish intra-rater consistency, inter-rater and model–reader agreement. Do not fabricate or substitute model labels for reader judgments.

Modify reader form: independent source quote and segment ID, never model evidence IDs; separate evidence ledger with offsets verified deterministically. Fields for presence, subtype(s), acoustic status, expression, textual distribution, significance, theme, link, function, rationale, alternative reading, uncertainty and familiarity. Lock codebook version, timestamps, form hash and case keys; maintain privacy until both rounds complete. Human reviewer is not a second model. A researcher's familiarity with prior development results limits independence; acknowledge actual exposure and report comparisons excluding exposed cases as a sensitivity check if feasible.

Report presence confusion tables including Uncertain and missing/quarantine separately; exact agreement on valid paired assessments with denominators; optionally kappa with class counts and small-sample cautions. For extent/significance use only shared positive applicable cases, report unknown and missing separately. Multi-label subtype/theme/function agreement after a versioned label crosswalk: retain original wording, map truly equivalent meanings only, report Jaccard on nonempty unions with both-empty separately, identify alternative readings and disagreements. Assess evidence authenticity, motif relevance and claim support separately (including plausible alternative vs unsupported vs uncertain). Compare with the v3 model after locks. This development sample is not a held-out accuracy estimate and has no corpus-wide precision/recall claim. Formal evaluation remains author-held-out in research phase. If reader interpretations differ, report it honestly rather than resolving every ambiguity into a single category.

## 11. V6 — Finish remaining non-computational issues

While remote inference runs, complete the bounded historical date audit of 24 existing cases; verify the text version and first-publication evidence, distinguish composition from publication and collection/operational proxy, mark unresolved instead of guessing. Make explicit whether original-English only is the main eligibility rule and how translations/adaptations and version duplicates are treated. Consolidate source collections/edition, canonical IDs and deduplication provenance as far as evidence allows. The sample is frozen even if some cases become historically ineligible; report eligibility separately. Keep corpus-wide dating and full population validation in the research phase.

Retain existing lexical, direct recurrence, author-balanced and matched-budget results (do not rerun full corpus simply because annotations changed); confirm numerical consistency and scope. Record D-ETM common eligible subset. Verify core bibliography/claims and choose three or four contextually assessed authentic examples per family, from exposed or completed review material, with poem/source identity and appropriate textual dating caveats. Construct crosswalk for open themes and functions after masked judgments lock, including shared functions and unique/ambiguous ones. No forced thematic alignment: the common measurement procedure is the point, not identical literary outcomes.

## 12. V7 — Final package and acceptance decision

Suggested layout:

```text
three_motif_v3_review/
  FINAL_HARMONIZATION_SUMMARY.md
  manifest.json
  00_provenance/ (source hashes, eligibility, sample lock)
  01_protocol/ (base codebook, addendum, schemas, prompts, tests)
  02_benchmark/ (hardware, timings, smoke results, chosen configuration)
  03_common/ (all 120 case dispositions, evidence, claims, coverage, timing, raw requests/responses)
  04_bridge/ (optional, or explicit deferral)
  05_literary_review/ (locked reader judgments, evidence, agreement, crosswalk)
  06_historical/ (24-case audit, provenance, selected literary examples, bibliography checks)
  07_readiness/ (acceptance matrix, limitations, proposal revision brief)
  scripts/ (actual executed runner, validator, tests, reporting scripts)
  SHA256SUMS
```

Do not circulate private reader keys before locks; provide them separately after completion where necessary for verification. Include actual wire requests/responses or exact lossless archived equivalents and hashes. Include machine logs, runtime/model manifests and benchmark details. Preserve v2.2 separately; do not overwrite historic records. Mark missing files with reason and claim impact rather than generating empty "passed" reports.

| Gate | Acceptance | If not met |
|---|---|---|
| Protocol comparability | Same frozen Qwen pipeline for all 120; codebook present in every actual request | Repair infrastructure; do not pool incompatible runs |
| Technical integrity | All keys accounted for, admitted quotes exact, valid IDs and cross-field states | Quarantine affected records; fix systemic defects before claiming comparability |
| Literary feasibility | Exposed smoke demonstrates pipeline capable of relevant and plausible functions; masked review documents actual reader agreement and disagreements by family | Use computational retrieval and researcher-led functions; narrow automated interpretation claims |
| Historical readiness | 24-case audit adjudicated or unresolved explicitly, eligibility policy and provenance recorded | Restrict historical claim scope, do not substitute operational dates as verified |
| Proposal readiness | One honest common feasibility table, clear research questions, literary examples, phase-based work plan | Revise claim-specific scope instead of new general model development |

The end product should enable the proposal to state that a single comparable experiment was carried out, with actual results and limitations. It must not claim automation accuracy, historical transformation or validated symbolic functions beyond evidence. A negative/uncertain literary feasibility result is a legitimate outcome. The final proposal can be written with a researcher-led symbolic-function strategy if needed; it need not wait until the models independently solve interpretation. **Stop after the bounded correction, smoke, one frozen common-panel evaluation and literary/historical review.**

## 13. Immediate execution checklist

- [ ] Freeze v2.2 archive and locked sample; build sanitized remote job bundle.
- [ ] Preserve base codebook, write and lock operational addendum.
- [ ] Implement v3 request builder, role-neutral evidence registry, compact schemas, scope-aware validation and coverage.
- [ ] Run deterministic regression tests and offline replay checks; no GPU needed.
- [ ] Inventory remote hardware; verify checkpoint and runtime, test GPU offload and memory.
- [ ] Benchmark on exposed subset; choose concurrency and token limits; complete 12-case smoke; freeze protocol.
- [ ] Begin masked reader review after codebook lock, keep outputs hidden.
- [ ] Run 120-case common experiment remotely, resumable per case; bridge optional.
- [ ] Finish bounded historical audit, provenance, literature and example selection in parallel.
- [ ] Complete delayed reader assessments, lock and compare; report disagreements and evidence support.
- [ ] Reconcile all hashes and outputs, produce final readiness matrix and proposal revision brief.

## References for remote configuration

Official Ollama documentation consulted for configuration, structured outputs and performance instrumentation (check installed runtime for support):
- https://docs.ollama.com/faq (server configuration, parallel requests, memory and `ollama ps`).
- https://docs.ollama.com/api/generate (JSON schema, system prompt, keep_alive, response timing fields).
- https://docs.ollama.com/capabilities/structured-outputs (schema-constrained generation, independent validation).

The attached codebook and archived v2.2 inference records are the source for the audit findings and baseline measurements. No new inference or remote benchmark has been executed here. The code snippets illustrate implementation requirements and are not a complete patched runner. The plan leaves the exact hardware parameters, context budget, concurrency and speed estimate to the measured remote benchmark.
