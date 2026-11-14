# Alternative A: Two-Tier Hierarchical Topic Discovery with Reflective Improvement

## 1. Architectural Overview

**Alternative A** is a purely inductive, two-tier topic discovery and tracking framework designed for historical poetry corpora (Project Gutenberg English Poetry, 1798–1929). It uncovers the major thematic landscape across 130 years without requiring prior hypotheses, pre-defined category lists, or arbitrary exclusivity assumptions.

```mermaid
flowchart TD
    subgraph DataInput["1. Corpus Input"]
        A["N Canonical Poems<br/>(9,767 eligible / 200 benchmark sample)"] --> B["Dense Embedding Engine<br/>(all-MiniLM-L6-v2)"]
    end

    subgraph Tier2Discovery["2. Tier 2: Unsupervised Granular Discovery"]
        B --> C["UMAP Manifold Projection<br/>(10 components, cosine metric)"]
        C --> D["HDBSCAN Leaf Clustering<br/>(Data-driven density communities)"]
        D --> E["c-TF-IDF with 19th-c. Stopwords<br/>(BM25 weighting)"]
        E --> F["Granular Facets (Tier 2)<br/>(~50-70 distinct poetic motifs)"]
    end

    subgraph Tier1Hierarchy["3. Tier 1: Mathematical Hierarchical Agglomeration"]
        F --> G["Cluster Centroid Calculation<br/>(Mean embedding per facet)"]
        G --> H["Agglomerative Clustering / Linkage<br/>(Cosine distance dendrogram)"]
        H --> I["Macro Thematic Pillars (Tier 1)<br/>(~12-16 epoch-spanning currents)"]
    end

    subgraph ReflectiveLoop["4. Diagnostic Reflection Engine"]
        F & I --> J{"Automated Critique Audits"}
        J --> K1["Author Capture Audit (HHI & Max Author Share)"]
        J --> K2["Semantic Redundancy Audit (Centroid Cosine r > 0.65)"]
        J --> K3["Temporal Continuity Audit (Multi-decade vs single book)"]
        K1 & K2 & K3 --> L["Critique & Re-alignment Matrix"]
    end

    subgraph LabelingAndScoring["5. Inductive Synthesis & Multi-Label Scoring"]
        L --> M["Inductive LLM Synthesis (Llama 3)<br/>(Title induction from c-TF-IDF + excerpts)"]
        M --> N["Two-Tier Thematic Assignments & Decadal Trajectories"]
    end
```

---

## 2. Core Methodological Components

### 2.1 Pure Inductive Discovery (Zero Prior Topic Assumptions)
- No human lists of themes (e.g. "nature", "love", "war") are supplied to the model.
- High-dimensional semantic vectors (`all-MiniLM-L6-v2`, 384 dimensions) map lexical and metaphorical proximity.
- UMAP preserves both local and global semantic neighborhoods.
- HDBSCAN extracts dense clusters as **Tier 2 Granular Facets** based on natural point densities.

### 2.2 Mathematical Hierarchical Agglomeration (Building Tier 1)
- Rather than manually guessing parent categories, the pipeline computes the high-dimensional centroid of every Tier 2 Granular Facet in vector space.
- An agglomerative hierarchical clustering algorithm (using average or cosine linkage) builds a dendrogram of topical affinities.
- Cutting this dendrogram at an optimal distance threshold groups related motifs (e.g., *shipwrecks*, *ocean tempests*, *naval journeys*) into an overarching **Macro Pillar** (*Maritime & Ocean Voyage*).

### 2.3 The Reflective Diagnostic Loop
To prevent common artifacts in digital humanities topic modeling, the pipeline executes three automated critique audits:
1. **Author Capture Audit:** Computes the Herfindahl-Hirschman Index (HHI) and maximum single-author percentage. If an author represents $>35\%$ of a cluster, it is flagged as an authorial/stylistic artifact rather than a historical topic.
2. **Semantic Redundancy Audit:** Computes pairwise cosine similarity across all cluster centroids. Any pair exceeding $r > 0.65$ is flagged for potential consolidation.
3. **Temporal Dispersion Audit:** Evaluates whether a cluster is confined to a single decade (likely an anthology/edition quirk) or spans multiple epochs.

### 2.4 Inductive Scholarly Title Induction
- Top c-TF-IDF keywords (filtered of 19th-century poetic stopwords such as *thou, thee, hath, o'er*) and representative verse excerpts are submitted to an instruction-tuned LLM (`llama3` via local Ollama).
- The LLM synthesizes concise, single-word or tight-phrase scholarly titles and analytical descriptions.

---

## 3. Directory & Code Structure in `src/`

- `src/config.py`: Centralized configuration, hyperparameter dataclasses, and 19th-century poetic stopwords.
- `src/discovery.py`: Dense embedding computation, UMAP reduction, HDBSCAN clustering, c-TF-IDF keyword extraction, and outlier reassignment.
- `src/hierarchy.py`: Centroid computation, hierarchical agglomerative clustering, dendrogram cuts, and Two-Tier tree construction.
- `src/reflection.py`: Diagnostic reflection suite (Author Capture HHI, Semantic Redundancy, Temporal Continuity).
- `src/synthesis.py`: Inductive scholarly title induction with local Ollama (`llama3`) and heuristic fallback.
- `src/pipeline.py`: End-to-end `TwoTierReflectivePipeline` orchestrator and performance profiler.
