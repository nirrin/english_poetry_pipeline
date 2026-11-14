#!/usr/bin/env python3
"""Phase 1: Grounded Taxonomy Discovery via LLM Distillation.

Extracts representative poems and top c-TF-IDF keywords from BERTopic clusters,
querying a literary scholar LLM to distill grounded thematic labels while rejecting
clusters that reflect only dialect, form, or OCR artifacts.
"""

from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
from bertopic import BERTopic

from poetry_pipeline.distillation import distill_cluster


def main():
    parser = argparse.ArgumentParser(description="Distill grounded taxonomy from BERTopic clusters.")
    parser.add_argument("--model", type=str, default="llama3", help="Ollama LLM model name.")
    parser.add_argument("--max-topics", type=int, default=15, help="Number of top topics to distill.")
    parser.add_argument("--docs-per-topic", type=int, default=3, help="Representative poems per topic.")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    bertopic_path = root / "data/topics/bertopic_model"
    sample_path = root / "data/sample/sample_5000.csv"
    assigned_path = root / "data/topics/assigned_topics.csv"
    out_json = root / "manifests/grounded_taxonomy_distilled.json"
    out_report = root / "reports/grounded_taxonomy_distillation_report.md"

    print("Loading BERTopic model and poem sample...")
    topic_model = BERTopic.load(str(bertopic_path))
    sample = pd.read_csv(sample_path)
    assigned = pd.read_csv(assigned_path)

    merged = pd.merge(
        assigned,
        sample[["canonical_poem_id", "poem_title", "poet", "poem_text", "decade"]],
        on="canonical_poem_id",
    )

    info = topic_model.get_topic_info()
    valid_topics = [t for t in info["Topic"].tolist() if t != -1][: args.max_topics]

    results = []
    print(f"Distilling {len(valid_topics)} clusters using {args.model}...")

    for tid in valid_topics:
        # Keywords
        topic_words = topic_model.get_topic(tid)
        keywords = [w for w, _ in topic_words[:12]] if topic_words else []

        # Representative poems
        subset = merged[merged["assigned_topic"] == tid]
        repr_docs = subset["poem_text"].head(args.docs_per_topic).tolist()

        print(f"\nProcessing Topic {tid} (N={len(subset)} poems, keywords: {keywords[:5]})...")
        distilled = distill_cluster(tid, keywords, repr_docs, model=args.model)
        distilled["poem_count"] = len(subset)
        distilled["keywords"] = keywords
        results.append(distilled)
        print(f"  -> Status: {distilled.get('status')} | Canonical: {distilled.get('canonical_label')}")

    out_json.parent.mkdir(parents=True, exist_ok=True)
    with open(out_json, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved distilled taxonomy to {out_json}")

    # Generate Markdown report
    lines = [
        "# Grounded Taxonomy Distillation Report (Phase 1)",
        f"**Model:** {args.model} | **Total Clusters Evaluated:** {len(results)}",
        "",
        "| Topic ID | Status | Canonical Label | Candidate Subthemes | Description |",
        "|---|---|---|---|---|",
    ]
    for r in results:
        status = r.get("status", "UNKNOWN")
        label = r.get("canonical_label") or "N/A"
        cands = ", ".join(r.get("candidate_labels", []))
        desc = r.get("theme_description", "").replace("\n", " ")
        lines.append(f"| {r['topic_id']} | `{status}` | **{label}** | {cands} | {desc} |")

    with open(out_report, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Saved distillation report to {out_report}")


if __name__ == "__main__":
    main()
