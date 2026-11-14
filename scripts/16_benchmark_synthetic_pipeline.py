#!/usr/bin/env python3
"""Phases 3 & 4: Multi-Label NLI Classification, Boundary-Proximity Gating, and Benchmark Metrics.

Evaluates the adversarial synthetic corpus using:
1. Multi-Label DeBERTa-v3 with independent Sigmoid scores.
2. Revised Boundary-Proximity Uncertainty Gate.
3. LLM Arbiter (Llama 3) for boundary and OOD cases.
4. Comprehensive empirical benchmarking (accuracy, recall, false alarm rate, F1).
"""

from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from typing import Any, Dict, List
import pandas as pd
from tqdm import tqdm

from poetry_pipeline.gating import RevisedUncertaintyGate
from poetry_pipeline.nli import MultiLabelNLIClassifier
from poetry_pipeline.arbiter import LLMArbiter
from poetry_pipeline.synthetic import DEFAULT_TAXONOMY
from poetry_pipeline.topics import get_discovered_topic_titles
from poetry_pipeline.metrics import evaluate_pipeline_metrics, print_metrics_summary


def evaluate_synthetic_corpus(
    corpus: List[Dict[str, Any]],
    classifier: MultiLabelNLIClassifier,
    gate: RevisedUncertaintyGate,
    arbiter: LLMArbiter,
    taxonomy: List[str],
    invoke_arbiter: bool = True,
) -> List[Dict[str, Any]]:
    """Process corpus through NLI, gating, and LLM arbiter."""
    results = []

    print(f"Evaluating {len(corpus)} poems through Multi-Label NLI and Boundary Gate...")
    for poem in tqdm(corpus, desc="NLI + Gate"):
        text = poem["text"]
        gt_primary = poem["primary_ground_truth"]
        gt_secondary = poem.get("secondary_ground_truth")
        is_ambiguous = poem.get("is_ambiguous_edge_case", False)

        # 1. Independent Multi-Label Sigmoid Scoring
        nli_out = classifier.predict_one(text, candidate_labels=taxonomy)

        # 2. Revised Boundary-Proximity Gating
        decision = gate.evaluate(nli_out)

        # 3. LLM Arbiter Adjudication (if routed)
        final_primary = decision["predicted_primary"]
        final_secondary = decision["predicted_secondary"]
        arbiter_notes = ""

        if decision["needs_llm"] and invoke_arbiter:
            adjudication = arbiter.adjudicate(
                poem_text=text,
                candidate_labels=taxonomy,
                nli_context=decision,
            )
            final_primary = adjudication["primary_theme"]
            final_secondary = adjudication.get("secondary_theme")
            arbiter_notes = adjudication.get("rationale", "")

        results.append({
            "id": poem["id"],
            "ground_truth_primary": gt_primary,
            "ground_truth_secondary": gt_secondary,
            "predicted_primary": decision["predicted_primary"],
            "predicted_secondary": decision["predicted_secondary"],
            "final_predicted_primary": final_primary,
            "final_predicted_secondary": final_secondary,
            "is_ambiguous_edge_case": is_ambiguous,
            "routed_to_llm": decision["needs_llm"],
            "gate_reason": decision["reason"],
            "gate_triggered": decision["gate_triggered"],
            "boundary_hit_score": decision.get("boundary_hit_score"),
            "present_themes": decision["present_themes"],
            "top_nli_scores": decision["top_scores"],
            "arbiter_notes": arbiter_notes,
        })

    return results


