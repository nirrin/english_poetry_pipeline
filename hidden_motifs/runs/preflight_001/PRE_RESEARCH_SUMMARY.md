# Pre-research feasibility summary — preflight_001

**Run date:** 2026-12-02 (Asia/Jerusalem)  
**Scope:** bounded corpus, pipeline, retrieval, localization, provisional contextual annotation, targeted date audit, and focused literature review. This run establishes feasibility and limitations; it does not establish literary claims or select final thresholds.

## Data and run versions

Run manifest: [`manifest.json`](manifest.json). Frozen input hashes and software versions are recorded there. The referenced `(...)(1)` CSV, timestamped dashboard, and `hidden_motifs_research_plan_v1_1.md` were unavailable, so the current regenerated CSV/dashboard and canonical Parquet were frozen instead. The available meta-poetics proposal is a different project and was left unchanged.

## Reconciled counts and metric scope

The canonical corpus contains **12,123 poems** and **89 author labels**; 10,338 rows are not residual outliers and 1,785 are. The current D-ETM export has **9,543 poem profiles** from 16,258 chunk posteriors, leaving **2,580 canonical poems without a profile**. Word-count-weighted reconstruction matches all 30 poem-level probabilities to maximum absolute error `5e-7` (the row-sum error is below `2.4e-7`). The 8,064-poem/13,871-chunk manifest belongs to an older run; the reason for the current 2,580 missing profiles is not assigned without a run-matched eligibility record.

The 59-facet hierarchy reconciles to 35 submacros and 13 macros through the authoritative mappings. Dashboard hard assignments match by poem ID; displayed score differences are within the expected 0.00005 rounding. There are 3,158 disagreements between current soft-HDBSCAN final hard labels and Two-Tier primary facet labels.

The **86.49%** alignment and **0.6723** median own-facet affinity are from poem embeddings used for fitting final facet labels. The **60.82%** alignment and **0.5474** median are from stanza/chunk scores pooled to poems and compared with those labels. They use different units and are retained as separate metrics. The old embedded process page's 52-facet/1,742-outlier figures cannot be compared setwise because its poem-ID set is unavailable.

## Specificity and score sensitivity

Mean pairwise correlation across the 59 raw poem-affinity columns is **0.6966**. Only 236 poems meet the plan's high-degree definition (at least 10 affinities ≥0.65), yet they account for **82.92%** of 35,930 supported poem-facet-pair occurrences. This concentration calls for author, length, and broad-semantic controls; it is not a reason to discard those poems.

At matched per-facet candidate counts, the F53×F42 joint count is 216 for raw scores, 48 for background subtraction, 6 for within-poem z-scores, 216 for facet percentiles, and 25 for linear residuals. F46×F45 is 212, 37, 6, 212, and 13 respectively. These large differences show ranking sensitivity, not that any adjusted representation is more accurate. The pair author table shows Felicia Hemans is the largest contributor to each of these common pairs (roughly 35–41%); removing that author reduces counts but leaves substantial overlaps in the broad pairs. No centroid-vector artifact was available for a separate geometric audit.

The finalizer also computed leave-largest-author-out and equal-author sensitivity for 12 predeclared facet pairs in [`pair_author_sensitivity.csv`](06_readiness/pair_author_sensitivity.csv). These remain descriptive controls; they do not validate a score transformation.

## Independent lexical retrieval

The versioned lexical retrieval produced **989 bell**, **3,747 flowers/gardens**, and **4,440 seasonal** poem-family candidates. Each family has candidates in all five operational date periods and at least 13 author labels per period. Regression cases passed for six boundary/ambiguity examples. These are candidate hits, not confirmed motifs.

Overlap is incomplete and differs by model representation. For example, 60/989 bell lexical candidates also have the Two-Tier primary label, 44/989 overlap the hard cluster, and 9/989 meet weighted-mean affinity ≥0.65. For flowers/gardens, the corresponding overlaps are 466/3,747, 626/3,747, and 294/3,747. For seasonal candidates they are 294/4,440, 320/4,440, and 211/4,440. These are set intersections, not precision or recall; lexical senses may be false positives and models may capture implicit imagery.

Early-period candidate concentration is substantial: the leading author contributes about **50.6%** of bell, **50.0%** of flower, and **46.2%** of seasonal candidates in 1798–1836. The files include period, decade, and author tables. Date fields are operational corpus metadata; they are not verified composition or first-publication dates.

## Text and segment evidence

All 12,123 canonical texts are available. A separate analysis segmentation contains 103,830 non-overlapping blocks, with exact offsets and full non-whitespace coverage; 1,731 poems without blank-line stanzas use the declared four-line fallback. The upstream modeling input has 91,235 segments. Cached embeddings and fitted poem affinities, plus weighted-mean, mean, and max segment aggregation, reconstruct exactly. Exact source offsets were recovered for 77,484 model segments; 13,751 cannot be mapped precisely because upstream preprocessing stripped or merged text. Localized claims must use the exact-offset analysis segmentation or recover those mappings.

## Localization experiment

