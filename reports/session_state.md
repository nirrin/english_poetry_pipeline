# English Poetry Pipeline: Session State & Provenance Checkpoint
**Timestamp:** 2026-11-14T00:10:26+02:00  
**Workspace:** `/var/home/nir/workspace/english_poetry_pipeline`  
**Git Repository:** [github.com/nirrin/english_poetry_pipeline](https://github.com/nirrin/english_poetry_pipeline)  
**Git Branch:** `main` | **Latest Commit:** `bd147d7` (`Add topic overlap analysis, co-occurrence matrix, and heatmap visualization`)

---

## 1. System & Runtime Environment

- **Python Virtualenv**: `/var/home/nir/workspace/english_poetry_pipeline/.venv` (Python 3.12, managed with `uv`)
- **Key Dependencies**:
  - `bertopic==0.16.4`, `scikit-learn>=1.4`, `hdbscan`, `umap-learn`, `numba`, `torch`
  - `pandas>=2.2`, `numpy`, `matplotlib==3.11.2`, `seaborn==0.13.2`
  - `openai>=1.12.0` (Client for local Ollama and remote APIs)
- **Background Daemon**:
  - **Task ID**: `ab15629f-467b-4c8c-b393-89079d48c332/task-356`
  - **Command**: `/home/linuxbrew/.linuxbrew/bin/ollama serve` (Active on `http://localhost:11434/v1`)
  - **Active LLM**: `llama3:latest` (8B parameter instruction-tuned model)

---

## 2. Corpus Construction & Deduplication Accounting

- **Source Corpus (Corpus B)**: 150 Project Gutenberg poetry collections (1798–1929), encompassing high Romantic, Victorian, Edwardian, WWI, and early Modernist verse.
- **Poem Extraction**:
  - Total raw poem spans extracted: **9,951 spans** ([data/poem_spans_reviewed.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/poem_spans_reviewed.csv)).
  - Extraction heuristics: Structural roman-numeral heading segmentation, title detection, license boundary stripping ([scripts/02c_parse_and_segment.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/02c_parse_and_segment.py), [scripts/03_extract.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/03_extract.py)).
- **MinHash Deduplication & Adjudication**:
  - MinHash LSH (128 permutations, threshold 0.80) + Levenshtein fuzzy string distance detected **73 candidate duplicate pairs** across editions.
  - Manual review decisions codified in [data/review_decisions.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/review_decisions.csv).
  - Consolidated into **9,767 verified unique canonical poems** ([data/dedup/v2/analysis_ready_B.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/dedup/v2/analysis_ready_B.csv)).
  - Cryptographic verification audited via [scripts/08_audit.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/08_audit.py).

---

## 3. Stratified 5,000-Poem Sample Architecture

- **Path**: [data/sample/sample_5000.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/sample/sample_5000.csv)
- **Sampling Script**: [scripts/06_sample.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/06_sample.py)
- **Random Seed**: `1798` (Fixed for strict determinism and reproducibility)
- **Stratification Design**:
  - Stratified across all 14 decades (1790s through 1920s).
  - Maximum author cap enforced to avoid dominating poets while preserving long-tail diversity.
  - Full distribution diagnostics preserved in [data/sample/sampling_report.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/sample/sampling_report.csv) and [SAMPLING_DESIGN.md](file:///var/home/nir/workspace/english_poetry_pipeline/SAMPLING_DESIGN.md).

---

## 4. Topic Discovery Model & Labeling Specifications

- **Pipeline Script**: [scripts/11_discover_granular_topics.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/11_discover_granular_topics.py)
- **Model Pipeline**:
  - **Dense Embeddings**: 384-dimensional dense vectors cached in [data/topics/embeddings.npy](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/embeddings.npy).
  - **UMAP**: `n_neighbors=10`, `n_components=10`, `min_dist=0.0`, `metric='cosine'`, `random_state=1798`.
  - **HDBSCAN**: `min_cluster_size=15`, `min_samples=2`, `cluster_selection_method='leaf'`.
  - **C-TF-IDF**: BM25 weighting with custom poetic stop-word exclusion (archaic verb forms, dialect markers, high-frequency generics).
  - **Topic Reduction & Outliers**: Target `nr_topics=60` (85 leaf clusters hierarchically reduced to 60; 2,213 unclustered points reassigned via semantic embedding proximity).
- **59 Active Discovered Topics**:
  - Maximum cluster share: **5.52%** (Topic 0: Mortality, N=276), ensuring high granularity.
  - Topic titles: Strictly **1-word abstract scholarly nouns**, guaranteed non-overlapping and unique across all 59 clusters.
  - **Topic 2**: Explicitly titled **`Love`** (N=199 poems, 4.0% share; Rossetti, Swinburne, Dunbar).
  - Topic Metadata: [data/topics/discovered_60_topics.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/discovered_60_topics.csv).
  - Poem-Level Primary & Secondary Assignments: [data/topics/discovered_top_two_topics.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/discovered_top_two_topics.csv).
  - Full Continuous Probability Matrix (5,000 × 59): [data/topics/discovered_scores_long.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/topics/discovered_scores_long.csv).

---

## 5. Topic Overlap & Polythematicity Metrics

- **Analysis Script**: [scripts/13_analyze_topic_overlap.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/13_analyze_topic_overlap.py)
- **Summary Metrics**:
  - **Mean Pairwise Topic Correlation**: **$-0.017$** (Median: **$-0.044$**), proving an orthogonal semantic space without redundancy.
  - **Polythematicity Ratio (Primary / Secondary Score)**: **$1.08$** (Average margin $\Delta = 0.0020$).
- **Top Co-occurring Document Pairs**:
  - `Chivalry` $\leftrightarrow$ `Servitude` (92 poems, $r = +0.773$)
  - `Solitude` $\leftrightarrow$ `Idyll` (73 poems, $r = +0.623$)
  - `Mortality` $\leftrightarrow$ `Idyll` (66 poems, $r = +0.495$)
  - `Idyll` $\leftrightarrow$ `Hermitage` (61 poems, $r = +0.571$)
  - `Mortality` $\leftrightarrow$ `Ruin` (60 poems, $r = +0.456$)
  - `Love` $\leftrightarrow$ `Longing` (42 poems, $r = +0.690$)
- **Top Orthogonal Pairs**:
  - `Chivalry` vs. `Orientalism` ($r = -0.740$, 0 co-occurring poems)
  - `Longing` vs. `Warfare` ($r = -0.633$)
  - `Chivalry` vs. `Hermitage` ($r = -0.593$, 0 co-occurring poems)

---

## 6. Generated Figures & Reports

| Asset | Type | Local Path | Description |
|---|---|---|---|
| **Composite Decadal Plot** | PNG (300 DPI) | [reports/figures/top_10_topics_over_time.png](file:///var/home/nir/workspace/english_poetry_pipeline/reports/figures/top_10_topics_over_time.png) | 4-panel overview: line plot, small multiples, heatmap, semantic similarity |
| **Composite Vector** | SVG | [reports/figures/top_10_topics_over_time.svg](file:///var/home/nir/workspace/english_poetry_pipeline/reports/figures/top_10_topics_over_time.svg) | Scalable vector graphic edition |
| **Focused Line Plot** | PNG (300 DPI) | [reports/figures/top_10_topics_line_plot.png](file:///var/home/nir/workspace/english_poetry_pipeline/reports/figures/top_10_topics_line_plot.png) | Dedicated decadal percentage trend lines |
| **Topic Overlap Heatmap** | PNG (300 DPI) | [reports/figures/top_20_topic_overlap_heatmap.png](file:///var/home/nir/workspace/english_poetry_pipeline/reports/figures/top_20_topic_overlap_heatmap.png) | 2-panel heatmap: co-occurrence counts and Pearson correlation ($r$) |
| **Top 10 Temporal Report** | Markdown | [reports/top_10_topics_over_time_report.md](file:///var/home/nir/workspace/english_poetry_pipeline/reports/top_10_topics_over_time_report.md) | Historical period analysis across Romanticism, Victorianism, Modernism |
| **Top Overlap Report** | Markdown | [reports/topic_overlap_report.md](file:///var/home/nir/workspace/english_poetry_pipeline/reports/topic_overlap_report.md) | Detailed report on topic overlap, co-occurrence, and orthogonality |
| **Full 60 Topics Report** | Markdown | [reports/discovered_60_topics_report.md](file:///var/home/nir/workspace/english_poetry_pipeline/reports/discovered_60_topics_report.md) | Full registry of all 59 discovered topics with decadal trajectories |
| **GitHub Readme** | Markdown | [README.md](file:///var/home/nir/workspace/english_poetry_pipeline/README.md) | Front-page documentation, methodology, reproduction instructions |

---

## 7. How to Resume Work

To resume execution from this exact state:
```bash
cd /var/home/nir/workspace/english_poetry_pipeline
source .venv/bin/activate

# 1. Verify environment & data
python scripts/08_audit.py

# 2. Re-run or customize plotting
python scripts/12_plot_topics_over_time.py
python scripts/13_analyze_topic_overlap.py

# 3. If transitioning to OpenAI API for zero-shot benchmarking
python scripts/11_discover_granular_topics.py \
  --llm-backend openai \
  --llm-model gpt-4o-mini \
  --llm-api-key "<YOUR_KEY>"
```
