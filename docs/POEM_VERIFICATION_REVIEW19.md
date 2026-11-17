# Six-book integration and two-thread processing — Review 19

The six completed book reviews are now applied to the source rules and provisional corpus. Processing has switched to **two book-audit threads**, as requested. This is progress on steps 1–2, not a completed source/canonical release.

## Applied source work

| Book | Source units | Important corrections |
| --- | ---: | --- |
| Dickinson, Series One (PG2678) | 116 | Recover untitled/missing poems; split merged works; retain the manuscript *Renunciation* text as a linked variant, not an independent main observation. |
| Dickinson, Third Series (PG12241) | 166 | Recover numbered poems; preserve the two main-numbered *Forbidden Fruit* sequence members and their internal labels. |
| Hardy, Satires of Circumstance (PG2863) | 107 | Recover *Men Who March Away*; retain fifteen miniatures as sequence members and both parts of *The Sacrilege*. |
| Hardy, Poems of the Past and the Present (PG3168) | 97 | Recover *V.R.* and Bembo's epitaph; flag five translations, an uncertain Schiller imitation, and the Sapphic source fragment. Remove only three exact footnote-reference tokens. |
| Wilcox, Poems of Pleasure (PG51614) | 77 | Separate *An Old Fan* and *No Classes!*; preserve *Two Prayers* as a complete parent sequence and distinguish the two *New Year* works. |
| Yeats, The Wild Swans at Coole (PG32491) | 40 | Reunite numbered fragments/dialogue under printed main works; retain parent-sequence policy metadata. *A Thought from Propertius* remains translation/adaptation-unknown. |
| Total | 603 | Full source units, not 603 newly discovered independent poems. |

Dates and independent human verification remain uncertified. A source fragment is not promoted to a complete original work. Printed parent sequences and sequence members retain their explicit unit types for later cohort-policy adjudication.

## Parser and metadata corrections

The contents-based HTML verifier previously scanned beyond the actual contents, learned words from verse, and could mistake a late repeated title for the start of the collection. In Wilcox this suppressed almost every actual poem heading. It now learns keys only from the contents region, including table links, and preserves duplicate titles as separate source boundaries. A regression test reproduces the failure.

Reconstruction now preserves explicit imitation/originality, parent-title, sequence and printed-number metadata. Sequence parents receive sequence-policy review instead of being automatically described as accidentally merged poems. Linked-variant export accepts matching embedded provenance and rejects contradictory source hashes; a duplicate-key error caught during the first rebuild was corrected before sealing a successful output.

## Source rebuild

The input contained 8,552 candidate occurrences. The applied profiles produce **8,646 reconstructable candidate occurrences**: 7,385 input observations were retained and 1,167 reconciled to source units. Recovered works and corrected granularity can increase or decrease the count; the count itself is not a quality measure.

| Evidence recorded by the source rebuild | Occurrences |
| --- | ---: |
| Checked source boundaries | 1,201 |
| Retained structural corroboration | 4,794 |
| Comparison review required | 1,721 |
| Unresolved structure | 870 |
| Explicit layout proposals, fragments or text differences | 60 |
| Total | 8,646 |

These are rebuild-stage evidence categories; the fresh final comparison is recorded separately. Source translation metadata now explicitly identifies 71 translated units. Two works remain translation/adaptation-unknown and four newly recovered units retain blank/unknown translation claims rather than an invented declaration. All 150 prepared source files are frozen in the rebuild directory.

All 163 instances of nonblank source material outside replacement units are accounted for as typed apparatus or explicitly recorded artifacts. No untyped verse was silently discarded. Three linked textual variants are preserved, including the Dickinson manuscript variant and the earlier Owen alternatives.

The new candidate identities remain provisional. The original 8,555-record crosswalk is carried forward through the rebuild chain; fuzzy work/version/excerpt decisions remain pending. No scientific model or historical series has been refitted.

## Current artifacts

- `data/runs/review19-central-merge/`: checked proposal hashes and central integration recipe.
- `data/runs/review19-two-thread-input-audit/`: pre-rebuild comparison using two observed threads.
- `data/runs/review19-source-rebuild-final/`: reconstructed candidates, frozen sources, variants and material accounting.
- `data/runs/review19-canonical-release-candidates/`: provisional identities and the chained original-legacy crosswalk.
- `data/runs/review19-adjudicated-final-audit/`: final two-thread comparison of the rebuilt candidates.

The six review dossiers remain preserved under `review19-review-pg*`; the Hardy v2 folders are authoritative. The first `review19-source-rebuild/` attempt is incomplete and must not be used as a successful run.


## Identity review and final verification

Four explicit source-text decisions group renamed/reprinted witnesses of Brontë's *The Consolation* / *Lines Written from Home*, Whitman's *Ethiopia Saluting the Colors*, Eliot's *Cousin Nancy*, and Teasdale's *Message* / *To One Away*. The full verse was compared directly against frozen source spans. Both text versions remain in the occurrence/version registry; four redirects record identity changes. These are provisional source-text judgments, not independent human or first-publication certification. Three merged groups expose conflicting inherited publication-year claims (six occurrences), which remain unresolved rather than being assigned the earliest year automatically.

The final corpus has **8,642 provisional canonical identities from 8,646 source occurrences**, with **18 fuzzy identity pairs pending**. The fresh comparison records 5,661 structural matches, 1,871 review cases and 1,110 unresolved matches. Combining checked boundaries with structural evidence gives **5,996 source-supported canonical candidates** and **2,646 remaining source cases**. The broader repair queue includes policy/quality reviews of some matching observations. These counts describe the changed candidate corpus, not a controlled improvement percentage on identical observations.

The final audit used **two observed threads across all 150 books**. The source-packet runner now defaults to two workers, and active audit commands explicitly request `--workers 2`.

Validation is sealed in `data/runs/review19-core-validation/` and `data/runs/review19-delivery-validation/`: all 8,646 source reconstructions and offset maps pass; all 8,555 original legacy identities remain accounted for; all seven original research artifact hashes are unchanged. The full suite passes **133 tests and three subtests** (14 dependency warnings). No candidate is analysis-ready; no thematic refit or historical release has occurred.

Source-observation identity and selected canonical-corpus identity are separately hashed in `review19-core-validation/canonical_revision.json`. Decisions and their full source evidence are preserved in `review19-identity-decisions/`. Earlier unadjudicated canonical/audit runs and interrupted attempts remain historical/intermediate artifacts; use the final paths above.
