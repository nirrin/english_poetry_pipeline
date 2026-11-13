# Extended poem sampling design (v2)

## Scope and estimands

Input: the verified, deduplicated `analysis_ready_B.csv` produced by `05_canonicalize.py`, with one record per `canonical_poem_id`, a complete `poem_text`, a poet, and a checked poem-level first-publication year between **1798 and 1929** inclusive.

A fixed sample of up to 5,000 poems is useful to **train and evaluate BERTopic**. The **main historical topic trends should preferably be estimated from all eligible unique poems**, using a fixed model to score the full corpus. `06_sample.py` samples; it does not itself fit or apply a topic model to unseen poems.

The target of any inverse-probability weights produced here is the **eligible Corpus B poem frame only**. Corpus B is purposively selected from Gutenberg: these weights do not establish representativeness of all English-language poetry published during 1798–1929. Unknown poem dates, absent/non-digitized works, extraction failures and disputed identities also restrict the sampling frame.

## Main run

```bash
python scripts/06_sample.py \
  --ready data/dedup/v2/analysis_ready_B.csv \
  --outdir data/sample \
  --n 5000 \
  --mode partially-balanced \
  --balance-share 0.5 \
  --min-per-stratum 1 \
  --early-period separate \
  --seed 1798
```

Use `--mode proportional` for the original baseline, and `--mode balanced` for the equal-stratum sensitivity design. The effective equal-allocation fraction is 0 for proportional, 1 for balanced, and `--balance-share` for partially-balanced. In the third mode, strata are allocated by a convex combination of **equal per-stratum allocation** and **proportional allocation to eligible counts**. Integer rounding uses stable capacity-constrained deterministic allocation; every stratum is capped at its number of eligible poems.

With `--min-per-stratum 1` (default), each observed sampling stratum receives at least one poem if the requested sample can support it. For a short 1798–1799 stratum, another design is:

```bash
python scripts/06_sample.py \
  --ready data/dedup/v2/analysis_ready_B.csv \
  --outdir data/sample_merge_early \
  --n 5000 --mode partially-balanced --balance-share 0.5 \
  --early-period merge-1800s --seed 1798
```

This uses **1798–1809 as one sampling stratum**, but retains each poem's actual first-publication year and historical `decade` (1790 or 1800). It does **not** recode years or combine decades for downstream analysis.

The sample is drawn without replacement within strata using a deterministic seed and a canonical-ID ordering. Reordering rows in the source CSV does not affect the selected IDs. If the eligible frame is smaller than 5,000, the output is a census of the available frame and the script warns; it does **not** repeat poems to reach 5,000.

## Mathematical design and weights

Let `N_h` be the number of poems in stratum `h` and `n_h` its selected quota, with `sum_h n_h = min(n, N)`.

For mode-specific mixture fraction `alpha`:

`allocation_share_h = (1 - alpha) * N_h / sum(N_h) + alpha / H`

where `H` is the number of observed strata. After satisfying any minimum-per-stratum requirements, the remaining slots are allocated according to this mixture with finite-capacity water filling. Therefore realized integer quotas may differ slightly from the unconstrained ideal formula.

**Within each stratum**, selection is simple random sampling without replacement (SRSWOR). Without a hard author cap:

- `inclusion_probability = n_h / N_h` for a poem in stratum `h`.
- `sampling_weight = N_h / n_h` when `n_h > 0`.
- All poems from the same stratum have the same probability; probabilities usually differ across strata.
- Every sampled stratum's weights sum to the eligible number of poems in that stratum (a built-in check).

The weights can recover a poem-weighted statistic **for the supplied eligible poem frame**, given the specified sampling design and a suitable estimator. They do not adjust for the source-book selection or omissions/metadata errors. If `n_h=0`, there are no observations for that stratum; do not estimate its mean from the sample. The default minimum avoids this when feasible.

The `sampling_weight_conditional` and `inclusion_probability_conditional` columns describe the selection **conditional on the post-cap frame**, and equal the ordinary weights if no cap is requested.

## Authors: monitor by default, cap only for clearly labeled experiments

The default is **no author cap**. The sampler audits the largest author's share and the Herfindahl index (sum of squared author shares) separately by period for the full eligible population, sampling frame, and selected poems; it warns when a selected period exceeds `--concentration-threshold 0.20`.

For an optional exploratory training sample, one can use:

