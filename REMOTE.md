# Remote GPU Execution & 16 GB vRAM Upgrade Assessment

This document provides a comprehensive technical assessment, architectural plan, and implementation guide for executing the English Poetry Pipeline on a remote machine equipped with **16 GB of GPU vRAM** (e.g., NVIDIA RTX 4080 / 4090, A4000, A10G, or L4).

---

## 1. Executive Summary & Impact Matrix

Migrating execution from the current local environment (~4 GB vRAM) to a **16 GB remote GPU** does not alter the fundamental mathematical clustering or agglomeration algorithms (which operate on small matrix projections). However, it **fundamentally transforms the quality of semantic representation** by eliminating input truncation on long narrative poems and enabling large-scale foundation embedding and local generative models.

### Does a Larger Model Give Better Results? (Generative LLM vs. Embedding Backbone)

When evaluating whether increasing model scale improves results, the pipeline separates into two distinct neural components:

1. **Embedding Backbone (High ROI from Scaling)**:
   - Moving from `all-MiniLM-L6-v2` (22M parameters, 512-token context) to `jina-embeddings-v3` or `gte-Qwen2-7B-instruct` (330M–7B parameters, 8,192-token context) yields **transformative improvements**.
   - It eliminates the 512-token truncation on 2,100 long narrative poems (Macro 5: *Chivalric Romance, Epic Myth & Narrative Saga*), captures full narrative arcs (quest, betrayal, climax), preserves archaic 19th-century vocabulary (`swain`, `quoth`, `ere`), and enables domain-guided instruction tuning.

2. **Generative LLM for Topic Titling & Annotation (Marginal ROI from Scaling)**:
   - Moving from `llama3:8b` to `llama3.3:70b` or `qwen2.5:72b` yields **incremental refinements**.
   - While a 70B model offers slightly more encyclopedic literary terminology and flawless schema adherence, `llama3:8b` already produced publication-grade scholarly designations (*Spoon River Realism*, *Chivalric Epic*, *Folk Dialect*, *Whitmanesque Comradeship*).
   - Most importantly, generative LLMs only *label* pre-discovered clusters—they cannot correct geometric overlap if the underlying embeddings truncated the poems.

### Comparative Capability Matrix

| Pipeline Dimension | Current Local Setup (~4 GB vRAM) | Remote 16 GB vRAM Setup | Practical Impact / ROI |
| :--- | :---: | :---: | :---: |
| **Max Context Window** | 512 tokens (~40–50 lines) | **8,192 tokens** (~600–800 lines) | **CRITICAL**: Eliminates truncation of long narrative verse and epic sagas. |
| **Embedding Backbone** | `all-MiniLM-L6-v2` (22M params) | `jina-embeddings-v3` / `bge-large-en-v1.5` / `gte-Qwen2-7B` | **HIGH**: Captures subtle figurative rhetoric, metaphor, and tone. |
| **Embedding Dimensions** | 384D | **1024D – 3584D** | **HIGH**: Higher geometric resolution and finer facet separation. |
| **Archaic Vocabulary** | WordPiece splits (`[sw, ##ain]`) | Rich 128k–152k Tokenizers | **MODERATE**: Better retention of 19th-century lexical stems. |
| **Instruction Tuning** | No (Fixed modern semantic similarity) | **Yes** (Domain-guided prompts for historical verse) | **HIGH**: Direct alignment with literary genres and motifs. |
| **Local LLM Induction** | Unavailable simultaneously | **Fully Enabled** (7B/8B local inference in 4-bit/8-bit) | **HIGH**: Automated close reading and historical contextualization. |
| **Clustering Algorithms** | UMAP + HDBSCAN (CPU/GPU) | UMAP + HDBSCAN (Optional cuML GPU) | **NEUTRAL**: Mathematical geometry and thresholds remain identical. |
| **Centroid Agglomeration** | Average Cosine Linkage (CPU) | Average Cosine Linkage (CPU) | **NEUTRAL**: Invariant (runs on $45 \times 45$ distance matrix). |

---

## 2. Core Architectural Upgrades Unlocked by 16 GB vRAM

### Upgrade 1: Eliminating the 512-Token Truncation Bottleneck

- **Current Problem**:  
  `all-MiniLM-L6-v2` truncates text strictly at 512 tokens. In historical English poetry, long-form narrative traditions constitute a substantial portion of the corpus:
  - **Macro 5 (*Chivalric Romance, Epic Myth & Narrative Saga*)** represents **23.5% of the corpus (2,100 poems)**.
  - Key works—such as William Morris’ *Sigurd the Volsung*, Alfred Tennyson’s *Idylls of the King*, John Keats’ *Endymion*, and Matthew Arnold’s *Sohrab and Rustum*—regularly exceed 500 to 2,000+ words.
  - When truncated at line 40, a poem about a heroic quest followed by tragic betrayal is embedded **solely based on its initial pastoral scene-setting**, potentially misclassifying it as nature lyric or morning pastoral.

