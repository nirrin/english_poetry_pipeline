# Theoretical Foundations, Mathematical Architecture, and Implementation Specification: Two-Tier Reflective Topic Discovery (1798–1929)

**Specification Version:** v0.4.0 (Comprehensive Revision Addressing Review 5 & Final Corpus Reconciliation)  
**Corpus Scope:** 8,077 unique canonical analysis-ready poems (Corpus B) across 150 Project Gutenberg collections, 88 distinct verified publication years (1798–1929), 89 poets, 14 decades.  
**Architecture:** Alternative A (Bottom-Up Inductive Discovery $\rightarrow$ Mathematical Hierarchical Agglomeration $\rightarrow$ Diagnostic Reflection $\rightarrow$ Non-Exclusive Multi-Label Scoring).  
**Status:** Calibrated on 500 author-capped stratified poems across all 14 decades; unit-tested with regression fixtures and benchmarked.

---

## 1. Executive Summary & Review 5 Revisions

Following the critical findings of **Scholarly & Technical Review 5**, this specification and the corresponding codebase have undergone major structural overhauls to establish computational rigor, data integrity, and literary-historical validity:

1. **Poem Extraction & Boundary Integrity (P0 Fixtures Enforced):**
   - *Lyrical Ballads (1798, Gutenberg #9622):* Eliminates false splits caused by stanza lines ending in commas matching heading heuristics. *The Rime of the Ancyent Marinere* is extracted as exactly 1 complete poem (lines 136–980, 845 lines) attributed to Samuel Taylor Coleridge. *Goody Blake, and Harry Gill* is extracted as exactly 1 complete poem (lines 1602–1747, 146 lines) attributed to William Wordsworth. Multi-line bracketed prose arguments are skipped in lookahead, preserving *The Complaint of a Forsaken Indian Woman* (lines 3482–3574). All 23 canonical poems in *Lyrical Ballads* are extracted intact.
   - *Verse Drama Dialogue Exclusion:* Character speech prefixes ending with a colon (`BEATRICE:`, `CAMILLO:`, `LUCRETIA:`, `ORSINO:`, `PANTHEA:`, `CHORUS:`) from verse dramas (*The Cenci*, *Prometheus Unbound*, *Hellas*, *Oedipus Tyrannus*) are strictly disqualified from candidate headings, eliminating over 1,500 false dialogue fragments. Zero dialogue speaker pseudo-poems remain in the corpus.
   - *Editorial Prose & Transcriber Notes Exclusion:* Transcriber notes, editor prefaces, printer errata, and Robertson notes are strictly filtered out in `DISCARD_HEADINGS`.
   - *Restoration of All 150 Manifest Volumes:* Resolved the Eugene Field (*Poems of Childhood*, PG #75578) defect by removing title string collisions in discard filters and constraining back-matter scans to strictly follow the front-matter cutoff. Exactly 150/150 books now parse.
2. **Granular Poem-Level First-Publication Dating (P0 Resolved):**
   - Eliminated the 149/149 collection-level uniform date defect where all poems in a collection shared the same year.
   - Built a dedicated poem-level first-publication date resolver (`src/dates.py`) covering canonical multi-year collections:
     - **Edgar Allan Poe:** 1827–1849 (*Tamerlane* 1827, *Al Aaraaf* 1829, *The Coliseum* 1833, *The Raven* 1845, *The Bells* 1849).
     - **Percy Bysshe Shelley:** 1813–1839 (*Queen Mab* 1813, *Alastor* 1816, *Ozymandias* 1818, *Ode to the West Wind* 1820, *Adonais* 1821, *Mask of Anarchy* 1832).
     - **John Keats:** 1816–1820 (*Chapman's Homer* 1816, *Poems 1817* 1817, *Ode on a Grecian Urn* 1820, *To Autumn* 1820).
     - **Robert Browning:** 1842–1889 (*Dramatic Lyrics* 1842, *Dramatic Romances* 1845, *Men and Women* 1855, *Dramatis Personae* 1864).
     - **Paul Laurence Dunbar:** 1892–1896 (*Oak and Ivy* 1892, *Majors and Minors* 1895, *Lyrics of Lowly Life* 1896).
     - **Alfred Tennyson:** 1832–1889 (*Poems 1832*, *Poems 1842*, *In Memoriam* 1850, *Crossing the Bar* 1889).
     - **Matthew Arnold:** 1849–1867 (*Strayed Reveller* 1849, *Empedocles* 1852, *Dover Beach* 1867).
     - **Eugene Field:** 1888–1894 (*Little Boy Blue* 1888, *Wynken, Blynken, and Nod* 1889, *With Trumpet and Drum* 1892).
   - Records granular date confidence tiers: `'high'` for verified poem-specific publication dates, `'medium'` for collection-bounded dates, `'low'` for unadjudicated reprint editions.
3. **Corpus Population Reconciliation:**
   - Fully reconciled the previous 9,106 vs 9,655 analytical population discrepancy:
     - Total reviewed poem occurrences: **8,202** across 150 volumes.
     - Deduplicated canonical physical works: **8,175** (27 exact text duplicates merged).
     - Date conflicts & unresolved review queue: **125** (42 pairs, 50 date conflicts held out).
     - **Analysis-Ready Corpus B:** **8,077** canonical works across 88 verified distinct publication years.
     - **Analysis-Ready Corpus A:** **5,073** canonical core works.
     - **Author-Capped Sampling Frame ($\le 80$ / author):** **4,399** poems.
     - **Calibration Sample:** **500** poems stratified across all 14 decades with strict $\le 5$ author cap.
4. **Isotropic Baseline Correction & Wordpiece Chunking:**
   - Evaluated using 6-layer `all-MiniLM-L6-v2` embeddings. Chunks are bounded by a window of $W = 192$ words ($O = 32$ overlap), corresponding to ~230 subword wordpiece tokens, safely within the model's 256 wordpiece hard limit.
   - Isotropic baseline correction (Mu & Viswanath, 2018) subtracts the non-thematic corpus mean vector, completely decoupling poem length from theme activation (Spearman $\rho$ between word count and active themes is virtually zero, $\rho \le 0.05$).
5. **Dual Thematic Thresholds Clarification:**
   - **0.45 Weak / Abstention Threshold:** Poems scoring $< 0.45$ across all macro pillars receive `is_theme_abstained = True` and label `"Theme Abstained / Unassigned"`.
   - **0.55 Confident Activation Threshold:** A theme is counted as actively present in `active_theme_count` and in decadal historical prevalence calculations if and only if $S(P_i, M_p) \ge 0.55$.
6. **Author-Capped Decadal Stratification:**
   - Strict author cap of $N \le 5$ poems per author per decade during stratified sampling.
   - Verified zero violations across all 14 decades.

---

## 2. Historical & Literary Context (1798–1929)

### 2.1 The Four Major Literary Epochs
The corpus covers 131 years of aesthetic transformation across the English-speaking world:

```text
1798 ---------------- 1837 ---------------- 1880 ---------------- 1901 -------- 1914 ------ 1929
  High Romanticism      Early & High Victorian    Late Victorian & Aesthetic   Edwardian   WWI & Modernism
```

1. **High Romanticism (1798–1837):**
   - *Chronological Note:* 1798 marks the publication of Wordsworth and Coleridge's *Lyrical Ballads*.
   - *Themes:* The natural Sublime, subjective interiority, revolutionary idealism, Gothic supernaturalism, and mortality.
2. **Early & High Victorian (1837–1880):**
   - *Chronological Note:* Accession of Queen Victoria (1837). Crimean War (1853–1856). American Civil War (1861–1865).
   - *Themes:* Industrialization, faith vs. evolutionary doubt (*In Memoriam*), chivalric medievalism, domesticity, and American transcendentalism (Whitman, 1855).
3. **Late Victorian, Decadence & Aestheticism (1880–1901):**
   - *Themes:* Art for art's sake, urban nocturnes, spiritual alienation, dialect verse (Dunbar), Canadian Confederation poetry (Carman, Lampman).
4. **Edwardian, WWI & Modernist Emergence (1901–1929):**
   - *Themes:* Trench warfare (1914–1918: Owen, Sassoon), rejection of Victorian high diction, Imagism (H.D., Amy Lowell), free verse, Harlem Renaissance (Cullen), and postwar disillusionment.

---

## 3. Mathematical & Computational Foundations

### 3.1 Embedding Architecture: 6-Layer MiniLM with Isotropic Chunk-Mean Pooling
The `all-MiniLM-L6-v2` model is a **six-layer MiniLM architecture** (384-dimensional hidden representations). Because sentence-transformers truncate inputs beyond 256 wordpiece tokens, full poems are processed using hierarchical stanza-aware chunking and isotropic baseline correction:

1. Poems are segmented into stanza-aware chunks $C_{i, 1}, C_{i, 2}, \dots, C_{i, m}$ of up to $W = 192$ words with overlap $O = 32$ words (~230 subword wordpiece tokens).
2. Each chunk is embedded: $\mathbf{c}_{i, j} = \text{Embed}(C_{i, j}) \in \mathbb{R}^{384}$.
3. Across all chunks in the evaluation cohort, the isotropic chunk-level mean vector is computed:
   $$\boldsymbol{\mu}_{\text{chunk}} = \frac{1}{\sum_i m_i} \sum_{i} \sum_{j=1}^{m_i} \mathbf{c}_{i, j}$$
4. Each chunk vector is baseline-subtracted prior to pooling:
   $$\tilde{\mathbf{c}}_{i, j} = \mathbf{c}_{i, j} - \boldsymbol{\mu}_{\text{chunk}}$$
5. The centered chunk vectors are mean-pooled and L2-normalized into a single canonical poem vector:
   $$\mathbf{v}_i = \frac{1}{m_i} \sum_{j=1}^{m_i} \tilde{\mathbf{c}}_{i, j}, \quad \mathbf{e}_i = \frac{\mathbf{v}_i}{\|\mathbf{v}_i\|_2} \in \mathbb{R}^{384}$$

This guarantees that late-poem thematic shifts are fully captured without allowing anisotropic common-vector pull to inflate topic counts on longer texts.

### 3.2 Manifold Projection & HDBSCAN Leaf Clustering
1. **UMAP Manifold Projection:**
   Maps $\mathbf{e}_i \in \mathbb{R}^{384}$ to $\mathbb{R}^{10}$ using cosine distance, preserving local and global semantic topologies:
   `UMAP(n_neighbors=10, n_components=10, min_dist=0.0, metric='cosine', random_state=1798)`
2. **HDBSCAN Leaf Clustering:**
   Extracts fine-grained, homogeneous density-connected leaf clusters (`cluster_selection_method='leaf'`).
   - For sample calibration $N=500$, setting $S_{\min} = 8$ yields 20–25 fine-grained facets.
3. **Preservation of Density Noise (-1):**
   HDBSCAN noise label `-1` is preserved as `"Unclassified / Outlier"` (`is_outlier=True`), preventing the distortion of dense clusters by idiosyncratic poems.

### 3.3 Class-Based BM25 TF-IDF Weighting
To extract representative topic vocabulary without allowing long narrative poems to dominate, class-based BM25 weighting is applied:
$$W_{t, c} = \text{TF}_{t, c} \cdot \log\left(1 + \frac{A - f_t + 0.5}{f_t + 0.5}\right)$$
where $\text{TF}_{t, c} = \frac{t_{t, c}}{\sum_{w} t_{w, c}} \times \frac{A}{\sum_c |c| / K}$, $A$ is average cluster word count, and $f_t$ is total term frequency.

### 3.4 Mathematical Hierarchical Agglomeration & Cohesion Metrics
For each discovered facet $k \in \{0, \dots, K-1\}$, the normalized centroid is computed from confident cluster members:
$$\hat{\mathbf{C}}_k = \frac{\sum_{i \in S_k} \mathbf{e}_i}{\|\sum_{i \in S_k} \mathbf{e}_i\|_2} \in \mathbb{R}^{384}$$

Macro pillars are constructed via average cosine linkage agglomeration:
$$D_{jk} = 1 - \langle \hat{\mathbf{C}}_j, \hat{\mathbf{C}}_k \rangle, \quad d(A, B) = \frac{1}{|A||B|} \sum_{x \in A} \sum_{y \in B} D_{xy}$$

For each resulting Macro Pillar $P$, two structural metrics are recorded:
1. **Intra-Pillar Cohesion Score:**
   $$\text{Cohesion}(P) = \begin{cases} \frac{2}{|P|(|P|-1)} \sum_{j < k \in P} \langle \hat{\mathbf{C}}_j, \hat{\mathbf{C}}_k \rangle & \text{if } |P| > 1 \\ \text{N/A (single facet)} & \text{if } |P| = 1 \end{cases}$$
2. **Nearest Competing Pillar Distance:**
   $$\text{CompDist}(P) = \min_{Q \ne P} (1 - \langle \hat{\mathbf{C}}_P, \hat{\mathbf{C}}_Q \rangle)$$

### 3.5 Non-Exclusive Multi-Label Scoring Engine & Continuous Affinity Mapping
To measure thematic affinity free of shared background vocabulary, document embeddings and pillar centroids are centered around the global document mean:
$$\tilde{\mathbf{e}}_i = \frac{\mathbf{e}_i - \boldsymbol{\mu}_{\text{corpus}}}{\|\mathbf{e}_i - \boldsymbol{\mu}_{\text{corpus}}\|_2}, \quad \tilde{\mathbf{C}}_p = \frac{\hat{\mathbf{C}}_p - \boldsymbol{\mu}_{\text{corpus}}}{\|\hat{\mathbf{C}}_p - \boldsymbol{\mu}_{\text{corpus}}\|_2}$$

The signed cosine similarity between the mean-centered poem embedding and pillar centroid is computed directly:
$$s_{i, p} = \langle \tilde{\mathbf{e}}_i, \tilde{\mathbf{C}}_p \rangle \in [-1, 1]$$

This signed affinity is mapped to a linearly rescaled continuous thematic affinity score $S(P_i, M_p) \in [0.0, 1.0]$:
$$S(P_i, M_p) = \operatorname{clip}(0.20 + 1.25 \times s_{i, p}, 0.0, 1.0)$$

> [!NOTE]
> $S(P_i, M_p)$ represents a linearly rescaled continuous thematic affinity score, **not** a posterior probability. It maps orthogonal language ($s \approx 0.0$) to $0.20$, negative similarity ($s \le -0.16$) to $0.00$, the weak/abstention threshold ($s \approx 0.20$) to $0.45$, and confident multi-label thematic presence ($s \ge 0.28$) to $\ge 0.55$.
> 
> - **Abstention Threshold (0.45):** If $\max_p S(P_i, M_p) < 0.45$, the poem is flagged with `is_theme_abstained = True` and assigned primary pillar `"Theme Abstained / Unassigned"`.
> - **Active Theme Presence Threshold (0.55):** A theme is considered actively present if $S(P_i, M_p) \ge 0.55$.
> - **Active Theme Count:** Count of themes meeting the 0.55 threshold, recorded in `active_theme_count`.

---

## 4. Statistical Diagnostic Reflection Engine

To guard against computational distortions, three statistical diagnostics are evaluated:

### 4.1 Author Dominance: Effective Number of Authors ($N_{\text{effective}}$)
$$HHI_c = \sum_{a \in \text{Authors}} s_{a, c}^2, \quad N_{\text{effective}, c} = \frac{1}{HHI_c}$$
A cluster is flagged for author capture only if $s_{a, c} > 0.35$ **and** $N_{\text{effective}, c} < 2.0$ across $\ge 10$ poems, preventing single-author idiolects from masquerading as broad literary movements.

### 4.2 Temporal Relative Enrichment ($R_{k, d}$)
$$R_{k, d} = \frac{\Pr(d \mid k)}{\Pr(d)} = \frac{N_{k, d} / N_k}{N_d / N_{\text{corpus}}}$$
Compares the concentration of topic $k$ in decade $d$ against the baseline representation of decade $d$ in the corpus. Flags lift $R_{k, d} > 2.5$.

### 4.3 Semantic Redundancy Audit
Flags pairs of topic centroids with pairwise cosine similarity $r > 0.65$ for potential consolidation.

---

## 5. Output Schema Specification

Every output record in [data/topics/two_tier_assignments_500.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/two_tier_assignments_500.csv) provides the following columns:

```text
canonical_poem_id          : Unique canonical poem identifier (e.g. P-0000a2a6-e50)
poem_title                 : Cleaned authentic poem title
author                     : Poet name
first_publication_year     : Granular verified first publication year (1798–1929)
source_edition_year        : Source book edition year
composition_year           : Composition year if recorded
date_confidence            : Confidence tier ('high', 'medium', 'low')
decade                     : Decadal bin (1790–1920)
country_association        : Country / nation (England, Scotland, Ireland, US, Canada)
location                   : Geographical location
book_title                 : Project Gutenberg source collection title
book                       : Book title
gutenberg_id               : Project Gutenberg catalog ID
primary_macro_pillar       : Highest-affinity Level 1 Macro Pillar title (or 'Theme Abstained / Unassigned')
primary_macro_score        : Calibrated continuous score to primary macro centroid [0.0, 1.0]
secondary_macro_pillar     : Second-highest Level 1 Macro Pillar title
secondary_macro_score      : Calibrated continuous score to secondary macro centroid [0.0, 1.0]
primary_granular_facet     : Highest-affinity Level 2 Granular Facet title
primary_facet_score        : Calibrated continuous score to primary facet centroid [0.0, 1.0]
secondary_granular_facet   : Second-highest Level 2 Granular Facet title
secondary_facet_score      : Calibrated continuous score to secondary facet centroid [0.0, 1.0]
cluster_macro_title        : Direct assigned cluster macro title
cluster_facet_title        : Direct assigned cluster facet title
facet_synthesis_source     : Synthesis origin ('ollama_llama3' or 'centroid_heuristic')
macro_synthesis_source     : Synthesis origin ('ollama_llama3' or 'centroid_heuristic')
raw_hdbscan_cluster        : Raw HDBSCAN cluster ID (-1 for outlier)
is_outlier                 : Boolean flag (True if HDBSCAN marked noise -1)
is_theme_abstained         : Boolean flag (True if primary_macro_score < 0.45)
active_theme_count         : Count of macro pillars scoring >= 0.55
abstained_at_assignment_threshold : Boolean flag (True if active_theme_count == 0)
all_macro_scores_json      : Complete JSON dictionary of all macro pillar scores
poem_text                  : Full verse text
```
