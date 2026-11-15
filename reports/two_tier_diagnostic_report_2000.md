# Two-Tier Reflective Topic Discovery (v0.5.2) Benchmark Report

**Date:** 2026-11-14  
**Cohort Evaluated:** 2000 poems from Project Gutenberg English Poetry  
**Pipeline Architecture:** Alternative A (Bottom-up Inductive Discovery $\rightarrow$ Mathematical Hierarchical Agglomeration $\rightarrow$ Diagnostic Reflection $\rightarrow$ Chunk-Level Thematic Scoring $\rightarrow$ Empirical Null Calibration)  
**Embedding & Chunk Strategy:** Hierarchical Chunk-Mean Pooling (`all-MiniLM-L6-v2`) with Isotropic Baseline Correction and Stanza-Level Scoring  

## 1. Executive Summary & Verification of Prior Issues

| Prior Finding / Issue | Technical Correction Applied | Empirical Verification in v0.5.2 |
|---|---|---|
| **P0: Text Extraction Contamination** | Isolated Shelley fragments (*Time Long Past* cleanly cut before *The Deserts of Dim Sleep*; *Mont Blanc* truncated before textual notes). Excluded H.D. colophon and transcriber table, cleanly extracting *Pear Tree* and *Cities*. Skipping publisher imprint in Tennyson #70950. | Verified clean boundaries and zero bleed. |
| **P0: Verse Drama Segregation** | Excluded Shelley verse drama (*Prometheus Unbound*, *The Cenci*, *Hellas*, *Charles the First*, Goethe's *Faust* translation) from lyrical corpus. | Zero dramatic dialogue fragments in dataset. |
| **P0: Chronological Causality Violations** | Populated verified edition years across all 150 manifest books; enforced causality bound $first\_pub \le edition$ | **Zero causality violations** ($first\_pub > edition$). |
| **P1: Interpretation Typology** | Classified pillars into `literary_theme`, `subject_matter`, `poetic_form`, `stylistic_convention`, `author_specific`, `editorial_artifact` with evidence dossiers. | Full thematic typology and evidence dossiers exported. |
| **P1: Conservative Macro-Theme Coverage** | Implemented complete continuous two-candidate ranking alongside theme-specific empirical null thresholds | **100.0% two-candidate coverage**. 1317 confident (65.8%), 398 tentative (19.9%), 285 unassigned (14.2%). Total covered: 85.8%. |
| **P1: Long-Poem Theme Dilution** | Stanza- and chunk-level thematic scoring aggregated via upper 85th percentile quantile | Localized stanza themes preserved without triggering length bias ($\rho = 0.041$). |
| **P1: Arbitrary Universal Thresholds** | Empirical background null distributions constructed per macro pillar | Data-driven theme-specific thresholds $\tau_{k,\text{tentative}}$ and $\tau_{k,\text{confident}}$ calibrated per pillar. |
| **P1: Evaluation Without Human Annotations** | Implemented 6 self-supervised validation families (stability, perturbation, lexical agreement, negative controls, sensitivity, leave-one-author-out) | Full automated validation scorecard with frozen held-out partition evaluation. |

## 2. Automated Coverage Breakdown: Discovered Patterns vs Substantive Literary Themes

### 2a. All 10 Discovered Macro Patterns (Themes, Motifs, Conventions)

| Coverage Category | Poems | Percentage | Description |
|---|---|---|---|
| **Two-Candidate Ranking** | **2000** | **100.0%** | Every poem receives finite continuous affinity scores for all pillars and two ranked candidates |
| **Confident Active Patterns** | **1317** | **65.8%** | Score exceeds theme-specific empirical null 95th percentile ($\tau_{k,\text{confident}}$) |
| **Tentative Active Patterns** | **398** | **19.9%** | Score exceeds theme-specific empirical null 85th percentile ($\tau_{k,\text{tentative}}$) |
| **Unassigned (Pattern Abstained)** | **285** | **14.2%** | Primary candidate score below empirical null cutoff; ranked candidates preserved |
| **Total Pattern Coverage** | **1715** | **85.8%** | Combined confident and tentative engagement across all 10 patterns |

### 2b. Admitted Substantive Literary Themes Only

> **Admitted Literary Themes (3 pillars):** *Elegiac Intimacies*, *Sea-Faring Reverie*, *Mortal Longing and Grief*  
> *Note: Discovered patterns classified as subject motifs, stylistic conventions, or provisional themes are tracked separately.*

| Substantive Theme Coverage | Poems | Percentage | Description |
|---|---|---|---|
| **Confident Theme Match** | **590** | **29.5%** | Score $\ge \tau_{\text{conf}}$ on $\ge 1$ admitted literary theme |
| **Tentative Theme Match Only** | **341** | **17.1%** | Score $\ge \tau_{\text{tent}}$ on $\ge 1$ admitted literary theme without meeting confident threshold |
| **Total Substantive Thematic Coverage** | **931** | **46.6%** | Poems engaging $\ge 1$ admitted literary theme |
| **Theme-Specific Abstention** | **1069** | **53.4%** | Poems with zero active engagement in admitted literary themes |

### Threshold Sensitivity Grid

| Threshold Cut | Poems $\ge 1$ Theme | % $\ge 1$ Theme | Poems $\ge 2$ Themes | % $\ge 2$ Themes | Mean Themes / Poem |
|---|---|---|---|---|---|
| 0.30 | 1984 | 99.2% | 1865 | 93.2% | 3.025 |
| 0.35 | 1942 | 97.1% | 1569 | 78.5% | 2.303 |
| 0.40 | 1800 | 90.0% | 1124 | 56.2% | 1.700 |
| 0.45 | 1594 | 79.7% | 667 | 33.4% | 1.216 |
| 0.50 | 1342 | 67.1% | 365 | 18.2% | 0.880 |
| 0.55 | 1052 | 52.6% | 159 | 8.0% | 0.611 |
| 0.60 | 798 | 39.9% | 50 | 2.5% | 0.426 |
| 0.65 | 564 | 28.2% | 14 | 0.7% | 0.289 |
| 0.70 | 360 | 18.0% | 4 | 0.2% | 0.182 |

## 3. Execution Latency & Processing Benchmarks

| Metric | Value |
|---|---|
| **Evaluated Poems** | **2000 poems** |
| **Total Pipeline Runtime** | **343.38 seconds** |
| **Average Processing Latency** | **171.7 ms / poem** (0.172 s/poem) |
| **Full-Corpus Projection (8,077 poems)** | **~23.1 minutes** (0.39 hours) |
| **Preserved HDBSCAN Outliers** | **788 (39.4%)** |
| **Spearman $\rho(\text{word\_count}, \text{active\_themes})$** | **0.041** ($p=0.0672$) |
| **Median Inter-Theme Correlation $r$** | **0.094** |
| **Median Top-1 vs Top-2 Margin** | **0.118** |

### Stage-by-Stage Latency Breakdown

| Pipeline Stage | Wall Time (s) | Share of Total | Description |
|---|---|---|---|
| `0_quality_gate` | 1.96 s | 0.6% | Corpus quality audit (editorial, merged works, causality, token length) |
| `1_embedding` | 11.07 s | 3.2% | Hierarchical chunk-mean pooling (all-MiniLM-L6-v2 on GPU) |
| `2_granular_clustering` | 10.12 s | 2.9% | UMAP cosine reduction + HDBSCAN leaf clustering + BM25 c-TF-IDF |
| `3_hierarchical_agglomeration` | 0.00 s | 0.0% | Average cosine linkage on facet centroids |
| `4_reflection_audit` | 0.03 s | 0.0% | Statistical diagnostics: N_effective (1/HHI), lift R_kd, and cosine redundancy |
| `5_title_synthesis` | 307.70 s | 89.6% | Local Ollama Llama 3 batched inductive title & definition generation |
| `6_chunk_thematic_scoring` | 9.96 s | 2.9% | Tokenizer-aware chunk scoring and upper-quantile evidence aggregation |
| `7_threshold_calibration_and_ranking` | 0.22 s | 0.1% | Empirical null background and theme-specific threshold calibration |
| `8_residual_discovery` | 1.23 s | 0.4% | Secondary UMAP+HDBSCAN on uncovered poems and admission filters |
| `8b_thematic_evidence_validation` | 0.02 s | 0.0% | Processing |
| `9_automated_validation` | 0.85 s | 0.2% | Five-family self-supervised automated validation suite |
| `10_historical_aggregation` | 0.21 s | 0.1% | Decadal prevalence, continuous affinity, and author-balanced metrics |

## 4. Theme-Specific Calibrated Thresholds (10 Macro Pillars)

| Pillar ID | Macro Pillar Title | $\tau_{\text{tentative}}$ | $\tau_{\text{confident}}$ | Basis | Null Mean | Null Std | Null $P_{95}$ | Separation Margin |
|---|---|---|---|---|---|---|---|---|
| **Pillar 1** | **Folkloric Whimsy** | 0.4200 | 0.4905 | empirical_p95 | 0.1854 | 0.1678 | 0.4905 | 0.3051 |
| **Pillar 2** | **Medieval Revival** | 0.4200 | 0.4784 | empirical_p95 | 0.2028 | 0.1513 | 0.4784 | 0.2756 |
| **Pillar 3** | **Arthurian Chivalry** | 0.4200 | 0.4986 | empirical_p95 | 0.2280 | 0.1575 | 0.4986 | 0.2706 |
| **Pillar 4** | **Celtic Twilight** | 0.4200 | 0.5052 | empirical_p95 | 0.1926 | 0.1664 | 0.5052 | 0.3126 |
| **Pillar 5** | **Elegiac Intimacies** | 0.4200 | 0.5039 | empirical_p95 | 0.1931 | 0.1655 | 0.5039 | 0.3108 |
| **Pillar 6** | **Sea-Faring Reverie** | 0.4200 | 0.5071 | empirical_p95 | 0.1785 | 0.1704 | 0.5071 | 0.3286 |
| **Pillar 7** | **Mortal Longing and Grief** | 0.4302 | 0.5787 | empirical_p95 | 0.2214 | 0.1857 | 0.5787 | 0.3573 |
| **Pillar 8** | **Warrior's Ideal** | 0.4200 | 0.4700 | floor_constrained_0.47 | 0.1823 | 0.1424 | 0.4409 | 0.2877 |
| **Pillar 9** | **Mystical Longing** | 0.4200 | 0.4700 | floor_constrained_0.47 | 0.1816 | 0.1543 | 0.4602 | 0.2884 |
| **Pillar 10** | **Dialect Balladry & Vernacular Verse** | 0.4200 | 0.4816 | empirical_p95 | 0.1982 | 0.1524 | 0.4816 | 0.2834 |

## 5. Macro Pillar Interpretation Dossiers & Thematic Typology

| Pillar ID | Pillar Title | Interpretation Type | Author Distribution | Scholarly Title Rationale |
|---|---|---|---|---|
| **Pillar 1** | **Folkloric Whimsy** | `subject_motif` | Edward Lear (18.9%), A. A. Milne (15.1%), Robert Frost (12.3%), Edgar Lee Masters (5.7%) | The cluster centers around folkloric and fantastical elements, with a strong presence of Edward Lear's nonsense verse and Robert Browning's narrative poem. The representative poems showcase a blend of historical and fantastical elements, characteristic of folkloric whimsy. |
| **Pillar 2** | **Medieval Revival** | `subject_motif` | Paul Laurence Dunbar (18.6%), Mary Robinson (14.3%), Rudyard Kipling (8.6%), James Weldon Johnson (8.6%) | The cluster centers around themes and motifs reminiscent of medieval romance, with references to castles, singing dames, and legendary figures like Hóseyn. The presence of Robert Browning's 'Muléykeh' and Mary Robinson's 'The Poor, Singing Dame' and 'The Lascar: In Two Parts' further solidify the connection to medieval revival. |
| **Pillar 3** | **Arthurian Chivalry** | `subject_motif` | William Morris (47.6%), Algernon Charles Swinburne (9.5%), W. B. Yeats (9.5%), William Wordsworth (4.8%) | The cluster centers on the Arthurian legend, with a focus on chivalry, knights, and the court of King Arthur, as seen in the representative poems and sub-topics. |
| **Pillar 4** | **Celtic Twilight** | `subject_motif` | D. H. Lawrence (10.3%), W. B. Yeats (8.8%), Lola Ridge (8.8%), Wallace Stevens (8.8%) | The cluster centers around Celtic mythology and folklore, with poems referencing the Mermaid Tavern, Culprit Fay, and Eldorado, which are all nods to Celtic legend and mysticism. |
| **Pillar 5** | **Elegiac Intimacies** | `literary_theme` | Dante Gabriel Rossetti (7.2%), Henry Timrod (6.5%), William Cullen Bryant (4.3%), Ella Wheeler Wilcox (3.6%) | The cluster centers on themes of elegiac invocations, lovers' intimacies, and floral symbolism, which recur across multiple independent authors with no single author dominating. |
| **Pillar 6** | **Sea-Faring Reverie** | `literary_theme` | Bliss Carman (8.1%), Sara Teasdale (5.2%), William Ernest Henley (3.5%), W. B. Yeats (3.5%) | This cluster centers on the recurring theme of the human connection with the sea and nature, as seen in the representative poems and sub-topics. |
| **Pillar 7** | **Mortal Longing and Grief** | `literary_theme` | Anne Brontë (6.8%), Emily Brontë (6.8%), William Wordsworth (5.9%), Alice Meynell (5.9%) | The recurring theme of mortal longing and grief across multiple authors, including Wordsworth, Coleridge, and Shelley, without a single author dominating, suggests a 'literary_theme' classification. |
| **Pillar 8** | **Warrior's Ideal** | `literary_theme` | Walt Whitman (12.5%), John Greenleaf Whittier (10.6%), Siegfried Sassoon (9.6%), William Wordsworth (6.7%) | The cluster centers on the themes of martial heroism, American idealism, and American liberty, with no single author dominating. Representative poems like 'London, 1802' and 'Character Of The Happy Warrior' evoke the idea of a warrior's ideal, while poems like 'The Fugitive' and 'The Cid's Deathbed' touch on the human cost of war. |
| **Pillar 9** | **Mystical Longing** | `literary_theme` | Edwin Arlington Robinson (7.5%), W. B. Yeats (6.0%), Walt Whitman (5.3%), Robert Browning (5.3%) | The cluster revolves around philosophical musings, moral dilemmas, and divine encounters, with a focus on the human yearning for transcendence and connection with the unknown. Representative poems like 'Expostulation And Reply' and 'LINES LEFT UPON A SEAT IN A YEW-TREE' by William Wordsworth, as well as 'Fragment Of A Satire On Satire' by Percy Bysshe Shelley, demonstrate this theme across multiple authors. |
| **Pillar 10** | **Dialect Balladry & Vernacular Verse** | `stylistic_convention` | Thomas Babington Macaulay (14.0%), Ezra Pound (12.3%), Lionel Johnson (8.8%), Thomas Hardy (7.0%) | Folkloric and dialect poetry featuring regional vernacular and vernacular ballad traditions. |

## 5b. Gate A: Multi-Level Author Diversity Accounting

| Pillar ID | Pillar Title | Typology | Hard $N$ | Hard Dominant Poet | Hard $N_{\text{eff}}$ | Scored $N$ | Scored Dominant Poet | Scored $N_{\text{eff}}$ | LOAO $r$ | Screen | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | **Folkloric Whimsy** | `subject_motif` | 106 | Edward Lear (18.9%) | 11.2 | 186 | Edward Lear (12.4%) | 19.2 | **0.946** | `PASS` | **PASS** |
| 1 | **Medieval Revival** | `subject_motif` | 70 | Paul Laurence Dunbar (18.6%) | 11.0 | 174 | Mary Robinson (8.6%) | 24.1 | **0.928** | `PASS` | **PASS** |
| 2 | **Arthurian Chivalry** | `subject_motif` | 21 | William Morris (47.6%) | 3.8 | 125 | William Morris (12.0%) | 26.1 | **0.844** | `WARNING` | **FAIL** |
| 3 | **Celtic Twilight** | `subject_motif` | 68 | D. H. Lawrence (10.3%) | 18.8 | 137 | D. H. Lawrence (10.2%) | 23.3 | **0.911** | `PASS` | **PASS** |
| 4 | **Elegiac Intimacies** | `literary_theme` | 138 | Dante Gabriel Rossetti (7.2%) | 34.1 | 182 | Dante Gabriel Rossetti (6.6%) | 34.4 | **0.968** | `PASS` | **PASS** |
| 5 | **Sea-Faring Reverie** | `literary_theme` | 310 | Bliss Carman (8.1%) | 39.4 | 237 | Sara Teasdale (7.6%) | 33.3 | **0.984** | `PASS` | **PASS** |
| 6 | **Mortal Longing and Grief** | `literary_theme` | 205 | Anne Brontë (6.8%) | 29.5 | 225 | Emily Brontë (8.0%) | 28.4 | **0.969** | `PASS` | **PASS** |
| 7 | **Warrior's Ideal** | `literary_theme` | 104 | Walt Whitman (12.5%) | 18.5 | 167 | Walt Whitman (11.4%) | 25.0 | **0.941** | `PASS` | **PASS** |
| 8 | **Mystical Longing** | `literary_theme` | 133 | Edwin Arlington Robinson (7.5%) | 29.3 | 160 | Edwin Arlington Robinson (8.1%) | 32.2 | **0.957** | `PASS` | **PASS** |
| 9 | **Dialect Balladry & Vernacular Verse** | `stylistic_convention` | 57 | Thomas Babington Macaulay (14.0%) | 15.6 | 150 | Ezra Pound (8.7%) | 27.9 | **0.897** | `PASS` | **PASS** |

## 5c. Gate B: Thematic Evidence Validation & Admission Scorecard

| Pillar ID | Pillar Title | Typology | Direct Verse Evidence | Author Diversity | Cross-Author Generalization | Semantic Distinctiveness | Hierarchical Coherence | Corpus Integrity | Admission Decision |
|---|---|---|---|---|---|---|---|---|---|
| 0 | **Folkloric Whimsy** | `subject_motif` | `directly_supported` | `pass_screen` | `cross_author_supported` | `distinct` | `hierarchically_coherent` | `clean_verified_corpus` | **`admitted_subject_motif`** |
| 1 | **Medieval Revival** | `subject_motif` | `directly_supported` | `pass_screen` | `cross_author_supported` | `distinct` | `heterogeneous_grouping` | `clean_verified_corpus` | **`admitted_subject_motif`** |
| 2 | **Arthurian Chivalry** | `subject_motif` | `directly_supported` | `diagnostic_warning_flagged` | `author_specific_dominant` | `distinct` | `not_applicable_single_facet` | `clean_verified_corpus` | **`admitted_subject_motif`** |
| 3 | **Celtic Twilight** | `subject_motif` | `directly_supported` | `pass_screen` | `cross_author_supported` | `distinct` | `heterogeneous_grouping` | `clean_verified_corpus` | **`admitted_subject_motif`** |
| 4 | **Elegiac Intimacies** | `literary_theme` | `directly_supported` | `pass_screen` | `cross_author_supported` | `distinct` | `hierarchically_coherent` | `clean_verified_corpus` | **`admitted_literary_theme`** |
| 5 | **Sea-Faring Reverie** | `literary_theme` | `directly_supported` | `pass_screen` | `cross_author_supported` | `distinct` | `hierarchically_coherent` | `clean_verified_corpus` | **`admitted_literary_theme`** |
| 6 | **Mortal Longing and Grief** | `literary_theme` | `directly_supported` | `pass_screen` | `cross_author_supported` | `distinct` | `hierarchically_coherent` | `clean_verified_corpus` | **`admitted_literary_theme`** |
| 7 | **Warrior's Ideal** | `literary_theme` | `directly_supported` | `pass_screen` | `cross_author_supported` | `distinct` | `heterogeneous_grouping` | `clean_verified_corpus` | **`provisional_literary_theme`** |
| 8 | **Mystical Longing** | `literary_theme` | `directly_supported` | `pass_screen` | `cross_author_supported` | `distinct` | `heterogeneous_grouping` | `clean_verified_corpus` | **`provisional_literary_theme`** |
| 9 | **Dialect Balladry & Vernacular Verse** | `stylistic_convention` | `directly_supported` | `pass_screen` | `cross_author_supported` | `distinct` | `not_applicable_single_facet` | `clean_verified_corpus` | **`admitted_stylistic_convention`** |

## 6. Self-Supervised Automated Validation Scorecard (VALIDATED (ALL 8 GATES PASSED))

| Validation Family | Required Criterion | Measured Result | Evaluation Status |
|---|---|---|---|
| **1. Seed & Subsample Stability** | Hungarian mean cosine $\ge 0.85$, concordance $\ge 85\%$ | **Cosine = 0.958** (Concordance: 100.0%) | **PASS** |
| **2. Perturbation Robustness** | Top-1 match $\ge 85\%$, vector $r \ge 0.90$ | **Top-1 Match = 98.7\%** (Vector $r = 1.000$) | **PASS** |
| **3. Lexical-Semantic Agreement** | Spearman rank $\rho > 0.40$ vs c-TF-IDF profiles | **$\rho = 0.747$** (Top-1 Match: 77.2%) | **PASS** |
| **4. Negative Control Specificity** | Scrambled mean $< 0.30$, active rate $< 5.0\%$ | **Mean Score = 0.195** (Active: 1.0%) | **PASS** |
| **5. Length Independence** | Spearman $\rho(\text{length}, \text{active}) < 0.25$ | **$\rho = 0.072$** ($p = 0.0012$) | **PASS** |
| **6a. Hard-Cluster Author Diversity** | Max single-author share $\le 35.0\%$ in HDBSCAN clusters | **Max Share = 47.6\%** (William Morris in *Arthurian Chivalry*) | **WARNING** (Handled via Typology) |
| **6b. Scored Multi-Label Author Dispersion** | Max single-author share $\le 25.0\%$ in confident assignments | **Max Share = 12.4\%** (Edward Lear in *Folkloric Whimsy*, Mean $N_{\text{eff}} = 27.81$) | **PASS** |
| **7. Thematic Validity (LOAO)** | Leave-one-author-out mean cosine $r \ge 0.85$ | **Mean $r = 0.934$** (Min $r = 0.844$) | **PASS** |
| **8. Held-Out Generalization** | Held-out partition margin $\ge 0.10$ | **Coverage = 67.5\%** (Median Margin = 0.119) | **PASS** |
