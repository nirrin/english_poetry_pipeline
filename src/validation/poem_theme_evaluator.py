"""Phase 4: Blind Chunk-Level Evaluation & Poem Aggregation (poem_theme_evaluator.py).

Implements:
1. Two-stage stratified probability sampling (poem first, chunk second).
2. Grammar-constrained 3-run chunk evaluations with normalized quote verification.
3. Decoupled thematic extent (token-weighted) vs. second-stage centrality synthesis.
4. Auditable final poem judgments: supported, partial, not_supported, insufficient_context.
"""

from __future__ import annotations

import json
import logging
from collections import Counter
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import ollama
import pandas as pd
from pydantic import BaseModel, Field

from src.validation.compositional_cooccurrence import ThematicProposition
from src.validation.quote_verifier import QuoteVerifier, VerifiedQuote
from src.validation.text_registry import DualOffsetRegistry

logger = logging.getLogger(__name__)


class ChunkEvaluationVerdict(str, Enum):
    supported = "supported"
    partial = "partial"
    not_supported = "not_supported"


class ThematicCentrality(str, Enum):
    central = "central"
    substantial = "substantial"
    incidental = "incidental"
    absent = "absent"
    unresolved = "unresolved"


class ChunkThemeEvaluation(BaseModel):
    """Grammar-constrained structured evaluation of a single strophic chunk."""
    verdict: ChunkEvaluationVerdict = Field(
        description="Whether the chunk supports the thematic proposition: supported, partial, or not_supported."
    )
    confidence: float = Field(
        ge=0.0, le=1.0,
        description="Confidence score in the evaluation verdict."
    )
    literary_rationale: str = Field(
        description="Detailed text-grounded literary explanation referencing specific imagery and diction."
    )
    verbatim_quotes: List[str] = Field(
        default_factory=list,
        description="Exact verbatim substrings from the chunk text proving the verdict."
    )


class SecondStageCentralityOutput(BaseModel):
    """Grammar-constrained structured evaluation of whole-poem thematic centrality."""
    thematic_centrality: ThematicCentrality = Field(
        description="Thematic centrality across the whole poem: central, substantial, incidental, absent, or unresolved."
    )
    structural_rationale: str = Field(
        description="Literary rationale evaluating the placement, architectural prominence, and thematic development."
    )
    confidence: float = Field(
        ge=0.0, le=1.0,
        description="Confidence in structural centrality judgment."
    )


@dataclass
class AggregatedChunkResult:
    """Consensus verdict across 3 independent runs on a chunk."""
    chunk_id: str
    consensus_verdict: ChunkEvaluationVerdict
    inter_run_agreement: float  # Fraction of runs agreeing with consensus
    verified_quotes: List[VerifiedQuote]
    rationales: List[str]
    conditional_inclusion_prob: float


@dataclass
class PoemThemeEvaluation:
    """Canonical poem-level evaluation record distinguishing extent and centrality."""
    poem_id: str
    theme_id: str
    author: str
    author_id: str
    decade_idx: int
    decade_label: str
    publication_year: int
    thematic_extent: float
    extent_uncertainty: float
    thematic_centrality: ThematicCentrality
    final_decision: str  # 'supported', 'partial', 'not_supported', 'insufficient_context'
    sampled_chunk_coverage: float
    evaluated_chunk_ids: List[str]
    supported_chunk_ids: List[str]
    verified_quotes: List[Dict[str, Any]]
    poem_inclusion_prob: float
    contextual_evidence: Dict[str, Any] = field(default_factory=dict)


