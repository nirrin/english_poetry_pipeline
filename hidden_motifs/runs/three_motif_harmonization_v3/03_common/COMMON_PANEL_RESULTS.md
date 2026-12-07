# v3 common-panel results

## Execution integrity

The checksum-verified frozen protocol was run once to completion on the remote RTX 5060 Ti using Qwen2.5 14B Q4_K_M, Ollama 0.40.19, one worker, temperature 0, seed 1798 and context 16,384. The actual Stage B request SHA-256 is `7d50b09fdd29619b9fa069643655c1e6b7e89d4e07edd7684241eb33fd98dd07`. The complete 120-case output matches the locked case set and case-input hashes. The local report builder verified all 198 evidence-registry offsets against canonical poem text and recorded 304 raw calls. All 120 cases have a disposition; raw request/response bodies, hashes, repairs, duration and coverage records are preserved. See `output_frozen/run_manifest.json`, `output_frozen/output_checksums.sha256`, and the case/attempt subdirectories.

The run spans approximately 42 minutes 57 seconds between first and last case completion (2,577 seconds); summed per-case wall time is 2,602.6 seconds. 119/120 cases have complete technical source coverage. Stage A reports complete model coverage and complete evidence selection in 94/120 cases. One case is `valid_partial_coverage`. Three calls ended with a length termination; their bounded repair/coverage outcomes remain explicit in the attempt files. During the GPU smoke run, observed utilization reached 99% with about 11.7 GiB VRAM in use; the benchmark selected one worker because two workers differed in extent for one of six cases.

## Case dispositions

| Family | Selected | Valid | Valid, partial coverage | Quarantined | Present | Absent | Uncertain |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bells | 40 | 23 | 0 | 17 | 19 | 0 | 4 |
| Flowers | 40 | 24 | 0 | 16 | 24 | 0 | 0 |
| Birds | 40 | 27 | 1 | 12 | 25 | 2 | 1 |
| **Total** | **120** | **74** | **1** | **45** | **68** | **2** | **5** |

Quarantined cases are reported separately and are not relabeled Absent or Uncertain. The 45 quarantines include multiple validation-error categories; counts overlap because one record can have multiple errors. The most frequent reasons were `None_supported` without complete interpretive coverage (15), absent-state/function-status conflicts (13), uncertain presence with focal interpretation (10), out-of-family subtype values (7), and unknown evidence IDs in claims or presence fields (18 occurrences across validators). See `case_dispositions.csv`, `claim_dispositions.csv` and each case JSON for the full record-level reasons.

## Evidence and proposed functions

The 198 selected evidence rows are all traceable: 117 exact unique matches and 81 whitespace-normalized unique matches. Every admitted quote was checked at the exact canonical offsets. The final table contains 26 symbolic-function proposals across 23 cases: 10 proposals in nine bell cases, two in two flower cases, and 14 in 12 bird cases. These are model proposals, not reader-validated literary claims. The report records `None_supported`, `Supported_proposal`, and `Not_assessed` as the model's assessment states; they do not establish human support.

## Interpretation limits

The sample is locked and enriched for retrieval strata; these proportions are feasibility outputs, not corpus prevalence estimates or model accuracy. Flowers produced no model-level Absent or Uncertain dispositions among admitted cases, while 16/40 flower cases were quarantined; this distribution requires review and cannot support a negative or universal claim. The common panel has not been independently reviewed by a human. Do not claim validated symbolic functions, agreement, or historical change from this run. The v3 smoke supports technical operation and demonstrates that incidental controls can return no function proposal; the corrected smoke still quarantined one absent-state inconsistency, and the common panel retains substantial semantic/schema quarantines.

The earlier full run with Stage B hash `e0bd814f3cb5433c9e1eb037affe14c9d16470dc6721863583cb3420eeee7764` is preserved under `superseded_old_prompt_hash/` and excluded from all numbers above.

## v2.2 comparison

The same 120 locked case IDs were aligned to the existing v2.2 dispositions in `v2_2_v3_same_120_comparison.csv`; the transition table is in `v2_2_v3_presence_transitions.csv`. V3 quarantines are kept as an outcome without a presence label. Differences combine the changed operational codebook, prompts, coverage rules, schema, validator and runtime; they are not a pure hardware or model-size comparison.
