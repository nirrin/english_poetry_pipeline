# Corpus B parsed poem audit

**Date:** 2026-12-09  
**Scope:** `data/corpus_b_separate/corpus_b_poems.parquet` and its prepared Gutenberg source bodies.

## Result

The Parquet is **not clean enough to certify**. A deterministic breadth sample of two records per book (268 records across all 134 books) showed exact text alignment with the line spans encoded in each `poem_id` for all 268 sampled rows, after the builder’s standalone-author-credit cleanup. That confirms source copying for the sample; it does not establish that each span is one complete poem.

The corpus-wide scan found clear segmentation and contamination problems:

- 57 automated paratext review candidates across 9 books, plus 3 manually added structural failures not caught by the simple title rules. Candidate rows are in `paratext_candidates.csv`; inspect the full text in the Parquet before deciding any row-level correction.
- Gutenberg wrapper/license strings: 0 rows detected. Empty poem texts: 0.
- Editorial footnote markers appear in 402 rows across 9 books, especially Gutenberg 47143 (263) and 29091 (127). These are source annotations embedded in extracted text and need review even when the poem itself is present.

## Confirmed examples

- **PG59788, Thomas Campbell:** 39 rows are titled as a prefatory memoir or notes to specific pages. These are explanatory prose, not poems.
- **PG71008, Winthrop Mackworth Praed:** extracted “Introductory Notice” and book-list/publisher material include editorial or advertising prose.
- **PG76716:** publisher catalogues and sales notices were extracted as poem records.
- **PG77549:** a publisher’s children’s-books advertisement was extracted as a poem.
- **PG42301:** book catalogues and sales lists were extracted as poems.
- **PG8639, `proposal_pg8639_000026_000051`:** the “Metrical Letter” record is actually a contents list for multiple sections, with no poem text.
- **PG12622, `proposal_pg12622_007800_008056`:** the extracted text begins with prior contents entries (“The Daisy”, “The Wallflower”) before “The Progress of the Rose”; this is a boundary contamination.
- **PG14616, `proposal_pg14616_000017_000055`:** dedication and section headings were joined to the beginning of a dramatic poem.

## Audit artifacts

- `stratified_sample_2_per_book.csv`: the 268 sampled records, with exact source-span match results and paratext flags.
- `paratext_candidates.csv`: automated candidates and manually confirmed structural cases for review.
- `audit_summary.txt`: machine-count summary.

These checks establish that the current extraction includes false poem records and mixed spans. They do not yet provide a corrected corpus or certify all remaining poem boundaries.
