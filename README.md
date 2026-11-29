# English Poetry Pipeline

Source-audited corpus construction and exploratory two-tier topic discovery for English poetry, 1798–1929.

The v0.6 changes address Review 13: complete source-backed boundaries for *Dover Beach* and *The Fish*, exclusion of confirmed contents/editorial regions, explicit completeness and reconstruction gates, provisional literary-theme admission, and immutable research identities. Earlier quantitative results are preserved as historical artifacts; they are not independently validated literary findings.

The initial Review 13 audit of the 8,566-record analysis-ready B file failed the new release gate: the audit identifies 11 observations overlapping known non-poem regions and two truncated poems. The remaining 8,553 lack versioned reconstruction metadata. Missing metadata does not establish that those poems are invalid, but they cannot yet be certified by the stricter workflow.

[Review 49](docs/POEM_VERIFICATION_REVIEW49.md) integrates accepted source reviews for Brontë’s selection anthology, Amy Lowell’s *Sword Blades and Poppy Seed*, and corrected PG651 boundaries; it validates 8,765 source texts, checks 4,827 boundaries, and leaves 1,306 cases. Two reviewers continue step 1. The corpus remains provisional and is not analysis-ready. The [Review 21](docs/POEM_VERIFICATION_REVIEW21.md) explicit-only source transform prevents generic note-cleaning patterns from truncating resumed verse.

The source audit can process six books concurrently with `--workers 6`; see [parallel audit usage](docs/PARALLEL_SOURCE_AUDIT.md).

## Install

Python 3.10+ is supported; the tested environment is Python 3.12 on Linux. Install only the workflows you need:

```bash
uv venv
uv pip install -c constraints-tested.txt -e '.[discovery,hybrid,plot,dev]'
```

`constraints-tested.txt` records tested direct dependency versions for Python 3.12, rather than a complete portable lock. For other supported Python versions, omit these environment-specific constraints. Each model run also records package versions and the resolved embedding-model revision. Model weights must already be cached for offline integration tests. Local Ollama labeling is optional and generated labels remain proposals.

## Audit the existing corpus first

```bash
poetry-pipeline audit \
  --input data/dedup/v2/analysis_ready_B.csv \
  --bodies data/prepared/bodies \
  --out data/runs/my-source-audit
```

The output directory must be new. The audit freezes prepared and available raw source bytes, input CSV, source hashes, exact line/character spans, completeness results, a review queue, and artifact checksums. `INSUFFICIENT_DATA` is a missing-evidence result, not a pass.

## Prepare and review extraction proposals

For new sources, use the explicit downloader/preparer commands in [README_START_HERE.md](README_START_HERE.md). Existing local sources need no download. Preserve raw and prepared sources after review.

```bash
python scripts/02c_parse_and_segment.py --outdir data/runs/my-draft-spans
```

This writes **unverified** proposals, never the reviewed span file. The two corrected work boundaries and excluded source regions are bound to the exact edition hashes in [review13_sources.json](manifests/integrity/review13_sources.json). A changed edition must be checked again.

Review complete source works and their next headings. For independently reviewed spans, record `verification_method=independent_source_review`, `reviewer`, `boundary_evidence`, `prepared_sha256`, `boundary_verified`, and `is_complete`; date verification is separate. Run the extractor only with that reviewed file:

```bash
python scripts/03_extract.py --bodies data/prepared/bodies \
  --spans PATH_TO_REVIEWED_SPANS.csv --out data/runs/my-extraction/occurrences.csv
python scripts/05_canonicalize.py --poems data/runs/my-extraction/occurrences.csv \
  --corpus-a manifests/corpus_A_canonical_100.csv --outdir data/runs/my-dedup
python scripts/06_sample.py --ready data/runs/my-dedup/analysis_ready_B.csv \
  --outdir data/runs/my-sample --n 5000 --seed 1798
```

Canonicalization still requires adjudication of near-duplicate candidates and date conflicts. Its default does exact deduplication; see the detailed guide for candidate generation and decision files. Unknown publication dates remain unknown; conflicting dates are preserved for review.

## Migrate legacy provenance without inventing review

```bash
poetry-pipeline migrate-provenance --input data/dedup/v2/analysis_ready_B.csv \
  --bodies data/prepared/bodies --out data/runs/my-provenance-migration
```

This reconstructs existing texts, repairs known edition-bound truncations, excludes typed non-poem regions, and resets inherited verification flags. Review the output before extracting, deduplicating, sampling, or modeling again.

## Fit an isolated exploratory run

```bash
poetry-pipeline discover --input data/runs/my-sample/sample_5000.csv \
  --out data/runs/my-discovery
```

The strict source/completeness gate runs before models load. If fewer than three observations pass, it writes the audit and stops. The current legacy sample will stop here until its evidence is reviewed and migrated. Small cohorts may also produce no density clusters; this is not a successful taxonomy.

Optional `--config CONFIG.json` accepts `PipelineConfig` fields; `--use-llm` enables local labeling. `require_source_provenance=false` exists for explicitly synthetic tests and makes a run ineligible for literary admission. `--proposition-dossiers DOSSIERS.json` supplies independently reviewed dossiers keyed by exact candidate pillar identity; evaluation poems must not overlap discovery/labeling observations.

