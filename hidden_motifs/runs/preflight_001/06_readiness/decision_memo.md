# Pre-research decision memo — preflight_001

## Decision

The bounded pre-research phase is complete. Proceed to a **human-validated pilot** under the standalone proposal v1.2 draft; do not yet make corpus-wide claims about motif presence, symbolic function, or historical change. The localization results make extent a useful explanatory variable to test, while contextual reliability and date coverage remain qualified.

## Main results

- The canonical corpus contains 12,123 poems and 89 author labels. The current D-ETM export has 9,543 poem profiles; 2,580 canonical poems have no profile. The older 8,064-poem snapshot has no matched eligibility ledger. The 59-facet hierarchy and dashboard IDs reconcile; 3,158 soft-HDBSCAN final hard labels differ from Two-Tier primary labels.
- The 86.5% hard/soft alignment and 0.6723 median own-facet affinity describe fitted poem embeddings. The 60.82% and 0.5474 values describe stanza/chunk affinities pooled to poems. They are different units. The old 1,742 residual-outlier set cannot be reconciled to the current 1,785 without old IDs.
- Raw poem-affinity columns have mean pairwise correlation 0.6966. Alternative affinity representations change matched-coverage joint selections sharply: F53×F42 yields 216 raw, 48 background-subtracted, 6 within-poem z-score, 216 percentile, and 25 residual candidates; F46×F45 yields 212, 37, 6, 212, and 13. These are sensitivity results, not accuracy comparisons. The 12 predeclared pair author-sensitivity table is in `pair_author_sensitivity.csv`; author concentration remains a control, not an exclusion rule. No centroid-vector artifact was available for a separate geometry audit.
- Lexical retrieval identified 989 bell, 3,747 flower/garden, and 4,440 seasonal poem-family candidates. Multi-segment recurrence was 25.2%, 42.9%, and 41.5%, respectively; the pattern persists across length and segment-count strata. This is descriptive candidate extent, not confirmed motif localization or causal evidence of model detection.
- Qwen 2.5 14B annotated all 160 score-blind sample poems (80 per principal family). It marked 36 bell and 35 flower poems Present, but the stratified sample is not representative. Of 147 evidence spans, 108 (73.5%) had exact or uniquely recovered offsets. The separate 24-poem blind human packet is prepared but unannotated; no human reliability is established.
- The date audit sampled 20 poems per family (40 family rows, 33 unique poems). The full date register has no composition-year or first-publication-year values. Two version-sensitive examples may cross a broad period boundary.
- The focused review of 11 references supports a narrow contribution around span-grounded motif extent and motif–theme relationships, not general motif detection or trope diachrony. The review is not systematic and cannot establish priority.

## Readiness and next work

The corpus, lexical retrieval, localization, score-blind annotation workflow, targeted date audit, and focused literature artifacts are available. The proposal v1.2 draft states H1–H5 as future falsifiable hypotheses and preserves uncertainty in the direction of the extent comparison. The human-validation gate remains blocked until the blind review is completed. For historical claims, source first-publication dates for the poems used and record composition/version uncertainty separately.

## Scope boundaries

No model retraining, full-corpus annotation, final threshold calibration, centroid-geometry claim, comprehensive date audit, formal significance test, motif–theme network construction, or corpus expansion was undertaken. Seasonal imagery remains a separate exploratory family.
