# Poem verification continuation — Review 14

> Superseded by [Review 15](POEM_VERIFICATION_REVIEW15.md), which withdraws insufficient earlier corroborations and updates the source-reassembly queue. The counts below are historical.

A complete **source-comparison pass** has now covered all **8,555 retained observations across 150 Gutenberg books**. The initial Review 13 migration had already removed 11 non-poem observations from the original 8,566-record B file.

This pass downloaded and froze each book's HTML file, checked its Gutenberg identifier, and compared its complete HTML work blocks with the frozen plain-text source and reconstructed model text. HTML and plain text are **two formats of the same digitized edition**, not two independent published editions. These results are structural source evidence, not independent human literary or date judgments.

## Results on the existing retained records

| Result | Records | Meaning |
| --- | ---: | --- |
| Structurally corroborated | 5,411 | Complete normalized text matches a bounded HTML work with explicit verse structure. Text-quality flags do not permit an automatic pass. |
| Confirmed additional non-poem observations | 18 | Directly inspected source regions are contents, editorial prose, or front matter. |
| Confirmed additional boundary defects | 6 | Five truncated poems and one merged observation; parser rules and source-backed fixtures now repair these. |
| Comparison requires review | 2,099 | Text/heading differences, possible extra or missing material, or quality flags prevent corroboration. |
| No sufficient matching HTML structure | 1,021 | The format does not provide a matching independently identified work block under the current checks. |
| Total | 8,555 | Every retained observation has a recorded outcome. |

The last two rows total **3,120 unresolved source comparisons**. They are not a claim that every such poem is defective. For example, edition punctuation, annotation placement, and numbering can prevent comparison. Previously checked source boundaries for *Dover Beach* and *The Fish* remain valid; a remaining HTML comparison difference does not undo that earlier evidence.

No record was marked as independently human reviewed. No first-publication date or thematic interpretation was certified in this pass.

## Confirmed new defects and repairs

### Five additional truncated poems

| Book | Work | Earlier span | Correct complete span | Missing material |
| --- | --- | --- | --- | --- |
| PG 313 | Ballade of a Ship | 242–271 | 242–278 | ENVOY stanza |
| PG 313 | Ballade by the Fire | 283–312 | 283–319 | ENVOY stanza |
| PG 313 | Ballade of Broken Flutes | 324–355 | 324–362 | ENVOY stanza |
| PG 313 | Ballade of Dead Friends | 367–396 | 367–403 | ENVOY stanza |
| PG 74745 | As I Grew Older | 903–921 | 903–941 | The Shadow / I am black passage and the concluding My hands! appeal through Of sun! |

The parser had treated internal section breaks or ENVOY labels as new work boundaries. Complete source-backed work rules now preserve those sections. The published HTML blocks corroborate the repair; complete frozen text fixtures check the source endings.

### One merged observation

The Teasdale record **Stars**, PG 591, formerly covered lines **253–297**, containing both *Stars* and *“What Do I Care?”*. They are separate entries in the contents and separate works in the source. Parser proposals now use:

- *Stars*: **253–280**.
- *What Do I Care?*: **285–297**.

The general parser's caution about quoted headings remains; the repair uses edition-bound work evidence instead of globally accepting every quoted line as a title.

### Eighteen additional contaminated observations

| Book | Count | Confirmed source problem |
| --- | ---: | --- |
| PG 109, Millay | 2 | Contents-list excerpts, including an incipit list presented as When the Year Grows Old. |
| PG 4800, Shelley | 3 | Mary Shelley's editorial prefaces/postscript, with contents mixed into one record. |
| PG 1280, Spoon River Anthology | 5 | Alphabetical contents/index fragments. One also swallowed the first poem. |
| PG 16950, Rossetti | 4 | Collection contents and devotional subsection lists. |
| PG 74745, Hughes | 4 | Imprint/front matter, Carl Van Vechten's introduction, and contents. |

Together with the 11 exclusions from Review 13, this identifies **29 contaminated observations in the original analysis-ready B snapshot**. The original snapshot is preserved; the exclusions apply to corrected extraction proposals and review artifacts.

