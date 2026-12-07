# Three-motif v3 harmonization — final execution summary

## What was completed

- Built a new v3 run without overwriting the archived v2.2 records.
- Preserved the base literary codebook and added the operational v3 rules, structured Stage A/B schemas, exact evidence checks, coverage-aware dispositions, bounded repairs, raw request/response retention and resumable case checkpoints.
- Verified the remote NVIDIA RTX 5060 Ti, Docker/NVIDIA Container Toolkit, Qwen2.5 14B Q4_K_M digest, and full GPU offload during inference.
- Ran the checksum-verified 12-case smoke and a six-case one-vs-two-worker benchmark. Selected one worker for stability.
- Completed the locked 120-case common panel remotely using the frozen corrected protocol. Verified all 120 locked cases, all input hashes, all 304 actual wire payloads, and all 198 traceable evidence rows.
- Prepared the fresh 48-case masked human-review packet and a 24-case historical audit summary. The 20-case avian bridge remains deferred because it is optional in the plan.
- Created case, coverage, claim, evidence, timing, family/period/stratum reports and a same-120 v2.2 comparison.

## Common-panel result

Of 120 cases, 74 are `valid`, one is `valid_partial_coverage`, and 45 are `quarantined`. All 120 have an explicit disposition. The 45 quarantines remain distinct from Absent and Uncertain. One case has incomplete technical coverage; 94 have complete model-reported coverage and complete evidence selection. Evidence validation found 117 exact unique and 81 whitespace-normalized unique spans. The 304 raw calls include three length-terminated responses with their bounded repair/coverage outcomes recorded.

The model produced 26 symbolic-function proposals in 23 cases: nine bell cases, two flower cases and twelve bird cases. These are model proposals, not human-validated functions. Flowers have 16 quarantined records and no admitted Absent or Uncertain records, which makes any family-level conclusion particularly limited. See [the full common-panel report](03_common/COMMON_PANEL_RESULTS.md) and the generated CSV/JSONL tables in `03_common/output_frozen/`.

## Smoke and benchmark

The checksum-verified smoke completed 11/12 cases as valid and quarantined one absent-state/function-status inconsistency after a single repair. All three incidental synthetic controls returned no symbolic-function proposal. The smoke report documents the remaining limitation: no flower function proposal was produced in the exposed set. The common panel itself contains only two flower function proposals, so cross-family automated function feasibility is not established.

The corrected six-case benchmark took 197.38 seconds at one worker and 180.41 seconds at two workers. One case differed on extent between settings, so one worker was frozen despite the modest 8.6% batch-time gain at two workers.

## Provenance correction

An earlier 120-case remote run completed with a stale Stage B prompt hash. Its wire bodies showed `e0bd814f3cb5433c9e1eb037affe14c9d16470dc6721863583cb3420eeee7764`, while the corrected frozen prompt hash is `7d50b09fdd29619b9fa069643655c1e6b7e89d4e07edd7684241eb33fd98dd07`. That run and its associated smoke/benchmark outputs are preserved under `superseded_old_prompt_hash/` and excluded from every final number. The corrected bundle was placed in an isolated remote directory, checksum-verified, tested 20/20, and the actual final wire payloads were independently checked against the corrected local prompt and codebook.

## Items that remain open

- The 48-case human review packet is prepared; **0 reader responses** have been received. Agreement, human confirmation of evidence relevance, and function support are therefore pending. Round 2 must begin at least 14 days after an actual Round 1 lock.
- Historical audit readiness is conditional. The 24-case witness audit retains unresolved first-publication and exact-version questions. Do not treat operational years as verified publication dates or claim corpus-wide historical change. The D-ETM profile is present for 112/120 common cases, with per-family and period counts in `06_historical/detm_common_panel_coverage.csv`.
- No authentic example has been approved through human contextual review. Use exposed development examples only with explicit exposure caveats, or wait for reader review.
- The optional 20-case bridge was not rerun.

## Recommended proposal scope

Report a single comparable computational feasibility experiment with explicit quarantines and coverage limits. Treat v3 as a structured candidate-retrieval and presence-proposal pipeline. Describe symbolic functions as unvalidated model proposals and use researcher-led interpretation unless the locked human review supports stronger claims. Make no accuracy, corpus-prevalence, or historical-transformation claim from this enriched development sample.

## Package

The shareable archive is `/tmp/three_motif_harmonization_v3_outputs.zip`. It contains the run files, findings, raw wire attempts, generated reports, checksums and masked reader packet. It excludes `.env`, the private sample join key and reader lock keys. The prior stale-prompt run is included only as explicitly superseded audit material.
