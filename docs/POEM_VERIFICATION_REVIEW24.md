# Step 1 source-integrity continuation — Review 24

Review 24 integrates four books, rebuilds the source candidates, reconciles canonical identities, and completes the two-thread cross-format audit of all 150 books. Step 1 remains incomplete; source reconstruction is not independent literary, authorship, or date certification.

| Measure | Review 23 | Review 24 |
| --- | ---: | ---: |
| Source occurrences | 8,565 | 8,570 |
| Canonical identities | 8,564 | 8,569 |
| Checked source boundaries | 3,403 | 3,593 |
| Remaining source cases | 1,709 | 1,543 |
| Source-supported candidates | 6,855 | 7,026 |
| Pending identity pairs | 17 | 17 |
| Full audit threads observed | 2 | 2 |

The cohort changes across runs, so these are workload counts rather than a controlled accuracy comparison. All 8,570 source texts and offset maps reconstruct from frozen spans. All 8,555 original legacy records remain accounted for, and seven baseline research artifact hashes remain unchanged. The existing full suite evidence records 138 tests and three subtests passing. No candidates are analysis-ready; independent human reviews and date certifications remain at zero.

## Four source books integrated

- **Frost, PG58611, *New Hampshire*:** 44 units (43 primary works and a parent sequence), with 2 formal members. The 19 inline footnote references are mapped as exact source artifacts; no source lines were omitted. The source edition’s contents and footnote contexts remain separately typed.
- **Lowell, PG841, *Men, Women and Ghosts*:** 30 named poems, with all nonblank source lines accounted for. Eight paragraph-laid-out works are documented as polyphonic prose poetry using Lowell’s own preface and the complete poem text; the prose-layout heuristic was not changed. Thirteen embedded verse passages remain inside their authorial poems, with quoted documentary material recorded separately. The form addendum is hash-bound to the sealed source review and applied to both source rule and profile metadata.
- **Stevenson, PG136, *A Child’s Garden of Verses*:** 65 units (64 source works and one parent sequence), with five formal sequence members. The table of contents is excluded; dedication poems are recovered; two mixed title/body paragraphs and the unnumbered *North-West Passage* sequence are retained with source-based boundaries.
- **Hardy, PG3167, *Wessex Poems and Other Verses*:** 51 works, including the four independently titled *She to Him* sequence members. The *Valenciennes* poem remains under an authorship review hold rather than attributed to Hardy from the collection alone. Fifty-four exact non-verse lines and illustration/context material are accounted for outside the model poems.

For each book, the read-only validator passed, all nonblank source lines partition into works, typed regions, or exact omissions, and production metadata application passed for each unit. These checks establish technical source accounting, not literary interpretation or original authorship.

## Frozen outputs

Validated outputs are under `data/runs/review24-source-rebuild/`, `review24-canonical-maintenance/`, `review24-final-audit/`, `review24-final-repair-queue/`, and `review24-validation/`. The four source reviews are under `review27-review-pg58611/`, `review27-review-pg841/`, `review28-review-pg136/`, and `review29-review-pg3167/`, each with a sibling `-acceptance/` directory. Lowell’s sealed form addendum is under `review27-review-pg841-form-addendum/` and is archived in `review24-central-merge/`.

An interrupted first attempt is preserved with the `-interrupted-20261118T0512Z` suffix; it is not used as validation evidence. The successful audit and validation were completed into the standard Review 24 output paths.

Two source reviewers continue the next books. Corpus reconstruction remains provisional and no taxonomy or historical prevalence release is authorized by this source audit.