```bash
python scripts/06_sample.py \
  --ready data/dedup/v2/analysis_ready_B.csv \
  --outdir data/sample_author_capped \
  --n 5000 --mode partially-balanced --balance-share 0.5 \
  --max-poems-per-author 100 --seed 1798
```

**Warning: this cap changes the sampling frame before stratified sampling.** It randomly retains at most 100 poems per author, then draws from that capped frame. In this case, unconditional `inclusion_probability` and `sampling_weight` are deliberately **blank**, rather than pretending that `n_h/N_h` describes selection from the original eligible population. Only **conditional** within-stratum values for the capped frame are shown; do not use them for full-frame historical prevalence. The original population and every capped-out poem remain in separate audit exports.

To study whether prolific authors dominate a decade, report both full-frame **poem-weighted** and **author-balanced** topic means, using all eligible poems if practical. Author balancing answers a different question from equal weighting of poems; simply capping prolific authors does not generate a representative historical population.

## Output files

| Filename | Level | Explanation |
| --- | --- | --- |
| `eligible_population.csv` | all eligible poems | Untouched full eligible source frame with membership and selection flags |
| `sampling_frame.csv` | possible sample candidates | Equals eligible population unless a hard author cap is enabled; includes conditional sampling metadata |
| `author_cap_excluded.csv` | capped-out poems | Records all eligible poems removed only from the optional capped sampling frame |
| `sample_<actual_n>.csv` | sampled poems | Text, metadata, dates, stratum, inclusion probability and weight (if valid) |
| `sampling_report.csv` | sampling stratum | Eligible/frame/sample counts, quotas, author counts, rate, weight, coverage |
| `sampling_author_report.csv` | author | Eligible/frame/selected counts and shares |
| `sampling_country_report.csv` | country | Same coverage diagnostics |
| `sampling_length_report.csv` | word-count band | `<50`, `50–149`, `150–399`, `400+` word bands |
| `sampling_source_report.csv` | Gutenberg ID | Source collection imbalance diagnostics |
| `sampling_form_report.csv` | form/genre | Source-form coverage (when form metadata is available) |
| `author_concentration_by_period.csv` | period × stage | Largest author share and HHI, warning flag |
| `sampling_checks.json` | validation | ID uniqueness, quota conservation, weight reconstruction, warnings |
| `sampling_config.json` | provenance | Seed, flags, realized quotas, input SHA-256, Python/pandas versions |

Example CLI help: `python scripts/06_sample.py --help`.

## Quality gates and interpretation

1. Confirm `05_canonicalize.py` has produced one **verified** eligible poem per canonical work. This script checks data structure, year range, and nonempty text but **cannot re-verify literary attributions or dates**.
2. Inspect `sampling_report.csv` for period coverage, sample size and zero-coverage flags. Do not claim the 1798–1799 partial period represents a ten-year decade.
3. Inspect `sampling_author_report.csv`, `sampling_country_report.csv`, `sampling_source_report.csv`, and the concentration report. A fixed 100/150-source selection can strongly underrepresent historical regions, authors and decades even when the sample stage is correct.
4. Do not call the sample independent from Corpus A. A is a nested source subset of B.
5. Keep sample seed and source SHA-256 with any fitted model and results; historical trends should be reported with the available poem/author counts and uncertainty.
6. The default `09_aggregate_topics.py` computes **descriptive within-decade** means on the supplied sample. Because the sampler gives every poem in the same sampling decade the same weight in the no-cap design, the within-decade poem mean equals the weighted mean when sampling and analysis decade are the same. Combining 1798–1799 with 1800s, pooling periods, or estimating overall themes **requires explicit weight-aware analysis**. Author-balanced sample means can omit poets entirely; preferably calculate author-balanced estimates using the full scored eligible corpus.
7. For historical prevalence, ideally **fit the BERTopic model on the selected training sample and apply that fixed model to the complete deduplicated eligible corpus**; `07_fit_bertopic.py` as currently packaged fits on a sample and does not implement full-population inference. The code should be extended or a separate inference stage added before claiming full-corpus trend coverage.

## Tests

```bash
python tests/run_smoke.py
python -m unittest discover -s tests -p 'test_*.py' -v
```

These tests use **invented texts**, not historical Gutenberg works. They check algorithmic invariants, not representativeness or scholarly poem eligibility.