The exact-offset analysis segmentation was used to measure lexical candidate extent; a candidate's family segment score is **maximum minus weighted-mean affinity** across the mapped family facets. Bells recur across multiple segments in 249/989 poems (25.2%), compared with 1,606/3,747 flowers/gardens (42.9%) and 1,843/4,440 seasonal candidates (41.5%). Median segment coverage is 0.125 for bells and 0.250 for each other family. Single-passage occurrence rates are 74.8%, 57.1%, and 58.5%, respectively. Median lexical occurrence density is 0.317, 0.743, and 0.699 per 100 words. The recurrence difference remains across length and segment-count strata, with author-balanced averages of 30.0%, 42.2%, and 43.4%. Thus localization is a plausible explanatory variable: bells are more often single-passage and have lower coverage, while their median max-minus-weighted-mean affinity difference is only modestly larger (0.126 vs. 0.109 and 0.103). It is not a causal or detection-performance result; lexical ambiguity, the analysis segmentation unit, and a small number of very long poems remain limitations. See [`LOCALIZATION_FINDINGS.md`](03_retrieval/LOCALIZATION_FINDINGS.md) and its CSV tables.

## Preliminary contextual validation

A stratified, score-blind sample of 160 complete poems (80 bells, 80 flowers/gardens) was annotated by Qwen 2.5 14B. The prompts withheld titles, authors, dates, model scores, assignments, strata, and expected findings. The model marked 36 bell poems (45.0%) and 35 flower poems (43.8%) as Present; the rest were mostly marked Absent. The sample is deliberately enriched for retrieval/model agreements and disagreements and is not representative, so these are not candidate precision estimates. The annotations contain separate presence, expression, extent, significance, theme, symbolic-function, and relationship fields. Of 147 returned evidence spans, 108 (73.5%) matched exact offsets or had a unique exact quote offset recovered. This supports an inspectable annotation workflow but exposes evidence-location errors requiring human correction. The 24-poem blind human packet is ready but unannotated; model judgments remain provisional and no human reliability has been established. See [`CONTEXTUAL_VALIDATION_FINDINGS.md`](03_retrieval/contextual_validation/CONTEXTUAL_VALIDATION_FINDINGS.md), [`annotation_codebook.md`](03_retrieval/contextual_validation/annotation_codebook.md), and `human_review_blind.csv`.

## Targeted date audit

The 40 poem-family audit rows cover 20 candidates per principal family and 33 unique poems. In the full date register, composition-year and first-publication-year fields are empty for all 12,123 poems. Audit examples include matching first-publication dates (Poe's *The Raven*, 1845; *Tamerlane*, 1827), discrepancies within a broad period (Whittier's *Pennsylvania Hall*; Meredith's *Chillianwallah*), and two version-sensitive cases that may cross a bin boundary (*The City in the Sea* and Shelley's *The Daemon of the World*). Use sourced first-publication year as the primary historical date, track composition separately, and flag uncertain text versions. The targeted audit sets a schema; it is not a corpus-wide date accuracy estimate. See [`DATE_AUDIT_FINDINGS.md`](06_readiness/DATE_AUDIT_FINDINGS.md) and `targeted_date_audit.csv`.

## Literature and question scope

The evidence matrix records eight directly relevant publications, while the finalizer's broader literature matrix records 11 sources including technical foundations. They establish precedents for computational poetic motifs/themes, diachronic tropes, poetry segmentation effects, and automated theme analysis. Computational motif detection, trope diachrony, or LLM interpretation alone is not a defensible novelty claim. The provisional contribution is narrower: compare independently retrieved bells and flowers/gardens at exact textual spans, assess local extent and motif–theme relationships with blinded human review, and relate judgments cautiously to existing model signals in this English-language corpus. The review is focused rather than systematic and cannot establish priority. See [`RESEARCH_GAP.md`](05_literature/RESEARCH_GAP.md), [`literature_evidence_matrix.csv`](05_literature/literature_evidence_matrix.csv), [`literature_matrix.csv`](05_literature/literature_matrix.csv), and [`bibliography.md`](05_literature/bibliography.md).

## Decisions

- **Keep for a bounded pilot:** bells and flowers/gardens as separate retrieval families.
- **Keep separate and exploratory:** seasonal imagery; do not merge it with botanical imagery.
- **Do not yet claim:** five-period change in symbolic function, calibrated motif probabilities, model superiority, or motif presence from lexical hits alone.
- **Next required evidence:** human annotation of the prepared blind subset, preferably with a second reader; source dates for poems included in historical claims; author and length controls in any later analysis. Model annotation alone does not establish literary interpretive reliability.
- **Defer:** model retraining, threshold optimization, formal historical tests, and corpus expansion.

## Artifact map

- `01_baseline/`: taxonomy, metric provenance, D-ETM reconstruction, missing IDs.
- `02_specificity/`: high-degree poems for review and author sensitivity.
- `03_retrieval/`: lexical candidate counts, overlap, periods, decades, authors, ambiguity queue, localization outputs, and contextual-validation artifacts.
- `04_segment_provenance/`: source segments, reconstruction, date and artifact inventory.
- `05_literature/`: screened references, search log, annotated bibliography.
- `06_readiness/`: acceptance matrix, decision memo, date audit, proposal v1.2 draft, proposal change list, pair author sensitivity.
- `03_retrieval/contextual_validation/human_review_blind.csv`: 24-poem human review packet with empty response fields; its separate key is not a review result.

The four bounded pre-research tasks are complete and a standalone proposal v1.2 draft is prepared. The acceptance matrix records qualified passes and remaining blocked gates with evidence paths and limitations. Localization and score-blind model annotation are complete; the human review packet remains unanswered, so literary reliability is still an open gate. Full rationale is in [`06_readiness/decision_memo.md`](06_readiness/decision_memo.md), [`06_readiness/acceptance_matrix.csv`](06_readiness/acceptance_matrix.csv), and [`unresolved_issues.md`](unresolved_issues.md).
