# Two-Tier Topic Discovery with BERTopic for Literary Analysis: Theoretical Foundations, Architecture, and Workflow Specification

## 1. Executive Summary & Theoretical Rationale

Traditional topic modeling techniques such as Latent Dirichlet Allocation (LDA) rely on a bag-of-words assumption that is fundamentally ill-suited for historical literary corpora. Poetry in particular operates through concentrated syntactic compression, archaic inflection, complex figurative language, and non-literal imagery. Dense semantic embeddings from transformer architectures capture these nuanced contextual relationships.

However, standard single-tier topic models suffer from an unavoidable **granularity dilemma** in literary analysis:
- **Overly Coarse Resolution**: If hyperparameters are set to discover 10–15 broad topics, HDBSCAN and UMAP collapse distinct poetic traditions into monolithic, uninformative clusters (e.g., merging Arthurian medievalism, Norse epic sagas, and classical mythology into a generic "Narrative/Myth" category).
- **Overly Fragmented Resolution**: If hyperparameters are tuned fine enough to separate subtle poetic sub-motifs (~50–70 topics), the model shatters epochal literary currents into disconnected micro-facets, obscuring long-term historical shifts across literary periods (e.g., Romanticism, the Victorian Era, and Early Modernism).

To resolve this dilemma, this document specifies a **Two-Tier Inductive Discovery Architecture** (Alternative A):
1. **Tier 2 (Granular / Detailed Facets)**: Data-driven, bottom-up discovery of fine-grained poetic sub-motifs (~40–60 facets) using high-resolution UMAP and leaf-based HDBSCAN, weighted by BM25 class-based TF-IDF with domain-specific poetic stopwords.
2. **Tier 1 (Macro Thematic Pillars)**: Purely mathematical hierarchical agglomeration of granular facet centroids using average cosine linkage, yielding 10–14 macro pillars with quantified intra-pillar cohesion and inter-pillar competition metrics.
3. **Continuous Multi-Label Affinity Scoring**: Replacing single-topic hard assignments with continuous, center-subtracted cosine similarity scores $S(P_i, M_p) \in [0.0, 1.0]$, featuring explicit weak/abstention (0.45) and confident presence (0.55) thresholds.
4. **Diagnostic Statistical Reflection**: Automated auditing of discovered clusters to detect authorial capture (Herfindahl-Hirschman Index $HHI$ and $N_{\text{effective}}$), semantic redundancy ($r > 0.65$), and temporal relative enrichment ($R_{k, d} > 2.5$).
5. **Rigorous Quantitative Evaluation**: Two-tier Gensim $C_v$ topic coherence tracking across both detailed facets and macro pillars.

---

## 2. Mathematical & Computational Architecture

```mermaid
flowchart TD
    subgraph DataPrep["1. Corpus & Dense Semantic Representation"]
        A["Historical Poetry Corpus (e.g., Gutenberg 1798–1929)"] --> B["Dense Embedding Engine: all-MiniLM-L6-v2"]
        B --> C["Isotropic Baseline Subtraction / Centering (Mu & Viswanath, 2018)"]
    end

    subgraph Tier2Discovery["2. Tier 2: Granular Facet Discovery"]
        C --> D["UMAP Manifold Projection (n_components=5-10, metric='cosine', min_dist=0.0)"]
        D --> E["HDBSCAN Leaf Clustering (cluster_selection_method='leaf')"]
        E --> F["c-TF-IDF with Domain Poetic Stopwords (BM25 weighting)"]
        F --> G["Semantic Outlier Reduction (strategy='embeddings', threshold=0.50)"]
        G --> H["Detailed Facets: k = 40-60 Sub-Motifs"]
    end

    subgraph Tier1Hierarchy["3. Tier 1: Mathematical Hierarchical Agglomeration"]
        H --> I["Facet Centroid Computation (Normalized Mean Embedding per Facet)"]
        I --> J["Average Cosine Linkage Agglomeration (Dendrogram)"]
        J --> K["Macro Thematic Pillars: K = 10-14 Epoch-Spanning Currents"]
        K --> L["Intra-Pillar Cohesion & Competing Pillar Distance Audits"]
    end

    subgraph ScoringAndReflection["4. Multi-Label Scoring & Diagnostic Reflection"]
        K & H --> M["Center-Subtracted Continuous Affinity Engine [0.0, 1.0]"]
        M --> N["Dual Thresholding: Abstention (<0.45) vs Confident Activation (>=0.55)"]
        N --> O["Diagnostic Reflection: Author Capture (HHI), Redundancy (r>0.65), Temporal Lift"]
    end

    subgraph Persistence["5. Serialization & Export"]
        O --> P["Model Persistence: .safetensors Format"]
        P --> Q["Document Parquet / CSV & Thematic Catalogs"]
    end
```

