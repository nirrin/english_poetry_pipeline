# Pre-research final handoff — preflight_003

## Decision

Pre-research development is closed. Proceed to a bounded **exploratory research pilot**. Independent literary validation and sourced historical dates remain prerequisites for stronger confirmatory claims, not for beginning the pilot. Proposal v1.2 is included as a standalone handoff document.

## Frozen sources and recovery

The supplied preflight_001 and preflight_002 archives were retained unchanged and hashed in `00_manifest/manifest_003.json`. The deterministic recovery audit found 48 Stage A quotation candidates: 14 exact matches, 31 uniquely recoverable whitespace-only matches and 3 unresolved quotations. The 45 locatable candidates affect 14 `(poem_id, family)` cases. Independent checks joined all 160 prompt bodies exactly to the local canonical Parquet and rechecked all 45 recovered/exact spans against canonical offsets. This is a traceability result only.

## Active annotations and reporting

No new Stage B inference was run. The active set remains the preflight_002 repaired JSONL by reference. It contains 160 selected cases: 158 schema-valid, 62 Present, 95 Absent, one Uncertain and two INVALID. Of 62 model-positive cases, 52 have at least one traceable quotation and 10 lack traceable support; these remain quarantined. The prior 002 audit found 97/97 retained quotes traceable. Recovered Stage A candidates were not merged into these interpretations. Corrected explicit stratum counts are in `02_annotation_repair/annotation_summary_by_stratum_003.csv`.

## Validation and literary feasibility

The 24-case blind packet remains 0/24 complete. Path B is explicitly selected: model-assisted exploratory design, with independent validation moved to the first research-phase task. No human metrics were invented. Model labels and recovered quotations remain provisional and cannot establish literary relevance or symbolic-function reliability.

## Contribution and limitations

The revised standalone proposal keeps bells and flowers central, seasons exploratory, and uses exact-span close reading alongside corpus-scale analysis. It cites prior work on poetic topic modeling, diachronic tropes, motif annotation, poem-level theme classification, segment size, and LLM literary interpretation; it claims no methodological priority. Targeted publisher/ACL/journal records were checked for cited bibliographic details. Boutin’s study of bells in nineteenth-century French poetry and Parton’s study of floral discourse in Clara Schumann’s lieder provide comparative literary context, not evidence for this English corpus. This remains a focused—not systematic—review.

D-ETM coverage remains 9,543/12,123 poems (78.7%), with possible non-random missingness. The historical date register has unknown confidence for 24 of 33 audited poems; sourced first-publication years are required for confirmatory historical claims. No model retraining, corpus expansion, comprehensive dating, full-corpus annotation, threshold calibration or significance testing was performed.

## Readiness

Technical readiness: qualified pass for reproducible retrieval and span-level recovery. Literary pilot readiness: exploratory only; independent review is deferred. Confirmatory readiness: conditional on human validation, evidence quality, and sourced dates.

The research-phase backlog and acceptance matrix define the remaining work. This is the stop point for pre-research development.
