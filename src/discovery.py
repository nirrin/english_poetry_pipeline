"""Unsupervised Granular Discovery Engine (Tier 2 Facets) with Chunk-Mean Embedding and Outlier Preservation."""

from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import json
from src.embedding import split_chunks, normalize
from src.run_registry import content_id
import torch
from bertopic import BERTopic
from bertopic.vectorizers import ClassTfidfTransformer
from hdbscan import HDBSCAN
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from umap import UMAP

from src.config import PipelineConfig
from src.soft_membership import membership_vectors_by_topic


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
    soft_membership_vectors: Optional[np.ndarray] = None
    soft_membership_topic_ids: List[int] = field(default_factory=list)


class TopicDiscoveryEngine:
    """Discovers organic semantic communities and c-TF-IDF keyword distributions."""

    def __init__(self, config: Optional[PipelineConfig] = None):
        self.config = config or PipelineConfig()
        self._embedder: Optional[SentenceTransformer] = None
        self.chunk_mean_ = None
        self.encoded_chunks_ = None
        self.chunk_layout_ = None

    def _get_embedder(self) -> SentenceTransformer:
        if self._embedder is None:
            device = self.config.device
            if device == "cuda" and not torch.cuda.is_available():
                device = "cpu"
            self._embedder = SentenceTransformer(self.config.embedding_model, device=device, revision=self.config.embedding_revision)
        return self._embedder

    def _chunk_text(self, text: str, max_words: int = 150, overlap_words: int = 25) -> List[str]:
        embedder=self._get_embedder()
        return [c.text for c in split_chunks(text,embedder.tokenizer,max_words,overlap_words,embedder.max_seq_length)]

    def compute_embeddings(self, docs, cache_path=None, show_progress_bar=False, *, fit=True):
        if not docs or any(not isinstance(d,str) or not d.strip() for d in docs):
            raise ValueError("Embedding inputs must be nonempty texts")
        if self.config.embedding_strategy != "chunk_mean":
            raise ValueError("Supported strategy is chunk_mean; legacy truncation belongs to baseline scripts")
        embedder=self._get_embedder()
        revision=getattr(embedder[0].auto_model.config,"_commit_hash",None)
        self.model_revision_ = revision
        key=content_id(dict(docs=docs,model=self.config.embedding_model,revision=revision,
            requested_revision=self.config.embedding_revision,strategy=self.config.embedding_strategy,
            window=self.config.chunk_max_tokens,overlap=self.config.chunk_overlap,
            limit=embedder.max_seq_length,transform="centered_normalized_chunk_pool_v3"))
        p=Path(cache_path) if cache_path else None
        if p and p.exists() and p.with_suffix(p.suffix+".json").exists():
            meta=json.loads(p.with_suffix(p.suffix+".json").read_text())
            if meta.get("key")==key and fit:
                values=np.load(p,allow_pickle=False)
                if values.shape==(len(docs),embedder.get_sentence_embedding_dimension()) and np.isfinite(values).all() and content_id(values)==meta.get("array_id"):
                    self.chunk_mean_=np.asarray(meta["chunk_mean"],dtype=np.float32)
                    self.encoded_chunks_=None
                    return values
        layout=[split_chunks(d,embedder.tokenizer,self.config.chunk_max_tokens,
                    self.config.chunk_overlap,embedder.max_seq_length) for d in docs]
        raw=np.asarray(embedder.encode([c.text for cs in layout for c in cs],
            batch_size=self.config.batch_size,show_progress_bar=show_progress_bar,
            normalize_embeddings=True),dtype=np.float32)
        if fit:
            self.chunk_mean_=raw.mean(axis=0,keepdims=True)
        elif self.chunk_mean_ is None:
            raise ValueError("Fit chunk centering on training data before transforming held-out poems")
        centered=normalize(raw-self.chunk_mean_)
        result=[];start=0
        for cs in layout:
            result.append(centered[start:start+len(cs)].mean(axis=0));start+=len(cs)
        result=normalize(np.asarray(result,dtype=np.float32))
        self.encoded_chunks_=normalize(centered)
        self.chunk_layout_=layout
        if p and fit:
            p.parent.mkdir(parents=True,exist_ok=True)
            with p.open('wb') as f: np.save(f,result,allow_pickle=False)
            p.with_suffix(p.suffix+".json").write_text(json.dumps(dict(key=key,array_id=content_id(result),chunk_mean=self.chunk_mean_.tolist())))
        return result

    def discover_facets(
        self,
        docs: List[str],
        embeddings: Optional[np.ndarray] = None,
    ) -> DiscoveryResult:
        """Run UMAP manifold projection, HDBSCAN leaf clustering, c-TF-IDF, and outlier auditing."""
        if embeddings is None:
            embeddings = self.compute_embeddings(docs)

        if len(docs) < 3 or embeddings.shape[0] != len(docs) or not np.isfinite(embeddings).all():
            raise ValueError("Invalid discovery cohort or embeddings")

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
            except Exception as exc:
                raise RuntimeError("Outlier reassignment failed") from exc

        # 4. Extract active topics & top keywords
        raw_cluster_keys = [t for t in topic_model.get_topics().keys() if t != -1]
        active_topics = sorted(raw_cluster_keys)
        soft_membership_vectors, soft_membership_topic_ids = membership_vectors_by_topic(
            topic_model.hdbscan_model,
            topic_model.hdbscan_model.labels_,
            final_topics,
            active_topics,
        )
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
            soft_membership_vectors=soft_membership_vectors,
            soft_membership_topic_ids=soft_membership_topic_ids,
        )
