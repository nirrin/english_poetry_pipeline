# Step 1 source-integrity continuation — Review 38

Review 38 registers and audits the accepted source profiles for Matthew Arnold’s *The Complete Poems* (PG18338), Amy Lowell’s *A Dome of Many-Coloured Glass* (PG261), and Longfellow’s *The Song of Hiawatha* (PG19). It starts from Review 34’s frozen candidate cohort and runs a fresh input audit against the updated, hash-bound source registry.

| Measure | Review 34 | Review 38 |
| --- | ---: | ---: |
| Source occurrences | 8,593 | 8,636 |
| Canonical identities | 8,592 | 8,635 |
| Checked source boundaries | 3,847 | 4,351 |
| Source-supported candidates | 7,174 | 7,254 |
| Remaining source cases | 1,418 | 1,381 |
| Pending identity pairs | 17 | 17 |
| Full audit books / workers | 150 / 2 | 150 / 2 |

All 8,636 texts and source/model offset maps reconstruct. All 8,555 original legacy records remain accounted for; all seven baseline artifacts remain unchanged. Existing test evidence records 138 tests and three subtests passing. No candidate is analysis-ready. There are 94 explicit authorship holds; independent human reviews and individual poem-date certifications remain zero.

## Newly integrated source profiles

- **PG18338 — Paul Laurence Dunbar, *The Complete Poems*:** 435 work units mapped from 448 body headings; all 13,153 nonblank lines are accounted for. Parent/child sequence structure and 14 non-poem or structural regions are recorded. Two source/HTML variants are explicit: Caesar/Cæsar in *JEALOUS* and five score-image placeholders embedded in *WHISTLING SAM*.
- **PG19 — Longfellow, *The Song of Hiawatha*:** 23 sections (the Introduction and 22 cantos), with the 1991 editorial note excluded. All 6,445 source lines are partitioned, and all 23 section bodies and endings match frozen HTML.
- **PG261 — Amy Lowell, *A Dome of Many-Coloured Glass*:** 69 poem units are separated from contents, front matter, permissions, and publisher advertisements. All 1,904 nonblank lines are accounted for, and all 69 body/end comparisons match frozen HTML. *Summer* and “To-morrow to Fresh Woods and Pastures New” are distinct poems.

These are technical source checks against frozen prepared text and Gutenberg HTML. They do not certify external-edition completeness, authorship, or poem dates.

## Failed concurrent audit retained

The first attempt at revision 35 stopped after 150/150 books because the source-profile registry changed while the audit was running. The snapshot guard rejected the result. Its partial output is preserved under `data/runs/review35-pipeline-execution/` and is not a validated batch. Revision 38 reran a fresh two-worker input audit after registry updates, then rebuilt and audited against the stable snapshot.

## Frozen outputs

Validated outputs are under `data/runs/review38-input-audit/`, `review38-source-rebuild/`, `review38-canonical-maintenance/`, `review38-final-audit/`, `review38-final-repair-queue/`, and `review38-validation/`. Central merges are under `data/runs/review35-central-merge/` (PG18338) and `review37-central-merge/` (PG19 and PG261). Review dossiers and acceptance artifacts are under `review45-review-pg18338/`, `review45-review-pg18338-acceptance/`, `review46-review-pg19/`, `review46-review-pg19-acceptance/`, `review46-review-pg261/`, and `review46-review-pg261-acceptance/`.

Accepted but not yet integrated reviews: **PG109** (Edna St. Vincent Millay) and **PG313** (Edwin Arlington Robinson). Two further source reviews are in progress: **PG317** and **PG353**. Source integrity work does not establish thematic validity or authorize historical prevalence analysis.
