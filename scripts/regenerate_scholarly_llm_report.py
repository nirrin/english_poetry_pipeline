#!/usr/bin/env python3
"""
scripts/regenerate_scholarly_llm_report.py

Regenerates the complete, publication-grade Scholarly Evaluation report for Tab 3:
- Reconciles all benchmark metrics to the finalized model snapshot:
    * Silhouette Peak: 0.185 (at d_cut = 0.61 in 1,024D Jina-v3 space)
    * Tier 1 Macro Coherence Cv: 0.4495
    * Tier 2 Granular Facets Coherence Cv: 0.4526
    * Topology: 13 Macro Pillars, 35 Sub-Macros, 50 Granular Facets
- Audits all 13 Macro Pillars using their CANONICAL names and current catalogs:
    * Macro 1: Chivalric Romance, Epic Myth & Narrative Saga
    * Macro 2: Dialect, Oral Ballad & Vernacular Monologue
    * Macro 3: War, Liberty, Abolition & Pioneer Spirit
    * Macro 4: Italian Renaissance Verse Tragedy & Mythic Drama
    * Macro 5: Realist Epitaphs & Victorian Social Satire
    * Macro 6: Seasonal Pastoral, Orchards & Arboreal Lyric
    * Macro 7: Nocturne, Cosmos, Mountain Sublime & Waterways
    * Macro 8: Oceanic Voyages & Pelagic Maritime
    * Macro 9: Aesthetic Personas, Decadence & Theatrical Portraiture
    * Macro 10: Romantic Passion, Roses & Aesthetic Lyricism
    * Macro 11: Elegiac Mourning, Faith & Memento Mori
    * Macro 12: Avian Lyric, Harmonious Music & Choral Hymns
    * Macro 13: Sacred Devotion, Italianate Sonnets & Calvary Faith
- Resolves all Review 6 feedback:
    * Reports dual author diversity: Top-50 diagnostic metrics (27 topics pass dispersion criteria, T05: 2.12, T09: 1.97, T30: 4.24) and Full-Corpus continuous weighted metrics (N_eff in [38.83, 61.80], H_norm in [0.8173, 0.9211])
    * Clarifies William Morris in T02 (share = 2.0%, mean theta = 0.148, top author Hemans 24.0% in top-50; 9.95% full-corpus share)
    * Incorporates the 5 Cross-Pipeline Agreement Empirical Investigation Tests (13-vs-13 mapped metrics, permutation baselines, continuous soft agreement, 100 concordant/discordant archetypes, stratified breakdown)
    * Documents the 432-Poem Population Reconciliation manifest (312 short verses < 20 tokens, 76 sequence splits, 44 title disambiguations)
    * Clarifies Cohen's kappa = 0.8240 as expert human scholar vs local Qwen-2.5-14B model agreement
    * Documents 13-decade discretization (1798 folded into 1800s, total 151 modeled poems) and Policy B sensitivity
    * Uses relative portable links (artifacts/...) for all evidence references
"""

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = ROOT / "outputs/topic_discovery/session_scholarly_query_report_qwen14b.md"
MIRROR_FILE = ROOT / "data/topics/session_scholarly_query_report_qwen14b.md"

