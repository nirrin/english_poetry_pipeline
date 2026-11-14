"""Pipeline configuration and domain stopwords for Two-Tier Topic Discovery."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List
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

    version: str = "0.5.2"
    scoring_version: str = "v0.5.2-two-tier-calibrated"
    threshold_version: str = "v0.5.2-empirical-null"
    taxonomy_version: str = "0.5.2"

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
        adapted = PipelineConfig(
            version=self.version,
            embedding_model=self.embedding_model,
            device=self.device,
            batch_size=self.batch_size,
            embedding_strategy=self.embedding_strategy,
            chunk_max_tokens=self.chunk_max_tokens,
            chunk_overlap=self.chunk_overlap,
            umap_n_neighbors=min(self.umap_n_neighbors, max(3, n_docs // 15)),
            umap_n_components=min(self.umap_n_components, max(3, n_docs // 20)),
            umap_min_dist=self.umap_min_dist,
            umap_metric=self.umap_metric,
            random_state=self.random_state,
            hdbscan_min_cluster_size=max(5, min(self.hdbscan_min_cluster_size, max(6, n_docs // 40))),
            hdbscan_min_samples=max(1, min(self.hdbscan_min_samples, max(2, n_docs // 100))),
            hdbscan_cluster_selection_method=self.hdbscan_cluster_selection_method,
            preserve_outliers=self.preserve_outliers,
            outlier_reassignment_threshold=self.outlier_reassignment_threshold,
            target_nr_facets=min(self.target_nr_facets, max(4, n_docs // 12)),
            target_nr_macro_pillars=min(self.target_nr_macro_pillars, max(2, n_docs // 40)),
            author_capture_threshold=self.author_capture_threshold,
            min_effective_authors=self.min_effective_authors,
            redundancy_cosine_threshold=self.redundancy_cosine_threshold,
            temporal_monopoly_threshold=self.temporal_monopoly_threshold,
            temporal_enrichment_threshold=self.temporal_enrichment_threshold,
            multi_label_threshold=self.multi_label_threshold,
            theme_abstention_threshold=self.theme_abstention_threshold,
            top_k_multi_labels=self.top_k_multi_labels,
            umap_param_candidates=self.umap_param_candidates,
            hdbscan_param_candidates=self.hdbscan_param_candidates,
            llm_backend=self.llm_backend,
            llm_model=self.llm_model,
            llm_base_url=self.llm_base_url,
            llm_api_key=self.llm_api_key,
            custom_stopwords=self.custom_stopwords,
            scoring_version=self.scoring_version,
            threshold_version=self.threshold_version,
            taxonomy_version=self.taxonomy_version,
            use_chunk_thematic_scoring=self.use_chunk_thematic_scoring,
            chunk_quantile_weight=self.chunk_quantile_weight,
            chunk_support_threshold=self.chunk_support_threshold,
            run_residual_discovery=self.run_residual_discovery,
            run_automated_validation=self.run_automated_validation,
        )
        return adapted