- **Solution with 16 GB vRAM**:  
  Deploy long-context embedding models with native **8,192-token context windows**:
  - **`jinaai/jina-embeddings-v3`** (FlashAttention-2 enabled, task-specific LoRA adapters).
  - **`nomic-ai/nomic-embed-text-v1.5`** (Rotary position embeddings up to 8,192 tokens).
  - **Impact**: The embedding model encodes the complete narrative arc (beginning, quest, climactic conflict, and resolution) into a single holistic representation.

---

### Upgrade 2: High-Dimensional & Instruction-Guided Representations

- **Moving from 384D to 1024D–3584D**:
  - `all-MiniLM` compresses semantic meaning into 384 dimensions. While efficient, complex literary verse often conflates distinct semantic dimensions (e.g., devotional grief vs. romantic heartbreak).
  - High-capacity models allocate dedicated subspace dimensions to register, meter, religious iconography, and historical dialect.

- **Instruction-Tuned Poetic Encodings**:
  Models such as **`Alibaba-NLP/gte-Qwen2-7B-instruct`** or **`BAAI/bge-large-en-v1.5`** allow prepending task instructions during embedding generation:
  ```python
  instruction = "Represent this 19th-century English poem for discovering literary themes, archaic motifs, and figurative rhetoric:"
  ```
  This forces the neural attention heads to prioritize literary motifs and figurative imagery over generic syntactic structure.

- **Handling Archaic Diction & Morphology**:
  - Older tokenizers trained on modern web scrapings break archaic words into arbitrary subwords:
    - `quoth` $\to$ `['quo', '##th']`
    - `swain` $\to$ `['sw', '##ain']`
    - `ere` $\to$ `['er', '##e']`
  - Modern tokenizers (e.g. Qwen2 / Llama-3 with 128k–152k vocabularies) natively retain 19th-century English stems, resulting in cleaner semantic clustering of Victorian and Romantic verse.

---

### Upgrade 3: Local LLM Close-Reading & Scholarly Annotation

With 16 GB vRAM, a **7B/8B parameter instruction-tuned LLM** can be served locally alongside the embedding pipeline:

- **Candidate Models & Sizing Tiers**:
  - **Tier 1 (8B Class - Concurrent on 16 GB GPU)**:  
    `meta-llama/Llama-3.1-8B-Instruct` or `Qwen/Qwen2.5-7B-Instruct` (Quantized via AWQ / GPTQ / GGUF to 4-bit: ~5.0–5.5 GB vRAM; 8-bit: ~9.0 GB vRAM). Leaves ample headroom (~10 GB) to run high-dimensional embedding extraction and UMAP concurrently.
  - **Tier 2 (14B–32B Class - Maximum Reasoning on 16 GB GPU)**:  
    `Qwen/Qwen2.5-14B-Instruct` (~9 GB in 4-bit) or `Qwen/Qwen2.5-32B-Instruct` (~14 GB in 3-bit / 4-bit). The sweet spot for nuanced historical close-reading and stanzaic analysis, run in sequential pipeline stages (embeddings generated first, then LLM loaded).
  - **Tier 3 (70B Class - Frontier Scale)**:  
    `meta-llama/Llama-3.3-70B-Instruct` or `Qwen/Qwen2.5-72B-Instruct` (requires ~38–42 GB vRAM in 4-bit, spanning dual RTX 3090/4090s or an A100/H100 instance, or accessible via frontier API endpoints).

- **Scholarly Workflows Enabled**:
  1. **Automated Facet Characterization**: Feeding the top 20 representative poems of each facet to generate scholarly annotations, identifying dominant stanzaic forms (e.g., heroic couplets, Spenserian stanzas, ballad meter).
  2. **Inter-Topic Boundary Clarification**: Analyzing border poems ($0.45 \le S \le 0.55$) to explain why a poem blends *Elegiac Devotion* with *Nocturne Sublime*.
  3. **Close-Reading Evidence Extraction**: Automatically extracting specific stanzas and lines that anchor a poem to its assigned macro pillar.

---

### Upgrade 4: Accelerated Manifold Operations via NVIDIA RAPIDS cuML

