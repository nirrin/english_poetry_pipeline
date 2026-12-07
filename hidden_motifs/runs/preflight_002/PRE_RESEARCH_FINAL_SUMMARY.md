# Pre-research final summary — preflight_002

**Research question:** How do recurring poetic motifs shift their thematic associations and symbolic functions across 1798–1929, beyond what dominant-topic classifications reveal?  
**Scope:** Close the bounded feasibility and annotation-repair items, preserve all source predictions, and prepare proposal v1.2. No model retraining or final historical inference.

## Baseline-to-final audit

| Item | Frozen baseline | Final status |
|---|---:|---|
| Canonical poems / author labels | 12,123 / 89 | Text IDs and all 160 model-prompt texts reconcile exactly by `poem_id`; 0 text mismatches |
| D-ETM profiles / no profile | 9,543 / 2,580 | Coverage retained as partial; no missing values imputed |
| Lexical candidate poems: bells / flowers / seasons | 989 / 3,747 / 4,440 | Independent candidates, not verified literary motifs |
| Contextual model sample | 160 (80 per principal family) | All cases retained in repaired JSONL; 158 schema-valid, 2 schema-invalid and excluded |
| Original annotation evidence | 147 spans | 108 exact/unique; 34 not found; 5 repeated/ambiguous |
| Repaired current annotation evidence | — | 97/97 spans traceable against canonical prompt text; traceability is not literary validation |
| Original unsupported positives | 11 cases | 4 revised to Absent, 3 have provisional model-supported presence evidence, 4 remain quarantined as unsupported positives |
| Original unresolved evidence spans | 39 | 11 received a Stage B disposition; 28 quarantined without replacement evidence; original rows retained in ledger |
| Human blind review | 24 selected | 0/24 completed; no human–model agreement statistic exists |
| Date audit | 40 poem-family rows | 33 unique poems: 6 high, 2 medium, 1 partial and 24 unknown confidence |

The separate original and repaired audit summaries are in `02_annotation_repair/original_audit/` and `02_annotation_repair/repaired_audit/`. The finalizer rejects overwriting the source predictions; originals remain at their preflight_001 paths and a frozen copy is in `02_annotation_repair/feasibility_annotations_original.jsonl`.

## Repair work and limits

The audit identified 25 technical repair cases and two additional known semantic-risk cases. The two-stage remote Qwen 2.5 14B pass completed Stage A for 26 cases and Stage B for 25; there were no returned API errors. One very long poem was not sent through Stage A (`legacy_004520`), and one long Stage B prompt was not interpreted (`legacy_002922`). Neither was truncated or admitted. Their invalid original annotations remain explicitly excluded.

Stage A produced 48 evidence candidates; 14 matched their exact declared segment and 34 were rejected as nonmatching/ambiguous. Stage B could cite only verified Stage A evidence. The final 160-case annotation file contains 97 exact evidence spans. The 39 unresolved original quotations have all been given a disposition; this does not mean the literary issue was resolved. The current file has 62 model-positive cases; ten lack supported presence evidence and are quarantined. The six repaired positives with presence evidence are still model-supported only, not human-adjudicated.

Two examples show the remaining interpretive risks. For `json_900030_0066`, Stage A treated the roll of drums and surrounding sound as a possible bell candidate; Stage B rejected the bell motif. For `json_900030_0020`, Stage A’s quotation normalized line breaks, so it failed exact segment verification; Stage B returned a positive label without a usable evidence reference, leaving the positive quarantined. These are model disagreements/traceability issues, not human disagreement findings.

## Literary feasibility results

Bells recur across at least two analysis segments in 25.2% of bell candidates, compared with 42.9% of flowers/gardens candidates and 41.5% of seasonal candidates. The ordering persists across length and segment-count strata. These results support testing localization as a covariate; they do not prove that a motif is literary, or that localization causes topic-model misses. See `../preflight_001/03_retrieval/LOCALIZATION_FINDINGS.md`.

## Human review and agreement

F1/F3 remain **blocked** because no reviewer returned annotations. The sample key has not been disclosed to a reviewer, and the review packet remains blank. No human–model confusion matrix, agreement, kappa, dimension comparison, or disagreement cases are reported. The model-only stratum table is not an agreement analysis. See `03_agreement/HUMAN_VALIDATION_FINDINGS.md` and `03_agreement/AGREEMENT_OUTPUTS_STATUS.md`.

## Dating and literature

The date audit’s 33 unique poems include 24 of unknown confidence. The full operational date register lacks individual composition and first-publication years; two version histories may cross a broad period boundary. Historical estimates require sourced text/version dates for both the motif-positive and comparison populations. Use sourced first publication as the primary observable date and retain composition date and uncertainty separately.

The focused literature review recognizes direct precedents in poetic motif/theme modeling, diachronic tropes, motif annotation, segmentation, and LLM literary analysis. The provisional gap is the span-grounded comparison of motif extent and motif–theme/function relations with independent validation, not a claim that computational motif analysis is new. The scan is not systematic and cannot establish priority.

## Readiness decision

**Qualified GO** for proposal review and a bounded, model-assisted candidate-exploration phase. **Not ready** for independent literary-validity claims or corpus-wide historical claims. Complete the 24-case blind human review and second-reader subset if available; source dates for the research comparison population; then lock an analysis plan. A low agreement result should narrow the study, not trigger repeated model repair.

The standalone proposal v1.2 is `05_proposal/research_proposal_v1_2.md`. It states H1–H5 as future falsifiable hypotheses and keeps seasonal imagery exploratory. The unrelated meta-poetics proposal was not edited.

## New outputs

See `00_manifest/manifest_002.json`, `02_annotation_repair/`, `03_agreement/`, `04_limitations/`, `05_proposal/`, and `06_readiness/`. The private blind packet and locked key are kept in separate directories under `01_human_review/`.
