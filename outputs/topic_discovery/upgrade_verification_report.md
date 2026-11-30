# BERTopic Pipeline Upgrade: Verification Report

**Timestamp**: 2026-11-30 20:08:25
**Total Execution Time**: 726.78 seconds
**Embedding Model**: `jinaai/jina-embeddings-v3` (1,024D, Task: `text-matching`)

## Summary Metrics Across Upgrade Phases

| Phase | Upgrade Target | Result Achieved |
| :--- | :--- | :--- |
| **Phase 1: Chunking** | Split long poems (> 500 words) into 250-400 word chunks | **17,262** chunks from **11,310** poems (mean 1.53 chunks/poem) |
| **Phase 2: Author Audit** | Pre-training $H_{\text{norm}}(t)$ audit & stratified capping (cap=50) | Capped fit subset: **5,654** chunks (32.8%), held-out projected: **11,608** chunks |
| **Phase 3: Dual-Track** | Track A (clean elisions) + Track B (Stop words removal & POS-lemmatized c-TF-IDF) | **0** contraction leaks (`dont, hes, aint`), **0** archaic stopword leaks (`thou, hath`), and **0** morphological duplicates in top keywords |
| **Phase 4: Clustering** | Centered average linkage & Post-training $H_{\text{norm}}(k)$ | **36** Active Facets grouped into **13** Macro Pillars; **12** facets flagged as author-dominant |
| **Phase 5: Grounding** | Canonical `taxonomy_master.json` single source of truth | Exported **data/topics/taxonomy_master.json** with 100% referential integrity |
| **Phase 6: Diachronic** | Temporal smoothing & author-macro-averaged prevalence | Exported **data/topics/author_balanced_decadal_prevalence.csv** eliminating prolific volume spikes |

## Flagged Author-Dominant Facets ($H_{\text{norm}}(k) < 0.40$ or Share > 50%)

|   facet_id | title                                       | top_author                 |   top_author_share |   h_norm_author |
|-----------:|:--------------------------------------------|:---------------------------|-------------------:|----------------:|
|          0 | Walter Scott (Maiden, Husband)              | Walter Scott               |               0.34 |          0.3759 |
|          2 | Walter Scott (Lance, Castle)                | Walter Scott               |               0.88 |          0.1076 |
|          4 | Walt Whitman (Soldier, Guns)                | Walt Whitman               |               0.64 |          0.2566 |
|          5 | Thomas Moore (Cyclops, Silenus)             | Thomas Moore               |               0.46 |          0.2597 |
|         13 | Lord Byron (Daughter, Noble)                | Lord Byron                 |               0.48 |          0.3722 |
|         17 | Henry Wadsworth Longfellow (Ale, Harp)      | Henry Wadsworth Longfellow |               0.4  |          0.3691 |
|         19 | Thomas Moore (Priest, Trumpet)              | Thomas Moore               |               0.74 |          0.2036 |
|         20 | Henry Wadsworth Longfellow (Wigwam, Beaver) | Henry Wadsworth Longfellow |               0.98 |          0.0251 |
|         22 | Lord Byron (Poet, Artist)                   | Lord Byron                 |               0.66 |          0.2572 |
|         23 | William Morris (Spake, Hearken)             | William Morris             |               0.72 |          0.2568 |
|         29 | Lord Byron (Opinion, Double)                | Lord Byron                 |               0.68 |          0.2692 |
|         32 | Thomas Babington Macaulay (Latian, Roman)   | Thomas Babington Macaulay  |               0.62 |          0.3414 |
