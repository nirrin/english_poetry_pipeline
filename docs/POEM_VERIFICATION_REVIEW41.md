# Step 1 source-integrity continuation — Review 41

Review 41 registers the accepted source dossiers for Edna St. Vincent Millay’s *Renascence and Other Poems* (PG109), Edwin Arlington Robinson’s *The Children of the Night* (PG313), Joseph Rodman Drake’s *The Culprit Fay* and related poems (PG317), John McCrae’s *In Flanders Fields and Other Poems* (PG353), and Sara Teasdale’s *Love Songs* (PG442). A fresh two-worker input audit ran after the registry updates.

| Measure | Review 38 | Review 41 |
| --- | ---: | ---: |
| Source occurrences | 8,636 | 8,682 |
| Canonical identities | 8,635 | 8,681 |
| Checked source boundaries | 4,351 | 4,504 |
| Source-supported candidates | 7,254 | 7,312 |
| Remaining source cases | 1,381 | 1,369 |
| Pending identity pairs | 17 | 18 |
| Full audit books / workers | 150 / 2 | 150 / 2 |

All 8,682 texts and source/model offset maps reconstruct. All 8,555 original legacy records remain accounted for; all seven baseline artifacts remain unchanged. Existing test evidence records 138 tests and three subtests passing. No candidate is analysis-ready. There are 94 explicit authorship holds; independent human reviews and individual poem-date certifications remain zero.

## Integrated source reviews

- **PG109 — *Renascence and Other Poems*:** 25 poem units and two sequence parent headings; all 1,233 source lines are assigned once, with 25/25 HTML body and ending matches. Its prior registry entry’s stale Mary Shelley evidence was replaced by the new source-bound evidence.
- **PG313 — *The Children of the Night*:** 57 works; the title, dedication, and contents region (lines 1–95) is typed separately. All 1,734 nonblank source lines are accounted for, and all 57 spans and endings match HTML. Existing four ballade spans remain intact and include their Envoys.
- **PG317 — *The Culprit Fay* and related poems:** 19 work units, with parent epic structure and section boundaries preserved. All 1,697 nonblank lines are accounted for; all work bodies and endings match HTML.
- **PG353 — *In Flanders Fields and Other Poems*:** 29 poem units; the facsimile variant, contents, and Macphail essay—including verse quoted inside the essay—remain outside poem observations. All 2,681 nonblank lines are accounted for; 29/29 work spans and endings match HTML.
- **PG442 — *Love Songs*:** 72 work units, including the prefatory “To E.” and separately titled interlude poems. Eight structural or paratext regions are typed; all 1,082 nonblank lines are accounted for and all 72 work spans and endings match HTML. The edition’s warning that some reprinted poems were altered is retained as a limitation.

For the source-only dossiers PG313 and PG353, separate acceptance replays verified all hashed artifacts, v3 reconstructions, offset maps, exact source partitions, and full HTML body/end matches. Integration derives an empty-removal v3 profile while preserving each source span and typed region. These checks do not claim external-edition completeness, human review, authorship certification, or individual poem dates.

## Failed attempts preserved

- Revision 35 stopped after its audit snapshot detected a source registry change during execution. It is not a validated batch; Revision 38 reran a fresh audit after the registry stabilized.
- Revision 39 stopped during its fresh input audit because the first derived v3 profiles for PG313 and PG353 lacked work titles. The integration adapter now carries titles and the PG313 contents/front-matter region; Revision 41 reran the fresh audit against those corrected profiles.

## Frozen outputs

Validated outputs are under `data/runs/review41-input-audit/`, `review41-source-rebuild/`, `review41-canonical-maintenance/`, `review41-final-audit/`, `review41-final-repair-queue/`, and `review41-validation/`. The central merge is `data/runs/review40-central-merge/`. Source dossiers and acceptance files are under `review47-review-pg109/`, `review47-review-pg109-acceptance/`, `review48-review-pg313/`, `review48-review-pg313-acceptance/`, `review48-review-pg317/`, `review48-review-pg317-acceptance/`, `review49-review-pg353/`, `review49-review-pg353-acceptance/`, `review50-review-pg442/`, and `review50-review-pg442-acceptance/`.

Accepted but not yet integrated reviews: **PG400** and **PG591**. Two source reviews continue for **PG596** and **PG610**. Source integrity work does not establish thematic validity or authorize historical prevalence analysis.
