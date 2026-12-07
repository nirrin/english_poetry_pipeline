# Localization experiment findings

**Run:** preflight_001, 2026-12-02. `lexical_localization.csv` maps each lexical hit to the exact-offset, non-overlapping analysis segment. The candidate population is 989 bells, 3,747 flowers/gardens, and 4,440 seasonal poem-family rows. Periods and dates are operational corpus metadata.

## Results

| Measure | Bells | Flowers/gardens | Seasonal |
|---|---:|---:|---:|
| Lexical candidate poems | 989 | 3,747 | 4,440 |
| Poems with hits in 2+ segments | 249 (25.2%) | 1,606 (42.9%) | 1,843 (41.5%) |
| Single-passage poems (one hit-bearing segment) | 740 (74.8%) | 2,141 (57.1%) | 2,597 (58.5%) |
| Candidate poems that are single-segment poems | 6 (0.6%) | 29 (0.8%) | 29 (0.7%) |
| Median segment coverage | 0.125 | 0.250 | 0.250 |
| Median lexical occurrences per 100 words | 0.317 | 0.743 | 0.699 |
| Median family-affinity max minus weighted mean | 0.126 | 0.109 | 0.103 |

“Recurring” means the motif has a hit in at least two analysis segments. “Single passage” means one hit-bearing segment, even if there are multiple word matches within it. This preserves the distinction between repeated lexical mentions and recurrence across passages. The 6/29/29 one-segment poems are reported separately because any hit necessarily covers their only segment.

## Length and segmentation controls

Within length quintiles, the multi-segment rate is consistently higher for flowers than bells, and higher for seasonal imagery than bells. The first-to-fifth quintile rates are 15.8% to 40.2% for bells, 26.9% to 69.9% for flowers, and 19.1% to 76.2% for seasons. Segment-count strata show the same ordering: for poems with 3–4 segments the rates are 11.2%, 29.5%, and 25.2%; for 5–8 segments they are 17.5%, 41.2%, and 40.0%. Recurrence therefore is not explained solely by having more segments, though long poems have more opportunity for it. The top word-count bin is unusually broad (up to 126,238 words), so the size and contents of very long records should be checked before treating it as ordinary poem length.

Among lexical candidates, the mean family weighted-mean affinity is very similar for single-passage and recurring poems: bells 0.443 vs 0.447; flowers 0.494 vs 0.512; seasonal 0.485 vs 0.495. At the exploratory ≥0.65 threshold, weighted-mean support is rare for bells (1.1% single-passage, 0.4% recurring), and modest for flowers (8.1%, 7.5%) and seasons (5.6%, 4.7%). The maximum-pooling support rates are higher among recurring than single-passage poems (13.1% vs 29.3% bells; 25.5% vs 49.2% flowers; 21.2% vs 42.5% seasons). This is compatible with a local-peak advantage under max pooling, but it does not show that localization causes topic detection: maximum pooling is mechanically more permissive, the threshold is exploratory, and these are lexical candidates rather than validated motifs.

## Ambiguity and author controls

Lexicon-marked ambiguous-only candidates recur less than direct-tier candidates: 9.7% vs 27.6% for bells, 19.4% vs 50.9% for flowers, and 30.1% vs 54.4% for seasons. This supports keeping ambiguous senses separate, but “ambiguous-only” is a lexicon tier, not a contextual judgment. Leading-author shares in the candidate pools are 12.8% for bells, 10.7% for flowers, and 9.3% for seasons; equal-author mean recurrence is 30.0%, 42.2%, and 43.4%, respectively. Author-level rates are retained in `localization_by_author.csv`; author balance does not establish motif validity.

## Interpretation and limits

The extent distinction is descriptively meaningful: bells are less often distributed across multiple segments than flower and seasonal candidates, even within length and segment-count strata. However, the experiment does not yet establish that localization explains model detection or that the candidate words mark literary motifs. A targeted contextual validation must confirm ambiguous uses and motif presence. The affinity comparison uses the maximum relevant family score for the max and weighted-mean aggregation separately; the difference is an affinity-pooling sensitivity measure, not a stanza-localized score.

Segmentation uses blank-line stanzas, with the documented four-line fallback for poems lacking blank lines. It is an analysis segmentation, not the upstream model's 91,235 chunk segmentation. Estimates are corpus-descriptive; no significance test or final cutoff was applied.

## Files

- `lexical_localization.csv`: one poem-family row, counts, segment coverage, lexical occurrence rate, ambiguity, and family-specific affinity difference.
- `localization_summary.csv`: family-level measures.
- `localization_by_length.csv`, `localization_by_segment_count.csv`, `localization_by_ambiguity.csv`, `localization_by_detection.csv`, and `localization_by_author.csv`: descriptive controls and model-detection comparisons.
- Analysis script: `hidden_motifs/scripts/run_localization_experiment.py`.
