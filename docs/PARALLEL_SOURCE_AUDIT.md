# Parallel book source audits

The source-boundary audit supports six book-processing threads through `--workers 6`:

```bash
.venv/bin/python scripts/20_verify_source_boundaries.py \
  --input data/runs/review17-parallel-canonical/analysis_candidates_B.csv \
  --bodies data/runs/review17-parallel-source-rebuild/sources/prepared \
  --html-cache data/runs/review14-source-verification/html \
  --workers 6 \
  --out data/runs/NEW_SIX_THREAD_AUDIT
```

Each worker reads one book's frozen source and HTML edition. Workers never edit parser rules, source profiles, or shared output files. One coordinator records progress and writes the final evidence in numeric Gutenberg-ID order, so thread completion order cannot change scientific outputs. The default remains `--workers 1`.

- `book_progress.jsonl` records completed books, observation counts, thread names and elapsed times as the run proceeds.
- `execution_manifest.json` records requested/observed worker counts and per-book execution data.
- `verification_summary.json` and `artifact_hashes.json` are written only after every book completes and the code/evidence snapshots pass their consistency check.

A failed worker aborts the audit without sealing a successful summary. Incomplete output directories are diagnostic records; rerun into a new destination. Downloading sources remains serial when explicitly requested; `--workers` controls local book auditing.

These are deterministic source-comparison threads. Their results retain the existing distinction between source-structure evidence, unresolved comparisons, and independent literary/date judgments. Running more threads does not certify unresolved poems or resolve fuzzy work identities.

## Completed six-thread run

`data/runs/review18-six-thread-verification/` processed all **150 books and 8,552 candidate records** using six observed worker threads. The recorded book-processing interval was **106.7 seconds**; it excludes input/quality preparation and final serialization.

The five scientific output files are byte-identical to the preceding serial audit. The full suite passes **129 tests and three subtests** (14 dependency warnings). Verification and baseline-preservation evidence is sealed in `data/runs/review18-validation/`. Source-review and work-identity questions remain in their existing queues.

Current requested processing preference is **two workers**. Use `--workers 2` for ongoing audits. The source-review packet command defaults to two workers; the earlier six-thread run above is preserved as historical execution evidence.
