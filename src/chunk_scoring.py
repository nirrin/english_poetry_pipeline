"""Chunk-Level Thematic Scoring and Evidence Aggregation Engine (v0.5.0).

Splits poems into tokenizer-aware passages, scores individual chunks against
macro-pillar centroids, and aggregates chunk-level evidence to preserve localized
themes while preventing length-induced theme inflation.
"""

from __future__ import annotations
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass
class ChunkScoringResult:
    """Container for chunk-level evidence and aggregated poem-level affinities."""

    aggregated_scores: np.ndarray  # shape (N, K)
    chunk_evidence_df: pd.DataFrame
    poem_chunk_summaries: List[Dict[str, Any]]


class ChunkThematicScorer:
    """Calculates stanza- and chunk-level thematic affinities and aggregates evidence."""

    def __init__(
        self,
        embedder: SentenceTransformer,
        chunk_max_words: int = 150,
        chunk_overlap: int = 25,
        quantile_weight: float = 0.30,
        chunk_support_threshold: float = 0.50,
    ):
        self.embedder = embedder
        self.chunk_max_words = chunk_max_words
        self.chunk_overlap = chunk_overlap
        self.quantile_weight = quantile_weight
        self.chunk_support_threshold = chunk_support_threshold

    def split_into_chunks(self, text: str) -> List[str]:
        """Split poem text into stanza-aware chunks respecting word limits."""
        words = text.split()
        if len(words) <= self.chunk_max_words:
            return [text]

        stanzas = [s.strip() for s in text.split("\n\n") if s.strip()]
        chunks: List[str] = []
        current_chunk: List[str] = []
        current_len = 0

        for stanza in stanzas:
            s_words = stanza.split()
            if current_len + len(s_words) <= self.chunk_max_words:
                current_chunk.append(stanza)
                current_len += len(s_words)
            else:
                if current_chunk:
                    chunks.append("\n\n".join(current_chunk))
                if len(s_words) > self.chunk_max_words:
                    step = self.chunk_max_words - self.chunk_overlap
                    for i in range(0, len(s_words), step):
                        sub = " ".join(s_words[i : i + self.chunk_max_words])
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

    def score_chunks_and_aggregate(
        self,
        docs: List[str],
        poem_ids: List[str],
        poem_embeddings: np.ndarray,  # shape (N, D)
        macro_centroids: np.ndarray,  # shape (K, D)
        macro_titles: List[str],
        corpus_mu: Optional[np.ndarray] = None,
        out_parquet: Optional[Path | str] = None,
    ) -> ChunkScoringResult:
        """Score each chunk against macro centroids and aggregate into robust poem-level affinity."""
        N, D = poem_embeddings.shape
        K = macro_centroids.shape[0]

        if corpus_mu is None:
            corpus_mu = np.mean(poem_embeddings, axis=0, keepdims=True)

        # Baseline isotropic centering of whole poem embeddings and centroids
        p_embs_c = poem_embeddings - corpus_mu
        p_embs_c /= np.maximum(1e-9, np.linalg.norm(p_embs_c, axis=1, keepdims=True))

        c_mat_c = macro_centroids - corpus_mu
        c_mat_c /= np.maximum(1e-9, np.linalg.norm(c_mat_c, axis=1, keepdims=True))

        # Base poem-level cosine similarities in [0, 1]
        base_poem_sims = cosine_similarity(p_embs_c, c_mat_c)
        base_poem_scores = np.clip(0.20 + 1.25 * base_poem_sims, 0.0, 1.0)

        # Chunk all documents
        all_chunks: List[str] = []
        chunk_to_poem_idx: List[int] = []
        chunk_indices_within_poem: List[int] = []
        doc_chunk_slices: List[Tuple[int, int]] = []

        for p_idx, doc in enumerate(docs):
            p_chunks = self.split_into_chunks(doc)
            start_idx = len(all_chunks)
            for c_in_p, chunk in enumerate(p_chunks):
                all_chunks.append(chunk)
                chunk_to_poem_idx.append(p_idx)
                chunk_indices_within_poem.append(c_in_p)
            end_idx = len(all_chunks)
            doc_chunk_slices.append((start_idx, end_idx))

        # Encode chunks
        chunk_embs = self.embedder.encode(
            all_chunks,
            batch_size=64,
            show_progress_bar=False,
            normalize_embeddings=True,
        )
        chunk_embs = np.asarray(chunk_embs, dtype=np.float32)

        # Centering chunk embeddings
        chunk_embs_c = chunk_embs - corpus_mu
        chunk_embs_c /= np.maximum(1e-9, np.linalg.norm(chunk_embs_c, axis=1, keepdims=True))

        # Chunk-level cosine similarity to macro pillars
        chunk_sims = cosine_similarity(chunk_embs_c, c_mat_c)
        chunk_scores = np.clip(0.20 + 1.25 * chunk_sims, 0.0, 1.0)

        # Build chunk evidence rows
        chunk_records = []
        for c_idx in range(len(all_chunks)):
            p_idx = chunk_to_poem_idx[c_idx]
            c_pos = chunk_indices_within_poem[c_idx]
            total_c = doc_chunk_slices[p_idx][1] - doc_chunk_slices[p_idx][0]
            scores_k = chunk_scores[c_idx]

            top_k_idx = int(np.argmax(scores_k))
            supporting = [
                int(k) for k in range(K)
                if scores_k[k] >= self.chunk_support_threshold
            ]

            chunk_records.append({
                "canonical_poem_id": poem_ids[p_idx],
                "chunk_index": c_pos,
                "total_chunks": total_c,
                "chunk_word_count": len(all_chunks[c_idx].split()),
                "top_macro_id": top_k_idx,
                "top_macro_title": macro_titles[top_k_idx],
                "top_macro_score": round(float(scores_k[top_k_idx]), 4),
                "supporting_macro_ids_json": json.dumps(supporting),
                "chunk_text_preview": all_chunks[c_idx][:100].replace("\n", " "),
            })

        chunk_evidence_df = pd.DataFrame(chunk_records)

        # Aggregate evidence to poem level
        final_scores = np.zeros((N, K), dtype=np.float32)
        poem_summaries: List[Dict[str, Any]] = []

        for p_idx in range(N):
            s_start, s_end = doc_chunk_slices[p_idx]
            n_chunks = s_end - s_start

            if n_chunks == 1:
                # Single chunk: identical to base poem score
                final_scores[p_idx] = base_poem_scores[p_idx]
                poem_summaries.append({
                    "chunk_count": 1,
                    "chunk_support_summary": "single_chunk",
                })
            else:
                p_chunk_scores = chunk_scores[s_start:s_end]  # shape (C_i, K)
                # Mean chunk score
                mean_chunk = np.mean(p_chunk_scores, axis=0)
                # Upper 85th percentile quantile across chunks
                q85_chunk = np.quantile(p_chunk_scores, 0.85, axis=0)
                # Fraction of chunks supporting each theme
                support_frac = np.mean(p_chunk_scores >= self.chunk_support_threshold, axis=0)

                # Combine whole-poem embedding affinity with upper quantile:
                # S = (1 - w) * S_poem + w * q85
                blended = (1.0 - self.quantile_weight) * base_poem_scores[p_idx] + self.quantile_weight * q85_chunk
                final_scores[p_idx] = np.clip(blended, 0.0, 1.0)

                # Summary of which themes had localized support
                active_localized = [
                    macro_titles[k] for k in range(K)
                    if support_frac[k] >= 0.25
                ]
                poem_summaries.append({
                    "chunk_count": n_chunks,
                    "chunk_support_summary": f"chunks={n_chunks};localized={','.join(active_localized[:3])}",
                })

        if out_parquet:
            p = Path(out_parquet)
            p.parent.mkdir(parents=True, exist_ok=True)
            try:
                chunk_evidence_df.to_parquet(p, index=False)
            except Exception:
                # Fallback to csv if parquet engine issues
                chunk_evidence_df.to_csv(p.with_suffix(".csv"), index=False)
            # Also save csv companion for easy inspection
            chunk_evidence_df.to_csv(p.with_suffix(".csv"), index=False)

        return ChunkScoringResult(
            aggregated_scores=final_scores,
            chunk_evidence_df=chunk_evidence_df,
            poem_chunk_summaries=poem_summaries,
        )
