# Step 1 source-integrity continuation — Review 26

Review 26 adds a complete source hierarchy for Ella Wheeler Wilcox’s *Poems of Passion* (PG16776), whose earlier source rule excluded contents and illustration matter but contained no poem units. The revised book profile now identifies the printed poems and separately types front matter and non-poem material. The full source rebuild, identity maintenance, two-thread audit, and reconstruction checks passed.

| Measure | Review 25 | Review 26 |
| --- | ---: | ---: |
| Source occurrences | 8,582 | 8,586 |
| Canonical identities | 8,581 | 8,585 |
| Checked source boundaries | 3,711 | 3,796 |
| Remaining source cases | 1,468 | 1,447 |
| Source-supported candidates | 7,113 | 7,138 |
| Pending identity pairs | 17 | 17 |
| Full audit threads observed | 2 | 2 |

These are changing-cohort workload counts, not a controlled accuracy comparison. All 8,586 source texts and source/model offset maps reconstruct from frozen spans. All 8,555 original legacy records remain accounted for; the seven baseline research artifacts remain unchanged. The test evidence records 138 tests and three subtests passing. No candidates are analysis-ready; independent human reviews and date certifications remain at zero.

## PG16776 source accounting

The review identifies **85 primary poem units** and **12 typed non-poem/context regions**. It excludes the 57-line illustration-list region and 49 exact image-caption/illustration lines. Every one of the source’s 2,413 nonblank lines is accounted for by a poem, a typed region, or an exact omission. All 85 model reconstructions and offset maps pass. The first attempted ending annotation failed the independent ending check and is preserved as a diagnostic; the corrected report passes and retains the failed draft separately.

The earlier empty-work source rule is superseded in the new central merge while the frozen prior rule remains archived. Automated acceptance does not establish literary interpretation, original authorship, or dates.

## Frozen outputs

Validated outputs are under `data/runs/review26-source-rebuild/`, `review26-canonical-maintenance/`, `review26-final-audit/`, `review26-final-repair-queue/`, and `review26-validation/`. The source merge is `data/runs/review26-central-merge/`. The successful book review and acceptance are under `review32-review-pg16776/` and `review32-review-pg16776-acceptance/`; `review31-review-pg16776-failed-ending/` preserves the initial unsuccessful draft.

Two reviewers continue step 1. This source-integrity run does not validate the topic taxonomy or historical prevalence estimates, and does not authorize full-corpus historical analysis.
