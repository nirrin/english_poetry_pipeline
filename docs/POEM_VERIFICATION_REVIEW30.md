# Step 1 source-integrity continuation — Review 30

Review 30 integrates Edward Lear’s *A Book of Nonsense* (PG13646) with a v3 source profile and validates the complete corpus rebuild and two-thread audit.

| Measure | Review 29 | Review 30 |
| --- | ---: | ---: |
| Source occurrences | 8,583 | 8,583 |
| Canonical identities | 8,582 | 8,582 |
| Checked source boundaries | 3,852 | 3,852 |
| Remaining source cases | 1,408 | 1,408 |
| Source-supported candidates | 7,174 | 7,174 |
| Pending identity pairs | 17 | 17 |
| Full audit threads observed | 2 | 2 |

All 8,583 reconstructed texts and source/model offset maps pass. All 8,555 original legacy records remain accounted for; the seven baseline artifacts remain unchanged. Existing test evidence records 138 tests and three subtests passing. No candidate is analysis-ready. Independent human reviews and date certifications remain at zero.

## PG13646 source accounting

The new profile preserves **113 four-line source units**: one introductory verse and 112 numbered rhymes. It accounts for all 585 nonblank prepared-source lines. All 113 limerick/image placeholders are typed and removed from model input with exact source coordinates; the illustration-list and front matter are separately classified. Frozen HTML confirms all 113 poem boundaries. The source typo `[Illustraion]` is retained. The source spelling *Philoe* and HTML spelling *Philœ* remain an explicit orthographic hold for rhyme 35; neither edition’s text was altered. The final rhyme has a matching HTML image but no plain-source illustration placeholder, and that difference is recorded.

## Frozen outputs

Validated outputs are under `data/runs/review30-source-rebuild/`, `review30-canonical-maintenance/`, `review30-final-audit/`, `review30-final-repair-queue/`, and `review30-validation/`. The central merge is `data/runs/review30-central-merge/`; the isolated PG13646 review and acceptance are under `review38-review-pg13646/` and `review38-review-pg13646-acceptance/`.

Two source reviewers continue with additional books. Source integrity remains separate from theme validation, original publication-date certification, and historical prevalence analysis.
