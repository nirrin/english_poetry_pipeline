# Remote GPU concurrency benchmark

Six balanced exposed cases were run twice with the frozen model, prompts, seed, and context on the RTX 5060 Ti. All six produced technically valid cases in each run. Batch elapsed time was 216.58 s at one worker and 200.56 s at two workers (7.4% faster at two). The sum of per-case wall durations was 216.32 s and 365.66 s respectively, reflecting overlap and GPU contention. One of six cases differed in the checked categorical fields: extent. The other five matched on presence, subtype, acoustic status, expression, extent, significance, and function assessment status.

The one-worker setting was selected for the locked panel because output stability was prioritized over a modest throughput gain. The actual benchmark remains developmental and separate from the common results. See `benchmark_comparison.csv`, raw attempts, and each run manifest.
