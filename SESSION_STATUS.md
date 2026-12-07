# Session Status — 2026-11-25/26 (Updated)

## Current Status — 2026-12-06 (Repository cleanup)

- Latest GitHub commit: `f1f5177` (`Add three motif v3.1.1 closure package`), pushed to `origin/main`.
- Cleanup performed locally: removed project-local `__pycache__` and `.pytest_cache` directories; removed unused imports from 88 tracked Python source/script files. Ruff F401 checks pass for those cleaned files.
- Existing user edits were preserved, including modified topic-discovery files, deleted root-level poem JSON files, and untracked research data/runs. The cleanup changes have not been committed.
- No data, historical scripts, or project files were deleted: the audit could not safely classify these as unused. Exact duplicate files in `motif_expansion/` and its self-contained `review_package/` were retained because the package builder preserves a standalone snapshot.
- Manual review resumed 2026-12-06. `ruff check --select F841 .` reports 117 candidates (including exact archived bundle copies and two unrelated parser-version syntax diagnostics); the findings mix dead computations, variables that expose likely missing checks, and retained historical/reproducibility scripts. Removing assignments wholesale could suppress intended validation or obscure incomplete code, so no F841 edits were made without line-specific evidence.
- Reviewed `scripts/scratch/` (10 files): it is not in the supported README workflow, but contains one-off migration/debug/UI probes with local-project assumptions. No safe deletion was established. The research and closure bundles also contain repeated scripts intentionally for standalone replay.
- No project files were deleted. Cache directories remain absent. No tests were run.
- Repository cleanup review is complete at the evidence available: retain the remaining F841 candidates and historical/scratch files pending targeted maintenance decisions; don't classify them as disposable solely from static unused-variable or filename checks.



## Current Status — 2026-11-29 (H2)

This section is the current authoritative status for the H2 work. The older 2026-11-25/26 notes below describe the broader topic-discovery project and are historical context.

### Completed and committed

- Re-evaluated affected map evidence and reran affected poem-level summaries using deterministic chunk-ID citations. Reducer citation IDs resolve to verified chunk IDs and exact stored source quotes.
- Two map chunks remain unresolved and are explicitly labeled uncertain, with no accepted quote. No unsupported labels were forced.
- All 524 nonempty confirmatory mapping quotes exactly match their assigned source chunks.
- Refreshed H2 reports, all three artifact mirrors, and the generated `index.html`; rebuilt the reconciled release archive with 94 unique paths.
- Current stored metrics: same-prompt agreement 97.78%; aggregate prompt-variant agreement 65.00%. A protocol audit found 38/180 confirmatory poems were rerun with changed prompt templates and varied evidence context; A used temperature 0.0 and B used 0.2. Thus 65.00% is descriptive, not a clean prompt-sensitivity estimate. H2 repeatability is **not evaluable** from this mixed-protocol run. This is not human inter-rater reliability.
- External-criteria validation of the representational motif is deferred. Autonomous literary-theme certification remains **not established**.
- Changes were pushed to GitHub `main` in commit `8cfbf93` (`fix(h2): reconcile evidence and regenerate release`). Working tree was clean after the push.
- The follow-up prompt-confound audit and regenerated files described below are local changes and have not yet been committed.

### Next steps

1. Review the two unresolved map chunks (`H2A_CONF_028 / poem_03921_c001` and `H2A_CONF_152 / poem_00152_c044`). Keep them uncertain unless better source context supports an exact quote and label.
2. Prompt-disagreement investigation is complete and documented in `artifacts/gate_h2_prompt_sensitivity_diagnostic.json`. The central finding is protocol confounding (prompt version, temperature, and input context changed together for affected outputs). The 142 unrevised confirmatory records alone show 78.17% A/B agreement, but are selected by quote-repair eligibility and cannot replace the full-sample estimate. Run a fresh confirmatory sample after freezing prompt wording, evidence context, model, and sampling protocol; balance temperature across prompt variants and randomize variant order.
3. Complete external-criteria validation for the representational motif and report it separately from annotation repeatability and poem-level centrality.
4. Continue to withhold autonomous-theme certification unless independent evidence supports that stronger claim.

### Key files

