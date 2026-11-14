"""Unit tests for the Hybrid NLI-LLM Poetry Topic Extraction Pipeline."""

from __future__ import annotations
import pytest
from poetry_pipeline.gating import RevisedUncertaintyGate
from poetry_pipeline.metrics import evaluate_pipeline_metrics


def test_gate_clear_confident_case():
    gate = RevisedUncertaintyGate(decision_threshold=0.60, boundary_margin=0.10)
    # Clear high-confidence score, far from boundary [0.50, 0.70]
    nli_result = {
        "labels": ["mortality_decay", "love_romantic", "nature_sublime"],
        "scores": [0.89, 0.25, 0.12],
    }
    decision = gate.evaluate(nli_result)
    assert decision["needs_llm"] is False
    assert decision["gate_triggered"] == "none"
    assert decision["predicted_primary"] == "mortality_decay"
    assert decision["present_themes"] == ["mortality_decay"]


def test_gate_polythematic_case_no_false_alarm():
    """Confirms correction 1.1 & 1.2: A poem with multiple strong themes is NOT flagged as ambiguous."""
    gate = RevisedUncertaintyGate(decision_threshold=0.60, boundary_margin=0.10)
    # Both clear threshold (>= 0.60) and neither is within margin [0.50, 0.70]
    nli_result = {
        "labels": ["love_romantic", "mortality_decay", "youth_innocence"],
        "scores": [0.88, 0.82, 0.15],
    }
    decision = gate.evaluate(nli_result)
    assert decision["needs_llm"] is False
    assert decision["gate_triggered"] == "none"
    assert decision["present_themes"] == ["love_romantic", "mortality_decay"]


def test_gate_boundary_proximity():
    """Confirms Gate 2: Scores near threshold (e.g. 0.58 in [0.50, 0.70]) are routed."""
    gate = RevisedUncertaintyGate(decision_threshold=0.60, boundary_margin=0.10)
    nli_result = {
        "labels": ["nature_sublime", "mortality_decay", "social_alienation"],
        "scores": [0.58, 0.35, 0.10],
    }
    decision = gate.evaluate(nli_result)
    assert decision["needs_llm"] is True
    assert decision["gate_triggered"] == "gate2_boundary"
    assert "boundary" in decision["reason"].lower()


def test_gate_out_of_distribution():
    """Confirms Gate 1: No themes detect above threshold, all far below boundary."""
    gate = RevisedUncertaintyGate(decision_threshold=0.60, boundary_margin=0.10)
    nli_result = {
        "labels": ["social_alienation", "youth_innocence", "love_romantic"],
        "scores": [0.32, 0.20, 0.11],
    }
    decision = gate.evaluate(nli_result)
    assert decision["needs_llm"] is True
    assert decision["gate_triggered"] == "gate1_ood"
    assert "no confident" in decision["reason"].lower()


def test_metrics_evaluation():
    results = [
        # Clear case correctly classified, not routed
        {
            "ground_truth_primary": "mortality_decay",
            "ground_truth_secondary": "nature_sublime",
            "predicted_primary": "mortality_decay",
            "predicted_secondary": "nature_sublime",
            "is_ambiguous_edge_case": False,
            "routed_to_llm": False,
            "gate_triggered": "none",
        },
        # Ambiguous case, caught by gate
        {
            "ground_truth_primary": "love_romantic",
            "ground_truth_secondary": "devotion_religious",
            "predicted_primary": "love_romantic",
            "predicted_secondary": "devotion_religious",
            "is_ambiguous_edge_case": True,
            "routed_to_llm": True,
            "gate_triggered": "gate2_boundary",
        },
        # Clear case falsely routed
        {
            "ground_truth_primary": "youth_innocence",
            "ground_truth_secondary": "nature_sublime",
            "predicted_primary": "youth_innocence",
            "predicted_secondary": "nature_sublime",
            "is_ambiguous_edge_case": False,
            "routed_to_llm": True,
            "gate_triggered": "gate2_boundary",
        },
    ]

    metrics = evaluate_pipeline_metrics(results)
    assert metrics["sample_size"] == 3
    assert metrics["nli_baseline"]["accuracy"] == 1.0

    # Ambiguous recall: 1 ambiguous case total, 1 caught -> 100%
    assert metrics["gating_performance"]["ambiguous_recall_pct"] == 100.0
    # Clear cases: 2 total, 1 falsely routed -> 50%
    assert metrics["gating_performance"]["false_alarm_rate_pct"] == 50.0
