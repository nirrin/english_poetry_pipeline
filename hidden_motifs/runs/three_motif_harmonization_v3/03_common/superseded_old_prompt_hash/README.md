# Superseded common run — do not analyze or pool

This 120-case run completed on the remote GPU, but its saved wire requests and `run_manifest.json` use Stage B prompt SHA-256 `e0bd814f3cb5433c9e1eb037affe14c9d16470dc6721863583cb3420eeee7764`. The corrected frozen Stage B prompt is `7d50b09fdd29619b9fa069643655c1e6b7e89d4e07edd7684241eb33fd98dd07`. The mismatch was discovered during post-run provenance verification. These outputs are retained for audit only; they are not the v3 common-panel result and must not be included in summaries, comparisons, or denominators.

The earlier smoke and concurrency benchmark outputs under `02_benchmark/superseded_old_prompt_hash/` share the stale Stage B prompt hash and have also been retained as audit material only.

The earlier worker-2 partial also used the stale Stage B prompt hash; it is retained inside `worker2_partial_not_for_analysis/` and excluded from all final outputs.
