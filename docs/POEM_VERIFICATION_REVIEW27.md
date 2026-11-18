# Step 1 source-integrity continuation — Review 27

Review 27 rebuilds two previously reviewed collections under the explicit-only `source_profile_v3` transform and independently checks the flagged *The Fish* text against frozen Gutenberg source and HTML. Both source reviews and a new source-metadata addendum are integrated, followed by canonical maintenance and a full two-thread audit.

| Measure | Review 26 | Review 27 |
| --- | ---: | ---: |
| Source occurrences | 8,586 | 8,586 |
| Canonical identities | 8,585 | 8,585 |
| Checked source boundaries | 3,796 | 3,819 |
| Remaining source cases | 1,447 | 1,444 |
| Source-supported candidates | 7,138 | 7,141 |
| Pending identity pairs | 17 | 17 |
| Full audit threads observed | 2 | 2 |

All 8,586 source texts and source/model offset maps reconstruct from frozen spans. All 8,555 original legacy records remain accounted for; the seven baseline research artifacts remain unchanged. The test evidence records 138 tests and three subtests passing. No candidates are analysis-ready. Independent human reviews and date certifications remain at zero.

## Source work

- **Thomas Hood, PG15652, *The Poetical Works of Thomas Hood*:** The sealed Review 20 hierarchy now uses v3. All 171 works reconstruct with matching v2 text, and all offsets map. The 45 footnotes, 328 exact omitted lines, 41 inline reference tokens, and nine non-poem regions remain explicit. Six text-comparison differences remain held; the source fragment and seven review-required units remain unresolved. A source-bound addendum applies collection-derived Hood attribution while preserving *Song* as unknown/jointly credited and held. The Rossetti introduction is treated as editorial matter, not as a poem or authorship source.
- **Marianne Moore, PG62833, *Poems*:** All 24 printed poems have complete source spans and model maps; all 659 nonblank lines are accounted for. The *Fish* span is lines 474–531 and includes the later stanzas and closing sentence, ending “The sea grows old in it.” The frozen HTML confirms that this ending precedes the next poem. The existing checked `[474, 531]` boundary was unchanged.

The work establishes source-bound completeness for these editions, not independent literary interpretation, general authorship certification, or poem-level dates.

## Frozen outputs

Validated outputs are under `data/runs/review27-source-rebuild/`, `review27-canonical-maintenance/`, `review27-final-audit/`, `review27-final-repair-queue/`, and `review27-validation/`; source rules/profiles and the addendum are archived in `review27-central-merge/`. Book reviews and acceptance are under `review31-review-pg15652/`, `review31-review-pg15652-acceptance/`, `review31-review-pg15652-metadata-addendum-v2/`, `review33-review-pg62833/`, and `review33-review-pg62833-acceptance/`. The earlier Review 20 files were left unchanged.

Two source reviewers continue step 1. Full-corpus historical analysis and taxonomy claims remain gated on remaining source-integrity and thematic-validity work.
