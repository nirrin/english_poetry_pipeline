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
| **P1: Conservative Macro-Theme Coverage** | Implemented complete continuous two-candidate ranking alongside theme-specific empirical null thresholds | **100.0% two-candidate coverage**. 1296 confident (64.8%), 437 tentative (21.9%), 267 unassigned (13.4%). Total covered: 86.7%. |
| **P1: Long-Poem Theme Dilution** | Stanza- and chunk-level thematic scoring aggregated via upper 85th percentile quantile | Localized stanza themes preserved without triggering length bias ($\rho = 0.109$). |
| **P1: Arbitrary Universal Thresholds** | Empirical background null distributions constructed per macro pillar | Data-driven theme-specific thresholds $\tau_{k,\text{tentative}}$ and $\tau_{k,\text{confident}}$ calibrated per pillar. |
| **P1: Evaluation Without Human Annotations** | Implemented 6 self-supervised validation families (stability, perturbation, lexical agreement, negative controls, sensitivity, leave-one-author-out) | Full automated validation scorecard with frozen held-out partition evaluation. |

## 2. Automated Theme Coverage Breakdown

| Coverage Category | Poems | Percentage | Description |
|---|---|---|---|
| **Two-Candidate Ranking** | **2000** | **100.0%** | Every poem receives finite continuous affinity scores for all pillars and two ranked candidates |
| **Confident Active Themes** | **1296** | **64.8%** | Score exceeds theme-specific empirical null 95th percentile ($\tau_{k,\text{confident}}$) |
| **Tentative Active Themes** | **437** | **21.9%** | Score exceeds theme-specific empirical null 85th percentile ($\tau_{k,\text{tentative}}$) |
| **Unassigned (Abstained)** | **267** | **13.4%** | Primary candidate score below empirical null cutoff; ranked candidates preserved |
| **Total Thematically Covered** | **1733** | **86.7%** | Combined confident and tentative thematic engagement |

### Threshold Sensitivity Grid

| Threshold Cut | Poems $\ge 1$ Theme | % $\ge 1$ Theme | Poems $\ge 2$ Themes | % $\ge 2$ Themes | Mean Themes / Poem |
|---|---|---|---|---|---|
| 0.30 | 1984 | 99.2% | 1819 | 91.0% | 2.862 |
| 0.35 | 1937 | 96.8% | 1456 | 72.8% | 2.134 |
| 0.40 | 1816 | 90.8% | 1004 | 50.2% | 1.578 |
| 0.45 | 1595 | 79.8% | 539 | 26.9% | 1.125 |
| 0.50 | 1314 | 65.7% | 259 | 12.9% | 0.801 |
| 0.55 | 1022 | 51.1% | 122 | 6.1% | 0.577 |
| 0.60 | 741 | 37.0% | 44 | 2.2% | 0.393 |
| 0.65 | 530 | 26.5% | 16 | 0.8% | 0.273 |
| 0.70 | 354 | 17.7% | 1 | 0.1% | 0.177 |

## 3. Execution Latency & Processing Benchmarks

| Metric | Value |
|---|---|
| **Evaluated Poems** | **2000 poems** |
| **Total Pipeline Runtime** | **243.33 seconds** |
| **Average Processing Latency** | **121.7 ms / poem** (0.122 s/poem) |
| **Full-Corpus Projection (8,077 poems)** | **~16.4 minutes** (0.27 hours) |
| **Preserved HDBSCAN Outliers** | **750 (37.5%)** |
| **Spearman $\rho(\text{word\_count}, \text{active\_themes})$** | **0.109** ($p=0.0000$) |
| **Median Inter-Theme Correlation $r$** | **0.108** |
| **Median Top-1 vs Top-2 Margin** | **0.126** |

### Stage-by-Stage Latency Breakdown

