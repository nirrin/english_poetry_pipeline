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
