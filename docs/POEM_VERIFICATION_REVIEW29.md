# Step 1 source-integrity continuation — Review 29

Review 29 upgrades two existing source hierarchies to explicit-only v3 and runs source reconstruction, canonical maintenance, and the full two-thread audit. The most consequential boundary check restores the full *Dover Beach* unit, including “The Sea of Faith” section and its final verse, as one poem.

| Measure | Review 28 | Review 29 |
| --- | ---: | ---: |
| Source occurrences | 8,586 | 8,583 |
| Canonical identities | 8,585 | 8,582 |
| Checked source boundaries | 3,819 | 3,852 |
| Remaining source cases | 1,444 | 1,408 |
| Source-supported candidates | 7,141 | 7,174 |
| Pending identity pairs | 17 | 17 |
| Full audit threads observed | 2 | 2 |

These cohorts change between runs. All 8,583 rebuilt texts and source/model offset maps reconstruct from frozen spans. All 8,555 original legacy records remain accounted for; all seven baseline research artifacts remain unchanged. The existing test evidence records 138 tests and three subtests passing. No candidates are analysis-ready. Independent human reviews and individual-date certifications remain at zero.

## Source books

- **Matthew Arnold, PG13364, *Sohrab and Rustum, and Other Poems*:** 34 works and 48 typed regions partition all 7,365 nonblank source lines. The prior registry treated “The Sea of Faith” as a separate unit; it is retained within a single *Dover Beach* span at lines 3962–4003. All 34 endings match the corresponding HTML work boundaries and all v3 maps pass. Three genuine source/HTML text discrepancies remain explicit holds: *A Summer Night* (“depart”), *Epilogue* (ligature/spelling differences), and *Rugby Chapel* (two missing-letter differences). No poem text was changed.
- **Emily Dickinson, PG2678, *Poems*, Series One:** 116 units (introductory verse plus 115 numbered poems), nine typed regions, and 123 exact marker/heading removals. The numbered poems, introductory verse, and separately linked manuscript variant have source/HTML evidence. All 1,748 nonblank source lines are accounted for; v3 reconstruction, offset, and metadata checks pass. Collection-level credit and poem-date uncertainty remain distinct from poem-level authorship/date verification.

## Frozen outputs

Validated outputs are under `data/runs/review29-source-rebuild/`, `review29-canonical-maintenance/`, `review29-final-audit/`, `review29-final-repair-queue/`, and `review29-validation/`. Source rules/profiles and the prior resource snapshot are archived in `review29-central-merge/`. Book reviews and acceptance records are under `review34-review-pg13364/`, `review34-review-pg13364-acceptance/`, `review37-review-pg2678/`, and `review37-review-pg2678-acceptance/`. Earlier Review19 dossiers were not modified.

Two source reviewers continue step 1 on Frances Ellen Watkins Harper’s PG679 and William Ernest Henley’s PG1568. Edward Lear’s PG13646 has passed isolated review and is queued for integration into the next batch. Source verification does not validate theme labels or authorize the historical-prevalence release.