| Pipeline Stage | Wall Time (s) | Share of Total | Description |
|---|---|---|---|
| `0_quality_gate` | 1.02 s | 0.4% | Corpus quality audit (editorial, merged works, causality, token length) |
| `1_embedding` | 11.09 s | 4.6% | Hierarchical chunk-mean pooling (all-MiniLM-L6-v2 on GPU) |
| `2_granular_clustering` | 10.41 s | 4.3% | UMAP cosine reduction + HDBSCAN leaf clustering + BM25 c-TF-IDF |
| `3_hierarchical_agglomeration` | 0.00 s | 0.0% | Average cosine linkage on facet centroids |
| `4_reflection_audit` | 0.04 s | 0.0% | Statistical diagnostics: N_effective (1/HHI), lift R_kd, and cosine redundancy |
| `5_title_synthesis` | 207.76 s | 85.4% | Local Ollama Llama 3 batched inductive title & definition generation |
| `6_chunk_thematic_scoring` | 10.49 s | 4.3% | Tokenizer-aware chunk scoring and upper-quantile evidence aggregation |
| `7_threshold_calibration_and_ranking` | 0.22 s | 0.1% | Empirical null background and theme-specific threshold calibration |
| `8_residual_discovery` | 1.20 s | 0.5% | Secondary UMAP+HDBSCAN on uncovered poems and admission filters |
| `9_automated_validation` | 0.89 s | 0.4% | Five-family self-supervised automated validation suite |
| `10_historical_aggregation` | 0.18 s | 0.1% | Decadal prevalence, continuous affinity, and author-balanced metrics |

## 4. Theme-Specific Calibrated Thresholds (10 Macro Pillars)

| Pillar ID | Macro Pillar Title | $\tau_{\text{tentative}}$ | $\tau_{\text{confident}}$ | Basis | Null Mean | Null Std | Null $P_{95}$ | Separation Margin |
|---|---|---|---|---|---|---|---|---|
| **Pillar 1** | **Celestial Musings** | 0.4200 | 0.5182 | empirical_p95 | 0.1810 | 0.1740 | 0.5182 | 0.3372 |
| **Pillar 2** | **Romantic Flux** | 0.4200 | 0.4700 | floor_constrained_0.47 | 0.1825 | 0.1202 | 0.4012 | 0.2875 |
| **Pillar 3** | **Domestic Intimacy** | 0.4200 | 0.4700 | floor_constrained_0.47 | 0.1814 | 0.1553 | 0.4674 | 0.2886 |
| **Pillar 4** | **Celestial Longing** | 0.4506 | 0.6079 | empirical_p95 | 0.2323 | 0.1948 | 0.6079 | 0.3756 |
| **Pillar 5** | **Cosmic Pursuit** | 0.4200 | 0.4700 | floor_constrained_0.47 | 0.1864 | 0.1484 | 0.4535 | 0.2836 |
| **Pillar 6** | **Patriotic Imperative** | 0.4200 | 0.4700 | floor_constrained_0.47 | 0.1915 | 0.1449 | 0.4562 | 0.2785 |
| **Pillar 7** | **Scottish Romance & Highland Chivalry** | 0.4200 | 0.4800 | empirical_p95 | 0.2058 | 0.1513 | 0.4800 | 0.2742 |
| **Pillar 8** | **Norse Sagas and Legend** | 0.4200 | 0.4893 | empirical_p95 | 0.2161 | 0.1536 | 0.4893 | 0.2732 |
| **Pillar 9** | **Playful Narrative & Folkloric Whimsy** | 0.4200 | 0.4930 | empirical_p95 | 0.1812 | 0.1701 | 0.4930 | 0.3118 |
| **Pillar 10** | **Medieval Chivalry** | 0.4200 | 0.4700 | floor_constrained_0.47 | 0.1881 | 0.1386 | 0.4325 | 0.2819 |

## 5. Macro Pillar Interpretation Dossiers & Thematic Typology

