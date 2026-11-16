# Source reconciliation and provisional canonical rebuild — Review 16

This continues priorities 1–2. It applies the accumulated source repairs to a new candidate dataset and rebuilds identities without overwriting the original research data. **The full corpus review is not complete, and these outputs are not a release-ready corpus.**

## Additional source work

- **Hood, PG15652:** *The Song of the Shirt* is restored from lines 13138–13157 to 13138–13239. The old record contained its first two stanzas. The Rossetti introduction and contents are typed separately from verse.
- **Lear, PG13646:** 113 explicit HTML rhyme containers correspond to 113 four-line source groups, including introductory verse. One legacy record merges the Vienna and boat rhymes; the new units separate them. Other boundary changes mainly remove neighboring illustration markers, rather than restore missing verse. The plain `Philoe` / HTML `Philœ` transcription difference is recorded. Repeated incipits are distinguished by source spans.
- **Dickinson, PG2679:** all 170 printed numeric markers match in order across the two frozen formats. Four are section divisions; 166 delimit poems. Every complete numbered poem matches its HTML interval. The introductory verse is retained separately, producing 167 source units. This recovers untitled poems and separates the preface from verse. Titles are source headings or incipits, not newly asserted authorial titles.
- **False alarm corrected:** Hood's *To a False Friend* already ends correctly at line 2115. The HTML proposal included the following `ODE` heading. The review ledger caught that overlap during preparation; the published source rule retains the correct ending. That poem was not truncated.
- **Earlier repairs applied:** source units now include the previously checked *Dover Beach*, *The Fish*, *The Culprit Fay*, *May Day*, the Lang ballades, Harper repairs, *As I Grew Older*, and the other checked boundaries. *Strange Meeting* retains its main text; editorial remarks and two linked textual variants are separate.

These checks concern the frozen source edition. Two formats of one edition do not constitute independent literary or date review. Harper's ambiguous *Maceo* / *Fishers of Men* spans and three Macaulay lays remain source-layout proposals.

## Reconciliation of all 8,555 legacy observations

| Legacy outcome | Observations |
| --- | ---: |
| Retained as candidates | 8,178 |
| Reconciled to source units | 353 |
| Excluded typed source regions | 23 |
| Retained as a linked textual variant | 1 |
| Total | 8,555 |

This produces **8,519 candidate occurrences**, including 336 new or revised occurrences. Every candidate reconstructs from its frozen source. All 150 prepared source files are copied into the reconciliation run with an explicit source manifest; a model-text hash is never relabeled as a raw-source hash. The reconciliation preserves complete legacy rows, original text hashes, many-to-many source relationships, and exact reconstruction mappings. It does not treat a fragment-to-whole relationship as an authorized historical identity alias.

All 221 cases with nonblank source material outside replacement units are accounted for as typed editorial/contents material, printed section numbers, explicitly profiled artifacts, or illustration markers. Their source lines are retained in the accounting ledger. No untyped source passage was silently discarded by this rebuild.

The reconciliation retains these source-evidence categories (the fresh comparison below is recorded separately):

| Candidate source evidence | Occurrences |
| --- | ---: |
| Checked source boundary | 300 |
| Prior full-format structural corroboration | 4,939 |
| Comparison requires review | 2,128 |
| No sufficient matching HTML structure | 1,111 |
| Unadjudicated source-layout proposal | 41 |
| Total | 8,519 |

There are **3,280 remaining candidate source cases** in the last three categories. The 4,939 structural matches do not become independent human reviews. Zero dates or independent human judgments have been certified. Original-date claims on retained observations remain unverified; new source units do not inherit those claims as facts.

## Fresh audit and canonical identities

The fresh cross-format audit of the rebuilt candidates records 5,156 structural matches, 2,177 comparison reviews, and 1,186 unresolved matches. It reports zero remaining defects or exclusions under the currently registered source rules. This does not establish that every unregistered boundary is correct. Combining checked source boundaries with structural matches gives a 5,239-occurrence source-supported review pool; some checked boundaries still have HTML-format comparison differences.

