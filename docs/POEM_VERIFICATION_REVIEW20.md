# Step 1 source-integrity continuation — Review 20

Two workers reviewed Hood (PG15652) and Swinburne (PG35402). Their isolated proposals were checked and merged centrally, followed by reconstruction and a full two-thread audit. This is another completed source-repair batch; **step 1 remains incomplete**. No new literary-identity adjudication, publication-date certification, topic fitting or historical release was performed.

## Book findings

| Source | Main source units | Applied changes and holds |
| --- | ---: | --- |
| Hood | 171 | Separate merged works such as *The Exile* and the following poem; retain *Miss Kilmansegg* whole. Remove 45 editorial footnotes, 41 exact reference tokens and three authored prose prefaces from model text, retaining all raw source material. Seven units stay under review and *The Sea of Death* remains a published fragment. |
| Swinburne | 62 | Replace fragmented/contaminated observations with whole printed works. Exclude 14 non-poem regions, including front prose and the French *Laus Veneris* introduction; omit one exact interior editorial footnote. Preserve two verse dramas whole and mark their genre explicitly. |

The two books previously contributed 298 selected observations; their profiles contain 233 main source units. This count change reflects granularity and exclusions, not a percentage quality score.

Hood's *Carelesse Nurse Mayd* was already complete at lines 26042–26063; the apparent extension was the following work. The checked boundaries for *To a False Friend* (2096–2115) and *The Song of the Shirt* (13138–13239) remain intact. The last two stanzas of one *Song* are explicitly attributed to Barry Cornwall by a source footnote. Its verse remains intact, with an authorship-review hold rather than an unsupported single-author claim.

Six Hood text discrepancies remain unresolved. In *The Two Peacocks of Bedfont*, a repeated phrase appears 25 times in raw HTML but once in prepared text. That difference does not establish that the shorter source is truncated. Comparison-only accent/ligature folding is disclosed in the book evidence; no spelling repairs were applied to model text. All 171 raw fixtures and prepared model texts passed acceptance checks.

Swinburne's two explicit French translations are marked translated, with English text language distinguished from French source language. Four imitation/adaptation cases remain uncertain. French/Latin titles and short foreign epigraphs do not change whole-work text language. Both complete plays are marked `verse_drama`, preserving all speakers and subdivisions while excluding them from the nominal original-English poem cohort. They receive unit-policy review rather than automatic splitting into poems.

## Rebuilt source candidates

- **8,577 provisional candidate identities**, with all original 8,555 legacy records still traceable through the crosswalk chain.
- **1,424 checked source boundaries**, up from 1,201 in the preceding run.
- **6,106 source-supported candidates** under the combined checked-boundary/structural-evidence measure.
- **2,471 remaining source cases**, compared with 2,646 in the preceding candidate corpus. The cohort changed, so this is a workload count, not a controlled accuracy comparison.
- **18 identity pairs remain pending**. No new identity decisions were made in this source-only batch.

The fresh format comparison records 5,673 structural matches, 1,866 comparison reviews and 1,038 unresolved matches. Combining source-boundary rules with that comparison provides the source-supported count above. Structural agreement is not independent human, date or thematic certification, and a complete printed fragment is not a complete larger original work.

All 15 instances of nonblank source material outside replacement units are accounted for as typed non-poem material or exact declared artifacts. Raw sources, prior witnesses and earlier research outputs remain preserved. No new corpus is marked analysis-ready.

## Validation and artifacts

The final audit processed all 150 books using **two observed threads**. All 8,577 source reconstructions and offset mappings pass. The full suite passes **136 tests and three subtests** (14 dependency warnings); both book acceptance checks pass. All seven baseline research artifact hashes remain unchanged.

- `data/runs/review20-review-pg15652/` and `review20-review-pg15652-acceptance/`: Hood source review and acceptance.
- `data/runs/review20-review-pg35402/` and its `acceptance/` subfolder: Swinburne source review and acceptance.
- `data/runs/review20-central-merge/`: centrally checked proposal identities and integration recipe.
- `data/runs/review20-source-rebuild/`: reconstructed candidates, frozen sources, variant and artifact accounting.
- `data/runs/review20-canonical-maintenance/`: provisional selected identities and original-legacy crosswalk; this maintains identifiers after source changes.
- `data/runs/review20-final-audit/` and `review20-final-repair-queue/`: latest comparison and prioritized queue.
- `data/runs/review20-validation/`: sealed validation summary, tests and separate source/canonical content identities.

Continue source review on the remaining cases. Known fragments, authorship ambiguity and conflicting edition text stay explicitly held; they are not cleared by similarity scores or parser-generated endings.
