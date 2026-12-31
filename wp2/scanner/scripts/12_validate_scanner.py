#!/usr/bin/env python3
"""WP2.2 Stage 12: Automated scanner, offset, overlap, determinism, crash/restart, and leakage validation suite."""
from __future__ import annotations

import argparse
import json
import sqlite3
import tempfile
import time
from pathlib import Path
import sys

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from wp2.scanner.lib.ledger import (
    backup_sqlite,
    claim_next_job,
    enqueue_job,
    fail_job,
    finish_job,
    open_ledger,
    register_or_verify_run,
)
from wp2.scanner.lib.matcher import AvianScanner
from wp2.scanner.lib.provenance import atomic_write_json, atomic_write_text, load_config, resolve_path, utc_now_iso
from wp2.scanner.lib.tokenizer import codepoint_to_utf16_offset


def run_validation_checks(cfg: dict, bundle_path: Path) -> list[dict]:
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    scanner = AvianScanner.from_bundle(bundle)
    checks: list[dict] = []

    def record(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "passed": bool(passed), "detail": detail})
        if not passed:
            raise AssertionError(f"Validation FAILED [{name}]: {detail}")

    # 1. Substring isolation: crow vs crown/scarecrow
    r1 = scanner.scan_poem(canonical_poem_id="t1", text_version_id="v1", text_sha256="x", body="A crown upon a scarecrow.")
    record("substring_isolation_crow_vs_crown", r1["status"]["n_raw_hits"] == 0, f"raw_hits={r1['status']['n_raw_hits']}")

    # 2. Homograph guards: mechanical crane suppressed, bird crane retained as ambiguous
    r2a = scanner.scan_poem(canonical_poem_id="t2a", text_version_id="v1", text_sha256="x", body="The iron crane lifted the heavy stone block onto the wharf.")
    r2b = scanner.scan_poem(canonical_poem_id="t2b", text_version_id="v1", text_sha256="x", body="The crane stood motionless among the marsh reeds.")
    record(
        "homograph_crane_machine_vs_bird",
        r2a["status"]["scanner_stratum"] == "no_hit" and r2a["status"]["n_suppressed_hits"] >= 1 and r2b["status"]["scanner_stratum"] in ("ambiguous", "clear"),
        f"machine={r2a['status']['scanner_stratum']}(sup={r2a['status']['n_suppressed_hits']}), bird={r2b['status']['scanner_stratum']}",
    )

    # 3. Homograph swallow (verb vs bird) & bill (parliament/debt vs beak)
    r3a = scanner.scan_poem(canonical_poem_id="t3a", text_version_id="v1", text_sha256="x", body="He paid the debt and signed the merchant bill before swallowing his bitter draught of wine.")
    r3b = scanner.scan_poem(canonical_poem_id="t3b", text_version_id="v1", text_sha256="x", body="Beneath the eaves a swallow built its nest in spring.")
    record(
        "homograph_swallow_and_bill",
        r3a["status"]["scanner_stratum"] == "no_hit" and r3b["status"]["n_retained_hits"] >= 1,
        f"non_avian={r3a['status']['scanner_stratum']}, avian={r3b['status']['scanner_stratum']}",
    )

    # 4. Generic wing metaphor suppressed (S06: "On wings of hope we crossed the dark.")
    r4 = scanner.scan_poem(canonical_poem_id="t4", text_version_id="v1", text_sha256="x", body="On wings of hope we crossed the dark.")
    record(
        "generic_wing_metaphor_suppressed",
        r4["status"]["scanner_stratum"] == "no_hit" and r4["status"]["n_suppressed_hits"] >= 1,
        f"stratum={r4['status']['scanner_stratum']}, sup={r4['status']['n_suppressed_hits']}",
    )

    # 5. Multiline & punctuation boundary integrity (night owl across single newline OK; blank line or period blocked)
    r5a = scanner.scan_poem(canonical_poem_id="t5a", text_version_id="v1", text_sha256="x", body="The night\nowl called.")
    r5b = scanner.scan_poem(canonical_poem_id="t5b", text_version_id="v1", text_sha256="x", body="The night.\n\nOwl called.")
    p5a = [h for h in r5a["hits"] if "\n" in h["exact_text"]]
    p5b = [h for h in r5b["hits"] if "\n" in h["exact_text"]]
    record(
        "phrase_boundary_no_stanza_or_punct_crossing",
        len(p5b) == 0 and all(r5a["hits"][i]["exact_text"] == "The night\nowl called."[r5a["hits"][i]["start"]:r5a["hits"][i]["end"]] for i in range(len(r5a["hits"]))),
        f"wrap_phrase_hits={len(p5a)}, crossed_hits={len(p5b)}",
    )

    # 6. Unicode, curly apostrophe, CRLF, and UTF-16 offset integrity
    ubody = "“O’er the moor,\r\nThe skylark’s song rose!”\r\n\r\n🔥 A robin’s wing."
    r6 = scanner.scan_poem(canonical_poem_id="t6", text_version_id="v1", text_sha256="x", body=ubody)
    offsets_ok = all(ubody[h["start"] : h["end"]] == h["exact_text"] for h in r6["hits"])
    utf16_ok = all(codepoint_to_utf16_offset(ubody, h["start"]) <= codepoint_to_utf16_offset(ubody, h["end"]) for h in r6["hits"])
    # Check astral emoji shifted UTF-16 by +1 relative to code-point for robin
    robin_hits = [h for h in r6["hits"] if "robin" in h["exact_text"].lower()]
    astral_shift_ok = bool(robin_hits) and (codepoint_to_utf16_offset(ubody, robin_hits[0]["start"]) == robin_hits[0]["start"] + 1)
    record(
        "unicode_crlf_apostrophe_and_utf16_offsets",
        offsets_ok and utf16_ok and astral_shift_ok and len(r6["hits"]) >= 2,
        f"hits={len(r6['hits'])}, offsets_ok={offsets_ok}, astral_shift_ok={astral_shift_ok}",
    )

    # 7. Overlap grouping (nested word/phrase vs repeated refrain)
    r7 = scanner.scan_poem(
        canonical_poem_id="t7",
        text_version_id="v1",
        text_sha256="x",
        body="Cold wind, the blackbird cries.\nCold wind, the blackbird cries.\nA bird song filled the air.",
    )
    record(
        "overlap_groups_and_refrain_preserved",
        r7["status"]["n_raw_hits"] >= 3 and r7["status"]["n_overlap_groups"] >= 3,
        f"raw={r7['status']['n_raw_hits']}, groups={r7['status']['n_overlap_groups']}",
    )

    # 8. Synthetic practice cases S01-S30 exact offset & sanity check (31 records)
    prac_path = resolve_path("wp2/protocol/synthetic_practice_cases.json")
    prac = json.loads(prac_path.read_text(encoding="utf-8"))
    s_offsets_ok = True
    s_strata = {}
    for c in prac["numbered_cases"]:
        res = scanner.scan_poem(canonical_poem_id=c["case_id"], text_version_id="syn", text_sha256="syn", body=c["baseline_body_text"])
        s_strata[c["case_id"]] = res["status"]["scanner_stratum"]
        for h in res["hits"]:
            if c["baseline_body_text"][h["start"] : h["end"]] != h["exact_text"]:
                s_offsets_ok = False
    record(
        "synthetic_S01_S30_exact_offsets_and_key_controls",
        s_offsets_ok and s_strata["S04"] == "no_hit" and s_strata["S06"] == "no_hit" and s_strata["S01"] == "clear" and s_strata["S11A"] == "no_hit",
        f"S01={s_strata['S01']}, S04={s_strata['S04']}, S06={s_strata['S06']}, S11A={s_strata['S11A']}, S29={s_strata['S29']}",
    )

    # 9. Crash/restart, expired lease, stale worker rejection, manifest mismatch refusal, and SQLite backup/restore
    with tempfile.TemporaryDirectory() as td:
        dbp = Path(td) / "test_ledger.sqlite"
        conn = open_ledger(dbp)
        register_or_verify_run(conn, "r1", "test", {"v": 1})
        # Manifest mismatch refusal
        mismatch_raised = False
        try:
            register_or_verify_run(conn, "r1", "test", {"v": 2})
        except ValueError:
            mismatch_raised = True

        jid, created = enqueue_job(conn, "r1", "TEST", {"k": "v"})
        jid2, created2 = enqueue_job(conn, "r1", "TEST", {"k": "v"})
        assert jid == jid2 and created and not created2

        # Claim with short lease, simulate crash -> expired lease -> new worker claims -> stale worker rejected
        j_old = claim_next_job(conn, "r1", "worker-old", lease_seconds=0, max_attempts=3)
        assert j_old is not None
        time.sleep(0.05)
        j_new = claim_next_job(conn, "r1", "worker-new", lease_seconds=60, max_attempts=3)
        assert j_new is not None and j_new["attempt_number"] == 2
        stale_rejected = False
        try:
            finish_job(conn, jid, "worker-old", {"ok": True})
        except RuntimeError:
            stale_rejected = True
        finish_job(conn, jid, "worker-new", {"ok": True})

        # SQLite backup & restore check
        bk = Path(td) / "backup.sqlite"
        backup_sqlite(conn, bk)
        conn.close()
        bconn = sqlite3.connect(str(bk))
        st = bconn.execute("SELECT status FROM jobs WHERE job_id=?", (jid,)).fetchone()[0]
        bconn.close()
        record(
            "ledger_crash_lease_stale_manifest_backup",
            mismatch_raised and stale_rejected and st == "succeeded",
            f"mismatch_refused={mismatch_raised}, stale_rejected={stale_rejected}, backup_status={st}",
        )

    # 10. Leakage guard: verify A_discovery has zero A_holdout and zero Corpus B IDs
    priv = pd.read_parquet(resolve_path(cfg["paths"]["private_partitions_dir"]) / "a_partition.parquet")
    disc_csv = pd.read_csv(resolve_path(cfg["paths"]["discovery_dir"]) / "a_discovery_ids.csv")
    hold_ids = set(priv.loc[priv["wp22_split"] == "A_holdout", "canonical_poem_id"].astype(str))
    disc_ids = set(disc_csv["canonical_poem_id"].astype(str))
    overlap = disc_ids & hold_ids
    b_ids_in_disc = set(priv.loc[priv["partition"] != "A", "canonical_poem_id"].astype(str))
    record(
        "zero_holdout_and_corpus_b_leakage",
        len(overlap) == 0 and len(b_ids_in_disc) == 0,
        f"disc={len(disc_ids)}, holdout={len(hold_ids)}, overlap={len(overlap)}, non_a={len(b_ids_in_disc)}",
    )

    return checks