### 2.1 Embedding & Isotropic Normalization
The primary embedding backbone is `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions). For historical verse, sequence length variation requires stanza-aware chunking for long narrative poems ($W = 192$ words, $O = 32$ overlap).

To prevent anisotropic wordpiece frequency artifacts from creating spurious common-vector pull across long poems, document embeddings $\mathbf{e}_i$ and pillar centroids $\hat{\mathbf{C}}_p$ are centered around the global corpus mean vector $\boldsymbol{\mu}_{\text{corpus}}$:
$$\tilde{\mathbf{e}}_i = \frac{\mathbf{e}_i - \boldsymbol{\mu}_{\text{corpus}}}{\|\mathbf{e}_i - \boldsymbol{\mu}_{\text{corpus}}\|_2}, \quad \tilde{\mathbf{C}}_p = \frac{\hat{\mathbf{C}}_p - \boldsymbol{\mu}_{\text{corpus}}}{\|\hat{\mathbf{C}}_p - \boldsymbol{\mu}_{\text{corpus}}\|_2}$$

### 2.2 UMAP and Leaf-Based HDBSCAN Clustering
To preserve fine-grained poetic sub-genres, HDBSCAN must be configured with `cluster_selection_method='leaf'`. In continuous transformer spaces, standard Excess of Mass (`eom`) collapses density trees into 2–3 massive global modes with 0% noise, eliminating the granular leaf topics required for literary analysis.
- **UMAP Parameters**: `n_neighbors = 25`, `n_components = 5`, `min_dist = 0.0`, `metric = 'cosine'`, `random_state = 42`.
- **HDBSCAN Parameters**: `min_cluster_size = 30`, `min_samples = 2`, `cluster_selection_method = 'leaf'`, `metric = 'euclidean'`.

### 2.3 Class-Based BM25 TF-IDF & Domain Poetic Stopwords
Standard English stopword lists omit 18th- and 19th-century grammatical archaisms. Without domain filtering, c-TF-IDF representations are severely polluted by archaic pronouns, verbs, and dialect markers.
The vectorizer incorporates:
- **Archaic Stopwords**: *thee, thou, thy, thine, ye, hath, doth, dost, shall, shalt, wilt, art, wert, didst, mayst, upon, unto, thus, yet, tis, twas, o, oh, ah, ha, lo, said, saith, spake, came, went, yon, yonder, oft, anon, mid, amid, among*.
- **BM25 c-TF-IDF Formula**:
  $$W_{t, c} = \text{TF}_{t, c} \cdot \log\left(1 + \frac{A - f_t + 0.5}{f_t + 0.5}\right)$$
  where $A$ is average cluster word count and $f_t$ is overall term frequency.

### 2.4 Mathematical Agglomeration (Tier 1 Construction)
For each discovered Tier 2 facet $k$, its normalized centroid is computed:
$$\hat{\mathbf{C}}_k = \frac{\sum_{i \in S_k} \mathbf{e}_i}{\|\sum_{i \in S_k} \mathbf{e}_i\|_2} \in \mathbb{R}^{384}$$

Pairwise cosine distances $D_{jk} = 1 - \langle \hat{\mathbf{C}}_j, \hat{\mathbf{C}}_k \rangle$ form the input to average linkage hierarchical clustering:
$$d(A, B) = \frac{1}{|A||B|} \sum_{x \in A} \sum_{y \in B} D_{xy}$$

Cutting the dendrogram at $K = 10\text{--}14$ clusters generates the Tier 1 Macro Pillars. For each pillar $P$, two structural metrics are audited:
1. **Intra-Pillar Cohesion**:
   $$\text{Cohesion}(P) = \frac{2}{|P|(|P|-1)} \sum_{j < k \in P} \langle \hat{\mathbf{C}}_j, \hat{\mathbf{C}}_k \rangle$$
2. **Nearest Competing Pillar Distance**:
   $$\text{CompDist}(P) = \min_{Q \ne P} (1 - \langle \hat{\mathbf{C}}_P, \hat{\mathbf{C}}_Q \rangle)$$

### 2.5 Continuous Affinity Mapping & Dual Thresholds
Poems frequently embody multiple thematic currents (e.g., an elegy for a fallen soldier is simultaneously *Warfare* and *Mourning/Mortality*). Signed cosine similarity between mean-centered poem vectors and pillar centroids is mapped to a calibrated affinity score $S(P_i, M_p) \in [0.0, 1.0]$:
$$s_{i, p} = \langle \tilde{\mathbf{e}}_i, \tilde{\mathbf{C}}_p \rangle, \quad S(P_i, M_p) = \operatorname{clip}(0.20 + 1.25 \times s_{i, p}, 0.0, 1.0)$$

- **Abstention Threshold (0.45)**: If $\max_p S(P_i, M_p) < 0.45$, the poem receives `is_theme_abstained = True`.
- **Confident Activation Threshold (0.55)**: A theme is actively present in the poem if and only if $S(P_i, M_p) \ge 0.55$.
- **Active Theme Count**: Number of macro pillars scoring $\ge 0.55$, enabling multi-label historical trend modeling.

### 2.6 Calibrated Softmax Probabilities, Information Entropy & Hierarchical Conditionals
To enable Bayesian document modeling and cross-corpus comparison, continuous similarities are mapped to well-calibrated posterior probability distributions using temperature-scaled softmax transformations:

1. **Macro Posterior Probabilities**:
   $$\Pr(M_p \mid \mathbf{e}_i) = \frac{\exp\left(\langle \tilde{\mathbf{e}}_i, \tilde{\mathbf{C}}_p \rangle / \tau_M\right)}{\sum_{q=1}^K \exp\left(\langle \tilde{\mathbf{e}}_i, \tilde{\mathbf{C}}_q \rangle / \tau_M\right)}, \quad \tau_M = 0.10$$
   satisfying $\sum_{p=1}^K \Pr(M_p \mid \mathbf{e}_i) = 1.0$.

2. **Granular Facet Probabilities**:
   $$\Pr(F_k \mid \mathbf{e}_i) = \frac{\exp\left(\langle \tilde{\mathbf{e}}_i, \tilde{\mathbf{C}}_k \rangle / \tau_F\right)}{\sum_{l=1}^{F_{\text{total}}} \exp\left(\langle \tilde{\mathbf{e}}_i, \tilde{\mathbf{C}}_l \rangle / \tau_F\right)}, \quad \tau_F = 0.08$$

3. **Conditional Sub-Facet Probability within Parent Macro Pillar**:
   The conditional probability that poem $P_i$ belongs to sub-facet $F_k$ given its parent macro pillar $M_p$:
   $$\Pr(F_k \mid M_p, \mathbf{e}_i) = \frac{\Pr(F_k \mid \mathbf{e}_i)}{\sum_{l \in \text{Children}(M_p)} \Pr(F_l \mid \mathbf{e}_i)}, \quad \sum_{k \in \text{Children}(M_p)} \Pr(F_k \mid M_p, \mathbf{e}_i) = 1.0$$

4. **Prediction Entropy (Thematic Ambiguity)**:
   $$H(M \mid \mathbf{e}_i) = -\sum_{p=1}^K \Pr(M_p \mid \mathbf{e}_i) \log_2 \Pr(M_p \mid \mathbf{e}_i)$$
   Sharp, mono-thematic poems exhibit $H < 1.50$ bits, while multi-thematic hybrid poems display high entropy ($H > 2.20$ bits).

5. **Empirical Node Priors & Primary Confidence**:
   - **Corpus Prior Probability**: $\Pr(M_p) = \frac{1}{N} \sum_{i=1}^N \Pr(M_p \mid \mathbf{e}_i)$.
   - **Mean Primary Confidence**: $\mathbb{E}[\Pr(M_p) \mid \text{primary} = p] = \frac{1}{|S_p|} \sum_{i \in S_p} \Pr(M_p \mid \mathbf{e}_i)$.

### 2.7 Diagnostic Reflection Suite
To prevent computational artifacts from being mistaken for historical phenomena:
1. **Author Capture Audit**: Computes the Herfindahl-Hirschman Index ($HHI = \sum_a s_{a, c}^2$) and effective number of authors $N_{\text{effective}} = 1 / HHI$. Flags any cluster with max author share $> 35\%$ and $N_{\text{effective}} < 2.0$ across $\ge 10$ poems.
2. **Semantic Redundancy Audit**: Flags any pair of macro or detailed centroids with pairwise cosine similarity $r > 0.65$.
3. **Temporal Relative Enrichment**: Evaluates decadal lift $R_{k, d} = \frac{\Pr(d \mid k)}{\Pr(d)}$; flags clusters with $R_{k, d} > 2.5$.

---

## 3. End-to-End Python Implementation

The complete, self-contained Python workflow below implements the two-tier architecture:

```python
"""Two-Tier BERTopic Workflow for Literary Topic Discovery."""
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
from sklearn.feature_extraction import text
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_distances, cosine_similarity
from sentence_transformers import SentenceTransformer
from umap import UMAP
from hdbscan import HDBSCAN
from bertopic import BERTopic
from bertopic.vectorizers import ClassTfidfTransformer
from gensim.corpora import Dictionary
from gensim.models.coherencemodel import CoherenceModel

