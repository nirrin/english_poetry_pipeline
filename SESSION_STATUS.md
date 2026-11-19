# Session Status — 2026-11-19

## Current Objective

Execute, validate, and document the from-scratch rebuild of the **Two-Tier Topic Discovery Architecture** across the historical English poetry corpus (`data/corpus/parsed_poems.parquet`, 8,955 poems, 89 authors, 1798–1929) following source headnote cleanup (elimination of editorial paratext), and establish a concrete plan to refine Macro Pillar wordings and scholarly titling.

---

## Completed

1. **Source Paratext Cleanup & Shelley Cluster Dissolution**:
   - Confirmed stripping of bracketed Gutenberg editorial apparatus (`[Composed at... published in...]`) in [data/corpus/parsed_poems.parquet](file:///var/home/nir/workspace/english_poetry_pipeline/data/corpus/parsed_poems.parquet) (commit `46c7a29`).
   - Re-encoded all 8,955 poems with `sentence-transformers/all-MiniLM-L6-v2` on CUDA GPU in 20.58s, updating [data/cache/parsed_poems_embeddings.npy](file:///var/home/nir/workspace/english_poetry_pipeline/data/cache/parsed_poems_embeddings.npy).
   - Verified that the previous editorial artifact cluster (*Shelleyan Posthumous & Textual Fragments*, 179 poems, 52.3% concentration) **completely vanished**. Shelley's 302 poems distributed organically across 10 genuine literary traditions (Chivalric Romance, Nocturne & Cosmos, Elegiac Devotion, Sonnets, Avian Lyric, etc.) with **0 author-captured macro pillars** corpus-wide.

2. **From-Scratch Two-Tier Thematic Execution**:
   - Executed [scripts/30_run_two_tier_discovery.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/30_run_two_tier_discovery.py):
     - **Tier 2 (Granular Facets)**: Discovered **45 Detailed Facets** ($C_v = 0.4623$), reducing HDBSCAN noise outliers from 60.2% down to 5.84% (523 poems).
     - **Tier 1 (Macro Pillars)**: Agglomerated into **12 Macro Thematic Pillars** ($C_v = 0.4050$, mean cohesion = 0.8922, nearest competing distance = 0.1622).
   - Serialized the model in `safetensors` format at [models/poetry_two_tier_safetensors/](file:///var/home/nir/workspace/english_poetry_pipeline/models/poetry_two_tier_safetensors/).

3. **Calibrated Probability Distributions & Metrics**:
   - Calibrated posterior distributions satisfying Kolmogorov probability axioms ($\sum \Pr = 1$):
     - **Macro Corpus Prior $\Pr(M)$**: Ranges from 0.0540 (Italianate Sonnets) to 0.1812 (Chivalric Romance & Epic Myth).
     - **Detailed Facet Prior $\Pr(F)$**: Ranges from 0.0136 to 0.0361.
     - **Conditional Facet Probability $\Pr(F \mid M)$**: Measures child sub-motif weight within parent macro ($\sum_{k \in M_p} \Pr(F_k \mid M_p) = 1.0$).
     - **Macro Prediction Entropy**: $H(M \mid \mathbf{e}_i)$ in bits (corpus mean: 2.1491 bits).
   - Exported machine-readable metrics to [outputs/topic_discovery/two_tier_metrics.json](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/two_tier_metrics.json).

4. **Tabular Catalogs & Document-Level Deliverables**:
   - [data/topics/two_tier_macro_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_macro_catalog.csv): 12 Macro Pillars with priors, mean primary confidence, cohesion, competing distances, and facet member lists.
   - [data/topics/two_tier_detailed_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_detailed_catalog.csv): 45 Detailed Facets mapped to parent pillars with conditional probabilities and keyword profiles.
   - [data/topics/two_tier_hierarchy_crosswalk.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_hierarchy_crosswalk.csv): Relational table mapping every facet to its parent macro pillar.
   - [data/topics/two_tier_assignments_all.parquet](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_assignments_all.parquet) & [data/topics/two_tier_assignments_all.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_assignments_all.csv): Document-level assignments with primary/secondary macro and facet scores, probabilities, conditional probabilities, and entropy.
   - [data/topics/two_tier_decadal_trends.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_decadal_trends.csv): Historical prevalence and relative enrichment lift across all 14 decades (1790s–1920s).

5. **Interactive Vector Network Visualization**:
   - Developed [scripts/31_generate_topic_hierarchy_svg.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/31_generate_topic_hierarchy_svg.py).
   - Generated high-resolution, 100% valid XML SVG network visualizations:
     - [outputs/topic_discovery/poetry_two_tier_topic_hierarchy.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_two_tier_topic_hierarchy.svg)
     - [data/topics/poetry_two_tier_topic_hierarchy.svg](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/poetry_two_tier_topic_hierarchy.svg)
   - Features:
     - **Strict Area Proportionality**: Node area is mathematically proportional to corpus prior probability $\Pr(\text{Topic})$ ($\text{Area} = \pi r^2 = C \cdot \Pr$).
     - **Hierarchical Links**: Stroke width and opacity scale with conditional probability $\Pr(F \mid M)$.
     - **Inter-Macro Bridges**: Dashed curved arcs show continuous cosine affinity ($s \ge 0.865$) between related traditions.
     - **Interactive Tooltips & Legends**: Full keyword metadata, probability scale circles, relationship legend, and color-coded thematic families.

6. **Comprehensive Documentation Synchronized**:
   - Updated [poetry_topic_discovery.md](file:///var/home/nir/workspace/english_poetry_pipeline/poetry_topic_discovery.md) with complete metrics, the new 12 Macro Pillars catalog, the 45 Granular Facets breakdown, decadal trajectories, and Shelley reflection audits.

---

## Quantitative Benchmark Summary

| Metric | Tier 2: Detailed Facets | Tier 1: Macro Pillars |
| :--- | :--- | :--- |
| **Topic Count ($K$)** | **45 Detailed Facets** | **12 Macro Thematic Pillars** |
| **Gensim Topic Coherence ($C_v$)** | **0.4623** | **0.4050** |
| **Intra-Pillar Cohesion** | — | **0.8922** |
| **Nearest Competing Distance** | — | **0.1622** |
| **Corpus Coverage** | 94.16% (523 noise outliers / 5.84%) | 100% continuous multi-label mapping |
| **Theme Abstention Rate ($< 0.45$)** | — | **23.33%** (Rigorous non-forcing) |
| **Active Density ($\ge 0.55$)** | — | **0.73 active macro themes / poem** |
| **Mean Primary Probability** | 38.74% | 51.03% |
| **Mean Prediction Entropy** | — | **2.1491 bits** |

---

## Discovered 12 Macro Thematic Pillars

| Macro ID | Scholarly Canonical Title | c-TF-IDF Empirical Label | Poems | Corpus Prior $\Pr(M)$ | Cohesion | Facets | Primary Canonical Poets |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **0** | Dialect, Oral Ballad & Soldier Vernacular | `Jes / Yer / Ain` | 610 | 0.0870 | 0.8930 | 2 | Dunbar, Kipling, Thomas Hood |
| **1** | Seasonal Pastoral, Orchards & Arboreal Lyric | `Spring / Tree / Fruit` | 734 | 0.0799 | 0.8403 | 3 | Dickinson, Teasdale, Frost, Keats |
| **2** | Nocturne, Cosmos, Mountain Sublime & Dreams | `Stars / Dream / Averted Eye` | 734 | 0.0789 | 0.8582 | 5 | Teasdale, Shelley, Dickinson, Yeats |
| **3** | Maritime, Oceanic Voyages & Waterways | `Sea / River / Ship` | 580 | 0.0749 | 0.8060 | 2 | Teasdale, Whitman (*Sea-Drift*), Coleridge |
| **4** | War, Liberty, Abolition & Pioneer Spirit | `Freedom / Battle / Pioneers` | 501 | 0.0689 | 0.8618 | 2 | Whittier, Whitman, Hemans, Wordsworth |
| **5** | Chivalric Romance, Epic Saga & Narrative Myth | `Quite / Marmion / King` | 2,100 | 0.1812 | 0.8950 | 10 | Hemans, Tennyson, Shelley, Morris |
| **6** | Romantic Love, Garden Roses & Aesthetic Lyricism | `Love Love / Helen / Roses` | 725 | 0.0738 | 0.8239 | 6 | Teasdale, Millay, Dunbar, Poe |
| **7** | Elegiac Grief, Sacred Devotion & Mortality | `Sorrow / Divine / Leo` | 758 | 0.0756 | 0.8551 | 7 | Wilcox, Hemans, Dickinson, Rossetti, Johnson |
| **8** | Avian Lyric, Harmonious Music & Song | `Song / Bird / Sing` | 568 | 0.0667 | 0.8728 | 5 | Hemans, Shelley (*Skylark*), Whitman |
| **9** | Italianate Sonnets, Poetic Form & Translation | `Sonnet / Poet / Meanings` | 220 | 0.0540 | 1.0000 | 1 | Hemans, Shelley (*Ozymandias*), D.G. Rossetti |
| **10** | Midwestern Realist Epitaphs & Small-Town Memory | `Spoon River / Thomas / County` | 625 | 0.0752 | 1.0000 | 1 | Masters (*Spoon River*), Dickinson, Whitman |
| **11** | Victorian Nonsense, Social Satire & Comic Persona | `Person / Young Lady / Conduct` | 800 | 0.0838 | 1.0000 | 1 | Lear (*Book of Nonsense*), Dickinson, Yeats |

---

## Macro Pillar Wordings Improvement Plan

The user noted that some macro titles generated by raw c-TF-IDF keyword concatenation (`macro_title = " / ".join(top_words[:3])`) are awkward or unappealing:
- `Quite / Marmion / King`: Contains colloquial adverbial stopword `quite` and single-hero proper noun `marmion`.
- `Love Love / Helen / Roses`: Contains duplicated bigram token `love love`.
- `Sorrow / Divine / Leo`: Contains idiosyncratic proper noun `leo` (driven by Lionel Johnson's repetitious refrain in *To Leo XIII*).
- `Song / Bird / Sing`: Contains duplicated root stems (`song` / `sing`).
- `Jes / Yer / Ain`: Dialect phonetic contractions without literary context.

### Proposed Improvement Architecture:
1. **Two-Layer Title Persistence in Datasets**:
   - `macro_title` (Curated Scholarly Title, e.g. *Chivalric Romance, Epic Saga & Narrative Myth*).
   - `macro_keywords_summary` (Cleaned 3-keyword anchor, e.g. `Arthur / Chivalry / Sword`).
   - Store both explicitly in [data/topics/two_tier_macro_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_macro_catalog.csv) and [data/topics/two_tier_assignments_all.parquet](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_assignments_all.parquet).
2. **Enhanced Stopword & Token Cleaning**:
   - Filter colloquial discourse markers (`quite`, `just`, `got`, `thing`, `sort`).
   - Filter hyper-specific historical proper names from macro-level labels (`leo`, `marmion`, `celia`, `katie`, `thomas`) while keeping them in constituent facet descriptors.
   - Enforce lemmatized stem deduplication (`sing` and `song` cannot co-occur in the same title; bigrams matching unigrams like `love love` are pruned).
3. **Automated Dual-Layer Induction**:
   - Integrate the scholarly naming dictionary into [scripts/30_run_two_tier_discovery.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/30_run_two_tier_discovery.py) and [src/synthesis.py](file:///var/home/nir/workspace/english_poetry_pipeline/src/synthesis.py) so downstream users and visualizers consume both the literary humanities title and the underlying empirical keywords seamlessly.

---

## Files Created / Modified

- `SESSION_STATUS.md` (Updated with complete state of two-tier rebuild and wording plan)
- `poetry_topic_discovery.md` (Updated with clean metrics, catalogs, and Shelley dissolution analysis)
- `scripts/30_run_two_tier_discovery.py` (Two-tier workflow with stopword expansion)
- `scripts/31_generate_topic_hierarchy_svg.py` (Network visualization renderer with updated coordinates)
- `outputs/topic_discovery/poetry_two_tier_topic_hierarchy.svg` (Primary SVG visualization)
- `data/topics/poetry_two_tier_topic_hierarchy.svg` (Catalog mirrored copy of SVG)
- `outputs/topic_discovery/two_tier_metrics.json` (Machine-readable quantitative metrics)
- `models/poetry_two_tier_safetensors/` (Serialized safetensors model)
- `data/topics/two_tier_macro_catalog.csv` (12 Macro Pillars catalog)
- `data/topics/two_tier_detailed_catalog.csv` (45 Detailed Facets catalog)
- `data/topics/two_tier_hierarchy_crosswalk.csv` (Facet-to-macro crosswalk)
- `data/topics/two_tier_assignments_all.parquet` & `.csv` (Document assignments)
- `data/topics/two_tier_decadal_trends.csv` (Decadal trajectories and lift)
- `data/cache/parsed_poems_embeddings.npy` (Precomputed dense embeddings)