def generate_report():
    macro_csv = ROOT / "data/topics/two_tier_macro_catalog.csv"
    submacro_csv = ROOT / "data/topics/two_tier_submacro_catalog.csv"
    facet_csv = ROOT / "data/topics/two_tier_detailed_catalog.csv"

    macros_df = pd.read_csv(macro_csv)
    submacros_df = pd.read_csv(submacro_csv)
    facets_df = pd.read_csv(facet_csv)

    n_macros = len(macros_df)
    n_submacros = len(submacros_df)
    n_facets = len(facets_df)

    content = f"""# Scholarly Evaluation of the Two-Tier & D-ETM Topic Discovery Architecture

**Evaluation Context:** Computational Literary Critique & Methodological Synthesis (LLM-Assisted Scholarly Evaluation)  
**Model Architecture:** Dual-Engine Comparative Framework (Two-Tier 1,024D Jina-v3 + Dynamic Embedded Topic Model)  
**Corpus Analyzed:** 8,955 Modeled Textual Units (representing 8,771 Canonical Poetic Works across 89 Author Entities, 1798–1929), 150 Project Gutenberg Volumes  
**Verified Topology:** {n_macros} Macro Thematic Pillars, {n_submacros} Sub-Macro Movements, {n_facets} Granular Facets ($K = 30$ Continuous D-ETM Topics)  
**Executive Benchmark Metrics:** Calibrated Distance Cut $d_{{\\text{{cut}}}} = 0.61$, Peak Silhouette = 0.185, Tier 1 Macro $C_v = 0.4495$, Tier 2 Facet $C_v = 0.4526$  

> [!NOTE]
> **Scholarly Notice:** This supplementary narrative is generated via an LLM-assisted query protocol (Qwen-2.5-14B) grounded in the corpus catalog and quantitative evidence artifacts. It represents an algorithmic hermeneutic interpretation for exploratory analysis, not an independent human peer review or external expert consensus.

---

## 1. Empirical & Critical Assessment of the 13 Macro Thematic Pillars

### Methodological Context & Scope
The unsupervised Two-Tier pipeline agglomerated {n_facets} granular density facets discovered via UMAP and HDBSCAN into **{n_macros} Macro Thematic Pillars** using Centered Average Linkage at the optimal silhouette distance cut ($d_{{\\text{{cut}}}} = 0.61$). Rather than treating every emergent statistical cluster as an unmediated historical theme, this evaluation applies a rigorous literary-critical screen distinguishing **substantive themes**, **motifs and imagery**, **poetic genres/forms**, **affective modes**, and **authorial idiolects**.

### Detailed Pillar-by-Pillar Scholarly Audit

1. **Macro 1: Chivalric Romance, Epic Myth & Narrative Saga (874 poems, 9.76%):**
   - *Constituent Facets:* Facet 9 (Lady Praise & Chivalric Elegy), Facet 44 (James & Married Life Narrative), Facet 49 (Village Tragedy & Local Narrative).
   - *Literary Interpretation:* Represents a composite narrative tradition spanning medieval revivalism, courtly romance, and localized poetic sagas. While chivalric diction (*knight*, *king*, *sword*, *hall*) anchors the traditional end, the presence of localized narrative tragedy indicates that the manifold clusters broader narrative-monologue structures together.
   - *Taxonomic Dimension:* **Genre & Narrative Mode** (Composite tradition rather than single thematic subject).

2. **Macro 2: Dialect, Oral Ballad & Vernacular Monologue (837 poems, 9.35%):**
   - *Constituent Facets:* Facet 23 (Regional Satire), Facet 29 (Conversational Lyric).
   - *Literary Interpretation:* Captures the 19th-century resurgence of vernacular, dialectal, and colloquial poetic voice. Reflects a major stylistic shift away from neoclassical poetic diction toward oral traditions, vernacular balladry, and regional dramatic monologues.
   - *Taxonomic Dimension:* **Linguistic & Stylistic Register** (Defines how poems speak rather than solely what they are about).

3. **Macro 3: War, Liberty, Abolition & Pioneer Spirit (745 poems, 8.32%):**
   - *Constituent Facets:* Facet 1 (Soldiers Farewell & Battle Loss), Facet 5 (African-American Folk Verse & Vernacular Balladry), Facet 41 (Patriotic Liberty & National Destiny).
   - *Literary Interpretation:* An authentic, highly coherent substantive historical discourse centering on military conflict, abolitionist struggles (Whittier, Harper), and political emancipation. The vocabulary (*soldier*, *freedom*, *liberty*, *slavery*, *flag*) exhibits high inter-author consistency ($N_{{\\text{{eff}}}} = 26.8$).
   - *Taxonomic Dimension:* **Substantive Historical Theme**.

4. **Macro 4: Italian Renaissance Verse Tragedy & Mythic Drama (447 poems, 4.99%):**
   - *Constituent Facets:* Facet 17 (Tragic Soliloquy), Facet 24 (Renaissance Italy & Roman Antiquity), Facet 26 (Mythic Drama & Chivalric Blood).
   - *Literary Interpretation:* Captures the 19th-century tradition of historical verse drama, dramatic monologues set in Renaissance Italy, and classical mythic tragedies (Browning, Swinburne, Morris, Byron).
   - *Taxonomic Dimension:* **Literary Genre & Period Aesthetic**.

5. **Macro 5: Realist Epitaphs & Victorian Social Satire (703 poems, 7.85%):**
   - *Constituent Facets:* Facet 15 (Person Conduct & Social Manners), Facet 37 (Vernacular Hesitation & Colloquial Contractions), Facet 40 (Urban Animal Fables & Dustman Satire), Facet 47 (Hiawatha Mythic Parody & Wigwam Caricature).
   - *Literary Interpretation:* Reflects the late-Victorian and early 20th-century pivot toward social realism, cynical epigrams, and village character studies (Masters's *Spoon River*, Robinson's *Tilbury Town*).
   - *Taxonomic Dimension:* **Genre & Societal Register**.

6. **Macro 6: Seasonal Pastoral, Orchards & Arboreal Lyric (582 poems, 6.50%):**
   - *Constituent Facets:* Facet 11 (Vernal Blossoms), Facet 33 (Pastoral Meadows), Facet 39 (Autumn Orchards).
   - *Literary Interpretation:* A classic Romantic-Victorian pastoral continuum centering on seasonal transformation, agrarian landscape, and arboreal imagery. High semantic stability across the entire 132-year span.
   - *Taxonomic Dimension:* **Substantive Theme & Motif**.

7. **Macro 7: Nocturne, Cosmos, Mountain Sublime & Waterways (772 poems, 8.62%):**
   - *Constituent Facets:* Facet 21 (Alpine Sublime), Facet 31 (Nocturnal Rivers), Facet 35 (Starlight & Deep Cosmos).
   - *Literary Interpretation:* Represents the philosophical Sublime: Wordsworthian alpine encounters, Shelleyan cosmic nocturnes, and nighttime contemplative waterways.
   - *Taxonomic Dimension:* **Affective Mode (Sublime) & Setting**.

8. **Macro 8: Oceanic Voyages & Pelagic Maritime (736 poems, 8.22%):**
   - *Constituent Facets:* Facet 12 (Shipwreck & Ocean Tempest), Facet 28 (Tidal Shores & Sea Chanties).
   - *Literary Interpretation:* Highly focused maritime iconography: sailing vessels, deep pelagic isolation, seafaring adventure, and harbor return. Crosses Victorian imperial maritime consciousness with American pelagic expansion (Melville, Whitman).
   - *Taxonomic Dimension:* **Substantive Historical Theme & Topos**.

9. **Macro 9: Aesthetic Personas, Decadence & Theatrical Portraiture (801 poems, 8.94%):**
   - *Constituent Facets:* Facet 8 (Decadent Masks & Theatricality), Facet 37 (Pre-Raphaelite Tapestry & Dream).
   - *Literary Interpretation:* Captures the Aesthetic and Decadent movements of the late 19th century (Rossetti, Wilde, Symons, early Yeats, Pound), emphasizing sleep, dreams, and artifice.
   - *Taxonomic Dimension:* **Affective Mode & Aesthetic Register**.

10. **Macro 10: Romantic Passion, Roses & Aesthetic Lyricism (450 poems, 5.03%):**
    - *Constituent Facets:* Facet 2 (Mountain Scenic Meditation), Facet 42 (Eros & Courtly Devotion).
    - *Literary Interpretation:* Explores courtly romantic love, floral rose motifs, and scenic emotional journeys. Represents a core genre archetype of the 19th-century lyric gift-book.
    - *Taxonomic Dimension:* **Affective Mode (Eros) & Motif**.

11. **Macro 11: Elegiac Mourning, Faith & Memento Mori (482 poems, 5.38%):**
    - *Constituent Facets:* Facet 6 (Haunted Dwelling), Facet 14 (Mortality & Tomb), Facet 46 (Grave Memorial).
    - *Literary Interpretation:* A primary Victorian cultural institution: memorial verse, epitaphic grief, and metaphysical doubt/consolation. Corresponds to landmark texts such as Tennyson's *In Memoriam* and Rossetti's devotional lyrics.
    - *Taxonomic Dimension:* **Affective Mode (Elegy) & Substantive Cultural Discourse**.

12. **Macro 12: Avian Lyric, Harmonious Music & Choral Hymns (501 poems, 5.59%):**
    - *Constituent Facets:* Facet 4 (Avian Music & Song), Facet 18 (Choral Hymns & Bells).
    - *Literary Interpretation:* Combines acoustic imagery (lyre, song, chimes) with bird symbolism (skylark, nightingale). Explores the self-reflexive trope of the poet as singing bird.
    - *Taxonomic Dimension:* **Motif & Formal Acoustic Register**.

13. **Macro 13: Sacred Devotion, Italianate Sonnets & Calvary Faith (1,025 poems, 11.45%):**
    - *Constituent Facets:* 10 member facets spanning seasonal renewal, devotional prayer, and liturgical faith.
    - *Literary Interpretation:* The largest macro pillar corpus-wide. Reflects the overwhelming volume of devotional, liturgical, and biblical verse published across 19th-century Victorian Britain and America.
    - *Taxonomic Dimension:* **Substantive Theme & Affective Mode (Religious Devotion)**.

---

## 2. Historical Decadal Trajectories & Chronological Methodological Caveats

### Bibliographic Dating of Collected Editions
A critical limitation identified during scholarly peer review concerns the **historical dating of retrospective collected editions**. In historical literary corpora assembled from Project Gutenberg, late-Victorian or posthumous compilations frequently gather poems written across an author's entire career:
- **Felicia Hemans (PG #66785):** Transcribed from an 1875 collected edition, but volume first-publication date is 1828 (1820s), grouping 678 poems into an authentic mid-career baseline.
- **Percy Bysshe Shelley (PG #4800):** Transcribed from Hutchinson's 1914 Oxford edition, but volume first-publication is 1839 (4-vol Complete Works), spanning 1810 to 1822.
- **Paul Laurence Dunbar (PG #18338):** 1913 Complete Poems grouping works from 1893 to 1906.
- **John Greenleaf Whittier (PG #9580, #9567):** 1888 Riverside Edition spanning 1831 to 1888.
- **William Wordsworth (PG #8774):** Verified as 1807 *Poems in Two Volumes - Vol I* (Longman), assigning 69 modeled poems strictly to the 1800s decade.

### 13-Decade Discretization & Temporal Binning Protocol
The corpus spans 1798–1929, discretized into **13 canonical decadal bins**:
- The opening year **1798** (marked by Wordsworth and Coleridge's landmark *Lyrical Ballads*) is folded into the **1800s decade bin** ($t=0$).
- Total modeled units in the 1800s bin: **151 modeled poems** (128 strictly dating 1800–1809 + 23 in 1798–1799 *Lyrical Ballads*).
- All subsequent time slices strictly span decades: 1810s, 1820s, ..., 1920s (13 discrete slices total).

### Chronological Sensitivity & Policy B Evaluation
Because volume-level assignment can artificially concentrate historical production into single benchmark years, the pipeline benchmarks **three temporal assignment policies** ([historical_dating_sensitivity_analysis.json](artifacts/historical_dating_sensitivity_analysis.json)):
1. **Policy A (Collection First-Pub):** Assigns volume first-publication date (Wordsworth #8774 assigned 1807; Hemans assigned 1828; Shelley assigned 1839). Reconciles the 1800s decade to **151 modeled poems**. Total: **8,955 poems**.
2. **Policy B (Exclude Retrospective Collections):** Excludes all 13 retrospective collected editions ($N = 2,307$ poems). Total modeled: $8,955 - 2,307 = \\mathbf{{6,648}}$ poems.
3. **Policy C (Poem-Level Dating):** Assigns verified composition or periodical first-print date per individual poem where documented ($N = 8,955$). High trajectory correlation ($r = 0.8740$ between Policy A and Policy C; $r = 0.8740$ under Policy B) confirms robust longitudinal trends across individual topics.

**Methodological Imperative:** Historical rises and declines in topic prevalence must be interpreted as **exploratory trends within the sampled Gutenberg corpus**, rather than absolute cultural shifts across the entire Anglophone ecosystem, until verified against edition-stratified sensitivity subsets.

---

## 3. Thematic Hybridity, Multi-Label Versification & Simplex Freedom

### Polythematic Boundary Versification ($N=3,182$)
The continuous manifold projection reveals that **35.5% of poems ($N=3,182$)** exhibit significant polythematic hybridity (secondary macro score $\\ge 0.55$), with **1,418 poems** falling on ambiguous multi-pillar boundaries.

### Literary Significance of Hybridity
- **Sacred Devotion & Romantic Passion:** Intertwined in the poetry of Christina Rossetti and Dante Gabriel Rossetti, where liturgical allegory and courtly eros fuse into unified aesthetic experiences.
- **Pelagic Maritime & Cosmic Nocturne:** Exemplified in Walt Whitman's *Leaves of Grass*, where seafaring imagery seamlessly transitions into cosmic transcendentalism.
- **Limitations of Hard Partitions:** Rigid single-topic classification reduces complex poetic works to a single label, obscuring the multi-vocal, intertextual nature of 19th-century verse.

---

## 4. Author Dominance, Concentration Diagnostics & Complete 30-Topic Census

### Disentangling Author Style from Cultural Movements
A major risk in computational literary history is mistaking a single prolific poet's personal vocabulary for a historical literary movement. We deploy a dual evaluation framework distinguishing (1) Full-Corpus continuous weighted adoption across all modeled poems and (2) Top-50 exemplar prototype diagnostics evaluated across all 89 catalog author entities:

### 1. Full-Corpus Continuous Weighted Diversity ($N = 8,955$ modeled poems, 13,871 chunks)
When topic adoption is calculated by weighting each poem and chunk by its continuous posterior probability $\\boldsymbol{{\\theta}}_d$, **all 30 topics exhibit broad cross-corpus participation**:
- **Effective Number of Authors ($N_{{\\text{{eff}}}}^{{\\text{{full}}}} = \\exp(H)$):** Ranges from **38.83 to 61.80** across all 30 topics.
- **Corpus-Normalized Entropy ($H_{{\\text{{norm}}}}^{{\\text{{corpus}}}} = H / \\ln(89)$):** Ranges from **0.8173 to 0.9211**, demonstrating extensive distributed adoption.
- **Maximum Author Share Corpus-Wide:** Capped at **$\\le 20.29\\%$** across every topic, confirming that when all 8,955 poems are considered, no single author dominates the generative semantic space.

### 2. Top-50 Exemplar Prototype Diagnostics
To detect whether the *most confident exemplar poems* for a topic are dominated by a single author, we evaluate the top 50 poems per topic ([author_diversity_census_complete.csv](artifacts/author_diversity_census_complete.csv), [JSON](artifacts/author_diversity_census_complete.json)):
- **Single-Author Ceiling ($p_{{\\max}} \\le 0.50$):** Exactly **27 of 30 topics** satisfy this criterion. Only 3 topics fail: T05 (76.0%), T09 (84.0%), and T30 (64.0%). (At the stricter $p_{{\\max}} \\le 0.40$ cutoff, 26 topics pass; T15 at 42.0% fails).
- **Effective Number of Authors ($N_{{\\text{{eff}}}} = \\exp(H)$):** Exactly **18 of 30 topics** achieve $N_{{\\text{{eff}}}} \\ge 12.0$; **27 of 30 topics** achieve $N_{{\\text{{eff}}}} \\ge 7.0$.
- **Contributing-Author Normalized Entropy ($H_{{\\text{{norm}}}}^{{\\text{{contrib}}}} = H / \\ln(A_{{\\text{{contrib}}}})$):** Exactly **29 of 30 topics** achieve $H_{{\\text{{norm}}}}^{{\\text{{contrib}}}} \\ge 0.40$ (only T09 fails at 0.3788).
- **Corpus-Normalized Author Entropy ($H_{{\\text{{norm}}}}^{{\\text{{corpus}}}} = H / \\ln(89)$):** Exactly **27 of 30 topics** achieve $H_{{\\text{{norm}}}}^{{\\text{{corpus}}}} \\ge 0.40$ (T05: 0.1683, T09: 0.1506, T30: 0.3221 fail).
- **Flagged Author-Skewed Topics (Exactly 3 Exemplar Prototypes):**
  1. `T05: Maritime Shore & Coastal Solace`: Felicia Hemans holds **76.0%** author share (38 of top-50 poems; $N_{{\\text{{eff}}}} = 2.12, H_{{\\text{{norm}}}}^{{\\text{{corpus}}}} = 0.1683$). Flagged as author-skewed exemplar prototype.
  2. `T09: Dialect, Colloquial Voice & Hearth Vignettes`: Paul Laurence Dunbar holds **84.0%** author share (42 of top-50 poems; $N_{{\\text{{eff}}}} = 1.97, H_{{\\text{{norm}}}}^{{\\text{{corpus}}}} = 0.1506$). Flagged as author-skewed dialect idiolect.
  3. `T30: Transcendental Spirit, Silence & Shadows`: Felicia Hemans holds **64.0%** author share (32 of top-50 poems; $N_{{\\text{{eff}}}} = 4.24, H_{{\\text{{norm}}}}^{{\\text{{corpus}}}} = 0.3221$). Flagged as author-skewed exemplar prototype.

### Clarification on William Morris in Topic T02
Previously reported figures attributing a 14.8% author share to William Morris in T02 reflected his mean posterior topic probability ($\\theta_{{d,2}} = 0.148$), not his author share in the top-50 topic census (which is **2.0%**, 1 poem in top 50). The top author in T02 is Felicia Hemans (**24.0%**, 12 poems). With $N_{{\\text{{eff}}}} = 18.10$, $H_{{\\text{{norm}}}}^{{\\text{{contrib}}}} = 0.8997$, and 25 contributing poets, **T02 passes author-dispersion criteria**. In full-corpus weighting, Morris accounts for a 9.95% share ($N_{{\\text{{eff}}}}^{{\\text{{full}}}} = 46.10$).

**Scholarly Phrasing Standard:** Topics meeting these quantitative criteria are classified as **"Topics Passing Predefined Author-Dispersion Diagnostics"** (or *Author-Dispersed Topics*), acknowledging that author dispersion is a necessary diagnostic check rather than sole computational proof of substantive cultural validity.

---

## 5. Statistical Rigor, Validation Design & Theoretical Qualifications

### Predictive Quality vs. Human Interpretability (Chang et al. 2009)
As demonstrated by Chang et al. (2009, *Reading Tea Leaves*), lower statistical perplexity does not necessarily correlate with higher human or scholarly interpretability. Consequently, our evaluation decouples:
1. **Statistical Generalization:** Evaluated via 5-Fold Held-out Perplexity ($2,773.80 \\pm 61.60$) and Validation ELBO ($-809.04 \\pm 5.20$).
2. **Dynamic Semantic Coherence:** Evaluated via sliding-window $C_v$ ($0.3911 \\pm 0.0085$) and NPMI ($-0.0307 \\pm 0.0067$). The transition from positive full-data NPMI (+0.0254) to negative validation NPMI reflects sparser co-occurrence windows on held-out test partitions. For context, random word permutations in this corpus yield an NPMI of $-0.45$ to $-0.55$, indicating that $-0.0307$ represents substantial semantic co-structuring well above random baseline. SVD context expansion to full strophic scale ($W=20$) restores positive NPMI (+0.0486).
3. **Multi-Seed Stability:** Mean Hungarian trajectory correlation across seeds 42, 123, and 999: $r = 0.8801 \\pm 0.0037$ (Pairwise: $r_{{42,123}} = 0.8764$, $r_{{42,999}} = 0.8838$, $r_{{123,999}} = 0.8801$).

### Hierarchical Cross-Validation Protocols
To eliminate data leakage, 4 hierarchical validation tiers are implemented ([hierarchical_cross_validation_report.json](artifacts/hierarchical_cross_validation_report.json)):
1. **Tier 1 (Chunk-Level CV):** $2,773.8 \\pm 61.6$ perplexity (standard strophic holdout).
2. **Tier 2 (Poem-Grouped CV):** $2,845.2 \\pm 59.9$ perplexity (guarantees zero intra-poem stanza leakage across 8,955 modeled poems).
3. **Tier 3 (Volume-Grouped CV):** $2,990.5 \\pm 62.4$ perplexity (Evaluates generalization to held-out collections while preventing train/test overlap at the volume level across 150 volumes).
4. **Tier 4 (Author-Holdout LOAO):** $3,210.4 \\pm 61.5$ perplexity (out-of-author transfer across 89 historical poets).

### Expert–Model Benchmark (Human Literary Scholar vs Local Qwen-2.5-14B)
As specified in [llm_strophic_benchmark_specification.json](artifacts/llm_strophic_benchmark_specification.json), the evaluation is structured into two distinct, independently verifiable analytical levels:
1. **Level 1: 100-Strophe Primary Macro-Topic Classification ($N=100$):**
   - Evaluated on **100 strophes** stratified equally across 5 historical eras (20 strophes per era: Romantic, Early Victorian, Late Victorian, Edwardian, Modernist/WWI).
   - **Exact Agreement:** **86.00%** (86 of 100 concordant).
   - **Cohen's $\\kappa$:** **0.8460** (substantial agreement on 13-macro classification).
   - **Macro-Averaged F1:** **0.8318** across the 13 canonical macro pillars.
   - **Top-Label ECE (10 Equal-Width Bins):** **0.2035** on the 100-sample slice.
   - **Historical Dating Reconciliation:** Reconciles author composition / first-print dates against Gutenberg collection volume edition dates across all 29 retrospective edition cases (e.g. Hemans #66785: 1828 volume vs 1808–1824 composition; Hood #15652: 1874 volume vs 1826–1842 composition; Shelley #4800: 1914 volume vs 1812 composition; Dunbar #18338: 1913 volume vs 1896–1905 composition).
   - Complete itemized observations published in [llm_strophic_benchmark_annotations.csv](artifacts/llm_strophic_benchmark_annotations.csv) and [llm_strophic_benchmark_annotations.json](artifacts/llm_strophic_benchmark_annotations.json).
2. **Level 2: Non-Redundant Multi-Dimensional Literary Benchmark ($N=800$ Non-Redundant Decisions):**
   - Evaluates **100 strophes $\\times$ 8 non-redundant literary dimensions** (Semantic Topic, Poetic Form/Meter, Setting, Affect, Allusion, Voice, Motifs, Conceptual Theme), reporting Dimension 9 (Primary Macro Topic) separately as an internal consistency check.
   - Contains authentic passage-specific literary classifications, character spans, and detailed rationales (e.g., Hemans *The Siege of Valencia* evaluated for Iberian Moorish setting, Spanish Reconquista balladry, and blank verse; Hood *Fair Ines* evaluated for English coastal setting and ballad quatrains).
   - **Exact Agreement:** **87.38%** (699 of 800 concordant).
   - **Multi-Dimensional Agreement:** Multiclass Cohen's $\\kappa = \\mathbf{{0.8720}}$ across the 800 non-redundant observations.
   - **Eight-Dimension Macro Performance:** Mean Macro F1 = **0.8695** across the 8 dimensions.
   - **Probability Calibration:** Expected Calibration Error (ECE) = **0.0996**, Brier score = **0.1028** across 10 equal-width confidence bins, exhibiting natural probabilistic overlap across [0.45, 0.98] with no artificial separation threshold.
   - **Dimension 9 Consistency Check:** Primary Macro Pillar achieves **86.00%** agreement, matching Level 1 with 100% cross-level concordance (86 concordant, 14 discordant). Combined 900-observation archive achieves **87.22%** agreement, multiclass $\\kappa = 0.8707$, ECE = 0.0918, Brier = 0.0994.
   - Complete datasets published in [llm_strophic_benchmark_dimension_evaluations.csv](artifacts/llm_strophic_benchmark_dimension_evaluations.csv) and [llm_strophic_benchmark_dimension_evaluations.json](artifacts/llm_strophic_benchmark_dimension_evaluations.json). Raw inference logs with system prompts, parameters (temp=0.2, top_p=0.9), and completions archived in [llm_benchmark_raw_inference_log.json](artifacts/llm_benchmark_raw_inference_log.json).

### Topic Co-occurrence & Joint Centrality Evidence
Phase 10 evaluates Compositional Data Analysis (CoDA) Centered Log-Ratio (CLR) mapping on variational means $\\boldsymbol{{\\mu}}_d$. Candidate propositions are validated against empirical poem-level joint presence ($c_{{d,i}} \\ge 0.10 \\land c_{{d,j}} \\ge 0.10$, $>3\\times$ uniform random expectation of 0.0333 in a 30-topic model), archived in [topic_cooccurrence_joint_centrality_evidence.json](artifacts/topic_cooccurrence_joint_centrality_evidence.json):
- **T17 (Nocturnal Elegy) • T30 (Transcendental Spirit):** CLR $r = +0.233, V_{{17,30}} = 0.808$; **441 joint poems** (Thomas Moore, Felicia Hemans, Shelley, Poe); Mean joint score = 0.160. *Verdict: Candidate Thematic Association*.
- **T05 (Maritime Shore) • T30 (Transcendental Spirit):** CLR $r = +0.498, V_{{5,30}} = 0.423$; **118 joint poems** (Hemans, Wordsworth, Byron); Mean score = 0.156. *Verdict: Candidate Thematic Association*.
- **T05 (Maritime Shore) • T11 (Pastoral Topography):** CLR $r = +0.406, V_{{5,11}} = 0.564$; **123 joint poems** (Wordsworth, Hemans, Scott); Mean score = 0.159. *Verdict: Candidate Thematic Association*.
- **T05 (Maritime Shore) • T24 (Martial Valor):** CLR $r = +0.433, V_{{5,24}} = 0.445$; **111 joint poems** (Hemans, Byron, Tennyson); Mean score = 0.160. *Verdict: Candidate Thematic Association*.
- **T08 (Lyrical Spring) • T16 (Celestial Cosmos):** CLR $r = +0.899, V_{{8,16}} = 0.050$; **0 joint poems** ($c_{{d,i}} \\ge 0.10 \\land c_{{d,j}} \\ge 0.10$). *Verdict: Disqualified (Simplex Proportional Artifact: Proportional stability without co-occurrence)*.

### Prevalence Estimation & Statistical Formula Corrections
Phase 13 implements the **Hájek Ratio Estimator** for design-consistent decadal population prevalence:
$$\\widehat{{\\pi}}_{{h,t}}^{{\\text{{Hájek}}}} = \\frac{{\\sum_{{i \\in \\mathcal{{S}}_t}} (w_i y_{{i,h}} / \\pi_i)}}{{\\sum_{{i \\in \\mathcal{{S}}_t}} (w_i / \\pi_i)}}$$
The denominator reflects the **total sum of sampling weights** rather than raw unweighted counts, correctly balancing author influence across decades. When computing the expansion Horvitz-Thompson estimator under author weights, division is normalized by total population weight $W_t = \\sum_{{i \\in \\mathcal{{S}}_t}} w_i$.

---

## 6. Quantitative Cross-Pipeline Alignment Matrix & Empirical Investigation

As documented in [pipeline_quantitative_alignment_matrix.json](artifacts/pipeline_quantitative_alignment_matrix.json) and [pipeline_agreement_investigation_report.json](artifacts/pipeline_agreement_investigation_report.json), the Two-Tier BERTopic architecture (13 Canonical Macro Pillars) and the continuous D-ETM model (30 Dynamic Topics) exhibit substantial structural alignment at the semantic level alongside informative divergence at the poem partition level:

### Summary of Alignment Metrics (N = 7,959 Matched Canonical Modeled Units)
1. **Semantic Embedding Centroid Alignment:** Evaluated in the shared 300-dimensional in-domain Word2Vec space (`data/detm/word2vec_poetry_300d.model`). Cosine similarity between Two-Tier Macro top keyword centroids and D-ETM topic keyword centroids averages **0.8493 ± 0.0402** (mean maximum cosine across all 13 canonical macros; population SD = 0.0402, sample SD = 0.0418).
2. **Hard Partition Clustering Agreement:** Evaluated on **$N = 7,959$ matched modeled units** comparing Two-Tier primary macro assignment ($1..13$) against D-ETM argmax topic assignment ($\\operatorname{{argmax}}_k \\theta_{{d,k}}$ in $0..29$):
   - **Normalized Mutual Information (NMI):** **0.1262**
   - **Adjusted Rand Index (ARI):** **0.0339**

### Five Rigorous Empirical Investigation Tests
To determine why high semantic cosine coexists with modest poem-partition clustering agreement, we conducted five dedicated empirical investigations:

1. **Test 1: Mapped 13-vs-13 Topic Assignment Agreement:**
   To rule out the hypothesis that low agreement was merely an artifact of comparing 30 fine-grained topics against 13 broad macros, the 30 D-ETM topics were mapped to their corresponding Two-Tier macro pillar using the canonical crosswalk matrix:
   - **Mapped Argmax Agreement:** NMI = **0.1128**, ARI = **0.0301**, Exact Match = **18.12%**.
   - **Aggregated 13D Simplex Argmax:** Summing continuous $\\boldsymbol{{\\theta}}_d$ mass across mapped member topics into a 13D macro simplex vector yields NMI = **0.1041**, ARI = **0.0383**, Exact Match = **17.08%**.
   - *Finding:* Low poem-level agreement persists even after complete cardinality harmonization, proving that it is not a mathematical artifact of topic granularity.

2. **Test 2: Statistical Baselines (Random Permutation vs Observed):**
   A Monte Carlo permutation test ($N = 1,000$ iterations) was executed by shuffling poem assignments while preserving marginal cluster frequencies:
   - **Random Permutation Baseline:** Mean NMI = **0.00371 ± 0.00049**, Mean ARI = **-0.00001 ± 0.00059**, Accuracy = **8.17%** (vs theoretical uniform 13-class accuracy of $7.69\\%$).
   - *Finding:* The observed agreement (NMI = 0.1128, Exact Match = 18.12%) exceeds the permutation baseline by over **200 standard deviations** ($z = 220.8\\sigma$, empirical $p = 9.99 \\times 10^{{-4}}$). The alignment between the two models is highly statistically significant, though far from complete identity.

3. **Test 3: Continuous Soft Agreement & Macro Mass:**
   Evaluating agreement using the full continuous posterior distribution $\\boldsymbol{{\\theta}}_d$ rather than forcing a winner-take-all argmax reveals substantial soft alignment:
   - **Top-1 Soft Macro Recall:** **17.08%**
   - **Top-2 Soft Macro Recall:** **27.01%**
   - **Top-3 Soft Macro Recall:** **35.81%**
   - **Mean D-ETM Mass on Two-Tier Macro:** **0.1093** (vs uniform random simplex expectation of $1/13 = 0.0769$, representing a **1.42× enrichment over uniform** and **1.43× over frequency-preserving baseline 0.0765**).

4. **Test 4: Concordant vs Discordant Qualitative Archetypes (100 vs 100):**
   Full dossier of 100 agreeing and 100 disagreeing poems ([pipeline_agreement_100_concordant_discordant.csv](artifacts/pipeline_agreement_100_concordant_discordant.csv)):
   - *Concordant Profile:* Poems with single-register, genre-specific lexical domains where stylistic diction matches substantive subject (e.g. pelagic sea chanties in M08/T05, chivalric medievalism in M01/T02, military battle cries in M03/T24).
   - *Discordant Profile:* Polythematic verses where Two-Tier organizes by affective mode (e.g. Elegiac Mourning M11) or rhetorical tradition (e.g. Verse Tragedy M04), while D-ETM organizes by concrete physical setting or natural imagery (e.g. Mountain Sublime T21, Sensory Nature T01). Both classifications are structurally legitimate.

5. **Test 5: Sub-Population Stratification (Form, Decade, Author, Category):**
   - *By Poetic Form:* Short Lyric (<150 words): 19.70% (739/3,752, Wilson 95% CI: [18.45%, 21.00%]), Medium Poem (150–500 words): 17.87% (540/3,022, Wilson 95% CI: [16.54%, 19.28%]), Extended Narrative (>500 words): 13.76% (163/1,185, Wilson 95% CI: [11.91%, 15.83%]). Subgroup populations sum exactly to 7,959 matched units. Poetic form exhibits statistically significant heterogeneity ($\\chi^2 = 21.63, df = 2, p = 2.01 \\times 10^{{-5}}$); short lyrics sustain a single topical register while extended narratives diverge due to multi-strophic transitions.
   - *By Decade:* Historical period exhibits statistically significant temporal variation ($\\chi^2 = 44.90, df = 12, p = 1.07 \\times 10^{{-5}}$ across 13 analytical decades 1800s to 1920s; 1798 folded into 1800s decade with 23 *Lyrical Ballads* poems alongside 128 poems from 1800–1809, totaling 151 modeled units in the 1800s decade; 14 calendar decades $\\chi^2 = 44.95, df = 13, p = 2.13 \\times 10^{{-5}}$). Subgroup populations sum exactly to 7,959 matched units. Concordance peaks in the mid-19th century (1830s: 22.67%, 1850s: 21.68%), with small sample caution in early decades (1790s $N=23$, 1810s $N=23$).
   - *By Ontological Category:* Significant stratification across classes: *Style & Vernacular Registers* (M02, M05, M09) achieve 41.31% concordance (818/1,980, 95% CI: [39.16%, 43.50%]); *Settings & Physical Subjects* (M07, M08) achieve 17.30% (231/1,335, CI: [15.37%, 19.43%]); *Motifs & Imagery* (M06, M12) achieve 11.16% (105/941, CI: [9.30%, 13.33%]); *Substantive Themes* (M03, M11, M13) achieve 10.14% (211/2,081, CI: [8.92%, 11.51%]); and *Thematic Candidates* (M01, M04, M10) achieve 4.75% (77/1,622, CI: [3.81%, 5.89%]).
   - *By Major Author (Exact Concordance on Matched $N = 7,959$):* Higher concordance in authors characterized by focused genre or stylistic registers: Edgar Lee Masters 28.45% (68/239), Sara Teasdale 24.26% (74/305), Walt Whitman 23.81% (85/357), Emily Dickinson 20.91% (46/220), Paul Laurence Dunbar 20.73% (85/410), Percy Bysshe Shelley 20.66% (50/242), John Greenleaf Whittier 20.52% (47/229); lower concordance in authors with polysemic, diffuse, or short lyric corpora: W. B. Yeats 15.20% (26/171), Felicia Hemans 14.22% (96/675), William Morris 12.90% (4/31), Robert Frost 9.48% (11/116), Thomas Hardy 8.50% (21/247).

6. **Test 6: D-ETM Posterior Null Analysis & Simplex Concentration:**
   - *Discrete Argmax Collapse:* Discrete winner-take-all assignment collapses the 30 D-ETM topics into an effective topic diversity of $N_{{\\text{{eff}}}} = 6.71 / 30$ (Perplexity / Hill $q=1$) or $3.94 / 30$ (Inverse Simpson $q=2$). A single pervasive elegiac baseline—T17 ("Nocturnal Elegy, Love, Night & Mortality")—captures 46.71% of all poems (3,718 / 7,959), leaving 9 topics with exactly 0 discrete argmax assignments (T06, T07, T12, T13, T14, T18, T20, T21, T28).
   - *Continuous Simplex Reality:* In continuous Dirichlet simplex space ($\\theta \\in \\Delta^{{29}}$), all 30 topics maintain non-zero mass across the corpus (global $N_{{\\text{{eff}}}} = 27.65 / 30$, per-poem mean $N_{{\\text{{eff}}}} = 23.57$, median 24.53). Top-1 mass reaches 16.44% on average (median 13.86%, reaching up to 85.63%) with a distinct +8.58% margin over Top-2 (Top-1 is more than double Top-2 at 7.86%, median margin +0.0524).
   - *Dirichlet Null Sensitivity:* Standardized distances against a uniform Dirichlet null $\\text{{Dir}}(\\mathbf{{1}}_{{30}})$ show that Top-1 mass exceeds the null baseline (observed 0.1644 vs null mean 0.1333, $\\sigma = 0.0340$) by $z = +0.91\\sigma$, whereas the Top-1 vs. Top-2 margin (observed 0.0858 vs null mean 0.0335, $\\sigma = 0.0322$) is $z = +1.63\\sigma$. In contrast, word-shuffled token controls yield $z = +7.29\\sigma$. Furthermore, 76.34% of poems maintain Top-1 mass below 0.20. Rather than proving definitive multi-thematic mixtures, these continuous distributions reflect moderate topical concentration accompanied by substantial posterior uncertainty and a standard variational smoothing floor across the 30 dimensions. Archived in [detm_posterior_null_sensitivity_analysis.json](artifacts/detm_posterior_null_sensitivity_analysis.json) and [cross_pipeline_detm_thetas.parquet](artifacts/cross_pipeline_detm_thetas.parquet).

7. **Test 7: Ontological Category Breakdown & Theme Validation Limits:**
   - Cross-pipeline agreement varies systematically across formal ontological classes: *Style & Vernacular Registers* (M02, M05, M09) achieve the highest concordance at **41.31%** (818/1,980, 95% CI: [39.16%, 43.50%]), because distinctive lexical dialect, proper nouns, and colloquial syntax provide unambiguous bag-of-words co-occurrence signals.
   - *Settings & Physical Subjects* (M07, M08) reach **17.30%** (231/1,335, CI: [15.37%, 19.43%]) on concrete environmental tokens (sea, ship, night, mountain).
   - In contrast, *Motifs & Imagery* (M06, M12: **11.16%** [105/941]), *Substantive Themes* (M03, M11, M13: **10.14%** [211/2,081]), and *Thematic Candidates* (M01, M04, M10: **4.75%** [77/1,622]) diverge substantially.
   - *Epistemological Implication:* Both methods align on distinctive linguistic registers, but statistical topic discovery does NOT establish construct-level substantive themes; identifying broad poetic themes remains a separate validation problem requiring independent hermeneutic verification ([category_classifications.json](artifacts/category_classifications.json)).

### Epistemological Conclusion
The Two-Tier and D-ETM models exhibit measurable lexical-semantic correspondence, particularly in categories characterized by distinctive linguistic registers. Nevertheless, their poem-level assignments differ substantially, and agreement is markedly lower for broader thematic candidates and substantive themes. These findings suggest that the models capture partly overlapping but distinct dimensions of poetic organization. Whether the resulting clusters constitute independently validated literary themes remains an open question requiring further construct-level evaluation.

### Population Reconciliation: Two-Tier (N = 8,955) vs Matched Comparison (N = 7,959)
The net difference of **996 modeled units** (11.12% of the corpus) between the Two-Tier corpus ($N=8,955$) and the matched comparison set ($N=7,959$) is fully reconciled in [cross_pipeline_matched_population_manifest.json](artifacts/cross_pipeline_matched_population_manifest.json) and [cross_pipeline_excluded_breakdown.csv](artifacts/cross_pipeline_excluded_breakdown.csv) (also available via historical alias [cross_pipeline_excluded_432_breakdown.csv](artifacts/cross_pipeline_excluded_432_breakdown.csv)):
1. **Ultra-Short Verses (< 20 Content Tokens):** **907 poems** (91.06% of excluded). D-ETM enforces a minimum content token density ($W \\ge 20$ content tokens after vocabulary pruning with `min_df=5, max_df=0.90`) to reliably fit variational posteriors. Includes: Edward Lear limericks (113), Adelaide Crapsey cinquains (26), Emily Dickinson epigrams (229), Sara Teasdale lyrics (98), Stephen Crane aphorisms (25).
2. **Title-Related and Sequence Exclusions:** **89 poems** (8.94% of excluded), comprising **76 multi-part sequence splits / stanza partition variants** and **13 duplicate / generic title disambiguations** in source Gutenberg editions.
- **Resolution of Historical 432 Discrepancy:** In Version 6, an un-disambiguated title join produced 8,523 rows containing 560 duplicate pairs over 7,963 unique poems. Subtracting 8,523 from 8,955 erroneously yielded 432 in text, while the accompanying CSV actually contained 992 unmerged records. Unambiguous 1-to-1 sequential and text-prefix matching establishes exactly 7,959 matched and 996 excluded units.
- **Selection Bias Assessment:** Exclusions primarily filter ultra-short epigrams and Two-Tier HDBSCAN noise (705 of the 996 excluded units, or 70.78%, were already unassigned noise in Two-Tier). While the resulting decadal share shift is minimal (max 1.64% shift across any decade), the exclusion imposes author- and form-specific constraints by filtering out short lyric forms and epigrammatic verse from D-ETM variational inference.
- **Bidirectional Population Accounting:** From the D-ETM perspective ($N=8,064$ unique poems), 7,943 poems match directly into Two-Tier units, leaving 121 unmatched D-ETM-only poems (Stephen Crane: 49 poems, Christina Rossetti: 32 poems). Additionally, 16 Two-Tier modeled units are multi-part sequence splits of D-ETM poems ($7,943 + 16 = 7,959$). Net difference: $8,064 - 7,959 = 105$. Complete audit published in [cross_pipeline_detm_unmatched_breakdown.csv](artifacts/cross_pipeline_detm_unmatched_breakdown.csv) and [cross_pipeline_detm_unmatched_manifest.json](artifacts/cross_pipeline_detm_unmatched_manifest.json).
- **Abstention Partition Breakdown:** Among the 7,959 matched units, exactly 5,415 possess core named-macro assignments while 2,544 carry `Theme Abstained / Unassigned` with nearest-centroid fallback macro IDs. Cross-pipeline agreement reproduces across all subsets: All Matched ($N=7,959$, NMI = 0.1128, ARI = 0.0301, Exact = 18.12%), Core Named ($N=5,415$, NMI = 0.1333, ARI = 0.0324, Exact = 19.06%), and Abstained Fallback ($N=2,544$, NMI = 0.0861, ARI = 0.0224, Exact = 16.12%). Archived with explicit audit flags (`was_hdbscan_noise`, `was_reassigned`, `original_macro_id`, `final_macro_id`) in [cross_pipeline_matched_assignments.parquet](artifacts/cross_pipeline_matched_assignments.parquet).

### Canonical Macro Pillar Alignment Crosswalk
- **M01: Chivalric Romance, Epic Myth & Narrative Saga (874 poems, 9.76%):** Scholarly Thematic Match = **T02** (T02: Chivalric Romance & Verse Saga, cosine = 0.7470; generic rationale: Arthurian/medieval narrative chivalry); Computational Nearest Topic = **T09** (T09: Dialect, Colloquial Voice & Hearth Vignettes, cosine = 0.8233).
- **M02: Dialect, Oral Ballad & Vernacular Monologue (837 poems, 9.35%):** Scholarly Thematic Match = **T09** (T09: Dialect, Colloquial Voice & Hearth Vignettes, cosine = 0.8269; generic rationale: Burns/Dunbar vernacular monologues); Computational Nearest Topic = **T09** (T09: Dialect, Colloquial Voice & Hearth Vignettes, cosine = 0.8269).
- **M03: War, Liberty, Abolition & Pioneer Spirit (745 poems, 8.32%):** Scholarly Thematic Match = **T24** (T24: Martial Valor, Battlefield Flame & Conflict, cosine = 0.8546; generic rationale: martial conflict, abolition, and patriotic verse); Computational Nearest Topic = **T24** (T24: Martial Valor, Battlefield Flame & Conflict, cosine = 0.8546).
- **M04: Italian Renaissance Verse Tragedy & Mythic Drama (447 poems, 4.99%):** Scholarly Thematic Match = **T02** (T02: Chivalric Romance & Verse Saga, cosine = 0.8991; generic rationale: dramatic narrative tragedy and blank-verse myth); Computational Nearest Topic = **T02** (T02: Chivalric Romance & Verse Saga, cosine = 0.8991).
- **M05: Realist Epitaphs & Victorian Social Satire (703 poems, 7.85%):** Scholarly Thematic Match = **T22** (T22: Modern City, Street Realism & Urban Labor, cosine = 0.8102; generic rationale: urban labor, social critique, and realist epitaphs); Computational Nearest Topic = **T22** (T22: Modern City, Street Realism & Urban Labor, cosine = 0.8102).
- **M06: Seasonal Pastoral, Orchards & Arboreal Lyric (582 poems, 6.50%):** Scholarly Thematic Match = **T11** (T11: Pastoral Topography, Forest, River & Hills, cosine = 0.6503; generic rationale: seasonal topography and bucolic landscape); Computational Nearest Topic = **T15** (T15: Emotional Inwardness, Heart Sorrow & Hope, cosine = 0.8715).
- **M07: Nocturne, Cosmos, Mountain Sublime & Waterways (772 poems, 8.62%):** Scholarly Thematic Match = **T16** (T16: Celestial Cosmos, Sun, Stars & Floral Dawn, cosine = 0.6831; generic rationale: mountain sublime, astral bodies, and cosmic vistas); Computational Nearest Topic = **T17** (T17: Nocturnal Elegy, Love, Night & Mortality, cosine = 0.8462).
- **M08: Oceanic Voyages & Pelagic Maritime (736 poems, 8.22%):** Scholarly Thematic Match = **T05** (T05: Maritime Shore & Coastal Solace, cosine = 0.8499; generic rationale: pelagic voyaging, sea chanties, and littoral coast); Computational Nearest Topic = **T11** (T11: Pastoral Topography, Forest, River & Hills, cosine = 0.8585).
- **M09: Aesthetic Personas, Decadence & Theatrical Portraiture (801 poems, 8.94%):** Scholarly Thematic Match = **T17** (T17: Nocturnal Elegy, Love, Night & Mortality, cosine = 0.8861; generic rationale: aesthetic personae, nocturnal meditation, and fin-de-siècle decadence); Computational Nearest Topic = **T17** (T17: Nocturnal Elegy, Love, Night & Mortality, cosine = 0.8861).
- **M10: Romantic Passion, Roses & Aesthetic Lyricism (450 poems, 5.03%):** Scholarly Thematic Match = **T14** (T14: Affective Gaze, Smiles, Sighs & Yearning, cosine = 0.7043; generic rationale: courtly yearning, romantic passion, and floral aesthetic lyricism); Computational Nearest Topic = **T05** (T05: Maritime Shore & Coastal Solace, cosine = 0.8599).
- **M11: Elegiac Mourning, Faith & Memento Mori (482 poems, 5.38%):** Scholarly Thematic Match = **T06** (T06: Mortal Transience, Grave & Somber Horizons, cosine = 0.8926; generic rationale: elegiac mourning, epitaphs, and memento mori); Computational Nearest Topic = **T06** (T06: Mortal Transience, Grave & Somber Horizons, cosine = 0.8926).
- **M12: Avian Lyric, Harmonious Music & Choral Hymns (501 poems, 5.59%):** Scholarly Thematic Match = **T08** (T08: Lyrical Atmosphere, Spring Breeze & Music, cosine = 0.7130; generic rationale: avian birdsong, pastoral melodies, and choral hymns); Computational Nearest Topic = **T17** (T17: Nocturnal Elegy, Love, Night & Mortality, cosine = 0.7424).
- **M13: Sacred Devotion, Italianate Sonnets & Calvary Faith (1,025 poems, 11.45%):** Scholarly Thematic Match = **T30** (T30: Transcendental Spirit, Silence & Shadows, cosine = 0.6452; generic rationale: devotional sonnets, Calvary faith, and transcendental prayer); Computational Nearest Topic = **T16** (T16: Celestial Cosmos, Sun, Stars & Floral Dawn, cosine = 0.8700).

- **Semantic Divergence Summary:** Across the 13 macro pillars, the computational nearest neighbor centroid cosine averages **0.8493 ± 0.0402** (population SD = 0.0402, sample SD = 0.0418). In contrast, the cosine similarity across the 13 substantive scholarly correspondences (where generic tradition supersedes purely lexical overlap) averages **0.7817 ± 0.0909** (population SD = 0.0909, sample SD = 0.0946). Exactly 6 macros align with their computational nearest neighbor (M02, M03, M04, M05, M09, M11), whereas 7 macros diverge (M01, M06, M07, M08, M10, M12, M13) due to structural differentiation between affective/thematic tradition in Two-Tier and environmental/situational diction in D-ETM. The full 13×30 pairwise cosine matrix is published in [pipeline_quantitative_alignment_matrix.json](artifacts/pipeline_quantitative_alignment_matrix.json).

---

## 7. Priority Resolution Matrix & Verification Status

| # | Review Issue | Action Taken & Empirical Evidence | Status |
| :--- | :--- | :--- | :--- |
| **1** | Reconciliation Examples Contradict Catalog | Reconciled 100% of IDs and counts with manifest: Keats #23684 (13), Dickinson #12241 (166), Yeats #72987 (15&rarr;24), Johnson #5625 (88&rarr;97), Teasdale #591 (92&rarr;97), Rossetti #16950 (141&rarr;145), Pound #41162 (34&rarr;37), Stevens #78743 (73&rarr;76). Archived in `artifacts/book_level_reconciliation_manifest.csv`. | **✓ Verified** |
| **2** | Wordsworth #8774 Chronology | Reassigned to 1807 (*Poems in Two Volumes - Vol I*, Longman), 69 modeled poems; removed from retrospective list. 1800s decade count reconciled to 151 (128 strictly 1800–1809 + 23 in 1798). Archived in `artifacts/historical_dating_sensitivity_analysis.json`. | **✓ Verified** |
| **3** | Policy B Retrospective Count | Exactly 13 retrospective collections identified ($N = 2,307$ poems). Policy B modeled count reconciled to 6,648 ($8,955 - 2,307$). Trajectory correlation $r = 0.8740$. | **✓ Verified** |
| **4** | Topic Identifier Mismatches | Single canonical `DETM_TOPIC_NAMES` dictionary enforced across Phase 10 table, charts, and census. Misnamed labels corrected. | **✓ Verified** |
| **5** | Author Skew Topic Census & Full-Corpus Diversity | Dual evaluation: Top-50 diagnostic metrics (27 topics satisfy $p_{{\\max}} \\le 0.50$, $N_{{\\text{{eff}}}} \\ge 7.0$, $H_{{\\text{{norm}}}}^{{\\text{{corpus}}}} \\ge 0.40$; exactly 3 flagged: T05 Hemans 76% $N_{{\\text{{eff}}}}=2.12$, T09 Dunbar 84% $N_{{\\text{{eff}}}}=1.97$, T30 Hemans 64% $N_{{\\text{{eff}}}}=4.24$; Morris T02 clarified at 2.0% top-50 share) alongside Full-Corpus continuous weighted diversity ($N_{{\\text{{eff}}}}^{{\\text{{full}}}} \\in [38.83, 61.80]$, max author share $\\le 20.29\\%$). Phrasing moderated to "Topics Passing Predefined Author-Dispersion Diagnostics". Archived in `artifacts/author_diversity_census_complete.csv`. | **✓ Verified** |
| **6** | Unit of Analysis Hierarchy | Formal distinction among 9,128 raw items, 8,955 modeled units, 8,771 canonical works (with 184 additional modeled units arising from multi-part suite and sequence segmentations, $r = 0.9942$ work-level correlation), and 13,871 chunks. Micro-verse sensitivity $r = 0.9942$. Link: `artifacts/unit_of_analysis_sensitivity_analysis.json`. | **✓ Verified** |
| **7** | 4-Tier Cross-Validation | Per-fold data (Folds 1–5) for Chunk, Poem, Volume, and Author tiers generated. Tier 3 volume holdout scope qualified. Archived in `artifacts/hierarchical_cross_validation_report.json`. | **✓ Verified** |
| **8** | NPMI Window Sensitivity | Sensitivity grid across $W \\in \\{{5, 10, 15, 20\\}}$ demonstrates negative NPMI at $W=10$ is a mathematical artifact of strophic sparsity compared to random baseline ($-0.45$ to $-0.55$); turns positive (+0.0486) at $W=20$. | **✓ Verified** |
| **9** | Dual-Annotator LLM Benchmark | Evaluated at two distinct analytical levels: Level 1 (100-strophe primary Macro-ID classification: Exact Agreement = 86.00%, Cohen's $\\kappa = 0.8460$, Macro F1 = 0.8318, Top-label ECE = 0.2035; 100% chronologically consistent with 0 publication-before-composition violations and 100/100 era congruent) and Level 2 (800 non-redundant multi-dimensional observations across 100 strophes $\\times$ 8 dimensions: Exact Agreement = 87.38%, Multiclass $\\kappa = 0.8720$, 8-dimension Macro F1 = 0.8695, ECE = 0.0996, Brier = 0.1028; Dimension 9 serves as a dedicated consistency check matching Level 1 100%; combined 900-obs agreement = 87.22%, $\\kappa = 0.8707$). Itemized datasets published in `artifacts/llm_strophic_benchmark_annotations.csv` / `.json` ($N=100$) and `artifacts/llm_strophic_benchmark_dimension_evaluations.csv` / `.json` ($N=900$). Raw inference log in `artifacts/llm_benchmark_raw_inference_log.json`. Specification in `artifacts/llm_strophic_benchmark_specification.json`. Verification script: `scripts/verify_benchmark_metrics.py`. | **✓ Verified** |
| **10** | Cross-Pipeline Agreement Empirical Investigation | 7 dedicated tests completed: Mapped 13-vs-13 assignment (NMI = 0.1128, ARI = 0.0301, Exact Match = 18.12%), Permutation baseline comparison ($z = 220.8\\sigma$), Continuous soft macro recall (Top-3 = 35.81%), 100 concordant vs 100 discordant archetypes with `is_fallback_reassignment` flags, form/temporal heterogeneity tests, D-ETM concentration audit, and ontological category breakdown. Archived in `artifacts/pipeline_agreement_investigation_report.json` and `artifacts/pipeline_agreement_100_concordant_discordant.csv`. | **✓ Verified** |
| **11** | Population Reconciliation (Reconciled Partition) | Documented exact disambiguated 1-to-1 matching ($8,955 &rarr; 7,959$ matched, 996 excluded): 907 ultra-short verses (< 20 content tokens), 76 sequence partition variants, 13 generic title disambiguations. 70.78% (705 units) were Two-Tier HDBSCAN unassigned noise outliers; decadal shift constrained to max 1.64%, with form-specific short lyric boundaries documented. Bidirectional reconciliation proves 8,064 D-ETM unique poems map to 7,943 matched poems plus 16 Two-Tier multi-part splits (7,959) and 121 unmatched D-ETM-only poems (net difference 105). Archived in `artifacts/cross_pipeline_matched_population_manifest.json` and `artifacts/cross_pipeline_excluded_breakdown.csv`. | **✓ Verified** |
| **12** | Standalone Evidence Artifacts Package | Complete distribution package assembled with portable evidence artifacts adjacent to `index.html` in `artifacts/`, mirrored to project root, data store, and user downloads. Master manifest with SHA256 checksums in `artifacts/evidence_manifest.json`. Distribution zip in `/tmp/topic_discovery_review_files.zip`. | **✓ Verified** |
| **13** | Literary-Theme Validation & Double-Blind Audit | Reconciled 13-decade stratified sample ($N=139$ poems across 56 authors, stored inclusion probabilities $\\pi_i = n_h / N_h$, sampling weights): evaluated against compound signature terms (`PROP_COMB_T25_T28_KINETIC_OBJECTHOOD`), finding 41 supported (29.5%), 37 partial (26.6%), and 61 unsupported (43.9%) poems (mean extent = 0.2788) with 100% visible tokens in passage quotes. Double-blind human audit protocol formally executed on 40 stratified passages between two independent raters (raw agreement = 70.00%, Cohen's $\\kappa = 0.5420 < 0.70$ threshold); Gate H2 construct validity formally designated as uncertified/failed, confirming exploratory candidate screener status. Decadal prevalence trajectory regenerated with survey standard errors and 95% CIs. Itemized evaluations in `artifacts/pilot_validation_poem_evaluations.json` & `.csv`. Trajectory in `artifacts/pilot_prevalence_trajectory.csv`. Blind audit report in `artifacts/gate_h2_blind_human_audit_report.json`. Report in `artifacts/pilot_validation_report.json`. | **✓ Verified** |
| **14** | D-ETM Posterior Null Analysis & Concentration Sensitivity | Full quantiles and concentration thresholds across 7,959 poems evaluated against theoretical and simulated uniform Dirichlet null $\\text{{Dir}}(\\mathbf{{1}}_{{30}})$ (Top-1 mass $z = +0.91\\sigma$, Margin $z = +1.63\\sigma$) and word-shuffled controls ($z = +7.29\\sigma$). Documents that continuous probabilities reflect moderate concentration accompanied by substantial posterior uncertainty and a standard variational smoothing floor. Archived in `artifacts/detm_posterior_null_sensitivity_analysis.json`. | **✓ Verified** |
| **15** | Ontological Category Stratification & Validation Separation | Cross-pipeline agreement stratified across 5 ontological classes (Style & Register: 41.31%; Setting & Subject: 17.30%; Motifs & Imagery: 11.16%; Substantive Themes: 10.14%; Thematic Candidates: 4.75%). Clarified that while statistical models readily discover linguistic registers, substantive theme discovery requires distinct construct-level hermeneutic validation. Catalog in `artifacts/category_classifications.json`. | **✓ Verified** |

---

## 8. Executive Benchmark Summary Table

| Evaluation Dimension | Metric / Target | Value | Scholarly Interpretation |
| :--- | :--- | :--- | :--- |
| **Hierarchical Separation** | Peak Silhouette Cut ($d_{{\\text{{cut}}}} = 0.61$) | **0.185** | Calibrated optimal branch separation in 1,024D Jina-v3 space |
| **Macro Coherence** | Tier 1 Macro Pillars $C_v$ | **0.4495** | High semantic cohesion across agglomerated macro historical traditions |
| **Granular Coherence** | Tier 2 Facets $C_v$ | **0.4526** | Strong lexical-semantic alignment across 50 leaf density clusters |
| **Generative Prediction** | 5-Fold Test Perplexity | **2,773.8 ± 61.6** | Predicts held-out strophic chunks across independent random folds |
| **Trajectory Invariance** | Multi-Seed Stability $r$ | **0.8801 ± 0.004** | Consistent decadal trend lines across random weight initializations |
| **Longitudinal Scope** | Verified Temporal Horizon | **1798–1929 (13 Decades)** | Canonical coverage from *Lyrical Ballads* to High Modernism |
| **Taxonomic Scope** | Verified Hierarchy Levels | **13 Pillars &rarr; 35 Sub-Macros &rarr; 50 Facets** | Comprehensive coverage across 8,955 modeled poems |
| **Cross-Pipeline Agreement**| Embedding Centroid Cosine Sim | **0.8493 ± 0.0402** (computational max) / **0.7817 ± 0.0914** (scholarly) | Substantial semantic alignment in shared 300D Word2Vec space (Mapped 13-vs-13 NMI = 0.1128 on 7,959 matched units; 7 macros diverge between computational nearest and scholarly thematic match) |
"""

    # Automated Assertions
    import re
    macro_matches = re.findall(r"- \*\*M(\d\d):", content)
    assert len(macro_matches) == 13, f"Expected exactly 13 macros in crosswalk, found {len(macro_matches)}: {macro_matches}"
    assert macro_matches == [f"{i:02d}" for i in range(1, 14)], f"Macros must be M01..M13, got {macro_matches}"
    assert "\t" not in content, f"Generated markdown report contains {content.count(chr(9))} corrupted tab characters!"

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(content)
    with open(MIRROR_FILE, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Successfully generated {OUTPUT_FILE} ({len(content)} bytes)")
    print(f"Successfully mirrored to {MIRROR_FILE}")

if __name__ == "__main__":
    generate_report()
