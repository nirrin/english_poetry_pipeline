"""Pipeline configuration and domain stopwords for Two-Tier Topic Discovery."""

from __future__ import annotations
from dataclasses import dataclass, field, replace
from typing import List, Dict, Any
from sklearn.feature_extraction import text

POETIC_STOPWORDS: List[str] = [
    # Archaic pronouns, verbs, and contractions
    "thee", "thou", "thy", "thine", "ye", "hath", "doth", "dost", "shall", "shalt",
    "wilt", "art", "wert", "didst", "mayst", "upon", "unto", "thus", "yet",
    "tis", "twas", "twill", "neer", "o", "oh", "ah", "ha", "lo", "said", "say",
    "saith", "spake", "came", "come", "went", "see", "saw", "seen", "like",
    "one", "two", "many", "well", "now", "then", "would", "could", "should",
    "might", "must", "whose", "whom", "where", "whence", "whither", "ever",
    "never", "still", "did", "know", "knew", "away", "yon", "yonder", "oft",
    "often", "anon", "mid", "amid", "among", "till", "unto", "upon",
    # Contraction and OCR fragments (1-2 chars handled by regex, but listed here too)
    "er", "re", "ve", "ll", "st", "th", "em", "en",
    # Dialect phonetic tokens
    "de", "dat", "dey", "fu", "tew", "thet", "thar", "wha", "wi", "ae", "ay", "aye",
    # Narrative ballad names and recurrent character tokens
    "juan", "don", "betty", "johnny", "susan", "hodge", "gurton", "grimalkin", "goody", "harry",
    # Bibliographic / Gutenberg tokens
    "gutenberg", "project", "ebook", "vol", "16mo", "pp", "illus", "footnote",
    "ed", "edition", "mr", "mrs", "ms", "dr",
    # High-frequency generic poetic filler nouns / adjectives
    "heart", "life", "eyes", "soul", "world", "earth", "day", "days", "time",
    "man", "men", "sweet", "good", "great", "little", "old", "new", "long",
    "fair", "bright", "dear", "poor", "far", "near", "high", "deep",
]


@dataclass
class PipelineConfig:
    """Configuration hyperparameters for Two-Tier Topic Discovery (v0.5.0)."""

    version: str = "0.6.0"
    scoring_version: str = "v0.6.0-shared-token-chunks"
    threshold_version: str = "v0.6.0-background-constrained"
    taxonomy_version: str = "0.6.0"

    require_source_provenance: bool = True
    bodies_dir: str = "data/prepared/bodies"
    embedding_revision: str | None = None

    # Embedding settings
    embedding_model: str = "all-MiniLM-L6-v2"  # 6-layer MiniLM, 384 dimensions
    device: str = "cuda"  # fallback to cpu handled dynamically
    batch_size: int = 64
    embedding_strategy: str = "chunk_mean"  # "chunk_mean" (no truncation) or "truncate"
    chunk_max_tokens: int = 192  # window size for long-poem chunking
    chunk_overlap: int = 32  # overlap between consecutive chunks

    # Chunk-level thematic scoring (v0.5.0)
    use_chunk_thematic_scoring: bool = True
    chunk_quantile_weight: float = 0.30
    chunk_support_threshold: float = 0.50

    # Residual topic discovery & automated validation (v0.5.0)
    run_residual_discovery: bool = True
    run_automated_validation: bool = True

    # UMAP parameters
    umap_n_neighbors: int = 10
    umap_n_components: int = 10
    umap_min_dist: float = 0.0
    umap_metric: str = "cosine"
    random_state: int = 1798

    # HDBSCAN clustering parameters
    hdbscan_min_cluster_size: int = 8
    hdbscan_min_samples: int = 2
    hdbscan_cluster_selection_method: str = "leaf"
    preserve_outliers: bool = True  # Preserve noise label -1 as Unclassified
    outlier_reassignment_threshold: float = 0.55  # only reassign if cosine > threshold

    # Hierarchy reduction targets
    target_nr_facets: int = 60
    target_nr_macro_pillars: int = 12

    # Statistical reflection audit thresholds
    author_capture_threshold: float = 0.35  # flag if author > 35% in cluster
    min_effective_authors: float = 2.0  # flag if N_effective (1/HHI) < 2.0
    redundancy_cosine_threshold: float = 0.65  # flag if two clusters r > 0.65
    temporal_monopoly_threshold: float = 0.80  # flag if >80% from single decade
    temporal_enrichment_threshold: float = 2.5  # flag if lift R_{k,d} > 2.5

    # Multi-label scoring (Raw Cosine Similarity space [0.0, 1.0])
    multi_label_threshold: float = 0.55  # raw cosine similarity threshold for active thematic presence
    theme_abstention_threshold: float = 0.45  # threshold below which primary theme is abstained / unassigned
    top_k_multi_labels: int = 3

    # Parameter exploration grids for stability testing
    umap_param_candidates: Dict[str, Any] = field(default_factory=lambda: {
        "n_neighbors": [10, 20, 50],
        "n_components": [5, 10, 15],
        "min_dist": [0.0, 0.1],
    })
    hdbscan_param_candidates: Dict[str, Any] = field(default_factory=lambda: {
        "min_cluster_size": [15, 30, 50],
        "min_samples": [2, 5, 10],
    })

    # Corpus extrapolation
    full_corpus_size: int = 8077  # Exact eligible Analysis-Ready Corpus B population

    # LLM Synthesis
    llm_backend: str = "ollama"
    llm_model: str = "llama3"
    llm_base_url: str = "http://localhost:11434/v1"
    llm_api_key: str = "ollama"

    # Stopwords
    custom_stopwords: List[str] = field(default_factory=lambda: POETIC_STOPWORDS)

    def get_full_stopwords(self) -> List[str]:
        """Combine standard English stopwords with specialized 19th-century poetic tokens."""
        return sorted(list(text.ENGLISH_STOP_WORDS.union(self.custom_stopwords)))

    def adapt_for_sample_size(self, n_docs: int) -> PipelineConfig:
        """Dynamically adapt cluster thresholds for small test/benchmark cohorts."""
        if n_docs < 3:
            raise ValueError("At least three eligible observations are required for discovery")
        return replace(self,
            umap_n_neighbors=min(self.umap_n_neighbors, n_docs-1),
            umap_n_components=min(self.umap_n_components, max(1,n_docs-2)),
            hdbscan_min_cluster_size=min(self.hdbscan_min_cluster_size,max(2,n_docs//4)),
            hdbscan_min_samples=min(self.hdbscan_min_samples,max(1,n_docs//5)),
            target_nr_facets=min(self.target_nr_facets,max(2,n_docs//12)),
            target_nr_macro_pillars=min(self.target_nr_macro_pillars,max(2,n_docs//40)),
        )
