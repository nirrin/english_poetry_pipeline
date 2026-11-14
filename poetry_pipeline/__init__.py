"""Hybrid NLI-LLM Poetry Topic Extraction Pipeline.

Implements the architecture review and implementation blueprint:
1. Multi-Label NLI classification with independent Sigmoid probabilities.
2. Boundary-Proximity Uncertainty Gating.
3. LLM Arbiter for boundary and OOD adjudication.
4. Adversarial Synthetic Unit Testing for figurative displacement.
5. Grounded taxonomy distillation with representative documents.
"""

from .gating import RevisedUncertaintyGate
from .nli import MultiLabelNLIClassifier
from .arbiter import LLMArbiter
from .metrics import evaluate_pipeline_metrics, print_metrics_summary
from .topics import load_discovered_topics, get_discovered_topic_titles

__all__ = [
    "RevisedUncertaintyGate",
    "MultiLabelNLIClassifier",
    "LLMArbiter",
    "evaluate_pipeline_metrics",
    "print_metrics_summary",
    "load_discovered_topics",
    "get_discovered_topic_titles",
]
