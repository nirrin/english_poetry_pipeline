# Sampling update: version 2

The rest of the corpus workflow and the 100/150-source manifests remain unchanged.

## Replaced

- `scripts/06_sample.py`: extended, tested, deterministic stratified sampler.
- `README_START_HERE.md`: updated Section 12 and interpretation notes.
- `SHA256SUMS.txt`: regenerated after changes and new files.

## Added

- `SAMPLING_DESIGN.md`: statistical design, complete CLI examples, estimands, audit fields, author-cap caveats.
- `tests/test_sampling.py`: seven offline test cases, including 3 allocation modes, row-order invariance, partial-decade grouping, hard author cap, too-small frame, bad dates/IDs, and empty-stratum permissions.

## Defaults

- Sampling mode: `partially-balanced`; equal allocation share `0.5`.
- Minimum selected per observed sampling stratum: `1`, subject to available capacity.
- Years: `1798–1929`; `1798–1799` a separate partial stratum by default.
- No author cap; author share warning threshold `0.20`.
- Random seed: `1798`; requested sample size: `5,000`.

## New outputs

Original `sample_<actual_n>.csv`, `eligible_population.csv`, and `sampling_report.csv` plus a sample frame, author-cap exclusions, author/country/form/source/length reports, concentration diagnostics, `sampling_checks.json`, and `sampling_config.json`.

**Important:** Conditional weights after opting into an author cap are not valid for estimating the entire uncapped eligible population. No literary content has been downloaded, dated, or certified by this sampling update.
