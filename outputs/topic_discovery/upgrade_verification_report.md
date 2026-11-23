# BERTopic Pipeline Upgrade: Verification Report

**Timestamp**: 2026-11-23 20:14:35
**Total Execution Time**: 80.79 seconds
**Embedding Model**: `jinaai/jina-embeddings-v3` (1,024D, Task: `text-matching`)

## Summary Metrics Across Upgrade Phases

| Phase | Upgrade Target | Result Achieved |
| :--- | :--- | :--- |
| **Phase 1: Chunking** | Split long poems (> 500 words) into 250-400 word chunks | **14,801** chunks from **8,955** poems (mean 1.65 chunks/poem) |
| **Phase 2: Author Audit** | Pre-training $H_{\text{norm}}(t)$ audit & stratified capping (cap=50) | Capped fit subset: **5,200** chunks (35.1%), held-out projected: **9,601** chunks |
| **Phase 3: Dual-Track** | Track A (clean elisions) + Track B (POS-lemmatized c-TF-IDF) | **0** contraction leaks (`dont, hes, aint`) and **0** morphological duplicates in top keywords |
| **Phase 4: Clustering** | Centered average linkage & Post-training $H_{\text{norm}}(k)$ | **34** Active Facets grouped into **13** Macro Pillars; **14** facets flagged as author-dominant |
| **Phase 5: Grounding** | Canonical `taxonomy_master.json` single source of truth | Exported **data/topics/taxonomy_master.json** with 100% referential integrity |
| **Phase 6: Diachronic** | Temporal smoothing & author-macro-averaged prevalence | Exported **data/topics/author_balanced_decadal_prevalence.csv** eliminating prolific volume spikes |

## Flagged Author-Dominant Facets ($H_{\text{norm}}(k) < 0.40$ or Share > 50%)

|   facet_id | title                                       | top_author                     |   top_author_share |   h_norm_author |
|-----------:|:--------------------------------------------|:-------------------------------|-------------------:|----------------:|
|          0 | Lord Byron (Pay, Case)                      | Lord Byron                     |               0.66 |          0.2968 |
|          2 | William Wordsworth (Nations, Slave)         | William Wordsworth             |               0.4  |          0.3416 |
|          3 | Walter Scott (Knight, Steed)                | Walter Scott                   |               0.88 |          0.1076 |
|          4 | Walt Whitman (Soldier, Guns)                | Walt Whitman                   |               0.6  |          0.3222 |
|          5 | William Wordsworth (Peak, Solitude)         | William Wordsworth             |               0.36 |          0.3436 |
|          6 | Lord Byron (Cyclops, Silenus)               | Lord Byron                     |               0.48 |          0.2548 |
|          7 | Lord Byron (Ship, Boat)                     | Lord Byron                     |               0.44 |          0.389  |
|          8 | Charlotte, Emily & Anne Brontë (Sin, Woe)   | Charlotte, Emily & Anne Brontë |               0.48 |          0.3818 |
|         13 | William Morris (Spake, Deeds)               | William Morris                 |               0.68 |          0.282  |
|         14 | Edward Lear (Old Man, Master Company)       | Edward Lear                    |               0.88 |          0.1248 |
|         16 | Lord Byron (Law, Mankind)                   | Lord Byron                     |               0.68 |          0.2768 |
|         19 | Thomas Moore (Knight, Queen)                | Thomas Moore                   |               0.36 |          0.3958 |
|         20 | Henry Wadsworth Longfellow (Wigwam, Beaver) | Henry Wadsworth Longfellow     |               1    |          0      |
|         32 | Thomas Babington Macaulay (Shield, Raim)    | Thomas Babington Macaulay      |               0.6  |          0.3525 |
