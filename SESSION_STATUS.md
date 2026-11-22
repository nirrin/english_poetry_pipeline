# Session Status — 2026-11-21/22 (Updated)

## Current Objective

Execute, validate, document, and present the **Two-Tier Topic Discovery Architecture** across the historical English poetry corpus (`data/corpus/parsed_poems.parquet`, 8,955 poems, 89 authors, 1798–1929) upgraded with **Jina-v3 8k Long-Context Embeddings (`jinaai/jina-embeddings-v3`)**, adopting **Centered Average Linkage**, yielding **13 natural emergent macro pillars**, **50 granular facets**, **Qwen2.5-14B remote GPU scholarly titling & evaluation**, **10 multi-perspective visual analytics**, an **interactive single-file zero-dependency presentation hub (`index.html`) with selectable historical eras**, and conduct deep empirical investigations into **temporal dynamics, political shocks, secularization, era separability, and meta-poetics**, formalized as an **Advanced B.A. Thesis Proposal in Digital Humanities**.

---

## Completed in this Session (2026-11-21 to 2026-11-22)

### 1. Interactive Era Selection in Corpus Composition Streamgraph
- **Feature Implemented**: Upgraded [scripts/36_generate_temporal_html.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/36_generate_temporal_html.py) to enable interactive filtering by canonical literary eras:
  - **All Eras (1798–1929)**: Full longitudinal timeline (14 decades, 8,955 poems).
  - **Romantic Era (1790s–1830s)**: 5 decades, 1,017 poems.
  - **Early & Mid-Victorian (1840s–1870s)**: 4 decades, 1,611 poems.
  - **Late Victorian & Decadent (1880s–1900s)**: 3 decades, 2,409 poems.
  - **Early Modernism (1910s–1920s)**: 2 decades, 3,918 poems.
- **Dynamic Chart Rescaling**:
  - The X-axis grid lines, decade text labels, vertical scrubber guide, and stacked Bézier paths dynamically rescale to the selected era's decade subset.
  - Streamgraph title and descriptive subtitle dynamically update with era metadata.
  - Interactive controls provided:
    - Top Eras Timeline Ribbon (`#erasRibbon .era-pill`): Clickable pills with glowing active borders, count badges, and hover effects.
    - Dedicated Streamgraph Toolbar (`#streamEraBtnGroup`): Button group with active states and a dynamic `↺ Reset Full Timeline` button (`#streamEraResetBtn`).
    - Toggle Deselect: Clicking an already active era toggles back to the full 14-decade timeline.
- **Regenerated Applications & Verification**:
  - Re-compiled [outputs/topic_discovery/poetry_topics_over_time.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_topics_over_time.html) (375 KB) and mirrored to `data/topics/`.
  - Re-compiled [outputs/topic_discovery/index.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html) (11.57 MB, master zero-dependency hub).
  - Mirrored to `/var/home/nir/Downloads/english_poetry_index.html` for direct local viewing in Firefox.
  - End-to-end verified with Playwright across standalone and embedded iframe views; all 235 unit tests passed.

---

### 2. Longitudinal & Temporal Topic Dynamics Discoveries
Conducted comprehensive mathematical data mining across the 14-decade topic matrices ($N = 8,955$ poems):
- **The Escapism–Satire Polar Axis ($r = +0.830$)**:
  - Discovered that **M01 (*Chivalric Romance, Epic Myth & Narrative Saga*)** and **M05 (*Realist Epitaphs & Victorian Social Satire*)** are the most tightly correlated macro pair in the entire corpus ($r = +0.830$).
  - Peaked together during socioeconomic crises: the 1790s French Revolution panic (M1 = 21.7%, M5 = 34.8%) and the 1840s "Hungry Forties" industrial slump (M1 = 18.1%, M5 = 38.7%, together capturing **56.8%** of all 1840s poetry).
  - Both collapsed in the 1850s as national political struggle took center stage.
- **The Vernacular Displacement of Romantic Passion ($r = -0.541$)**:
  - **M10 (*Romantic Passion, Roses & Aesthetic Lyricism*)** peaked in the 1820s at 15.3% ($3.05\times$ lift; Keats, Shelley, Byron) before suffering an irreversible $78\%$ decline into the 1920s (3.3%).
  - Inversely, **M02 (*Dialect, Oral Ballad & Vernacular Monologue*)** rose from near-extinction in the 1820s (0.72%) to define Modernist democratic speech (12.5% in the 1920s: Masters, Frost, Cullen).
- **The 1850s Abolition & Civil War Shock**:
  - **M03 (*War, Liberty, Abolition & Pioneer Spirit*)** surged from $0.98\%$ in the 1840s to **21.62%** in the 1850s ($2.60\times$ lift; Whitman’s *Leaves of Grass*, abolitionist crisis, Crimea).
  - In response, **M13 (*Sacred Devotion*) crashed** from $21.3\%$ (1830s Oxford Movement) to its historical nadir of **3.47%** in the 1850s.
- **Altar vs. Orchard Antagonism ($r = -0.669$)**:
  - Strong inverse correlation between **M13 (*Sacred Devotion*)** and **M06 (*Seasonal Pastoral*)**. When institutional church devotion surged, nature pastoral receded; when nature poetry surged, devotional verse receded.
