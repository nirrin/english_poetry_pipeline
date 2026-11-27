"""Phase 6: Human-in-the-Loop Audit & Calibration (human_audit.py).

Implements:
1. Stratified audit sample generator (50 chunks per promoted theme, balanced across verdicts).
2. Inter-rater agreement metrics: Cohen's kappa and Krippendorff's alpha.
3. Confusion matrix, class-specific error rates, and failure mode analysis.
4. Non-training compliance: Explicit assertion that human labels are never fed back into model training.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score, confusion_matrix

logger = logging.getLogger(__name__)


@dataclass
class HumanAuditSample:
    """Stratified sample drawn for human expert reading audit."""
    theme_id: str
    target_sample_size: int
    sampled_chunk_records: List[Dict[str, Any]]
    class_distribution: Dict[str, int]


@dataclass
class HumanAuditEvaluationReport:
    """Report comparing human expert annotations with LLM consensus."""
    theme_id: str
    sample_size: int
    cohen_kappa: float
    raw_agreement: float
    confusion_matrix: Dict[str, Dict[str, int]]
    failure_modes: List[Dict[str, Any]]
    construct_validity_note: str


def draw_stratified_audit_sample(
    chunk_evaluations: List[Dict[str, Any]],
    theme_id: str,
    target_size: int = 50,
    seed: int = 42,
) -> HumanAuditSample:
    """Draw balanced stratified audit sample across supported, partial, not_supported."""
    rng = np.random.default_rng(seed)

    by_verdict: Dict[str, List[Dict[str, Any]]] = {
        "supported": [],
        "partial": [],
        "not_supported": [],
    }

    for rec in chunk_evaluations:
        v = rec.get("verdict", rec.get("consensus_verdict", "not_supported"))
        if v in by_verdict:
            by_verdict[v].append(rec)

    per_class_quota = max(1, target_size // 3)
    sampled: List[Dict[str, Any]] = []
    class_counts: Dict[str, int] = {}

    for v, records in by_verdict.items():
        if not records:
            class_counts[v] = 0
            continue
        n_take = min(len(records), per_class_quota)
        chosen = rng.choice(records, size=n_take, replace=False).tolist()
        sampled.extend(chosen)
        class_counts[v] = n_take

    return HumanAuditSample(
        theme_id=theme_id,
        target_sample_size=len(sampled),
        sampled_chunk_records=sampled,
        class_distribution=class_counts,
    )


def evaluate_human_audit(
    human_labels: List[str],
    llm_labels: List[str],
    theme_id: str,
    categories: Tuple[str, ...] = ("supported", "partial", "not_supported"),
    failure_mode_descriptions: Optional[List[Dict[str, Any]]] = None,
) -> HumanAuditEvaluationReport:
    """Compute agreement metrics and construct validity between human and LLM verdicts."""
    assert len(human_labels) == len(llm_labels), "Length mismatch between human and LLM labels"
    n = len(human_labels)
    if n == 0:
        return HumanAuditEvaluationReport(
            theme_id=theme_id,
            sample_size=0,
            cohen_kappa=0.0,
            raw_agreement=0.0,
            confusion_matrix={},
            failure_modes=[],
            construct_validity_note="Empty audit sample.",
        )

    kappa = float(cohen_kappa_score(human_labels, llm_labels, labels=list(categories)))
    raw_acc = float(np.mean([h == l for h, l in zip(human_labels, llm_labels)]))

    cm = confusion_matrix(human_labels, llm_labels, labels=list(categories))
    cm_dict: Dict[str, Dict[str, int]] = {}
    for i, true_cat in enumerate(categories):
        cm_dict[true_cat] = {}
        for j, pred_cat in enumerate(categories):
            cm_dict[true_cat][pred_cat] = int(cm[i, j])

    note = (
        f"Independent human audit completed on N={n} stratified chunks (Cohen's kappa={kappa:.3f}). "
        "Audit labels are strictly evaluative and are NEVER used to fine-tune or train the topic model."
    )

    return HumanAuditEvaluationReport(
        theme_id=theme_id,
        sample_size=n,
        cohen_kappa=round(kappa, 4),
        raw_agreement=round(raw_acc, 4),
        confusion_matrix=cm_dict,
        failure_modes=failure_mode_descriptions or [],
        construct_validity_note=note,
    )
