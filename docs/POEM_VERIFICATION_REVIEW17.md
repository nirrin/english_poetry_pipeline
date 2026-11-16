# Parallel source review and continued canonical rebuild — Review 17

This continues priorities 1–2. Three book reviews ran in parallel in isolated folders; their proposals were checked and merged centrally. A combined provisional rebuild preserves the original research artifacts and an explicit crosswalk back to all 8,555 legacy observations. **The full source review and canonical adjudication remain incomplete.**

## Four prepared repairs applied

| Source | Work | Source-backed correction |
| --- | --- | --- |
| PG1322 | Reconciliation | Lines 10498–10507, separated from the next poem |
| PG1322 | How Solemn As One by One | Lines 10512–10526, restored as its own observation |
| PG4253 | The Pied Piper of Hamelin | Lines 3098–3450: title, dedication and first stanza reunited with the remaining narrative; notes excluded |
| PG70271 | Disobedience | Lines 694–775: six fragments reunited, including the final abbreviated stanza |

The HTML comparison had incorrectly absorbed the second Whitman poem because its heading includes a bracketed location/date absent from the contents. Heading matching now recognizes that specific qualifier while preserving the actual source text. Another fix removes only literal `[Page N]` markers in inline HTML pagination spans; a `page` class containing ordinary verse remains intact. Both behaviors have regression tests.

## Parallel book findings

| Book | Source units reviewed | Result |
| --- | ---: | --- |
| Henley, PG1568 | 130 | Full collection reconstructed. Recovered the verse dedication *To My Wife* and *Enter Patient*. Ballade envois remain internal; *London Voluntaries* remains one five-movement parent, with its members preserved separately. |
| Bryant, PG16341 | 131 | 114 checked work boundaries; 14 text-difference cases and three published fragments remain unpassed. Seventeen explicit translations identified. Twenty-nine inline note anchors receive exact offset-based cleanup; authorial asterisks are preserved. |
| Hemans, PG66785 | 52 | Targeted batch: 49 translations plus three other works. *Modern Greece* remains one 101-stanza work. Collected footnotes, contemporary reviews and other editorial passages are excluded. The Eclogue 15 excerpt remains a published fragment. |

These are source-edition units, not 313 newly discovered complete original English poems. Two formats of the same edition are structural evidence, not independent literary or publication-date review.

The parallel reviews found a separate corpus-scope defect: translated verse was inherited as `is_translation=false`. The rebuild now honors explicit per-work translation metadata and source-backed translation regions. It preserves translators, original authors and evidence where supplied. A record crossing a translation-section boundary becomes `unknown` for review. Translation evidence never certifies dates, completeness, or independent human review.

The Bryant cleanup uses `source_profile_v2`, with exact literal text and character columns on hash-bound source lines. It removes no arbitrary degree symbols, asterisks or other poetic text. A follow-up acceptance check caught 14 profile labels inconsistent with the authoritative rules; they were synchronized. Those 14 cases had never received complete-work passes. Profile/rule consistency now has a regression test.

Published fragments cannot gain a complete-original-work pass merely by setting review/completeness flags. They remain explicit `published_fragment` source units. Some source boundaries can be known while the completeness of the larger original work remains unproved.

## Combined rebuilt candidates

The first repair wave rebuilt 8,514 candidates. Merging the parallel reviews then produced **8,552 candidate occurrences**; the increase includes recovered and separated units rather than a coverage improvement claim.

| Evidence in the combined source rebuild | Occurrences |
| --- | ---: |
| Checked work boundaries | 599 |
| Retained structural corroboration | 4,853 |
| Comparison review required | 1,999 |
| Unresolved matching structure | 1,042 |
| Source-layout proposals / fragments / text differences | 59 |
| Total | 8,552 |

This gives **5,452 source-supported review candidates** and **3,100 candidates lacking that combined evidence**. The pool is not a certified complete-original-English corpus. Sixty-six units now explicitly carry translated status; two newly recovered units retain unknown/blank translation claims rather than an invented certification.

All 8,552 candidates reconstruct from 150 frozen prepared source files. In this second wave, 618 prior observations were reconciled to source units, 7,894 retained and two excluded as typed source regions. All 16 cases of nonblank material outside replacement units were accounted for as known non-poem material; their exact source lines remain in the ledger.

The canonical runner preserves 8,302 unchanged identity seeds, records 250 new/revised occurrences, and composes the two rebuild crosswalks back to all 8,555 original observations. Splitting a merged observation does not silently authorize a historical identity alias. Fuzzy matches remain pending rather than being merged by a similarity threshold. No candidate is analysis-ready; no dates or independent human judgments were certified.

## Artifacts and next work

- `data/runs/review17-parallel-pg1568/`, `review17-parallel-pg16341/final/`, and `review17-parallel-pg66785/`: isolated source-review proposals and complete fixtures.
- `data/runs/review17-parallel-pg1568-acceptance/`, `review17-parallel-pg16341/fixed_acceptance/`, and `review17-parallel-pg66785/acceptance/`: read-only book acceptance checks. All pass after scope synchronization.
- `data/runs/review17-parallel-merge/`: central merge and scope-correction evidence.
- `data/runs/review17-parallel-source-rebuild/`: reconstructed candidates, frozen sources and source/metadata ledgers.
- `data/runs/review17-parallel-canonical/`: provisional identities, fuzzy review and original-legacy crosswalk.
- `data/runs/review17-final-verification/`: fresh comparison of the combined rebuilt candidates.

Earlier Review 17 directories document the first repair wave or intermediate audits; they are preserved and should not be substituted for the combined final runs above.

Continue with the remaining source comparisons, source-text differences and uncertain work boundaries, then adjudicate duplicate/version/excerpt relationships and bibliographical dates. No topic model or historical analysis was refitted in this source/canonical batch.

The fresh final comparison combines checked boundaries and structural matches into **5,457 source-supported candidates**, leaving **3,095** without that combined evidence. This includes matching published fragments as source structure, not as certified complete original works. The broader final repair queue has 3,530 records, including policy/quality checks on some matching observations. A subsequent [six-thread audit](PARALLEL_SOURCE_AUDIT.md) reproduces the scientific evidence byte for byte.