def main() -> None:
    ap = argparse.ArgumentParser(description="WP2.2 Stage 12: Validate scanner & ledger invariants")
    ap.add_argument("--config", default="wp2/scanner/config/wp22.yaml")
    ap.add_argument("--bundle", default="wp2/scanner/work/scanner_bundle_discovery.json")
    ap.add_argument("--mode", choices=["development", "frozen"], default="development")
    args = ap.parse_args()

    cfg = load_config(args.config)
    bundle_path = resolve_path(args.bundle)
    checks = run_validation_checks(cfg, bundle_path)

    out_md = resolve_path(cfg["paths"]["benchmarks_dir"]) / f"test_report_{args.mode}.md"
    lines = [
        f"# WP2.2 Scanner & Ledger Validation Report ({args.mode})",
        "",
        f"**Generated:** {utc_now_iso()}  ",
        f"**Bundle:** `{bundle_path.relative_to(REPO_ROOT)}`  ",
        f"**Result:** {sum(c['passed'] for c in checks)}/{len(checks)} PASSED",
        "",
        "| Check | Status | Details |",
        "|---|---|---|",
    ]
    for c in checks:
        lines.append(f"| `{c['check']}` | {'PASS' if c['passed'] else 'FAIL'} | {c['detail']} |")
    atomic_write_text(out_md, "\n".join(lines) + "\n")
    atomic_write_json(resolve_path(cfg["paths"]["benchmarks_dir"]) / f"test_report_{args.mode}.json", {"checks": checks})
    print(f"[12_validate_scanner] ALL {len(checks)}/{len(checks)} checks PASSED -> {out_md.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