The canonical rebuild contains 8,519 provisional identities and 8,183 preserved identity seeds. Both MinHash retrieval channels were run. There are 22 unresolved fuzzy pairs involving 44 occurrences; no fuzzy merges or historical aliases were invented. All 22 pairs now have dossiers containing both model texts, exact source spans, source hashes, and review actions. They include version/title variants and source-boundary challenges, such as fragmented *Disobedience* and a missing *Pied Piper* opening. No candidate is marked analysis-ready.

The rebuilt repair queue contains 3,636 records, including unit-policy and quality reviews of some structurally matching observations. That queue is broader than the 3,280 cases lacking the combined source evidence.

## Rebuild behavior

`scripts/23_rebuild_source_candidates.py` applies source-hash-bound work rules and profiles before deduplication. It replaces overlapping fragments with explicitly identified source units, preserves variants, quarantines unresolved observations as candidates, and freezes a complete reconciliation ledger. Large verse texts use conservative line-based offset mappings; changed blocks cannot be cited as exact unchanged source passages.

`scripts/24_rebuild_canonical_candidates.py` verifies the reconciliation artifact hashes, retrieves fuzzy candidates through both word and character MinHash indexes, and invokes the existing canonicalizer. Only exact normalized text with a known shared author merges automatically. Fuzzy matches remain review cases. Unchanged observations retain identity seeds, and any exact duplicate merge produces an explicit redirect. A separate legacy crosswalk records splits/reassembly without inventing identity decisions. The runner refuses to produce analysis-ready observations from this unreviewed rebuild.

## Current artifacts

- `data/runs/review16-legacy-verification-expanded/`: comparison of the full legacy input under the current source rules.
- `data/runs/review16-source-rebuild-frozen/`: 8,519 reconstructable candidates, source audits, legacy accounting, and frozen code/rules.
- `data/runs/review16-canonical-rebuild-frozen/`: canonical candidate identities, deduplication review, and legacy crosswalk.
- `data/runs/review16-rebuilt-verification/`: fresh comparison of the rebuilt candidate texts.
- `data/runs/review16-rebuilt-repair-queue/`: updated prioritized source and unit-policy queue.
- `data/runs/review16-identity-dossiers/`: 22 source-grounded fuzzy identity cases.
- `data/runs/review16-source-drafts-expanded/`: updated full-parser proposals; these are not canonical identities.

The earlier `expanded` canonical run supplied the fresh comparison and identity dossiers. The final `frozen` run adds self-contained source snapshots and removes an ambiguous legacy hash field; model texts, source spans, and canonical assignments are checked for equivalence in the validation evidence. Other earlier Review 16 directories are intermediate experiments or interrupted attempts. Use the completed artifact directories listed above and their hash manifests.

## Remaining work

Resolve the remaining source cases and ambiguous edition boundaries; adjudicate fuzzy identity/version/excerpt cases; and establish first-publication evidence before producing an eligible historical cohort. The rebuilt candidate pool is a concrete starting point for that work, not completion of priorities 1–2. No model refit or historical release has been performed.

## Reproduction and validation

```bash
.venv/bin/python scripts/23_rebuild_source_candidates.py \
  --input data/runs/review13-provenance-migration/reconstructed_review_candidates.csv \
  --audit data/runs/review16-legacy-verification-expanded \
  --out data/runs/NEW_SOURCE_REBUILD
.venv/bin/python scripts/24_rebuild_canonical_candidates.py \
  --source-run data/runs/NEW_SOURCE_REBUILD \
  --out data/runs/NEW_CANONICAL_REBUILD
```

All destinations must be new. The source rebuild includes 150 frozen prepared files and an explicit source manifest; use its `sources/prepared/` directory to reconstruct independently of the working source tree. No scientific sample was selected from the unreviewed candidates.

Validation in `data/runs/review16-validation/` records **118 passing tests and three passing subtests** (14 dependency warnings), exact reconstruction and offset checks for all 8,519 candidates, and unchanged hashes for all seven baseline research artifacts. The wheel builds successfully with the packaged source rules/profiles. The canonical identities, texts and source spans in the final frozen run match the freshly audited expanded run; only the ambiguous legacy model-hash field was removed. Four major artifact manifests were verified.

Four precise additional source-unit proposals—two separate Whitman poems, the full *Pied Piper*, and *Disobedience*—are preserved in `data/runs/review16-next-source-repairs/`. They are not applied in this batch and remain priorities for the next source repair. The identity dossiers must not be treated as independently adjudicated work identities.
