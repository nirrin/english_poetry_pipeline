#!/usr/bin/env python3
"""Audit prompt and execution-protocol confounds in the current H2 A/B run."""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIRRORS = [ROOT / "artifacts", ROOT / "outputs/topic_discovery/artifacts", ROOT / "data/topics/artifacts"]
LABELS = ["central", "substantial", "incidental", "absent", "unresolved"]


def main() -> None:
    rows = json.loads((ROOT / "artifacts/gate_h2_automated_results.json").read_text())
    status = json.loads((ROOT / "artifacts/gate_h2_automated_status.json").read_text())
    repair = json.loads((ROOT / "artifacts/gate_h2_quote_repair_status.json").read_text())
    rows = [r for r in rows if r.get("sample_role") == "confirmatory"]
    groups: dict[str, list] = defaultdict(list)
    cross = Counter()
    transitions = Counter()
    for row in rows:
        reps = row["poem_level_repeats"]
        assert len(reps) == 3
        rerun = bool(row.get("poem_level_repeats_quote_repair_rounds"))
        modes = sorted({x.get("reduction_context_mode", "original_full") for x in reps})
        group = ("quote_repair_rerun" if rerun else "original_run") + ":" + ",".join(modes)
        groups[group].append(reps)
        cross[(reps[0]["label"], reps[1]["label"])] += 1
        transitions[(reps[0]["label"], reps[1]["label"], reps[2]["label"])] += 1

    group_summary = {}
    for name, repeats in sorted(groups.items()):
        n = len(repeats)
        a1b = sum(x[0]["label"] == x[1]["label"] for x in repeats)
        a3b = sum(x[2]["label"] == x[1]["label"] for x in repeats)
        aa = sum(x[0]["label"] == x[2]["label"] for x in repeats)
        group_summary[name] = {
            "confirmatory_poems": n,
            "A1_vs_B_matches": a1b, "A1_vs_B_rate": round(a1b / n, 6),
            "A3_vs_B_matches": a3b, "A3_vs_B_rate": round(a3b / n, 6),
            "mean_A_vs_B_rate": round((a1b + a3b) / (2 * n), 6),
            "A1_vs_A3_matches": aa, "A1_vs_A3_rate": round(aa / n, 6),
        }

    total = len(rows)
    a1b = sum(r["poem_level_repeats"][0]["label"] == r["poem_level_repeats"][1]["label"] for r in rows)
    a3b = sum(r["poem_level_repeats"][2]["label"] == r["poem_level_repeats"][1]["label"] for r in rows)
    a1a3 = sum(r["poem_level_repeats"][0]["label"] == r["poem_level_repeats"][2]["label"] for r in rows)
    output = {
        "schema_version": "h2_prompt_sensitivity_diagnostic_v1",
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "scope": "exploratory protocol audit of stored confirmatory outputs; no labels changed and no re-annotation performed",
        "confirmatory_n": total,
        "reported_prompt_variant_agreement": status["prompt_variant_A_vs_B_agreement"],
        "recalculation": {
            "A_repeat_1_vs_B": {"matches": a1b, "n": total, "rate": round(a1b / total, 6)},
            "A_repeat_3_vs_B": {"matches": a3b, "n": total, "rate": round(a3b / total, 6)},
            "combined_pairwise": {"matches": a1b + a3b, "n": 2 * total, "rate": round((a1b + a3b) / (2 * total), 6)},
            "same_prompt_A_repeat_1_vs_3": {"matches": a1a3, "n": total, "rate": round(a1a3 / total, 6)},
        },
        "A_repeat_1_vs_B_label_crosstab": {
            a: {b: cross[(a, b)] for b in LABELS} for a in LABELS
        },
        "A_B_A_label_sequence_counts": {
            " -> ".join(key): count for key, count in sorted(transitions.items())
        },
        "protocol_groups": group_summary,
        "prompt_hashes": {
            "original_A": status.get("prompt_hashes", {}).get("reduce_A"),
            "original_B": status.get("prompt_hashes", {}).get("reduce_B"),
            "quote_repair_A": repair.get("reducer_A_prompt_sha256"),
            "quote_repair_B": repair.get("reducer_B_prompt_sha256"),
        },
        "protocol_findings": [
            f"{sum(bool(r.get('poem_level_repeats_quote_repair_rounds')) for r in rows)} of {total} confirmatory poems had reducer outputs rerun with quote-repair prompt templates; these prompt hashes differ from the original A/B templates.",
            "Prompt variant and temperature are confounded in this run: A used temperature 0.0 and B used 0.2.",
            "Quote-repair reruns also used heterogeneous evidence context modes (full inventory, verified excerpts, verified excerpt chunk IDs, and labels-only compact inventory).",
            "The 65.00% aggregate is reproduced from stored labels, but it is not an isolated estimate of prompt-wording sensitivity and must not be treated as a clean confirmatory gate estimate.",
            "The 78.17% A/B rate among untouched records is a selected subset (records were rerun because of quote-evidence problems), so it is descriptive only and cannot replace the planned full-sample metric.",
        ],
        "decision": "Current run is not eligible for a formal prompt-sensitivity pass/fail interpretation. Preserve its raw outputs and status as a protocol-deviation diagnostic; use a fresh confirmatory sample after freezing one rubric and balancing prompt and temperature conditions.",
        "recommended_next_protocol": [
            "Use an explicit shared label rubric in every prompt, with identical definitions and decision rules.",
            "Run both prompt phrasings at the same temperature; randomize order. If temperature sensitivity is studied, cross temperature as a separate factor.",
            "Freeze model digest, exact prompt hashes, input context mode, sampling frame, and exclusions before confirmatory inference.",
            "Do not reuse the 180 poems from this run as confirmatory observations for the revised protocol.",
        ],
    }
    for directory in MIRRORS:
        (directory / "gate_h2_prompt_sensitivity_diagnostic.json").write_text(
            json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    print(json.dumps({"confirmatory_n": total, "combined_pairwise": output["recalculation"]["combined_pairwise"],
                      "groups": group_summary, "decision": output["decision"]}, indent=2))


if __name__ == "__main__":
    main()
