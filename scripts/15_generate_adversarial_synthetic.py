#!/usr/bin/env python3
"""Phase 2: Adversarial Synthetic Unit Testing Corpus Generator.

Generates pastiche historical poems (1800–1920) constrained to the taxonomy,
strictly forbidding literal taxonomy keywords, with figurative displacement (metaphor,
allegory), along with ambiguous edge cases.
"""

from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from poetry_pipeline.synthetic import (
    DEFAULT_TAXONOMY,
    AdversarialSyntheticGenerator,
)
from poetry_pipeline.topics import get_discovered_topic_titles


def main():
    parser = argparse.ArgumentParser(description="Generate adversarial synthetic poems.")
    parser.add_argument("--total", type=int, default=50, help="Total number of poems to generate.")
    parser.add_argument("--topics-file", type=str, default="data/topics/discovered_60_topics.csv", help="Path to discovered topics from 11_discover_granular_topics.py.")
    parser.add_argument("--ambiguous-ratio", type=float, default=0.20, help="Fraction of ambiguous edge cases.")
    parser.add_argument("--chunk-size", type=int, default=2, help="Number of poems per LLM prompt chunk.")
    parser.add_argument("--model", type=str, default="llama3", help="Ollama LLM model name.")
    parser.add_argument("--provider", type=str, default="ollama", help="LLM provider (ollama or openai).")
    parser.add_argument("--out", type=str, default="data/synthetic/synthetic_ground_truth.json", help="Output file path.")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    out_path = root / args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)

    topics_file = root / args.topics_file
    if topics_file.exists():
        taxonomy = get_discovered_topic_titles(topics_file)
        print(f"Loaded {len(taxonomy)} discovered topics from {topics_file.name}")
    else:
        taxonomy = DEFAULT_TAXONOMY
        print(f"Discovered topics file not found; defaulting to canonical taxonomy ({len(taxonomy)} topics)")

    print(f"Initializing Adversarial Synthetic Generator with {args.provider} ({args.model})...")
    print(f"Sample taxonomy topics: {taxonomy[:10]}... (total {len(taxonomy)})")

    generator = AdversarialSyntheticGenerator(
        taxonomy=taxonomy,
        provider=args.provider,
        model=args.model,
    )

    corpus = generator.generate_corpus(
        total_poems=args.total,
        ambiguous_ratio=args.ambiguous_ratio,
        chunk_size=args.chunk_size,
    )

    # Save to target file and also root 'synthetic_ground_truth.json' for exact blueprint compatibility
    with open(out_path, "w") as f:
        json.dump(corpus, f, indent=2)
    print(f"Saved {len(corpus)} synthetic poems to {out_path}")

    root_compat_path = root / "synthetic_ground_truth.json"
    with open(root_compat_path, "w") as f:
        json.dump(corpus, f, indent=2)
    print(f"Saved duplicate to root {root_compat_path} for blueprint compatibility")

    # Audit literal word violations
    violations_count = sum(1 for p in corpus if p.get("literal_keyword_violations"))
    ambiguous_count = sum(1 for p in corpus if p.get("is_ambiguous_edge_case"))
    print("\n=== Corpus Quality Audit ===")
    print(f"Total Poems: {len(corpus)}")
    print(f"Ambiguous Edge Cases: {ambiguous_count} ({ambiguous_count / len(corpus) * 100:.1f}%)")
    print(f"Literal Keyword Violations: {violations_count} ({violations_count / len(corpus) * 100:.1f}%)")


if __name__ == "__main__":
    main()
