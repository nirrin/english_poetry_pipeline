# Step 1 source-integrity continuation — Review 21

Two workers completed source reviews of Shelley (PG4800) and Hemans (PG66785). Their sealed proposals passed central acceptance, were integrated into the existing Python source-rebuilding pipeline, and were followed by a complete two-thread corpus audit. **This batch is validated; step 1 remains incomplete.** The same two workers are now reviewing Rosenberg (PG66889) and Lawrence’s *Birds, Beasts and Flowers* (PG60337).

## Source reviews

| Source | Primary units | Source scope and safeguards |
| --- | ---: | --- |
| Shelley | 302 | 176 source works, 90 published fragments and 36 review holds. Preserve long poems and dramas whole; archive 25 alternatives and retain 54 linked acts, cantos and parts. Explicitly record 29 translations, two uncertain translation/adaptation cases, three non-English bodies and 21 authorship holds. |
| Hemans | 678 | 675 source-bound complete works and three published-fragment holds. Preserve four whole verse plays with explicit genre, 68 translations and one uncertain translation/adaptation case. Preserve all 52 previously checked raw boundaries. |

Shelley’s acceptance checks cover all 302 literal model reconstructions, 4,290 main poetic paragraphs, 11 parent-work part counts, 54 formal parts and 108 first/last-verse witnesses. These checks caught notes followed by resumed dialogue or cantos, three mis-leveled standalone headings, explicitly alternative versions and a jointly attributed Medwin/Shelley translation. All raw spellings remain unchanged. A separately sealed addendum conservatively places 13 ambiguous continuation/lacuna endings under review. Those holds do not establish parser truncation: an intentional ending remains possible. The sealed base review was not rewritten.

All 678 Hemans model bodies match complete frozen HTML reference bodies after explicit literal removals. Three structurally matching prose papers were removed from primary units. Documentary verse is retained separately in 207 exact source-character slices and fixtures, with no claim that these quotations are complete original works. Central checks account for every nonblank line in both books; blank separator lines can fall between classified intervals.

The profiles explicitly record 2,758 omitted editorial/context lines and 7,036 inline reference or printed-line-number artifacts. Complete raw source spans and fixtures remain preserved. Verse plays remain available as complete source units while their declared genres block the nominal English-poetry cohort.

## Production fixes

Declared text language now survives source rebuilding and participates in English-poetry eligibility. Explicit non-English or unknown body language blocks entry; an English translation remains excluded by its translation status. Missing legacy language metadata retains its existing provisional behavior. This does not certify language, authorship or independent review.

New profiles use `source_profile_v3`: only exact declared lines and inline artifacts are removed, followed by blank-line normalization. Rebuilding, provenance reconstruction and quality auditing share this behavior. The generic cleaner’s trailing-note, fragment and bracketed-headnote patterns cannot silently cut resumed verse in these profiles. Historical v1/v2 semantics remain unchanged, and the profile content hash includes the transform declaration. A technical comparison of the 14 older profiles found only one additional content removal, Dickinson’s publication headnote for *Success*; the other differences were whitespace.

Regression checks preserve resumed verse and a bracketed stage direction, remove only an explicitly declared editorial footnote, preserve declared non-English language through rebuilding, and prove that whole Hemans dramas stay out of the nominal poem cohort even with synthetic readiness flags. Two earlier tests expecting source dramas to disappear were replaced with checks for whole-unit preservation and actual genre-based cohort exclusion.

## Validated corpus checkpoint

| Measure | Review 20 | Review 21 |
| --- | ---: | ---: |
| Provisional candidate identities | 8,577 | 8,574 |
| Checked source boundaries | 1,424 | 2,224 |
| Source-supported candidates | 6,106 | 6,363 |
| Remaining source cases | 2,471 | 2,211 |
| Pending identity pairs | 18 | 16 |

The cohort changed, so these workload counts are not a controlled accuracy comparison. Structural correspondence is source support, not proof of poem status, original-work completeness or thematic validity. Fragments and ambiguous original-work scopes remain held.

The rebuild accounts for 56 typed non-poem legacy records and 13 legacy variant records outside primary units. All 337 instances of legacy material outside replacement units are explicitly accounted for; none is unexplained. All 8,555 original legacy records remain traceable through the crosswalk chain. No new manual literary-identity decisions were made.

All 8,574 source reconstructions and offset maps pass independent central checks. The fresh audit processes all 150 books with two observed threads. The full post-integration suite passes **138 tests and three subtests**, with 14 existing dependency warnings. All seven baseline research artifact hashes remain unchanged. No candidate is analysis-ready; no independent human review or publication-date certification was added.

## Frozen local artifacts

- `data/runs/review21-review-pg4800/` and `review21-review-pg4800-scope-addendum/`: immutable Shelley source review and scope-only addendum.
- `data/runs/review21-review-pg66785/`: immutable Hemans source review and documentary-passage ledger.
- `data/runs/review21-review-pg4800-acceptance/` and `review21-review-pg66785-acceptance/`: central technical, coverage and documentary checks.
- `data/runs/review21-central-merge/`: integration recipe, prior resources and copied addendum.
- `data/runs/review21-source-rebuild/` and `review21-canonical-maintenance/`: frozen sources, reconstructed candidates, source accounting and identity crosswalks.
- `data/runs/review21-final-audit/`, `review21-final-repair-queue/` and `review21-validation/`: fresh audit, remaining workload, reconstruction checks, passing tests and separate source/canonical revision hashes.
- `data/runs/step1-continuous-20261117/`: continuous-work checkpoints and reusable acceptance/rebuild/validation recipes.

A service usage-limit interruption stopped the first review attempt. Both workers resumed on 17 November at 16:52 UTC. Processing continues with two workers; the next meaningful checkpoint is another accepted and rebuilt source batch.
