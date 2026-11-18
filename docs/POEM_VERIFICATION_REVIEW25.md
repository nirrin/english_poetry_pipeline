# Step 1 source-integrity continuation — Review 25

Review 25 integrates Vachel Lindsay’s *The Congo and Other Poems* (PG1021) and Duncan Campbell Scott’s *Labor and the Angel* (PG53445), then rebuilds and validates the source corpus. Step 1 remains incomplete; these automated checks do not certify literary interpretation, original authorship, or publication dates.

| Measure | Review 24 | Review 25 |
| --- | ---: | ---: |
| Source occurrences | 8,570 | 8,582 |
| Canonical identities | 8,569 | 8,581 |
| Checked source boundaries | 3,593 | 3,711 |
| Remaining source cases | 1,543 | 1,468 |
| Source-supported candidates | 7,026 | 7,113 |
| Pending identity pairs | 17 | 17 |
| Full audit threads observed | 2 | 2 |

All 8,582 source texts and source/model offset maps reconstruct from frozen spans. All 8,555 original legacy records remain accounted for, and the seven baseline research artifacts remain unchanged. The test evidence records 138 tests and three subtests passing. No candidates are analysis-ready; independent human reviews and date certifications remain at zero.

## Source books integrated

- **Lindsay, PG1021:** 79 primary source units and 13 typed context/non-poem regions. The table of contents at lines 171–295 is rejected as a false-positive listing. Sixty-two performance-direction spans, four documentary contexts, and one embedded quoted-verse passage were verified as separate evidence. All 79 source units pass source reconstruction, v3 transformation, offset-map, source/HTML comparison, coverage, and metadata checks.
- **Scott, PG53445:** 39 source units and five non-poem regions. The two numbered members of *On the Mountain* remain linked under an unmodeled sequence parent. One exact footnote marker and one printed date line were handled through explicit source-profile removals. All nonblank source lines are accounted for; all 39 units pass reconstruction, offset-map, coverage, and metadata checks.

Review 25 introduced 56 explicit authorship holds verified at corpus level. The presence of a source collection credit does not resolve individual authorship holds. Exact prepared text and historical transformations remain reproducible under versioned profiles.

## Frozen outputs

Validated outputs are under `data/runs/review25-source-rebuild/`, `review25-canonical-maintenance/`, `review25-final-audit/`, `review25-final-repair-queue/`, and `review25-validation/`. Central source rules and profiles are preserved with a hash manifest in `data/runs/review25-central-merge/`. Book reviews are under `review29-review-pg1021/` and `review30-review-pg53445/`, with separate acceptance folders.

Two source reviewers continue step 1 on further books. The corpus remains provisional and is not cleared for full-corpus historical analysis.
