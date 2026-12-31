#!/usr/bin/env python3
"""WP2.3 Stage 04: Build strictly masked body_only reader & LLM packets from private WP2.3 manifests.

Guarantees:
- Only safe masked keys are emitted: packet_version, round_id, case_alias, order,
  input_condition ("body_only"), poem_body, body_sha256, line_count, char_count.
- Zero author, title, year, period, canon, gender, topic, canonical_poem_id, or scanner_stratum/hit metadata.
- Verifies exact body_sha256 against authoritative G1 corpus_index.parquet for every poem.
- Never modifies or reads Corpus B texts.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from wp2.scanner.lib.provenance import atomic_write_json, atomic_write_text, sha256_file, sha256_text, utc_now_iso

ALLOWED_PACKET_KEYS = {
    "packet_version",
    "round_id",
    "case_alias",
    "order",
    "input_condition",
    "poem_body",
    "body_sha256",
    "line_count",
    "char_count",
}


def build_packet(map_csv: Path, text_lookup: dict[str, tuple[str, str]], out_jsonl: Path) -> dict:
    df = pd.read_csv(map_csv).sort_values("order").reset_index(drop=True)
    lines = []
    for r in df.itertuples(index=False):
        cid = str(r.canonical_poem_id)
        expected_sha = str(r.text_sha256)
        if cid not in text_lookup:
            raise KeyError(f"Missing Corpus A text for {cid}")
        body, g1_sha = text_lookup[cid]
        actual_sha = sha256_text(body)
        if actual_sha != expected_sha or g1_sha != expected_sha:
            raise ValueError(f"Body SHA-256 mismatch for {cid}: expected={expected_sha}, actual={actual_sha}")

        rec = {
            "packet_version": str(r.packet_version),
            "round_id": str(r.round_id),
            "case_alias": str(r.case_alias),
            "order": int(r.order),
            "input_condition": "body_only",
            "poem_body": body,
            "body_sha256": actual_sha,
            "line_count": len(body.splitlines()),
            "char_count": len(body),
        }
        assert set(rec.keys()) == ALLOWED_PACKET_KEYS
        lines.append(json.dumps(rec, ensure_ascii=False))

    atomic_write_text(out_jsonl, "\n".join(lines) + "\n")
    return {
        "packet_file": str(out_jsonl.relative_to(REPO_ROOT)),
        "n_cases": len(lines),
        "sha256": sha256_file(out_jsonl),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="WP2.3 Stage 04: Build strictly masked body_only packets")
    ap.parse_args()

    priv_dir = REPO_ROOT / "wp2/work/audit_private"
    packets_dir = REPO_ROOT / "wp2/work/packets"
    dev_dir = REPO_ROOT / "wp2/work/development"
    packets_dir.mkdir(parents=True, exist_ok=True)
    dev_dir.mkdir(parents=True, exist_ok=True)

    # Read ONLY Corpus A poem texts (never Corpus B!)
    g1 = pd.read_parquet(
        REPO_ROOT / "wp1/output/wp1_v1/corpus_index.parquet",
        columns=["canonical_poem_id", "partition", "poem_text", "text_sha256"],
    )
    g1_a = g1[g1["partition"] == "A"]
    text_lookup = {
        str(r.canonical_poem_id): (str(r.poem_text), str(r.text_sha256))
        for r in g1_a.itertuples(index=False)
    }

    specs = [
        (priv_dir / "development_private_map.csv", dev_dir / "dev_20_masked.jsonl"),
        (priv_dir / "audit_core_private_map.csv", packets_dir / "audit_96_masked.jsonl"),
        (priv_dir / "reread_private_map.csv", packets_dir / "reread_16_masked.jsonl"),
        (priv_dir / "no_hit_supplement_private_map.csv", packets_dir / "no_hit_supp_44_masked.jsonl"),
    ]
    results = {}
    for map_csv, out_jsonl in specs:
        info = build_packet(map_csv, text_lookup, out_jsonl)
        results[out_jsonl.name] = info
        print(f"[04_build_packets] Built {info['packet_file']} ({info['n_cases']} masked body_only cases, sha256={info['sha256'][:12]})")

    manifest_out = REPO_ROOT / "wp2/output/wp2_v1/wp23_packets_manifest.json"
    atomic_write_json(
        manifest_out,
        {
            "stage": "WP2.3_build_packets",
            "created_at": utc_now_iso(),
            "input_condition": "body_only",
            "allowed_keys": sorted(ALLOWED_PACKET_KEYS),
            "packets": results,
        },
    )


if __name__ == "__main__":
    main()