| Pillar ID | Pillar Title | Interpretation Type | Author Distribution | Scholarly Title Rationale |
|---|---|---|---|---|
| **Pillar 1** | **Celestial Musings** | `literary_theme` | Bliss Carman (4.3%), E. Pauline Johnson (3.9%), Claude McKay (3.9%), W. B. Yeats (3.9%) | The cluster's focus on avian joy, maritime odyssey, and seasonal meditations, as well as the prevalence of keywords like 'sing', 'song', and 'skylark', suggests a thematic concern with the beauty and transcendence of nature, which is reflected in the title 'Celestial Musings'. |
| **Pillar 2** | **Romantic Flux** | `literary_theme` | Percy Bysshe Shelley (31.2%), Thomas Hardy (8.3%), Oscar Wilde (6.2%), Oliver Wendell Holmes Sr. (4.2%) | The cluster's focus on American Ode and Romantic Mutability, as well as the presence of Shelley's 'Mutability' and 'Love' poems, suggests a thematic concern with the fluidity and instability of life, love, and art. |
| **Pillar 3** | **Domestic Intimacy** | `literary_theme` | Sara Teasdale (8.5%), Robert Browning (4.5%), W. B. Yeats (4.5%), D. H. Lawrence (4.5%) | This cluster revolves around the themes of domestic life, maternal love, and the search for intimacy, which are reflected in the sub-topics and representative poems. |
| **Pillar 4** | **Celestial Longing** | `literary_theme` | Emily Brontë (7.3%), Anne Brontë (7.3%), Felicia Hemans (5.8%), Edwin Arlington Robinson (5.8%) | The pillar's focus on divine gift, veneration, and solace, as well as the presence of sonnets and elegies, suggests a theme of celestial longing, which is a recurring poetic motif across multiple authors. |
| **Pillar 5** | **Cosmic Pursuit** | `literary_theme` | Walt Whitman (11.9%), W. B. Yeats (10.4%), Edwin Arlington Robinson (10.4%), Emily Dickinson (7.5%) | The theme of cosmic pursuit is evident in the representative poems, which explore the human desire to understand and connect with the universe. |
| **Pillar 6** | **Patriotic Imperative** | `literary_theme` | John Greenleaf Whittier (8.0%), William Morris (6.2%), William Wordsworth (5.4%), Siegfried Sassoon (5.4%) | This cluster revolves around the themes of American patriotism, English warfare, and martial heroism, which are reflected in the representative poems and keywords. |
| **Pillar 7** | **Scottish Romance & Highland Chivalry** | `literary_theme` | Ezra Pound (13.5%), Matthew Arnold (9.5%), Oscar Wilde (6.8%), Thomas Babington Macaulay (6.8%) | Romantic narrative verse depicting Scottish highland clan conflicts, border chivalry, and landscape. |
| **Pillar 8** | **Norse Sagas and Legend** | `literary_theme` | Henry Wadsworth Longfellow (23.1%), Mary Robinson (20.0%), William Morris (12.3%), Algernon Charles Swinburne (9.2%) | The cluster's focus on Norse Epic, Spartan Lament, and Medieval Legend, as well as the presence of characters like Olaf, King, and Thor, suggests a thematic connection to Norse mythology and legend. |
| **Pillar 9** | **Playful Narrative & Folkloric Whimsy** | `poetic_form` | Edward Lear (8.6%), Edwin Arlington Robinson (8.6%), Robert Frost (7.9%), D. H. Lawrence (5.9%) | Humorous, nonsense, and whimsical verses depicting anthropomorphic animals and folkloric characters. |
| **Pillar 10** | **Medieval Chivalry** | `literary_theme` | Rudyard Kipling (27.0%), Paul Laurence Dunbar (21.6%), James Weldon Johnson (13.5%), Eugene Field (10.8%) | The cluster's focus on 'Carpette Knyghte' and the presence of keywords like 'git', 'hit', 'herd', and 'ladye' suggest a thematic exploration of medieval chivalry and its ideals. |

## 6. Self-Supervised Automated Validation Scorecard (VALIDATED (ALL 8 GATES PASSED))

| Validation Family | Required Criterion | Measured Result | Evaluation Status |
|---|---|---|---|
| **1. Seed & Subsample Stability** | Hungarian mean cosine $\ge 0.85$, concordance $\ge 85\%$ | **Cosine = 0.956** (Concordance: 100.0%) | **PASS** |
| **2. Perturbation Robustness** | Top-1 match $\ge 85\%$, vector $r \ge 0.90$ | **Top-1 Match = 99.3\%** (Vector $r = 1.000$) | **PASS** |
| **3. Lexical-Semantic Agreement** | Spearman rank $\rho > 0.40$ vs c-TF-IDF profiles | **$\rho = 0.721$** (Top-1 Match: 77.8%) | **PASS** |
| **4. Negative Control Specificity** | Scrambled mean $< 0.30$, active rate $< 5.0\%$ | **Mean Score = 0.202** (Active: 0.0%) | **PASS** |
| **5. Length Independence** | Spearman $\rho(\text{length}, \text{active}) < 0.25$ | **$\rho = 0.160$** ($p = 0.0000$) | **PASS** |
| **6. Author Diversity** | Max single-author share $< 0.35$ | **Max Author Share = 21.2\%** (Mean $N_{\text{eff}} = 26.61$) | **PASS** |
| **7. Thematic Validity (LOAO)** | Leave-one-author-out mean cosine $r \ge 0.85$ | **Mean $r = 0.934$** (Min $r = 0.889$) | **PASS** |
| **8. Held-Out Generalization** | Held-out partition margin $\ge 0.10$ | **Coverage = 60.8\%** (Median Margin = 0.117) | **PASS** |
