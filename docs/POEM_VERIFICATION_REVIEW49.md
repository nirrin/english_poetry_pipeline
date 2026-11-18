# Step 1 source-integrity continuation — Review 49

Review 49 integrates the accepted source profiles for Anne Brontë’s *Selections from Poems by Currer, Ellis, and Acton Bell* (PG1019), Amy Lowell’s *Sword Blades and Poppy Seed* (PG1020), and Lewis Carroll’s *Phantasmagoria and Other Poems* (PG651, corrected review v2). It runs a fresh two-worker audit after the registry update.

| Measure | Review 47 | Review 49 |
| --- | ---: | ---: |
| Source occurrences | 8,763 | 8,765 |
| Canonical identities | 8,745 | 8,747 |
| Checked source boundaries | 4,756 | 4,827 |
| Source-supported candidates | 7,416 | 7,441 |
| Remaining source cases | 1,329 | 1,306 |
| Pending identity pairs | 40 | 40 |
| Full audit books / workers | 150 / 2 | 150 / 2 |

All 8,765 texts and source/model offset maps reconstruct. Pending identity pairs are now 40; none is treated as a certified author mapping. All 8,555 original legacy records remain accounted for; all seven baseline artifacts remain unchanged. Existing test evidence records 138 tests and three subtests passing. No candidate is analysis-ready. There are 94 explicit authorship holds; independent human reviews and individual poem-date certifications remain zero.

## Integrated source reviews

- **PG1019 — Brontë selection anthology:** 85 poems in sections attributed in print to Currer Bell, Ellis Bell, and Acton Bell. The prose introductions to the Ellis and Acton selections remain editorial regions, separate from the poems. The pseudonym-to-author mappings remain unresolved. All 6,290 source lines and 5,017 nonblank lines are accounted for.
- **PG1020 — *Sword Blades and Poppy Seed*:** 54 source work units; the French epigraph, prose preface, contents, section headings, and end matter are separated from the poems. All 3,792 nonblank lines are accounted for, and all 54 v3 mappings, HTML bodies, and endings pass.
- **PG651 — *Phantasmagoria and Other Poems*, corrected review v2:** 17 work units. The prefatory poem “Inscribed to a dear Child” ends at line 65; contents begin at line 70 and remain outside the poem. All 2,194 nonblank lines are assigned once. The 64 picture placeholders and 13 explanatory prose lines are exact v3 artifacts. A mathematical expression’s tagged HTML form remains documented as a representation limitation.

PG651 review53’s first acceptance is superseded by the corrected, immutable [review53-v2 dossier](../data/runs/review53-review-pg651-v2/) and [acceptance](../data/runs/review53-review-pg651-v2-acceptance/). Its line 41–98 prefatory span overlapped contents lines 66–98 and was rejected before integration. The corrected boundary is 41–65.

## Frozen outputs

Validated outputs are under `data/runs/review49-input-audit/`, `review49-source-rebuild/`, `review49-canonical-maintenance/`, `review49-final-audit/`, `review49-final-repair-queue/`, and `review49-validation/`. The central merge is `data/runs/review48-central-merge/`.

PG845 (*Poems of Henry Timrod*) was integrated separately in Review 47. PG1034 (*Poems* by Wilfred Owen) has a sealed source correction for “Strange Meeting” but awaits an integration adapter: the accepted provenance envelope is split into the primary poem and two linked variants, with editorial lines 206–207 and variant labels excluded from model text. Its original review remains immutable.

Two source reviews continue for **PG1321** and **PG1381**. Source integrity work does not establish thematic validity or authorize historical prevalence analysis.
