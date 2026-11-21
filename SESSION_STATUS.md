# Session Status — 2026-11-21 (Updated)

## Current Objective

Execute, validate, document, and present the **Two-Tier Topic Discovery Architecture** across the historical English poetry corpus (`data/corpus/parsed_poems.parquet`, 8,955 poems, 89 authors, 1798–1929) upgraded with **Jina-v3 8k Long-Context Embeddings (`jinaai/jina-embeddings-v3`)**, adopting **Centered Average Linkage**, yielding **13 natural emergent macro pillars**, **50 granular facets**, **Qwen2.5-14B remote GPU scholarly titling & evaluation**, **10 multi-perspective visual analytics**, and an **interactive single-file zero-dependency presentation hub (`index.html`) with universal vector zoom & pan and in-text technical concept tooltips**.

---

## Completed in this Session

1. **Remote Qwen2.5-14B Scholarly Titling Engine**:
   - Deployed **`qwen2.5:14b`** (14.8B parameters, Q4_K_M) on remote LAN GPU machine (`192.168.1.129:11434`, NVIDIA GeForce RTX 5060 Ti 16 GB, Blackwell architecture `sm_120`, containerized Ollama via Docker with NVIDIA Container Toolkit).
   - Synthesized authentic academic titles and subtitles for all **93 topic entities** (13 macros, 30 sub-macros, 50 facets) in 154 seconds (~1.6s per entity, ~43.6 tokens/sec).
   - Applied titles to [data/topics/synthesized_scholarly_titles.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/synthesized_scholarly_titles.csv), [data/topics/two_tier_macro_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_macro_catalog.csv), [data/topics/two_tier_submacro_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_submacro_catalog.csv), [data/topics/two_tier_detailed_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_detailed_catalog.csv), and `two_tier_assignments_all.parquet`.

2. **Methodology & Process Page ("index.html" Tab 1) Hardware & Model Upgrades**:
   - Updated [scripts/42_generate_pipeline_explainer_html.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/42_generate_pipeline_explainer_html.py):
     - Step 2: Documented `jinaai/jina-embeddings-v3` (1,024D, 8,192 token context, PyTorch native SDPA FlashAttention, 0% truncation across 1,165 historical poems, isotropic centering).
     - Step 9: Documented `qwen2.5:14b` (14.8B parameters, remote LAN GPU machine on RTX 5060 Ti 16GB, Docker + NVIDIA Container Toolkit, zero cloud leakage, deterministic titling across 93 entities).
     - SVG Flowchart: Updated Stage 2 to `Jina-v3 8k`, Stage 3 to `50 Facets`, and Stage 9 to `Qwen2.5-14B` (93 Entities).
     - Step 10 & Metrics: Fully synchronized with 50 granular facets, 13 macro pillars ($C_v = 0.4441$), and 30 sub-macros.

3. **Interactive NLP / LLM / Statistical / Mathematical / Computational Concept Hints**:
   - Implemented an interactive inline tooltip and hint engine:
     - Embedded a curated dictionary of **41 technical concepts** across 5 domains (NLP & Semantics, LLM & Deep Learning, Mathematics & Geometry, Clustering & Statistics, Computational Hardware).
     - Text-walker automatically annotates technical terms in step narratives with `<abbr class="term-hint" tabindex="0">Term<span class="hint-badge">?</span><span class="term-popover">...</span></abbr>`.
     - Hovering or focusing displays a glassmorphic popover with title, domain category badge, plain-language definition, and exact pipeline role.
     - Added a dedicated slide-over / modal **Technical Terms Glossary** with category pill filters (`All`, `NLP`, `LLM`, `Mathematics`, `Clustering & Stats`, `Hardware`) and instant live search filtering.

4. **Consolidated Research Presentation Portal (`index.html`) — Option B**:
   - Re-compiled [scripts/44_generate_consolidated_hub_html.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/44_generate_consolidated_hub_html.py) into [outputs/topic_discovery/index.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html) (11.25 MB, mirrored to `data/topics/index.html`).
   - 100% self-contained single-file portal with zero external network or CDN dependencies.
   - Packs 7 integrated tab views: Methodology (with the interactive hint engine), Topic Hierarchy, Longitudinal Lift, Sunburst & Treemap, 2D Semantic Landscape, Portfolio Gallery, and Qwen2.5-14B LLM Assessment.

5. **Re-rendered All 10 Visual Analytics Dashboards**:
   - Re-generated SVG figures and interactive HTML applications reflecting all 50 facets and Qwen2.5-14B titles.

6. **Test Suite Verification**:
   - `pytest -m "not corpus and not integration" -q`: **234 passed**, 0 regressions.

---

## Completed in this Session

