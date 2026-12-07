# Three-motif harmonization v3.1 — execution summary

**Scope:** targeted repair plan executed as far as the plan permits without fabricating researcher annotations. Frozen v3 files were not overwritten. All results cover the same locked 120-case panel (40 per family).

## Results

- Source checks: 1,178/1,178 archived hashes pass; all 120 locked case IDs and case hashes match; 304 original attempts reconstructed; zero actual request protocol failures. Recomputed saved-response diagnostics retain the 10 mismatch finding.
- Baseline evidence: 221 candidate rows; 198 canonical spans traceable (117 exact and 81 whitespace-only), 23 unmatched. All 198 registry rows map to selected Stage A candidates and stable IDs.
- Offline v3.1: 71 fully admitted, 24 partially admitted, 25 unresolved presence, 0 technical failures. Presence: 79 Present admitted, 16 Absent admitted, 5 Present unresolved, and 20 Uncertain unresolved. The exact denominator stays 120.
- Bounded repairs: five queued cases, three bells and two birds; zero flowers queued because no case met the same technical repair criteria. All five completed with two substantive requests each (10 total), zero retries, pinned model digest, one worker. Six new evidence spans passed canonical-source checks. Three previously unresolved presences became admitted Present; two model conflicts remained Uncertain. One focal bird function proposal passed claim-reference checks. It is unreviewed, not human-supported.
- Post-repair: 71 fully admitted, 27 partially admitted, 22 unresolved presence, 0 technical failures; 82 admitted Present, 16 admitted Absent, and 22 unresolved. Thirty-one retained function proposals occur across 28 cases. These adaptive results are reported separately from the uniform offline replay.
- GPU: RTX 5060 Ti (16,311 MiB), NVIDIA Docker runtime; Ollama reported the pinned Qwen2.5 14B digest at 100% GPU and 16,384 context during the repair run. The runner image ID, GPU observations, bundle and output checksums are recorded under `03_gpu_repair/`.
- Acceptance: all 120 output rows, 233 offline claim dispositions, 48 stratum cells, and repair transitions are present. The final G0–G4 audit passes with zero dangling admitted references, unsupported global absences, false `None_supported` states, or post-repair evidence dependency errors. Offline repeat replay matched byte-for-byte on the nine principal output artifacts.

## Consolidated result table

| Result set | Family | Selected | Admitted P / A / U | Unresolved presence | Function claims / cases | Repairs completed | Frozen v3 quarantined |
|---|---:|---:|---:|---:|---:|---:|---:|
| v3_original | bells | 40 | 19 / 0 / 4 | n/a | 10 / 9 | 0 | 17 |
| v3_original | flowers | 40 | 24 / 0 / 0 | n/a | 2 / 2 | 0 | 16 |
| v3_original | birds | 40 | 25 / 2 / 1 | n/a | 14 / 12 | 0 | 12 |
| v3_original | TOTAL | 120 | 68 / 2 / 5 | n/a | 26 / 23 | 0 | 45 |
| v3_1_offline | bells | 40 | 22 / 8 / 0 | 10 | 10 / 9 | 0 | 17 |
| v3_1_offline | flowers | 40 | 28 / 4 / 0 | 8 | 4 / 4 | 0 | 16 |
| v3_1_offline | birds | 40 | 29 / 4 / 0 | 7 | 16 / 14 | 0 | 12 |
| v3_1_offline | TOTAL | 120 | 79 / 16 / 0 | 25 | 30 / 27 | 0 | 45 |
| v3_1_post_repair | bells | 40 | 23 / 8 / 0 | 9 | 10 / 9 | 3 | 17 |
| v3_1_post_repair | flowers | 40 | 28 / 4 / 0 | 8 | 4 / 4 | 0 | 16 |
| v3_1_post_repair | birds | 40 | 31 / 4 / 0 | 5 | 17 / 15 | 2 | 12 |
| v3_1_post_repair | TOTAL | 120 | 82 / 16 / 0 | 22 | 31 / 28 | 5 | 45 |

For frozen v3, the separate historical statuses are 74 valid, 1 valid partial coverage, and 45 quarantined; the v3.1 disposition columns are intentionally blank for that row because the vocabularies differ. Raw model presence and technical coverage remain in `04_comparison/comparative_feasibility_table.csv`.

## Tests and commands

Python 3.15.2 and jsonschema 4.26.0 in the supplied environment; the archived v3 requirements were used. Full pinned runtime details are in `01_protocol/runtime_versions.txt`. Commands run:

```bash
# Run from the workspace root
python hidden_motifs/runs/three_motif_harmonization_v3_1/scripts/test_v31.py
python hidden_motifs/runs/three_motif_harmonization_v3/scripts/test_v3_runner.py
python hidden_motifs/runs/three_motif_harmonization_v3_1/scripts/replay_v31.py --source hidden_motifs/runs/three_motif_harmonization_v3 --out /tmp/three_motif_v31_repeat --strict-provenance
python hidden_motifs/runs/three_motif_harmonization_v3_1/scripts/validate_v31.py --source hidden_motifs/runs/three_motif_harmonization_v3 --offline hidden_motifs/runs/three_motif_harmonization_v3_1/02_offline --out hidden_motifs/runs/three_motif_harmonization_v3_1/04_comparison/postrepair_acceptance_audit.json
python hidden_motifs/runs/three_motif_harmonization_v3_1/scripts/merge_v31_repairs.py --source hidden_motifs/runs/three_motif_harmonization_v3 --root hidden_motifs/runs/three_motif_harmonization_v3_1 --gpu-output hidden_motifs/runs/three_motif_harmonization_v3_1/03_gpu_repair/remote_output
python hidden_motifs/runs/three_motif_harmonization_v3_1/scripts/report_v31.py
```

The existing replay output directory was populated before this final summary; a second replay in `/tmp/three_motif_v31_repeat/02_offline/02_offline` matched annotations, claims, normalization, coverage, evidence registry/ledger, queue, and summary byte-for-byte. Test logs are in `01_protocol/`. GPU raw payloads are in `03_gpu_repair/remote_output/repair_attempts/`; each contains request/response hashes and payloads. No `.env`, private join key, reader answers, reader keys, unqueued common-panel cases, or original corpus archive is included.

## Human and historical limits

Reader Round 1 remains **0/48 completed**. No Round 1 lock exists; Round 2 has not begun and must start at least 14 days after an actual Round 1 lock. No human agreement, interpretive support, or blind-validation claim is made.

The bounded 24-case date audit preserves unresolved exact-version and first-publication questions. Metadata for all 16 core bibliography entries was checked against primary publisher/journal/archive records; three entries retain full-text or archival-date limitations. D-ETM availability is 112/120 (38 bells, 39 flowers, 35 birds); missing profiles remain missing.

**Decision:** qualified GO for common retrieval/engineering and researcher-led contextual interpretation. Keep symbolic functions provisional until actual reader review. No corpus-wide motif prevalence, model accuracy, or historical-change claim follows from this feasibility package.