def sample_two_stage_corpus(
    registry_df: pd.DataFrame,
    target_poems: int = 300,
    min_per_author_decade: int = 1,
    seed: int = 42,
    evaluate_all_chunks_if_below: int = 8,
    max_chunks_per_poem: int = 12,
) -> Tuple[pd.DataFrame, Dict[str, List[str]]]:
    """Draw two-stage stratified probability sample of poems and chunks.

    Stage 1: Sample poems stratified by (decade_idx, author_id) with author floor.
    Stage 2: For sampled poems, evaluate all chunks if < 8 chunks; sample up to 12 if >= 8.
    """
    rng = np.random.default_rng(seed)

    # Unique poems
    poem_meta = (
        registry_df.groupby("poem_id")
        .first()
        .reset_index()[["poem_id", "author_id", "decade_idx", "decade_label", "poem_token_count", "poem_word_count"]]
    )
    strata = poem_meta.groupby(["decade_idx", "author_id"])

    sampled_poem_ids: List[str] = []
    poem_inclusion_probs: Dict[str, float] = {}

    # Calculate sampling quotas per stratum
    total_strata = len(strata)
    base_quota = max(1, target_poems // max(1, total_strata))

    for (dec_idx, auth_id), group in strata:
        n_stratum = len(group)
        quota = min(n_stratum, max(min_per_author_decade, base_quota))
        selected = rng.choice(group["poem_id"].values, size=quota, replace=False)
        sampled_poem_ids.extend(selected)

        # Inclusion probability for poems in this stratum
        prob = float(quota / n_stratum)
        for p in selected:
            poem_inclusion_probs[p] = prob

    sampled_poems_df = poem_meta[poem_meta["poem_id"].isin(sampled_poem_ids)].copy()
    sampled_poems_df["inclusion_probability"] = sampled_poems_df["poem_id"].map(poem_inclusion_probs)

    # Stage 2: Within-poem chunk sampling
    chunks_by_poem = registry_df.groupby("poem_id")
    sampled_chunks_by_poem: Dict[str, List[str]] = {}
    chunk_cond_probs: Dict[str, float] = {}

    for p_id in sampled_poem_ids:
        c_rows = chunks_by_poem.get_group(p_id).sort_values("chunk_id")
        n_chunks = len(c_rows)

        if n_chunks < evaluate_all_chunks_if_below:
            chosen_c = c_rows["chunk_id"].tolist()
            cond_prob = 1.0
        else:
            k_chunk = min(max_chunks_per_poem, n_chunks)
            # Probability sample across the poem span
            chosen_indices = np.linspace(0, n_chunks - 1, num=k_chunk, dtype=int)
            chosen_c = c_rows.iloc[chosen_indices]["chunk_id"].tolist()
            cond_prob = float(k_chunk / n_chunks)

        sampled_chunks_by_poem[p_id] = chosen_c
        for c in chosen_c:
            chunk_cond_probs[c] = cond_prob

    logger.info(
        "Two-stage sampling complete: %d poems sampled across %d strata. Total evaluated chunks: %d.",
        len(sampled_poems_df),
        len(strata),
        sum(len(cs) for cs in sampled_chunks_by_poem.values()),
    )
    return sampled_poems_df, sampled_chunks_by_poem


class PoemThemeEvaluator:
    """Evaluates chunks and aggregates whole-poem thematic presence."""

    def __init__(
        self,
        model: str = "llama3:latest",
        temperature: float = 0.2,
        independent_runs: int = 3,
        min_chunk_coverage_for_centrality: float = 0.20,
        backend: str = "ollama_json_schema",
    ) -> None:
        self.model = model
        self.temperature = temperature
        self.independent_runs = independent_runs
        self.min_chunk_coverage = min_chunk_coverage_for_centrality
        self.backend = backend
        self.verifier = QuoteVerifier()

    def evaluate_chunk_run(
        self,
        chunk_record: Dict[str, Any],
        proposition: ThematicProposition,
        run_idx: int = 0,
    ) -> ChunkThemeEvaluation:
        """Execute a single grammar-constrained evaluation run on a chunk."""
        if self.backend == "mock":
            # Deterministic mock rule for testing
            text = chunk_record["cleaned_text"].lower()
            topic_terms = proposition.coda_evidence.get("terms", [])
            if not topic_terms:
                # Extract salient lexical tokens from inclusion criteria if terms are empty
                crit_text = " ".join(proposition.inclusion_criteria).lower()
                topic_terms = [w.strip(".,;:()") for w in crit_text.split() if len(w) > 4][:10]
            matches = [w for w in topic_terms[:8] if w.lower() in text]
            if len(matches) >= 2:
                v = ChunkEvaluationVerdict.supported
                conf = 0.90
            elif len(matches) == 1:
                v = ChunkEvaluationVerdict.partial
                conf = 0.70
            else:
                v = ChunkEvaluationVerdict.not_supported
                conf = 0.85

            quote = matches[0] if matches else text.split()[:5]
            return ChunkThemeEvaluation(
                verdict=v,
                confidence=conf,
                literary_rationale=f"Mock evaluation: detected {len(matches)} signature lemmata.",
                verbatim_quotes=[" ".join(quote) if isinstance(quote, list) else quote],
            )

        prompt = f"""You are an objective literary scholar analyzing a strophic excerpt from 19th-century English poetry.
Evaluate whether the following poetic chunk supports the given thematic proposition.

Thematic Proposition:
ID: {proposition.theme_id}
Label: {proposition.working_label}
Inclusion Criteria:
{chr(10).join(f'- {c}' for c in proposition.inclusion_criteria)}
Exclusion Criteria:
{chr(10).join(f'- {c}' for c in proposition.exclusion_criteria)}
Counter-Examples to avoid:
{chr(10).join(f'- {c}' for c in proposition.counter_examples)}

Poetic Chunk Text:
\"\"\"{chunk_record['cleaned_text']}\"\"\"

Instructions:
1. Verdict must be:
   - 'supported': Passage clearly embodies the inclusion criteria with tangible textual evidence.
   - 'partial': Passage exhibits incidental or ambiguous elements of the theme without full realization.
   - 'not_supported': Passage does not embody the theme or falls into the exclusion criteria.
2. Provide verbatim quotes extracted EXACTLY from the text to prove your judgment.
3. Provide a concise literary rationale.

Respond strictly in valid JSON matching the schema."""

        schema = ChunkThemeEvaluation.model_json_schema()
        res = ollama.chat(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            format=schema,
            options={"temperature": self.temperature},
        )
        return ChunkThemeEvaluation.model_validate_json(res["message"]["content"])

    def evaluate_chunk(
        self,
        chunk_record: Dict[str, Any],
        proposition: ThematicProposition,
        conditional_prob: float = 1.0,
    ) -> AggregatedChunkResult:
        """Run independent evaluations on a chunk and aggregate consensus."""
        evals: List[ChunkThemeEvaluation] = []
        for r_idx in range(self.independent_runs):
            ev = self.evaluate_chunk_run(chunk_record, proposition, run_idx=r_idx)
            evals.append(ev)

        verdicts = [ev.verdict for ev in evals]
        counts = Counter(verdicts)
        consensus_verdict, top_count = counts.most_common(1)[0]
        agreement = top_count / float(self.independent_runs)

        # Collect and verify extracted quotes
        verified_quotes: List[VerifiedQuote] = []
        all_rationales = [ev.literary_rationale for ev in evals]

        for ev in evals:
            for q in ev.verbatim_quotes:
                vq = self.verifier.verify_quote(
                    quote=q,
                    cleaned_text=chunk_record["cleaned_text"],
                    raw_text=chunk_record["raw_text"],
                    raw_stanza_ref=chunk_record.get("raw_stanza_ref"),
                )
                verified_quotes.append(vq)

        return AggregatedChunkResult(
            chunk_id=chunk_record["chunk_id"],
            consensus_verdict=consensus_verdict,
            inter_run_agreement=agreement,
            verified_quotes=verified_quotes,
            rationales=all_rationales,
            conditional_inclusion_prob=conditional_prob,
        )

    def evaluate_centrality_synthesis(
        self,
        poem_meta: Dict[str, Any],
        chunk_results: List[AggregatedChunkResult],
        coverage: float,
        proposition: ThematicProposition,
    ) -> SecondStageCentralityOutput:
        """Second-stage LLM synthesis assessing thematic centrality across the whole poem."""
        if coverage < self.min_chunk_coverage:
            # Check if any evaluated chunk is decisively supported
            decisive = any(cr.consensus_verdict == ChunkEvaluationVerdict.supported for cr in chunk_results)
            if not decisive:
                return SecondStageCentralityOutput(
                    thematic_centrality=ThematicCentrality.unresolved,
                    structural_rationale=f"Sampled chunk coverage ({coverage:.1%}) is below threshold ({self.min_chunk_coverage:.1%}) without decisive structural evidence.",
                    confidence=0.90,
                )

        if self.backend == "mock":
            supported_count = sum(1 for cr in chunk_results if cr.consensus_verdict == ChunkEvaluationVerdict.supported)
            if supported_count >= len(chunk_results) * 0.5:
                cent = ThematicCentrality.central
            elif supported_count > 0:
                cent = ThematicCentrality.substantial
            else:
                cent = ThematicCentrality.absent
            return SecondStageCentralityOutput(
                thematic_centrality=cent,
                structural_rationale="Mock second stage centrality evaluation.",
                confidence=0.85,
            )

        summaries = []
        for cr in chunk_results:
            quotes = [vq.extracted_quote for vq in cr.verified_quotes if vq.verified][:2]
            summaries.append(
                f"- Chunk {cr.chunk_id}: verdict={cr.consensus_verdict.value}, quotes={quotes}"
            )
        chunk_summary_str = "\n".join(summaries)

        prompt = f"""You are a senior literary scholar evaluating the whole-poem thematic centrality of a candidate theme.
Poem Title: {poem_meta.get('poem_title', 'Untitled')}
Author: {poem_meta.get('author', 'Unknown')}
Publication Year: {poem_meta.get('publication_year', 1800)}
Sampled Text Coverage: {coverage:.1%}

Candidate Theme:
{proposition.working_label}

Evaluated Strophic Chunk Evidence:
{chunk_summary_str}

Evaluate whether this theme is:
- 'central': The primary structural and thematic concern organizing the poem.
- 'substantial': A prominent, well-developed motif or secondary argument.
- 'incidental': A passing sensory description, decorative metaphor, or peripheral mention.
- 'absent': Not present in any meaningful literary capacity.
- 'unresolved': The sampled evidence is too ambiguous or sparse to resolve whole-poem structure.

Respond strictly in valid JSON matching the schema."""

        schema = SecondStageCentralityOutput.model_json_schema()
        res = ollama.chat(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            format=schema,
            options={"temperature": self.temperature},
        )
        return SecondStageCentralityOutput.model_validate_json(res["message"]["content"])

    def evaluate_poem(
        self,
        poem_id: str,
        registry: DualOffsetRegistry,
        proposition: ThematicProposition,
        sampled_chunk_ids: Optional[List[str]] = None,
        poem_inclusion_prob: float = 1.0,
    ) -> PoemThemeEvaluation:
        """Run end-to-end evaluation and aggregation for a single poem."""
        poem_chunks = registry.get_poem_chunks(poem_id)
        if not poem_chunks:
            raise KeyError(f"No chunks found for poem {poem_id}")

        meta = poem_chunks[0]
        total_poem_tokens = meta["poem_token_count"]
        author = meta["author"]
        author_id = meta["author_id"]
        decade_idx = meta["decade_idx"]
        decade_label = meta["decade_label"]
        pub_year = meta["publication_year"]

        if sampled_chunk_ids is not None:
            active_chunks = [c for c in poem_chunks if c["chunk_id"] in sampled_chunk_ids]
        else:
            active_chunks = poem_chunks

        chunk_results: List[AggregatedChunkResult] = []
        for cr in active_chunks:
            cond_prob = len(active_chunks) / float(len(poem_chunks))
            res = self.evaluate_chunk(cr, proposition, conditional_prob=cond_prob)
            chunk_results.append(res)

        # Compute sampling coverage
        sampled_tokens = sum(c["token_count"] for c in active_chunks)
        coverage = sampled_tokens / max(1.0, float(total_poem_tokens))

        # 1. Thematic extent (token-count weighted)
        supported_chunk_ids = [
            cr.chunk_id for cr in chunk_results
            if cr.consensus_verdict == ChunkEvaluationVerdict.supported
        ]
        supported_token_sum = sum(
            c["token_count"] for c in active_chunks
            if c["chunk_id"] in supported_chunk_ids
        )

        if len(active_chunks) == len(poem_chunks):
            # Fully evaluated poem
            thematic_extent = supported_token_sum / max(1.0, float(total_poem_tokens))
            extent_uncertainty = 0.0
        else:
            # Sampling-weighted estimate
            thematic_extent = supported_token_sum / max(1.0, float(sampled_tokens))
            # Standard error of proportion
            p_hat = thematic_extent
            n_eval = len(active_chunks)
            extent_uncertainty = float(np.sqrt(p_hat * (1 - p_hat) / max(1, n_eval)))

        # 2. Second-stage centrality synthesis
        centrality_out = self.evaluate_centrality_synthesis(
            poem_meta=meta,
            chunk_results=chunk_results,
            coverage=coverage,
            proposition=proposition,
        )
        thematic_centrality = centrality_out.thematic_centrality

        # 3. Final poem-level decision rule incorporating centrality
        if thematic_centrality == ThematicCentrality.unresolved:
            final_decision = "insufficient_context"
        elif thematic_centrality in {ThematicCentrality.central, ThematicCentrality.substantial}:
            final_decision = "supported"
        elif thematic_centrality == ThematicCentrality.incidental or (thematic_extent >= 0.10 and thematic_centrality != ThematicCentrality.absent):
            final_decision = "partial"
        else:
            final_decision = "not_supported"

        # Serialize verified quotes
        v_quotes = []
        for cr in chunk_results:
            for vq in cr.verified_quotes:
                if vq.verified:
                    v_quotes.append({
                        "extracted_quote": vq.extracted_quote,
                        "raw_quote": vq.raw_quote,
                        "cleaned_span": vq.cleaned_span,
                        "raw_span": vq.raw_span,
                        "raw_stanza_ref": vq.raw_stanza_ref,
                        "method": vq.verification_method,
                    })

        return PoemThemeEvaluation(
            poem_id=poem_id,
            theme_id=proposition.theme_id,
            author=author,
            author_id=author_id,
            decade_idx=decade_idx,
            decade_label=decade_label,
            publication_year=pub_year,
            thematic_extent=round(float(thematic_extent), 4),
            extent_uncertainty=round(float(extent_uncertainty), 4),
            thematic_centrality=thematic_centrality,
            final_decision=final_decision,
            sampled_chunk_coverage=round(float(coverage), 4),
            evaluated_chunk_ids=[cr.chunk_id for cr in chunk_results],
            supported_chunk_ids=supported_chunk_ids,
            verified_quotes=v_quotes,
            poem_inclusion_prob=round(float(poem_inclusion_prob), 6),
            contextual_evidence={
                "structural_rationale": centrality_out.structural_rationale,
                "confidence": centrality_out.confidence,
            },
        )
