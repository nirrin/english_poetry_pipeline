# Inventory of Dead, Legacy, Alternative, Review, and Duplicate Code

**Generated:** 2026-11-20  
**Purpose:** Comprehensive registry of unused, superseded, experimental, and redundant files marked for future cleanup/deletion or archiving.

---

## Summary Matrix

| Category | File / Directory Count | Total Size | Action | Risk / Test Impact |
| :--- | :---: | :---: | :--- | :--- |
| **1. Dead / Orphaned Code** | 3 files | ~18 KB | Safe to delete | Requires removing 1 test in `tests/test_extraction_fixtures.py` and export in `src/corpus/__init__.py`. |
| **2. Superseded Legacy Scripts** | 9 files | ~83 KB | Safe to delete or archive | No test dependencies. Historical workflows from v0.1–v0.4. |
| **3. Inactive Alternative Track** | 13 files (`poetry_pipeline/` + scripts) | ~60 KB | Delete or move to `experimental/` | Delete accompanying `tests/test_hybrid_pipeline.py` and update `pyproject.toml`. |
| **4. Point-in-Time Review Scripts** | 7 files | ~27 KB | Archive to `scripts/audit_tooling/` | No direct test dependencies. Codified outputs already exist in JSON rules. |
| **5. Multi-Megabyte Duplicate Data** | 2 files | ~18.8 MB | Delete one copy, keep single source | Update equality assertions in `test_integrity_and_evidence.py` and `test_source_profiles.py`. |
| **Total** | **34 files** | **~19.0 MB** | — | — |

---

## 1. Dead / Orphaned Code

Components that are not part of any production pipeline execution, data preparation, or CLI entry point.

