# Step 1 source-integrity continuation — Review 34

Review 34 integrates William Wordsworth’s *Poems, in Two Volumes—Vol. I* (PG8774) and Alice Meynell / A. C. Thompson’s *Preludes* (PG79402), then rebuilds and audits the complete candidate corpus with two workers.

| Measure | Review 33 | Review 34 |
| --- | ---: | ---: |
| Source occurrences | 8,569 | 8,593 |
| Canonical identities | 8,568 | 8,592 |
| Checked source boundaries | 3,847 | 3,847 |
| Remaining source cases | 1,394 | 1,418 |
| Source-supported candidates | 7,174 | 7,174 |
| Pending identity pairs | 17 | 17 |
| Full audit books / workers | 150 / 2 | 150 / 2 |

The different cohort and 24 additional poem occurrences account for the increased remaining-case count; this is not a regression in boundary checks. All 8,593 source texts and offset maps reconstruct. All 8,555 original legacy records remain accounted for, all seven baseline artifacts remain unchanged, and the existing test record has 138 tests plus three subtests passing. No candidates are analysis-ready. There are 94 explicit authorship holds; independent human reviews and individual poem-date certifications remain zero.

## PG79402 — *Preludes*

The accepted dossier records 37 poem units and accounts for all 1,502 nonblank source lines. Each poem body and ending matches the frozen contents and Gutenberg HTML. The collection’s printed title-page credit is **A. C. Thompson**, while the manifest candidate is **Alice Meynell**; the identity mapping remains unresolved. The hash-bound addendum therefore assigns `Unknown`, leaves author ID and country blank, and holds all 37 attributions for review. The 1875 date is collection-edition metadata only. Completeness against an independent edition remains unreviewed.

## PG8774 — *Poems, in Two Volumes—Vol. I*

The accepted dossier maps 69 units, including the tour, prefatory sonnet, and both sonnet sequences. It accounts for all 2,210 nonblank source lines. The tour’s repeated ordinal, inline footnote calls, and endnotes are mapped explicitly. The edition date is 1807; individual authorship and composition dates are not certified by this review.

## Frozen outputs

Validated batch artifacts are under `data/runs/review34-source-rebuild/`, `review34-canonical-maintenance/`, `review34-final-audit/`, `review34-final-repair-queue/`, and `review34-validation/`. The central merge is `data/runs/review34-central-merge/`. Source dossiers and acceptance artifacts are `data/runs/review44-review-pg79402/`, `review44-review-pg79402-acceptance/`, `review44-review-pg79402-addendum/`, `review43-review-pg8774/`, and `review43-review-pg8774-acceptance/`.

Two source reviews continue: Paul Laurence Dunbar’s *The Complete Poems* (PG18338) and Longfellow’s *The Song of Hiawatha* (PG19). Source integrity work does not establish thematic validity or authorize historical prevalence analysis.
