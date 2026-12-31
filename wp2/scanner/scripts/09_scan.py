#!/usr/bin/env python3
"""WP2.2 Stage 09: Deterministic multiprocess CPU scanner with SQLite WAL/FULL checkpointing and atomic Parquet export."""
from __future__ import annotations

import argparse
import json
import os
import signal
import sqlite3
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import pandas as pd
import psutil

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from wp2.scanner.lib.matcher import AvianScanner
from wp2.scanner.lib.provenance import (
    atomic_write_json,
    atomic_write_parquet,
    check_free_disk_gb,
    git_commit_sha,
    load_config,
    resolve_path,
    sha256_json,
    sha256_text,
    utc_now_iso,
)

STOP_REQUESTED = False
_WORKER_SCANNER: AvianScanner | None = None


def _handle_sig(signum, frame):
    global STOP_REQUESTED
    STOP_REQUESTED = True


def _init_worker(bundle: dict[str, Any]) -> None:
    global _WORKER_SCANNER
    _WORKER_SCANNER = AvianScanner.from_bundle(bundle)


def _scan_one_worker(task: tuple[str, str, str, str]) -> dict[str, Any]:
    assert _WORKER_SCANNER is not None
    cid, tvid, expected_sha, body = task
    actual_sha = sha256_text(body)
    if actual_sha != expected_sha:
        return {
            "status": {
                "canonical_poem_id": cid,
                "text_version_id": tvid,
                "text_sha256": actual_sha,
                "scanner_version": _WORKER_SCANNER.scanner_version,
                "run_status": "failed_terminal",
                "scanner_stratum": "failed",
                "n_raw_hits": 0,
                "n_retained_hits": 0,
                "n_suppressed_hits": 0,
                "n_overlap_groups": 0,
                "error_code": "text_sha256_mismatch",
            },
            "hits": [],
            "overlap_groups": [],
        }
    try:
        return _WORKER_SCANNER.scan_poem(
            canonical_poem_id=cid,
            text_version_id=tvid,
            text_sha256=expected_sha,
            body=body,
        )
    except Exception as exc:
        return {
            "status": {
                "canonical_poem_id": cid,
                "text_version_id": tvid,
                "text_sha256": expected_sha,
                "scanner_version": _WORKER_SCANNER.scanner_version,
                "run_status": "failed_terminal",
                "scanner_stratum": "failed",
                "n_raw_hits": 0,
                "n_retained_hits": 0,
                "n_suppressed_hits": 0,
                "n_overlap_groups": 0,
                "error_code": f"{type(exc).__name__}:{str(exc)[:120]}",
            },
            "hits": [],
            "overlap_groups": [],
        }


