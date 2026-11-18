# Step 1 source-integrity continuation — Review 32

Review 32 integrates Robert Frost’s *Mountain Interval* (PG29345) into the source profile and validates the rebuilt corpus with a fresh two-thread audit.

| Measure | Review 31 | Review 32 |
| --- | ---: | ---: |
| Source occurrences | 8,583 | 8,579 |
| Canonical identities | 8,582 | 8,578 |
| Checked source boundaries | 3,848 | 3,848 |
| Remaining source cases | 1,412 | 1,408 |
| Source-supported candidates | 7,170 | 7,170 |
| Pending identity pairs | 17 | 17 |
| Full audit threads observed | 2 | 2 |

All 8,579 text reconstructions and source/model offset maps pass. All 8,555 original legacy records remain accounted for; the seven baseline artifacts remain unchanged. Existing test evidence records 138 tests and three subtests passing. No candidate is analysis-ready; independent human review and poem-date certification remain at zero.

## PG29345 source accounting

The source contains **32 poem units**, including five individually titled poems under the *Hill Wife* grouping. The grouping heading, dedication, contents, portrait caption, publisher advertisements, and transcriber notes are separated from the modeled poems. All 1,631 nonblank lines are accounted for. Every poem span and ending matches its ordered frozen HTML interval; v3 reconstruction, offset maps, and metadata checks pass. The five punctuation/spacing changes reported by the transcriber remain documented as edition statements and were not independently verified. The May 1931 edition imprint is not treated as a poem date.

## Frozen outputs

Validated outputs are under `data/runs/review32-source-rebuild/`, `review32-canonical-maintenance/`, `review32-final-audit/`, `review32-final-repair-queue/`, and `review32-validation/`. Source resources and prior resource snapshots are under `review32-central-merge/`. The PG29345 source review and acceptance are under `review41-review-pg29345/` and `review41-review-pg29345-acceptance/`.

Two source reviews continue on A. A. Milne’s PG70271 and Wordsworth’s PG8774. The audit is not a literary-theme evaluation or authorization for historical prevalence analysis.
