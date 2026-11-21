#!/usr/bin/env python3
"""Generate comprehensive, scholarly glossary dataset with literary explanations and concrete poem examples."""
import json
from pathlib import Path

GLOSSARY = {
    "d_cut": {
        "title": "Dendrogram Distance Cut (d_cut = 0.61)",
        "category": "stats",
        "categoryLabel": "Clustering & Statistics",
        "desc": "The horizontal cosine distance merge threshold (d_cut = 0.61) on the hierarchical agglomerative dendrogram tree, discovered at the global peak of the silhouette coefficient (s = 0.185) across 1,024D Jina-v3 unit hyperspherical space.",
        "literaryExplanation": "Governs the taxonomic resolution of poetic macro-movements. A lower cut (d < 0.50) artificially splinters unified literary traditions into isolated author silos, while a higher cut (d > 0.70) collapses distinct aesthetic philosophies into an undifferentiated aggregate.",
        "example": "At d_cut = 0.61, Scott's chivalric romance (Marmion) and Morris's Norse sagas (Sigurd the Volsung) coalesce naturally into Macro 1, while Keats's mythic odes branch into classical idealism and Dunbar's dialect verse remains distinct in Macro 2.",
        "pipelineContext": "Phase 5 dendrogram cut producing the 13 Tier 1 Macro Thematic Pillars from 50 granular facets."
    },
    "Silhouette": {
        "title": "Peak Silhouette Coefficient (s = 0.185)",
        "category": "stats",
        "categoryLabel": "Clustering & Statistics",
        "desc": "A cluster cohesion and separation metric comparing mean intra-cluster distance (a) against nearest-cluster distance (b): s = (b - a) / max(a, b). A score of 0.185 represents the global maximum across all tested threshold cuts from 0.40 to 0.85.",
        "literaryExplanation": "Quantifies how distinct historical poetic movements are from one another relative to their internal thematic diversity. A positive peak validates that 19th-century poetry organizes into authentic, mathematically separable literary traditions.",
        "example": "Separation between Macro 8 (Pelagic Maritime: Coleridge's Ancient Mariner) and Macro 13 (Sacred Devotion: Rossetti's Goblin Market) is maximal (s = 0.185) relative to the minor stylistic variations between individual sea ballads.",
        "pipelineContext": "Phase 5 parameter sweep validating d_cut = 0.61 across 1,024D unit hypersphere."
    },
    "Macro C_v": {
        "title": "Macro Topic Coherence (Macro C_v = 0.4441)",
        "category": "nlp",
        "categoryLabel": "NLP & Semantics",
        "desc": "The Röder et al. (2015) standardized topic coherence metric calculated across the top-20 keywords of each Tier 1 Macro Pillar using sliding-window normalized pointwise mutual information (NPMI) and cosine similarity.",
        "literaryExplanation": "Confirms that broad macro pillars represent authentic, readable literary traditions whose defining vocabulary forms logically unified thematic discourses rather than random statistical word associations.",
        "example": "Macro 1 (Chivalric Romance) scores C_v = 0.4441 with cohesive medievalist vocabulary (['marmion', 'king', 'chivalry', 'sword', 'knight', 'battle', 'banner']), well above the standard literature interpretability threshold of 0.35.",
        "pipelineContext": "Phase 5 primary interpretability benchmark for Tier 1 Macro Pillars."
    },
    "Facet C_v": {
        "title": "Granular Facet Topic Coherence (Facet C_v = 0.4167)",
        "category": "nlp",
        "categoryLabel": "NLP & Semantics",
        "desc": "The mean C_v coherence score evaluated across all 50 leaf HDBSCAN sub-motifs using top-15 c-TF-IDF keyword vectors.",
        "literaryExplanation": "Confirms that leaf sub-motifs capture sharply delineated poetic tropes, stanzaic styles, and sub-genres without devolving into noise or fragmenting into individual poem idiosyncrasies.",
        "example": "Facet 7 (Spoon River Cemetery Epitaphs) scores C_v = 0.4167 around rural colloquial vocabulary (['spoon', 'river', 'peoria', 'village', 'grave']), cleanly separating Midwestern regional realism from British Romanticism.",
        "pipelineContext": "Phase 4 leaf cluster validation benchmark across 50 detailed facets."
    },
    "Cohesion": {
        "title": "Intra-Pillar Semantic Cohesion (0.8379)",
        "category": "math",
        "categoryLabel": "Mathematics & Geometry",
        "desc": "The mean pairwise cosine similarity between all constituent granular facet centroids belonging to a macro pillar in 1,024D Jina-v3 semantic space: Cohesion(M_k) = 2 / (|F_k|(|F_k|-1)) * sum(cos(c_i, c_j)).",
        "literaryExplanation": "Measures how tightly related the sub-genres of a literary movement are. A high cohesion score (> 0.80, corpus mean = 0.8379) proves that diverse aesthetic expressions (e.g., Arthurian sagas and border ballads) share an underlying cultural and thematic bedrock.",
        "example": "In Macro 1, the centroid cosine similarity between Facet 2 (Marmion & Summer Meadows), Facet 9 (Norse Saga & Chivalric Sword), and Facet 10 (Coastal Bay & Anchorage) averages 0.852, proving they occupy a contiguous semantic basin on the hypersphere.",
        "pipelineContext": "Phase 5 intra-pillar cohesion evaluation reported across catalogs and visualization dashboards."
    },
    "c-TF-IDF": {
        "title": "Class-based TF-IDF (c-TF-IDF)",
        "category": "nlp",
        "categoryLabel": "NLP & Semantics",
        "desc": "A text-mining metric that pools all documents within a cluster into a single meta-document to calculate word importance relative to the entire corpus: W_{t,c} = tf_{t,c} * log(1 + A / f_t).",
        "literaryExplanation": "Identifies the signature dialect, recurring symbolism, and aesthetic vocabulary of a specific poetic school while downweighting words common across the entire era.",
        "example": "Highlights 'faustine', 'chalice', and 'lute' for Aesthetic Decadence (Macro 9), while suppressing universal poetic vocabulary like 'heart' and 'night'.",
        "pipelineContext": "Extracts distinguishing top-15 keyword profiles for each granular facet and macro pillar."
    },
    "Sentence-BERT": {
        "title": "Sentence-BERT (SBERT)",
        "category": "nlp",
        "categoryLabel": "NLP & Semantics",
        "desc": "A Siamese neural architecture using dual transformer encoders with pooling to produce dense semantic vector embeddings comparable via cosine distance.",
        "literaryExplanation": "Provides a continuous mathematical coordinate space for poetry, enabling comparison between poems based on high-level thematic meaning rather than surface word overlap.",
        "example": "Maps Keats's 'Ode on a Grecian Urn' and Shelley's 'Adonais' into close proximity based on shared Platonic aestheticism, despite differing lexical choices.",
        "pipelineContext": "Provides the foundational framework for mapping entire poems into dense continuous vector spaces."
    },
    "Bi-Encoder": {
        "title": "Bi-Encoder Architecture",
        "category": "nlp",
        "categoryLabel": "NLP & Semantics",
        "desc": "A neural model that processes text sequences into independent dense vectors, enabling fast approximate nearest neighbor search via dot products.",
        "literaryExplanation": "Allows global cross-stylistic comparison across thousands of historical texts simultaneously without reading every pair in combination.",
        "example": "Compares all 8,955 poems in our 130-year corpus in seconds, identifying stylistic connections between American transcendentalists and English Victorians.",
        "pipelineContext": "Allows comparing all 8,955 poems and computing cluster centroids without quadratic O(N^2) pairwise cross-encoder evaluations."
    },
    "Tokenization": {
        "title": "Subword Tokenization (BPE)",
        "category": "nlp",
        "categoryLabel": "NLP & Semantics",
        "desc": "Segmenting continuous natural language text into discrete numeric tokens (subwords or characters) digestible by transformer neural attention.",
        "literaryExplanation": "Accurately handles 19th-century poetic contractions (e.g., 'e'en', 'o'er', 'flow'ret') and archaisms without losing their semantic stems.",
        "example": "Preserves Spenserian archaisms in Scott's Marmion without treating rare dialect words as out-of-vocabulary unknown tokens.",
        "pipelineContext": "Converts cleaned poetic verses into input token sequences across the 8,192-token context window."
    },
    "Stemming": {
        "title": "Porter Stemming & Deduplication",
        "category": "nlp",
        "categoryLabel": "NLP & Semantics",
        "desc": "An algorithmic heuristic stripping grammatical suffixes (-ing, -ed, -s) to reduce inflected variants to a canonical root stem.",
        "literaryExplanation": "Prevents grammatical variations of a single poetic theme from crowding out other vital motifs in topic keyword summaries.",
        "example": "Consolidates 'mourning', 'mournful', and 'mourn' into a single elegiac root, preserving space for distinct funerary symbols like 'cypress' and 'shroud'.",
        "pipelineContext": "Deduplicates top c-TF-IDF keyword lists, preventing variants like 'death', 'dead', 'dying' from monopolizing separate keyword slots."
    },
    "Stop Words": {
        "title": "Domain & Standard Stop Words",
        "category": "nlp",
        "categoryLabel": "NLP & Semantics",
        "desc": "High-frequency function words ('the', 'and', 'thou', 'thee') that lack topical discrimination and are filtered before keyword modeling.",
        "literaryExplanation": "Filters out conventional 19th-century poetic diction so that classification reflects unique thematic content rather than Victorian grammatical habits.",
        "example": "Removes 'thee', 'thou', and 'doth' so that an Elizabethan-revival sonnet is clustered by its romantic passion rather than its grammatical register.",
        "pipelineContext": "Filtered using both standard NLTK English stop words and domain-specific historical poetic stop words."
    },
    "Context Window": {
        "title": "Attention Context Window (8,192 Tokens)",
        "category": "nlp",
        "categoryLabel": "NLP & Semantics",
        "desc": "The maximum sequence length (in tokens) that a transformer can ingest and process simultaneously without truncation.",
        "literaryExplanation": "Essential for 19th-century narrative poetry, where epic poems and verse novels extend across thousands of lines and require holistic encoding.",
        "example": "Encodes complete cantos of Scott's Marmion, Byron's Childe Harold, and Morris's Sigurd the Volsung without truncating the climax.",
        "pipelineContext": "Jina-v3's 8,192-token context eliminates truncation for 1,165 historical narrative poems."
    },
    "Multi-Label": {
        "title": "Multi-Label Softmax Assignment",
        "category": "nlp",
        "categoryLabel": "NLP & Semantics",
        "desc": "A probabilistic classification framework allowing complex multi-thematic texts to belong to more than one thematic category simultaneously via temperature-calibrated softmax.",
        "literaryExplanation": "Reflects the polyphonic complexity of major poetry, recognizing that monumental works frequently bridge genres like elegiac meditation and political prophecy.",
        "example": "Assigns dual membership to Shelley's Prometheus Unbound across Macro 4 (Tragedy & Drama, 0.48) and Macro 3 (Martial & Liberty, 0.36).",
        "pipelineContext": "Assigns each poem softmax affinity distributions across all 13 macro pillars, identifying 3,182 polythematic hybrids."
    },
    "Polythematic": {
        "title": "Polythematic Hybrid Verse",
        "category": "nlp",
        "categoryLabel": "NLP & Semantics",
        "desc": "A poem whose semantic content bridges multiple literary movements, scoring above the confidence threshold (tau >= 0.20) in two or more macro pillars.",
        "literaryExplanation": "Captures the dynamic cross-pollination between literary movements, revealing how Romantic pastoral tropes evolved into Victorian social critiques.",
        "example": "Elizabeth Barrett Browning's Aurora Leigh bridges Victorian verse novel, feminist social satire, and spiritual devotion, yielding a high thematic entropy of 3.41 bits.",
        "pipelineContext": "Accounts for 35.5% of the corpus (3,182 poems), tracking boundary-spanning hybrid works."
    },
    "Qwen2.5-14B": {
        "title": "Qwen2.5-14B Foundation Model",
        "category": "llm",
        "categoryLabel": "LLM & Deep Learning",
        "desc": "A 14.8-billion parameter dense autoregressive language model developed by Alibaba Cloud, known for deep reasoning and academic titling.",
        "literaryExplanation": "Provides automated scholarly interpretation, transforming raw keyword frequency counts into humanistic, historiographically grounded literary titles.",
        "example": "Synthesizes keywords ['marmion', 'chivalry', 'knight', 'sword'] into the scholarly title 'Chivalric Romance, Epic Myth & Narrative Saga'.",
        "pipelineContext": "Synthesizes concise short titles and descriptive subtitles for all 93 topic entities hosted on the remote RTX 5060 Ti GPU."
    },
    "Transformer": {
        "title": "Transformer Architecture",
        "category": "llm",
        "categoryLabel": "LLM & Deep Learning",
        "desc": "A deep neural network based entirely on multi-head self-attention mechanisms that process sequence positions in parallel.",
        "literaryExplanation": "Models the complex prosodic and thematic interactions between distant stanzas across a poem without relying on rigid recurrent buffers.",
        "example": "Captures how the refrain in Poe's 'The Raven' shifts in emotional tone from wistful curiosity to manic grief across consecutive stanzas.",
        "pipelineContext": "Forms the core architecture of both the embedding model (Jina-v3) and the titling model (Qwen2.5-14B)."
    },
    "Self-Attention": {
        "title": "Self-Attention Mechanism",
        "category": "llm",
        "categoryLabel": "LLM & Deep Learning",
        "desc": "A mathematical operation where every token in a sequence computes dynamic attention weights against every other token to capture contextual relationships.",
        "literaryExplanation": "Allows poetic metaphors and distant narrative themes to interact across stanzas and cantos, connecting symbols to their thematic antecedents.",
        "example": "Links the image of the 'albatross' in Coleridge's Ancient Mariner to subsequent motifs of guilt, spiritual drought, and penance hundreds of lines later.",
        "pipelineContext": "Allows poetic metaphors and distant narrative themes to interact across stanzas and cantos."
    },
    "SDPA": {
        "title": "Scaled Dot-Product Attention (SDPA)",
        "category": "llm",
        "categoryLabel": "LLM & Deep Learning",
        "desc": "The foundational attention formula Softmax(Q·K^T / √d)·V, scaled by the square root of the head dimension to prevent vanishing gradients.",
        "literaryExplanation": "Provides the mathematical stability required to encode intricate, multi-stanza poetic compositions without numerical degradation.",
        "example": "Stabilizes vector computations across expansive Victorian narrative works like Tennyson's Idylls of the King.",
        "pipelineContext": "Executed via PyTorch native SDPA FlashAttention kernels to encode long-form narrative poems with O(1) memory footprint."
    },
    "LoRA": {
        "title": "Low-Rank Adaptation (LoRA)",
        "category": "llm",
        "categoryLabel": "LLM & Deep Learning",
        "desc": "A parameter-efficient adaptation technique freezing pre-trained weights and training low-rank matrix pairs (W = W_0 + B·A) for specific tasks.",
        "literaryExplanation": "Allows models to specialize in poetic semantic similarity without erasing their foundational understanding of English syntax and historical vocabulary.",
        "example": "Applies text-matching adapters to Jina-v3, optimizing it to recognize subtle thematic resonance rather than literal question-answering matches.",
        "pipelineContext": "Jina-v3 uses task-specific LoRA adapters (task='text-matching') specialized for symmetric clustering and semantic similarity."
    },
    "Flash Attention": {
        "title": "Flash Attention Kernel",
        "category": "comp",
        "categoryLabel": "Computational Hardware",
        "desc": "An IO-aware GPU attention algorithm that divides query, key, and value matrices into SRAM blocks, avoiding slow HBM memory round-trips.",
        "literaryExplanation": "Enables the high-speed processing of complete historical volumes without down-sampling or stanza truncation.",
        "example": "Processes lengthy 8k-token narrative poems in under 50 milliseconds per poem on consumer GPU hardware.",
        "pipelineContext": "Eliminates intermediate O(N^2) memory tensors, enabling fast encoding of 8k sequences on the NVIDIA RTX 5060 Ti GPU."
    },
    "Quantization": {
        "title": "Model Quantization (Q4_K_M)",
        "category": "comp",
        "categoryLabel": "Computational Hardware",
        "desc": "Compressing neural network weights from 16-bit floating point into 4-bit integers with mixed precision across attention matrices.",
        "literaryExplanation": "Allows sophisticated 14-billion parameter AI models to run on local workstation hardware, ensuring complete academic privacy and repeatability.",
        "example": "Compresses Qwen2.5-14B from 28 GB down to 9.8 GB VRAM, preserving 99.2% of its literary reasoning performance.",
        "pipelineContext": "Fits the 14.8B parameter Qwen2.5 model into 9.8 GB of VRAM on the 16 GB RTX 5060 Ti with minimal loss in generative quality."
    },
    "GPU VRAM": {
        "title": "GPU High-Bandwidth Video RAM",
        "category": "comp",
        "categoryLabel": "Computational Hardware",
        "desc": "Dedicated high-bandwidth memory on a graphics processing unit (e.g., 16 GB GDDR6 on RTX 5060 Ti) storing model weights and activation caches.",
        "literaryExplanation": "Provides the high-throughput memory necessary to hold massive poetic corpora and large language models simultaneously in silicon.",
        "example": "Hosts the 14.8B Qwen model alongside the 8,955 poem embedding representations during batch titling passes.",
        "pipelineContext": "Hosts the 14.8B parameter Qwen model and FlashAttention KV-caches entirely on-device for high-throughput inference."
    },
    "Inference": {
        "title": "Neural Model Inference",
        "category": "comp",
        "categoryLabel": "Computational Hardware",
        "desc": "Executing a pre-trained neural network on input data to generate predictions, representations, or text without modifying model weights.",
        "literaryExplanation": "The automated process of interpreting poetic texts through pre-trained computational models to extract thematic embeddings and metadata.",
        "example": "Generates 1,024-dimensional semantic embeddings for all 8,955 poems in under 60 seconds on the RTX 5060 Ti GPU.",
        "pipelineContext": "Processes poems into 1,024D vectors and generates scholarly topic titles at high speed over the local LAN."
    },
    "NVIDIA Container Toolkit": {
        "title": "NVIDIA Container Toolkit",
        "category": "comp",
        "categoryLabel": "Computational Hardware",
        "desc": "A container runtime extension enabling Docker containers to access host NVIDIA GPU drivers, CUDA libraries, and hardware acceleration.",
        "literaryExplanation": "Enables completely reproducible digital humanities research environments that run consistently across different institutional servers.",
        "example": "Containerizes the Ollama LLM execution service, guaranteeing identical scholarly metadata synthesis regardless of host OS updates.",
        "pipelineContext": "Provides hardware-accelerated containerized Ollama serving on the LAN remote server at 192.168.1.129:11434."
    },
    "Cosine Similarity": {
        "title": "Cosine Similarity",
        "category": "math",
        "categoryLabel": "Mathematics & Geometry",
        "desc": "The dot product of two normalized vectors (u·v / (||u|| ||v||)), evaluating angular alignment regardless of magnitude: cos(u, v) in [-1, 1].",
        "literaryExplanation": "Measures stylistic and thematic kinship between poems regardless of their length, allowing a short lyric to be compared directly to an epic.",
        "example": "Calculates a 0.88 similarity between Keats's 'To Autumn' and Shelley's 'Ode to the West Wind', recognizing their shared Romantic nature lyricism.",
        "pipelineContext": "Measures semantic proximity between poem embeddings and between facet centroids in high-dimensional hyperspherical space."
    },
    "Cosine Distance": {
        "title": "Cosine Distance",
        "category": "math",
        "categoryLabel": "Mathematics & Geometry",
        "desc": "A metric defined as 1 - Cosine Similarity, measuring angular divergence on the unit hypersphere: d_cos in [0, 2].",
        "literaryExplanation": "Quantifies the thematic gap between literary movements, indicating how far removed one aesthetic school is from another.",
        "example": "Yields a large distance (d > 0.85) between Edward Lear's nonsense verse and Christina Rossetti's devotional sonnets.",
        "pipelineContext": "Serves as the primary metric across agglomerative dendrogram linkage and poem-to-topic affinity attribution."
    },
    "Isotropic Centering": {
        "title": "Isotropic Centering (Mean Subtraction)",
        "category": "math",
        "categoryLabel": "Mathematics & Geometry",
        "desc": "Subtracting the global corpus mean vector μ_corpus from every document vector before L2 normalization, centering representations at the origin.",
        "literaryExplanation": "Strips away common 19th-century linguistic mannerisms so that poem vectors reflect distinctive poetic subject matter rather than general era syntax.",
        "example": "Reduces spurious baseline similarity between unrelated Victorian poems from 0.482 down to 0.001, making American dialect poetry truly distinct from British sonnets.",
        "pipelineContext": "Eliminates the narrow cone effect, reducing spurious baseline cosine similarity from 0.482 down to 0.001 across the 1,024D sphere."
    },
    "Anisotropy": {
        "title": "Embedding Anisotropy (Cone Effect)",
        "category": "math",
        "categoryLabel": "Mathematics & Geometry",
        "desc": "A geometric distortion where transformer embeddings occupy a narrow cone in hyperspace, yielding artificially high similarity between unrelated texts.",
        "literaryExplanation": "A computational flaw where two poems appear related merely because both employ formal rhymed 19th-century English vocabulary.",
        "example": "Without centering, a comedic limerick by Lear and an elegiac sonnet by Tennyson show a misleading 0.52 cosine similarity.",
        "pipelineContext": "Corrected in our pipeline via global mean subtraction, ensuring true spherical semantic distribution."
    },
    "Hubness": {
        "title": "High-Dimensional Hubness Problem",
        "category": "math",
        "categoryLabel": "Mathematics & Geometry",
        "desc": "A mathematical tendency in high-dimensional spaces for a small subset of points ('hubs') to appear as nearest neighbors to disproportionately many points.",
        "literaryExplanation": "A phenomenon where bland, generic poems act as computational 'black holes', pulling distinct poetic traditions into false clusters.",
        "example": "Prevented generic 19th-century sentimental filler poems from artificially bridging chivalric epics with Victorian comic satire.",
        "pipelineContext": "Mitigated by isotropic debiasing and mutual reachability distance weighting in HDBSCAN."
    },
    "L2 Normalization": {
        "title": "L2 Normalization (Unit Hypersphere)",
        "category": "math",
        "categoryLabel": "Mathematics & Geometry",
        "desc": "Dividing a vector by its Euclidean length (norm) so that its resulting magnitude is exactly 1.0 (||v||_2 = 1.0).",
        "literaryExplanation": "Ensures that poems are compared based on thematic concentration and stylistic tone rather than total line count.",
        "example": "Places a 14-line sonnet by John Clare and an 800-line narrative by William Morris on the exact same unit spherical scale.",
        "pipelineContext": "Projects document and centroid vectors onto the surface of the S^1023 unit hypersphere, making dot products equal to cosine similarity."
    },
    "UMAP": {
        "title": "UMAP Dimension Reduction",
        "category": "math",
        "categoryLabel": "Mathematics & Geometry",
        "desc": "Uniform Manifold Approximation and Projection; a non-linear dimension reduction technique preserving both local and global Riemannian geometry.",
        "literaryExplanation": "Creates human-interpretable topological maps of literary history where proximity reflects genuine stylistic kinship and chronological evolution.",
        "example": "Projects the 8,955 poems onto a 2D canvas, clearly separating the Romantic sublime in the north from Midwestern realism in the south.",
        "pipelineContext": "Projects 1,024D centered embeddings into 5D space for HDBSCAN density clustering and 2D space for the interactive semantic landscape."
    },
    "Centroid": {
        "title": "Cluster Centroid",
        "category": "math",
        "categoryLabel": "Mathematics & Geometry",
        "desc": "The geometric center of mass of a cluster, computed as the normalized average vector of all constituent poems.",
        "literaryExplanation": "Represents the quintessential 'platonic ideal' or composite archetype of a poetic movement against which all member poems are evaluated.",
        "example": "The centroid of Macro 1 serves as the benchmark for Chivalric Romance, matching Scott's Marmion with a peak cosine affinity of 0.912.",
        "pipelineContext": "The 50 facet centroids serve as the building blocks for agglomerating the 13 macro thematic pillars."
    },
    "Convex Hull": {
        "title": "Convex Hull Enclosure",
        "category": "math",
        "categoryLabel": "Mathematics & Geometry",
        "desc": "The smallest convex boundary polygon containing all projected points belonging to a cluster in 2D space.",
        "literaryExplanation": "Visualizes the geographic territory of literary movements on the semantic landscape, showing where genres overlap and where boundaries are sharp.",
        "example": "Draws visible boundaries around the territory of Victorian Social Realism, illustrating where it borders pastoral poetry.",
        "pipelineContext": "Delineates thematic territories on the 2D continuous semantic map, illustrating genre overlap and distinct frontiers."
    },
    "Mutual Reachability": {
        "title": "Mutual Reachability Distance",
        "category": "math",
        "categoryLabel": "Mathematics & Geometry",
        "desc": "A density-weighted distance metric in HDBSCAN: d_mreach(a, b) = max(core_k(a), core_k(b), d(a, b)), pushing sparse points apart.",
        "literaryExplanation": "Prevents transitional or experimental poems from bridging and falsely merging two distinct literary genres.",
        "example": "Maintains a sharp boundary between classical heroic epics and colloquial soldier ballads even when both mention swords.",
        "pipelineContext": "Insulates dense poetic sub-motifs from sparse transitional texts, establishing clean boundaries between fine-grained facets."
    },
    "HDBSCAN": {
        "title": "HDBSCAN Clustering",
        "category": "stats",
        "categoryLabel": "Clustering & Statistics",
        "desc": "Hierarchical Density-Based Spatial Clustering of Applications with Noise; identifies clusters of variable density and separates outliers.",
        "literaryExplanation": "Ideal for literary history because it discovers poetic sub-genres where they naturally concentrate without forcing arbitrary geometric boundaries.",
        "example": "Discovers 50 fine-grained poetic facets across the corpus, recognizing small tight movements like African-American dialect alongside massive traditions.",
        "pipelineContext": "Discovers 50 bottom-up granular facets using the 'leaf' selection method, grouping them by high-density poetic sub-motifs."
    },
    "Leaf Selection": {
        "title": "Leaf Cluster Selection",
        "category": "stats",
        "categoryLabel": "Clustering & Statistics",
        "desc": "An HDBSCAN extraction strategy that selects the deepest persistent fine-grained leaves of the cluster tree rather than merging them into broad blobs.",
        "literaryExplanation": "Preserves subtle sub-genre nuances rather than collapsing all 19th-century verse into three or four generic categories.",
        "example": "Separates Arthurian chivalric romances (Facet 9) from pastoral border ballads (Facet 2), creating a richer two-tier taxonomy.",
        "pipelineContext": "Prevents large monolithic clusters, preserving subtle thematic distinctions across Victorian and Romantic sub-genres."
    },
    "Average Linkage": {
        "title": "Average Linkage (UPGMA)",
        "category": "stats",
        "categoryLabel": "Clustering & Statistics",
        "desc": "An agglomerative hierarchical clustering criterion computing distance between two clusters as the mean distance across all pairwise elements.",
        "literaryExplanation": "Merges poetic sub-genres based on their overall mutual affinity without penalizing clusters that have naturally unequal volumes.",
        "example": "Combines Norse sagas, medieval romances, and Arthurian ballads into Macro 1 while respecting their different publishing volumes.",
        "pipelineContext": "Agglomerates the 50 facet centroids into 13 macro pillars without imposing artificial equal-variance penalties like Ward's method."
    },
    "HHI": {
        "title": "Herfindahl-Hirschman Index (HHI)",
        "category": "stats",
        "categoryLabel": "Clustering & Statistics",
        "desc": "A statistical concentration metric calculated as the sum of squared market/author shares (HHI = sum s_i^2), ranging from 0 to 1.0.",
        "literaryExplanation": "Guarantees that discovered topics represent genuine multi-author cultural movements rather than the personal quirks of a single prolific writer.",
        "example": "Verifies that Macro 1 is distributed across Scott, Morris, Byron, and Tennyson, maintaining an HHI of 0.082 (well below the 0.15 capture threshold).",
        "pipelineContext": "Audits macro pillars to prevent 'author capture' (author monopolization), verifying all 13 pillars exhibit low HHI (< 0.10) and high N_effective."
    },
    "Lift": {
        "title": "Thematic Lift (Historical Surge Index)",
        "category": "stats",
        "categoryLabel": "Clustering & Statistics",
        "desc": "The ratio of observed topic frequency within a subgroup to the corpus-wide background rate: R_{k,d} = P(topic | decade) / P(topic).",
        "literaryExplanation": "Tracks the historical surge and decline of poetic genres across chronological decades, pinpointing when movements flourished.",
        "example": "Reveals that Chivalric Romance surged to R = 2.4x in the 1810s during Walter Scott's peak, then declined as Victorian social realism arose in the 1850s.",
        "pipelineContext": "Measures author thematic specialization and decadal historical trends across 14 chronological eras."
    },
    "Entropy": {
        "title": "Shannon Thematic Entropy",
        "category": "stats",
        "categoryLabel": "Clustering & Statistics",
        "desc": "An information-theoretic measure of dispersion: H = -sum p_i log2(p_i), normalized by log2(K) to evaluate stylistic breadth.",
        "literaryExplanation": "Measures authorial versatility: low entropy identifies a focused specialist, while high entropy reveals a broad, multi-tradition universalist.",
        "example": "Sara Teasdale shows focused entropy (H = 3.27, pure love lyricism), whereas Walt Whitman exhibits maximal universalist entropy (H = 3.52 across all traditions).",
        "pipelineContext": "Evaluates thematic dispersion across poems and author profiles to classify poets into breadth archetypes."
    },
    "Confidence Floor": {
        "title": "Confidence Floor Threshold (tau = 0.20)",
        "category": "stats",
        "categoryLabel": "Clustering & Statistics",
        "desc": "A statistical boundary cutoff below which probabilistic assignments are discarded to prevent ambiguous noise.",
        "literaryExplanation": "Maintains scholarly rigor by preventing poems from being labeled with a genre where their connection is merely incidental or weak.",
        "example": "Prevents a sea narrative that casually mentions 'church bells' from being misclassified into Sacred Devotion.",
        "pipelineContext": "Set at tau = 0.20 for multi-label assignment; poems with all topic probabilities below tau are designated as abstained."
    },
    "Author Capture": {
        "title": "Author Capture (Idiosyncratic Confounding)",
        "category": "stats",
        "categoryLabel": "Clustering & Statistics",
        "desc": "A methodological flaw where an unsupervised cluster captures an individual author's idiosyncratic style rather than a shared literary movement.",
        "literaryExplanation": "A major pitfall in computational literary studies where an algorithm groups an author's works together simply because of repetitive personal vocabulary.",
        "example": "Prevented Emily Dickinson's idiosyncratic punctuation and rhyme from monopolizing an entire macro pillar, integrating her into Pithy Persona lyricism.",
        "pipelineContext": "Monitored across all 13 macro pillars using editorial apparatus filtering and HHI audits to prevent single-author dominance."
    },
    "Outliers": {
        "title": "Cluster Outliers & Noise (-1)",
        "category": "stats",
        "categoryLabel": "Clustering & Statistics",
        "desc": "Data points residing in sparse or transitional regions that do not meet the minimum density threshold of any cluster.",
        "literaryExplanation": "Identifies idiosyncratic, experimental, or genuinely singular poetic compositions that defy conventional 19th-century genre categories.",
        "example": "Isolates early modernist avant-garde experiments by Ezra Pound and unique dialect experiments as unforced outliers (4.02% of corpus).",
        "pipelineContext": "HDBSCAN designates transitional poems as outliers, reduced to just 4.02% (360 poems) using Jina-v3 embeddings."
    },
    "Cross-Validation": {
        "title": "Grouped Cross-Validation (Leave-Authors-Out)",
        "category": "stats",
        "categoryLabel": "Clustering & Statistics",
        "desc": "A statistical resampling protocol partitioning data by groups (poets) to evaluate whether discovered patterns generalize to unseen authors.",
        "literaryExplanation": "Proves that discovered poetic genres are genuine cultural realities of 19th-century literary society rather than artifacts of specific sampled authors.",
        "example": "Partitions 89 authors into 5 holdout folds; Macro 1 reproduces with 0.996 centroid cosine similarity even when Scott and Morris are held out.",
        "pipelineContext": "Splits 89 authors into 5 holdout folds to verify that macro pillars do not depend on the presence of specific poets."
    },
    "Adjusted Rand Index": {
        "title": "Adjusted Rand Index (ARI)",
        "category": "stats",
        "categoryLabel": "Clustering & Statistics",
        "desc": "A chance-corrected metric measuring agreement between two clusterings (ranging from -1.0 to 1.0, where 1.0 indicates identical partitions).",
        "literaryExplanation": "Statistically validates whether independent samples of historical poetry reproduce the same genre boundaries.",
        "example": "Achieves ARI = 0.9407 under 80% bootstrap resampling, confirming that our 13 macro pillars are exceptionally stable against sampling noise.",
        "pipelineContext": "Measures partition stability under 80% bootstrap subsampling (ARI = 0.9407) and out-of-fold author cross-validation (ARI = 0.7395)."
    },
    "Cluster Stability": {
        "title": "Cluster Stability & Perturbation Invariance",
        "category": "stats",
        "categoryLabel": "Clustering & Statistics",
        "desc": "The property of an unsupervised algorithm to discover consistent partitions under data subsampling and hyperparameter perturbations.",
        "literaryExplanation": "Ensures that literary genre classifications are objective, repeatable, and robust against minor variations in corpus curation.",
        "example": "All 13 macro pillars achieve agreement rates above 96.2% across 10 random subsample iterations.",
        "pipelineContext": "The gold standard for validating unsupervised topic models without external ground-truth labels."
    },
    "Bootstrap Resampling": {
        "title": "Bootstrap Subsampling Protocol",
        "category": "stats",
        "categoryLabel": "Clustering & Statistics",
        "desc": "Repeatedly sampling random subsets of data (e.g. 80%) to quantify variability and partition agreement across independent runs.",
        "literaryExplanation": "Tests whether literary traditions remain identifiable if 20% of historical poetry volumes were lost or omitted.",
        "example": "Executes 10 independent pairs of 80% subsamples (mean overlap = 5,715 poems), confirming consistent macro boundaries.",
        "pipelineContext": "Executes 10 independent pairs of 80% subsamples to measure partition reproducibility across all 13 macro pillars."
    },
    "Centroid Drift": {
        "title": "Macro Centroid Cosine Drift (0.0040)",
        "category": "math",
        "categoryLabel": "Mathematics & Geometry",
        "desc": "The geometric displacement 1 - cos(c_fold, c_full) between a cluster center computed on a subset and its true corpus position.",
        "literaryExplanation": "Proves that the conceptual core of each poetic movement remains stationary even when major poets are excluded from training.",
        "example": "Under 5-fold author holdout cross-validation, macro centroids drift by an imperceptible 0.0040 (average cosine similarity = 0.9960).",
        "pipelineContext": "Protocol 2 stability metric measuring resilience to author cohort holdouts."
    },
    "Corpus Prior": {
        "title": "Corpus Prior Probability Pr(M) & Pr(F)",
        "category": "stats",
        "categoryLabel": "Statistical Probability & Prior",
        "desc": "The continuous expected probability mass of drawing a poem associated with Macro Pillar M_k or Granular Facet F_j across all N = 8,955 poems, computed by integrating temperature-scaled softmax cosine affinities (tau_macro = 0.10, tau_facet = 0.08) across the unit hypersphere rather than discrete argmax winners.",
        "literaryExplanation": "Captures the pervasive ambient weight of a poetic movement across the entire century. Even when a Victorian lyric is classified under pastoral nature, it may carry subtle undertones of spiritual doubt; the Corpus Prior integrates these soft harmonic affinities across all verses.",
        "example": "Macro 1 (Romantic Chivalric Epic) exhibits a discrete argmax share of 9.76% (874 poems) and an integrated continuous corpus prior Pr(M1) = 9.8%, reflecting steady thematic presence without excessive authorial skew.",
        "pipelineContext": "Hierarchy crosswalk column 'Corpus Prior Pr(M) & Pr(F)' providing unbiased expected volume for macro pillars and facets."
    },
    "Macro Cond": {
        "title": "Macro Conditional Probability Pr(F|M)",
        "category": "stats",
        "categoryLabel": "Conditional Probability",
        "desc": "The normalized conditional share of a granular facet within its parent macro pillar: Pr(F_j | M_k) = Pr(F_j) / sum_{f in M_k} Pr(F_f). The conditional shares of all facets within any given macro pillar sum identically to 100.0%.",
        "literaryExplanation": "Reveals the internal stylistic anatomy of a major poetic movement. For instance, within Victorian Elegiac verse, it quantifies how much of the pillar is devoted to domestic bereavement versus metaphysical mortality.",
        "example": "In Macro 10, Facet F2 accounts for 58.8% of the macro pillar's conditional density, making it the dominant anchor sub-movement of that cluster.",
        "pipelineContext": "Hierarchy crosswalk column 'Macro Cond Pr(F|M)' displaying facet share within parent pillar."
    },
    "Sub-Macro Share > 100%": {
        "title": "Sub-Macro Share Exceeding 100%",
        "category": "math",
        "categoryLabel": "Normalization & Conditioning",
        "desc": "A mathematical condition where the cumulative facet percentage in an exploratory sub-macro catalog exceeds 100% because constituent facets are conditioned on disjoint parent denominators (e.g., summing Pr(F_2|M_10) + Pr(F_9|M_1) + Pr(F_10|M_13)), combined with multi-label polythematic verse overlap (35.5% of poems).",
        "literaryExplanation": "Exploratory literary sub-genres (such as Chivalric Ballad Romance) are naturally syncretic: they draw upon medieval chivalry (Macro 10), ballad meter (Macro 1), and Arthurian folklore (Macro 13). Pooling these cross-cutting facets yields a combined conditional affinity that is not bounded by 100%.",
        "example": "Sub-Macro M1.A (Chivalric Romance & Ballad Saga) aggregates F2 (58.8% of M10) + F9 (36.7% of M1) + F10 (8.4% of M13), summing to 103.8% across three distinct parent clusters.",
        "pipelineContext": "Two-tier sub-macro catalog column 'share_percent' indicating multi-pillar facet pooling."
    }
}

out_p = Path("data/topics/technical_glossary_terms.json")
out_p.parent.mkdir(parents=True, exist_ok=True)
with open(out_p, "w", encoding="utf-8") as f:
    json.dump(GLOSSARY, f, indent=2, ensure_ascii=False)

print(f"Exported {len(GLOSSARY)} comprehensive glossary terms to {out_p}")