- **Fin-de-Siècle Nocturnal Drift (1880s–1900s)**:
  - Strong secular growth of **M07 (*Nocturne, Cosmos & Sublime*, $\rho = +0.741$)** and **M09 (*Aesthetic Personas & Decadence*, $\rho = +0.670$)**, marking a retreat from Victorian moral certainty into nocturnal and pelagic liminality.
- **WWI to 1920s Realignment**:
  - Post-WWI collapse of patriotic war verse (M03 dropped $-2.62\%$ to an all-time low of $3.3\%$) and wartime elegies (M11 down $-2.01\%$), replaced by introspective cosmic contemplation (M07 up $+3.11\%$) and vernacular monologues (M02 up $+0.78\%$).

---

### 3. Quantitative Investigations: Political Events & Religious Representation

#### Political Events & Poetic Lexicon:
- Established a four-tier classification across the 8,955 poems:
  - **Tier 1 (Directly Political & Martial)**: **9.3% (830 poems)** centered on M03 (War, Liberty, Abolition). (15.6% when including secondary assignments).
  - **Tier 2 (Socio-Political, Class Satire & Vernacular)**: **21.7% (1,944 poems)** in M02, M04, M05. Combined Tiers 1+2 = **31.0% (2,774 poems)** primarily anchored in public/civic life.
  - **Tier 3 (Lyric with Political Tropes)**: **14.2% (1,268 poems)** of nature, sea, or mourning poems utilizing civic/political vocabulary.
  - **Tier 4 (Strictly Apolitical Core)**: **54.9% (4,913 poems)** devoted to timeless pastoral, liturgical devotion, and romance.
- **Crisis Saturation**: In geopolitical crisis decades (1800s Napoleonic wars, 1810s Waterloo aftermath, 1850s Sectional crisis), **50% to 72%** of all poems contained explicit political/civic vocabulary.

#### Religious Representation & The Secularization Trajectory:
- **M13 (*Sacred Devotion, Italianate Sonnets & Calvary Faith*)** is the single largest thematic pillar in the entire corpus: **1,025 poems (11.45% primary, 19.83% primary+secondary)**.
- **Lexical Penetration**: 58.6% of the corpus contains spiritual/theological lexicon; 31.5% contains explicit orthodox Christian vocabulary; 10.5% contains vocabulary of doubt and crisis of faith.
- **The Empirical Ebb of Faith**:
  - Combined religious vocabulary dropped from **85%–92%** in the Romantic era (1790s–1820s) to **42.0%** in the 1920s (halved).
  - Explicit Christian vocabulary fell from **49.3%** in the 1870s to **21.3%** in the 1920s (a 57% collapse).
  - Victorian Doubt peaked at **17.4%** in the 1880s following the Darwinian/evolutionary crisis of faith.

---

