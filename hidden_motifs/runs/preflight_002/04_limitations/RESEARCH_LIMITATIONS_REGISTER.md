# Research limitations register — preflight_002

| Limitation / evidence | Current result | Claims affected | Handling before research |
|---|---|---|---|
| Human review absent | 0 of 24 blind cases annotated; no second reader | Human-validated motif presence, symbolic functions, agreement/reliability | Keep F1/F3 blocked; complete independent review before interpretive claims |
| Original annotation schema failures | 2 of 160 invalid (`legacy_002922`, `legacy_004520`); both excluded from admission | Any use of those labels | Preserve originals; repair log documents context-limit failure; human review required |
| Evidence spans in original baseline | 147 total; 108 exact/unique, 34 not found, 5 ambiguous | Original evidence claims | Preserve original audit and disposition each span; do not claim all originals verified |
| Targeted Stage A candidate quotes | 48 returned across 26 cases; 14 exact within their declared segment, 34 rejected as nonmatching/ambiguous | Repaired model evidence | Only exact segment quotes were allowed into Stage B; rejected quotes remain in stage A ledger |
| Repaired model evidence | 25 Stage B cases; final file has 97 evidence spans, all traceable to frozen prompt/canonical text | Model-supported evidence only | Traceability is not motif relevance or interpretive correctness; no quote counts as human-adjudicated |
| Unsupported positive baseline cases | 11 originally positive cases without verified spans: 4 revised to Absent by Stage B, 3 receive provisional model-supported presence evidence, 4 remain quarantined as unsupported positives | Presence and function claims | Consult `original_unsupported_positive_disposition.csv`; all remain provisional; human review needed |
| Remaining unresolved original quotes | 39: 11 received a Stage B disposition, 28 quarantined with no replacement evidence | Claims based on original quotations | Original quotes and dispositions remain in `evidence_ledger.csv`; repaired file does not hide baseline failures |
| Model/runtime context | Qwen 2.5 14B, digest recorded in manifest; remote inference used a 4096-token context. Two long-prompt cases were not completed | Full-poem interpretation for two cases | Never imply prompts were truncated successfully; leave both cases excluded pending human review or a documented staged method |
| Stage B vs. original instructions | Repairs used clarified codebook addendum; original labels used v1.0 | Model-to-model comparisons | Report as a development intervention, not held-out performance or a pure same-prompt comparison |
| Dates | Targeted audit: 33 unique poems; 6 high, 2 medium, 1 partial, 24 unknown. Corpus date register lacks individual composition/first-publication years | Historical prevalence and symbolic change | Use sourced first-publication dates for selected texts; composition year separately; operational bins only exploratory |
| Date-sensitive versions | *The City in the Sea* and *The Daemon of the World* may cross a period boundary | Historical period estimates | Compare corpus text/version with dated source before assigning primary period |
| Author concentration | Leading author is about half of early-period candidates in several families | Historical change and prevalence | Preserve author-balanced and author-clustered analyses; do not drop authors automatically |
| Segmentation provenance | Analysis segmentation has exact offsets; 13,751/91,235 model segments lack exact source mapping | Original model segment-localization claims | Use the separate analysis segmentation for locality; do not claim exact source evidence for unmapped model chunks |
| Model coverage | D-ETM profiles cover 9,543/12,123 poems | D-ETM comparisons | Restrict to common-subset comparisons; retain missing values and never impute zeros |
| Affinity semantics | HDBSCAN-derived centroid cosine values, not posterior probabilities | Cross-model score comparisons | Keep score scales distinct; no probability normalization or accuracy claim without independent validation |
| Literature scope | Focused review only; evidence depths vary from full article sections to abstract/metadata and publisher descriptions | Novelty / priority claims | Avoid “first” claims; broaden literature search during actual research |

## Explicitly deferred

No model retraining, full-corpus annotation, final threshold calibration, comprehensive date verification, formal historical significance tests, centroid-geometry reconstruction, corpus expansion, or motif–theme network construction was performed. These are research-phase activities only if the pilot warrants them.
