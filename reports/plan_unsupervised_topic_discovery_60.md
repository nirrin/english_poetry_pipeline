# Implementation Plan: Purely Unsupervised Discovery of ~60 Granular Literary Topics

## 1. Objective & Core Principle
The user clarified the fundamental research goal:
- **Do NOT** assign poems to the pre-defined 60-topic taxonomy list (`T01`–`T60`).
- **DO** use the taxonomy as a benchmark for the **expected level of granularity and specificity** (e.g., distinguishing *Seasons & Storms* from *Botanical Symbolism*, *Grief & Mourning* from *Transience*, *Trench Warfare* from *Classical Heroic Legend*, *Urban City Life* from *Pastoral Countryside*).
- **Inductively discover** 55 to 65 natural topics directly from the textual evidence of the 5,000-poem corpus, with Llama 3 inducing concise, descriptive 2-to-4 word literary labels from each cluster's keywords and representative excerpts.

---

## 2. Technical Architecture & Algorithmic Parameters

```mermaid
flowchart TD
    A["5,000 Sampled Poems<br/><code>data/sample/sample_5000.csv</code>"] --> B["Dense Semantic Embeddings<br/><code>all-MiniLM-L6-v2</code> (384-d, cached)"]
    B --> C["UMAP Local Manifold Projection<br/><code>n_neighbors=10, n_components=10, metric='cosine'</code>"]
    C --> D["HDBSCAN Leaf Clustering<br/><code>min_cluster_size=15, min_samples=2, cluster_selection_method='leaf'</code><br/><i>Discovers ~80–85 organic micro-clusters</i>"]
    D --> E["c-TF-IDF with Poetic Stopwords & BM25<br/>Bigram n-grams, BM25 weighting, frequent-word reduction"]
    E --> F["Hierarchical Topic Reduction<br/>Target: <code>nr_topics=60</code><br/><i>Merges only near-duplicate micro-clusters</i>"]
    F --> G["Outlier Reassignment<br/>Reassigns unclustered points to nearest centroid with similarity threshold"]
    G --> H["Llama 3 Pure Inductive Synthesis<br/><i>Zero-shot title induction without pre-set candidate lists</i>"]
    H --> I["Deliverables:<br/>1. 60 Discovered Topics Table<br/>2. Two-Topic Extractions per Poem<br/>3. Decadal Trends Matrix (1790–1920)"]
```

---

## 3. Detailed Implementation Steps

### Phase 1: High-Resolution Dimensionality Reduction & Leaf Clustering
1. **UMAP Parameter Tuning**:
   - `n_neighbors=10` (down from 15): Preserves local neighborhood structure, preventing distinct sub-genres (like sea ballads, funeral elegies, fairy lore) from blurring together.
   - `n_components=10` (up from 5): Retains higher manifold dimensionality so fine-grained semantic nuances are not crushed into a single central mass.
   - `min_dist=0.0`, `metric='cosine'`.
2. **HDBSCAN Leaf Clustering**:
   - `min_cluster_size=15` (clusters must have $\ge 15$ poems).
   - `min_samples=2` or `3` (tight core distance to capture compact thematic clusters).
   - `cluster_selection_method='leaf'`: Extracts leaf clusters from the density tree rather than merging them into massive parent clusters.
   - *Empirical test result*: Yields ~76–84 natural leaf clusters.
3. **Hierarchical Topic Reduction**:
   - Set `nr_topics=60` in BERTopic.
   - Hierarchically merges only closely related micro-clusters based on cosine similarity of their c-TF-IDF vectors, yielding exactly 60 cohesive discovered topics.
4. **Outlier Reassignment with Guardrails**:
   - Apply `reduce_outliers(..., strategy='embeddings')` to ensure all poems receive topic assignments without overwhelming any single topic.

### Phase 2: Refined Poetic Diction & BM25 c-TF-IDF
Update the vectorizer to remove pervasive 19th-century stylistic filler that masks topical specificity:
- **Stopwords**:
  - Standard English stopwords (`the`, `and`, `of`, `to`, `in`, `is`, `that`).
  - Archaic poetic function words (`thee`, `thou`, `thy`, `thine`, `ye`, `hath`, `doth`, `shall`, `shalt`, `wilt`, `art`, `wert`, `didst`, `mayst`, `upon`, `unto`, `thus`, `yet`, `tis`, `twas`, `twill`, `o`, `oh`, `ah`, `ha`, `lo`, `said`, `say`, `came`, `come`, `went`).
  - High-frequency poetic generics (`man`, `men`, `day`, `days`, `time`, `years`, `world`, `heart`, `life`, `eyes`, `soul`, `earth`, `sweet`, `good`, `great`, `like`, `one`, `two`, `many`).
  - Bibliographical/editorial noise (`vol`, `16mo`, `pp`, `illus`, `footnote`, `ed`, `edition`).
- **N-Grams & BM25 Weighting**:
  - `ngram_range=(1, 2)` to surface crucial literary compounds (*"silver moon"*, *"battle plain"*, *"weeping willow"*, *"trench line"*, *"churchyard grave"*).
  - `ClassTfidfTransformer(bm25_weighting=True, reduce_frequent_words=True)`.

### Phase 3: Pure Inductive LLM Representation Prompt
Instruct Llama 3 (via local Ollama) to induce the topic title **purely from the data** (no candidate taxonomy list provided):

```text
You are an expert literary scholar analyzing original English poetry (1798–1929).
I have a cluster of poems characterized by these top keywords and representative excerpts:

Keywords: [KEYWORDS]
Representative poem excerpts:
[DOCUMENTS]

Task:
Induce a precise, descriptive thematic title (2 to 4 words) that captures the specific subject matter and poetic sub-genre.
Aim for the level of granularity of:
- "Pastoral Shepherds & Rural Life"
- "Botanical Flowers & Garden Flora"
- "Trench Warfare & Battlefield Trauma"
- "Bereavement & Funeral Elegies"
- "Classical Myth & Roman Heroics"
- "Desire & Sensual Passion"
- "Religious Skepticism & Doubt"
- "Urban Streets & Modern City"

Do NOT pick from a pre-set list; induce the title directly from the text above.
Output ONLY the label in this format:
topic: <2 to 4 word label>
```

### Phase 4: Output Datasets & Decadal Trend Aggregation
1. **Discovered Topics Registry**:
   - `data/topics/discovered_60_topics.csv`: Topic ID (0..59), Discovered Title, Poem Count, Top 10 Keywords, Representative Poets.
2. **Two-Topic Assignments per Poem**:
   - `data/topics/discovered_top_two_topics.csv`: For all 5,000 poems, output `primary_topic`, `primary_score`, `secondary_topic`, `secondary_score`.
3. **Decadal Trend Tables (1790s–1920s)**:
   - `data/trends/discovered_60_trends_by_decade.csv`: Decadal trajectory matrix across all 60 discovered topics over the 14 decades.
4. **Summary & Verification**:
   - Validate cluster balance (verify no topic contains $>10\%$ of the corpus).
   - Display the complete list of 60 discovered topics and the decadal trend table.
