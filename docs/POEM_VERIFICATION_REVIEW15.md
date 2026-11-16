# Poem verification continuation — Review 15

> Continued in [Review 16](POEM_VERIFICATION_REVIEW16.md), which applies the repairs and rebuilds provisional canonical candidates. Counts below describe the earlier run.

This review continues source verification before rebuilding the canonical corpus or fitting topic models. It supersedes Review 14's automated boundary counts. All comparisons use the previously frozen 150 Gutenberg HTML editions; no new source downloads were needed.

## Source findings and parser changes

The existing Python parser and extraction pipeline now support edition-hash-bound layout profiles. They preserve raw source spans, remove only explicitly listed source artifacts, and record the transformation identity. Proposed boundaries remain unverified until reviewed.

- Harper (PG679): 113 old observations overlap 42 proposed source units. Running page headers split poems and sometimes attached fragments to neighboring titles. Four boundaries are source-checked: *My Mother's Kiss*, *A Grain of Sand*, *The Crocuses*, and *The Lost Bells*. The proposed *Maceo* and *Fishers of Men* spans remain unresolved because printed running headers conflict with them. An independent print edition is needed.
- Drake (PG317): *The Culprit Fay* is reassembled across its epigraph, numbered sections, and concluding song, source lines 70–836. The old title-bearing observation held only the epigraph; the rest had been mislabeled.
- Teasdale (PG596): *May Day*, lines 557–577, restores the final stanza omitted by the earlier span.
- Owen (PG1034): *Strange Meeting* ends at line 203. Editorial commentary is excluded; the alternate version and alternate line are preserved as two linked textual variants, rather than appended or discarded as non-poetry.
- Macaulay (PG847): eleven old observations contain introductions, mixed prose/verse, or fragments. Four narrative lays are proposed as source units. *Horatius*, lines 657–1459, has a checked seventy-stanza boundary. The other three remain proposals; the dotted ending of *Virginia* specifically remains unadjudicated.

The source-review export contains 49 proposed units, eight checked boundaries, 131 relationships to legacy observations, and two linked variants. All 49 model texts reconstruct from their frozen source spans. These are source proposals, not 49 newly certified canonical poems. No independent human reviews or publication dates were created.

## Corrections to automated verification

HTML heading levels do not consistently distinguish poems from page headers or internal sections. The verifier now uses explicit contents titles across heading levels, recognizes short titles such as *Dew*, and refuses to use a repeated title plus folio as proof of a work ending. Legacy fragments that overlap an edition profile must enter the source-reassembly queue rather than gain corroboration from matching another fragment.

The earlier automated pass was too permissive. In particular, Harper's *The Crocuses* was incorrectly corroborated at a page header. Withdrawing other earlier corroborations means their evidence was insufficient under the stronger checks; it does not establish that every withdrawn record is defective.

Verifier code and evidence assets are frozen at audit start and checked again before sealing the output. A changing implementation cannot silently produce a mixed-version audit.

## Updated retained-corpus results

| Outcome | Records |
| --- | ---: |
| REVIEW_REQUIRED | 2,229 |
| EXCLUDED_CONFIRMED_NON_POEM | 24 |
| STRUCTURALLY_CORROBORATED | 5,050 |
| UNRESOLVED | 1,123 |
| CONFIRMED_BOUNDARY_DEFECT | 11 |
| SOURCE_LAYOUT_REASSEMBLY_REQUIRED | 117 |
| EXCLUDED_TEXTUAL_VARIANT | 1 |
| Total | 8,555 |

Compared with Review 14, 398 earlier corroborations were withdrawn and 37 supported matches were added. The final corroborated count is 5,050, replacing the intermediate 5,064 figure reported during this review. The 24 excluded observations include wholly non-poetic and mixed prose/verse observations; together with the initial 11 exclusions, 35 original observations require exclusion or reassembly. The textual variant is tracked separately. The repair queue contains 3,886 records, including sequence/unit-policy reviews of some structurally matching texts.

## Artifacts and remaining work

- `data/runs/review15-verification-current/`: complete retained-corpus comparison and frozen verifier evidence.
- `data/runs/review15-repair-queue-current/`: prioritized review actions and source registry.
- `data/runs/review15-source-review-current/`: raw and cleaned proposed texts, source hashes, legacy relationships, and linked variants.
- `data/runs/review15-source-drafts-current/`: 8,655 unverified parser proposals across 150 books; these are not deduplicated canonical records.

The seven baseline research artifacts remain unchanged. No model was refitted on contaminated observations. Next, resolve the reassembly and uncertain source boundaries, review canonical identities and deduplication, and regenerate the clean cohort. Controlled refits, independent motif-versus-theme evidence, label challenges, immutable taxonomy revisions, and historical analysis still follow those corpus gates. Structural agreement between two formats of one edition does not provide independent literary interpretation or publication-date verification.

## Reproduction and validation

```bash
.venv/bin/python scripts/20_verify_source_boundaries.py \
  --input data/runs/review13-provenance-migration/reconstructed_review_candidates.csv \
  --html-cache data/runs/review14-source-verification/html \
  --out data/runs/NEW_VERIFICATION_DIRECTORY
.venv/bin/python scripts/21_prepare_boundary_review.py \
  --input data/runs/review13-provenance-migration/reconstructed_review_candidates.csv \
  --audit data/runs/NEW_VERIFICATION_DIRECTORY \
  --out data/runs/NEW_QUEUE_DIRECTORY
.venv/bin/python scripts/22_prepare_profile_review.py \
  --input data/runs/review13-provenance-migration/reconstructed_review_candidates.csv \
  --out data/runs/NEW_SOURCE_REVIEW_DIRECTORY
```

Completed evidence directories are preserved; use new destinations for reruns. The 23 focused source-verification/profile tests pass, source reconstruction passes for all 49 exported proposals, compilation succeeds, and `git diff --check` is clean. Integration tests use locally cached embedding models; an unrestricted test attempt stalled during model loading and was interrupted, then rerun with Hugging Face/Transformers offline mode.

The final offline full suite passes **112 tests and three subtests** (14 dependency warnings). The wheel builds with both integrity JSON resources included. Logs and baseline-preservation evidence are sealed in `data/runs/review15-validation-current/`.