def open_scan_db(db_path: Path, busy_timeout_ms: int = 30000) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=busy_timeout_ms / 1000.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=FULL")
    conn.execute(f"PRAGMA busy_timeout={int(busy_timeout_ms)}")
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS scan_runs (
            run_id TEXT PRIMARY KEY,
            manifest_sha256 TEXT NOT NULL,
            manifest_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS scan_poem_status (
            run_id TEXT NOT NULL,
            canonical_poem_id TEXT NOT NULL,
            text_version_id TEXT NOT NULL,
            text_sha256 TEXT NOT NULL,
            scanner_version TEXT NOT NULL,
            run_status TEXT NOT NULL,
            scanner_stratum TEXT NOT NULL,
            n_raw_hits INTEGER NOT NULL,
            n_retained_hits INTEGER NOT NULL,
            n_suppressed_hits INTEGER NOT NULL,
            n_overlap_groups INTEGER NOT NULL,
            error_code TEXT NOT NULL,
            committed_at TEXT NOT NULL,
            PRIMARY KEY (run_id, canonical_poem_id, text_version_id)
        );

        CREATE TABLE IF NOT EXISTS scan_hits (
            run_id TEXT NOT NULL,
            hit_id TEXT NOT NULL,
            canonical_poem_id TEXT NOT NULL,
            text_version_id TEXT NOT NULL,
            text_sha256 TEXT NOT NULL,
            scanner_version TEXT NOT NULL,
            rule_id TEXT NOT NULL,
            sense_id TEXT NOT NULL,
            association_class TEXT NOT NULL,
            domains TEXT NOT NULL,
            strength TEXT NOT NULL,
            start INTEGER NOT NULL,
            end INTEGER NOT NULL,
            exact_text TEXT NOT NULL,
            overlap_group_id TEXT NOT NULL,
            context_status TEXT NOT NULL,
            context_rule_id TEXT NOT NULL,
            context_reason TEXT NOT NULL,
            matched_variant_id TEXT NOT NULL,
            line_ids TEXT NOT NULL,
            stanza_ids TEXT NOT NULL,
            PRIMARY KEY (run_id, hit_id)
        );

        CREATE TABLE IF NOT EXISTS scan_overlap_groups (
            run_id TEXT NOT NULL,
            canonical_poem_id TEXT NOT NULL,
            text_version_id TEXT NOT NULL,
            scanner_version TEXT NOT NULL,
            overlap_group_id TEXT NOT NULL,
            group_start INTEGER NOT NULL,
            group_end INTEGER NOT NULL,
            group_exact_text TEXT NOT NULL,
            n_raw_hits INTEGER NOT NULL,
            n_retained_hits INTEGER NOT NULL,
            has_clear INTEGER NOT NULL,
            PRIMARY KEY (run_id, canonical_poem_id, overlap_group_id)
        );
        """
    )
    conn.commit()
    return conn


def commit_batch(conn: sqlite3.Connection, run_id: str, results: list[dict[str, Any]]) -> None:
    """Commit poem statuses, hits, and overlap groups together in one atomic transaction."""
    now = utc_now_iso()
    status_rows = []
    hit_rows = []
    og_rows = []
    for res in results:
        st = res["status"]
        status_rows.append(
            (
                run_id,
                st["canonical_poem_id"],
                st["text_version_id"],
                st["text_sha256"],
                st["scanner_version"],
                st["run_status"],
                st["scanner_stratum"],
                st["n_raw_hits"],
                st["n_retained_hits"],
                st["n_suppressed_hits"],
                st["n_overlap_groups"],
                st["error_code"],
                now,
            )
        )
        for h in res["hits"]:
            hit_rows.append(
                (
                    run_id,
                    h["hit_id"],
                    h["canonical_poem_id"],
                    h["text_version_id"],
                    h["text_sha256"],
                    h["scanner_version"],
                    h["rule_id"],
                    h["sense_id"],
                    h["association_class"],
                    h["domains"],
                    h["strength"],
                    h["start"],
                    h["end"],
                    h["exact_text"],
                    h["overlap_group_id"],
                    h["context_status"],
                    h["context_rule_id"],
                    h["context_reason"],
                    h["matched_variant_id"],
                    h["line_ids"],
                    h["stanza_ids"],
                )
            )
        for og in res["overlap_groups"]:
            og_rows.append(
                (
                    run_id,
                    og["canonical_poem_id"],
                    og["text_version_id"],
                    og["scanner_version"],
                    og["overlap_group_id"],
                    og["group_start"],
                    og["group_end"],
                    og["group_exact_text"],
                    og["n_raw_hits"],
                    og["n_retained_hits"],
                    int(bool(og["has_clear"])),
                )
            )

    with conn:
        conn.executemany(
            "INSERT OR REPLACE INTO scan_poem_status VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            status_rows,
        )
        if hit_rows:
            conn.executemany(
                "INSERT OR REPLACE INTO scan_hits VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                hit_rows,
            )
        if og_rows:
            conn.executemany(
                "INSERT OR REPLACE INTO scan_overlap_groups VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                og_rows,
            )


def load_target_poems(cfg: dict, partition: str, limit: int = 0) -> pd.DataFrame:
    if partition not in ("A_discovery", "A"):
        raise ValueError(f"Forbidden partition {partition!r}: WP2.2 only scans A_discovery or eligible A (never Corpus B).")

    corpus_parquet = resolve_path(cfg["input"]["corpus_index_parquet"])
    cols = ["canonical_poem_id", "text_version_id", "text_sha256", "partition", "text_eligible", "poem_text", "word_count"]
    df = pd.read_parquet(corpus_parquet, columns=cols)
    df = df[(df["partition"] == "A") & (df["text_eligible"] == True)].copy()

    if partition == "A_discovery":
        disc_ids = set(
            pd.read_csv(resolve_path(cfg["paths"]["discovery_dir"]) / "a_discovery_ids.csv")["canonical_poem_id"].astype(str)
        )
        df = df[df["canonical_poem_id"].astype(str).isin(disc_ids)].copy()

    df = df.sort_values("canonical_poem_id").reset_index(drop=True)
    if limit > 0:
        # Include longest poems in benchmark subset so stress cases are always exercised
        longest = df.nlargest(min(10, limit // 10 + 1), "word_count")
        rest = df[~df["canonical_poem_id"].isin(longest["canonical_poem_id"])].head(max(0, limit - len(longest)))
        df = pd.concat([longest, rest], ignore_index=True).sort_values("canonical_poem_id").reset_index(drop=True)
    return df


def run_benchmark(cfg: dict, bundle: dict, out_json: Path) -> None:
    """Benchmark 100 then 1,000 A_discovery poems across 1, 2, 4, 8 workers and assert serial==parallel equality."""
    df_100 = load_target_poems(cfg, "A_discovery", limit=100)
    df_1000 = load_target_poems(cfg, "A_discovery", limit=1000)

    def _run_mem(df: pd.DataFrame, workers: int) -> tuple[float, list[dict]]:
        tasks = [
            (str(r.canonical_poem_id), str(r.text_version_id), str(r.text_sha256), str(r.poem_text))
            for r in df.itertuples(index=False)
        ]
        t0 = time.perf_counter()
        if workers == 1:
            _init_worker(bundle)
            res = [_scan_one_worker(t) for t in tasks]
        else:
            with ProcessPoolExecutor(max_workers=workers, initializer=_init_worker, initargs=(bundle,)) as ex:
                res = list(ex.map(_scan_one_worker, tasks, chunksize=25))
        return time.perf_counter() - t0, res

    bench_rows = []
    baseline_1000_hash = None
    for size_label, df_sub in [("100_poems", df_100), ("1000_poems", df_1000)]:
        total_words = int(df_sub["word_count"].sum())
        for w in cfg["scanner"]["benchmark_workers"]:
            dt, res = _run_mem(df_sub, int(w))
            n_raw = sum(r["status"]["n_raw_hits"] for r in res)
            n_ret = sum(r["status"]["n_retained_hits"] for r in res)
            n_sup = sum(r["status"]["n_suppressed_hits"] for r in res)
            det_hash = sha256_json(res)
            if size_label == "1000_poems":
                if baseline_1000_hash is None:
                    baseline_1000_hash = det_hash
                else:
                    assert det_hash == baseline_1000_hash, f"Parallel determinism mismatch for workers={w}!"
            bench_rows.append(
                {
                    "subset": size_label,
                    "n_poems": len(df_sub),
                    "total_words": total_words,
                    "workers": int(w),
                    "wall_seconds": round(dt, 4),
                    "poems_per_sec": round(len(df_sub) / dt, 1),
                    "words_per_sec": round(total_words / dt, 1),
                    "raw_hits": n_raw,
                    "retained_hits": n_ret,
                    "suppressed_hits": n_sup,
                    "rss_mb": round(psutil.Process().memory_info().rss / (1024 ** 2), 1),
                    "deterministic_hash": det_hash[:16],
                }
            )
            print(
                f"[09_scan benchmark] {size_label} w={w}: {dt:.2f}s ({len(df_sub)/dt:.1f} poems/s, "
                f"{total_words/dt:.0f} words/s) raw={n_raw} ret={n_ret} sup={n_sup} hash={det_hash[:10]}"
            )

    out = {
        "created_at": utc_now_iso(),
        "scanner_version": bundle["scanner_version"],
        "lexicon_version": bundle["lexicon_version"],
        "bundle_sha256": bundle["bundle_sha256"],
        "serial_equals_parallel_verified": True,
        "benchmarks": bench_rows,
    }
    atomic_write_json(out_json, out)


def main() -> None:
    signal.signal(signal.SIGINT, _handle_sig)
    signal.signal(signal.SIGTERM, _handle_sig)

    ap = argparse.ArgumentParser(description="WP2.2 Stage 09: Crash-safe deterministic CPU scanner")
    ap.add_argument("--config", default="wp2/scanner/config/wp22.yaml")
    ap.add_argument("--bundle", default="wp2/scanner/work/scanner_bundle_seed.json")
    ap.add_argument("--partition", choices=["A_discovery", "A"], default="A_discovery")
    ap.add_argument("--run-id", default="wp22_scan_discovery_v0")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--frozen", action="store_true")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--benchmark", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--export-dir", default="")
    args = ap.parse_args()

    cfg = load_config(args.config)
    bundle_path = resolve_path(args.bundle)
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))

    if args.frozen and not bundle.get("frozen", False):
        raise RuntimeError(f"Refusing --frozen scan with mutable bundle: {bundle_path}")
    if args.partition == "A" and not args.frozen:
        raise RuntimeError("Scanning all of Corpus A (including unseen A_holdout) requires --frozen bundle!")
    if args.frozen and args.limit > 0:
        raise RuntimeError("Never run --limit on a frozen production scan!")

    if args.benchmark:
        bench_out = resolve_path(cfg["paths"]["benchmarks_dir"]) / f"scanner_benchmark_{bundle['lexicon_version']}.json"
        run_benchmark(cfg, bundle, bench_out)
        return

    db_path = resolve_path(cfg["paths"]["scan_db"])
    conn = open_scan_db(db_path, busy_timeout_ms=cfg["persistence"]["busy_timeout_ms"])

    if args.status:
        rows = conn.execute(
            "SELECT scanner_stratum, run_status, COUNT(*) AS n FROM scan_poem_status WHERE run_id=? GROUP BY scanner_stratum, run_status",
            (args.run_id,),
        ).fetchall()
        print(json.dumps({"run_id": args.run_id, "breakdown": [dict(r) for r in rows]}, indent=2))
        conn.close()
        return

    manifest = {
        "run_id": args.run_id,
        "partition": args.partition,
        "frozen": bool(args.frozen),
        "scanner_version": bundle["scanner_version"],
        "lexicon_version": bundle["lexicon_version"],
        "bundle_sha256": bundle["bundle_sha256"],
        "config_sha256": cfg["_config_sha256"],
    }
    m_hash = sha256_json(manifest)
    existing = conn.execute("SELECT manifest_sha256 FROM scan_runs WHERE run_id=?", (args.run_id,)).fetchone()
    if existing is not None:
        if existing["manifest_sha256"] != m_hash:
            conn.close()
            raise ValueError(
                f"Manifest mismatch on resume for run_id={args.run_id}: existing={existing['manifest_sha256']} != {m_hash}"
            )
    else:
        with conn:
            conn.execute(
                "INSERT INTO scan_runs VALUES (?,?,?,?)",
                (args.run_id, m_hash, json.dumps(manifest, sort_keys=True), utc_now_iso()),
            )

    df = load_target_poems(cfg, args.partition, limit=args.limit)
    done_ids = {
        r["canonical_poem_id"]
        for r in conn.execute("SELECT canonical_poem_id FROM scan_poem_status WHERE run_id=?", (args.run_id,)).fetchall()
    }
    todo = df[~df["canonical_poem_id"].astype(str).isin(done_ids)].reset_index(drop=True)
    total_intended = len(df)
    commit_every = int(cfg["scanner"]["commit_every_poems"])

    print(
        f"[09_scan] RUN {args.run_id} | partition={args.partition} | frozen={args.frozen} | "
        f"intended={total_intended} | already_done={len(done_ids)} | remaining={len(todo)} | workers={args.workers} | "
        f"disk_free={check_free_disk_gb(db_path.parent):.1f}GB"
    )

    t0 = time.perf_counter()
    completed_now = 0
    tasks = [
        (str(r.canonical_poem_id), str(r.text_version_id), str(r.text_sha256), str(r.poem_text))
        for r in todo.itertuples(index=False)
    ]

    if tasks:
        if args.workers <= 1:
            _init_worker(bundle)
            buf = []
            for t in tasks:
                if STOP_REQUESTED:
                    break
                buf.append(_scan_one_worker(t))
                if len(buf) >= commit_every:
                    commit_batch(conn, args.run_id, buf)
                    completed_now += len(buf)
                    buf.clear()
                    if completed_now % 1000 == 0:
                        rate = completed_now / max(1e-6, time.perf_counter() - t0)
                        print(f"[09_scan] {len(done_ids)+completed_now}/{total_intended} ({rate:.1f} poems/s)", flush=True)
            if buf:
                commit_batch(conn, args.run_id, buf)
                completed_now += len(buf)
        else:
            with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_worker, initargs=(bundle,)) as ex:
                buf = []
                for res in ex.map(_scan_one_worker, tasks, chunksize=25):
                    buf.append(res)
                    if len(buf) >= commit_every:
                        commit_batch(conn, args.run_id, buf)
                        completed_now += len(buf)
                        buf.clear()
                        if completed_now % 1000 == 0:
                            rate = completed_now / max(1e-6, time.perf_counter() - t0)
                            print(f"[09_scan] {len(done_ids)+completed_now}/{total_intended} ({rate:.1f} poems/s)", flush=True)
                    if STOP_REQUESTED:
                        break
                if buf:
                    commit_batch(conn, args.run_id, buf)
                    completed_now += len(buf)

    elapsed = time.perf_counter() - t0
    # Export deterministic Parquet tables
    export_dir = resolve_path(args.export_dir) if args.export_dir else (resolve_path(cfg["paths"]["work_dir"]) / "scans" / args.run_id)
    export_dir.mkdir(parents=True, exist_ok=True)

    status_df = pd.read_sql_query(
        "SELECT canonical_poem_id, text_version_id, text_sha256, scanner_version, run_status, scanner_stratum, "
        "n_raw_hits, n_retained_hits, n_suppressed_hits, n_overlap_groups, error_code "
        "FROM scan_poem_status WHERE run_id=? ORDER BY canonical_poem_id",
        conn,
        params=(args.run_id,),
    )
    hits_df = pd.read_sql_query(
        "SELECT canonical_poem_id, text_version_id, text_sha256, scanner_version, hit_id, rule_id, sense_id, "
        "association_class, domains, strength, start, end, exact_text, overlap_group_id, context_status, "
        "context_rule_id, context_reason, matched_variant_id, line_ids, stanza_ids "
        "FROM scan_hits WHERE run_id=? ORDER BY canonical_poem_id, start, end, rule_id",
        conn,
        params=(args.run_id,),
    )
    og_df = pd.read_sql_query(
        "SELECT canonical_poem_id, text_version_id, scanner_version, overlap_group_id, group_start, group_end, "
        "group_exact_text, n_raw_hits, n_retained_hits, has_clear "
        "FROM scan_overlap_groups WHERE run_id=? ORDER BY canonical_poem_id, group_start",
        conn,
        params=(args.run_id,),
    )
    conn.close()

    atomic_write_parquet(status_df, export_dir / "scanner_poem_status.parquet")
    atomic_write_parquet(hits_df, export_dir / "scanner_hits.parquet")
    atomic_write_parquet(og_df, export_dir / "scanner_overlap_groups.parquet")

    strata_counts = {str(k): int(v) for k, v in status_df["scanner_stratum"].value_counts().sort_index().items()}
    run_summary = {
        "run_id": args.run_id,
        "partition": args.partition,
        "frozen": bool(args.frozen),
        "scanner_version": bundle["scanner_version"],
        "lexicon_version": bundle["lexicon_version"],
        "bundle_sha256": bundle["bundle_sha256"],
        "intended_poems": total_intended,
        "completed_poems": int(len(status_df)),
        "completed_this_session": completed_now,
        "wall_seconds": round(elapsed, 2),
        "poems_per_sec": round(completed_now / max(1e-6, elapsed), 1) if completed_now else 0.0,
        "strata_counts": strata_counts,
        "total_raw_hits": int(len(hits_df)),
        "total_retained_hits": int((hits_df["context_status"] == "retained").sum()) if len(hits_df) else 0,
        "total_suppressed_hits": int((hits_df["context_status"] == "suppressed").sum()) if len(hits_df) else 0,
        "total_overlap_groups": int(len(og_df)),
        "updated_at": utc_now_iso(),
    }
    atomic_write_json(export_dir / "scan_run_summary.json", run_summary)
    print(f"[09_scan] DONE {args.run_id} in {elapsed:.2f}s | strata={strata_counts} | raw_hits={len(hits_df)}")


if __name__ == "__main__":
    main()
