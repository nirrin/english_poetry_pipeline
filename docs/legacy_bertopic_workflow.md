# Historical BERTopic workflow and results

Preserved from the pre-v0.6 README. Commands, corpus counts, labels, and validation claims below describe earlier work and are not the supported reproduction procedure. See the repository README for current gates.

# English Poetry Pipeline (1798–1929)
### Reproducible Corpus Construction, MinHash Canonical Deduplication, and Unsupervised Topic Discovery

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![BERTopic](https://img.shields.io/badge/Model-BERTopic%20%2B%20Llama%203-orange.svg)](https://maartengr.github.io/BERTopic/)

An end-to-end, reproducible computational pipeline for constructing an auditable research corpus of English poetry (1798–1929) from Project Gutenberg, executing MinHash deduplication, drawing a stratified 5,000-poem sample across 14 decades, discovering 59 granular thematic clusters using high-resolution manifold clustering, and modeling their temporal evolution.

---

## Visual Overview: Top 10 Topics Over Time (1798–1929)

![Top 10 Poetry Topics Over Time (1798–1929)](reports/figures/top_10_topics_over_time.png)

*Figure 1: Evolution of the top 10 discovered poetry topics across 14 decades (1790s through 1920s), showing percentage prevalence, faceted small multiples with peak annotations, a decadal prevalence heatmap, and continuous semantic alignment curves.*

---

## Key Pipeline Deliverables

1. **Corpus B Extraction & Canonical Deduplication**:
   - Downloaded and parsed **150 Project Gutenberg poetry collections** (1798–1929).
   - Extracted **9,951 poem spans** using structural heading heuristics, roman-numeral segmentation, and boundary markers.
   - Identified 73 near-duplicate candidate pairs via MinHash LSH and fuzzy string matching; adjudicated and consolidated into **9,767 unique canonical works** (`data/dedup/v2/analysis_ready_B.csv`).
2. **Stratified 5,000-Poem Sample**:
   - Built a balanced, reproducible sample of **5,000 canonical poems** (`data/sample/sample_5000.csv`, seed=1798) stratified across 14 decades and key poetic sub-genres.
3. **Unsupervised Granular Topic Discovery (59 Topics)**:
   - High-resolution UMAP (10 neighbors, 10 components, cosine metric) + HDBSCAN leaf clustering + BM25 c-TF-IDF.
   - Discovered **59 distinct, balanced thematic clusters** (largest cluster is only 5.5% of corpus).
   - Strict 1-word scholarly thematic labels synthesized via local instruction LLM (Llama 3).
4. **Decadal Trend Analysis & Visualizations**:
   - Complete decadal prevalence matrices across all 14 decades (1790s–1920s).
   - Primary and secondary topic assignments for all 5,000 poems (`data/topics/discovered_top_two_topics.csv`).
   - Publication-ready 300 DPI figures (`reports/figures/`).

---

## Top 10 Discovered Poetry Topics

| Rank | Topic ID | 1-Word Label | Count | Share | Peak Decade | Top Keywords | Representative Poets |
|:---:|:---:|---|:---:|:---:|:---:|---|---|
| **1** | **0** | **Mortality** | 276 | 5.5% | 1790s / 1910s (20.0% / 7.7%) | prometheus, manuscript, pan, apollo | George Meredith, Thomas Hood, John Keats |
| **2** | **9** | **Solitude** | 254 | 5.1% | 1810s / 1900s (50.0% / 9.3%) | hiawatha, shelley, water, wind, forest | Felicia Hemans, Alfred Tennyson, Walt Whitman |
| **3** | **4** | **Chivalry** | 214 | 4.3% | 1850s / 1890s (5.5% / 5.4%) | lancelot, arthur, knight, gareth, queen | Thomas Hood, George Meredith, Robert Browning |
| **4** | **3** | **Nocturne** | 210 | 4.2% | 1830s / 1890s (10.1% / 6.0%) | moon, bright, night, light, stars, sky | Felicia Hemans, Emily Dickinson, Sara Teasdale |
| **5** | **2** | **Love** | 199 | 4.0% | 1860s / 1920s (8.8% / 8.0%) | love, dear, kiss, heart, lovers, lips | Christina Rossetti, Swinburne, Paul Laurence Dunbar |
| **6** | **5** | **Saga** | 197 | 3.9% | 1850s / 1900s (6.5% / 6.9%) | sigurd, juan, folk, niblungs, gunnar | Thomas Hood, Robert Browning, William Morris |
| **7** | **1** | **Maritime** | 184 | 3.7% | 1790s / 1890s (20.0% / 6.5%) | sea, ship, sail, waves, wind, ocean | Thomas Hood, Emily Dickinson, George Meredith |
| **8** | **6** | **Idyll** | 172 | 3.4% | 1810s / 1860s (10.0% / 4.9%) | endymion, rose, sings, bird, roses | George Meredith, Emily Dickinson, Julia Dorr |
| **9** | **8** | **Hermitage** | 164 | 3.3% | 1790s / 1830s (13.3% / 5.9%) | marmion, clare, saint, palmer, eustace | Amy Lowell, Christina Rossetti, Emily Dickinson |
| **10** | **7** | **Servitude** | 161 | 3.2% | 1840s–1860s (7.2% / 8.8%) | freedom, god, slave, slavery, prayer | Algernon Swinburne, Robert Browning, Meredith |

---

## Repository Structure

```
├── manifests/
│   ├── corpus_A_canonical_100.csv         # 100 canonical Gutenberg volume manifest
│   └── corpus_B_broad_150.csv             # 150 broad research corpus manifest
├── data/
│   ├── sample/
│   │   └── sample_5000.csv                # 5,000 stratified canonical poems (seed=1798)
│   ├── topics/
│   │   ├── discovered_60_topics.csv       # 59 discovered topics with 1-word titles & keywords
│   │   └── discovered_top_two_topics.csv  # Primary & secondary topic extractions per poem
│   ├── trends/
│   │   ├── discovered_primary_topic_pct_by_decade.csv  # Decadal share percentages (%)
│   │   ├── discovered_primary_topic_counts_by_decade.csv
│   │   └── discovered_60_trends_by_decade.csv          # Continuous cosine scores
│   ├── review_decisions.csv               # Adjudicated candidate duplicate pairs
│   └── fuzzy_candidates.csv
├── scripts/
│   ├── 01_download.py                     # Book-level Gutenberg text retriever
│   ├── 02_prepare.py                      # License header/footer cleaning
│   ├── 02c_parse_and_segment.py           # Multi-heuristic poem span parser
│   ├── 03_extract.py                      # Raw span extractor
│   ├── 04_minhash_candidates.py           # MinHash LSH near-duplicate detector
│   ├── 05_canonicalize.py                 # Candidate adjudicator & canonical merger
│   ├── 06_sample.py                       # Stratified sampling engine (N=5,000)
│   ├── 07_fit_bertopic.py                 # Baseline BERTopic model trainer
│   ├── 08_audit.py                        # Dataset verification & checksum auditor
│   ├── 10_apply_taxonomy.py               # Zero-shot evaluation against controlled taxonomies
│   ├── 11_discover_granular_topics.py     # High-resolution discovery & LLM labeling
│   └── 12_plot_topics_over_time.py        # Publication-ready figure generator
├── reports/
│   ├── figures/
│   │   ├── top_10_topics_over_time.png    # Composite multi-panel figure (300 DPI)
│   │   ├── top_10_topics_over_time.svg    # Scalable vector graphics
│   │   └── top_10_topics_line_plot.png    # Focused decadal trend lines
│   ├── top_10_topics_over_time_report.md  # Detailed historical analysis of top 10 topics
│   ├── discovered_60_topics_report.md     # Registry of all 59 discovered topics
│   └── complete_taxonomy_60_report.md
├── requirements-base.txt
├── requirements-topic.txt
├── SAMPLING_DESIGN.md                     # Theoretical & empirical sampling rationale
└── README_START_HERE.md                   # Low-level architecture & pipeline specifications
```

---

## Step-by-Step Reproduction Guide

### 1. Environment Setup
```bash
git clone https://github.com/nirrin/english_poetry_pipeline.git
cd english_poetry_pipeline

# Setup virtual environment
uv venv
source .venv/bin/activate

# Install dependencies
uv pip install -r requirements-base.txt -r requirements-topic.txt
uv pip install matplotlib seaborn
```

### 2. Download and Parse Project Gutenberg Texts
```bash
python scripts/01_download.py
python scripts/02_prepare.py
python scripts/02c_parse_and_segment.py
python scripts/03_extract.py
```

### 3. Canonical Deduplication & Sampling
```bash
python scripts/04_minhash_candidates.py
python scripts/05_canonicalize.py
python scripts/06_sample.py --seed 1798 --sample-size 5000
python scripts/08_audit.py
```

### 4. Topic Discovery & LLM Labeling
Ensure a local Ollama server is running with `llama3`:
```bash
ollama serve &
python scripts/11_discover_granular_topics.py --nr-topics 60
```

### 5. Generate Figures & Decadal Trends
```bash
python scripts/12_plot_topics_over_time.py
```

---

## Citation & Provenance
- All source texts derive from public-domain collections hosted by [Project Gutenberg](https://www.gutenberg.org/).
- Methodological lineage follows the two-tier publication verification standards established in Phase 1 of the Project Gutenberg English Verse Corpus.