- While UMAP and HDBSCAN run comfortably on CPU for $N = 8,955$ poems (~15 seconds), GPU-accelerated **`cuml.manifold.UMAP`** and **`cuml.cluster.HDBSCAN`** reduce execution time to **< 500 milliseconds**.
- **Practical Benefit**: Enables rapid grid-search and automated sensitivity sweeps over UMAP hyperparameters (`n_neighbors` from 15 to 40, `min_dist` from 0.0 to 0.1) across dozens of trials in seconds.

---

## 3. Where 16 GB vRAM Will NOT Alter Results

It is equally important to understand where more GPU memory does **not** affect outcomes:

1. **Mathematical Invariance of Agglomeration**:
   - The agglomeration step operates on the pairwise cosine distance matrix between Tier 2 facet centroids ($45 \times 45 = 2,025$ floats). This computation takes under 2 milliseconds on any CPU.
2. **Corpus Size Footprint**:
   - 8,955 poems represented as 384D float32 vectors require only **13.7 MB** of memory. Even in 1024D, the matrix requires only **36.7 MB**. Memory limits are not a constraint for dataset storage.
3. **Probability Calibration & Entropy**:
   - Matrix multiplication for center-subtracted affinities and temperature softmax ($\tau_M = 0.10, \tau_F = 0.08$) takes $< 10$ milliseconds on both CPU and GPU.
4. **c-TF-IDF and Tokenization Hygiene**:
   - The `CleanCountVectorizer`, stopword filtering, and `STEM_SYNONYMS` deduplication logic are CPU-bound text processing routines.

---

## 4. Proposed 16 GB vRAM Memory Budget

A balanced allocation for a 16 GB GPU running both high-capacity embedding extraction and downstream LLM inference:

```
┌─────────────────────────────────────────────────────────────┐
│ Total Available GPU vRAM: 16,384 MB                         │
├────────────────────────────────┬────────────────────────────┤
│ Component                      │ Allocated vRAM             │
├────────────────────────────────┼────────────────────────────┤
│ PyTorch / CUDA Overhead        │ ~ 800 MB                   │
│ Long-Context Embedding Model   │ ~ 2,500 MB                 │
│   (e.g., jina-embeddings-v3)   │                            │
│ Embedding Batch Activation     │ ~ 1,500 MB                 │
│   (Batch size = 32 @ 4k tokens)│                            │
│ Local 8B LLM (4-bit / AWQ)     │ ~ 5,500 MB                 │
│ LLM KV-Cache (Context = 8k)    │ ~ 2,500 MB                 │
│ cuML UMAP Workspace Buffer     │ ~ 500 MB                   │
│ Safety Headroom / Free Buffer  │ ~ 3,084 MB                 │
└────────────────────────────────┴────────────────────────────┘
```

---

## 5. Concrete Implementation & Migration Guide

When deploying to a remote 16 GB GPU instance:

### Step 1: Environment Installation
```bash
# Upgrade PyTorch with appropriate CUDA 12.x wheels
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# Install high-capacity embedding dependencies
pip install sentence-transformers einops flash-attn --no-build-isolation
pip install transformers accelerate bitsandbytes

# Install local LLM inference engine (optional for generative layer)
pip install vllm
```

### Step 2: Modifying Embedding Generation in the Pipeline
In `scripts/30_run_two_tier_discovery.py`, adjust the model initialization:

```python
# Before (Local ~4 GB)
embedding_model_name = "all-MiniLM-L6-v2"
embedding_model = SentenceTransformer(embedding_model_name, device=args.device)
embedding_model.max_seq_length = 512

# After (Remote 16 GB with Long Context)
embedding_model_name = "jinaai/jina-embeddings-v3"
embedding_model = SentenceTransformer(
    embedding_model_name, 
    device="cuda", 
    trust_remote_code=True
)
embedding_model.max_seq_length = 4096  # Covers 99.8% of historical poems whole
```

### Step 3: Comparative Evaluation Protocol
To rigorously measure the empirical lift from 16 GB execution, track these metrics:

1. **Gensim Topic Coherence ($C_v$)**:
   - Compare Tier 1 and Tier 2 $C_v$ against baseline ($C_v = 0.4052$ and $0.4585$).
2. **Narrative Verse Assignment Drift**:
   - Measure how many poems in Macro 5 (*Chivalric Romance*) change primary classification when the full poem (>512 tokens) is encoded vs. the truncated opening.
3. **Facet Intracluster Cohesion**:
   - Verify that mean intra-pillar cohesion remains $\ge 0.88$ in the higher-dimensional manifold.
4. **Author Capture Verification**:
   - Confirm that effective author count remains $N_{\text{eff}} \ge 2.0$ with $0$ author-captured macro pillars.