### Files
1. **`src/corpus/provenance.py`** (~9.8 KB)
   - **Description**: Implements the 4-tier provenance hierarchy (`SourceEdition`, `CanonicalWork`, `LiteraryUnit`, `UnitOccurrence`) and `ProvenanceBuilder`.
   - **Reason for Deletion**: Never integrated into the operational pipeline ([scripts/03_extract.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/03_extract.py), [src/pipeline.py](file:///var/home/nir/workspace/english_poetry_pipeline/src/pipeline.py), or [scripts/28_create_poems_parquet.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/28_create_poems_parquet.py)).
   - **Cleanup Notes**: Remove import/export in [src/corpus/\_\_init\_\_.py](file:///var/home/nir/workspace/english_poetry_pipeline/src/corpus/__init__.py#L3-L19) and delete test case `test_regression_fixture_25_provenance_hierarchy_builder` in [tests/test_extraction_fixtures.py](file:///var/home/nir/workspace/english_poetry_pipeline/tests/test_extraction_fixtures.py#L721-L731).
2. **`scripts/hourly_git_sync.sh`** (~824 B)
   - **Description**: Shell script intended for automated hourly git commits and pushes.
   - **Reason for Deletion**: Unreferenced, standalone automation script; not used by CI or any workflow runner.
3. **`manifests/grounded_taxonomy_distilled.json`** (~4.3 KB)
   - **Description**: Generated output artifact from [scripts/14_distill_grounded_taxonomy.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/14_distill_grounded_taxonomy.py).
   - **Reason for Deletion**: Orphaned output; never consumed or imported anywhere in the repository.

---

## 2. Superseded Legacy Scripts & Manifests (Pre-v0.6 Workflow)

Scripts developed during early single-tier topic modeling and draft span preparation (v0.1–v0.4). Fully superseded by the v0.6 Two-Tier pipeline and Parquet corpus architecture.

### Files
1. **`scripts/02b_draft_spans.py`** (~3.1 KB)
   - *Superseded by*: [scripts/02c_parse_and_segment.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/02c_parse_and_segment.py) and [scripts/28_create_poems_parquet.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/28_create_poems_parquet.py).
   - *Reason*: Produces primitive, unverified boundary drafts between raw headings; replaced by line-by-line verse parser with date resolution.
2. **`scripts/07_fit_bertopic.py`** (~12.2 KB)
   - *Superseded by*: [scripts/29_discover_topics_bertopic.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/29_discover_topics_bertopic.py) and [scripts/30_run_two_tier_discovery.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/30_run_two_tier_discovery.py).
   - *Reason*: Legacy flat BERTopic fitting on old CSV sample without two-tier hierarchy or isotropic centering.
3. **`scripts/09_aggregate_topics.py`** (~2.6 KB)
   - *Superseded by*: [src/aggregation.py](file:///var/home/nir/workspace/english_poetry_pipeline/src/aggregation.py) and [scripts/30_run_two_tier_discovery.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/30_run_two_tier_discovery.py).
   - *Reason*: Decadal aggregation logic for legacy flat topics.
4. **`scripts/10_apply_taxonomy.py`** (~7.2 KB)
   - *Superseded by*: Dynamic Two-Tier continuous affinity scoring in [src/scoring.py](file:///var/home/nir/workspace/english_poetry_pipeline/src/scoring.py) and [scripts/30_run_two_tier_discovery.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/30_run_two_tier_discovery.py).
   - *Reason*: Applies static, pre-defined 60-topic taxonomy; bypassed by inductive agglomerative architecture.
5. **`scripts/11_discover_granular_topics.py`** (~15.8 KB)
   - *Superseded by*: Bottom-up granular facet discovery in [scripts/30_run_two_tier_discovery.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/30_run_two_tier_discovery.py).
   - *Reason*: Standalone flat 60-topic discovery script on `sample_5000.csv`.
6. **`scripts/12_plot_topics_over_time.py`** (~8.2 KB)
   - *Superseded by*: [scripts/32_plot_macros_over_time.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/32_plot_macros_over_time.py).
   - *Reason*: Renders matplotlib figures for legacy flat top-10 topics; replaced by 100% stacked area, decadal lift heatmap, and interactive SVG dashboards.
7. **`scripts/13_analyze_topic_overlap.py`** (~3.9 KB)
   - *Superseded by*: Hierarchical agglomeration linkage in [src/hierarchy.py](file:///var/home/nir/workspace/english_poetry_pipeline/src/hierarchy.py) and interactive vector SVG in [scripts/31_generate_topic_hierarchy_svg.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/31_generate_topic_hierarchy_svg.py).
   - *Reason*: Ad-hoc Jaccard similarity matrix for flat topics; 0 references across repo.
8. **`scripts/18_benchmark_two_tier_pipeline.py`** (~1.2 KB)
   - *Superseded by*: Standardized CLI command (`poetry-pipeline discover`) and [scripts/30_run_two_tier_discovery.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/30_run_two_tier_discovery.py).
   - *Reason*: 26-line legacy benchmark wrapper for v0.3.0/v0.4.0 experiments.
9. **`manifests/taxonomy_60.csv`** (~9.1 KB)
   - *Superseded by*: Dynamic machine-readable catalogs ([data/topics/two_tier_macro_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_macro_catalog.csv)).
   - *Reason*: Static legacy catalog only referenced by `scripts/10_apply_taxonomy.py`.

---

## 3. Inactive Alternative Track: Hybrid NLI-LLM Pipeline

An exploratory research branch ("Alternative B: Zero-Shot NLI Classification + LLM Arbitration"). The project selected "Alternative A: Two-Tier Inductive Architecture" for production. This entire package and its runners are inactive.

### Package: `poetry_pipeline/`
1. **`poetry_pipeline/__init__.py`** (~900 B)
2. **`poetry_pipeline/nli.py`** (~5.5 KB) — Multi-label zero-shot NLI classifier (`facebook/bart-large-mnli`).
3. **`poetry_pipeline/gating.py`** (~3.8 KB) — Boundary-proximity and OOD uncertainty gate.
4. **`poetry_pipeline/arbiter.py`** (~6.8 KB) — LLM Arbiter for borderline poem adjudication.
5. **`poetry_pipeline/distillation.py`** (~3.4 KB) — Taxonomy distillation via exemplar documents.
6. **`poetry_pipeline/synthetic.py`** (~8.5 KB) — Adversarial synthetic poetry generator.
7. **`poetry_pipeline/metrics.py`** (~7.0 KB) — Empirical evaluation metrics for NLI routing.
8. **`poetry_pipeline/topics.py`** (~2.2 KB) — Topic registry loader.

### Runner Scripts: `scripts/`
9. **`scripts/14_distill_grounded_taxonomy.py`** (~3.8 KB) — Distills grounded taxonomy from representative poems.
10. **`scripts/15_generate_adversarial_synthetic.py`** (~3.6 KB) — Generates adversarial synthetic unit testing poems.
11. **`scripts/16_benchmark_synthetic_pipeline.py`** (~9.7 KB) — Benchmarks NLI gating on synthetic poems.
12. **`scripts/17_run_hybrid_corpus_pipeline.py`** (~8.6 KB) — Production execution of hybrid NLI pipeline on sample.

### Tests & Config Cleanup
13. **`tests/test_hybrid_pipeline.py`** (~4.2 KB) — Unit tests covering `poetry_pipeline/`.
   - *Cleanup Note*: If deleting `poetry_pipeline/`, delete this test file and remove `"poetry_pipeline*"` from `tool.setuptools.packages.find.include` in [pyproject.toml](file:///var/home/nir/workspace/english_poetry_pipeline/pyproject.toml#L29).

---

## 4. Point-in-Time Manual Review Scripts

Tools authored for specific manual review checkpoints (Reviews 13 through 26) as documented in `docs/POEM_VERIFICATION_REVIEW*.md`. Their outputs have been permanently integrated into `book_profiles.json` and `review13_sources.json`. They are dormant unless a new manual audit cycle is conducted.

### Files
1. **`scripts/19_prepare_evidence_review.py`** (~3.8 KB) — Prepares challenge cases and negative controls (Review 13).
2. **`scripts/20_verify_source_boundaries.py`** (~3.4 KB) — Corroborates poem boundaries against Gutenberg HTML (Review 14).
3. **`scripts/21_prepare_boundary_review.py`** (~572 B) — Prioritizes boundary mismatches for repair review (Review 15).
4. **`scripts/22_prepare_profile_review.py`** (~4.9 KB) — Exports book layout profile proposals (Review 15).
5. **`scripts/23_rebuild_source_candidates.py`** (~791 B) — Rebuilds source candidates applying approved transforms (Review 16).
6. **`scripts/24_rebuild_canonical_candidates.py`** (~6.7 KB) — Rebuilds canonical candidate tables with legacy crosswalk (Review 16).
7. **`scripts/26_prepare_source_review_packets.py`** (~6.9 KB) — Multithreaded packet creator for book reviewers (Reviews 20–26).

*Recommendation*: If not deleted, move to `scripts/audit_tooling/` or `archive/review_tooling/`.

---

## 5. Multi-Megabyte Duplicate Data Files (~18.8 MB Redundancy)

The repository contains identical byte duplicates of two multi-megabyte JSON integrity files in two locations:

| File Name | Location A (Actively Loaded) | Location B (Duplicate Copy) | Size per Copy | Total Wasted Space |
| :--- | :--- | :--- | :---: | :---: |
| **`review13_sources.json`** | [src/corpus/review13_sources.json](file:///var/home/nir/workspace/english_poetry_pipeline/src/corpus/review13_sources.json) | [manifests/integrity/review13_sources.json](file:///var/home/nir/workspace/english_poetry_pipeline/manifests/integrity/review13_sources.json) | 9.68 MB | **9.68 MB** |
| **`book_profiles.json`** | [src/corpus/book_profiles.json](file:///var/home/nir/workspace/english_poetry_pipeline/src/corpus/book_profiles.json) | [manifests/integrity/book_profiles.json](file:///var/home/nir/workspace/english_poetry_pipeline/manifests/integrity/book_profiles.json) | 9.11 MB | **9.11 MB** |

### Why This Redundancy Exists:
- `src/corpus/integrity.py` loads `Path(__file__).with_name('review13_sources.json')`.
- `src/corpus/source_profiles.py` loads `Path(__file__).with_name('book_profiles.json')`.
- `tests/test_integrity_and_evidence.py` and `tests/test_source_profiles.py` contain explicit assertions verifying that the copy in `src/corpus/` equals the copy in `manifests/integrity/`.

### Cleanup Recommendation:
- Choose **one canonical home** (e.g., keep them in `src/corpus/` where the package loader expects them, or in `manifests/integrity/` with updated loader paths).
- Delete the redundant duplicate in `manifests/integrity/` (or replace with relative symlinks).
- Update the equality tests in [tests/test_integrity_and_evidence.py](file:///var/home/nir/workspace/english_poetry_pipeline/tests/test_integrity_and_evidence.py#L270) and [tests/test_source_profiles.py](file:///var/home/nir/workspace/english_poetry_pipeline/tests/test_source_profiles.py#L16).

---

## 6. Complete File Deletion Checklist

When ready to execute cleanup, delete or archive the following paths:

```bash
# Category 1: Dead / Orphaned Code
rm src/corpus/provenance.py
rm scripts/hourly_git_sync.sh
rm manifests/grounded_taxonomy_distilled.json

# Category 2: Superseded Legacy Scripts & Manifests
rm scripts/02b_draft_spans.py
rm scripts/07_fit_bertopic.py
rm scripts/09_aggregate_topics.py
rm scripts/10_apply_taxonomy.py
rm scripts/11_discover_granular_topics.py
rm scripts/12_plot_topics_over_time.py
rm scripts/13_analyze_topic_overlap.py
rm scripts/18_benchmark_two_tier_pipeline.py
rm manifests/taxonomy_60.csv

# Category 3: Inactive Alternative Track (Hybrid NLI-LLM)
rm -rf poetry_pipeline/
rm scripts/14_distill_grounded_taxonomy.py
rm scripts/15_generate_adversarial_synthetic.py
rm scripts/16_benchmark_synthetic_pipeline.py
rm scripts/17_run_hybrid_corpus_pipeline.py
rm tests/test_hybrid_pipeline.py

# Category 4: Point-in-Time Review Helper Scripts
rm scripts/19_prepare_evidence_review.py
rm scripts/20_verify_source_boundaries.py
rm scripts/21_prepare_boundary_review.py
rm scripts/22_prepare_profile_review.py
rm scripts/23_rebuild_source_candidates.py
rm scripts/24_rebuild_canonical_candidates.py
rm scripts/26_prepare_source_review_packets.py

# Category 5: Redundant Duplicate Files (~18.8 MB)
rm manifests/integrity/review13_sources.json
rm manifests/integrity/book_profiles.json
```
