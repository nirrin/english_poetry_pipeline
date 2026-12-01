# BERTopic Pipeline Upgrade: Verification Report

**Timestamp**: 2026-12-01 20:17:54
**Total Execution Time**: 823.32 seconds
**Embedding Model**: `jinaai/jina-embeddings-v3` (1,024D, Task: `text-matching`)

## Summary Metrics Across Upgrade Phases

| Phase | Upgrade Target | Result Achieved |
| :--- | :--- | :--- |
| **Phase 1: Chunking** | Split long poems (> 500 words) into 250-400 word chunks | **18,851** chunks from **12,123** poems (mean 1.55 chunks/poem) |
| **Phase 2: Author Audit** | Pre-training $H_{\text{norm}}(t)$ audit & stratified capping (cap=50) | Capped fit subset: **6,024** chunks (32.0%), held-out projected: **12,827** chunks |
| **Phase 3: Dual-Track** | Track A (clean elisions) + Track B (Stop words removal & POS-lemmatized c-TF-IDF) | **0** contraction leaks (`dont, hes, aint`), **0** archaic stopword leaks (`thou, hath`), and **0** morphological duplicates in top keywords |
| **Phase 4: Clustering** | Centered average linkage & Post-training $H_{\text{norm}}(k)$ | **34** Active Facets grouped into **13** Macro Pillars; **11** facets flagged as author-dominant |
| **Phase 5: Grounding** | Canonical `taxonomy_master.json` single source of truth | Exported **data/topics/taxonomy_master.json** with 100% referential integrity |
| **Phase 6: Diachronic** | Temporal smoothing & author-macro-averaged prevalence | Exported **data/topics/author_balanced_decadal_prevalence.csv** eliminating prolific volume spikes |

## Flagged Author-Dominant Facets ($H_{\text{norm}}(k) < 0.40$ or Share > 50%)

|   facet_id | title                                    | top_author                |   top_author_share |   h_norm_author |
|-----------:|:-----------------------------------------|:--------------------------|-------------------:|----------------:|
|          2 | Walter Scott (Letter, Husband)           | Walter Scott              |               0.58 |          0.2903 |
|          7 | William Wordsworth (Nations, Freedom)    | William Wordsworth        |               0.36 |          0.3771 |
|          8 | Lord Byron (Cyclops, Silenus)            | Lord Byron                |               0.56 |          0.2701 |
|          9 | Thomas Moore (Mea, Ringlets)             | Thomas Moore              |               0.44 |          0.3917 |
|         11 | Lord Byron (Pay, Money)                  | Lord Byron                |               0.7  |          0.2731 |
|         13 | Lord Byron (Marriage, Cousin)            | Lord Byron                |               0.58 |          0.3604 |
|         17 | William Morris (Spake, Deeds)            | William Morris            |               0.92 |          0.0996 |
|         22 | Lord Byron (Law, Truth)                  | Lord Byron                |               0.4  |          0.3841 |
|         27 | Walter Scott (Spear, Foe)                | Walter Scott              |               0.56 |          0.3085 |
|         28 | Thomas Babington Macaulay (Raim, Latian) | Thomas Babington Macaulay |               0.62 |          0.2858 |
|         29 | Walter Scott (Steed, Castle)             | Walter Scott              |               0.94 |          0.058  |