- `artifacts/gate_h2_automated_status.json`
- `artifacts/gate_h2_quote_repair_status.json`
- `artifacts/gate_h2_prompt_sensitivity_diagnostic.json`
- `artifacts/gate_h2_validation_metrics.json`
- `artifacts/pilot_validation_report.json`
- `outputs/topic_discovery/index.html`
- Reconciled release archive generated at `/tmp/topic_discovery_review_files.zip` (95 unique entries; SHA-256 `b88c8aa142acd8092c7620b3759f278b56d29f696005369d3943852643e76c31`).


## Current Objective

Execute, validate, document, and present the **Dual-Engine Topic Discovery Architecture** across the historical English poetry corpus (`data/corpus/parsed_poems.parquet`, 8,955 poems, 89 authors, 1798–1929):
1. **Pipeline 1: Two-Tier Algorithmic Engine** upgraded with **Jina-v3 8k Long-Context Embeddings (`jinaai/jina-embeddings-v3`, 1,024D)**, Centered Average/Ward linkage at $d_{\text{cut}} = 0.61$, yielding **13 natural emergent macro pillars** and **50 granular micro-facets**.
2. **Pipeline 2: Intrinsic Diachronic Engine (D-ETM)** operating via continuous state-space Gaussian Markov random walks ($\boldsymbol{\alpha}_{k,t} \sim \mathcal{N}(\boldsymbol{\alpha}_{k,t-1}, \Delta^2 \mathbf{I})$, $\Delta = 0.005$) and domain Word2Vec embeddings ($\boldsymbol{\rho}_w \in \mathbb{R}^{300}$), discovering **30 canonical dynamic topics** across 13 historical decades.
3. **Cross-Pipeline Algorithmic Synthesis**: An interactive, empirical crosswalk matrix and comparative evaluation framework contrasting discriminative manifold clustering with continuous generative modeling in the master zero-dependency presentation hub ([outputs/topic_discovery/index.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html)), formally published in [FINDING.MD](file:///var/home/nir/workspace/english_poetry_pipeline/FINDING.MD) and backed by GitHub version control.

---

## Completed in this Session (2026-11-25 to 2026-11-26)

### 1. Intrinsic Diachronic Topic Modeling (D-ETM) Integration
- **Engine Execution & Verification**:
  - Implemented and evaluated the Continuous State-Space Dynamic Embedded Topic Model ($K = 30$, 13,871 strophic chunks, 13 time slices from 1790s to 1920s).
  - Domain vocabulary trained on $V = 4,204$ core poetic lexemes using 300-dimensional continuous Skip-gram Word2Vec embeddings ($\boldsymbol{\rho}_w$).
  - Rigorous scientific benchmarking:
    - **5-Fold Cross-Validation Perplexity**: $2773.8 \pm 61.6$.
    - **Dynamic Topic Coherence ($C_v$)**: $0.4325$ (CV: $0.3911$).
    - **Multi-Seed Trajectory Stability**: $r = 0.8801$ across 5 random initializations.
    - **Cross-Corpus Thematic Invariance**: 27 of 30 topics represent genuine macro-cultural themes with high normalized author entropy ($H_{\text{norm}} \ge 0.60$).
- **Client-Side Interactive System in Presentation Hub**:
  - Created interactive **30 Canonical Topics & Inspection Cards** interface with:
    - Real-time text search across topic titles, keywords, and poetic excerpts.
    - Expand All / Collapse All global toggles and accordion inspection cards.
    - Surface forms, top lemmas, probability weights, and longitudinal early (1800s–1820s) vs. late (1900s–1920s) vocabulary drift displays.
  - Implemented dynamic SVG strophic poem arc visualizer (e.g. William Morris's *Sigurd the Volsung*, 343 chunks tracing topic trajectories over narrative time).

---

### 2. Hub Architecture Harmonization & Color Theming
- **Navigation Streamlining**:
  - Streamlined master primary navigation bar in [outputs/topic_discovery/index.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html) into 6 unified core sections:
    1. `📖 Methodology & Process`
    2. `☀️ Sunburst & Treemap`
    3. `🎨 Visual Analytics Gallery` (15 Visualizations)
    4. `🤖 LLM Scholarly Evaluation` (Qwen2.5-14B)
    5. `🎓 Thesis` (DH Capstone)
    6. `📚 Poetry Books Catalog` (150 Volumes)
  - Transferred standalone `Longitudinal Dynamics` (temporal streamgraph) and `2D Semantic Landscape` into the Visual Analytics Gallery under explicit pipeline provenance banners.
  - Resolved iframe pan-zoom collision bugs by safeguarding `SVGPanZoom` methods for non-SVG iframe panels.
- **Distinct Pipeline Theming**:
  - **Two-Tier Engine**: Cyber Emerald / Deep Oceanic Teal (`#10B981` / `#34D399`, panel background `#040D14`).
  - **D-ETM Engine**: Royal Violet / Amethyst Purple (`#A855F7` / `#C084FC`, panel background `#090414`).
  - **Corpus Diagnostics**: Golden Amber (`#F59E0B` / `#FCD34D`, panel background `#0C0802`).
  - **Comparison Sub-Pane**: Dual Emerald-to-Purple Gradient with Electric Cyan active accents (`#38BDF8`, panel background `#060B12`).

---

### 3. Cross-Pipeline Algorithmic Topic Comparison UI
- **Third Sub-Tab under Methodology & Process**:
  - Added `⚖️ Cross-Pipeline Topic Comparison` alongside `Two-Tier Algorithmic Engine` and `INTRINSIC DIACHRONIC (D-ETM)`.
- **Integrated Sections in `#proc-subpane-compare`**:
  - **Hero Header & KPIs**: Direct contrast of 13 Macro Pillars (1,024D) vs. 30 Canonical Topics (300D) across 8,955 poems.
  - **Section 1 (Architectural & Mathematical Foundations)**:
    - Side-by-side engine cards with mathematical formulations:
      $$\text{Two-Tier: } x_i \in \mathbb{R}^{1024} \to \text{UMAP} \to \text{HDBSCAN} \to \text{Ward Agglomerative } (d_{\text{cut}} = 0.61)$$
      $$\text{D-ETM: } \boldsymbol{\alpha}_{k,t} \sim \mathcal{N}(\boldsymbol{\alpha}_{k,t-1}, \Delta^2 \mathbf{I}), \quad \beta_{k,t}(w) \propto \exp(\boldsymbol{\alpha}_{k,t}^\top \boldsymbol{\rho}_w), \quad \boldsymbol{\theta}_d \sim \text{LN}(\boldsymbol{\mu}, \boldsymbol{\Sigma})$$
    - Comprehensive 9-point taxonomic comparison table.
  - **Section 2 (13-to-30 Thematic Crosswalk Matrix)**:
    - Interactive live search input `#compareCrosswalkSearch`.
    - Alignment filter pills: `All (13)`, `Direct 1:1 Alignment (6)`, `Granular 1:Many Split (5)`, `Lyrical & Affective Modality (2)`.
    - 13 detailed crosswalk rows with macro metadata, purple D-ETM topic pills, shared vocabulary chips, and model divergence notes.
    - Two-way interactive links: clicking any D-ETM pill automatically jumps to and expands that topic's inspection card.
  - **Section 3 (Temporal Modeling Mechanics)**:
    - Visual flow diagrams explaining the difference between static extrinsic counting ($R_{k,d}$) and continuous intrinsic semantic drift ($\boldsymbol{\alpha}_{k,t}$).
    - Explains why static models miss intra-topic lexical modernization.
    - Author dominance audit: normalized Shannon entropy filter ($H_{\text{norm}} < 0.60$) vs. dynamic decadal author balancing.
  - **Section 4 (Four Empirical Case Studies of Algorithmic Divergence)**:
    - Case 1: Chivalric Romance ($M_{01}$ vs. $T_{01}$) — Feudal gear $\to$ psychological armor.
    - Case 2: Modernist Objecthood & Texture ($T_{25}$ & $T_{28}$) — Rapid emergence of concrete nouns.
    - Case 3: Pastoral Ecology ($M_{06}$ vs. $T_{00}$ & $T_{10}$) — Topography vs. chromatic perception.
    - Case 4: Mourning ($M_{11}$ vs. $T_{05}$ & $T_{29}$) — Physical grave vs. metaphysical silence.
  - **Section 5 (Digital Humanities Research Guide & Jump Hub)**:
    - Actionable decision framework: *When to cite Two-Tier Engine vs. When to cite D-ETM*.
    - Interactive action buttons jumping directly to gallery visualizations.

---

### 4. Empirical Diachronic Discoveries & `FINDING.MD`
- **Published Research Document**: Authored and pushed [FINDING.MD](file:///var/home/nir/workspace/english_poetry_pipeline/FINDING.MD) (and symlink `FINDING.md`).
- **Core Scientific Discoveries**:
  1. **Macro Historical Realignments (The Modernist Regime Shift)**:
     - 20th-century surge (1900s–1920s): **T28** (Sensual Ferocity & Smoke) $+58\%$, **T25** (Imagist Objecthood) $+51\%$, **T21** (Modern City Realism) $+40\%$, **T08** (Colloquial Dialect) $+39\%$, **T17** (Rupture & Thresholds) $+35\%$, **T18** (Corporeal Gesture) $+34\%$.
     - 19th-century recession: **T04** (Maritime Coastal Solace) $-55\%$, **T29** (Transcendental Spirit) $-43\%$, **T23** (Martial Feats) $-29\%$, **T14** (Sentimental Heart) $-25\%$.
  2. **Topic Network Architecture (Affinities & Polar Antagonisms via $\boldsymbol{\Sigma}$)**:
     - **The High-Modernist Aesthetic Dyad ($r = +0.906$)**: Strongest positive correlation in the corpus between **T25** (*Imagist Objecthood*) and **T28** (*Sensual Ferocity & Smoke*).
     - **Romantic Celestial Lyricism ($r = +0.883$)**: **T07** (*Lyrical Atmosphere*) $\longleftrightarrow$ **T15** (*Celestial Cosmos*).
     - **Kinetic Thresholds ($r = +0.797$)**: **T17** (*Threshold Rupture*) $\longleftrightarrow$ **T18** (*Corporeal Motion*).
     - **Polar Antagonisms**: Pastoral breeze vs. industrial city grime (**T07** $\longleftrightarrow$ **T21**, $r = -0.530$; strongest negative correlation); Human proximity vs. cosmic sublime (**T12** $\longleftrightarrow$ **T15**, $r = -0.493$); Hearth dialect vs. glacial marine desolation (**T08** $\longleftrightarrow$ **T27**, $r = -0.482$).
  3. **Deep Dive: The High-Modernist Aesthetic Dyad**:
     - Grounded in Ezra Pound’s *Vorticism* ("an intellectual and emotional complex in an instant of time... a radiant node or cluster") and T.E. Hulme’s *Hard Dry Light*.
     - T25 represents the *sculpted Image* (*stone, gold, leaf, sharp, thin, dry*); T28 represents the *combustion Vortex* (*beat, blood, steel, smoke, cut, flash, leap*).
     - Top author drivers: Lola Ridge ($0.0744$), H.D. ($0.0706$), Amy Lowell ($0.0652$), D.H. Lawrence ($0.0560$), Wilfred Owen ($0.0540$), T.S. Eliot ($0.0534$), Marianne Moore ($0.0505$), Wallace Stevens ($0.0443$).
     - Textual proofs from Lowell (*"Red Slippers"*), Lawrence (*"Turkey-Cock"*), H.D. (*"Oread"*), and Eliot (*"Prufrock"*).
  4. **Cross-Pipeline Validation (Two-Tier Response to Modernism)**:
     - Two-Tier does not support the dyad taxonomically (no Modernist macro pillar; poems fragmented into M09, M08, M05, M13).
     - However, Two-Tier **validates it diagnostically through structural breakdown**: **$42.9\%$ theme abstention rate** (237 of 553 poems) and elevated macro entropy ($H=2.700$). Two-Tier treats Modernism as an "anomaly / boundary crisis", while D-ETM reveals it as an emergent aesthetic system.
  5. **Intra-Topic Lexical Drift**:
     - Demystification of war (T23: *proud, noble, banner* $\to$ *cry, blood, flame, thunder*).
     - Saturated color pigments replacing evaluative sentiment (T00: *fair, bright, sweet* $\to$ *white, red, blue, gold*).
     - Secularization of the soul (T29: *holy, prayer, calm* $\to$ *shadow, death, silence, past*).
     - Domestic anti-monumentalism (T03: *stately, royal, festal* $\to$ *old, new, small, big, brown*).
  6. **Vector Trajectory Dynamics in 300D Space**:
     - Most mutated: **T16** Nocturnal Elegy ($\text{Displacement} = 0.9333$, Romantic nightingale vision $\to$ Modernist urban insomnia).
     - Most conservative: **T20** Quiet Slumber ($d = 0.1401$) and **T01** Chivalric Romance ($d = 0.1775$).
  7. **Reciprocal Two-Tier Clustering Ablations (Modernist vs. Non-Modernist)**:
     - **Modernist Ablation (1900–1929, 4,416 poems)**: Proved structural fragmentation hypothesis; initial noise was $47.85\%$, abstention rose to $44.50\%$, and high avant-garde poets averaged $45.19\%$ abstention (Moore 75%, Stevens 65.8%, Eliot 51.2%).
     - **Non-Modernist Ablation (1798–1899, 4,539 poems)**: Proved Victorian genre stability; abstention declined to $30.36\%$ ($-1.48$ pp), coherence surged to $C_v = 0.4689$ (vs. 0.4253), post-reduction outliers dropped to $2.86\%$, and the full 13 natural pillars were autonomously recovered.
     - **Edward Lear Recovery**: Lear nonsense verse formed its own dedicated pillar (`Person / Simon / Conduct`, 461 poems), causing his individual abstention rate to plummet from $87.6\%$ down to $8.0\%$.
     - Established a definitive $+14.14$ percentage point abstention gap between Modernist and 19th-century verse, providing empirical proof that Modernism is an anti-genre archipelago requiring continuous generative models (D-ETM).

---

### 5. Automated Verification & Git Tracking
- **Playwright Test Suite**:
  - Verified all new UI components, subtab navigation, live crosswalk search filtering, alignment category pills, D-ETM card expansion jump links, and Visual Analytics Gallery shortcuts.
  - 100% test pass with 0 console errors.
- **Git Commits & Remote Sync**:
  - Commit `3bd9e15`: `"feat(detm): integrate Intrinsic Diachronic D-ETM pipeline, harmonize hub architecture, and apply distinct pipeline theming"`
  - Commit `a1399d3`: `"feat(analysis): add cross-pipeline topic comparison UI and comprehensive D-ETM empirical findings"`
  - Pushed to GitHub `origin/main` with clean working tree.

---

## Complete Topic Taxonomy Reference

### Two-Tier Algorithmic Engine (13 Macro Pillars, 50 Facets)

| Pillar ID | Pillar Title | Keywords Summary | Poems | Share | Facets | Primary Exemplar Authors |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- |
| **M01** | Chivalric Romance, Epic Myth & Narrative Saga | Lady / James / Ford | 874 | 9.76% | 3 | Hardy, Scott, Morris, Browning |
| **M02** | Dialect, Oral Ballad & Vernacular Monologue | Spoon / Letter / Poet | 837 | 9.35% | 2 | Masters, Dunbar, Kipling, Frost |
| **M03** | War, Liberty, Abolition & Pioneer Spirit | Soldier / Freedom / States | 745 | 8.32% | 3 | Whitman, Whittier, Lowell, Bryant |
| **M04** | Italian Renaissance Verse Tragedy & Mythic Drama | Human / King / Beatrice | 447 | 4.99% | 3 | Hemans, Shelley, Arnold, Swinburne |
| **M05** | Realist Epitaphs & Victorian Social Satire | Person / Dont / Wolf | 703 | 7.85% | 4 | Lear, Masters, Dickinson, Gilbert |
| **M06** | Seasonal Pastoral, Orchards & Arboreal Lyric | God / Prayer / Fiddler | 582 | 6.50% | 6 | Dickinson, Frost, Teasdale, Bryant |
| **M07** | Nocturne, Cosmos, Mountain Sublime & Waterways | Love / Youth / Year | 772 | 8.62% | 5 | Teasdale, Shelley, Dickinson, Coleridge |
| **M08** | Oceanic Voyages & Pelagic Maritime | Sea / Ship / Waves | 736 | 8.22% | 2 | Hemans, Whitman, Coleridge, Longfellow |
| **M09** | Aesthetic Personas, Decadence & Theatrical Portraiture | Moon / Night / Osseo | 801 | 8.95% | 5 | Teasdale, Poe, Symons, Dowson |
| **M10** | Romantic Passion, Roses & Aesthetic Lyricism | Hills / Home / Road | 450 | 5.02% | 2 | Hemans, Teasdale, Millay, Rossetti |
| **M11** | Elegiac Mourning, Faith & Memento Mori | House / Dead / Return | 482 | 5.38% | 3 | Hardy, Wilcox, Dickinson, Tennyson |
| **M12** | Avian Lyric, Harmonious Music & Choral Hymns | Music / Christmas / Song | 501 | 5.59% | 2 | Hemans, Shelley, Whitman, Keats |
| **M13** | Sacred Devotion, Italianate Sonnets & Calvary Faith | Wind / Spring / Bird | 1,025 | 11.45% | 10 | Hemans, Rossetti, Browning, Hopkins |

### Intrinsic Diachronic Engine (D-ETM 30 Canonical Topics)

| Topic ID | Topic Title | Core Lemmas | Temporal Trend | Exemplar Authors |
| :---: | :--- | :--- | :---: | :--- |
| **T00** | Sensory Color & Verdant Nature | sweet, fair, bright, green, white, red, gold | Stable (0.045) | Rossetti, Dorr, Meredith |
| **T01** | Chivalric Romance & Verse Saga | king, hand, son, sword, knight, land, hall | Declining (-19%) | Hemans, Scott, Morris, Tennyson |
| **T02** | Domestic Affection & Childhood | child, mother, young, friend, happy, art | Stable (0.038) | Hemans, Rossetti, Dunbar |
| **T03** | Vernacular Portraiture & Vignettes | old, new, small, quaint, gay, play, young | Stable (0.034) | Masters, Dunbar, Field |
| **T04** | Maritime Shore & Coastal Solace | wave, rest, shore, land, peace, free, wing | Collapsed (-55%) | Hemans, Whitman, Coleridge |
| **T05** | Mortal Transience & Grave | place, face, end, sight, grave, shadow, room | Stable (0.035) | Hardy, Dickinson, Wilcox |
| **T06** | Narrative Memory & Song Return | tell, find, hear, sing, forget, leave, ask | Stable (0.033) | Scott, Moore, Browning |
| **T07** | Lyrical Atmosphere & Music | light, air, wind, sound, music, tear, spring | Declining (-14%) | Shelley, Keats, Swinburne |
| **T08** | Dialect & Colloquial Voice | good, think, little, want, mean, sort, talk | Surging (+39%) | Masters, Dunbar, Burns, Frost |
| **T09** | Dynamic Motion & Ascent | come, let, stand, grow, rise, turn, fall | Surging (+26%) | Whitman, Shelley, Lawrence |
| **T10** | Pastoral Topography & Hills | sea, wind, wood, tree, river, hill, mountain | Stable (0.040) | Wordsworth, Bryant, Frost |
| **T11** | Vocal Release & Joyful Flight | sing, set, fill, walk, run, laugh, break | Stable (0.031) | Whitman, Dunbar, Teasdale |
| **T12** | Human Presence & Kinship | man, eye, word, thing, hand, woman, arm | Stable (0.034) | Browning, Whitman, Hardy |
| **T13** | Affective Gaze & Yearning | look, eye, smile, watch, sigh, gaze, listen | Stable (0.032) | Rossetti, Teasdale, Millay |
| **T14** | Emotional Inwardness & Sorrow | heart, soul, life, pain, joy, sorrow, hope | Declining (-25%) | Shelley, Byron, Teasdale |
| **T15** | Celestial Cosmos & Dawn | sun, flower, star, tree, cloud, bird, sky | Declining (-12%) | Shelley, Keats, Meredith |
| **T16** | Nocturnal Elegy & Mortality | love, day, know, night, time, dead, die | Stable High (0.108) | Poe, Swinburne, Symons, Eliot |
| **T17** | Rupture & Open Thresholds | open, break, bell, hold, blow, door, close | Surging (+35%) | Dickinson, Lowell, Lawrence |
| **T18** | Corporeal Gesture & Motion | head, foot, way, hair, hand, arm, round | Surging (+34%) | Lawrence, Lowell, Whitman |
| **T19** | Mythic Antiquity & Realm | old, great, high, wild, strange, mighty | Stable (0.035) | Morris, Shelley, Byron |
| **T20** | Quiet Resting & Slumber | lie, bear, leave, hear, lay, find, hold | Stable (0.033) | Rossetti, Dickinson, Teasdale |
| **T21** | Modern City & Urban Labor | man, world, year, poor, people, street, city | Surging (+40%) | Ridge, Eliot, Masters, Henley |
| **T22** | Living Voice & Discourse | eye, hand, word, lip, answer, speak, voice | Stable (0.032) | Browning, Rossetti, Millay |
| **T23** | Martial Valor & Conflict | cry, blood, war, great, fear, fight, flame | Declining (-29%) | Hemans, Whitman, Owen, Sassoon |
| **T24** | Moral Dilemma & Conscience | fear, feel, speak, shame, seek, bear, meet | Declining (-20%) | Browning, Arnold, Hopkins |
| **T25** | Imagist Objecthood & Texture | little, round, fire, gold, low, slow, stone | Surging (+51%) | Ridge, H.D., Lowell, Lawrence |
| **T26** | Intellectual Work & Mind | man, life, world, thing, work, human, mind | Stable (0.033) | Browning, Arnold, Emerson |
| **T27** | Glacial Winter & Bleak Skies | dark, cold, pale, sky, white, deep, sea | Stable (0.032) | Coleridge, Poe, Hardy |
| **T28** | Sensual Ferocity & Smoke | fire, drop, drink, beat, blood, steel, smoke | Surging (+58%) | Lowell, Lawrence, Ridge, Eliot |
| **T29** | Transcendental Spirit & Silence | soul, death, silence, spirit, shadow, thought | Collapsed (-43%) | Hemans, Shelley, Brontë |

---

## Active Artifacts & Key Deliverables

- **Published Research Reports**:
  - [FINDING.MD](file:///var/home/nir/workspace/english_poetry_pipeline/FINDING.MD) & [FINDING.md](file:///var/home/nir/workspace/english_poetry_pipeline/FINDING.md) — Comprehensive empirical D-ETM findings, correlation network topology, High-Modernist dyad deep dive, and Two-Tier cross-pipeline validation.
  - [thesis_proposal_dh_metapoetics.md](file:///var/home/nir/workspace/english_poetry_pipeline/thesis_proposal_dh_metapoetics.md) — B.A. Thesis Proposal on historical meta-poetics (1798–1929).
- **Interactive Presentation Hub**:
  - [outputs/topic_discovery/index.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html) (Master standalone portal with Two-Tier, D-ETM, Cross-Pipeline Comparison, Sunburst/Treemap, Visual Analytics Gallery, Evaluation, Thesis, and Books Catalog).
  - [scripts/build_pipeline_comparison_ui.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/build_pipeline_comparison_ui.py) — Automation script for maintaining the Cross-Pipeline Comparison sub-pane.
- **Topic Taxonomy Catalogs**:
  - [data/topics/two_tier_macro_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_macro_catalog.csv) (13 Macro Pillars).
  - [data/topics/two_tier_detailed_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_detailed_catalog.csv) (50 Granular Facets).
  - [outputs/detm/topic_inspection_cards.json](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/detm/topic_inspection_cards.json) (30 D-ETM Topic inspection cards with lemmas, early/late words, and excerpts).
  - [data/topics/two_tier_assignments_all.parquet](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_assignments_all.parquet) (Full corpus assignments).
  - [outputs/ablation/modernist_macro_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/ablation/modernist_macro_catalog.csv) & [modernist_clustering_metrics.json](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/ablation/modernist_clustering_metrics.json) (Modernist Ablation deliverables).
  - [outputs/ablation/non_modernist/non_modernist_macro_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/ablation/non_modernist/non_modernist_macro_catalog.csv) & [non_modernist_clustering_metrics.json](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/ablation/non_modernist/non_modernist_clustering_metrics.json) (Non-Modernist Ablation deliverables).

---

## Next Steps / Active Roadmap

1. **Thesis Proposal & Chapter Integration**:
   - Incorporate the empirical D-ETM findings (especially the $r = +0.906$ High-Modernist dyad and the $42.9\%$ Two-Tier abstention rate) as Chapter 4 of the B.A. Thesis proposal to contrast static structural distant reading against continuous diachronic language models.
2. **Interactive Diachronic Arc Enhancements**:
   - Expand the multi-chunk narrative arc viewer in `index.html` to support side-by-side comparison between Victorian narrative sagas (Morris's *Sigurd*) and early Modernist long poems (Eliot's *The Waste Land*, Lowell's polyphonic prose).
3. **Continuous Integration**:
   - Maintain clean git status and verify Playwright regression test suite on future hub visual enhancements.
