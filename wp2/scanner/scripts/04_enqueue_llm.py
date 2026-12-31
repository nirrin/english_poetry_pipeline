#!/usr/bin/env python3
"""WP2.2 Stage 04 (Method C): Enqueue strictly scoped GENERATE, TRIAGE, and CONTEXT jobs into durable SQLite ledger."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import yaml

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from wp2.scanner.lib.ledger import enqueue_job, open_ledger, register_or_verify_run, status_summary
from wp2.scanner.lib.provenance import load_config, resolve_path

from wp2.scanner.lib.llm_contracts import GENERATE_ANGLES, SYSTEM_PROMPT

GENERATE_SCHEMA = {
    "type": "object",
    "properties": {
        "candidates": {
            "type": "array",
            "maxItems": 25,
            "items": {
                "type": "object",
                "properties": {
                    "lemma": {"type": "string"},
                    "form": {"type": "string"},
                    "pos": {"type": "string"},
                    "avian_sense": {"type": "string"},
                    "association_class": {"type": "string", "enum": ["A", "B", "C", "D", "E"]},
                    "domains": {"type": "array", "items": {"type": "string"}},
                    "competing_non_avian_senses": {"type": "string"},
                    "suggested_policy": {
                        "type": "string",
                        "enum": ["standalone_strong", "standalone_weak", "context_required", "phrase_only", "manual_only"],
                    },
                    "verification_hint": {"type": "string"},
                },
                "required": [
                    "lemma",
                    "form",
                    "pos",
                    "avian_sense",
                    "association_class",
                    "domains",
                    "competing_non_avian_senses",
                    "suggested_policy",
                    "verification_hint",
                ],
            },
        }
    },
    "required": ["candidates"],
}

TRIAGE_SCHEMA = {
    "type": "object",
    "properties": {
        "decisions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "candidate_id": {"type": "string"},
                    "source_support": {
                        "type": "string",
                        "enum": ["supports", "does_not_support", "insufficient_evidence"],
                    },
                    "association_class": {"type": "string", "enum": ["A", "B", "C", "D", "E"]},
                    "recommended_policy": {
                        "type": "string",
                        "enum": ["standalone_strong", "standalone_weak", "context_required", "phrase_only", "manual_only"],
                    },
                    "competing_senses": {"type": "string"},
                    "context_cues": {"type": "string"},
                    "review_reason": {"type": "string"},
                },
                "required": [
                    "candidate_id",
                    "source_support",
                    "association_class",
                    "recommended_policy",
                    "competing_senses",
                    "context_cues",
                    "review_reason",
                ],
            },
        }
    },
    "required": ["decisions"],
}

CONTEXT_SCHEMA = {
    "type": "object",
    "properties": {
        "decisions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "passage_id": {"type": "string"},
                    "status": {"type": "string", "enum": ["supports", "does_not_support", "uncertain"]},
                    "representation": {
                        "type": "string",
                        "enum": ["literal", "possible_figurative", "unrelated", "uncertain"],
                    },
                    "evidence_quote": {"type": "string"},
                    "needs_full_context": {"type": "boolean"},
                    "reason": {"type": "string"},
                },
                "required": [
                    "passage_id",
                    "status",
                    "representation",
                    "evidence_quote",
                    "needs_full_context",
                    "reason",
                ],
            },
        }
    },
    "required": ["decisions"],
}


def enqueue_generate(conn, cfg: dict, run_id: str) -> int:
    domains_cfg = yaml.safe_load((resolve_path(cfg["paths"]["config_dir"]) / "semantic_domains.yaml").read_text(encoding="utf-8"))
    seeds_df = pd.read_csv(resolve_path(cfg["paths"]["config_dir"]) / "seed_senses.csv")
    added = 0
    for dom_id, info in domains_cfg["semantic_domains"].items():
        if dom_id == "OTHER":
            continue
        dom_seeds = seeds_df[seeds_df["domains"].astype(str).str.contains(dom_id, na=False)]["lemma"].tolist()
        for ang_idx, angle in enumerate(GENERATE_ANGLES, start=1):
            payload = {
                "task_type": "GENERATE",
                "domain_id": dom_id,
                "domain_scope": info["scope"],
                "angle_id": f"ang_{ang_idx}",
                "angle": angle,
                "seed_terms": dom_seeds[:15],
                "limit": 12,
                "temperature": float(cfg["llm"]["generation_temperature"]),
            }
            _, is_new = enqueue_job(conn, run_id, "GENERATE", payload)
            added += int(is_new)
    return added


def enqueue_triage(conn, cfg: dict, run_id: str, max_batches: int = 80) -> int:
    """Enqueue high-priority ambiguous/multi-source candidates from Methods A+B for LLM triage."""
    work_dir = resolve_path(cfg["paths"]["work_dir"])
    a_path = work_dir / "candidates_method_a_dictionaries.parquet"
    b_path = work_dir / "candidates_method_b_wordnet.parquet"
    if not a_path.exists() or not b_path.exists():
        raise FileNotFoundError("Run Methods A and B before enqueuing TRIAGE jobs.")

    dfa = pd.read_parquet(a_path)
    dfb = pd.read_parquet(b_path)

    # Prioritize candidates that (1) appear in A_discovery corpus vocabulary OR (2) have competing WordNet senses OR (3) are Class B/C/D/E historical entries
    disc_vocab_path = resolve_path(cfg["paths"]["discovery_dir"]) / "a_discovery_vocab.parquet"
    disc_vocab: set[str] = set()
    if disc_vocab_path.exists():
        dv = pd.read_parquet(disc_vocab_path)
        disc_vocab = set(dv["token_key"].astype(str))

    wn_ambig = set(dfb.loc[dfb["ambiguity_flag"], "normalized_form"].astype(str))

    # Build deduplicated triage items (one representative snippet per normalized_form)
    items = []
    seen = set()
    # Focus first on non-IOC historical/dictionary candidates with ambiguity or non-trivial class (B/C/D/E) or present in discovery
    dfa_prio = dfa[dfa["source_id"] != "IOC_15.1"].copy()
    dfa_prio["in_disc"] = dfa_prio["normalized_form"].isin(disc_vocab)
    dfa_prio["is_ambig"] = dfa_prio["normalized_form"].isin(wn_ambig)
    dfa_prio["is_non_a"] = dfa_prio["proposed_class"].isin(["B", "C", "D", "E"])
    dfa_prio = dfa_prio[dfa_prio["in_disc"] | dfa_prio["is_ambig"] | dfa_prio["is_non_a"]].sort_values(
        ["in_disc", "is_ambig", "is_non_a", "normalized_form"], ascending=[False, False, False, True]
    )

    for r in dfa_prio.itertuples(index=False):
        nf = str(r.normalized_form)
        if nf in seen or len(nf) < 2:
            continue
        seen.add(nf)
        items.append(
            {
                "candidate_id": f"TR_{len(items)+1:04d}",
                "form": str(r.headword),
                "normalized_form": nf,
                "pos": str(r.pos),
                "source_id": str(r.source_id),
                "proposed_class": str(r.proposed_class),
                "proposed_domain": str(r.proposed_domain),
                "evidence_locator": str(r.evidence_locator),
                "gloss_snippet": str(r.gloss_snippet)[:220],
            }
        )
        if len(items) >= max_batches * 8:
            break

    batch_size = 6
    added = 0
    for b_idx in range(0, len(items), batch_size):
        batch = items[b_idx : b_idx + batch_size]
        payload = {
            "task_type": "TRIAGE",
            "batch_index": b_idx // batch_size + 1,
            "candidates": batch,
            "temperature": float(cfg["llm"]["triage_temperature"]),
        }
        _, is_new = enqueue_job(conn, run_id, "TRIAGE", payload)
        added += int(is_new)
    return added


def enqueue_context(conn, cfg: dict, run_id: str, max_batches: int = 50) -> int:
    """Enqueue short A_discovery concordances for high-impact ambiguous terms (strictly A_discovery only!)."""
    conc_path = resolve_path(cfg["paths"]["discovery_dir"]) / "ambiguous_concordances_for_llm.json"
    if not conc_path.exists():
        raise FileNotFoundError(f"Run 10_mine_corpus.py first; missing {conc_path}")
    records = json.loads(conc_path.read_text(encoding="utf-8"))

    # Safety check: verify every passage belongs to A_discovery (never A_holdout or B!)
    disc_ids = set(
        pd.read_csv(resolve_path(cfg["paths"]["discovery_dir"]) / "a_discovery_ids.csv")["canonical_poem_id"].astype(str)
    )
    added = 0
    for idx, rec in enumerate(records[:max_batches], start=1):
        for p in rec["passages"]:
            if str(p["canonical_poem_id"]) not in disc_ids:
                raise RuntimeError(f"LEAKAGE GUARD: {p['canonical_poem_id']} is NOT in A_discovery!")
        payload = {
            "task_type": "CONTEXT",
            "batch_index": idx,
            "candidate_term": rec["candidate_term"],
            "proposed_sense": rec["proposed_sense"],
            "passages": [
                {"passage_id": p["passage_id"], "excerpt": p["excerpt"]} for p in rec["passages"]
            ],
            "temperature": float(cfg["llm"]["triage_temperature"]),
        }
        _, is_new = enqueue_job(conn, run_id, "CONTEXT", payload)
        added += int(is_new)
    return added


def main() -> None:
    ap = argparse.ArgumentParser(description="WP2.2 Stage 04 (Method C): Enqueue LLM lexical jobs")
    ap.add_argument("--config", default="wp2/scanner/config/wp22.yaml")
    ap.add_argument("--run-id", default="wp22_llm_v1")
    ap.add_argument("--task", choices=["generate", "triage", "context"], required=True)
    ap.add_argument("--max-batches", type=int, default=60)
    ap.add_argument("--status", action="store_true")
    args = ap.parse_args()

    cfg = load_config(args.config)
    db_path = resolve_path(cfg["paths"]["inference_db"])
    conn = open_ledger(db_path, busy_timeout_ms=cfg["persistence"]["busy_timeout_ms"])
    try:
        manifest = {
            "run_id": args.run_id,
            "model": cfg["llm"]["model"],
            "model_sha256": cfg["llm"]["model_sha256"],
            "backend": cfg["llm"]["backend"],
            "context_tokens": cfg["llm"]["context_tokens"],
            "config_sha256": cfg["_config_sha256"],
        }
        register_or_verify_run(conn, args.run_id, "method_c_llm", manifest)

        if args.status:
            print(json.dumps(status_summary(conn, args.run_id), indent=2))
            return

        if args.task == "generate":
            n = enqueue_generate(conn, cfg, args.run_id)
        elif args.task == "triage":
            n = enqueue_triage(conn, cfg, args.run_id, max_batches=args.max_batches)
        else:
            n = enqueue_context(conn, cfg, args.run_id, max_batches=args.max_batches)

        print(f"[04_enqueue_llm] Enqueued {n} new {args.task.upper()} jobs | summary: {status_summary(conn, args.run_id)}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