def main():
    parser = argparse.ArgumentParser(description="Run NLI and Gating benchmark on synthetic corpus.")
    parser.add_argument("--corpus", type=str, default="data/synthetic/synthetic_ground_truth.json", help="Path to synthetic corpus JSON.")
    parser.add_argument("--topics-file", type=str, default="data/topics/discovered_60_topics.csv", help="Optional CSV file of discovered topics.")
    parser.add_argument("--decision-threshold", type=float, default=0.60, help="Confidence threshold.")
    parser.add_argument("--boundary-margin", type=float, default=0.10, help="Boundary proximity margin.")
    parser.add_argument("--skip-arbiter", action="store_true", help="Skip LLM arbiter call on routed cases.")
    parser.add_argument("--arbiter-model", type=str, default="llama3", help="LLM arbiter model.")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    corpus_path = root / args.corpus
    if not corpus_path.exists():
        fallback_root = root / "synthetic_ground_truth.json"
        if fallback_root.exists():
            corpus_path = fallback_root
        else:
            raise FileNotFoundError(f"Synthetic corpus not found at {corpus_path}. Run scripts/15_generate_adversarial_synthetic.py first.")

    with open(corpus_path) as f:
        corpus = json.load(f)

    # Determine taxonomy
    topics_path = root / args.topics_file if args.topics_file else None
    if topics_path and topics_path.exists():
        taxonomy = get_discovered_topic_titles(topics_path)
        print(f"Loaded {len(taxonomy)} discovered topics from {topics_path}")
    else:
        taxonomy = DEFAULT_TAXONOMY
        print(f"Using default {len(taxonomy)} taxonomy topics.")

    # Initialize components
    classifier = MultiLabelNLIClassifier()
    gate = RevisedUncertaintyGate(
        decision_threshold=args.decision_threshold,
        boundary_margin=args.boundary_margin,
    )
    arbiter = LLMArbiter(model=args.arbiter_model)

    results = evaluate_synthetic_corpus(
        corpus=corpus,
        classifier=classifier,
        gate=gate,
        arbiter=arbiter,
        taxonomy=taxonomy,
        invoke_arbiter=not args.skip_arbiter,
    )

    # Compute metrics
    metrics = evaluate_pipeline_metrics(results)
    summary_text = print_metrics_summary(metrics)

    # Save results JSON
    results_out = root / "data/synthetic/benchmark_results.json"
    results_out.parent.mkdir(parents=True, exist_ok=True)
    with open(results_out, "w") as f:
        json.dump({"metrics": metrics, "detailed_results": results}, f, indent=2)
    print(f"\nSaved detailed benchmark JSON to {results_out}")

    # Generate Markdown Report
    report_out = root / "reports/synthetic_validation_report.md"
    nli = metrics["nli_baseline"]
    gt = metrics["gating_performance"]
    hyb = metrics.get("hybrid_pipeline")

    report_lines = [
        "# Adversarial Synthetic Validation & Gating Benchmark Report",
        "",
        f"**Evaluation Date:** 2026-11-14",
        f"**Evaluated Corpus:** `{corpus_path.name}` ({len(corpus)} poems)",
        f"**Decision Threshold:** `{args.decision_threshold:.2f}` | **Boundary Margin:** `±{args.boundary_margin:.2f}`",
        f"**NLI Classifier:** `DeBERTa-v3-base` (Multi-Label Sigmoid)",
        f"**LLM Arbiter:** `{args.arbiter_model}`",
        "",
        "## 1. Executive Summary & Gating Effectiveness",
        "",
        "| Metric | Result | Target Benchmark / Interpretation |",
        "|---|---|---|",
        f"| **Ambiguous Recall** | **{gt['ambiguous_recall_pct']:.1f}%** ({gt['caught_by_gate']}/{gt['ambiguous_total']}) | Target $\\ge 80\\%$: Caught figurative/blended ambiguities |",
        f"| **Clear Case False Alarm Rate** | **{gt['false_alarm_rate_pct']:.1f}%** ({gt['false_alarms']}/{gt['straightforward_total']}) | Target $\\le 25\\%$: Clear cases handled fast without LLM |",
        f"| **Total Routed to Arbiter** | **{gt['overall_routing_rate_pct']:.1f}%** ({gt['total_routed']}/{metrics['sample_size']}) | Efficiency saving vs. pure LLM pipeline |",
        f"| **NLI Top-1 Accuracy** | **{nli['accuracy'] * 100:.1f}%** | Baseline zero-shot performance |",
        f"| **NLI Top-2 Accuracy** | **{nli['top2_accuracy'] * 100:.1f}%** | Primary ground-truth captured in top 2 |",
    ]
    if hyb:
        report_lines.extend([
            f"| **Cascaded Hybrid Accuracy** | **{hyb['accuracy'] * 100:.1f}%** | Net improvement over standalone NLI: **{hyb['delta_accuracy'] * 100:+.1f}%** |",
            f"| **Hybrid Macro F1** | **{hyb['macro_f1']:.4f}** | Robustness across all 6 taxonomy classes |",
        ])

    report_lines.extend([
        "",
        "## 2. Standalone NLI Baseline Class Breakdown",
        "",
        "| Theme Label | Precision | Recall | F1-Score | Support |",
        "|---|---|---|---|---|",
    ])
    for cls_name, vals in nli["report"].items():
        if isinstance(vals, dict):
            report_lines.append(
                f"| `{cls_name}` | {vals.get('precision', 0):.2f} | {vals.get('recall', 0):.2f} | {vals.get('f1-score', 0):.2f} | {vals.get('support', 0)} |"
            )

    report_lines.extend([
        "",
        "## 3. Boundary-Proximity Gate Trigger Diagnostics",
        "",
        f"- **Gate 1 (Out-of-Distribution / Low Confidence):** {gt['gate1_ood_count']} triggers",
        f"- **Gate 2 (Boundary-Proximity Ambiguity):** {gt['gate2_boundary_count']} triggers",
        "",
        "### Sample Routed Ambiguous Cases Adjudicated by LLM Arbiter",
        "",
        "| ID | True Primary | True Secondary | NLI Top | Arbiter Final | Gating Reason | Arbiter Rationale |",
        "|---|---|---|---|---|---|---|",
    ])
    routed_samples = [r for r in results if r["routed_to_llm"]][:8]
    for s in routed_samples:
        report_lines.append(
            f"| `{s['id']}` | `{s['ground_truth_primary']}` | `{s['ground_truth_secondary']}` | `{s['predicted_primary']}` | **`{s['final_predicted_primary']}`** | {s['gate_reason']} | {s['arbiter_notes']} |"
        )

    with open(report_out, "w") as f:
        f.write("\n".join(report_lines) + "\n")
    print(f"Saved benchmark report to {report_out}")


if __name__ == "__main__":
    main()
