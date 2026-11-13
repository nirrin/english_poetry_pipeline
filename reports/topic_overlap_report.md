# Thematic Overlap and Semantic Structure in English Poetry (1798–1929)

This report investigates the **thematic overlap** across the discovered topics from our 5,000-poem stratified sample. In computational literary analysis, overlap operates at two levels:
1. **Document Co-occurrence**: How frequently two topics appear together as the **Primary** and **Secondary** topics in the same poem.
2. **Continuous Semantic Correlation**: The degree to which topic probability scores move together across the entire corpus in embedding/c-TF-IDF space.

---

## 1. Visual Overview: Overlap Heatmaps (Top 20 Topics)

The dual heatmap below illustrates both dimensions:
- **Left Panel (A)**: Symmetrical count of poems where Topic X and Topic Y are co-assigned as Primary and Secondary.
- **Right Panel (B)**: Pearson correlation coefficient ($r$) between continuous document-topic score distributions.

![Top 20 Topic Overlap Heatmap](figures/top_20_topic_overlap_heatmap.png)

---

## 2. Global Overlap Summary Statistics

- **Mean Pairwise Topic Correlation**: **$-0.017$** (Median: **$-0.044$**)
  - *Key Finding*: The topic manifold is overwhelmingly **orthogonal**. Topics are not redundant duplicates; the vast majority capture distinct, independent aesthetic and conceptual spaces.
- **Polythematicity Ratio (Primary vs. Secondary Score)**: **$1.08$**
  - Average Primary Score: **$0.0255$** ($\pm 0.0043$)
  - Average Secondary Score: **$0.0235$** ($\pm 0.0026$)
  - Average Margin ($\Delta$): **$0.0020$**
  - *Literary Interpretation*: English poetry of this era is **intrinsically polythematic**. Poems rarely exhibit a single isolated theme in a vacuum; instead, poets routinely blend two complementary motifs (e.g., *Maritime voyage* + romantic *Longing*, or pastoral *Idyll* + *Mortality*).

---

## 3. Top Co-occurring Topic Pairs (Document Overlap)

| Rank | Topic A | Topic B | Co-occurring Poems | Semantic Correlation ($r$) | Representative Literary Synthesis |
|:---:|---|---|:---:|:---:|---|
| **1** | **Chivalry** | **Servitude** | **92** | $+0.773$ | Feudal allegiances, courtly service, sovereign power and subjection (Tennyson, Browning, Meredith) |
| **2** | **Solitude** | **Idyll** | **73** | $+0.623$ | Romantic solitary nature contemplation, verdant garden retreats (Wordsworth, Keats, Dickinson) |
| **3** | **Mortality** | **Idyll** | **66** | $+0.495$ | Pastoral elegy, mortal transience amid blooming nature (Shelley's *Adonais*, Meredith, Rossetti) |
| **4** | **Idyll** | **Hermitage** | **61** | $+0.571$ | Sacred rural sanctuary, border landscapes, monastic retreat (Amy Lowell, Scott, Rossetti) |
| **5** | **Mortality** | **Ruin** | **60** | $+0.456$ | Architectural and bodily decay, ruins of time, banquet transience (Hood, Lampman, Keats) |
| **6** | **Solitude** | **Exile** | **58** | $+0.481$ | Wandering exile, Scottish Highland clearance, solitary displacement (Hemans, Mary Robinson) |
| **7** | **Solitude** | **Nocturne** | **54** | $+0.525$ | Nighttime contemplation, solitary starlight, nocturnal solitude (Hemans, Dickinson, Teasdale) |
| **8** | **Servitude** | **Exile** | **48** | $+0.386$ | Political oppression, captive displaced populations, abolitionist laments (Swinburne, Browning) |
| **9** | **Solitude** | **Hermitage** | **46** | $+0.608$ | Solitary hermit, forest retreat, spiritual isolation (Dickinson, Lowell) |
| **10** | **Love** | **Idyll** | **45** | $+0.515$ | Pastoral romance, lovers in natural garden settings (Rossetti, Swinburne, Dunbar) |
| **11** | **Love** | **Longing** | **42** | $+0.690$ | Lyric romance, unrequited desire, absence and physical distance (Millay, Teasdale, Rossetti) |
| **12** | **Love** | **Eulogy** | **40** | $+0.625$ | Love lyrics composed as song/hymn, celebratory musical devotion (Whitman, Dunbar) |

---

## 4. Semantic Affinity Clusters (High Positive Correlation)

Topics that exhibit the highest correlation in continuous semantic space ($r > 0.60$) group into coherent literary clusters:

1. **The Heroic, Feudal & Martial Nexus**:
   - `Chivalry` $\leftrightarrow$ `Servitude` ($r = +0.773$)
   - `Valor` $\leftrightarrow$ `Warfare` ($r = +0.792$)
   - `Chivalry` $\leftrightarrow$ `Desolation` ($r = +0.598$)
2. **The Introspective Lyric & Nocturnal Nexus**:
   - `Love` $\leftrightarrow$ `Longing` ($r = +0.690$)
   - `Nocturne` $\leftrightarrow$ `Hermitage` ($r = +0.632$)
   - `Solitude` $\leftrightarrow$ `Idyll` ($r = +0.623$)
3. **The Melancholic & Elegiac Nexus**:
   - `Eulogy` $\leftrightarrow$ `Longing` ($r = +0.655$)
   - `Love` $\leftrightarrow$ `Eulogy` ($r = +0.625$)
   - `Eulogy` $\leftrightarrow$ `Exile` ($r = +0.575$)

---

## 5. Orthogonal & Mutually Exclusive Topics (Negative Correlation)

Certain topic pairs rarely or never co-occur ($0$ co-occurring poems; $r < -0.50$), marking sharp boundary lines between poetic traditions:

- **`Chivalry` vs. `Orientalism`** ($r = -0.740$, 0 poems): British medieval Arthurian romance occupies an entirely separate imaginative geography from Middle Eastern/Persian romances (e.g., Moore's *Lalla Rookh*).
- **`Chivalry` vs. `Hermitage`** ($r = -0.593$, 0 poems): Martial, active courtly knighthood opposes quietist monastic solitude.
- **`Servitude` vs. `Turmoil`** ($r = -0.587$, 0 poems): Ethical/religious anti-slavery verse is structurally distinct from domestic/whimsical dialect tumult.
- **`Orientalism` vs. `Desolation`** ($r = -0.527$, 0 poems): Luxurious orientalist aesthetics contrast sharply with cold gothic/mortal decay.
- **`Longing` vs. `Warfare`** ($r = -0.633$): Intimate subjective yearning vs. exterior battlefield mechanics.

---

## 6. Associated Files
- **Figure**: [top_20_topic_overlap_heatmap.png](file:///var/home/nir/workspace/english_poetry_pipeline/reports/figures/top_20_topic_overlap_heatmap.png)
- **Pairwise Overlap Data**: [topic_pairwise_overlap.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/trends/topic_pairwise_overlap.csv)
- **Primary-Secondary Topic Assignments**: [discovered_top_two_topics.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/discovered_top_two_topics.csv)
