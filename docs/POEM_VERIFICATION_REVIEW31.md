# Step 1 source-integrity continuation — Review 31

Review 31 upgrades two existing source profiles to explicit-only v3 and completes the full source rebuild, canonical maintenance, and two-thread audit.

| Measure | Review 30 | Review 31 |
| --- | ---: | ---: |
| Source occurrences | 8,583 | 8,583 |
| Canonical identities | 8,582 | 8,582 |
| Checked source boundaries | 3,852 | 3,848 |
| Remaining source cases | 1,408 | 1,412 |
| Source-supported candidates | 7,174 | 7,170 |
| Pending identity pairs | 17 | 17 |
| Full audit threads observed | 2 | 2 |

These counts come from changing cohorts and are not a controlled accuracy comparison. All 8,583 source texts and source/model offset maps reconstruct from frozen spans. All 8,555 original legacy records remain accounted for; all seven baseline artifacts remain unchanged. The available test evidence records 138 tests and three subtests passing. No candidate is analysis-ready. Independent human reviews and poem-date certifications remain at zero.

## Source books

- **William Ernest Henley, PG1568, *Poems*:** All 130 prior poem boundaries/endings were rechecked against the frozen HTML and converted to v3; every one of the 4,144 nonblank lines is accounted for. The two front-matter picture markers map to the title-page and author-bust images; contents are separately typed. The standalone `NOTE.—` after *Echoes XXXII* remains in the full raw source fixture but is explicitly excluded from model input. Edition-year evidence is not treated as poem-level dating, and collection attribution is not individual authorship certification.
- **Frances Ellen Watkins Harper, PG679, *Poems*:** All 2,059 nonblank lines are partitioned among 42 proposed units and 70 typed regions. All four prior checked boundaries are unchanged; 75 exact non-poem/artifact lines and two inline footnote-call markers are handled explicitly. All 42 source endings and normalized body streams match HTML. Two title/member relationships remain held: *Only a Word* within the candidate *Maceo* span and *Signing the Pledge* within *Fishers of Men*. HTML alignment does not decide whether either heading begins an independent work.

## Frozen outputs

Validated outputs are under `data/runs/review31-source-rebuild/`, `review31-canonical-maintenance/`, `review31-final-audit/`, `review31-final-repair-queue/`, and `review31-validation/`. Source resources and their prior snapshot are in `review31-central-merge/`. Book reviews and acceptance are under `review39-review-pg679/`, `review39-review-pg679-acceptance/`, `review40-review-pg1568/`, and `review40-review-pg1568-acceptance/`. The sealed Review17 Henley dossier and prior Harper checked spans were left unchanged.

Two source reviewers continue with A. A. Milne’s PG70271 and Robert Frost’s PG29345. Source verification does not certify authorial interpretation or historical prevalence estimates.
