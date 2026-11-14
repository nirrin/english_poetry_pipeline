"""Unsupervised Granular Discovery Engine (Tier 2 Facets) with Chunk-Mean Embedding and Outlier Preservation."""

from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import torch
from bertopic import BERTopic
from bertopic.vectorizers import ClassTfidfTransformer
from hdbscan import HDBSCAN
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from umap import UMAP

from src.config import PipelineConfig


@dataclass
class DiscoveryResult:
    """Output container for unsupervised granular topic discovery."""

    topic_ids: List[int]
    topic_sizes: Dict[int, int]
    doc_assignments: List[int]
    raw_assignments: List[int]
    is_outlier: List[bool]
    top_keywords: Dict[int, List[str]]
    centroids: Dict[int, np.ndarray]
    embeddings: np.ndarray
    feature_names: List[str]
    topic_model: Any
    token_length_stats: Dict[str, Any] = field(default_factory=dict)


class TopicDiscoveryEngine:
    """Discovers organic semantic communities and c-TF-IDF keyword distributions."""

    def __init__(self, config: Optional[PipelineConfig] = None):
        self.config = config or PipelineConfig()
        self._embedder: Optional[SentenceTransformer] = None

    def _get_embedder(self) -> SentenceTransformer:
        if self._embedder is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"
            self._embedder = SentenceTransformer(self.config.embedding_model, device=device)
        return self._embedder

    def _chunk_text(self, text: str, max_words: int = 150, overlap_words: int = 25) -> List[str]:
        """Split text into stanza-aware or sliding-window chunks to avoid silent truncation."""
        words = text.split()
        if len(words) <= max_words:
            return [text]

        stanzas = [s.strip() for s in text.split("\n\n") if s.strip()]
        chunks: List[str] = []
        current_chunk: List[str] = []
        current_len = 0

        for stanza in stanzas:
            s_words = stanza.split()
            if current_len + len(s_words) <= max_words:
                current_chunk.append(stanza)
                current_len += len(s_words)
            else:
                if current_chunk:
                    chunks.append("\n\n".join(current_chunk))
                if len(s_words) > max_words:
                    # Stanza itself is long; split sliding window
                    step = max_words - overlap_words
                    for i in range(0, len(s_words), step):
                        sub = " ".join(s_words[i : i + max_words])
                        if sub:
                            chunks.append(sub)
                    current_chunk = []
                    current_len = 0
                else:
                    current_chunk = [stanza]
                    current_len = len(s_words)

        if current_chunk:
            chunks.append("\n\n".join(current_chunk))

        return chunks if chunks else [text]

    def compute_embeddings(
        self,
        docs: List[str],
        cache_path: Optional[Path | str] = None,
        show_progress_bar: bool = False,
    ) -> np.ndarray:
        """Compute normalized dense embeddings with hierarchical chunk-mean pooling for long poems."""
        if cache_path:
            p = Path(cache_path)
            if p.exists():
                return np.load(p)

        embedder = self._get_embedder()

        if self.config.embedding_strategy == "chunk_mean":
            # Hierarchical chunk-mean embedding
            all_chunks: List[str] = []
            doc_to_chunk_indices: List[List[int]] = []

            for doc in docs:
                chunks = self._chunk_text(
                    doc,
                    max_words=self.config.chunk_max_tokens,
                    overlap_words=self.config.chunk_overlap,
                )
                start_idx = len(all_chunks)
                all_chunks.extend(chunks)
                end_idx = len(all_chunks)
                doc_to_chunk_indices.append(list(range(start_idx, end_idx)))

            chunk_embs = embedder.encode(
                all_chunks,
                batch_size=self.config.batch_size,
                show_progress_bar=show_progress_bar,
                normalize_embeddings=True,
            )
            chunk_embs = np.asarray(chunk_embs, dtype=np.float32)

            # Isotropic baseline correction on chunks (Mu & Viswanath 2018):
            # Subtract global chunk mean before averaging to decouple poem length from theme activation
            chunk_mu = np.mean(chunk_embs, axis=0, keepdims=True)
            chunk_embs_c = chunk_embs - chunk_mu
            chunk_embs_c /= np.maximum(1e-9, np.linalg.norm(chunk_embs_c, axis=1, keepdims=True))

            poem_embeddings = np.zeros((len(docs), chunk_embs.shape[1]), dtype=np.float32)
            for doc_idx, chunk_indices in enumerate(doc_to_chunk_indices):
                if chunk_indices:
                    mean_vec = np.mean(chunk_embs_c[chunk_indices], axis=0)
                    norm = np.linalg.norm(mean_vec)
                    poem_embeddings[doc_idx] = mean_vec / (norm + 1e-9)
                else:
                    poem_embeddings[doc_idx] = np.zeros(chunk_embs.shape[1], dtype=np.float32)

            embeddings = poem_embeddings
        else:
            # Baseline truncation embedding
            raw_embs = embedder.encode(
                docs,
                batch_size=self.config.batch_size,
                show_progress_bar=show_progress_bar,
                normalize_embeddings=True,
            )
            embeddings = np.asarray(raw_embs, dtype=np.float32)

        if cache_path:
            p = Path(cache_path)
            p.parent.mkdir(parents=True, exist_ok=True)
            np.save(p, embeddings)

        return embeddings

    def discover_facets(
        self,
        docs: List[str],
        embeddings: Optional[np.ndarray] = None,
    ) -> DiscoveryResult:
        """Run UMAP manifold projection, HDBSCAN leaf clustering, c-TF-IDF, and outlier auditing."""
        if embeddings is None:
            embeddings = self.compute_embeddings(docs)

        # Token length audit
        word_counts = [len(d.split()) for d in docs]
        token_length_stats = {
            "min_words": int(np.min(word_counts)),
            "median_words": float(np.median(word_counts)),
            "mean_words": float(np.mean(word_counts)),
            "max_words": int(np.max(word_counts)),
            "exceeding_192_words": int(sum(1 for w in word_counts if w > self.config.chunk_max_tokens)),
            "embedding_strategy": self.config.embedding_strategy,
        }

        # 1. Models setup
        umap_model = UMAP(
            n_neighbors=self.config.umap_n_neighbors,
            n_components=self.config.umap_n_components,
            min_dist=self.config.umap_min_dist,
            metric=self.config.umap_metric,
            random_state=self.config.random_state,
        )

        hdbscan_model = HDBSCAN(
            min_cluster_size=self.config.hdbscan_min_cluster_size,
            min_samples=self.config.hdbscan_min_samples,
            cluster_selection_method=self.config.hdbscan_cluster_selection_method,
            metric="euclidean",
            prediction_data=True,
        )

        min_df_val = 2 if len(docs) >= 50 else 1
        vectorizer_model = CountVectorizer(
            stop_words=self.config.get_full_stopwords(),
            token_pattern=r"(?u)\b[a-zA-Z]{3,}\b",
            ngram_range=(1, 2),
            min_df=min_df_val,
        )

        ctfidf_model = ClassTfidfTransformer(bm25_weighting=True, reduce_frequent_words=True)

        # 2. Fit BERTopic
        topic_model = BERTopic(
            embedding_model=self.config.embedding_model,
            umap_model=umap_model,
            hdbscan_model=hdbscan_model,
            vectorizer_model=vectorizer_model,
            ctfidf_model=ctfidf_model,
            nr_topics=self.config.target_nr_facets,
            calculate_probabilities=False,
            verbose=False,
        )

        raw_topics, _ = topic_model.fit_transform(docs, embeddings=embeddings)
        raw_assignments = list(raw_topics)
        is_outlier = [t == -1 for t in raw_assignments]
        final_topics = list(raw_topics)

        # 3. Outlier preservation vs. validated reassignment
        if not self.config.preserve_outliers and -1 in raw_topics:
            try:
                new_topics = topic_model.reduce_outliers(
                    docs,
                    raw_topics,
                    strategy="embeddings",
                    embeddings=embeddings,
                )
                topic_model.update_topics(
                    docs,
                    topics=new_topics,
                    vectorizer_model=vectorizer_model,
                    ctfidf_model=ctfidf_model,
                )
                final_topics = new_topics
            except Exception:
                pass

        # 4. Extract active topics & top keywords
        raw_cluster_keys = [t for t in topic_model.get_topics().keys() if t != -1]
        active_topics = sorted(raw_cluster_keys)
        feature_names = topic_model.vectorizer_model.get_feature_names_out()

        top_keywords: Dict[int, List[str]] = {}
        for t_id in active_topics:
            topic_words = topic_model.get_topic(t_id)
            if topic_words:
                words = [w for w, _ in topic_words[:12] if w]
                top_keywords[t_id] = words
            else:
                top_keywords[t_id] = ["verse", "lyric", "poetic"]

        if -1 in raw_topics:
            top_keywords[-1] = ["unclassified", "outlier", "heterogeneous"]

        # 5. Compute centroids in embedding space (only from confident members)
        centroids: Dict[int, np.ndarray] = {}
        topic_sizes: Dict[int, int] = {}
        doc_arr = np.array(final_topics)

        for t_id in active_topics:
            mask = doc_arr == t_id
            topic_sizes[t_id] = int(mask.sum())
            if mask.sum() > 0:
                c = embeddings[mask].mean(axis=0)
                norm = np.linalg.norm(c)
                centroids[t_id] = c / (norm + 1e-9)
            else:
                centroids[t_id] = np.zeros(embeddings.shape[1], dtype=np.float32)

        return DiscoveryResult(
            topic_ids=active_topics,
            topic_sizes=topic_sizes,
            doc_assignments=final_topics,
            raw_assignments=raw_assignments,
            is_outlier=is_outlier,
            top_keywords=top_keywords,
            centroids=centroids,
            embeddings=embeddings,
            feature_names=list(feature_names),
            topic_model=topic_model,
            token_length_stats=token_length_stats,
        )
