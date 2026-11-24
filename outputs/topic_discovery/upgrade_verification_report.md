# BERTopic Pipeline Upgrade: Verification Report

**Timestamp**: 2026-11-24 08:22:57
**Total Execution Time**: 243.78 seconds
**Embedding Model**: `jinaai/jina-embeddings-v3` (1,024D, Task: `text-matching`)

## Summary Metrics Across Upgrade Phases

| Phase | Upgrade Target | Result Achieved |
| :--- | :--- | :--- |
| **Phase 1: Chunking** | Split long poems (> 500 words) into 250-400 word chunks | **14,796** chunks from **8,950** poems (mean 1.65 chunks/poem) |
| **Phase 2: Author Audit** | Pre-training $H_{\text{norm}}(t)$ audit & stratified capping (cap=50) | Capped fit subset: **5,200** chunks (35.1%), held-out projected: **9,596** chunks |
| **Phase 3: Dual-Track** | Track A (clean elisions) + Track B (POS-lemmatized c-TF-IDF) | **0** contraction leaks (`dont, hes, aint`) and **0** morphological duplicates in top keywords |
| **Phase 4: Clustering** | Centered average linkage & Post-training $H_{\text{norm}}(k)$ | **28** Active Facets grouped into **13** Macro Pillars; **14** facets flagged as author-dominant |
| **Phase 5: Grounding** | Canonical `taxonomy_master.json` single source of truth | Exported **data/topics/taxonomy_master.json** with 100% referential integrity |
| **Phase 6: Diachronic** | Temporal smoothing & author-macro-averaged prevalence | Exported **data/topics/author_balanced_decadal_prevalence.csv** eliminating prolific volume spikes |

## Flagged Author-Dominant Facets ($H_{\text{norm}}(k) < 0.40$ or Share > 50%)

|   facet_id | title                                       | top_author                 |   top_author_share |   h_norm_author |
|-----------:|:--------------------------------------------|:---------------------------|-------------------:|----------------:|
|          1 | Lord Byron (Throne, Tomb)                   | Lord Byron                 |               0.72 |          0.2288 |
|          3 | Walter Scott (Knight, Lance)                | Walter Scott               |               0.8  |          0.1634 |
|          4 | Lord Byron (Poet, Pay)                      | Lord Byron                 |               0.68 |          0.2896 |
|          5 | William Wordsworth (Banner, Flag)           | William Wordsworth         |               0.44 |          0.343  |
|          6 | Walt Whitman (Soldier, Guns)                | Walt Whitman               |               0.62 |          0.2996 |
|          8 | William Wordsworth (Peak, Solitude)         | William Wordsworth         |               0.34 |          0.3823 |
|         12 | Walter Scott (Knight, Queen)                | Walter Scott               |               0.52 |          0.3231 |
|         13 | Thomas Moore (Pure, Bliss)                  | Thomas Moore               |               0.4  |          0.3543 |
|         16 | Lord Byron (Husband, Room)                  | Lord Byron                 |               0.52 |          0.3471 |
|         17 | Lord Byron (Equal, Creed)                   | Lord Byron                 |               0.38 |          0.3942 |
|         20 | William Morris (Spake, Deeds)               | William Morris             |               0.7  |          0.2734 |
|         21 | Edward Lear (Old Man, Master Company)       | Edward Lear                |               0.88 |          0.1248 |
|         23 | Henry Wadsworth Longfellow (Wigwam, Beaver) | Henry Wadsworth Longfellow |               1    |          0      |
|         26 | Thomas Babington Macaulay (Raim, Latian)    | Thomas Babington Macaulay  |               0.62 |          0.307  |
