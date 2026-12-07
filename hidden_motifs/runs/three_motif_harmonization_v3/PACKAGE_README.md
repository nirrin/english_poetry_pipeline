# Package contents and handling

This archive contains the completed v3 computational run, its plan and protocol, the checksum-verified GPU smoke/benchmark/common outputs, raw wire attempts, final reports, the 48-case masked reader packet, and the bounded historical audit findings.

The archive intentionally excludes `.env`, the private 120-case sample join key, reader lock/join keys, and human answer files. No human responses have been received; the review packet contains blank response fields only. The opaque case IDs and poem texts remain available for reproducibility.

`03_common/output_frozen/` is the only v3 common-panel output for analysis. All content under `superseded_old_prompt_hash/` is retained solely to document the prompt-hash mismatch and must not be pooled with the corrected results. `04_bridge/` contains the prepared masked input; the optional bridge inference was deferred.

The common-panel report is `03_common/COMMON_PANEL_RESULTS.md`; the overall summary and limitations are in `FINAL_HARMONIZATION_SUMMARY.md`. Machine-readable per-file hashes are in `SHA256SUMS`; file-level metadata and status are in `manifest.json` and `00_provenance/freeze_manifest.json`.