Each run writes a frozen taxonomy, fitted arrays, thresholds, input snapshot, labeling request/response records, model revision, package/configuration metadata, distinct corpus/embedding/clustering/labeling/scoring identities, and artifact hashes. Taxonomy identity changes with membership, definitions, labels, or admission. Directories are never cleaned or overwritten by the supported runner.

## Validate numerical generalization and literary propositions

```bash
poetry-pipeline validate --input PATH_TO_SOURCE_VERIFIED_CORPUS.csv \
  --out data/runs/my-independent-experiment
poetry-pipeline evaluate-evidence --input PATH_TO_REVIEWED_DOSSIER.json \
  --bodies data/prepared/bodies --out data/runs/my-evidence-result.json
```

The controlled experiment separates training, calibration, and evaluation by author, refits across seeds and author subsamples, and reuses frozen training transformations for held-out scoring. It does not substitute for independent literary interpretation.

[The evidence guide](docs/EVIDENCE_REVIEW.md) describes proposition judgments, exact source-grounded offsets, motif-matched controls, protocol freezing, and metrics. Start with [the Sea-Faring review template](templates/sea_faring_evidence_review.json). Thresholds and minimum counts must be chosen on calibration data before held-out evaluation; the template deliberately supplies no invented acceptance criteria or judgments.

Without that evidence, proposed literary themes—including *Sea-Faring Reverie*—remain provisional. Historical exports separate admitted themes, provisional themes, and exploratory motifs/forms/styles. Coverage of all patterns must not be described as coverage of admitted literary themes.

Frozen runs can be compared with `poetry-pipeline compare --left RUN_A --right RUN_B --out NEW_COMPARISON.json`. This produces a descriptive crosswalk, not a controlled seed-stability claim.

## Checks

```bash
# Fast offline suite: no local corpus or model weights needed.
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python -m pytest -m 'not corpus and not integration' -q
python tests/run_smoke.py

# Local source regressions and cached-model integration checks.
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python -m pytest -q
```

Tests write into temporary directories. CI installs declared extras and runs the fast offline suite and synthetic smoke workflow. The `corpus` checks require frozen local Gutenberg sources; `integration` checks require cached model weights.

## Project map

- `src/corpus/`: source regions, reconstruction, completeness audits, and provenance hierarchy.
- `src/discovery.py`, `src/embedding.py`, `src/hierarchy.py`: token-bounded embeddings, facets, and macro pillars.
- `src/relational_evidence.py`, `src/thematic_validation.py`: independently evidenced thematic admission.
- `src/automatic_validation.py`, `src/experiments.py`: honest diagnostic states and controlled experiments.
- `src/run_registry.py`, `src/historical.py`: content identities, explicit estimands, and author-composition sensitivity.
- `scripts/`: corpus construction and compatibility entry points.

The generic `src` namespace remains a compatibility boundary while the scientific release gates are resolved. Heavy imports are lazy at its public entry point. A package migration is deferred until reviewed numerical behavior can serve as a migration baseline.

[Implementation plan](docs/IMPROVEMENT_PLAN.md) · [Implementation status](docs/IMPLEMENTATION_STATUS.md) · [Review 67 source-integrity progress](docs/POEM_VERIFICATION_REVIEW67.md) · [Historical BERTopic results](docs/legacy_bertopic_workflow.md)

## Automated H2 motif robustness gate

The human-audit H2 release is invalid for reliability claims. A separate local-LLM workflow prepares an author-capped, decade-covered calibration and confirmatory sample and measures automated repeatability only; it does not establish human agreement or independently certify literary interpretation.

Prepare the frozen packet set without inference:

```bash
.venv/bin/python scripts/run_h2_automated_gate.py --prepare-only
```

Run three alternating prompt/decoding evaluations per poem with a local Ollama model:

```bash
.venv/bin/python scripts/run_h2_automated_gate.py --model llama3:latest --repeats 3
```

The completed remote Ollama run used `qwen2.5:14b` on 45 calibration and 180 confirmatory poems, covering all 13 decades with at most four confirmatory poems per author. The stored aggregate prompt-variant agreement is 65.00%, but a follow-up protocol audit found that 38/180 confirmatory summaries were rerun with changed prompt templates and heterogeneous evidence-context modes; prompt A also used temperature 0.0 while B used 0.2. The 65.00% value is therefore descriptive and not a valid isolated prompt-sensitivity estimate. H2 repeatability is not evaluable from this mixed-protocol run; a fresh confirmatory sample under a frozen, balanced protocol is required. The repair re-evaluated 112 of 114 affected chunks; two remain uncertain with no accepted quote. All 524 nonempty confirmatory mapping quotes now exactly match their assigned source chunks. Reducer citations now use verified chunk IDs resolved deterministically to the stored exact quotes. This is not human reliability. External-criteria motif validation is deferred, and autonomous literary-theme certification remains unestablished. Detailed records are in `artifacts/gate_h2_automated_status.json`, `artifacts/gate_h2_quote_repair_status.json`, and `artifacts/gate_h2_prompt_sensitivity_diagnostic.json`; the review dashboard and reconciled archive carry the same status.
