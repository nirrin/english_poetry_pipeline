# Step 1 source-integrity continuation — Review 45

Review 45 registers accepted dossiers for Sara Teasdale’s *Helen of Troy and Other Poems* (PG400), *Flame and Shadow* (PG591), *Rivers to the Sea* (PG596), and Tennyson’s *Idylls of the King* (PG610). A fresh two-worker input audit ran after updating the source registry and source-profile comparator.

| Measure | Review 41 | Review 45 |
| --- | ---: | ---: |
| Source occurrences | 8,682 | 8,743 |
| Canonical identities | 8,681 | 8,725 |
| Checked source boundaries | 4,504 | 4,756 |
| Source-supported candidates | 7,312 | 7,400 |
| Remaining source cases | 1,369 | 1,325 |
| Pending identity pairs | 18 | 40 |
| Full audit books / workers | 150 / 2 | 150 / 2 |

The occurrence and identity totals differ because duplicate source occurrences are preserved and reconciled separately. All 8,743 texts and source/model offset maps reconstruct. All 8,555 original legacy records remain accounted for; all seven baseline artifacts remain unchanged. Existing test evidence records 138 tests and three subtests passing. No candidate is analysis-ready. There are 94 explicit authorship holds; independent human reviews and individual poem-date certifications remain zero.

## Integrated source reviews

- **PG400 — *Helen of Troy and Other Poems*:** 84 poem-level units, including members of titled groups. All 2,681 lines and 1,867 nonblank lines are assigned exactly once. The 84 work reconstructions and 87 body/ending checks (including group parents) match the frozen HTML.
- **PG591 — *Flame and Shadow*:** 97 source work units, including an unlisted but separately headed “Rivers to the Sea” and numbered multi-part sequences. All 1,373 nonblank lines are partitioned; source-profile v3, offsets, full HTML bodies, and endings pass.
- **PG596 — *Rivers to the Sea*:** 91 units. The citation following Sappho III and two isolated period separators are explicit v3 artifacts. All 1,933 nonblank lines and 91 full HTML body/ending checks pass.
- **PG610 — *Idylls of the King*:** one parent epic and 14 section spans (Dedication, 12 titled books, and “To the Queen”). All 11,210 lines and 10,406 nonblank lines are assigned exactly once; all 14 reconstructions, offsets, bodies, and endings match.

These checks are tied to frozen prepared text and Gutenberg HTML. They do not certify independent-edition completeness, human review, poem authorship, or individual composition dates.

## Failed attempt retained

Revision 43 stopped during its fresh input audit because an older proposed-work profile had no `title` field. The comparator now uses a source-span fallback when a title is absent, and integration fills missing profile titles from the accepted source dossier. Revision 45 also reran a full audit because the comparator code changed.

## Frozen outputs

Validated outputs are under `data/runs/review45-input-audit/`, `review45-source-rebuild/`, `review45-canonical-maintenance/`, `review45-final-audit/`, `review45-final-repair-queue/`, and `review45-validation/`. The central merge is `data/runs/review44-central-merge/`. Dossiers and technical acceptance are under `review49-review-pg400/`, `review49-review-pg400-acceptance/`, `review51-review-pg591/`, `review51-review-pg591-acceptance/`, `review52-review-pg596/`, `review52-review-pg596-acceptance/`, `review50-review-pg610/`, and `review50-review-pg610-acceptance/`.

Accepted but not yet integrated: **PG651** and **PG845**. Two source reviews continue for **PG1019** and **PG1020**. Source integrity work does not establish thematic validity or authorize historical prevalence analysis.