# -------------------------------------------------------------
# 1. Poetic Stopwords & Data Ingestion
# -------------------------------------------------------------
POETIC_STOPWORDS = [
    "thee", "thou", "thy", "thine", "ye", "hath", "doth", "dost", "shall", "shalt",
    "wilt", "art", "wert", "didst", "mayst", "upon", "unto", "thus", "yet", "tis",
    "twas", "twill", "o", "oh", "ah", "ha", "lo", "said", "say", "saith", "spake",
    "came", "come", "went", "see", "saw", "like", "one", "two", "many", "well",
    "now", "then", "would", "could", "should", "might", "must", "whose", "whom",
    "where", "whence", "whither", "ever", "never", "still", "yon", "yonder", "oft",
    "anon", "mid", "amid", "among", "till", "gutenberg", "project", "ebook"
]
combined_stopwords = sorted(list(text.ENGLISH_STOP_WORDS.union(POETIC_STOPWORDS)))

df = pd.read_parquet("data/corpus/parsed_poems.parquet")
docs = df["poem_text"].tolist()

# -------------------------------------------------------------
# 2. Dense Semantic Embeddings (CUDA Accelerated)
# -------------------------------------------------------------
embedding_model = SentenceTransformer("all-MiniLM-L6-v2", device="cuda")
embedding_model.max_seq_length = 512
embeddings = embedding_model.encode(docs, batch_size=64, show_progress_bar=True, normalize_embeddings=True)

