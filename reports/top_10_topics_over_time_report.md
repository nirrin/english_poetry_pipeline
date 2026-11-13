# Evolution of the Top 10 English Poetry Topics Over Time (1798–1929)
*Strict 1-Word Thematic Formulation*

This report analyzes the temporal dynamics of the **top 10 discovered topics** across our stratified sample of 5,000 poems (Corpus B, 150 Project Gutenberg volumes, 1798–1929). Each topic title is formulated as a **single, distinct abstract noun**.

Together, these top 10 topics encompass **2,031 poems (40.6% of the corpus)**.

---

## 1. Visualizations

### A. Multi-Panel Composite Analysis
1. **Decadal Prevalence Overlay**: Comparative trajectory of percentage shares across 14 decades.
2. **Small Multiples Grid**: Individual facet per topic showing trend line, filled area, and peak percentage.
3. **Prevalence Heatmap**: Matrix of exact decadal percentage shares.
4. **Continuous Semantic Intensity**: Mean document-topic similarity across time.

![Top 10 Poetry Topics Over Time (1798–1929)](figures/top_10_topics_over_time.png)

---

### B. Focused Prevalence Line Chart
![Top 10 Poetry Topics Line Chart](figures/top_10_topics_line_plot.png)

---

## 2. Top 10 Topics Profile & Corpus Frequency

| Rank | Topic ID | 1-Word Label | Poems | Share | Peak Decade | Peak Share | Core Literary Motif | Key Keywords | Representative Poets |
|:---:|:---:|---|:---:|:---:|:---:|:---:|---|---|---|
| **1** | **0** | **Mortality** | 276 | 5.52% | 1790s / 1910s | 20.0% / 7.7% | Tragic fate, mortal transience, Prometheus, suffering | prometheus, manuscript, 1824, pan, apollo | George Meredith, Thomas Hood, John Keats |
| **2** | **9** | **Solitude** | 254 | 5.08% | 1810s / 1900s | 50.0% / 9.3% | Solitary contemplative landscape, wilderness wanderer | hiawatha, shelley, water, wind, forest, beauty | Felicia Hemans, Alfred Tennyson, Walt Whitman |
| **3** | **4** | **Chivalry** | 214 | 4.28% | 1850s / 1890s | 5.5% / 5.4% | Arthurian romance, courtly knighthood, medievalism | lancelot, arthur, knight, gareth, queen, knights | Thomas Hood, George Meredith, Robert Browning |
| **4** | **3** | **Nocturne** | 210 | 4.20% | 1830s / 1890s | 10.1% / 6.0% | Nightscape, moonlight, celestial sorrow, starlight | moon, bright, night, light, deep, stars, sky | Felicia Hemans, Emily Dickinson, Sara Teasdale |
| **5** | **2** | **Love** | 199 | 3.98% | 1860s / 1920s | 8.8% / 8.0% | Erotic devotion, lyric courtship, romantic passion | love, dear, kiss, heart, lovers, lips | Christina Rossetti, Swinburne, Paul Laurence Dunbar |
| **6** | **5** | **Saga** | 197 | 3.94% | 1850s / 1900s | 6.5% / 6.9% | Heroic legend, Norse epic, Germanic monarchs, myth | sigurd, juan, folk, niblungs, gunnar, king, volsung | Thomas Hood, Robert Browning, William Morris |
| **7** | **1** | **Maritime** | 184 | 3.68% | 1790s / 1890s | 20.0% / 6.5% | Seafaring, ocean voyages, ships, waves, sea ballad | sea, ship, sail, waves, wind, ocean, deck | Thomas Hood, Emily Dickinson, George Meredith |
| **8** | **6** | **Idyll** | 172 | 3.44% | 1810s / 1860s | 10.0% / 4.9% | Pastoral blossoms, floral garden, verdant verse | endymion, rose, sings, bird, roses, green | George Meredith, Emily Dickinson, Julia Dorr |
| **9** | **8** | **Hermitage** | 164 | 3.28% | 1790s / 1830s | 13.3% / 5.9% | Border romance, monastic retreat, holy pilgrim | marmion, clare, saint, palmer, eustace, abbot | Amy Lowell, Christina Rossetti, Emily Dickinson |
| **10** | **7** | **Servitude** | 161 | 3.22% | 1840s–1860s | 7.2% / 8.8% | Abolitionism, spiritual bondage, divine deliverance | freedom, god, slave, slavery, lord, prayer | Algernon Swinburne, Robert Browning, Meredith |

---

## 3. Decadal Share Data Table (% of Decade's Poems)

