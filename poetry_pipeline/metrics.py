"""Phase 4: Empirical Evaluation Metrics for Hybrid Pipeline.

Implements rigorous benchmarking:
- Multi-label / multi-class classification accuracy (Precision, Recall, F1 via sklearn)
- Uncertainty Gating performance (Ambiguous Case Recall vs. Clear Case False Alarm Rate)
- Cascaded Hybrid accuracy (NLI + LLM Arbiter) vs. standalone NLI baseline
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional, Sequence
from sklearn.metrics import classification_report, accuracy_score, f1_score


def evaluate_pipeline_metrics(results: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Calculate comprehensive benchmark metrics across classification and gating.

    Args:
        results: List of dicts, each with:
            - ground_truth_primary: str
            - ground_truth_secondary: Optional[str]
            - predicted_primary: str (raw NLI top label)
            - predicted_secondary: Optional[str]
            - final_predicted_primary: Optional[str] (after optional LLM arbiter)
            - is_ambiguous_edge_case: bool
            - routed_to_llm: bool
            - gate_triggered: Optional[str]

    Returns:
        Structured dictionary of evaluation metrics.
    """
    total = len(results)
    if total == 0:
        return {"error": "Empty results"}

    y_true_primary = [r["ground_truth_primary"] for r in results]
    y_pred_nli = [r["predicted_primary"] for r in results]

    # Baseline NLI metrics
    nli_acc = accuracy_score(y_true_primary, y_pred_nli)
    nli_macro_f1 = f1_score(y_true_primary, y_pred_nli, average="macro", zero_division=0)
    nli_weighted_f1 = f1_score(y_true_primary, y_pred_nli, average="weighted", zero_division=0)
    nli_report = classification_report(y_true_primary, y_pred_nli, output_dict=True, zero_division=0)

    # Gating performance
    ambiguous_total = sum(1 for r in results if r.get("is_ambiguous_edge_case", False))
    caught_by_gate = sum(1 for r in results if r.get("is_ambiguous_edge_case", False) and r.get("routed_to_llm", False))
    ambiguous_recall_pct = (caught_by_gate / ambiguous_total * 100.0) if ambiguous_total > 0 else 0.0

    straightforward_total = total - ambiguous_total
    false_alarms = sum(1 for r in results if not r.get("is_ambiguous_edge_case", False) and r.get("routed_to_llm", False))
    false_alarm_rate_pct = (false_alarms / straightforward_total * 100.0) if straightforward_total > 0 else 0.0

    total_routed = sum(1 for r in results if r.get("routed_to_llm", False))
    overall_routing_rate_pct = (total_routed / total * 100.0) if total > 0 else 0.0

    # Gate breakdown
    gate1_count = sum(1 for r in results if r.get("gate_triggered") == "gate1_ood")
    gate2_count = sum(1 for r in results if r.get("gate_triggered") == "gate2_boundary")

    # Top-2 recall (did either predicted primary or secondary match primary ground truth?)
    top2_matches = 0
    for r in results:
        preds = {r.get("predicted_primary"), r.get("predicted_secondary")}
        preds.discard(None)
        if r["ground_truth_primary"] in preds:
            top2_matches += 1
    top2_accuracy = top2_matches / total

    # Hybrid post-arbitration metrics (if final predictions available)
    hybrid_metrics = None
    has_final = any("final_predicted_primary" in r for r in results)
    if has_final:
        y_final = [r.get("final_predicted_primary", r["predicted_primary"]) for r in results]
        hybrid_acc = accuracy_score(y_true_primary, y_final)
        hybrid_macro_f1 = f1_score(y_true_primary, y_final, average="macro", zero_division=0)
        hybrid_weighted_f1 = f1_score(y_true_primary, y_final, average="weighted", zero_division=0)
        hybrid_report = classification_report(y_true_primary, y_final, output_dict=True, zero_division=0)
        hybrid_metrics = {
            "accuracy": hybrid_acc,
            "macro_f1": hybrid_macro_f1,
            "weighted_f1": hybrid_weighted_f1,
            "delta_accuracy": hybrid_acc - nli_acc,
            "report": hybrid_report,
        }

    return {
        "sample_size": total,
        "nli_baseline": {
            "accuracy": nli_acc,
            "macro_f1": nli_macro_f1,
            "weighted_f1": nli_weighted_f1,
            "top2_accuracy": top2_accuracy,
            "report": nli_report,
        },
        "gating_performance": {
            "ambiguous_total": ambiguous_total,
            "caught_by_gate": caught_by_gate,
            "ambiguous_recall_pct": ambiguous_recall_pct,
            "straightforward_total": straightforward_total,
            "false_alarms": false_alarms,
            "false_alarm_rate_pct": false_alarm_rate_pct,
            "total_routed": total_routed,
            "overall_routing_rate_pct": overall_routing_rate_pct,
            "gate1_ood_count": gate1_count,
            "gate2_boundary_count": gate2_count,
        },
        "hybrid_pipeline": hybrid_metrics,
    }


def print_metrics_summary(metrics: Dict[str, Any]) -> str:
    """Format metrics into a human-readable summary string matching the blueprint."""
    nli = metrics["nli_baseline"]
    gate = metrics["gating_performance"]
    hyb = metrics.get("hybrid_pipeline")

    lines = [
        "===========================================================",
        "        HYBRID POETRY TOPIC PIPELINE BENCHMARK",
        "===========================================================",
        f"Total Evaluation Poems: {metrics['sample_size']}",
        "",
        "=== 1. Standalone NLI Baseline Classification ===",
        f"Top-1 Accuracy:        {nli['accuracy'] * 100:.2f}%",
        f"Top-2 Accuracy:        {nli['top2_accuracy'] * 100:.2f}%",
        f"Macro F1 Score:        {nli['macro_f1']:.4f}",
        f"Weighted F1 Score:     {nli['weighted_f1']:.4f}",
        "",
        "=== 2. Boundary-Proximity Uncertainty Gating ===",
        f"Ambiguous Cases Routed to LLM (Recall):   {gate['ambiguous_recall_pct']:.1f}% ({gate['caught_by_gate']}/{gate['ambiguous_total']})",
        f"Clear Cases Wrongly Routed (False Alarm): {gate['false_alarm_rate_pct']:.1f}% ({gate['false_alarms']}/{gate['straightforward_total']})",
        f"Total Poems Routed to Arbiter:            {gate['overall_routing_rate_pct']:.1f}% ({gate['total_routed']}/{metrics['sample_size']})",
        f"  - Gate 1 (Out-of-Distribution / Low Conf): {gate['gate1_ood_count']}",
        f"  - Gate 2 (Boundary-Proximity Ambiguity):   {gate['gate2_boundary_count']}",
    ]

    if hyb:
        lines.extend([
            "",
            "=== 3. Cascaded Hybrid (NLI + LLM Arbiter) ===",
            f"Final Pipeline Accuracy: {hyb['accuracy'] * 100:.2f}% (Delta: {hyb['delta_accuracy'] * 100:+.2f}%)",
            f"Final Macro F1 Score:    {hyb['macro_f1']:.4f}",
            f"Final Weighted F1 Score: {hyb['weighted_f1']:.4f}",
        ])
    lines.append("===========================================================")
    output = "\n".join(lines)
    print(output)
    return output