### 4. Computational Periodization & Era Separability
- Tested whether literary eras (Romantic, Victorian, Modernist) can be distinguished purely from topic probability vectors:
  - Highly statistically significant ($\chi^2 = 549.9, p < 10^{-100}$, Cramér's V = 0.1752).
  - Jensen-Shannon Distances: Romantic vs. Modernism = **0.2405** (greatest divergence), Romantic vs. Victorian = 0.1890, Victorian vs. Modernism = **0.1139** (closest pair).
  - Machine learning benchmark: Topic features alone achieve **47.2% classification accuracy** (vs. 33.3% random baseline) with **63% recall** on Romantic poems.
  - Limits of topic selection: Persistent archetypes (M13 Sacred Devotion, M08 Oceanic Voyages) persist across all eras, demonstrating that formal prosody (free verse vs. meter) must complement topic modeling to achieve full period separation.

---

### 5. Facet-Level Volatility Analysis (50 Facets)
- **Top Most Variable Facets**:
  - **Facet 15 (*Old Man Satire*, in M05)**: $CV = 2.19$, Swing = $46.08\%$ (rose from $0.0\%$ in 1810s to $46.08\%$ in the 1840s with Lear's *Nonsense*).
  - **Facet 41 (*American Patriotism*, in M03)**: $CV = 1.94$, Swing = $14.67\%$ (spiked in 1850s with Whitman's *Leaves of Grass*).
  - **Facet 17 (*Mythic Revolt*, in M04)**: $CV = 1.93$, Swing = $24.00\%$ (peaked in 1810s with Byron and Keats).
  - **Facet 05 (*Folk Dialect & Liberty*, in M03)**: $CV = 1.24$, Swing = $14.86\%$ (peaked in 1880s with post-Civil War abolition memorialization by Whittier).
- **Top Least Variable Facets (The "Invariant Archetypes")**:
  - **Facet 09 (*Lady Praise & Courtship*, in M01)**: Lowest $CV = 0.43$, active in 13/14 decades, mean $3.36\%$.
  - **Facet 12 (*Divine Admonition*, in M06)**: $CV = 0.48$, active in **14/14 decades (100% continuity)**, mean $2.72\%$.
  - **Facet 32 (*Maritime Shore*, in M08)**: $CV = 0.53$, active in 13/14 decades.
  - **Facet 28 (*Sleeping Solace*, in M09)**: $CV = 0.59$, active in 13/14 decades.
  - **Facet 16 (*Maritime Piloting*, in M08)**: $CV = 0.62$, active in **14/14 decades (100% continuity)**.
- **Cross-Macro Facet Synchronies**:
  - **$r = +0.978$**: Facet 17 (*Mythic Revolt*, M04) $\longleftrightarrow$ Facet 29 (*Poet’s Artisan*, M02) (The Romantic Rebel-Artisan fusion).
  - **$r = +0.797$**: Facet 23 (*Spoon River Epitaphs*, M02) $\longleftrightarrow$ Facet 46 (*Eulogic Desolation*, M11) (The 1910s Transatlantic Graveyard synchrony).
  - **$r = +0.793$**: Facet 22 (*Woodland Devotion*, M13) $\longleftrightarrow$ Facet 32 (*Whitmanesque Comradeship*, M08) (The American Forest & Shoreline synthesis).
- **Lead-Lag Transitions**:
  - Facet 15 (*Old Man Satire* in decade $t$) predicts Facet 41 (*American Patriotism* in decade $t+1$) with **$r = +0.948$** (domestic satirical exhaustion paving the way for outward nation-building).

---

### 6. Meta-Poetic Theme Deep Dive & B.A. Thesis Proposal
- **Empirical Findings on Meta-Poetics**:
  - 13.84% of corpus (1,239 poems) explicitly features meta-poetic craft terms; 27.74% (2,484 poems) features lyrical self-reference (*song, singing*).
  - **The Bardic Collapse**: Classical/Romantic tropes (*muse, lyre, lute, bard, poesy*) dropped by $78\%$ ($18.3\% \to 3.9\%$).
  - **The Craft Inversion**: Technical craft tropes (*poet, poem, verse, rhyme, meter, stanza*) overtook bardic inspiration, reaching a **2:1 ratio** in the Victorian and Modernist eras.
  - Overall meta-poetry peaked in the Romantic era (24.8% of poems, spiking to 68% in the 1810s), then declined to its nadir in Modernism (10.1%), shifting from celebratory glorification to ironic skepticism of language.
- **Taxonomy Mapping (Macros, Sub-Macros, Facets)**:
  - **Facet 29 (*Poet’s Artisan / Vernacular Monologue & Self-Reflection*)**: Under **M02 / Sub-Macro M1.C**; dedicated cluster for authorial labor, verse writing, and literary letters (157 poems: Whitman, Yeats, Shelley, Pound, Moore, Keats).
  - **Facet 18 (*Harmonious Choral Lyric / Music & Lyre*)**: Under **M12 / Sub-Macro M12.C**; musical/bardic meta-poetry (114 poems: Whitman, Dunbar, Keats, Hemans).
  - **Facet 04 (*Romantic Birdsong & Avian Odes*)**: Under **M12 / Sub-Macro M12.A**; the nightingale and skylark as immortal alter-egos of the poet (Shelley, Keats).
  - **Macro M02** (technical artisan), **M12** (transcendental song/lyre), and **M09** (aesthetic/theatrical mask).
- **Formal Academic Deliverable**:
  - Authored and pushed [thesis_proposal_dh_metapoetics.md](file:///var/home/nir/workspace/english_poetry_pipeline/thesis_proposal_dh_metapoetics.md) (mirrored in brain artifact directory).
  - Formulates research questions, 16-week timeline, 6-chapter outline (~28–32 pages), theoretical frameworks (Moretti, Underwood, Bode, Abrams), dual distant/close reading methodology, and interactive deliverable.
  - Git commit: `329476a` pushed to GitHub `origin main`. All 235 unit tests passing.

---

### 7. Bibliographic Metadata Verification & Poem-Level Publication Years
- **Problem Resolved**: Corrected publication year anomalies across Gutenberg collections (reprints, posthumous editions, school anthologies, and multi-year range strings) and decoupled book-level publication from individual poem public debuts.
- **22 Audited Book Collections**:
  - Corrected posthumous/reprint years to verified first editions (e.g., Robert Browning 1845 & 1842 instead of 1898/1899; Matthew Arnold 1853 instead of 1905; Edgar Allan Poe 1827 instead of 1900; Percy Bysshe Shelley 1810 instead of 1914; Paul Laurence Dunbar 1893 instead of 1913; Oscar Wilde 1881 instead of 1908; Thomas Hood 1825 instead of 1870; George Meredith 1851 instead of 1912; Eugene Field 1889 instead of 1904; Henry Timrod 1860 instead of 1873; John Greenleaf Whittier 1837 & 1831 instead of 1888; William Cullen Bryant 1821 instead of 1832; Felicia Hemans 1808 instead of 1828; William Ernest Henley 1888 instead of 1898; Ezra Pound 1921 instead of 1922).
  - Sanitized multi-year span strings into clean 4-digit years (e.g., Byron's *Childe Harold* `1812–1818` -> `1812`, *Don Juan* `1819–1824` -> `1819`, Tennyson's *Idylls of the King* `1859–1885` -> `1859`, Rossetti's *Goblin Market* `1862/1866` -> `1862`).
- **New `poem_first_publication_year` Column**:
  - Added to [data/corpus/parsed_poems.parquet](file:///var/home/nir/workspace/english_poetry_pipeline/data/corpus/parsed_poems.parquet) (8,955 rows, 8 columns: `gutenberg_id`, `title`, `author`, `country`, `first_publication_year`, `poem_title`, `poem_text`, `poem_first_publication_year`).
  - Added to [data/topics/two_tier_assignments_all.parquet](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_assignments_all.parquet) along with `poem_decade`.
  - Mapped **871 poems across 28 books** with distinct first publication dates:
    - Multi-installment epics: Tennyson's *Idylls of the King* (1859, 1862, 1869, 1871, 1872, 1873, 1885).
    - Composite editions: Christina Rossetti's *Goblin Market* (1862) vs. *The Prince's Progress* (1866).
    - Lifetime retrospective compilations: Poe (1827–1875), Dunbar (1896, 1899, 1903, 1905), Shelley (1812–1870), Hood (1826–1844), Wilde (1878–1898), Henley (1893, 1898), Field (1892, 1894).
    - In-text terminal dates: Whittier's Riverside editions (1808–1887).
    - Landmark periodical pre-publications: Frost (*The Road Not Taken* 1915, *Birches* 1915, *Fire and Ice* 1920), Eliot (*Prufrock*, *Portrait of a Lady*, *Preludes*, *Rhapsody* 1915), Tennyson (*The Charge of the Light Brigade* 1854), McCrae (*In Flanders Fields* 1915), Yeats (*Easter, 1916* 1916, *The Second Coming* 1920, *Leda and the Swan* 1924, *Sailing to Byzantium* 1927), Hughes (*The Negro Speaks of Rivers* 1921), Millay (*Renascence* 1912), Stevens (*Sunday Morning* 1915, *Anecdote of the Jar* 1919), McKay (*If We Must Die* 1919).
- **Pipeline Architecture Upgrades**:
  - Engineered [src/corpus/metadata_audit.py](file:///var/home/nir/workspace/english_poetry_pipeline/src/corpus/metadata_audit.py): Modular `AuthorResolver`, `BookYearAuditor`, `PoemYearExtractor`, and `PoetryVerificationPipeline` producing 100% exact reproduction with 0 diffs.
  - Upgraded [scripts/28_create_poems_parquet.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/28_create_poems_parquet.py) to automatically execute the verification pipeline and write the enriched 8-column schema with zstd compression.
  - Synchronized manifests: [manifests/corpus_B_broad_150.csv](file:///var/home/nir/workspace/english_poetry_pipeline/manifests/corpus_B_broad_150.csv) (22 fixes) and [manifests/corpus_A_canonical_100.csv](file:///var/home/nir/workspace/english_poetry_pipeline/manifests/corpus_A_canonical_100.csv) (10 fixes).
  - Synchronized [src/dates.py](file:///var/home/nir/workspace/english_poetry_pipeline/src/dates.py) with the 22 verified collections and landmark periodical dates.
  - Comprehensive unit test suite added: [tests/test_metadata_verification.py](file:///var/home/nir/workspace/english_poetry_pipeline/tests/test_metadata_verification.py) (8/8 passing; full suite 404/404 passing).
  - Archived reference guides in `docs/`: `AUTOMATED_VERIFICATION_PIPELINE_GUIDE.md`, `metadata_fixes.md`, and `poem_publication_year_updates.md`.

---

## Complete Macro Taxonomy Census (13 Natural Emergent Pillars)

| Pillar ID | Pillar Title | Keywords Summary | Poems | Share | Prior $\Pr(M)$ | Cohesion | Facets | Top Author Exemplars |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **M01** | Chivalric Romance, Epic Myth & Narrative Saga | Lady / James / Ford | 874 | 9.76% | 0.0867 | 0.8679 | 3 | Hardy, Scott, Morris, Browning |
| **M02** | Dialect, Oral Ballad & Vernacular Monologue | Spoon / Letter / Poet | 837 | 9.35% | 0.0853 | 0.8273 | 2 | Masters, Dunbar, Kipling, Frost |
| **M03** | War, Liberty, Abolition & Pioneer Spirit | Soldier / Freedom / States | 745 | 8.32% | 0.0819 | 0.8217 | 3 | Whitman, Whittier, Lowell, Bryant |
| **M04** | Italian Renaissance Verse Tragedy & Mythic Drama | Human / King / Beatrice | 447 | 4.99% | 0.0645 | 0.8503 | 3 | Hemans, Shelley, Arnold, Swinburne |
| **M05** | Realist Epitaphs & Victorian Social Satire | Person / Dont / Wolf | 703 | 7.85% | 0.0764 | 0.8121 | 4 | Lear, Masters, Dickinson, Gilbert |
| **M06** | Seasonal Pastoral, Orchards & Arboreal Lyric | God / Prayer / Fiddler | 582 | 6.50% | 0.0702 | 0.8358 | 6 | Dickinson, Frost, Teasdale, Bryant |
| **M07** | Nocturne, Cosmos, Mountain Sublime & Waterways | Love / Youth / Year | 772 | 8.62% | 0.0799 | 0.8296 | 5 | Teasdale, Shelley, Dickinson, Coleridge |
| **M08** | Oceanic Voyages & Pelagic Maritime | Sea / Ship / Waves | 736 | 8.22% | 0.0832 | 0.9110 | 2 | Hemans, Whitman, Coleridge, Longfellow |
| **M09** | Aesthetic Personas, Decadence & Theatrical Portraiture | Moon / Night / Osseo | 801 | 8.95% | 0.0822 | 0.8133 | 5 | Teasdale, Poe, Symons, Dowson |
| **M10** | Romantic Passion, Roses & Aesthetic Lyricism | Hills / Home / Road | 450 | 5.02% | 0.0655 | 0.8635 | 2 | Hemans, Teasdale, Millay, Rossetti |
| **M11** | Elegiac Mourning, Faith & Memento Mori | House / Dead / Return | 482 | 5.38% | 0.0667 | 0.8281 | 3 | Hardy, Wilcox, Dickinson, Tennyson |
| **M12** | Avian Lyric, Harmonious Music & Choral Hymns | Music / Christmas / Song | 501 | 5.59% | 0.0670 | 0.8337 | 2 | Hemans, Shelley, Whitman, Keats |
| **M13** | Sacred Devotion, Italianate Sonnets & Calvary Faith | Wind / Spring / Bird | 1,025 | 11.45% | 0.0907 | 0.7982 | 10 | Hemans, Rossetti, Browning, Hopkins |

---

### 4. Corpus Metadata & Poem First Publication Year Verification Pipeline
- **Parquet Schema & Verification Upgrade**:
  - Ingested verified metadata from `/var/home/nir/Downloads/pp/po/` into [data/corpus/parsed_poems.parquet](file:///var/home/nir/workspace/english_poetry_pipeline/data/corpus/parsed_poems.parquet) (8,955 poems, 8 columns with zstd compression).
  - Added new column `poem_first_publication_year` populated for 871 poems across 28 landmark collections (with 8,084 falling back to book publication year).
  - Synchronized topic assignments [data/topics/two_tier_assignments_all.parquet](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_assignments_all.parquet) and CSV with `poem_first_publication_year` and `poem_decade`.
- **Automated Verification Pipeline**:
  - Created [src/corpus/metadata_audit.py](file:///var/home/nir/workspace/english_poetry_pipeline/src/corpus/metadata_audit.py) (`PoetryVerificationPipeline`) achieving 100% exact reproduction across all 8,955 poems (0 diffs).
  - Corrected 22 books with reprint/posthumous/range year defects in manifests [manifests/corpus_B_broad_150.csv](file:///var/home/nir/workspace/english_poetry_pipeline/manifests/corpus_B_broad_150.csv) and [manifests/corpus_A_canonical_100.csv](file:///var/home/nir/workspace/english_poetry_pipeline/manifests/corpus_A_canonical_100.csv).
  - Updated [scripts/28_create_poems_parquet.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/28_create_poems_parquet.py) to run the automated verification pipeline before emitting Parquet.
  - Added [tests/test_metadata_verification.py](file:///var/home/nir/workspace/english_poetry_pipeline/tests/test_metadata_verification.py) with 8 dedicated tests (full test suite passes 404/404).

---

### 5. Methodology & Language Scholarly Review
- **Editorial Improvements** based on [methodology_language_review.md](file:///var/home/nir/Downloads/methodology_language_review.md):
  - **Phase 1 (Apparatus Cleansing)**: Replaced set difference $\mathcal{T} \setminus \{ \dots \}$ with functional composition pipeline $\mathcal{T}_{\text{clean}} = (f_{\text{posthumous}} \circ f_{\text{markers}} \circ f_{\text{headers}} \circ f_{\text{bracketed}})(\mathcal{T})$ in MathML and LaTeX.
  - **Phase 2 (Semantic Vectorization)**: Removed consumer workstation hardware specs ("remote 16 GB RTX 5060 Ti GPU"); reframed compute acceleration to PyTorch native SDPA Flash Attention kernels.
  - **Phase 3 (UMAP & HDBSCAN)**: Replaced internal engineering tag "Alternative A" with scholarly formulation: *"Our two-tier discovery architecture resolves this trade-off by decoupling inductive facet clustering from macro agglomeration."*
  - **Phases 5–7 (Taxonomy Alignment)**: Replaced stale M0 references with canonical 1-based M1–M13 taxonomy, updated multi-label Whitman example to M8 (Oceanic) and M11 (Elegy), and ensured illustrative probability margin gap (< 0.08) satisfies its own classification rule.
  - **Phase 8 (Author Diversity Audit)**: Reconciled M1 figures with canonical Scott/Morris narrative romance data (874 poems, HHI 0.0314, $N_{\text{eff}} = 31.81$), converted internal indices to M1–M13, split Hirschman (1945) and Herfindahl (1950) into distinct bibliographic citations, and clarified longitudinal lift definition.
  - **Phase 9 (Stability & CV)**: Replaced hyperbolic claims ("proving authentic movements", "no overhaul required") with rigorous empirical terminology (*"demonstrating stability under systematic perturbation across independent author subsets"*, *"confirming exceptional topological invariance across independent subsamples"*).
  - **Phase 10 (Titling Engine)**: Stripped local LAN IP (`http://192.168.1.129:11434`), Docker commands, and "zero hallucination" superlatives; reframed as a locally hosted Qwen2.5-14B instance (Q4_K_M) with deterministic parameters and humanities expert review.
  - **Phase 11 (Visual Analytics)**: Standardized $d_{\text{cut}} = 0.61$ and $C_v$ notation, and clarified publication history of Hardy's *The Darkling Thrush* (*Poems of the Past and the Present*, 1901; first published in *The Graphic*, Dec. 1900).

---

### 6. Widescreen, Responsive Layout & Pan-Zoom Enhancements in `index.html`
- **UI/UX Fixes** based on [suggested_improvements.md](file:///var/home/nir/Downloads/suggested_improvements.md):
  - **Fix 1 (Full-Width Widescreen Utilization)**: Updated `.gallery-body` to `align-items: stretch;`, `.gallery-svg-panel` to `max-width: 100%; width: 100%;`, `.eval-wrapper` to `max-width: min(100%, 1800px);`, and `.books-wrapper` to `max-width: 100%;`, expanding usable chart area by +48% on 1080p and +110% on 1440p/4K.
  - **Fix 2 (Small Screen Reactivity < 1920px)**: Added smooth horizontal scrolling (`overflow-x: auto;`) with custom scrollbars on `.gallery-svg-panel`. Set `min-width: 1050px` for 2-column gallery layouts and `min-width: 1330px` for 3-column author radar layout, removing the destructive `@media (max-width: 1150px)` collapse to 1 column.
  - **Fix 3 (Dynamic Height & Flex Root)**: Replaced rigid 720px heights on `.svg-viewport`, `.gallery-legend-sidebar`, and `.gallery-author-sidebar` with dynamic `height: clamp(520px, calc(100vh - 250px), 1050px);`. Replaced `calc(100vh - 122px)` with `flex: 1; height: auto; min-height: 0;` on `.main-viewport` and `flex-shrink: 0;` on `.master-header`, preventing outer double-scrollbars on metric chip wrapping.
  - **Fix 4 (Fullscreen Sizing)**: Added `.gallery-svg-panel:fullscreen` styling expanding panels to 100vw × 100vh with 100% child heights and `overflow-y: auto`.
  - **Fix 5 (Pan-Zoom Auto-Fit)**: Added `fitToViewport()` to `SVGPanZoom` and wired it into `switchGalleryTab()`, `switchMainTab('gallery')`, and `window.addEventListener('resize')`.
  - **Fix 6 (Touch & Pinch-to-Zoom)**: Added two-finger pinch-to-zoom and pan gestures to `SVGPanZoom.initEvents()` with non-passive touch prevention (`{ passive: false }`).
  - **Fix 7 (Table & Strip Polish)**: Added `white-space: nowrap;` to `.books-table` columns (index, year, location, poem count) and `flex-wrap: nowrap; overflow-x: auto;` to `.metrics-strip`.
  - **Fix 8 (Images Format & Reactive Sizing)**:
    - *Format Preference*: SVGs preferred throughout all gallery visual panels and downloads; exported `poetry_corpus_semantic_map.svg` vector alongside 300 DPI PNG in [scripts/39_generate_semantic_landscape.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/39_generate_semantic_landscape.py).
    - *Normalization*: Embedded SVGs automatically normalized on embed in [scripts/44_generate_consolidated_hub_html.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/44_generate_consolidated_hub_html.py) (converting hardcoded Matplotlib `pt` dimensions to `width="100%" height="100%"` with `preserveAspectRatio="xMidYMid meet"`).
    - *Reactive Scale-Down*: Configured `.svg-stage svg` to `width: 100%; height: 100%; max-width: 100%; max-height: 100%; object-fit: contain;`, scaling large vector graphics reactively to fill any display resolution (1366×768 to 4K) without clipping or distortion.
    - *Space-Filling Geometry Fixes*:
      - Eliminated double-downscaling bug in `fitToViewport()` in [scripts/44_generate_consolidated_hub_html.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/44_generate_consolidated_hub_html.py) where SVG pixel viewBox coordinates divided container dimensions twice, shrinking SVGs to 46%–66% of container size. Setting `this.scale = 1.0` restored 100% viewport fit.
      - **Network Graph** ([scripts/31_generate_topic_hierarchy_svg.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/31_generate_topic_hierarchy_svg.py)): Upgraded to widescreen 2600×1500 (16:9 ratio), pulling node coordinates outward to fill the canvas.
      - **Trajectory Matrix** ([scripts/32_plot_macros_over_time.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/32_plot_macros_over_time.py)): Upgraded to widescreen 2400×1380 (16:9 ratio), expanding line charts and heatmap cells vertically and horizontally without letterboxing.
      - **Corpus Thematic Share Distribution Donut** ([scripts/33_plot_macro_pie_chart.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/33_plot_macro_pie_chart.py)): Transformed from a 1200×1200 square into a widescreen 2400×1380 2-panel dashboard (large centered donut on left with $R_{\text{out}}=450, R_{\text{in}}=265$; structured macro summary table card on right with colors, titles, keywords, counts, and $\Pr(M)$).
  - **Fix 9 (Author Radar Canonical Archetypes Table Outside Plot & Sidebar Profile)**:
    - *Radar Plot Refinement*: Removed `#author-focus-card` and in-graph text from [scripts/34_author_radar_and_polythematic.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/34_author_radar_and_polythematic.py), expanding the pure radar plot to 1100×980 ($R_{\max}=380$, 20% larger).
    - *Responsive HTML Profile Sidebar*: Moved the author focus profile (4 metric tiles + 13-macro bars) into a clean, dedicated HTML sidebar (`.gallery-author-profile-sidebar`).
    - *Interactive Table Component*: Extracted the Canonical Archetypes Comparison out of the pan-zoom SVG radar canvas into a dedicated, responsive HTML interactive table (`#archetypes-comparison-section`) placed cleanly beneath the radar layout.
    - *Full Non-Scaling Fidelity*: The archetypes comparison remains pinned, readable, and independent from the radar pan-zoom transform.
    - *Two-Way Interactivity*:
      - Clicking any archetype row (`Walt Whitman`, `Sara Teasdale`, `Paul Laurence Dunbar`, `Emily Dickinson`, `Percy Bysshe Shelley`, `Thomas Hardy`, `Edgar Lee Masters`, `Alfred, Lord Tennyson`) isolates and plots that author's trajectory in the radar chart and highlights the sidebar.
      - Hovering highlights the archetype polygon in the radar chart.
      - "4 Overlaid Archetypes" vs "All 8 Canonical Masters" filter tabs provided.
      - "↺ Compare All Archetypes" action button resets the radar to all 4 archetypes simultaneously.
- **Recompilation & Verification**:
  - Re-compiled [outputs/topic_discovery/poetry_topic_discovery_process.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_topic_discovery_process.html) (213 KB).
  - Re-rendered [outputs/topic_discovery/author_thematic_radars.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/author_thematic_radars.svg) and [outputs/topic_discovery/author_thematic_radars.png](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/author_thematic_radars.png) via [scripts/34_author_radar_and_polythematic.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/34_author_radar_and_polythematic.py).
  - Re-rendered [outputs/topic_discovery/poetry_corpus_semantic_map.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_corpus_semantic_map.svg) via [scripts/39_generate_semantic_landscape.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/39_generate_semantic_landscape.py).
  - Re-compiled [outputs/topic_discovery/index.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html) (11.61 MB, master zero-dependency hub).
  - Mirrored to [data/topics/index.html](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/index.html) and `/var/home/nir/Downloads/english_poetry_index.html`.
  - Playwright browser UI test passed (`scripts/scratch/test_browser_ui.py` 100% pass).
  - All 405 unit and integration tests passing (`405 passed in 87.0s`).
- **Complete Outputs Recreation via Remote Machine**:
  - Re-executed the batch scholarly query engine on the remote GPU machine (`http://192.168.1.129:11434`, Qwen2.5-14B), synthesizing 4,677 tokens across all 5 core research dimensions at 44.1 tokens/sec and saving the updated report to [outputs/topic_discovery/session_scholarly_query_report_qwen14b.md](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/session_scholarly_query_report_qwen14b.md).
  - Re-rendered all visual analytics, dashboards, and interactive standalone web tools:
    - Author thematic radars ([author_thematic_radars.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/author_thematic_radars.svg) & PNG)
    - Two-tier topic hierarchy network ([poetry_two_tier_topic_hierarchy.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_two_tier_topic_hierarchy.svg))
    - Macro trends over time ([macro_trends_over_time.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_trends_over_time.svg) & PNG)
    - Macro donut / pie distribution ([macro_pie_chart.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_pie_chart.svg) & PNG)
    - Interactive topic hierarchy web app ([poetry_topic_hierarchy.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_topic_hierarchy.html))
    - Interactive temporal dynamics web app ([poetry_topics_over_time.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_topics_over_time.html))
    - Hierarchical dendrogram ([poetry_hierarchical_dendrogram.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_hierarchical_dendrogram.svg) & PNG)
    - 2D Continuous Semantic Landscape ([poetry_corpus_semantic_map.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_corpus_semantic_map.html) & PNG)
    - Cosine similarity heatmap ([macro_similarity_heatmap.svg](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/macro_similarity_heatmap.svg) & PNG)
    - Radial sunburst & treemap ([poetry_sunburst_hierarchy.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_sunburst_hierarchy.html))
    - Topic discovery process explainer ([poetry_topic_discovery_process.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_topic_discovery_process.html))
    - Master consolidated research presentation portal ([index.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html), 11.57 MB zero-dependency hub mirrored to `/var/home/nir/Downloads/english_poetry_index.html`).
  - Full test suite verified with all 404 tests passing.

---

### 8. Interactive "Thesis" Tab in `index.html` & Four Quadrants Case Studies
- **Interactive Visualizations Tab Implemented**: Added a dedicated, 100% self-contained research tab titled **`Thesis`** (DH Capstone) in [outputs/topic_discovery/index.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html) (11.69 MB) based on [Poetry Reflecting on Poetry 1798 to 1929 Thesis Proposal.md](file:///var/home/nir/Downloads/Poetry%20Reflecting%20on%20Poetry%201798%20to%201929%20Thesis%20Proposal.md):
  - **Dynamic Longitudinal Trajectories Engine**:
    - Interactive SVG stage plotting Classical/Bardic ($\mathcal{L}_{\text{bard}}$: *muse, lyre, lute, bard, poesy*), Technical/Craft ($\mathcal{L}_{\text{craft}}$: *poet, poem, verse, rhyme, stanza, meter*), and Lyric Song ($\mathcal{L}_{\text{song}}$: *song, sing, singer*) across all 14 decades (1798–1929).
    - Multi-metric switcher: Poem-Level Prevalence (%) vs. Word-Normalized Frequency (per 1,000 words) vs. Craft-to-Bardic Frequency Ratio.
    - Live author-balancing toggle: Raw poem-weighted prevalence vs. Author-decade averaged prevalence (giving equal weight to each author in a decade).
    - Chronology toggle: Gutenberg collection first publication year vs. audited individual poem debut year.
    - Historical Era filter: All Eras (1798–1929), Romantic (1790s–1830s), Victorian (1840s–1900s), and Modernist (1910s–1920s).
    - Interactive decade scrubber with live metric readout cards.
  - **Side-by-Side Analytical Modules**:
    - *Absolute Trajectories ($1800\text{s}=100$)*: Visually proves that both vocabularies declined in absolute terms, but Bardic collapsed by 84% while Craft declined by ~59%, explaining why the ratio rises despite craft falling.
    - *Term-Level Disaggregation*: Dynamic census bars for 16 constituent tokens (*muse*, *lyre*, *lute*, *bard*, *minstrel*, *poesy* vs. *poet*, *poem*, *poetry*, *verse*, *rhyme*, *stanza*, *meter*).
    - *Topic Hierarchy Intersection*: Concentration of metapoetic verse in M02 (Dialect & Monologue / Facet 29), M12 (Avian Lyric & Music / Facets 18 & 04), and M09 (Aesthetic Personas).
  - **The Four Quadrants Case-Study Explorer (Selected Poems)**:
    - **Quadrant I (Hybrid Synthesis: High Bardic & High Craft)**: **John Keats — *"Specimen of an Induction to a Poem"*** (1817, 543 words, Facet 29: *Poet's Artisan*).
    - **Quadrant II (Pure Classical Bardism: High Bardic, Zero Craft)**: **Edgar Allan Poe — *"Israfel"*** (1827/1831, 272 words, Facet 4: *Music / Song / Lyre*).
    - **Quadrant III (Technical Artisanship & Modernist Skepticism: High Craft, Zero Bardic)**: **Marianne Moore — *"POETRY"*** (1921, 267 words, Facet 29: *Poet's Artisan*) with alternate toggle for **Walt Whitman — *"Poets to Come"*** (1855, 103 words).
    - **Quadrant IV (The Avian / Natural Surrogate Voice: High Song/Bird, Zero Bardic/Craft)**: **Percy Bysshe Shelley — *"TO A SKYLARK"*** (1820, 568 words, Macro M12).
    - Full in-situ formatted stanza reader with color-coded syntax token badges (`.hl-bard`, `.hl-craft`, `.hl-song`), line numbers, and theoretical analysis commentary.
- **Architecture & Verification**:
  - Implemented [src/thesis_tab.py](file:///var/home/nir/workspace/english_poetry_pipeline/src/thesis_tab.py) and CLI wrapper [scripts/48_generate_thesis_tab.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/48_generate_thesis_tab.py).
  - Integrated into [scripts/44_generate_consolidated_hub_html.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/44_generate_consolidated_hub_html.py).
  - Compiled and mirrored to [outputs/topic_discovery/index.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html) (11.69 MB), `data/topics/index.html`, and `/var/home/nir/Downloads/english_poetry_index.html`.
  - Added dedicated unit tests [tests/test_thesis_tab.py](file:///var/home/nir/workspace/english_poetry_pipeline/tests/test_thesis_tab.py) (3/3 passing).
  - Extended Playwright end-to-end browser test suite in [scripts/scratch/test_browser_ui.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/scratch/test_browser_ui.py) (100% pass across all stages and controls).
  - Full test suite passes: **408/408 tests** (407 pytest + Playwright).

---

## Active Artifacts & Key Deliverables

- **Thesis Proposal Document**:
  - [thesis_proposal_dh_metapoetics.md](file:///var/home/nir/workspace/english_poetry_pipeline/thesis_proposal_dh_metapoetics.md) (Workspace root)
  - Brain Artifact: `thesis_proposal_dh_metapoetics.md`
- **Interactive Presentation Hub**:
  - [outputs/topic_discovery/index.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html) (11.57 MB, master standalone portal with era selection)
  - [outputs/topic_discovery/poetry_topics_over_time.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_topics_over_time.html) (Standalone Streamgraph with era quick-filter toolbar)
  - Mirrored local download: `/var/home/nir/Downloads/english_poetry_index.html`
- **Topic Taxonomy Catalogs**:
  - [data/topics/two_tier_macro_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_macro_catalog.csv) (13 Macro Pillars)
  - [data/topics/two_tier_submacro_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_submacro_catalog.csv) (30 Sub-Macros)
  - [data/topics/two_tier_detailed_catalog.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_detailed_catalog.csv) (50 Granular Facets)
  - [data/topics/two_tier_assignments_all.parquet](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_assignments_all.parquet) (Full corpus assignments)

---

## Next Steps / Active Roadmap

1. **Thesis Chapter Drafting**:
   - Begin drafting Chapter 2 (Corpus Curation & Dictionary Verification) and Chapter 3 (Computational Distant Reading Figures).
2. **Dedicated Meta-Poetic Concordance Tool**:
   - Build a lightweight interactive sub-view in the hub allowing students/advisors to click any decade and view the exact meta-poetic stanzas highlighting Bardic vs. Craft terminology.
3. **Scheduled Cleanup of Inactive Files**:
   - When confirmed, remove legacy files cataloged in [DEAD.md](file:///var/home/nir/workspace/english_poetry_pipeline/DEAD.md).
