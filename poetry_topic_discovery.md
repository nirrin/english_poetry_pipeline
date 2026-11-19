# Two-Tier Poetry Topic Discovery: Hierarchical Macro Pillars and Detailed Facets (1798–1929)

This document provides the complete theoretical plan, technical implementation, quantitative evaluations, and discovered thematic catalogs for two-tier hierarchical topic discovery across **8,955 historical English poems** in `data/corpus/parsed_poems.parquet`. It incorporates the scholarly principles and specifications established in [docs/two_tier_reflective_discovery_specification.md](file:///var/home/nir/workspace/english_poetry_pipeline/docs/two_tier_reflective_discovery_specification.md), [docs/alternative_a_two_tier_taxonomy.md](file:///var/home/nir/workspace/english_poetry_pipeline/docs/alternative_a_two_tier_taxonomy.md), and [bertopic_workflow_for_literary_analysis.md](file:///var/home/nir/workspace/english_poetry_pipeline/bertopic_workflow_for_literary_analysis.md).

---

## 1. Executive Summary & The Two-Tier Paradigm

Standard single-tier topic models suffer from an unavoidable **granularity dilemma** when applied to historical poetry:
- Setting resolution coarse enough to capture macro historical currents (e.g. *Heroic Romance*, *Nature Sublime*, *Elegiac Mourning*) collapses nuanced sub-motifs into monolithic, uninformative clusters.
- Setting resolution fine enough to isolate specific sub-motifs (~40–60 topics) shatters overarching literary movements across centuries into isolated micro-fragments.

To overcome this dilemma, this project implements **Alternative A (Two-Tier Inductive Discovery with Reflective Diagnostics)**:
1. **Tier 2 (Granular / Detailed Facets)**: Data-driven, bottom-up discovery of fine-grained poetic sub-motifs (**45 granular facets**) using high-resolution UMAP and leaf-based HDBSCAN, weighted by BM25 c-TF-IDF with domain-specific poetic stopwords, discourse filtering, and lemmatization stem deduplication.
2. **Tier 1 (Macro Thematic Pillars)**: Purely mathematical hierarchical agglomeration of granular facet centroids using average cosine linkage, yielding **12 macro pillars** with quantified intra-pillar cohesion and inter-pillar competition metrics.
3. **Two-Layer Titling Architecture**: Every macro pillar and granular facet couples a curated humanities tradition title (e.g. *Chivalric Romance, Epic Myth & Narrative Saga*) with an empirical 3-keyword anchor (`Think / Marmion / King`), transparently bridging inductive machine learning with literary scholarship.
4. **Continuous Multi-Label Affinity Scoring**: Replacing single-topic hard assignments with continuous, center-subtracted cosine similarity scores $S(P_i, M_p) \in [0.0, 1.0]$, featuring explicit weak/abstention (0.45) and confident presence (0.55) thresholds.
5. **Diagnostic Statistical Reflection**: Automated auditing of discovered clusters to detect authorial capture (Herfindahl-Hirschman Index $HHI$ and $N_{\text{effective}}$), semantic redundancy ($r > 0.65$), and temporal relative enrichment ($R_{k, d} > 2.5$).
6. **Rigorous Quantitative Evaluation**: Two-tier Gensim $C_v$ topic coherence tracking across both detailed facets ($C_v = 0.4585$) and macro pillars ($C_v = 0.4052$).
7. **Elimination of Editorial Noise**: Following rigorous source cleaning that stripped bracketed Gutenberg editorial apparatus, Shelley's poetry distributed authentically across genuine literary traditions with **0 author-captured macro pillars** corpus-wide.

---

## 2. Quantitative Performance & Key Metrics

The pipeline was executed across all **8,955 poems** from `data/corpus/parsed_poems.parquet` (89 poets, 1798–1920s) via [scripts/30_run_two_tier_discovery.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/30_run_two_tier_discovery.py).

Metrics below are loaded directly from [two_tier_metrics.json](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/two_tier_metrics.json):

| Dimension / Metric | Tier 2: Detailed Facets | Tier 1: Macro Thematic Pillars |
| :--- | :--- | :--- |
| **Active Categories ($K$)** | **45 Granular Facets** | **12 Macro Thematic Pillars** |
| **Clustering Basis** | UMAP + HDBSCAN (`method='leaf'`) | Centroid Average Cosine Linkage Agglomeration |
| **Gensim $C_v$ Topic Coherence** | **0.4585** | **0.4052** |
| **Mean Intra-Pillar Cohesion** | — | **0.8922** (High thematic affinity among sub-motifs) |
| **Mean Nearest Competing Distance** | — | **0.1622** (Distinct separation between macro pillars) |
| **Corpus Thematic Coverage** | 94.16% (523 noise outliers, 5.84%) | 100% continuous affinity mapping across all poems |
| **Theme Abstention Rate ($< 0.45$)** | — | **23.33%** (Rigorous non-forcing of ambiguous poems) |
| **Active Thematic Density ($\\ge 0.55$)** | — | **0.73 active macro themes / poem** |
| **Serialization Architecture** | `safetensors` format | Linked centroid vectors & agglomeration crosswalk |

---

## 3. Two-Tier Discovery Architecture

```mermaid
flowchart TD
    subgraph Input["1. Corpus Ingestion & GPU Dense Embeddings"]
        A["parsed_poems.parquet (8,955 poems)"] --> B["SentenceTransformer (all-MiniLM-L6-v2, CUDA)"]
        B --> C["Cached Embeddings: parsed_poems_embeddings.npy (8,955 x 384)"]
    end

    subgraph Tier2["2. Tier 2: Granular Facet Discovery"]
        C --> D["UMAP (n_neighbors=25, n_components=5, metric='cosine', min_dist=0.0)"]
        D --> E["HDBSCAN Leaf Clustering (min_cluster_size=30, min_samples=2)"]
        E --> F["CleanCountVectorizer + BM25 c-TF-IDF (No duplicate bigrams, Poetic & Discourse Stopwords)"]
        F --> G["Semantic Outlier Reduction (threshold=0.50)"]
        G --> H["45 Detailed Facets (Coherence Cv = 0.4585)"]
    end

    subgraph Tier1["3. Tier 1: Mathematical Hierarchical Agglomeration"]
        H --> I["Normalized Facet Centroids C_k in R^384"]
        I --> J["Pairwise Cosine Distances & Average Linkage Dendrogram"]
        J --> K["12 Macro Thematic Pillars (Coherence Cv = 0.4052, Cohesion = 0.8922)"]
    end

    subgraph ScoringAndAudit["4. Multi-Label Scoring & Reflection Diagnostics"]
        K & H --> L["Center-Subtracted Continuous Thematic Affinity Engine [0.0, 1.0]"]
        L --> M["Dual Thresholding: Abstention (<0.45) vs Active Activation (>=0.55)"]
        M --> N["Reflection Audits: Author HHI, Semantic Redundancy (r>0.65), Decadal Lift"]
    end

    subgraph Deliverables["5. Artifact Generation & Serialization"]
        N --> O["safetensors Model: models/poetry_two_tier_safetensors/"]
        O --> P["Document Parquet / CSV + Macro & Facet Catalogs in data/topics/"]
    end
```

---

## 4. Discovered Two-Tier Thematic Architecture & Probabilities

### 4.1 Tier 1: Macro Thematic Pillars Catalog & Prior Probabilities

The table below summarizes the 12 Macro Thematic Pillars produced by mathematical agglomeration, exported in [two_tier_macro_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_macro_catalog.csv). Each pillar features an empirical corpus prior probability $\Pr(M)$ ($\frac{1}{N} \sum_{i} \Pr(M \mid \mathbf{e}_i)$) and the mean confidence when predicted as primary theme:

| Pillar ID | Scholarly Macro Pillar Title | Empirical Keyword Anchor | Poems | Share | Prior Pr $\Pr(M)$ | Mean Primary Pr | Cohesion | CompDist | Facets | Representative Canonical Poets |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **0** | **Dialect, Oral Ballad & Vernacular Verse** | `Jes / Yer / Ain` | 610 | 6.81% | **0.0870** | **0.6879** | 0.8930 | 0.2426 | 2 | Paul Laurence Dunbar, Rudyard Kipling (*Barrack-Room Ballads*), Thomas Hood |
| **1** | **Seasonal Pastoral, Orchards & Arboreal Lyric** | `Spring / Tree / Fruit` | 734 | 8.2% | **0.0799** | **0.4768** | 0.8403 | 0.1342 | 3 | Emily Dickinson, Sara Teasdale, Robert Frost, John Keats |
| **2** | **Nocturne, Cosmos & Mountain Sublime** | `Stars / Dream / Averted Eye` | 734 | 8.2% | **0.0789** | **0.4187** | 0.8582 | 0.1230 | 5 | Sara Teasdale, Percy Bysshe Shelley, Emily Dickinson, W.B. Yeats |
| **3** | **Maritime, Waterways & Oceanic Voyages** | `Sea / River / Ship` | 580 | 6.48% | **0.0749** | **0.4851** | 0.8060 | 0.1230 | 2 | Sara Teasdale, Walt Whitman (*Sea-Drift*), Emily Dickinson, S.T. Coleridge |
| **4** | **War, Liberty, Abolition & Pioneer Spirit** | `Freedom / Battle / Pioneers` | 501 | 5.59% | **0.0689** | **0.4703** | 0.8618 | 0.1401 | 2 | John Greenleaf Whittier, Walt Whitman, Felicia Hemans, William Wordsworth |
| **5** | **Chivalric Romance, Epic Myth & Narrative Saga** | `Think / Marmion / King` | 2100 | 23.45% | **0.1812** | **0.6536** | 0.8950 | 0.1401 | 10 | Felicia Hemans, Alfred Tennyson (*Idylls*), Percy Bysshe Shelley, William Morris (*Sigurd*) |
| **6** | **Romantic Passion, Roses & Aesthetic Lyricism** | `Love / Helen / Roses` | 725 | 8.1% | **0.0738** | **0.4180** | 0.8239 | 0.1074 | 6 | Sara Teasdale, Edna St. Vincent Millay, Paul Laurence Dunbar, Edgar Allan Poe |
| **7** | **Elegiac Mourning, Faith & Philosophical Devotion** | `Christ / Sorrow / Divine` | 758 | 8.46% | **0.0756** | **0.3916** | 0.8551 | 0.1074 | 7 | Ella Wheeler Wilcox, Felicia Hemans, Emily Dickinson, Christina Rossetti, Lionel Johnson |
| **8** | **Avian Lyric, Harmonious Music & Song** | `Song / Bird / Music` | 568 | 6.34% | **0.0667** | **0.4048** | 0.8728 | 0.1186 | 5 | Felicia Hemans, Percy Bysshe Shelley (*To a Skylark*), Walt Whitman, Paul Laurence Dunbar |
| **9** | **Italianate Sonnets, Poetic Form & Translation** | `Sonnet / Poet / Meanings` | 220 | 2.46% | **0.0540** | **0.4912** | 1.0000 | 0.1718 | 1 | Felicia Hemans, Percy Bysshe Shelley (*Ozymandias*), Alice Meynell, Dante Gabriel Rossetti |
| **10** | **Midwestern Realist Epitaphs & Small-Town Memory** | `Spoon River / County / Money` | 625 | 6.98% | **0.0752** | **0.4619** | 1.0000 | 0.2304 | 1 | Edgar Lee Masters (*Spoon River Anthology*), Emily Dickinson, Walt Whitman |
| **11** | **Victorian Nonsense, Social Satire & Comic Persona** | `Person / Young Lady / Conduct` | 800 | 8.93% | **0.0838** | **0.4714** | 1.0000 | 0.3082 | 1 | Edward Lear (*Book of Nonsense*), Emily Dickinson, W.B. Yeats, Thomas Hood |

---

### 4.2 Detailed Facets Associated with Macro Pillars & Conditional Probabilities

The complete relational mapping between the 12 Macro Pillars and their 45 constituent Detailed Facets is exported in [two_tier_detailed_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_detailed_catalog.csv) and [two_tier_hierarchy_crosswalk.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_hierarchy_crosswalk.csv).

For each facet $F_k$ within parent macro pillar $M_p$, the table details:
- **Corpus Prior Probability $\Pr(F_k)$**: Global baseline prevalence across all 8,955 poems ($\frac{1}{N} \sum_{i} \Pr(F_k \mid \mathbf{e}_i)$).
- **Conditional Probability $\Pr(F_k \mid M_p)$**: The relative weight of this sub-motif within its parent macro pillar ($\sum_{k \in M_p} \Pr(F_k \mid M_p) = 1.0$).
- **Mean Primary Probability**: Average posterior probability $\mathbb{E}[\Pr(F_k \mid \mathbf{e}_i) \mid \text{primary} = k]$.

#### Macro Pillar 0: Dialect, Oral Ballad & Vernacular Verse
*Data Anchor: `Jes / Yer / Ain` | Corpus Prior $\Pr(M)$: **0.0870** | Mean Primary Confidence: **0.6879** | Cohesion: **0.8930***

| Facet ID | Granular Facet Label | Poems | Share | Prior Pr $\Pr(F)$ | Cond Pr $\Pr(F \mid M)$ | Mean Primary Pr | Key Descriptors |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **4** | Jes / Huh / Hit | 145 | 1.62% | 0.0244 | **0.4950** | 0.7030 | jes, huh, hit, ain, dis, wid, kin, den |
| **25** | Yer / Ain / Jest | 69 | 0.77% | 0.0249 | **0.5050** | 0.4723 | yer, ain, jest, spense, goin, soldier, ther, bloomin |

#### Macro Pillar 1: Seasonal Pastoral, Orchards & Arboreal Lyric
*Data Anchor: `Spring / Tree / Fruit` | Corpus Prior $\Pr(M)$: **0.0799** | Mean Primary Confidence: **0.4768** | Cohesion: **0.8403***

| Facet ID | Granular Facet Label | Poems | Share | Prior Pr $\Pr(F)$ | Cond Pr $\Pr(F \mid M)$ | Mean Primary Pr | Key Descriptors |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **2** | Spring / Winter / Autumn | 396 | 4.42% | 0.0266 | **0.4036** | 0.3842 | spring, winter, autumn, summer, april, wind, year, snow |
| **34** | Tree / Garden / Leaves | 109 | 1.22% | 0.0183 | **0.2772** | 0.3879 | tree, trees, garden, leaves, orchard, wood, remember, apple |
| **37** | Fruit / Peach / Bottle | 57 | 0.64% | 0.0210 | **0.3192** | 0.4008 | fruit, peach, bottle, daisies, apple, hesperides, seedling, heigh |

#### Macro Pillar 2: Nocturne, Cosmos & Mountain Sublime
*Data Anchor: `Stars / Dream / Averted Eye` | Corpus Prior $\Pr(M)$: **0.0789** | Mean Primary Confidence: **0.4187** | Cohesion: **0.8582***

| Facet ID | Granular Facet Label | Poems | Share | Prior Pr $\Pr(F)$ | Cond Pr $\Pr(F \mid M)$ | Mean Primary Pr | Key Descriptors |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **5** | Stars / Moon / Night | 252 | 2.81% | 0.0274 | **0.2722** | 0.3737 | stars, moon, night, dawn, star, sun, twilight, morning |
| **20** | Dream / Aedh / Sleep | 145 | 1.62% | 0.0190 | **0.1888** | 0.3877 | dream, dreams, aedh, dreamed, sleep, fades dream, gentle sleep, jock |
| **30** | Averted Eye / Way / Eternity | 167 | 1.86% | 0.0183 | **0.1815** | 0.2595 | averted eye, way, eternity, stars, window, road, house, averted |
| **40** | Mountain / Hills / Valley | 83 | 0.93% | 0.0136 | **0.1349** | 0.3523 | mountain, hills, mountains, valley, mountain stream, trail, eldorado, vale |
| **43** | Bim / Hemlocks / Wonderland | 85 | 0.95% | 0.0224 | **0.2226** | 0.3149 | bim, hemlocks, wonderland, floods, drowsy, peacocks, night coming, sky |

#### Macro Pillar 3: Maritime, Waterways & Oceanic Voyages
*Data Anchor: `Sea / River / Ship` | Corpus Prior $\Pr(M)$: **0.0749** | Mean Primary Confidence: **0.4851** | Cohesion: **0.8060***

| Facet ID | Granular Facet Label | Poems | Share | Prior Pr $\Pr(F)$ | Cond Pr $\Pr(F \mid M)$ | Mean Primary Pr | Key Descriptors |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **3** | Sea / Ship / Sail | 234 | 2.61% | 0.0253 | **0.5523** | 0.4789 | sea, ship, sail, waves, ships, sailor, shore, port |
| **39** | River / Water / Swans | 72 | 0.8% | 0.0205 | **0.4477** | 0.3936 | river, water, swans, rivers, water lilies, lilies, lagoon, yell ham |

#### Macro Pillar 4: War, Liberty, Abolition & Pioneer Spirit
*Data Anchor: `Freedom / Battle / Pioneers` | Corpus Prior $\Pr(M)$: **0.0689** | Mean Primary Confidence: **0.4703** | Cohesion: **0.8618***

| Facet ID | Granular Facet Label | Poems | Share | Prior Pr $\Pr(F)$ | Cond Pr $\Pr(F \mid M)$ | Mean Primary Pr | Key Descriptors |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **10** | Freedom / Pioneers / Slavery | 139 | 1.55% | 0.0184 | **0.4867** | 0.4766 | freedom, pioneers, slavery, slave, hamilton, burr, liberty, union |
| **12** | Battle / England / Soldier | 212 | 2.37% | 0.0194 | **0.5133** | 0.3961 | battle, england, soldier, war, boys home, soldiers, fight, march |

#### Macro Pillar 5: Chivalric Romance, Epic Myth & Narrative Saga
*Data Anchor: `Think / Marmion / King` | Corpus Prior $\Pr(M)$: **0.1812** | Mean Primary Confidence: **0.6536** | Cohesion: **0.8950***

| Facet ID | Granular Facet Label | Poems | Share | Prior Pr $\Pr(F)$ | Cond Pr $\Pr(F \mid M)$ | Mean Primary Pr | Key Descriptors |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **0** | Think / Way / Town | 466 | 5.2% | 0.0361 | **0.1279** | 0.4075 | think, way, town, wish, says, best, want, right |
| **1** | Marmion / Green / Flowers | 395 | 4.41% | 0.0239 | **0.0845** | 0.3614 | marmion, green, flowers, leaves, summer, spring, blue, sun |
| **8** | King / Sigurd / Sword | 319 | 3.56% | 0.0359 | **0.1269** | 0.3943 | king, sigurd, sword, hall, folk, queen, war, arthur |
| **9** | Sea / Ship / Shore | 169 | 1.89% | 0.0189 | **0.0669** | 0.4488 | sea, ship, ships, shore, tide, sail, bay, mast |
| **14** | Beatrice / Rome / Lucretia | 160 | 1.79% | 0.0173 | **0.0611** | 0.3915 | beatrice, rome, lucretia, cyclops, ulysses, attila, silenus, sohrab |
| **22** | Endymion / Forest / Hiawatha | 245 | 2.74% | 0.0282 | **0.0997** | 0.3109 | endymion, forest, hiawatha, indian, tree, land, yellow, wind |
| **26** | God / Panthea / Heaven | 285 | 3.18% | 0.0311 | **0.1101** | 0.3682 | god, panthea, heaven, spirit, faith, death, power, truth |
| **28** | Romney / Leigh / Marian | 323 | 3.61% | 0.0344 | **0.1217** | 0.4167 | romney, leigh, marian, aurora, cousin, spirit, hast, voice |
| **33** | Light / Spirit / Heaven | 323 | 3.61% | 0.0295 | **0.1043** | 0.3224 | light, spirit, heaven, human, beauty, star, mind, death |
| **38** | Katie / Celia / Max | 229 | 2.56% | 0.0274 | **0.0969** | 0.3863 | katie, celia, max, kiss, love, body, hair, kate |

#### Macro Pillar 6: Romantic Passion, Roses & Aesthetic Lyricism
*Data Anchor: `Love / Helen / Roses` | Corpus Prior $\Pr(M)$: **0.0738** | Mean Primary Confidence: **0.4180** | Cohesion: **0.8239***

| Facet ID | Granular Facet Label | Poems | Share | Prior Pr $\Pr(F)$ | Cond Pr $\Pr(F \mid M)$ | Mean Primary Pr | Key Descriptors |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **17** | Love / Kiss / Lips | 193 | 2.16% | 0.0229 | **0.1865** | 0.3650 | love, kiss, love speak, lips, lovers, kisses, lover, lad |
| **19** | Love / Song / Kiss | 235 | 2.62% | 0.0286 | **0.2325** | 0.3926 | love, dreams love, song, loved, kiss, dreams, lover, night |
| **21** | Roses / Petals / Dong | 134 | 1.5% | 0.0220 | **0.1792** | 0.4511 | roses, rose, petals, dong, flower, red roses, ding dong, garden |
| **32** | Helen / Jamie / Grandma | 132 | 1.47% | 0.0175 | **0.1425** | 0.3549 | helen, jamie, grandma, weave sunlight, sunlight hair, aunt, died, ways |
| **36** | Doll / Eulalie / Lady | 137 | 1.53% | 0.0160 | **0.1303** | 0.3014 | doll, eulalie, lady, mamma, chatter, stork, hair, hammer |
| **42** | Pierrot / Lad / Praise | 104 | 1.16% | 0.0159 | **0.1290** | 0.2707 | pierrot, lad, praise, reviewers, fool, lads, helen, indolent |

#### Macro Pillar 7: Elegiac Mourning, Faith & Philosophical Devotion
*Data Anchor: `Christ / Sorrow / Divine` | Corpus Prior $\Pr(M)$: **0.0756** | Mean Primary Confidence: **0.3916** | Cohesion: **0.8551***

| Facet ID | Granular Facet Label | Poems | Share | Prior Pr $\Pr(F)$ | Cond Pr $\Pr(F \mid M)$ | Mean Primary Pr | Key Descriptors |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **11** | Sorrow / Pain / Grief | 273 | 3.05% | 0.0167 | **0.1259** | 0.3029 | sorrow, pain, grief, tears, despair, weep, friends, joys |
| **13** | Divine / Holy / God | 272 | 3.04% | 0.0177 | **0.1339** | 0.3042 | divine, holy, god, heavenly, christ, eros, prayer, spirit |
| **18** | Christ / Hast / Calvary | 189 | 2.11% | 0.0219 | **0.1655** | 0.3385 | christ, hast, calvary, god, sin, lord, father, heir |
| **23** | Immortality / Death / Live | 149 | 1.66% | 0.0222 | **0.1673** | 0.3518 | immortality, death, live, immortal, surely die, dead, eternity, compact |
| **31** | Let Lean / Camerado / Strength | 119 | 1.33% | 0.0235 | **0.1776** | 0.3273 | let lean, camerado, strength, hate, fate, hard let, bouquet, god |
| **35** | Mori / Memento / Past | 66 | 0.74% | 0.0166 | **0.1250** | 0.4021 | mori, memento, past, forget, memory, known memory, remember, forgotten |
| **41** | Dawn / Feel / Flame | 177 | 1.98% | 0.0139 | **0.1048** | 0.2156 | dawn, feel, flame, strange, hour, wonder, memory, thoughts |

#### Macro Pillar 8: Avian Lyric, Harmonious Music & Song
*Data Anchor: `Song / Bird / Music` | Corpus Prior $\Pr(M)$: **0.0667** | Mean Primary Confidence: **0.4048** | Cohesion: **0.8728***

| Facet ID | Granular Facet Label | Poems | Share | Prior Pr $\Pr(F)$ | Cond Pr $\Pr(F \mid M)$ | Mean Primary Pr | Key Descriptors |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **15** | Song / Banner / Pennant | 258 | 2.88% | 0.0141 | **0.1678** | 0.2690 | song, banner, pennant, drums, voice, land, harp, hills |
| **24** | Bird / Lark / Song | 178 | 1.99% | 0.0169 | **0.2002** | 0.2909 | bird, lark, song, dud, nightingale, skylark, sang, singing |
| **27** | Music / Jubilate / Song | 197 | 2.2% | 0.0163 | **0.1937** | 0.2357 | music, jubilate, song, star west, voice, voices, songs, harmonies |
| **29** | Sing Song / Bird / Nest | 78 | 0.87% | 0.0174 | **0.2059** | 0.3864 | sing song, bird, nest, robin, sing, caged, song, crow nest |
| **44** | Sing / Hey / Save Queen | 97 | 1.08% | 0.0196 | **0.2323** | 0.3293 | sing, songs, hey, save queen, god save, song, inure, singing |

#### Macro Pillar 9: Italianate Sonnets, Poetic Form & Translation
*Data Anchor: `Sonnet / Poet / Meanings` | Corpus Prior $\Pr(M)$: **0.0540** | Mean Primary Confidence: **0.4912** | Cohesion: **1.0000***

| Facet ID | Granular Facet Label | Poems | Share | Prior Pr $\Pr(F)$ | Cond Pr $\Pr(F \mid M)$ | Mean Primary Pr | Key Descriptors |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **16** | Sonnet / Poet / Meanings | 83 | 0.93% | 0.0146 | **1.0000** | 0.6550 | sonnet, poet, meanings, que, dante, amor, thoughts, written age |

#### Macro Pillar 10: Midwestern Realist Epitaphs & Small-Town Memory
*Data Anchor: `Spoon River / County / Money` | Corpus Prior $\Pr(M)$: **0.0752** | Mean Primary Confidence: **0.4619** | Cohesion: **1.0000***

| Facet ID | Granular Facet Label | Poems | Share | Prior Pr $\Pr(F)$ | Cond Pr $\Pr(F \mid M)$ | Mean Primary Pr | Key Descriptors |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **6** | Spoon River / County / Money | 153 | 1.71% | 0.0292 | **1.0000** | 0.4706 | spoon river, spoon, river, county, money, judge, court house, peoria |

#### Macro Pillar 11: Victorian Nonsense, Social Satire & Comic Persona
*Data Anchor: `Person / Young Lady / Conduct` | Corpus Prior $\Pr(M)$: **0.0838** | Mean Primary Confidence: **0.4714** | Cohesion: **1.0000***

| Facet ID | Granular Facet Label | Poems | Share | Prior Pr $\Pr(F)$ | Cond Pr $\Pr(F \mid M)$ | Mean Primary Pr | Key Descriptors |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **7** | Person / Young Lady / Conduct | 129 | 1.44% | 0.0350 | **1.0000** | 0.4680 | person, young lady, lady, conduct, tea garden, lady gentleman, nose, purchased |

---

### 4.3 Mathematical Formulation of Probabilities & Information Entropy

1. **Macro Softmax Probability Formulation**:
   For poem $P_i$ with normalized, mean-centered embedding $\tilde{\mathbf{e}}_i$ and macro centroid $\tilde{\mathbf{C}}_p$, the probability distribution is scaled by temperature $\tau_M = 0.10$:
   $$\Pr(M_p \mid \mathbf{e}_i) = \frac{\exp\left(\langle \tilde{\mathbf{e}}_i, \tilde{\mathbf{C}}_p \rangle / \tau_M\right)}{\sum_{q=1}^K \exp\left(\langle \tilde{\mathbf{e}}_i, \tilde{\mathbf{C}}_q \rangle / \tau_M\right)}, \quad \sum_{p=1}^K \Pr(M_p \mid \mathbf{e}_i) = 1.0$$

2. **Granular Facet Softmax Probability**:
   Similarly, for all 45 detailed facets with calibration temperature $\tau_F = 0.08$:
   $$\Pr(F_k \mid \mathbf{e}_i) = \frac{\exp\left(\langle \tilde{\mathbf{e}}_i, \tilde{\mathbf{C}}_k \rangle / \tau_F\right)}{\sum_{l=1}^{45} \exp\left(\langle \tilde{\mathbf{e}}_i, \tilde{\mathbf{C}}_l \rangle / \tau_F\right)}, \quad \sum_{k=1}^{45} \Pr(F_k \mid \mathbf{e}_i) = 1.0$$

3. **Conditional Sub-Facet Probability**:
   The conditional probability that poem $P_i$ expresses sub-facet $F_k$ given its parent macro pillar $M_p$:
   $$\Pr(F_k \mid M_p, \mathbf{e}_i) = \frac{\Pr(F_k \mid \mathbf{e}_i)}{\sum_{l \in \text{Children}(M_p)} \Pr(F_l \mid \mathbf{e}_i)}, \quad \sum_{k \in \text{Children}(M_p)} \Pr(F_k \mid M_p, \mathbf{e}_i) = 1.0$$

4. **Prediction Entropy (Thematic Ambiguity)**:
   $$H(M \mid \mathbf{e}_i) = -\sum_{p=1}^K \Pr(M_p \mid \mathbf{e}_i) \log_2 \Pr(M_p \mid \mathbf{e}_i)$$
   Sharp, mono-thematic poems exhibit $H < 1.50$ bits, while multi-thematic hybrid poems reach $H > 2.20$ bits (corpus mean: **2.1491 bits**).

---

## 5. Decadal Trajectories & Historical Evolution

The decadal distribution from [two_tier_decadal_trends.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_decadal_trends.csv) reveals authentic historical shifts:

```text
Decadal Prevalence Trajectories across Epochs:
====================================================================================================
Pillar Title                                  1820s     1850s     1870s     1890s     1910s   Peak Epoch
----------------------------------------------------------------------------------------------------
Macro 0: Dialect & Vernacular Verse            0.7%      5.3%      9.7%     10.8%     44.6%   1910s (Dialect)
Macro 1: Seasonal Pastoral & Orchards          4.2%      2.3%      4.1%     21.0%     32.8%   1890s & 1910s
Macro 2: Nocturne, Cosmos & Sublime            3.5%      3.5%      4.9%     13.9%     38.2%   1910s
Macro 3: Maritime & Oceanic Voyages            5.2%      8.3%      3.3%     18.5%     32.2%   1850s & 1890s
Macro 4: War, Liberty & Pioneers               8.2%      9.4%      7.0%     12.0%     23.2%   1850s & 1880s
Macro 5: Chivalric Romance & Epic Saga        15.8%      7.2%      9.2%      9.4%     20.1%   1820s (Romanticism)
Macro 6: Romantic Passion & Roses              2.9%      3.5%      8.8%     10.3%     32.0%   1910s
Macro 7: Elegiac Mourning & Devotion           7.3%      6.6%      5.5%     16.1%     26.1%   1880s & 1910s
Macro 8: Avian Lyric & Melodic Song           18.3%      7.0%      8.5%     10.9%     28.5%   1820s (Odes)
Macro 9: Italianate Sonnets & Poetics         17.7%      3.6%     17.7%      8.2%     24.1%   1820s & 1870s
Macro 10: Midwestern Realist (Masters)         0.3%      7.4%      0.8%     18.4%     46.7%   1910s (Surge)
Macro 11: Victorian Nonsense & Society         0.9%      3.5%      0.9%     20.9%     28.1%   1840s (6.3x lift)
====================================================================================================
```

### Key Literary Observations:
1. **High Romanticism Surge (1810s–1820s)**:
   - Macro 5 (*Chivalric Romance, Epic Myth & Narrative Saga*) surges in the 1820s (15.8% of its corpus, lift 2.04; 1810s lift 3.24), capturing the narrative romances of Scott, Byron, Keats, and Shelley.
   - Macro 8 (*Avian Lyric, Harmonious Music & Song*) shows its strongest early peak in the 1820s (18.3%, lift 2.37), corresponding to classic Romantic bird odes (Shelley's *To a Skylark*, Keats' *Ode to a Nightingale*).
   - Macro 9 (*Italianate Sonnets, Poetic Form & Translation*) peaks at 17.7% in the 1820s (lift 2.30) and again in the 1870s (lift 2.75, Pre-Raphaelite sonnet sequences by Rossetti).
2. **Victorian Oceanic & Transcendental Expansion (1840s–1850s)**:
   - Macro 11 (*Victorian Nonsense, Social Satire & Comic Persona*) experiences an unprecedented relative lift of **6.26x** in the 1840s, pinpointing Edward Lear's *A Book of Nonsense* (1846).
   - Macro 3 (*Maritime, Waterways & Oceanic Voyages*) shows elevated lift in the 1850s (lift 1.43, 8.3%), reflecting Whitman's 1855 *Leaves of Grass* (*Sea-Drift*) and Victorian coastal lyrics.
3. **Turn-of-the-Century Realism & WWI (1910s)**:
   - Macro 10 (*Midwestern Realist Epitaphs & Small-Town Memory*) surges to **46.7%**, reflecting Edgar Lee Masters' 1915 publication of *Spoon River Anthology*.
   - Macro 0 (*Dialect, Oral Ballad & Vernacular Verse*) concentrates heavily in the late-Victorian and 1910s eras (44.6%), led by Dunbar and Kipling's *Barrack-Room Ballads*.

---

## 6. Diagnostic Reflection Suite Results

### 6.1 Author Capture Audit ($N_{\text{effective}}$ & Max Author Share)
Audited via [two_tier_metrics.json](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/two_tier_metrics.json):
- **0 Author-Captured Pillars**: No macro pillar exceeded the author capture threshold (Max Share $> 35\%$ and $N_{\text{effective}} < 2.0$).
- **Macro 0 (Dialect & Vernacular)**: Top author Paul Laurence Dunbar (24.59%), $N_{\text{effective}} = 11.70$. Rich cross-poet vernacular tradition spanning Dunbar, Hood, Field, and Kipling.
- **Macro 10 (Spoon River Realism)**: Top author Edgar Lee Masters (29.28%), $N_{\text{effective}} = 8.16$. Multi-author regional realist cluster.
- **Macro 11 (Victorian Nonsense & Society)**: Top author Emily Dickinson (14.50%), Edward Lear (14.12%), $N_{\text{effective}} = 14.54$. Diverse social and whimsical verse.
- **Macro 5 (Chivalric Romance & Epic Saga)**: Top author Felicia Hemans (15.29%), $N_{\text{effective}} = 15.65$. Broad historical tradition spanning Tennyson, Scott, Shelley, and Morris.
- **Organic Distribution of Shelley**: Percy Bysshe Shelley's 302 cleaned poems are distributed across 10 genuine literary traditions without forming an isolated editorial artifact:
  - Macro 5 (*Chivalric Romance, Epic Myth & Narrative Saga*): 87 poems (28.8%) — *Alastor*, *Daemon of the World*, *Prometheus Unbound*
  - Macro 2 (*Nocturne, Cosmos & Mountain Sublime*): 43 poems (14.2%) — *The Triumph of Life*, nocturnal meditations
  - Macro 7 (*Elegiac Mourning, Faith & Philosophical Devotion*): 40 poems (13.2%) — *Adonais*, elegies
  - Macro 9 (*Italianate Sonnets, Poetic Form & Translation*): 25 poems (8.3%) — *Ozymandias*, Dante/Amor sonnets
  - Macro 8 (*Avian Lyric, Harmonious Music & Song*): 19 poems (6.3%) — *To a Skylark*
  - Macro 6 (*Romantic Passion, Roses & Aesthetic Lyricism*): 19 poems (6.3%)
  - Macro 4 (*War, Liberty, Abolition & Pioneer Spirit*): 15 poems (5.0%) — *Mask of Anarchy*
  - Macro 3 (*Maritime, Waterways & Oceanic Voyages*): 15 poems (5.0%)

### 6.2 Semantic Redundancy Audit
- The average cosine distance between distinct macro pillars is **0.1622**, demonstrating well-separated thematic basins.
- Constituent facet cohesion inside pillars averages **0.8922**, confirming that sub-facets grouped under each macro pillar share high mathematical similarity.

---

## 7. Deliverable Artifacts

The Two-Tier discovery pipeline generated the following validated deliverables:

1. **Serialized Two-Tier Model**:
   - Location: [models/poetry_two_tier_safetensors/](file:///var/home/nir/workspace/english_poetry_pipeline/models/poetry_two_tier_safetensors/)
   - Format: `safetensors` format with external SentenceTransformer integration.

2. **Document-Level Assignments (8,955 poems)**:
   - [data/topics/two_tier_assignments_all.parquet](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_assignments_all.parquet) (Complete schema including primary/secondary macro titles, keywords, scores, primary/secondary facet labels, scores, active theme counts, and abstention flags).
   - [data/topics/two_tier_assignments_all.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_assignments_all.csv) (Lightweight tabular format without full text).

3. **Thematic Catalogs & Hierarchy Crosswalk**:
   - [data/topics/two_tier_macro_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_macro_catalog.csv) (12 Macro Pillars with scholarly titles, keywords summary, cohesion scores, competition distances, and facet member lists).
   - [data/topics/two_tier_detailed_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_detailed_catalog.csv) (45 Granular Facets mapped to parent macro pillars).
   - [data/topics/two_tier_hierarchy_crosswalk.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_hierarchy_crosswalk.csv) (Facet-to-macro relational table with parent cohesion metrics).
   - [data/topics/two_tier_decadal_trends.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_decadal_trends.csv) (Decadal percentages and relative enrichment lift across all 14 decades).

4. **Metrics & Reflection Audits**:
   - [outputs/topic_discovery/two_tier_metrics.json](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/two_tier_metrics.json) (Complete machine-readable JSON containing all quantitative evaluations).

5. **Executable Pipeline Scripts**:
   - [scripts/30_run_two_tier_discovery.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/30_run_two_tier_discovery.py) (Production script implementing two-tier workflow, clean vectorization, and calibrated softmax distributions).
   - [scripts/31_generate_topic_hierarchy_svg.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/31_generate_topic_hierarchy_svg.py) (Mathematical vector renderer generating the two-tier hierarchy network visualization).
   - [scripts/32_plot_macros_over_time.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/32_plot_macros_over_time.py) (Temporal dynamics renderer generating publication PNG and interactive SVG dashboards).
   - [scripts/33_plot_macro_pie_chart.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/33_plot_macro_pie_chart.py) (Macro pie and donut chart renderer generating publication PNG and interactive SVG dashboards).

6. **Hierarchical Network Vector Visualization**:
   - [outputs/topic_discovery/poetry_two_tier_topic_hierarchy.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_two_tier_topic_hierarchy.svg) / [data/topics/poetry_two_tier_topic_hierarchy.svg](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/poetry_two_tier_topic_hierarchy.svg) (High-resolution, 2600×1750 interactive SVG mapping 12 macro hubs, 45 satellite facets, hierarchical links, inter-macro semantic bridges, and node circle areas strictly proportional to corpus prior probability $\Pr(\theta)$).

7. **Temporal Dynamics Dashboards & Publication Figures**:
   - [outputs/topic_discovery/macro_trends_over_time.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_trends_over_time.svg) / [data/topics/macro_trends_over_time.svg](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/macro_trends_over_time.svg) (Interactive standalone SVG dashboard mapping decadal composition trajectories and relative historical enrichment lift $R_{k, d}$ across all 14 decades).
   - [outputs/topic_discovery/macro_trends_over_time.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_trends_over_time.png) (300 DPI publication composite figure featuring stacked area composition, lift heatmap, and 12-panel trajectory small multiples).

8. **Corpus Thematic Pie & Donut Dashboards**:
   - [outputs/topic_discovery/macro_pie_chart.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_pie_chart.svg) / [data/topics/macro_pie_chart.svg](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/macro_pie_chart.svg) (Interactive standalone SVG donut dashboard with hover zoom, center stats badge, and detailed cards for all 12 macro pillars).
   - [outputs/topic_discovery/macro_pie_chart.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_pie_chart.png) (300 DPI publication-grade figure with exploded slice for Chivalric Romance and structured metric breakdown table).
