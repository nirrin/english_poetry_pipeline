# Corpus B parsing checkpoint

Saved: 2026-12-10

## Current output

- Parquet: `data/corpus_b_separate/corpus_b_poems.parquet`
- Rows: 9,983 across 134 books
- Fields match `data/corpus/all_poems.parquet` (9 fields)
- SHA-256: `122b43d2c9b460f48b52160329486c70d1f81511ac618c0b7c2512b7e65f587b`
- This is a separate Corpus B artifact; canonical outputs were not rebuilt.
- The rows are unverified parser proposals; poem boundaries and inferred dates still need review.

## Parser and verification state

- Parser changes: `scripts/02c_parse_and_segment.py`
- Parquet builder cleanup: `scripts/28_create_poems_parquet.py`
- Corpus B regressions: `tests/test_corpus_b_parser_regressions.py`
- Latest relevant suite: 157 passed (`test_corpus_b_parser_regressions.py`, `test_verified_poem_parser.py`, `test_source_rebuild.py`).
- Latest three fresh samples: seeds 1709, 1861, 2027; two poems per book per seed (804 rows total), zero source-span mismatches and zero content flags after fixing PG55032 prose and boundaries.
- Earlier QA snapshots and backups are retained in this folder. `audit_2026-12-09/` predates the latest fixes and should be treated as historical.

## Rebuild command

```bash
.venv/bin/python scripts/28_create_poems_parquet.py \
  --manifest data/corpus_b_separate/manifest.csv \
  --bodies data/corpus_b_separate/prepared/bodies \
  --out data/corpus_b_separate/corpus_b_poems.parquet \
  --overwrite
```

Only run this command to intentionally refresh the separate Corpus B Parquet; it overwrites that file (the prior iterations have timestamped-by-fix backup copies alongside it).
