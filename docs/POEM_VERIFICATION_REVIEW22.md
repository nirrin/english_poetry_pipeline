# Step 1 source-integrity continuation — Review 22

Rosenberg (PG66889) and Lawrence’s *Birds, Beasts and Flowers* (PG60337) passed central source acceptance and were integrated into the existing Python pipeline. A corrected rebuild, identity maintenance, complete two-thread audit and independent reconstruction checks passed. **This batch is validated; step 1 remains incomplete.**

| Source | Primary units | Main findings |
| --- | ---: | --- |
| Rosenberg | 59 | 56 checked complete source units and three holds: *The Unicorn*, *Spiritual Isolation*, and the *From Night and Day* selection. Preserve *Moses* as a whole verse play. Keep *Heart’s First Word* I and II separate, with unmodeled parent metadata. Remove only three exact interior footnote lines and two reference tokens; preserve *Zion*’s final stanza. Archive three documentary verse passages separately. |
| Lawrence | 48 | Replace stanza-split observations with complete printed poems, including *Fish* (2137–2358), *Evening Land* (612–750) and *Pomegranate* (143–183). Preserve four independently titled Evangelistic Beasts members with an unmodeled parent. Group headings and frontmatter remain outside primary units; no poem-text omissions were needed. |

Both books account for every nonblank source line. The 107 new model units use the explicit-only `source_profile_v3` transformation. Known source fragments and selections do not become complete originals merely because their printed texts match.

The completeness gate now leaves unrecognized scope values unresolved. Explicit fragment/review holds cannot be overridden by inherited completeness or verification flags; resolving them requires revised source evidence. Regression checks cover fragment, review-required and unrecognized-selection scopes.

An initial rebuild stopped because one review used `region_type` while the production registry expects `type`. Central integration now validates and normalizes that field before export. The sealed original reports were not edited; the failed unsealed outputs were preserved as sealed diagnostic archives, and a fresh corrected input audit was run. The corrected run completed successfully.

| Measure | Review 21 | Review 22 |
| --- | ---: | ---: |
| Provisional identities | 8,574 | 8,530 |
| Checked source boundaries | 2,224 | 2,328 |
| Source-supported candidates | 6,363 | 6,446 |
| Remaining source cases | 2,211 | 2,084 |
| Pending identity pairs | 16 | 16 |

These are changing-cohort workload counts, not a controlled accuracy measure. All 8,530 model texts and source/model offset mappings pass central reconstruction checks. All 8,555 original records remain traceable, and all seven baseline research artifact hashes remain unchanged. The full suite passes **140 tests and three subtests**, with 14 existing dependency warnings. The complete audit processed all 150 books with two observed threads. No new manual identity decisions, independent human reviews, date certifications or analysis-ready candidates were produced.

Frozen local outputs are `data/runs/review22-source-rebuild/`, `review22-canonical-maintenance/`, `review22-final-audit/`, `review22-final-repair-queue/` and `review22-validation/`. Source reviews and central acceptance are under `review22-review-pg66889/`, `review22-review-pg60337/` and their sibling acceptance directories. `review22-region-schema-correction/` records the export correction; `review22-corrected-input-audit/` is the successful rebuild’s input audit. Failed-run diagnostic directories carry the `failed-region-schema` suffix; the original `review22-input-audit/` is retained for that failed attempt.

A larger source batch is now being reconstructed while two workers continue reviewing the next books. Source verification remains distinct from original authorship, publication dates, genre eligibility and thematic validity.
