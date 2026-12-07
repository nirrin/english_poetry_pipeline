# Research proposal v1.2 — draft

## Working title

**Where Motifs Gather: Bells, Flowers, and Their Thematic Functions in English Poetry, 1798–1929**

## Abstract

This project asks: **How do recurring poetic motifs shift their thematic associations and symbolic functions across 1798–1929, beyond what dominant-topic classifications reveal?** It combines transparent lexical retrieval, exact-span and segment localization, existing poem-level topic-model signals, and contextual annotation of complete poems. Lexical matches and model affinities are candidate evidence, not ground truth. A score-blind structured LLM annotation of 160 poems demonstrates that full-text annotation can be produced at scale, but is provisional: only 108 of 147 model-returned evidence quotations have exact or uniquely recovered offsets, and no human reliability study has been completed. Interpretive claims will therefore depend on blind human review, with uncertainty retained. Historical analysis will use sourced first-publication dates as the primary observable chronology, record composition dates separately, and flag version-sensitive texts. The study does not claim a new general-purpose motif detector; its proposed contribution is a corpus-specific, span-grounded comparison of motif extent and motif–theme relationship, with validation against human readings.

## Research questions

1. How often are bells and flowers/gardens present as meaningful motifs rather than incidental lexical matches, and how do expression, extent, and significance differ?
2. Do motif occurrences concentrated in one passage show different topic-model detection patterns than motifs recurring across multiple analysis segments, after accounting for poem length, segment count, author, and lexical ambiguity?
3. What themes and symbolic functions are associated with each motif, and can readers distinguish direct, contextual, incidental, or absent relationships consistently?
4. How do validated motif–theme relationships vary over time when dates and text versions are bibliographically supported?

Seasonal imagery is a separate exploratory family. It will not be merged with flowers or treated as a confirmatory outcome in the primary comparison.

## Falsifiable hypotheses

These hypotheses will be tested only after human review and date-provenance work. Pre-research results motivate them but do not count as confirmation.

- **H1:** Dominant-topic assignment misses some independently verified motif references.
- **H2:** Bells and botanical/seasonal imagery differ in extent after accounting for poem length and segmentation; the direction is not assumed.
- **H3:** At least some independently verified motif–theme relationships remain after controls for general semantic affinity.
- **H4:** Conditional theme or symbolic-function distributions given a motif vary over time beyond changes in overall motif/theme prevalence and author composition.
- **H5:** Combining independent retrieval streams improves held-out motif retrieval or interpretation over individual streams.

Additional facet pairs, seasonal analyses, and threshold comparisons remain exploratory; no result will be used to choose a favorable hypothesis after inspection.

## Corpus and evidence

The working corpus contains 12,123 poems and 89 author labels. Lexical retrieval identifies 989 bell, 3,747 flower/garden, and 4,440 seasonal poem-family candidates. A separate exact-offset analysis segmentation contains 103,830 segments. Localization results show multi-segment recurrence in 25.2% of bell candidates, 42.9% of flower/garden candidates, and 41.5% of seasonal candidates. Median segment coverage is 0.125 for bells and 0.250 for each other family. This makes extent a useful candidate explanatory variable, but not a causal or performance result.

The current D-ETM artifact contains poem profiles for 9,543 poems, while the HDBSCAN catalog and canonical corpus contain 12,123. Topic-model evidence will be compared only where available and will retain its model-specific scale and coverage. No unsupported normalization will be used to claim that cosine affinities and D-ETM posteriors are equivalent probabilities.

## Methods

### Candidate retrieval and localization

Use versioned family lexicons and preserve exact textual spans, ambiguity flags, poem length, segment count, author, and operational date. Report candidate counts and single-segment poems separately. For each family, calculate segment coverage, lexical occurrences per 100 words, single-passage versus recurring status, and the difference between maximum and weighted-mean family-facet affinity. Report length- and segment-count-stratified results and author-balanced sensitivity. The current localization analysis is descriptive; later inference will model or stratify these covariates rather than treat raw recurrence comparisons as causal.

### Contextual validation

Use the supplied codebook to review the 24-poem blind packet, then lock human labels before opening the sampling key. A second reader should annotate at least a subset, with disagreements and uncertain cases retained. Annotate motif presence, literal/figurative/implicit expression, localized/recurring/pervasive extent, significance, independently identified themes, symbolic functions, motif–theme relationship, and exact evidence spans. Record agreement separately for categorical dimensions and open-ended interpretation. Expand annotation only after reviewing this pilot.

The Qwen 2.5 14B annotation of 160 poems is a workflow feasibility result, not ground truth. Its sample was stratified across candidate/model agreement and disagreement groups; sample percentages are not population precision estimates. Evidence offsets are imperfect, and human adjudication is required. The 24-item blind review is not yet complete.

### Topic-model comparison

Compare motif evidence with existing Two-Tier, soft HDBSCAN affinity, and D-ETM outputs while preserving distinct units and missingness. Evaluate lexical-only, model-only, and agreement/disagreement cases. Keep raw and adjusted affinity rankings as sensitivity analyses; do not choose a threshold or transformation from agreement with the same model-derived labels. Evaluate localization as a possible explanation of detection differences, controlling for length, segment count, author concentration, and ambiguous senses.

### Historical dating and analysis

The current 12,123-row date register has no populated poem-level composition-year or first-publication-year fields. The targeted audit identified within-period discrepancies and two version-sensitive cases that could cross a broad period boundary. For selected texts, source first-publication year as the primary date, store composition year separately, and flag version uncertainty; never substitute a retrospective collection date for first publication. Historical analysis remains exploratory until the poems entering each estimate have adequate date provenance. Report author-balanced and date-uncertainty sensitivity. No historical significance test or five-period claim is made at the pre-research stage.

## Literature and contribution

Prior work already addresses computational poetic motifs and themes, diachronic tropes, computational literature classification, segmentation sensitivity, and LLM literary interpretation. The contribution is therefore not motif detection or trope change in general. The provisional contribution is a span-grounded, human-checked comparison of concrete motif extent and motif–theme relationships, considered alongside existing topic-model signals, in this corpus. The literature review is focused rather than systematic and cannot establish priority; the research gap and evidence matrix document that limitation.

## Limitations and scope boundaries

- Lexical candidates are not confirmed motifs; model affinities are not calibrated motif probabilities.
- The contextual LLM sample is enriched and provisional; human annotations and second-reader reliability remain outstanding.
- 13,751 model chunks lack exact source offsets; localization claims therefore use the separate exact-offset analysis segmentation.
- Corpus years do not consistently represent composition or first-publication dates; historical claims require sourced subsets.
- The leading author contributes about half of early-period candidates in several families, so author concentration is a material confound.
- No HDBSCAN or D-ETM retraining, full-corpus annotation, final threshold calibration, comprehensive date audit, corpus expansion, or formal historical significance testing is in scope before the research phase.

## Proposed sequence

1. Complete blind human annotation of the prepared 24-poem packet and, if feasible, a second-reader subset.
2. Refine the codebook based on disagreements; decide whether the annotation construct is sufficiently stable for a larger study.
3. Source dates for the subset entering historical comparisons and resolve version-sensitive poems.
4. Freeze the analysis plan, including author, length, segmentation, and ambiguity controls.
5. Conduct the research-phase annotation and historical analysis only after the pilot review.

## Status

This is a new standalone draft based on the available pre-research implementation plan and the evidence in `preflight_001`. The checked-in `thesis_proposal_dh_metapoetics.md` addresses a different project and was not overwritten. The present draft intentionally leaves final sample size, date bins, thresholds, and historical tests open until human review and advisor feedback.
