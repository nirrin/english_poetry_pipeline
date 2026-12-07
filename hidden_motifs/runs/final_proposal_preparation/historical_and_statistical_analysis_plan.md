# Historical and statistical analysis plan

## Dates and eligibility

For confirmatory historical analyses, primary date is the first publication of the relevant poem/version. Track composition year separately; collection publication and operational corpus year are proxies, not substitutes. Record source, confidence, version, year interval and bin assignment. Do not date all records now. Date both motif-positive and comparison populations for prevalence; conditional function analysis needs reliable dates for motif-positive cases. The existing targeted audit has 24 unknown-confidence poems among 33 unique poems, so full-span confirmation remains conditional. If coverage is weak, use a narrower sourced period/population or report proxy-date patterns as exploratory only.

Existing exploratory bins: 1798–1836, 1837–1880, 1881–1900, 1901–1913, 1914–1929. Confirm or change these before inference based on historical rationale and eligible-case/common-support coverage, not observed significance. Use decade-level analysis only where counts support it.

## Estimands

1. **Motif prevalence:** `P(M present | period)` over all eligible dated poems (or explicitly weighted probability sample).
2. **Theme association:** `P(T present | M present, period)`, with the overall `P(T | period)` base rate and non-motif comparisons shown. Direct/contextual links are outcomes distinct from theme co-presence.
3. **Symbolic function:** `P(F_k supported | M present, period)` over independently supported motif-positive units. Report uncertain/missing separately. Occurrence-level and poem-family-level rates are distinct; multi-label marginal function rates may sum above 100%.

## Controls and inference

Report counts, eligible denominators, missingness and descriptive rates before models. Present poem-weighted and equal-author summaries as different estimands; test leading-author exclusion and leave-one-author-out sensitivity. Control for length, segment count, form/genre where reliable, family, lexicon breadth, retrieval stratum, date/version uncertainty and author composition. Use author-clustered uncertainty or an author-level bootstrap and check cross-period common support; do not imply within-author change where author-period overlap is inadequate. Apply sampling weights for stratified reference data. Predeclare a finite family of function contrasts and control multiplicity (for example, FDR) within that family.

Illustrative H4 model, only if eligible sample supports it: `logit P(F_k=1 | M=1) = intercept + period + length + form + author_effect`. Choose a separate binary function outcome or a suitable multilabel/multilevel model after the pilot; sparse functions may require descriptive reporting or categories frozen before confirmatory analysis. For H2, model detection from extent and controls as an association, not a causal effect. Include date-interval sensitivity and missingness sensitivity. Do not set numeric pass thresholds now; freeze analysis-specific rules before confirmatory labels/outcomes are examined.
