# Implementation Plan: Granular Poetry Topic Modeling Refinement

## Context & Objectives
In the baseline topic discovery run across the 5,000-poem sample, the model produced only 4 broad clusters, with a single topic (`1_Life's Journey`) absorbing 97.28% (4,864 poems) of the corpus. This was caused by:
1. **Unfiltered function words** dominating the top c-TF-IDF term rankings (`the`, `and`, `of`, `to`, `in`).
2. **Orthographic/dialect outlier separation** (isolating Crawford and Dunbar dialect spellings rather than semantic themes).
3. **HDBSCAN Excess of Mass (EOM) clustering** collapsing continuous poetic manifolds into a single parent cluster.
4. **Overly restrictive prompt constraints** forcing Llama 3 to output 1-to-2 word umbrella abstractions.

The objective of this plan is to resolve these bottlenecks, uncover **15 to 25 distinct, interpretable literary topics** (e.g., *Elegiac Mourning & Mortality*, *Pastoral Nature & Landscape*, *Martial & War Verse*, *Maritime Ballads*, *Spiritual Devotion*, *Courtship & Romance*), and update the decadal trend analysis.

---

## Workflow Architecture

```mermaid
flowchart TD
    A["Sampled Poems (5,000 works)<br/><code>data/sample/sample_5000.csv</code>"] --> B["Dense Semantic Embeddings<br/><code>all-MiniLM-L6-v2</code> (SentenceTransformers)"]
    B --> C["UMAP Projection<br/><code>n_neighbors=15, n_components=5, metric='cosine'</code>"]
    C --> D["HDBSCAN Leaf Clustering<br/><code>min_cluster_size=10, min_samples=5, cluster_selection_method='leaf'</code>"]
    D --> E["Domain-Specific Stopword Filter & c-TF-IDF<br/>English + 19th-c. Poetic Diction + BM25 Weighting"]
    E --> F["Hierarchical Topic Reduction<br/>Target: 15–25 Distinct Literary Topics"]
    F --> G["Llama 3 / OpenAI Descriptive Synthesizer<br/>Generates 2–4 Word Thematic & Subgenre Labels"]
    G --> H["Model Output & Trend Aggregation<br/><code>data/topics/</code> & <code>data/trends/</code>"]
```

---

## Detailed Step-by-Step Implementation

### Phase 1: Custom Poetic Stopword List & N-gram c-TF-IDF
Modify [scripts/07_fit_bertopic.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/07_fit_bertopic.py) to replace default `CountVectorizer` with a specialized vectorizer and BM25 c-TF-IDF transformer:
- **Standard English Stopwords**: Standard scikit-learn English list.
- **Poetic & Archaic Stopwords**: Add 19th-century function words, pronouns, and auxiliaries that carry zero thematic weight:
  `thee`, `thou`, `thy`, `thine`, `ye`, `hath`, `doth`, `shall`, `shalt`, `wilt`, `art`, `wert`, `didst`, `mayst`, `upon`, `unto`, `thus`, `yet`, `tis`, `twas`, `twill`, `o`, `oh`, `ah`, `ha`, `lo`, `said`, `say`, `came`, `come`, `went`, `wentest`.
- **Dialect Function Tokens**: Add non-thematic phonetics that triggered orthographic clustering (`de`, `dat`, `dey`, `fu`, `tew`, `thet`, `thar`).
- **N-Gram Range & Document Frequency**:
  - `ngram_range=(1, 2)` to capture meaningful poetic collocations (*"silver moon"*, *"crimson rose"*, *"battle plain"*, *"silent grave"*, *"autumn leaves"*).
  - `min_df=3` (ignores single-poem typos/hapax legomena) and `max_df=0.60` (prunes words appearing in more than 60% of all poems).
- **ClassTfidfTransformer**:
  - Enable `bm25_weighting=True` and `reduce_frequent_words=True` to elevate rare, thematically discriminative terms.

### Phase 2: Granular Cluster Discovery with HDBSCAN 'Leaf' Selection
Adjust the density-based clustering configuration:
- **HDBSCAN Parameter Tuning**:
  - Switch `cluster_selection_method='leaf'` (instead of `'eom'`). Leaf clustering extracts fine-grained, homogeneous clusters at the bottom of the persistence tree instead of collapsing them into massive parent clusters.
  - Set `min_cluster_size=10` (down from 15) and `min_samples=5` to permit coherent small-to-medium clusters to emerge.
- **Hierarchical Topic Reduction**:
  - Set `nr_topics=20` (targeting 15–25 final topics).
  - BERTopic will first discover 30–60 granular leaf clusters, then hierarchically merge semantically redundant clusters using cosine similarity of c-TF-IDF vectors.

### Phase 3: Descriptive Literary Prompt for Llama 3 / OpenAI
Upgrade the LLM representation prompt in [scripts/07_fit_bertopic.py](file:///var/home/nir/workspace/english_poetry_pipeline/scripts/07_fit_bertopic.py):
- **Current Prompt**:
  > *"what is the single best overarching thematic label... Output ONLY the single word or short 2-word phrase."*
- **Refined Prompt**:
  ```text
  You are an expert literary scholar of 19th-century and early 20th-century English poetry (1798–1929).
  I have a cluster of poems characterized by these top keywords: [KEYWORDS].
  Representative poem excerpts:
  [DOCUMENTS]

  Assign a precise, descriptive thematic label (2 to 4 words) that identifies the primary subject matter and poetic sub-genre.
  Examples of good labels:
  - "Pastoral Nature & Landscape"
  - "Elegiac Grief & Mourning"
  - "Maritime & Sea Ballads"
  - "Martial Verse & Warfare"
  - "Romantic Devotion & Courtship"
  - "Spiritual Devotion & Faith"
  - "Classical Myth & Legend"
  - "Domestic Life & Childhood"

  Output ONLY the 2 to 4 word label, with no introductory text, punctuation, or quotation marks.
  ```

### Phase 4: Execution & Verification
1. **Fit Updated Model**:
   Execute `scripts/07_fit_bertopic.py --sample data/sample/sample_5000.csv --outdir data/topics --nr-topics 20 --llm-backend ollama --llm-model llama3`.
2. **Inspect Cluster Distribution**:
   Verify that no single topic contains >40% of the sample, confirming that the 4,864-poem monolith has been successfully decomposed into distinct thematic traditions.
3. **Re-aggregate Decadal Trends**:
   Run `scripts/09_aggregate_topics.py` to regenerate [topic_trends_by_decade.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/trends/topic_trends_by_decade.csv) and [topic_trends_summary.csv](file:///var/home/nir/workspace/english_poetry_pipeline/data/trends/topic_trends_summary.csv).
4. **Display Updated Topic Table**:
   Output the updated 15–20 topics, their descriptions, sample counts, and decadal trajectory across 1798–1929.
