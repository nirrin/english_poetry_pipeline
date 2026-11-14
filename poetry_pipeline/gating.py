"""Boundary-Proximity Uncertainty Gate for NLI Classification.

Implements the revised gating engine from the blueprint:
- Evaluates independent sigmoid multi-label scores.
- Gate 1: Out-of-Distribution (OOD) - Triggered when no themes clear the decision threshold.
- Gate 2: Boundary Proximity - Triggered when any top-k score lies within [threshold - margin, threshold + margin].
- Avoids penalizing polythematic poems (e.g. both love and mortality scoring high).
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional


class RevisedUncertaintyGate:
    """Evaluates NLI classification results to decide whether LLM arbitration is required."""

    def __init__(
        self,
        decision_threshold: float = 0.60,
        boundary_margin: float = 0.10,
        top_k_check: int = 3,
    ):
        """
        Args:
            decision_threshold: Cutoff score to consider a theme confidently present.
            boundary_margin: Distance around threshold considered ambiguous.
            top_k_check: How many of the top scores to inspect for boundary proximity.
        """
        self.threshold = float(decision_threshold)
        self.margin = float(boundary_margin)
        self.top_k_check = int(top_k_check)

    def evaluate(self, nli_result: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate an NLI result against Gate 1 (OOD) and Gate 2 (Boundary-Proximity).

        Args:
            nli_result: Dictionary with 'labels' and 'scores' from zero-shot pipeline.

        Returns:
            Dictionary containing:
                - needs_llm: bool
                - reason: str explanation if routed
                - gate_triggered: 'none' | 'gate1_ood' | 'gate2_boundary'
                - predicted_primary: str (top label)
                - predicted_secondary: Optional[str] (runner-up label)
                - present_themes: List[str] with scores >= threshold
                - top_scores: List[float]
        """
        scores: List[float] = [float(s) for s in nli_result["scores"]]
        labels: List[str] = list(nli_result["labels"])

        if not scores:
            return {
                "needs_llm": True,
                "reason": "Empty NLI result",
                "gate_triggered": "gate1_ood",
                "predicted_primary": None,
                "predicted_secondary": None,
                "present_themes": [],
                "top_scores": [],
            }

        present_themes = [labels[i] for i, s in enumerate(scores) if s >= self.threshold]

        needs_llm = False
        reason = ""
        gate_triggered = "none"
        boundary_hit_score = None

        # Gate 1: No themes detected (Unknown/OOD)
        if len(present_themes) == 0:
            needs_llm = True
            reason = "No confident themes detected"
            gate_triggered = "gate1_ood"

        # Gate 2: Boundary Proximity on top-k scores (Refines or sets boundary reason)
        scores_to_check = scores[: self.top_k_check]
        for idx, score in enumerate(scores_to_check):
            if abs(score - self.threshold) <= self.margin:
                needs_llm = True
                reason = "Scores fall within ambiguous boundary margin"
                gate_triggered = "gate2_boundary"
                boundary_hit_score = score
                break

        return {
            "needs_llm": needs_llm,
            "reason": reason,
            "gate_triggered": gate_triggered,
            "boundary_hit_score": boundary_hit_score,
            "predicted_primary": labels[0] if labels else None,
            "predicted_secondary": labels[1] if len(labels) > 1 else None,
            "present_themes": present_themes,
            "top_scores": scores[: self.top_k_check],
        }