The first *Spoon River Anthology* poem, **The Hill**, had been hidden inside a contents-list observation. It is recovered as its own source-backed span, **332–378**. This is a recovery proposal requiring proper canonical identity handling, not an automatic reuse of the mixed record's identity.

## Remaining work is concrete

The repair queue contains **3,527 records**. Its action counts are not counts of confirmed defective poems, and several actions can concern the same record:

- **316** possible early endings relative to a mapped full HTML block.
- **173** observations containing multiple separately bounded HTML blocks.
- **13** sequence/narrative grouping questions, preserved for policy review rather than automatically split.
- Additional checks cover extra source material, text-quality flags, and edition/heading differences.

A mapped HTML block can be a section, sequence, or containing work. The **7,965 mapped blocks and 2,752 repair/missing-unit proposals are not a new canonical poem count**. Pure Roman chapter headings are excluded from missing-poem proposals. Remaining hierarchy and unit-policy cases still need adjudication.

The queue can include records with corroborated normalized text when source metadata or literary-unit grouping still needs attention. Therefore its size is not the same as the unresolved-comparison count.

## Artifacts and reproduction

- `data/runs/review14-source-verification/html/`: all 150 frozen HTML files and acquisition log.
- `data/runs/review14-verification/verification_summary.json`: final outcome counts and verifier/rule hashes.
- `data/runs/review14-verification/cross_format_evidence.json`: one outcome per retained observation, with HTML heading/end evidence and source identities.
- `data/runs/review14-verification/HTML_boundary_proposals.csv`: exact mapped source spans with HTML/source hashes; proposals remain unverified.
- `data/runs/review14-verification/text_quality_audit.csv`: separate poem/text-quality checks.
- `data/runs/review14-repair-queue/boundary_review_queue.csv`: prioritized work queue.
- `data/runs/review14-repair-queue/boundary_review_details.json`: detailed actions and proposed full source boundaries.
- `data/runs/review14-repair-queue/source_boundary_registry.csv`: outcomes for all retained records.
- `data/runs/review14-repaired-source-drafts/`: **8,737 unverified extraction proposals** regenerated after confirmed repairs/exclusions. These are occurrences/proposals, not a deduplicated replacement corpus.

```bash
# Reuse the frozen HTML cache, writing a new audit directory.
python scripts/20_verify_source_boundaries.py \
  --input data/runs/review13-provenance-migration/reconstructed_review_candidates.csv \
  --html-cache data/runs/review14-source-verification/html \
  --out data/runs/NEW_SOURCE_VERIFICATION

python scripts/21_prepare_boundary_review.py \
  --input data/runs/review13-provenance-migration/reconstructed_review_candidates.csv \
  --audit data/runs/NEW_SOURCE_VERIFICATION \
  --out data/runs/NEW_BOUNDARY_REVIEW
```

For a fresh acquisition, use `--fetch-html` with a new directory; retrieval is serial with a two-second delay. The audit stores hashes, IDs, and local file paths. Reusing a completed verification output directory is rejected.

Source publications: [Teasdale, Flame and Shadow](https://www.gutenberg.org/ebooks/591), [Robinson, The Children of the Night](https://www.gutenberg.org/ebooks/313), [Hughes, The Weary Blues](https://www.gutenberg.org/ebooks/74745), [Masters, Spoon River Anthology](https://www.gutenberg.org/ebooks/1280). Full edition identities and hashes are in the acquisition/comparison manifests.

## Checks and limits

The full suite passes **99 tests**, including frozen source-boundary regressions, rejection of truncated/merged comparisons, numbered headings, explicit untitled-rhyme containers, and protection against treating arbitrary stanzas or Roman chapter headings as independent poems. Source/rule hashes in the final audit were checked against its frozen implementation, all 150 HTML editions were identified, and no source-position mapping errors occurred.

Original sample, assignments, reviewed spans, and historical report hashes still match the preserved baseline. Regenerated proposals contain zero automatic human-verification flags. No replacement taxonomy was trained from unresolved observations.