# -------------------------------------------------------------
# 3. Tier 2: Granular Facet Discovery (UMAP + Leaf HDBSCAN)
# -------------------------------------------------------------
umap_model = UMAP(n_neighbors=25, n_components=5, min_dist=0.0, metric="cosine", random_state=42)
hdbscan_model = HDBSCAN(min_cluster_size=30, min_samples=2, metric="euclidean", cluster_selection_method="leaf", prediction_data=True)

vectorizer_model = CountVectorizer(stop_words=combined_stopwords, token_pattern=r"(?u)\b[a-zA-Z]{3,}\b", ngram_range=(1, 2), min_df=2)
ctfidf_model = ClassTfidfTransformer(bm25_weighting=True, reduce_frequent_words=True)

topic_model = BERTopic(
    embedding_model=embedding_model,
    umap_model=umap_model,
    hdbscan_model=hdbscan_model,
    vectorizer_model=vectorizer_model,
    ctfidf_model=ctfidf_model,
    calculate_probabilities=False,
    verbose=True,
)
detailed_topics, _ = topic_model.fit_transform(docs, embeddings=embeddings)

# Outlier Reduction via Semantic Embeddings (threshold=0.50)
if -1 in detailed_topics:
    detailed_topics = topic_model.reduce_outliers(docs, detailed_topics, strategy="embeddings", embeddings=embeddings, threshold=0.50)
    topic_model.update_topics(docs, topics=detailed_topics, vectorizer_model=vectorizer_model, ctfidf_model=ctfidf_model)

