# Step 1 source-integrity continuation — Review 23

Review 23 integrated seven source books and validated the resulting corpus reconstruction, canonical identity maintenance, and complete two-thread source audit. Step 1 remains in progress; this is source reconstruction evidence, not independent literary, authorship, or date certification.

| Measure | Review 22 | Review 23 |
| --- | ---: | ---: |
| Source occurrences | 8,530 | 8,565 |
| Canonical identities | 8,530 | 8,564 |
| Checked source boundaries | 2,328 | 3,403 |
| Remaining source cases | 2,084 | 1,709 |
| Source-supported candidates | 6,446 | 6,855 |
| Pending identity pairs | 16 | 17 |
| Full audit threads observed | 2 | 2 |

The changing cohorts mean these are workload counts, not controlled accuracy comparisons. Every one of 8,565 texts and source/model offset maps reconstructs from frozen spans. All 8,555 original legacy records remain accounted for, and the seven baseline research artifacts remain unchanged. The full test suite passed 141 tests and three subtests. No records are analysis-ready; independent human reviews and date certifications remain at zero.

## Source books integrated

- **Dorr, PG54912:** 210 primary units; explicit source-fragment and sequence relationships retained, dedication recovered, and all 1,515 stanza units assigned to 77 works or members.
- **Noyes, PG21029:** 54 primary units, including five independently titled sequences and two dedication sonnets; 22 literal prose-note lines omitted exactly. Source/HTML punctuation and accent differences are documented without rewriting the source text.
- **Whitman, PG1322:** 379 units, including three explicit boundary/review holds; front-matter joins, *Fancies at Navesink*, and *The Astronomer* boundaries were repaired from source structure. The 52-part *Song of Myself* and 19-part *Paumanok* structures are retained.
- **Lawrence, PG23394:** 61 complete source units; 13 poems recovered from non-heading-tag title markup and 23 place datelines excluded from verse spans. No poem text was omitted.
- **Masters, PG1280:** 246 units; the unfinished *Spooniad* remains a fragment, while *Epilogue* is preserved as a dramatic work with dialogue and stage directions. Five prefatory frame lines are excluded.
- **Wilde, PG1057:** 80 units, including four sequence parents; 31 linked members preserve the source structure. Exact non-poem lines and Greek epigraph are documented separately.
- **Carman and Hovey, PG18007:** 55 units; all 55 have explicit unresolved authorship holds because the source provides no per-poem signatures. Collection credit is retained without assigning every poem to Carman.

New model transformations use explicit-only `source_profile_v3`, which preserves text unless a source-backed omission is explicitly recorded. The source profiles and all offsets were rechecked; source-supported status does not certify whole-original completeness, authorship, date, or theme validity.

## Frozen outputs

The validated outputs are under `data/runs/review23-source-rebuild/`, `review23-canonical-maintenance/`, `review23-final-audit/`, `review23-final-repair-queue/`, and `review23-validation/`. Individual book reviews and acceptance records are under `review23-review-pg54912/`, `review23-review-pg21029/`, `review24-review-pg1322/`, `review24-review-pg23394/`, `review25-review-pg1280/`, and `review26-review-pg1057/` plus `review26-review-pg18007/` and their acceptance directories.

A subsequent four-book review batch (Frost PG58611, Lowell PG841, Stevenson PG136, and Hardy PG3167) has passed read-only source-artifact validation and has been integrated into a new central merge. It has **not** yet gone through a rebuilt corpus and full audit, so it is not counted in the Review 23 figures above.

Two source reviewers are continuing step 1. The next validation and documentation update will report the next sealed batch separately. Source verification remains distinct from thematic validity and from independent human/date review.
