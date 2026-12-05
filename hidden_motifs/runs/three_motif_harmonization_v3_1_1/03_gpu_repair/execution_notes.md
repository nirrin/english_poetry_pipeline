# Remote execution notes

- The first targeted-schema smoke bundle was stale: its `v31_policy.py` did not export `targeted_repair_schema`. The container stopped at import, before any inference request. A refreshed checksummed bundle was built and the three-fixture smoke then passed with no schema errors or unknown aliases.
- The first bounded repair container start was refused by the runner because the log file was inside its required-empty output directory. The guard stopped before model discovery or inference. The successful run used a clean `output/data` mount and stored logs outside it.
- The successful repair run used five queued cases, one worker, two substantive requests per case, no retries, no model fallback. All 10 raw request/response records and SHA-256 manifests are preserved in `remote_output/`.
