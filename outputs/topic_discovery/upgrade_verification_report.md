# BERTopic Pipeline Upgrade: Verification Report

**Timestamp**: 2026-11-24 19:40:08
**Total Execution Time**: 842.01 seconds
**Embedding Model**: `jinaai/jina-embeddings-v3` (1,024D, Task: `text-matching`)

## Summary Metrics Across Upgrade Phases

| Phase | Upgrade Target | Result Achieved |
| :--- | :--- | :--- |
| **Phase 1: Chunking** | Split long poems (> 500 words) into 250-400 word chunks | **14,944** chunks from **9,128** poems (mean 1.64 chunks/poem) |
| **Phase 2: Author Audit** | Pre-training $H_{\text{norm}}(t)$ audit & stratified capping (cap=50) | Capped fit subset: **5,268** chunks (35.3%), held-out projected: **9,676** chunks |
| **Phase 3: Dual-Track** | Track A (clean elisions) + Track B (Stop words removal & POS-lemmatized c-TF-IDF) | **0** contraction leaks (`dont, hes, aint`), **0** archaic stopword leaks (`thou, hath`), and **0** morphological duplicates in top keywords |
| **Phase 4: Clustering** | Centered average linkage & Post-training $H_{\text{norm}}(k)$ | **34** Active Facets grouped into **13** Macro Pillars; **15** facets flagged as author-dominant |
| **Phase 5: Grounding** | Canonical `taxonomy_master.json` single source of truth | Exported **data/topics/taxonomy_master.json** with 100% referential integrity |
| **Phase 6: Diachronic** | Temporal smoothing & author-macro-averaged prevalence | Exported **data/topics/author_balanced_decadal_prevalence.csv** eliminating prolific volume spikes |

## Flagged Author-Dominant Facets ($H_{\text{norm}}(k) < 0.40$ or Share > 50%)

|   facet_id | title                                      | top_author                 |   top_author_share |   h_norm_author |
|-----------:|:-------------------------------------------|:---------------------------|-------------------:|----------------:|
|          0 | Walter Scott (Bride, Husband)              | Walter Scott               |               0.42 |          0.3605 |
|          2 | Walter Scott (Valley, Boughs)              | Walter Scott               |               0.3  |          0.3938 |
|          3 | William Wordsworth (Nations, Banner)       | William Wordsworth         |               0.38 |          0.3592 |
|          4 | Lord Byron (Believe, Creed)                | Lord Byron                 |               0.48 |          0.3681 |
|          6 | Walt Whitman (Soldier, Guns)               | Walt Whitman               |               0.66 |          0.278  |
|          7 | Thomas Moore (Pure, Queen)                 | Thomas Moore               |               0.54 |          0.3505 |
|          8 | Walter Scott (Knight, Castle)              | Walter Scott               |               0.92 |          0.0828 |
|         13 | Lord Byron (Cyclops, Silenus)              | Lord Byron                 |               0.5  |          0.2583 |
|         18 | Lord Byron (Cousin, Letter)                | Lord Byron                 |               0.52 |          0.3654 |
|         21 | Henry Wadsworth Longfellow (Wigwam, Lodge) | Henry Wadsworth Longfellow |               0.98 |          0.0251 |
|         22 | William Morris (Spake, Hearken)            | William Morris             |               0.66 |          0.2584 |
|         25 | Lord Byron (Poet, Critic)                  | Lord Byron                 |               0.74 |          0.2234 |
|         29 | Thomas Babington Macaulay (Raim, Latian)   | Thomas Babington Macaulay  |               0.6  |          0.3462 |
|         30 | Thomas Moore (Divine, Sphere)              | Thomas Moore               |               0.34 |          0.3832 |
|         31 | Edward Lear (Thet, Snuff Box)              | Edward Lear                |               0.94 |          0.0749 |