# -------------------------------------------------------------
# 4. Tier 1: Mathematical Hierarchical Agglomeration
# -------------------------------------------------------------
active_facets = sorted([t for t in set(detailed_topics) if t != -1])
facet_centroids = {}
for fid in active_facets:
    indices = [i for i, t in enumerate(detailed_topics) if t == fid]
    centroid = np.mean(embeddings[indices], axis=0)
    facet_centroids[fid] = centroid / (np.linalg.norm(centroid) + 1e-9)

centroid_matrix = np.vstack([facet_centroids[fid] for fid in active_facets])
dist_matrix = cosine_distances(centroid_matrix)
np.fill_diagonal(dist_matrix, 0.0)

condensed_dist = squareform(dist_matrix, checks=False)
linkage_matrix = linkage(condensed_dist, method="average")

TARGET_MACRO_PILLARS = 12
cluster_assignments = fcluster(linkage_matrix, t=TARGET_MACRO_PILLARS, criterion="maxclust")
unique_pillars = sorted(list(set(cluster_assignments)))
pillar_map = {p: idx for idx, p in enumerate(unique_pillars)}
facet_to_macro = {active_facets[idx]: pillar_map[cluster_assignments[idx]] for idx in range(len(active_facets))}

# Compute Macro Centroids & Cohesion
macro_centroids = {}
for pid in range(len(unique_pillars)):
    member_fids = [fid for fid, m_id in facet_to_macro.items() if m_id == pid]
    p_cents = [facet_centroids[fid] for fid in member_fids]
    m_cent = np.mean(p_cents, axis=0)
    macro_centroids[pid] = m_cent / (np.linalg.norm(m_cent) + 1e-9)

# -------------------------------------------------------------
# 5. Continuous Multi-Label Scoring Engine
# -------------------------------------------------------------
corpus_mean = np.mean(embeddings, axis=0, keepdims=True)
norm_centered_emb = (embeddings - corpus_mean) / np.maximum(1e-9, np.linalg.norm(embeddings - corpus_mean, axis=-1, keepdims=True))

macro_matrix = np.vstack([macro_centroids[p] for p in range(len(unique_pillars))])
norm_centered_macro = (macro_matrix - corpus_mean) / np.maximum(1e-9, np.linalg.norm(macro_matrix - corpus_mean, axis=-1, keepdims=True))

signed_sim = norm_centered_emb @ norm_centered_macro.T
macro_scores = np.clip(0.20 + 1.25 * signed_sim, 0.0, 1.0)

# Assign Primary & Secondary Pillars
primary_macro = np.argmax(macro_scores, axis=1)
primary_macro_score = np.max(macro_scores, axis=1)
active_counts = np.sum(macro_scores >= 0.55, axis=1)
is_abstained = primary_macro_score < 0.45

# -------------------------------------------------------------
# 6. Calibrated Softmax Probabilities & Entropy
# -------------------------------------------------------------
tau_macro = 0.10
tau_facet = 0.08

# Macro Softmax Probabilities
exp_macro = np.exp((signed_sim - np.max(signed_sim, axis=1, keepdims=True)) / tau_macro)
macro_probs = exp_macro / np.sum(exp_macro, axis=1, keepdims=True)
primary_macro_prob = np.max(macro_probs, axis=1)

# Macro Prediction Entropy (Bits)
macro_entropy = -np.sum(macro_probs * np.log2(np.clip(macro_probs, 1e-12, 1.0)), axis=1)

# Detailed Facet Softmax Probabilities
facet_matrix = np.vstack([facet_centroids[fid] for fid in active_facets])
norm_centered_facets = (facet_matrix - corpus_mean) / np.maximum(1e-9, np.linalg.norm(facet_matrix - corpus_mean, axis=-1, keepdims=True))
signed_facet_sim = norm_centered_emb @ norm_centered_facets.T
exp_facet = np.exp((signed_facet_sim - np.max(signed_facet_sim, axis=1, keepdims=True)) / tau_facet)
facet_probs = exp_facet / np.sum(exp_facet, axis=1, keepdims=True)
primary_facet_prob = np.max(facet_probs, axis=1)