| ID | 1-Word Label | 1790s | 1800s | 1810s | 1820s | 1830s | 1840s | 1850s | 1860s | 1870s | 1880s | 1890s | 1900s | 1910s | 1920s |
|:---:|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **0** | **Mortality** | 20.0% | 2.7% | - | 11.1% | 3.4% | 2.0% | 2.8% | 2.3% | 7.9% | 4.2% | 2.8% | 1.3% | 7.7% | 4.5% |
| **9** | **Solitude** | 10.0% | 4.5% | 50.0% | 3.8% | 4.2% | 2.3% | 7.5% | 8.2% | 5.4% | 2.9% | 4.7% | 9.3% | 4.8% | 3.9% |
| **4** | **Chivalry** | - | 4.5% | - | 2.4% | 1.7% | 2.6% | 5.5% | 2.0% | 3.8% | 2.6% | 5.4% | 3.7% | 3.1% | 3.9% |
| **3** | **Nocturne** | 3.3% | 5.4% | - | 8.2% | 3.4% | 0.7% | 3.0% | 1.6% | 3.0% | 3.2% | 6.0% | 4.5% | 4.4% | 3.5% |
| **2** | **Love** | - | - | - | 0.3% | - | - | 5.3% | 8.8% | 2.0% | 4.5% | 2.0% | 4.0% | 3.9% | 8.0% |
| **5** | **Saga** | - | 1.8% | 10.0% | 0.3% | 0.8% | 3.9% | 6.5% | 4.9% | 4.6% | 0.6% | 4.8% | 6.9% | 2.3% | 2.2% |
| **1** | **Maritime** | 20.0% | 2.7% | - | 2.2% | 5.9% | 1.6% | 4.3% | 2.9% | 2.9% | 2.3% | 6.5% | 3.2% | 2.8% | 2.7% |
| **6** | **Idyll** | 3.3% | - | 10.0% | 2.7% | 0.8% | 1.6% | 1.3% | 4.9% | 3.6% | 3.9% | 3.0% | 4.5% | 3.4% | 3.5% |
| **8** | **Hermitage** | 13.3% | 0.9% | - | 1.1% | 2.5% | 2.0% | 1.3% | 3.9% | 2.1% | 2.9% | 3.2% | 3.5% | 4.1% | 4.7% |
| **7** | **Servitude** | - | 0.9% | - | 1.9% | 3.4% | 7.2% | 4.5% | 8.8% | 3.0% | 3.9% | 2.4% | 3.7% | 2.3% | 1.0% |

---

## 4. Historical Trajectory Highlights
1. **Abolitionist & Civil War Crest (*Servitude - Topic 7*)**: Climbs in the 1830s–1840s (**3.4%–7.2%**) and peaks at **8.8% in the 1860s** during the American Civil War, reflecting antebellum abolitionism and religious anti-slavery verse, before falling to **1.0% in the 1920s**.
2. **Victorian Romantic Revival (*Chivalry & Saga - Topics 4 & 5*)**: Shows twin crests in the 1850s (**5.5%–6.5%**) and the 1890s–1900s (**5.4%–6.9%**), driven by Tennyson's Arthurian revival, William Morris's northern epics, and late Victorian neo-medievalism.
3. **Bimodal Lyric Eroticism (*Love - Topic 2*)**: Displays two historical waves: first in the **1860s (8.8%)** with the Pre-Raphaelite aestheticism of Christina Rossetti and Swinburne, and again in the **1920s (8.0%)** with Modernist lyricism (Millay, Teasdale).
4. **Romantic and Edwardian Pastoralism (*Solitude & Idyll - Topics 9 & 6*)**: Anchors high Romantic nature verse and experiences an Edwardian revival in the **1900s (9.3%)**.

---

## 5. Artifact & Code References
- **Visualization Script**: [scripts/12_plot_topics_over_time.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/12_plot_topics_over_time.py)
- **High-Resolution Figures**:
  - Composite Multi-Panel Plot: [top_10_topics_over_time.png](file:///var/home/nir/workspace/english_poetry_pipeline/reports/figures/top_10_topics_over_time.png)
  - Vector Graphics (SVG): [top_10_topics_over_time.svg](file:///var/home/nir/workspace/english_poetry_pipeline/reports/figures/top_10_topics_over_time.svg)
  - Focused Line Chart: [top_10_topics_line_plot.png](file:///var/home/nir/workspace/english_poetry_pipeline/reports/figures/top_10_topics_line_plot.png)
- **Data Tables**:
  - Topics Metadata: [data/topics/discovered_60_topics.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/discovered_60_topics.csv)
  - Decadal Shares (%): [data/trends/discovered_primary_topic_pct_by_decade.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/trends/discovered_primary_topic_pct_by_decade.csv)
  - Primary & Secondary Assignments: [data/topics/discovered_top_two_topics.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/discovered_top_two_topics.csv)
