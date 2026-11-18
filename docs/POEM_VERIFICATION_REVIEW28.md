# Step 1 source-integrity continuation — Review 28

Review 28 upgrades Emily Dickinson’s *Poems by Emily Dickinson, Series Two* (PG2679) from its existing source hierarchy to explicit-only `source_profile_v3`. The earlier reviewed boundaries were retained. Full source reconstruction, canonical maintenance, and the two-thread corpus audit passed.

| Measure | Review 27 | Review 28 |
| --- | ---: | ---: |
| Source occurrences | 8,586 | 8,586 |
| Canonical identities | 8,585 | 8,585 |
| Checked source boundaries | 3,819 | 3,819 |
| Remaining source cases | 1,444 | 1,444 |
| Source-supported candidates | 7,141 | 7,141 |
| Pending identity pairs | 17 | 17 |
| Full audit threads observed | 2 | 2 |

All 8,586 source texts and offset maps reconstruct from frozen spans. All 8,555 original legacy records remain accounted for; the seven baseline artifacts remain unchanged. Existing test evidence records 138 tests and three subtests passing. No candidates are analysis-ready. Independent human reviews and date certifications remain at zero.

## PG2679 source accounting

The edition contains **167 units**: an introductory verse preserved separately and 166 numbered poems. All nine typed regions and all 174 exact poem-number/section-heading lines are accounted for; all 2,665 nonblank source lines belong to one unit, region, or explicit removal. All 166 numbered poems match their full normalized HTML intervals; the introductory verse and the separately linked *Renunciation* manuscript variant have HTML evidence. All 167 v3 reconstructions, offsets, and metadata checks pass. Poem dates remain unknown, and collection attribution is not represented as independent poem-level authorship verification.

## Frozen outputs

Validated outputs are under `data/runs/review28-source-rebuild/`, `review28-canonical-maintenance/`, `review28-final-audit/`, `review28-final-repair-queue/`, and `review28-validation/`; source resources and the prior resource snapshot are under `review28-central-merge/`. The PG2679 source review and technical acceptance are under `review36-review-pg2679/` and `review36-review-pg2679-acceptance/`. The sealed Review19 dossier remains unchanged.

Two source reviewers continue step 1. This technical source update does not validate the thematic taxonomy or historical prevalence estimates.