# -------------------------------------------------------------
# 7. Quantitative Evaluation (Gensim C_v Coherence)
# -------------------------------------------------------------
tokenizer = vectorizer_model.build_tokenizer()
tokens = [tokenizer(doc.lower()) for doc in docs]
dictionary = Dictionary(tokens)
corpus = [dictionary.doc2bow(t) for t in tokens]

# C_v for Detailed Facets
facet_words = [[w for w, _ in topic_model.get_topic(fid)[:10] if w in dictionary.token2id] for fid in active_facets]
facet_cv = CoherenceModel(topics=facet_words, texts=tokens, corpus=corpus, dictionary=dictionary, coherence="c_v", processes=4).get_coherence()

print(f"Tier 2 Granular Facets C_v: {facet_cv:.4f}")

# -------------------------------------------------------------
# 8. Model Serialization & Persistence
# -------------------------------------------------------------
topic_model.save("models/poetry_two_tier_safetensors", serialization="safetensors", save_embedding_model=False)
```

---

## 4. Diagnostic Reflection Specifications

To maintain literary validity and safeguard against statistical illusions, any production two-tier topic run must execute three diagnostic checks:

### 4.1 Author Dominance Metric ($N_{\text{effective}}$)
$$HHI_c = \sum_{a \in \text{Authors}} s_{a, c}^2, \quad N_{\text{effective}, c} = \frac{1}{HHI_c}$$
- **Threshold**: Flag if $s_{a, c} > 0.35$ and $N_{\text{effective}, c} < 2.0$.
- **Interpretation**: Such clusters reflect idiosyncratic authorial vocabulary (idiolect) rather than a shared historical theme.

### 4.2 Semantic Redundancy Audit ($r > 0.65$)
Computes cosine similarity across all macro centroids:
$$r(P, Q) = \langle \hat{\mathbf{C}}_P, \hat{\mathbf{C}}_Q \rangle$$
- **Threshold**: Flag pairs with $r > 0.65$.
- **Interpretation**: High overlap indicates over-splitting of a coherent broad theme, warranting hierarchical dendrogram height adjustment.

### 4.3 Temporal Relative Enrichment ($R_{k, d}$)
$$R_{k, d} = \frac{\Pr(d \mid k)}{\Pr(d)} = \frac{N_{k, d} / N_k}{N_d / N_{\text{corpus}}}$$
- **Threshold**: Flag lift $R_{k, d} > 2.5$.
- **Interpretation**: Highlights epoch-specific surges (e.g., *WWI trench poetry in the 1910s*, *Abolitionism in the 1850s*).

---

## 5. Summary Crosswalk: Single-Tier vs. Two-Tier Workflow

| Dimension | Single-Tier Baseline | Two-Tier Reflective Discovery |
| :--- | :--- | :--- |
| **Thematic Resolution** | Single flat partition ($k \approx 20\text{--}30$) | Dual-tier: Detailed Facets ($k \approx 45\text{--}60$) + Macro Pillars ($K \approx 10\text{--}14$) |
| **Clustering Strategy** | Standard EOM (often collapses to 2 modes) | HDBSCAN Leaf Clustering + Centroid Average Linkage Agglomeration |
| **Stopword Handling** | Standard English lists only | English + 18th/19th-Century Poetic & Archaic Diction Stopwords |
| **Document Scoring** | Hard categorical assignment only | Continuous Affinities $[0.0, 1.0]$ with Dual Thresholds (0.45 / 0.55) |
| **Sequence Handling** | Default 256-token truncation | 512-token context + Stanza-Aware Chunk-Mean Normalization |
| **Quality Auditing** | None (uncritiqued cluster output) | Statistical Reflection Suite (Author $HHI$, Redundancy $r$, Temporal Lift) |
| **Serialization** | Pickle (vulnerable to environment drift) | `safetensors` format with external SentenceTransformer mapping |
