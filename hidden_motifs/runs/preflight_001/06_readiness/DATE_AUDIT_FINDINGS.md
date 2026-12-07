# Targeted historical date audit findings

**Audit sample:** 20 bells candidate records and 20 flowers/gardens records, four per operational period. The family samples overlap, yielding 33 unique poems across 40 poem-family rows. The sample was intentionally weighted toward retrospective collection records, year mismatches, and issue flags; it is not a random accuracy estimate.

## Main result

The existing year field is not consistently a poem composition year, first-publication year, or collection-publication year. In the full 12,123-row date register, **composition-year and first-publication-year fields are empty for every poem**. Collection/source-edition metadata exist for subsets but often describe retrospective volumes. In this 40-row risk-targeted sample, 29 rows are marked retrospective collections and 7 lack a matched book-level registry. Consequently, the current dates are not yet sufficient as unqualified poem-level historical dates.

The audit does find cases where operational years correspond to poem-level publication. Poe’s “The Raven” is first published in 1845 and “Tamerlane” in 1827, matching their current year values. Other cases demonstrate ambiguity or error: Meredith’s “Chillianwallah” is located in a 1849 periodical, while the current year is 1851; Whittier’s “Pennsylvania Hall” documents its reading at the dedication on May 15, 1838, while the current year is 1837; Poe’s “The City in the Sea” exists as an early 1831 version titled “The Doomed City” and a current-title revised draft from 1845; Shelley’s “The Daemon of the World” may combine a 1816 first part with a second part printed in 1839. Exact source citations and row-level decisions are in `targeted_date_audit.csv`.

## Period implications

Most audited discrepancies remain inside the same broad period bin, so the first-pass date issues do not automatically invalidate every period summary. Two version histories can cross a bin boundary: the 1831/1845 versions of “The City in the Sea” and the 1816/1839 parts of “The Daemon of the World.” Both require exact comparison of the corpus text with the dated historical version before assigning a single year. The Pennsylvania Hall and Chillianwallah discrepancies do not cross the current broad bins, but they show why year-level provenance still matters.

The operational bins can support exploratory stratification only when the poem-level year is preserved with its source and uncertainty. For the main historical analysis, use **first-publication year as the primary observable date**, record composition year separately when documented, and carry a date interval or uncertainty flag when the text/version cannot be dated exactly. Do not substitute the later collected-volume date for a poem’s first publication date.

## Decision

The targeted audit is sufficient to design the date-provenance schema and identify version-sensitive cases, but it does **not** establish that all 12,123 years are reliable. Historical claims remain qualified until each selected poem’s first publication is sourced and the candidate subsets used for trend estimates receive focused bibliographic review. No date correction in this audit creates a validated historical trend.

## Files and reproducibility

- `targeted_date_audit.csv`: 40 family-specific rows, date fields, source links, confidence, version notes, and period-change flags.
- Preparation and enrichment: `hidden_motifs/scripts/prepare_targeted_date_audit.py` and `hidden_motifs/scripts/complete_targeted_date_audit.py`.
- Corpus-wide source inventory and original operational dates: `04_segment_provenance/poem_dates.csv`.
