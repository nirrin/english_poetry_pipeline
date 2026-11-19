# Session Status — 2026-11-20

## Current Objective

Execute, validate, and document the **Two-Tier Topic Discovery Architecture** across the historical English poetry corpus (`data/corpus/parsed_poems.parquet`, 8,955 poems, 89 authors, 1798–1929) following source headnote cleanup (elimination of editorial paratext), and implement the **Two-Layer Titling Architecture** (Scholarly Humanities Tradition + Cleaned Empirical Keyword Anchors) with stopword and token-stem deduplication.

---

## Completed

1. **Source Paratext Cleanup & Shelley Cluster Dissolution**:
   - Confirmed stripping of bracketed Gutenberg editorial apparatus (`[Composed at... published in...]`) in [data/corpus/parsed_poems.parquet](file:///var/home/nir/workspace/english_poetry_pipeline/data/corpus/parsed_poems.parquet) (commit `46c7a29`).
   - Re-encoded all 8,955 poems with `sentence-transformers/all-MiniLM-L6-v2` on CUDA GPU in 20.58s, updating [data/cache/parsed_poems_embeddings.npy](file:///var/home/nir/workspace/english_poetry_pipeline/data/cache/parsed_poems_embeddings.npy).
   - Verified that the previous editorial artifact cluster (*Shelleyan Posthumous & Textual Fragments*, 179 poems, 52.3% concentration) **completely vanished**. Shelley's 302 poems distributed organically across 10 genuine literary traditions (Chivalric Romance, Nocturne & Cosmos, Elegiac Devotion, Sonnets, Avian Lyric, etc.) with **0 author-captured macro pillars** corpus-wide.

2. **Enhanced Stopword, Discourse & Stem Hygiene**:
   - Implemented `CleanCountVectorizer` in [scripts/30_run_two_tier_discovery.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/30_run_two_tier_discovery.py) to suppress repeated-unigram bigrams (`love love`, `dream dream`, `spring spring`, `remember remember`).
   - Expanded `EDITORIAL_STOPWORDS` with conversational discourse markers and single-poem refrains (`quite`, `just`, `got`, `thing`, `sort`, `much`, `well`, `leo`, `bobs`, `thomas`).
   - Implemented `STEM_SYNONYMS` semantic family deduplication preventing lexical root collisions in titles (e.g. `sing` cannot co-occur with `song`; `roses` cannot co-occur with `rose`).

3. **Two-Layer Titling Architecture**:
   - Enforced dual-layer representation across all data catalogs, crosswalks, decadal trends, and assignments:
     - **Layer 1 (Scholarly Humanities Tradition)**: Curated literary tradition titles (e.g., *Chivalric Romance, Epic Myth & Narrative Saga*).
     - **Layer 2 (Empirical Anchor Keywords)**: Cleaned, deduplicated 3-keyword anchors (e.g., `Think / Marmion / King`).

4. **Calibrated Probability Distributions & Metrics**:
   - Calibrated posterior distributions satisfying Kolmogorov probability axioms ($\sum \Pr = 1$):
     - **Macro Corpus Prior $\Pr(M)$**: Ranges from 0.0540 (Italianate Sonnets) to 0.1812 (Chivalric Romance & Epic Myth).
     - **Detailed Facet Prior $\Pr(F)$**: Ranges from 0.0136 to 0.0361.
     - **Conditional Facet Probability $\Pr(F \mid M)$**: Measures child sub-motif weight within parent macro ($\sum_{k \in M_p} \Pr(F_k \mid M_p) = 1.0$).
     - **Macro Prediction Entropy**: $H(M \mid \mathbf{e}_i)$ in bits (corpus mean: 2.1491 bits).
   - Exported machine-readable metrics to [outputs/topic_discovery/two_tier_metrics.json](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/two_tier_metrics.json).

5. **Tabular Catalogs & Document-Level Deliverables**:
   - [data/topics/two_tier_macro_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_macro_catalog.csv): 12 Macro Pillars with scholarly titles, keywords summary, priors, cohesion, competing distances, and facet member lists.
   - [data/topics/two_tier_detailed_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_detailed_catalog.csv): 45 Detailed Facets mapped to parent pillars with conditional probabilities and keyword profiles.
   - [data/topics/two_tier_hierarchy_crosswalk.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_hierarchy_crosswalk.csv): Relational table mapping every facet to its parent macro pillar.
   - [data/topics/two_tier_assignments_all.parquet](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_assignments_all.parquet) & [data/topics/two_tier_assignments_all.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_assignments_all.csv): Document-level assignments with primary/secondary macro titles, keywords, scores, probabilities, conditional probabilities, and entropy.
   - [data/topics/two_tier_decadal_trends.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_decadal_trends.csv): Historical prevalence and relative enrichment lift across all 14 decades (1790s–1920s).

6. **Interactive Vector Network Visualization**:
   - Re-rendered [outputs/topic_discovery/poetry_two_tier_topic_hierarchy.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_two_tier_topic_hierarchy.svg) and [data/topics/poetry_two_tier_topic_hierarchy.svg](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/poetry_two_tier_topic_hierarchy.svg) using [scripts/31_generate_topic_hierarchy_svg.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/31_generate_topic_hierarchy_svg.py).
   - Validated 100% compliant XML with:
     - Strict area proportionality ($\text{Area} = \pi r^2 \propto \Pr(\theta)$).
     - Dual-layer node labels displaying scholarly tradition, poem count, percentage, and empirical keyword anchors `[Anchor]`.
     - Curved inter-macro semantic bridges ($s \ge 0.865$).

7. **Temporal Dynamics Visualizations & Dashboards** (Commit `db74fec`):
   - Developed [scripts/32_plot_macros_over_time.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/32_plot_macros_over_time.py) to visualize the historical trajectories of all 12 Macro Pillars across 1798–1929.
   - Generated high-resolution 300 DPI composite figure: [outputs/topic_discovery/macro_trends_over_time.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_trends_over_time.png) featuring:
     - Panel A: 100% Stacked Area Thematic Composition across 14 decades.
     - Panel B: Historical Relative Enrichment Lift ($R_{k, d}$) Heatmap with annotated values ($R > 2.0$ highlighted).
     - Panel C: 12-Panel Small Multiples Grid showing each macro's volume, peak decade, and trajectory.
   - Generated interactive standalone vector SVG dashboard: [outputs/topic_discovery/macro_trends_over_time.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_trends_over_time.svg) (mirrored to [data/topics/macro_trends_over_time.svg](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/macro_trends_over_time.svg)) with responsive dark-mode styling, glowing lines, hover tooltips, and 100% valid XML.

8. **Edward Lear Nonsense Emergence & Non-Author Capture Analysis**:
   - Investigated the emergence of Facet 7 / Macro 11 (*Victorian Nonsense, Social Satire & Comic Persona*).
   - Confirmed that the cluster is anchored in Edward Lear's *A Book of Nonsense* (1846, 113 limericks), characterized by high syntactic uniformity (`"There was an Old Man of..."`), dense vector neighborhood cohesion, and distinct c-TF-IDF keywords (`person`, `young lady`, `conduct`, `beard`, `screamed`).
   - Verified that Macro 11 is **not an author capture**: it exhibits an effective author diversity of $N_{\text{eff}} = 14.54$, drawing comic, satirical, and whimsical persona verse across multiple authors (including Emily Dickinson, A.A. Milne, W.B. Yeats, and Thomas Hardy), with a sharp historical enrichment peak ($6.26\times$ lift) during the 1840s.

9. **Macro Thematic Donut & Pie Chart Dashboards** (Commit `3bf87d2`):
   - Developed [scripts/33_plot_macro_pie_chart.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/33_plot_macro_pie_chart.py) to visualize the relative volume and prior probabilities across the 12 Macro Pillars.
   - Generated high-resolution 300 DPI composite figure: [outputs/topic_discovery/macro_pie_chart.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_pie_chart.png) featuring a publication-grade donut chart with slice explode on M5 (Chivalric Romance, 23.5%) and a comprehensive structured metric breakdown table.
   - Generated interactive standalone vector SVG dashboard: [outputs/topic_discovery/macro_pie_chart.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_pie_chart.svg) (mirrored to [data/topics/macro_pie_chart.svg](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/macro_pie_chart.svg)) with responsive dark-mode styling, hover zoom, rich tooltip metadata, central volume badge, and two-column summary cards.

10. **Documentation & Version Control Synchronized**:
    - Updated [poetry_topic_discovery.md](file:///var/home/nir/workspace/english_poetry_pipeline/poetry_topic_discovery.md) with complete metrics, the new two-layer 12 Macro Pillars catalog, the 45 Granular Facets breakdown, decadal trajectories, Lear nonsense emergence, and pie/donut visualization assets.
    - All codebase artifacts committed and synchronized with remote repository (`origin/main`).

---

## Quantitative Benchmark Summary

| Metric | Tier 2: Detailed Facets | Tier 1: Macro Pillars |
| :--- | :--- | :--- |
| **Topic Count ($K$)** | **45 Detailed Facets** | **12 Macro Thematic Pillars** |
| **Gensim Topic Coherence ($C_v$)** | **0.4585** | **0.4052** |
| **Intra-Pillar Cohesion** | — | **0.8922** |
| **Nearest Competing Distance** | — | **0.1622** |
| **Corpus Coverage** | 94.16% (523 noise outliers / 5.84%) | 100% continuous multi-label mapping |
| **Theme Abstention Rate ($< 0.45$)** | — | **23.33%** (Rigorous non-forcing) |
| **Active Density ($\ge 0.55$)** | — | **0.73 active macro themes / poem** |
| **Mean Primary Probability** | 38.74% | 51.03% |
| **Mean Prediction Entropy** | — | **2.1491 bits** |

---

## Discovered 12 Macro Thematic Pillars (Two-Layer Architecture)

| Macro ID | Scholarly Canonical Title | Empirical Keyword Anchor | Poems | Corpus Prior $\Pr(M)$ | Cohesion | Facets | Primary Canonical Poets |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **0** | Dialect, Oral Ballad & Vernacular Verse | `Jes / Yer / Ain` | 610 | 0.0870 | 0.8930 | 2 | Dunbar, Kipling, Thomas Hood |
| **1** | Seasonal Pastoral, Orchards & Arboreal Lyric | `Spring / Tree / Fruit` | 734 | 0.0799 | 0.8403 | 3 | Dickinson, Teasdale, Frost, Keats |
| **2** | Nocturne, Cosmos & Mountain Sublime | `Stars / Dream / Averted Eye` | 734 | 0.0789 | 0.8582 | 5 | Teasdale, Shelley, Dickinson, Yeats |
| **3** | Maritime, Waterways & Oceanic Voyages | `Sea / River / Ship` | 580 | 0.0749 | 0.8060 | 2 | Teasdale, Whitman (*Sea-Drift*), Coleridge |
| **4** | War, Liberty, Abolition & Pioneer Spirit | `Freedom / Battle / Pioneers` | 501 | 0.0689 | 0.8618 | 2 | Whittier, Whitman, Hemans, Wordsworth |
| **5** | Chivalric Romance, Epic Myth & Narrative Saga | `Think / Marmion / King` | 2,100 | 0.1812 | 0.8950 | 10 | Hemans, Tennyson, Shelley, Morris |
| **6** | Romantic Passion, Roses & Aesthetic Lyricism | `Love / Helen / Roses` | 725 | 0.0738 | 0.8239 | 6 | Teasdale, Millay, Dunbar, Poe |
| **7** | Elegiac Mourning, Faith & Philosophical Devotion | `Christ / Sorrow / Divine` | 758 | 0.0756 | 0.8551 | 7 | Wilcox, Hemans, Dickinson, Rossetti, Johnson |
| **8** | Avian Lyric, Harmonious Music & Song | `Song / Bird / Music` | 568 | 0.0667 | 0.8728 | 5 | Hemans, Shelley (*Skylark*), Whitman |
| **9** | Italianate Sonnets, Poetic Form & Translation | `Sonnet / Poet / Meanings` | 220 | 0.0540 | 1.0000 | 1 | Hemans, Shelley (*Ozymandias*), D.G. Rossetti |
| **10** | Midwestern Realist Epitaphs & Small-Town Memory | `Spoon River / County / Money` | 625 | 0.0752 | 1.0000 | 1 | Masters (*Spoon River*), Dickinson, Whitman |
| **11** | Victorian Nonsense, Social Satire & Comic Persona | `Person / Young Lady / Conduct` | 800 | 0.0838 | 1.0000 | 1 | Lear (*Book of Nonsense*), Dickinson, Yeats |

---

## Files Created / Modified

- [SESSION_STATUS.md](file:///var/home/nir/workspace/english_poetry_pipeline/SESSION_STATUS.md) (Updated with full project state, Lear analysis, and pie/donut visualization integration)
- [poetry_topic_discovery.md](file:///var/home/nir/workspace/english_poetry_pipeline/poetry_topic_discovery.md) (Updated with clean metrics, catalogs, Shelley dissolution, and Section 7 visual assets)
- [scripts/30_run_two_tier_discovery.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/30_run_two_tier_discovery.py) (Two-tier workflow with CleanCountVectorizer, stem synonyms, and two-layer titles)
- [scripts/31_generate_topic_hierarchy_svg.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/31_generate_topic_hierarchy_svg.py) (Network visualization renderer with dual-layer titles and keyword anchors)
- [outputs/topic_discovery/poetry_two_tier_topic_hierarchy.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_two_tier_topic_hierarchy.svg) (Primary SVG network visualization)
- [data/topics/poetry_two_tier_topic_hierarchy.svg](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/poetry_two_tier_topic_hierarchy.svg) (Catalog mirrored copy of SVG network)
- [outputs/topic_discovery/two_tier_metrics.json](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/two_tier_metrics.json) (Machine-readable quantitative metrics)
- [models/poetry_two_tier_safetensors/](file:///var/home/nir/workspace/english_poetry_pipeline/models/poetry_two_tier_safetensors/) (Serialized safetensors model)
- [data/topics/two_tier_macro_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_macro_catalog.csv) (12 Macro Pillars catalog with two-layer titles)
- [data/topics/two_tier_detailed_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_detailed_catalog.csv) (45 Detailed Facets catalog with cleaned labels)
- [data/topics/two_tier_hierarchy_crosswalk.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_hierarchy_crosswalk.csv) (Facet-to-macro crosswalk)
- [data/topics/two_tier_assignments_all.parquet](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_assignments_all.parquet) & [data/topics/two_tier_assignments_all.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_assignments_all.csv) (Document assignments with scholarly titles and keywords)
- [data/topics/two_tier_decadal_trends.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_decadal_trends.csv) (Decadal trends and historical lift across 1790s–1920s)
- [scripts/32_plot_macros_over_time.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/32_plot_macros_over_time.py) (Temporal trajectory renderer for PNG and SVG)
- [outputs/topic_discovery/macro_trends_over_time.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_trends_over_time.png) (Publication-grade 300 DPI composite temporal figure)
- [outputs/topic_discovery/macro_trends_over_time.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_trends_over_time.svg) & [data/topics/macro_trends_over_time.svg](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/macro_trends_over_time.svg) (Interactive standalone SVG temporal dashboard)
- [scripts/33_plot_macro_pie_chart.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/33_plot_macro_pie_chart.py) (Macro pie and donut chart generator for PNG and SVG)
- [outputs/topic_discovery/macro_pie_chart.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_pie_chart.png) (Publication-grade 300 DPI donut chart figure)
- [outputs/topic_discovery/macro_pie_chart.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_pie_chart.svg) & [data/topics/macro_pie_chart.svg](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/macro_pie_chart.svg) (Interactive standalone SVG donut dashboard)

---

## Next Steps / Active Roadmap

1. **Macro Wording Review & Customization**:
   - Refine any Layer 1 titles or Layer 2 keyword anchors that need tailored adjustment based on scholarly preference.
2. **Author-Level Thematic Profiling**:
   - Generate cross-tabulations / radargrams of individual poets' thematic signatures (e.g., comparing Wordsworth, Dickinson, and Tennyson across macro probabilities).
3. **Downstream Sub-Genre Modeling**:
   - Explore fine-grained sub-topic induction within heavy narrative pillars (such as Arthurian vs. Classical myth sub-genres in Macro 5).
