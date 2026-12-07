# Remote GPU concurrency benchmark — frozen prompt

The six balanced exposed cases were run with the checksum-verified Stage B prompt SHA-256 `7d50b09fdd29619b9fa069643655c1e6b7e89d4e07edd7684241eb33fd98dd07`, identical model, seed and context. Both settings returned six valid records. Batch elapsed time was 197.38 s at one worker and 180.41 s at two workers (8.6% faster at two). Sum of per-case wall durations was 197.13 s and 328.48 s respectively, due to overlap and contention. One of six cases differed on the checked categorical fields: extent. The other five matched on presence, subtype, acoustic status, expression, extent, significance, and function assessment status.

One worker was frozen for the 120-case run because it was more stable on the checked interpretation fields. The speed difference was modest. Benchmark annotations remain developmental and separate from the common panel. See `benchmark_frozen_comparison.csv` and both raw attempt directories.