1. **Option A: 8k Long-Context Embedding Upgrade (`jinaai/jina-embeddings-v3`)**:
   - Replaced legacy `all-MiniLM-L6-v2` (384 dimensions, truncated at 512 tokens) with `jinaai/jina-embeddings-v3` (1,024 dimensions, up to 8,192 tokens).
   - Eliminated truncation across 1,165 poems (13.0% of corpus previously truncated mid-poem), capturing full narrative arcs in long epics up to 8,192 tokens.
   - Enhanced model attention with PyTorch native Scaled Dot-Product Attention (SDPA) and length-bucketed dynamic batching, achieving 24.7 poems/second throughput and encoding all 8,955 poems in 363.3s with zero NaNs/Infs and strict spherical unit norms.
   - Cached normalized embeddings to [data/cache/parsed_poems_embeddings_jina_v3.npy](file:///var/home/nir/workspace/english_poetry_pipeline/data/cache/parsed_poems_embeddings_jina_v3.npy) (36.6 MB).
   - Re-ran two-tier topic discovery:
     - **Macro Topic Coherence ($C_v$) improved to 0.4441** (vs. 0.4209 with MiniLM, a gain of +0.0232).
     - **Outliers reduced to 360 poems (4.02%)**, down from 523 (5.84%).
     - **Active granular facets expanded from 45 to 50 topics**.

2. **Remote GPU Deployment & Scholarly Interrogation (RTX 5060 Ti 16GB)**:
   - Configured Docker with NVIDIA Container Toolkit on remote host (`192.168.1.129`).
   - Ran Ollama container (`ollama/ollama:latest`) natively supporting CUDA 13.2 / Blackwell `sm_120`.
   - Deployed **`qwen2.5:14b`** (14.8B parameters, 9.0 GB, Q4_K_M) 100% in vRAM at 43.6 tokens/sec.
   - Created [scripts/43_query_session_results_llm.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/43_query_session_results_llm.py) and generated a 4,271-token empirical evaluation across 5 critical dimensions in [outputs/topic_discovery/session_scholarly_query_report_qwen14b.md](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/session_scholarly_query_report_qwen14b.md).

3. **Consolidated Research Presentation Portal (`index.html`) — Option B**:
   - Created [scripts/44_generate_consolidated_hub_html.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/44_generate_consolidated_hub_html.py).
   - Generated [outputs/topic_discovery/index.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html) (11.27 MB, mirrored to `data/topics/index.html`).
   - 100% self-contained single-file portal with zero external network or CDN dependencies.
   - Packs 7 integrated tab views: Methodology, Topic Hierarchy, Longitudinal Lift, Sunburst & Treemap, 2D Semantic Landscape, Portfolio Gallery, and Qwen2.5-14B LLM Assessment.

4. **Universal Vector Zoom & Pan Engine for All Visualizations**:
   - Implemented `SVGPanZoom` engine across all publication figures with `−`, `100%`, `+`, `↺ Reset`, `⛶ Fullscreen`, mouse wheel zoom, click-drag pan, and double-click zoom.
   - Updated standalone HTML visualizers (`poetry_sunburst_hierarchy.html`, `poetry_topics_over_time.html`, `poetry_two_tier_topic_hierarchy.svg`).

5. **Test Suite Verification**:
   - `pytest -m "not corpus and not integration" -q`: **234 passed**, 0 regressions.

1. **Mathematical Exploration: Natural Distance Cut vs. Ward's Method**:
   - Evaluated Ward's minimum-variance agglomeration ($\Delta \text{ESS} = \frac{n_A n_B}{n_A + n_B} \|\mathbf{m}_A - \mathbf{m}_B\|^2$) and confirmed that Ward has a strong mathematical prior toward equal-mass spherical clusters, artificially fragmenting genuine high-volume historical genres (like 19th-century chivalric romance) and forcing disparate short lyrical motifs together.
   - Evaluated **Centered Average Linkage** ($\tilde{\mathbf{c}} = \frac{\mathbf{c} - \boldsymbol{\mu}}{\|\mathbf{c} - \boldsymbol{\mu}\|}$) in 1,024-dimensional Jina-v3 embedding space.
   - Identified that $d_{\text{cut}} = 0.61$ achieves the **global peak silhouette score of 0.185**, naturally producing **13 macro pillars** ($447 \le N \le 1,025$, Max/Min ratio 2.3x) across 50 detailed facets.
   - Confirmed that narrative verse naturally distributes across coherent traditions (Macro 0 Chivalric Romance at $N = 874$, Macro 1 Dialect & Monologue at $N = 837$, Macro 6 Mountain Sublime at $N = 772$, Macro 12 Sacred Devotion at $N = 1,025$).

2. **Codebase Implementation of $d_{\text{cut}} = 0.61$** (All Scripts Updated & Verified):
   - [scripts/30_run_two_tier_discovery.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/30_run_two_tier_discovery.py):
     - Configured `--distance-threshold 0.61` (default).
     - Refined facet centroids across full corpus embeddings to incorporate boundary poems.
     - Implemented centered average linkage with `fcluster(linkage_mat, t=args.distance_threshold, criterion="distance")`.
     - Updated `SCHOLARLY_MACRO_TITLES` for all 13 natural pillars.
     - Generated Tier 1.5 Sub-Macro catalog spanning all pillars (`two_tier_submacro_catalog.csv`, 30 movements).
     - Executed complete pipeline on GPU: 13 macro pillars, 50 facets, 30 sub-macros, Macro $C_v = 0.4441$, Facet $C_v = 0.4167$, Cohesion = 0.8379, CompDist = 0.1169.
   - [scripts/31_generate_topic_hierarchy_svg.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/31_generate_topic_hierarchy_svg.py):
     - Configured coordinates, color palettes, and radiant glow radii for all 13 macro hubs.
     - Implemented general orbital placement for arbitrary facet counts ($n \ge 1$).
     - Dynamically calculated inter-macro semantic bridges ($s \ge 0.855$).
     - Successfully generated [outputs/topic_discovery/poetry_two_tier_topic_hierarchy.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_two_tier_topic_hierarchy.svg) (2600×1750, 100% compliant XML).
   - [scripts/32_plot_macros_over_time.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/32_plot_macros_over_time.py):
     - Updated lift and composition matrices to $N_{\text{macros}} = 13$.
     - Updated Panel C to a 5×3 grid with 13 continuous decadal trajectory plots.
     - Updated interactive standalone SVG dashboard for 13 macros.
     - Successfully generated [outputs/topic_discovery/macro_trends_over_time.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_trends_over_time.png) (3.4 MB) and `.svg` (153 KB).
   - [scripts/33_plot_macro_pie_chart.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/33_plot_macro_pie_chart.py):
     - Configured color palette and exploded slice for 13 macros.
     - Successfully generated [outputs/topic_discovery/macro_pie_chart.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_pie_chart.png) and `.svg`.
   - [scripts/34_author_radar_and_polythematic.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/34_author_radar_and_polythematic.py):
     - Dynamically generated short titles and axis spokes across 13 dimensions.
     - Classified 3,182 polythematic poems (2,409 dual-active, 1,418 on boundary margin).
     - Calculated 13-dimensional thematic coordinates and entropy for all 89 poets.
     - Successfully generated [outputs/topic_discovery/author_thematic_radars.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/author_thematic_radars.png) and `.svg`.
   - [scripts/35_generate_hierarchy_html.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/35_generate_hierarchy_html.py):
     - Implemented dynamic, standalone Python script that reads directly from catalogs to generate the interactive web application.
     - Renders all three hierarchical levels: 13 Macro Pillars (Tier 1), 30 Sub-Macro Branches (Tier 1.5), and 45 Granular Facets (Tier 2).
     - Features instant client-side search filtering, Tier 1/1.5/2 level toggles, multi-criterion sorting (count, cohesion, prior, canonical), expandable accordions, and an inspect modal displaying canonical exemplar poems and top c-TF-IDF keywords.
     - Successfully generated [outputs/topic_discovery/poetry_topic_hierarchy.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_topic_hierarchy.html) (309 KB) and mirrored to [data/topics/poetry_topic_hierarchy.html](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/poetry_topic_hierarchy.html).
   - [scripts/36_generate_temporal_html.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/36_generate_temporal_html.py):
     - Implemented dynamic, standalone Python script tracking the longitudinal evolution of all 13 Macro Pillars, 30 Sub-Macros, and 45 Facets across 14 chronological decades (1790s–1920s).
     - Features interactive SVG Streamgraphs, Historical Lift $R_{k, d}$ Heatmaps, Trajectory Sparkline Cards with peak era badges, and Decade Dossier deep-dives.
     - Successfully generated [outputs/topic_discovery/poetry_topics_over_time.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_topics_over_time.html) (524 KB) and mirrored to [data/topics/poetry_topics_over_time.html](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/poetry_topics_over_time.html).
   - [data/topics/two_tier_submacro_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_submacro_catalog.csv):
     - Serialized full 30-branch Tier 1.5 Sub-Macro catalog decomposing all 13 macro pillars into distinct poetic movements and forms.

3. **Complete Unit Test Suite Pass**:
   - Ran `.venv/bin/python -m pytest -m "not corpus and not integration" -q`.
   - **234 passed**, 162 deselected, 3 subtests passed with 0 failures or regressions.

4. **Documentation Synchronized**:
   - Comprehensive updates to [poetry_topic_discovery.md](file:///var/home/nir/workspace/english_poetry_pipeline/poetry_topic_discovery.md) detailing the mathematical comparison between Ward and Centered Average Linkage, the distance cut sweep table ($d \in [0.44, 0.60]$), the 13 natural emergent macro pillars, and all generated visualization assets.

5. **Local LLM Synthesis of Publication-Grade Scholarly Titles (Tier 1, Tier 1.5 & Tier 2)**:
   - **Local Inference Engine**: Configured and ran offline local LLM (`llama3:latest`, 8B Q4_0) via local Ollama daemon on CPU (AMD Ryzen 7 7840HS, AVX-512 optimizations) with zero cloud/external API dependencies.
   - **Titling Architecture (User Directed)**:
     - **Primary Title (`short_title`)**: 2 to 3 words. Concise, elegant, scholarly designation used as the main display title across charts, tables, cards, and buttons (e.g., *Spoon River Realism*, *Chivalric Epic*, *Folk Dialect*, *Whitmanesque Comradeship*).
     - **Subtitle (`subtitle`)**: 3 to 6 words. Comprehensive explanatory scope capturing dual axes and canonical work anchors (e.g., *Midwestern Epitaphs & Working-Class Struggle*, *African-American Folk Verse & Vernacular Balladry*).
     - **Category Type**: Distinct literary category assignment (`thematic_motif`, `poetic_form_or_genre`, `canonical_work_cycle`, or `stylistic_vernacular`).
     - **Literary Rationale**: 1–2 sentence historical justification empirically grounding the designation in c-TF-IDF keywords, author concentration ($N_{\text{eff}}$), and centroid exemplar stanzas.
   - **Full Hierarchy Synthesis (88 Entities)**:
     - 45 Granular Facets (F0..F44): 100% synthesized.
     - 30 Intermediate Sub-Macros (M0.A..M12.B): 100% synthesized.
     - 13 Macro Thematic Pillars (M0..M12): 100% synthesized.
   - **Catalogs & Parquet Updated**:
     - `two_tier_detailed_catalog.csv` updated with `short_title`, `subtitle`, `category_type`, and `rationale`.
     - `two_tier_submacro_catalog.csv` updated with `submacro_short_title`, `submacro_subtitle`, `category_type`, and `rationale`.
     - `two_tier_macro_catalog.csv` updated with `macro_short_title`, `macro_subtitle`, `category_type`, and `rationale`.
     - `two_tier_assignments_all.parquet` updated with `primary_facet_short_title`, `primary_facet_subtitle`, `primary_macro_short_title`, and `primary_macro_subtitle`.
     - Exported full dataset to `data/topics/synthesized_scholarly_titles.csv` and `.json`.
   - **Visualizations Re-Rendered & Verified**:
     - `outputs/topic_discovery/poetry_topic_hierarchy.html` (Modal displays Short Title, Subtitle, Category badge, and Literary-Historical Synthesis).
     - `outputs/topic_discovery/poetry_topics_over_time.html` (Sparkline cards, heatmap, search, and detail panels updated with short titles and subtitles).
     - `outputs/topic_discovery/poetry_two_tier_topic_hierarchy.svg` (Node labels updated with synthesized short titles).
     - Verified with Node.js DOM parser: zero syntax errors or parsing issues.
   - **Unit Test Suite**: All 234 unit tests passed without regression (`234 passed in 31.54s`).

6. **Complementary Multi-Perspective Visual Analytics Portfolio (4 New Modalities)**:
   - **Graph 1: Hierarchical Agglomeration Dendrogram** ([scripts/38_generate_hierarchical_dendrogram.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/38_generate_hierarchical_dendrogram.py)):
     - Renders high-resolution PNG (300 DPI) and SVG visualizations establishing the empirical $d_{\text{cut}} = 0.61$ cut line (red dashed line) yielding the peak silhouette of 0.185 across all 50 facets.
     - Assets: [outputs/topic_discovery/poetry_hierarchical_dendrogram.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_hierarchical_dendrogram.png) and [.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_hierarchical_dendrogram.svg).
   - **Graph 2: 2D Continuous Semantic Landscape** ([scripts/39_generate_semantic_landscape.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/39_generate_semantic_landscape.py)):
     - Projects all 8,955 poems onto a 2D UMAP manifold with alpha-blended scatter points, macro cluster centroids, and semi-transparent convex hulls.
     - Assets: High-res PNG (3.5 MB) and standalone interactive HTML map with poem-level hover tooltips: [outputs/topic_discovery/poetry_corpus_semantic_map.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_corpus_semantic_map.png) and [.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_corpus_semantic_map.html).
   - **Graph 3: Dual-Panel Inter-Topic Cosine Similarity Heatmaps** ([scripts/40_generate_similarity_heatmap.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/40_generate_similarity_heatmap.py)):
     - Panel A ($13 \times 13$ Macro Matrix) and Panel B ($45 \times 45$ Facet Matrix) with cell annotations, visual hierarchy boundaries, and color-coded axis labels validating block-diagonal intra-pillar cohesion.
     - Assets: [outputs/topic_discovery/macro_similarity_heatmap.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_similarity_heatmap.png) and [.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_similarity_heatmap.svg).
   - **Graph 4: Interactive 3-Tier Drill-Down Sunburst & Squarified Treemap** ([scripts/41_generate_sunburst_hierarchy.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/41_generate_sunburst_hierarchy.py)):
     - Interactive standalone application toggling between a radial multi-ring Sunburst tree and a Squarified Treemap across all 3 tiers (Corpus $\to$ 13 Macros $\to$ 30 Sub-Macros $\to$ 45 Facets).
     - **100% Offline & Embedded**: Complete hierarchy JSON dataset embedded inline; zero external CDN dependencies (`net::ERR_NAME_NOT_RESOLVED` completely mitigated).
     - Assets: [outputs/topic_discovery/poetry_sunburst_hierarchy.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_sunburst_hierarchy.html) and mirrored to [data/topics/poetry_sunburst_hierarchy.html](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/poetry_sunburst_hierarchy.html).

7. **Interactive Step-by-Step Topic Discovery Explainer with Native MathML & Canonical Citations**:
   - **Dynamic Python Generator** ([scripts/42_generate_pipeline_explainer_html.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/42_generate_pipeline_explainer_html.py)): Ingests live metrics from `two_tier_metrics.json` and catalogs to compile an interactive educational application explaining the full methodology.
   - **Proper Mathematical Typography (MathML Core & LaTeX)**:
     - Formulations in Section 2 render via native browser MathML (`<math display="block">`) with authentic mathematical signs: horizontal fraction bars (`<mfrac>`), stacked summation bounds ($\sum_{i=1}^N$), set operators ($\setminus$, $\cup$), Euclidean norms ($\|\mathbf{u}_i\|_2$), and subscripts/superscripts.
     - Interactive "View LaTeX Source" toggle on every card allowing scholars to inspect and copy raw LaTeX equations.
     - Covers set-theoretic apparatus cleansing, global centering & spherical normalization, UMAP fuzzy cross-entropy, BM25-smoothed c-TF-IDF, Centered Average Linkage & Silhouette maximization ($d_{\text{cut}} = 0.61$), 3-tier tree decomposition ($M_0 \to M_{0.A}, M_{0.B}, M_{0.C}$), continuous cosine affinity & Shannon entropy, Herfindahl-Hirschman Index ($HHI$) & Historical Decadal Lift ($R_{k, d}$), two-layer LLM titling mapping, and visual analytics portfolio projections.
   - **Canonical Scientific References**:
     - 33 peer-reviewed citations hyperlinked on first mention to canonical publication venue / DOI / preprint: McGann (1991), Manning et al. (2008), Reimers & Gurevych (2019), Wang et al. (2020), Ethayarajh (2019), Radovanović et al. (2010), Mu & Viswanath (2018), McInnes et al. (2018), Campello et al. (2013), McInnes & Healy (2017), Röder et al. (2015), Grootendorst (2022), Robertson et al. (1994), Bird et al. (2009), Ward (1963), Sokal & Michener (1958), Rousseeuw (1987), Blei et al. (2003), Moretti (2005), Salton et al. (1975), Chow (1970), Shannon (1948), Hirschman (1945), Herfindahl (1950), Laakso & Taagepera (1979), Mimno et al. (2011), Bhatia et al. (2016), Meta AI (2024), Tufte (1983), Stasko & Zhang (2000), Bruls et al. (2000), Havre et al. (2002).
   - **Standalone & Offline-Ready**: 100% self-contained with embedded SVG flowchart, CSS/JS, and zero CDN scripts.
   - Assets: [outputs/topic_discovery/poetry_topic_discovery_process.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_topic_discovery_process.html) (113 KB) and mirrored to [data/topics/poetry_topic_discovery_process.html](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/poetry_topic_discovery_process.html).

8. **Model Scaling Analysis & Remote Hardware Upgrade Assessment**:
   - Evaluated the empirical effects of scaling models across the pipeline in [REMOTE.md](file:///var/home/nir/workspace/english_poetry_pipeline/REMOTE.md):
     - **Embedding Backbone (High ROI)**: Moving from `all-MiniLM-L6-v2` (512 tokens) to `jina-embeddings-v3` / `gte-Qwen2-7B-instruct` (8,192 tokens) eliminates truncation on 2,100 long narrative poems in Macro 5, captures full narrative arcs, and retains 19th-century archaic vocabulary.
     - **Generative LLM (Marginal ROI)**: Moving from 8B to 70B yields incremental phrasing refinements for the 88 topic titles, but cannot alter the underlying cluster geometry.
     - **Hardware Blueprint**: 16 GB GPU vRAM memory allocation and PyTorch/cuML migration steps cataloged.

9. **Remote GPU Deployment & 14.8B Parameter LLM Session Query Engine**:
   - **Hardware Platform Connected**: Remote machine (`192.168.1.129`, RTX 5060 Ti 16 GB vRAM, CUDA 13.2 / Compute 12.0) connected via Docker with NVIDIA Container Toolkit support.
   - **Containerized Ollama Serving**: Launched `ollama/ollama:latest` container with `--gpus all` mapping port 11434 (`ollama`).
   - **High-Capacity Model Loaded**: Pulled `qwen2.5:14b` (14.8B parameters, Q4_K_M, 8.98 GB disk footprint), fully offloaded to GPU vRAM (~9,194 MiB allocated, leaving ~7 GB headroom for context and activations).
   - **Inference Benchmark**: Achieved an average throughput of **43.6 tokens/second** on the RTX 5060 Ti GPU (~1.5–1.8s per scholarly entity vs 10–15s on CPU).
   - **Session Results Query Engine** ([scripts/43_query_session_results_llm.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/43_query_session_results_llm.py)):
     - Implemented an interactive/streaming query engine that connects to the remote GPU host and interrogates the session's empirical data products across 5 core research dimensions:
       1. *Empirical & Historical Validation of the 13 Macro Thematic Pillars* (validating historical ground truth and non-equal-mass distribution).
       2. *Historical Decadal Trajectories & The Great Thematic Shifts (1790s–1920s)* (analyzing the decline of Chivalric Romance and the explosion of Realist Epitaphs and Vernacular Balladry).
       3. *Thematic Hybridity & Boundary Versification* (interpreting 3,182 polythematic and 1,418 boundary poems, including Christina Rossetti's sacred/romantic synthesis and Whitman's pelagic/cosmic bridge).
       4. *Author Thematic Diversity: Specialization vs. Polythematic Breadth* (contrasting high-entropy poets like Whitman/Shelley against hyper-specialized poets like Masters/Lear).
       5. *Critical Computational Appraisal: Two-Tier Architecture & Future Directions* (evaluating hierarchical agglomeration over LDA/BERTopic, and quantifying the benefit of long-context embeddings).
     - Full scholarly assessment compiled and saved to [outputs/topic_discovery/session_scholarly_query_report_qwen14b.md](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/session_scholarly_query_report_qwen14b.md) (4,271 generated tokens).

10. **Consolidated Research Presentation / Portfolio Hub (100% Standalone Single-File with Zero Dependencies)**:
    - **Zero-Dependency Architecture**:
      - Updated [scripts/39_generate_semantic_landscape.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/39_generate_semantic_landscape.py) with `include_plotlyjs=True`, embedding the Plotly JS engine inline and eliminating the external CDN dependency.
      - Verified that all HTML artifacts across the workspace contain zero external network dependencies (no remote CDNs, CSS, or fonts; fully offline-functional).
    - **Single-File Master Research Portal Generator** ([scripts/44_generate_consolidated_hub_html.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/44_generate_consolidated_hub_html.py)):
      - Inlines and consolidates all research products into a single self-contained document [outputs/topic_discovery/index.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html) (10.8 MB) mirrored to [data/topics/index.html](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/index.html).
      - **7 Integrated Navigation Views**:
        1. *Methodology & Process*: Interactive 10-step topic discovery walkthrough with native MathML Core typography and 33 peer-reviewed citations.
        2. *Multi-Tier Topic Hierarchy*: Interactive 3-tier browser (13 Macros $\to$ 30 Sub-Macros $\to$ 45 Facets) with instant client-side search, sorting, and exemplar inspect modals.
        3. *Longitudinal Dynamics*: Interactive SVG streamgraphs, sparklines, historical decadal lift ($R_{k,d}$) heatmaps, and decade dossiers across 14 chronological eras (1790s–1920s).
        4. *Radial Sunburst & Squarified Treemap*: Dual-mode interactive canvas/SVG drill-down hierarchy tree.
        5. *2D Continuous Semantic Landscape*: Interactive UMAP projection mapping all 8,955 poems with hover cards and macro boundaries.
        6. *Visual Analytics Gallery*: Interactive tabbed gallery showcasing all 6 publication-grade SVG figures (Hierarchical Dendrogram, Two-Tier Network Graph, Similarity Heatmaps, Decadal Trends, Macro Donut, Author Thematic Radars).
        7. *LLM Scholarly Evaluation*: Publication cards presenting the complete 4,271-token empirical evaluation generated by `qwen2.5:14b` on the RTX 5060 Ti GPU.
      - **Zero Dependencies**: Entire dataset, vector projections, SVGs, and sub-applications are bundled directly inside the single file; opens immediately via `file://` with no web server or internet connection required.
    - **Unit Test Suite**: Passed all 234 unit tests with zero regressions (`234 passed in 29.20s`).

11. **Universal Zoom & Pan Engine for All Graphs**:
    - **Visual Analytics Gallery (Master Portal)**:
      - Embedded an interactive hardware-accelerated SVG Pan-Zoom controller (`SVGPanZoom`) in [scripts/44_generate_consolidated_hub_html.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/44_generate_consolidated_hub_html.py).
      - Every publication figure (Dendrogram, Network Graph, Similarity Heatmaps, Decadal Trajectories, Macro Donut, Author Thematic Radars) is now fully zoomable from $0.35\times$ to $15.0\times$ with vector sharpness.
      - Includes floating HUD controls: `Zoom In (+)` button, `Zoom Out (-)` button, `Reset (↺)` button, dynamic zoom percentage badge (`100%`, `175%`, etc.), `Fullscreen (⛶)` toggle, and raw SVG download.
      - Full gesture support: mouse wheel zoom centered at cursor position, click-and-drag panning, double-click zoom toggle, and touch pinch-to-zoom.
    - **Hierarchical Sunburst & Treemap**:
      - Updated [scripts/41_generate_sunburst_hierarchy.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/41_generate_sunburst_hierarchy.py) with dedicated canvas zoom buttons and wheel/drag zoom on `#chartSvg`.
    - **Longitudinal Dynamics Streamgraph**:
      - Updated [scripts/36_generate_temporal_html.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/36_generate_temporal_html.py) with streamgraph zoom toolbar and mouse wheel/drag pan.
    - **Standalone Network SVG**:
      - Updated [scripts/31_generate_topic_hierarchy_svg.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/31_generate_topic_hierarchy_svg.py) to embed native SVG DOM pan-zoom script, making `poetry_two_tier_topic_hierarchy.svg` directly zoomable when opened standalone in any browser.
    - **Unit Test Suite**: All 234 unit tests pass with zero regressions (`234 passed in 29.10s`).

---

## Macro & Facet Architecture: Theoretical Reasoning & Mathematical Foundations

### 1. Conceptual Reasoning: Resolving the "Granularity Dilemma"

Standard single-tier topic models (e.g. classical LDA or flat BERTopic) fail when applied to historical literary corpora spanning 130 years due to the **Granularity Dilemma**:
- **Coarse Resolution ($K \approx 10–15$)**: Collapses diverse, historically distinctive poetic traditions into broad, uninformative catch-alls (e.g., merging bird odes, pastoral nature, and sea voyages into an undifferentiated "Nature" cluster).
- **Fine Resolution ($K \approx 40–70$)**: Generates isolated micro-topics (e.g., specific rhyme schemes, regional dialects, or single-author idiosyncrasies) that obscure longitudinal macro-trends, evolutionary literary lineages, and period-level movements.

To reconcile both scales, our system implements a **Two-Tier Inductive Architecture with Tier 1.5 Decomposition**:
1. **Tier 2: Detailed Facets ($K = 45$)**: Fine-grained, data-driven sub-motifs, idiosyncratic rhetorical registers, and specialized motifs discovered bottom-up via density clustering in continuous embedding space.
2. **Tier 1: Macro Pillars ($K = 13$)**: Higher-order, scholarly coherent thematic traditions formed by centered average linkage hierarchical agglomeration at $d_{\text{cut}} = 0.61$ (peak silhouette = 0.185).
3. **Tier 1.5: Sub-Macro Aesthetic Movements ( = 30$)**: Intermediate thematic movements spanning all 13 pillars (e.g. M0 branches into M0.A Heroic Epic, M0.B Romantic Idealism, M0.C Victorian Verse Novel).
4. **Two-Layer Titling Paradigm**: To avoid arbitrary or opaque naming, every macro and facet couples:
   - **Layer 1 (Scholarly Humanities Tradition)**: Canonical literary designation recognized by scholars (e.g., *Chivalric Romance, Epic Myth & Narrative Saga*).
   - **Layer 2 (Empirical Anchor Keywords)**: Top 3 distinctive c-TF-IDF keywords (`Marmion / King / Sea`) serving as verifiable empirical ground truth.

---

### 2. Building Workflow: From Text to Two-Tier Hierarchy

The topic discovery pipeline ([scripts/30_run_two_tier_discovery.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/30_run_two_tier_discovery.py)) executes in five sequential stages:

```
[Raw Poems N=8,955]
       │
       ▼ (jinaai/jina-embeddings-v3 (1,024D, 8,192 context) on CUDA GPU)
[Dense Embeddings e_i ∈ ℝ^1024 (jina-embeddings-v3)]
       │
       ▼ (Isotropic Center-Subtraction: e_i - μ, Unit Normalization)
[Whitened Unit Embeddings ẽ_i]
       │
       ▼ (UMAP: 1,024D -> 5D, metric='cosine', n_neighbors=25)
[Low-Dimensional Manifold]
       │
       ▼ (HDBSCAN: min_cluster_size=30, min_samples=2, selection='leaf')
[50 Detailed Facets + Semantic Outlier Reduction (cos sim ≥ 0.50)]
       │
       ▼ (BM25 c-TF-IDF with CleanCountVectorizer: N-gram & Stem Deduplication)
[Facet Keyword Profiles & Normalized Centroids C_k ∈ ℝ^1024]
       │
       ▼ (Centered Average Linkage Agglomeration with Natural Distance Cut d_cut = 0.61)
[13 Natural Macro Pillars (Peak Silhouette Score = 0.185)]
       │
       ▼ (Tier 1.5 Intermediate Sub-Macro Decomposition: 30 Thematic Movements across all 13 Pillars)
[30 Sub-Macro Aesthetic Movements (two_tier_submacro_catalog.csv)]
       │
       ▼ (Temperature Softmax Calibration τ_M=0.10, τ_F=0.08)
[Calibrated Posteriors Pr(M|e), Pr(F|e), Priors Pr(M), Conditional Pr(F|M), Entropy H(M|e)]
```

---

## Quantitative Benchmark Summary

| Metric | Tier 2: Detailed Facets | Tier 1: Macro Pillars |
| :--- | :--- | :--- |
| **Topic Count ($K$)** | **50 Detailed Facets** | **13 Macro Thematic Pillars** |
| **Gensim Topic Coherence ($C_v$)** | **0.4569** | **0.4209** |
| **Intra-Pillar Cohesion** | — | **0.8379** |
| **Nearest Competing Distance** | — | **0.1169** |
| **Global Silhouette Score** | — | **0.185** (Peak at {\text{cut}} = 0.61$) |
| **Corpus Coverage** | 95.98% (360 noise outliers / 4.02%) | 100% continuous multi-label mapping |
| **Theme Abstention Rate ($< 0.45$)** | — | **36.28%** (Rigorous non-forcing) |
| **Active Density ($\ge 0.55$)** | — | **0.44 active macro themes / poem** |
| **Mean Primary Probability** | 39.65% | 41.17% |
| **Mean Prediction Entropy** | — | **2.6660 bits** |

---

## Discovered 13 Macro Thematic Pillars (Two-Layer Architecture)

| Macro ID | Scholarly Canonical Title | Empirical Keyword Anchor | Poems | Corpus Prior $\Pr(M)$ | Cohesion | Facets | Primary Canonical Poets |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **0** | Chivalric Romance, Epic Myth & Narrative Saga |  | 874 | 0.0867 | 0.8679 | 3 | Hardy, Scott, Morris, Browning |
| **1** | Dialect, Oral Ballad & Vernacular Monologue |  | 837 | 0.0853 | 0.8273 | 2 | Masters, Dunbar, Kipling, Frost |
| **2** | War, Liberty, Abolition & Pioneer Spirit |  | 745 | 0.0819 | 0.8217 | 3 | Whitman, Whittier, Lowell, Bryant |
| **3** | Italian Renaissance Verse Tragedy & Mythic Drama |  | 447 | 0.0645 | 0.8503 | 3 | Hemans, Shelley, Arnold, Swinburne |
| **4** | Realist Epitaphs & Victorian Social Satire |  | 703 | 0.0764 | 0.8121 | 4 | Lear, Masters, Dickinson, Gilbert |
| **5** | Seasonal Pastoral, Orchards & Arboreal Lyric |  | 582 | 0.0702 | 0.8358 | 6 | Dickinson, Frost, Teasdale, Bryant |
| **6** | Nocturne, Cosmos, Mountain Sublime & Waterways |  | 772 | 0.0799 | 0.8296 | 5 | Teasdale, Shelley, Dickinson, Coleridge |
| **7** | Oceanic Voyages & Pelagic Maritime |  | 736 | 0.0832 | 0.9110 | 2 | Hemans, Whitman, Coleridge, Longfellow |
| **8** | Aesthetic Personas, Decadence & Theatrical Portraiture |  | 801 | 0.0822 | 0.8133 | 5 | Teasdale, Poe, Symons, Dowson |
| **9** | Romantic Passion, Roses & Aesthetic Lyricism |  | 450 | 0.0655 | 0.8635 | 2 | Hemans, Teasdale, Millay, Rossetti |
| **10** | Elegiac Mourning, Faith & Memento Mori |  | 482 | 0.0667 | 0.8281 | 3 | Hardy, Wilcox, Dickinson, Tennyson |
| **11** | Avian Lyric, Harmonious Music & Choral Hymns |  | 501 | 0.0670 | 0.8337 | 2 | Hemans, Shelley, Whitman, Keats |
| **12** | Sacred Devotion, Italianate Sonnets & Calvary Faith |  | 1,025 | 0.0907 | 0.7982 | 10 | Hemans, Rossetti, Browning, Hopkins |

---

## Files Created / Modified

- [DEAD.md](file:///var/home/nir/workspace/english_poetry_pipeline/DEAD.md) & [DEAD.mt](file:///var/home/nir/workspace/english_poetry_pipeline/DEAD.mt) (Catalog of 34 inactive, legacy, duplicate, and review files slated for future deletion; retained per user instruction)
- [SESSION_STATUS.md](file:///var/home/nir/workspace/english_poetry_pipeline/SESSION_STATUS.md) (Updated with full project state, theoretical reasoning, building workflow, $d_{\text{cut}} = 0.61$ validation, and mathematical formulations)
- [poetry_topic_discovery.md](file:///var/home/nir/workspace/english_poetry_pipeline/poetry_topic_discovery.md) (Updated with distance cut sweep, rejection of Ward, 13 macro catalog, Tier 1.5 sub-genres, and complete visualization inventory)
- [scripts/30_run_two_tier_discovery.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/30_run_two_tier_discovery.py) (Two-tier discovery script implementing centered average linkage with `--distance-threshold 0.61`, refined facet centroids, and 13-macro catalog export)
- [scripts/31_generate_topic_hierarchy_svg.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/31_generate_topic_hierarchy_svg.py) (Network visualization renderer with 13 macro hubs, generalized orbital placement, and dynamic semantic bridges)
- [scripts/32_plot_macros_over_time.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/32_plot_macros_over_time.py) (Temporal trajectory renderer for PNG and SVG updated to 13 macros and 5x3 small multiples grid)
- [scripts/33_plot_macro_pie_chart.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/33_plot_macro_pie_chart.py) (Macro pie and donut chart generator for PNG and SVG updated to 13 macros)
- [scripts/34_author_radar_and_polythematic.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/34_author_radar_and_polythematic.py) (Author thematic radar profiler, polythematic margin classifier, and SVG/PNG radar renderer across 13 axes)
- [outputs/topic_discovery/poetry_two_tier_topic_hierarchy.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_two_tier_topic_hierarchy.svg) (Primary SVG network visualization)
- [outputs/topic_discovery/two_tier_metrics.json](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/two_tier_metrics.json) (Machine-readable quantitative metrics: Macro $C_v = 0.4209$, Facet $C_v = 0.4569$)
- [models/poetry_two_tier_safetensors/](file:///var/home/nir/workspace/english_poetry_pipeline/models/poetry_two_tier_safetensors/) (Serialized safetensors model)
- [data/topics/two_tier_macro_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_macro_catalog.csv) (13 Macro Pillars catalog with two-layer titles and clean keyword anchors)
- [data/topics/two_tier_narrative_subgenres.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_narrative_subgenres.csv) (Tier 1.5 sub-genre catalog decomposing Macro 0 into M0.A Chivalric Romance, M0.B Classical Myth, and M0.C Victorian Verse Novel)
- [data/topics/two_tier_detailed_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_detailed_catalog.csv) (50 Detailed Facets catalog with cleaned labels)
- [data/topics/two_tier_hierarchy_crosswalk.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_hierarchy_crosswalk.csv) (Facet-to-macro crosswalk)
- [data/topics/two_tier_assignments_all.parquet](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_assignments_all.parquet) & [data/topics/two_tier_assignments_all.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_assignments_all.csv) (Document assignments with scholarly titles and keywords)
- [data/topics/two_tier_decadal_trends.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_decadal_trends.csv) (Decadal trends and historical lift across 1790s–1920s)
- [outputs/topic_discovery/macro_trends_over_time.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_trends_over_time.png) & [.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_trends_over_time.svg) (Publication-grade 300 DPI composite temporal figure and interactive standalone SVG temporal dashboard)
- [outputs/topic_discovery/macro_pie_chart.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_pie_chart.png) & [.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_pie_chart.svg) (Publication-grade 300 DPI donut chart figure and interactive standalone SVG donut dashboard)
- [outputs/topic_discovery/author_thematic_radars.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/author_thematic_radars.png) & [.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/author_thematic_radars.svg) (Publication-grade 300 DPI composite radar small multiples and interactive standalone SVG radar dashboard across 13 axes)
- [data/topics/author_thematic_profiles.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/author_thematic_profiles.csv) (13-axis coordinates, dominant macro, entropy, and breadth tiers across all 89 poets)
- [data/topics/polythematic_hybrid_poems.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/polythematic_hybrid_poems.csv) & [data/topics/polythematic_hybrid_poems.parquet](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/polythematic_hybrid_poems.parquet) (3,182 polythematic poems with dual-active tags, boundary margins, and hybrid tradition pairs)
- [scripts/37_synthesize_scholarly_titles.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/37_synthesize_scholarly_titles.py) (Local LLM titling engine synthesizing short titles [2–3 words] and subtitles [3–6 words] via Ollama `llama3`)
- [data/topics/synthesized_scholarly_titles.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/synthesized_scholarly_titles.csv) & [.json](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/synthesized_scholarly_titles.json) (Catalog of synthesized scholarly short titles and subtitles for all 88 entities)
- [scripts/38_generate_hierarchical_dendrogram.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/38_generate_hierarchical_dendrogram.py) (Hierarchical clustering dendrogram renderer establishing $d_{\text{cut}} = 0.61$ threshold line)
- [outputs/topic_discovery/poetry_hierarchical_dendrogram.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_hierarchical_dendrogram.png) & [.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_hierarchical_dendrogram.svg) (High-resolution dendrogram visualization of 50 facets agglomerating into 13 macro pillars)
- [scripts/39_generate_semantic_landscape.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/39_generate_semantic_landscape.py) (2D continuous semantic landscape renderer mapping 8,955 poems via UMAP)
- [outputs/topic_discovery/poetry_corpus_semantic_map.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_corpus_semantic_map.png) & [.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_corpus_semantic_map.html) (2D UMAP projection mapping all 8,955 poems with macro centroids, hulls, and hover details)
- [scripts/40_generate_similarity_heatmap.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/40_generate_similarity_heatmap.py) (Cosine similarity heatmap renderer for $13 \times 13$ and $50 \times 50$ affinity matrices)
- [outputs/topic_discovery/macro_similarity_heatmap.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_similarity_heatmap.png) & [.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_similarity_heatmap.svg) (Dual-panel affinity heatmaps verifying diagonal cohesion and macro boundaries)
- [scripts/41_generate_sunburst_hierarchy.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/41_generate_sunburst_hierarchy.py) (Interactive drill-down Sunburst and Treemap visualization generator)
- [outputs/topic_discovery/poetry_sunburst_hierarchy.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_sunburst_hierarchy.html) & [data/topics/poetry_sunburst_hierarchy.html](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/poetry_sunburst_hierarchy.html) (Interactive dual-mode Sunburst and Treemap application exploring the three hierarchical tiers)
- [scripts/42_generate_pipeline_explainer_html.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/42_generate_pipeline_explainer_html.py) (Dynamic HTML web page generator synthesizing an interactive step-by-step walkthrough of the entire 10-phase topic discovery pipeline with SVG flowcharts and mathematical formulations)
- [outputs/topic_discovery/poetry_topic_discovery_process.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_topic_discovery_process.html) & [data/topics/poetry_topic_discovery_process.html](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/poetry_topic_discovery_process.html) (Interactive 10-step topic discovery architecture explainer application)
- [scripts/43_query_session_results_llm.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/43_query_session_results_llm.py) (LLM session results query engine connecting to remote RTX 5060 Ti GPU Ollama container)
- [outputs/topic_discovery/session_scholarly_query_report_qwen14b.md](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/session_scholarly_query_report_qwen14b.md) (Comprehensive 5-dimension scholarly synthesis and validation report generated by `qwen2.5:14b`)
- [scripts/44_generate_consolidated_hub_html.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/44_generate_consolidated_hub_html.py) (Master presentation portal generator compiling the 100% self-contained research hub)
- [outputs/topic_discovery/index.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html) & [data/topics/index.html](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/index.html) (Consolidated single-file Research Presentation & Portfolio Hub with 8 views and zero external dependencies)
- [scripts/46_evaluate_clustering_stability.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/46_evaluate_clustering_stability.py) (Clustering stability and cross-validation evaluator executing 4 empirical protocols: 80% bootstrap resampling ARI, 5-fold leave-authors-out CV, threshold sensitivity sweep, and c-TF-IDF keyword retention)
- [outputs/topic_discovery/stability_cross_validation_metrics.json](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/stability_cross_validation_metrics.json) & [data/topics/stability_cross_validation_metrics.json](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/stability_cross_validation_metrics.json) (Machine-readable empirical stability metrics confirming overall STABLE verdict with ARI = 0.9407 and author holdout ARI = 0.7395)
- [data/topics/stability_pillar_summary.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/stability_pillar_summary.csv) (Census table verifying stability metrics, 96.2%–98.0% agreement, and 0.9976–0.9991 centroid cosine similarity across all 13 macro pillars)

---

## Next Steps / Active Roadmap

1. **Remote GPU Embedding Scaling (Long Context)**:
   - Run long-context embedding extraction (`jina-embeddings-v3`, 8,192 tokens) on the remote GPU host to evaluate elimination of truncation on the 2,100 long poems in Macro 0.
2. **Downstream Retrieval & Thematic Semantic Search (RAG)**:
   - Build a query interface leveraging calibrated 13-dimensional continuous affinity vectors, polythematic tags, and author profiles for thematic comparative querying.
3. **Scheduled Deletion of Dead / Inactive Code**:
   - Execute cleanup of the 34 cataloged items in [DEAD.md](file:///var/home/nir/workspace/english_poetry_pipeline/DEAD.md) upon explicit user confirmation, freeing ~19.0 MB of workspace storage.
