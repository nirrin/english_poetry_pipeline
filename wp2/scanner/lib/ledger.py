"""Durable SQLite WAL/FULL job ledger with leases, heartbeats, immutable attempts, and safe backup."""
from __future__ import annotations

import json
import sqlite3
import time
from pathlib import Path
from typing import Any

from .provenance import canonical_json, sha256_json, utc_now_iso


def open_ledger(db_path: Path, busy_timeout_ms: int = 30000) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=busy_timeout_ms / 1000.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=FULL")
    conn.execute(f"PRAGMA busy_timeout={int(busy_timeout_ms)}")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS run_manifests (
            run_id TEXT PRIMARY KEY,
            stage TEXT NOT NULL,
            manifest_sha256 TEXT NOT NULL,
            manifest_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS jobs (
            job_id TEXT PRIMARY KEY,
            run_id TEXT NOT NULL,
            job_type TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            attempts INTEGER NOT NULL DEFAULT 0,
            worker_token TEXT,
            lease_until REAL,
            result_json TEXT,
            last_error TEXT,
            error_class TEXT,
            parent_job_id TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_jobs_run_status ON jobs(run_id, status, lease_until);

        CREATE TABLE IF NOT EXISTS job_attempts (
            attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id TEXT NOT NULL,
            run_id TEXT NOT NULL,
            attempt_number INTEGER NOT NULL,
            worker_token TEXT NOT NULL,
            started_at TEXT NOT NULL,
            finished_at TEXT,
            duration_seconds REAL,
            outcome TEXT NOT NULL,
            error_class TEXT,
            error_message TEXT,
            prompt_tokens INTEGER,
            completion_tokens INTEGER,
            raw_response TEXT,
            FOREIGN KEY (job_id) REFERENCES jobs(job_id)
        );

        CREATE TABLE IF NOT EXISTS checkpoints (
            checkpoint_key TEXT PRIMARY KEY,
            run_id TEXT NOT NULL,
            stage TEXT NOT NULL,
            items_committed INTEGER NOT NULL,
            meta_json TEXT NOT NULL,
            committed_at TEXT NOT NULL
        );
        """
    )
    conn.commit()
    return conn


def register_or_verify_run(
    conn: sqlite3.Connection, run_id: str, stage: str, manifest: dict[str, Any]
) -> str:
    """Register a new run manifest or verify exact match on resume (refuses mixed runs)."""
    m_hash = sha256_json(manifest)
    m_json = canonical_json(manifest)
    row = conn.execute(
        "SELECT manifest_sha256 FROM run_manifests WHERE run_id = ?", (run_id,)
    ).fetchone()
    if row is not None:
        if row["manifest_sha256"] != m_hash:
            raise ValueError(
                f"Manifest mismatch for run_id={run_id!r}: existing={row['manifest_sha256']}, "
                f"current={m_hash}. Refusing mixed run; start a new run_id."
            )
        return m_hash
    with conn:
        conn.execute(
            "INSERT INTO run_manifests(run_id, stage, manifest_sha256, manifest_json, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (run_id, stage, m_hash, m_json, utc_now_iso()),
        )
    return m_hash


def make_job_id(payload: dict[str, Any]) -> str:
    return sha256_json(payload)


def enqueue_job(
    conn: sqlite3.Connection,
    run_id: str,
    job_type: str,
    payload: dict[str, Any],
    parent_job_id: str | None = None,
) -> tuple[str, bool]:
    jid = make_job_id({"run_id": run_id, "job_type": job_type, "payload": payload})
    now = utc_now_iso()
    with conn:
        cur = conn.execute(
            "INSERT OR IGNORE INTO jobs(job_id, run_id, job_type, payload_json, status, parent_job_id, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, 'pending', ?, ?, ?)",
            (jid, run_id, job_type, canonical_json(payload), parent_job_id, now, now),
        )
    return jid, (cur.rowcount == 1)


def claim_next_job(
    conn: sqlite3.Connection,
    run_id: str,
    worker_token: str,
    lease_seconds: int = 600,
    max_attempts: int = 3,
    job_type: str | None = None,
) -> dict[str, Any] | None:
    now = time.time()
    iso = utc_now_iso()
    conn.execute("BEGIN IMMEDIATE")
    try:
        # Exhausted retryable/expired jobs become failed_terminal
        conn.execute(
            """
            UPDATE jobs
            SET status = 'failed_terminal',
                worker_token = NULL,
                lease_until = NULL,
                last_error = COALESCE(last_error, 'attempt budget exhausted'),
                error_class = COALESCE(error_class, 'attempt_budget_exhausted'),
                updated_at = ?
            WHERE run_id = ?
              AND attempts >= ?
              AND (status = 'retryable_failure' OR (status = 'running' AND lease_until < ?))
            """,
            (iso, run_id, max_attempts, now),
        )
        type_clause = "AND job_type = ?" if job_type else ""
        params: list[Any] = [run_id, max_attempts, now]
        if job_type:
            params.append(job_type)
        row = conn.execute(
            f"""
            SELECT job_id, job_type, payload_json, attempts
            FROM jobs
            WHERE run_id = ?
              AND attempts < ?
              AND (status IN ('pending', 'retryable_failure') OR (status = 'running' AND lease_until < ?))
              {type_clause}
            ORDER BY job_id ASC
            LIMIT 1
            """,
            params,
        ).fetchone()
        if row is None:
            conn.commit()
            return None
        new_attempts = int(row["attempts"]) + 1
        conn.execute(
            """
            UPDATE jobs
            SET status = 'running',
                attempts = ?,
                worker_token = ?,
                lease_until = ?,
                updated_at = ?
            WHERE job_id = ?
            """,
            (new_attempts, worker_token, now + lease_seconds, iso, row["job_id"]),
        )
        conn.commit()
        return {
            "job_id": row["job_id"],
            "job_type": row["job_type"],
            "payload": json.loads(row["payload_json"]),
            "attempt_number": new_attempts,
        }
    except Exception:
        conn.rollback()
        raise


def renew_lease(
    conn: sqlite3.Connection, job_id: str, worker_token: str, lease_seconds: int = 600
) -> bool:
    now = time.time()
    with conn:
        cur = conn.execute(
            """
            UPDATE jobs
            SET lease_until = ?, updated_at = ?
            WHERE job_id = ? AND worker_token = ? AND status = 'running' AND lease_until >= ?
            """,
            (now + lease_seconds, utc_now_iso(), job_id, worker_token, now),
        )
    return cur.rowcount == 1


def record_attempt(
    conn: sqlite3.Connection,
    *,
    job_id: str,
    run_id: str,
    attempt_number: int,
    worker_token: str,
    started_at: str,
    duration_seconds: float,
    outcome: str,
    raw_response: str | None = None,
    error_class: str | None = None,
    error_message: str | None = None,
    prompt_tokens: int | None = None,
    completion_tokens: int | None = None,
) -> None:
    with conn:
        conn.execute(
            """
            INSERT INTO job_attempts(
                job_id, run_id, attempt_number, worker_token, started_at, finished_at,
                duration_seconds, outcome, error_class, error_message,
                prompt_tokens, completion_tokens, raw_response
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                job_id,
                run_id,
                attempt_number,
                worker_token,
                started_at,
                utc_now_iso(),
                round(duration_seconds, 4),
                outcome,
                error_class,
                error_message,
                prompt_tokens,
                completion_tokens,
                raw_response,
            ),
        )


def finish_job(
    conn: sqlite3.Connection, job_id: str, worker_token: str, validated_result: dict[str, Any]
) -> None:
    now = time.time()
    with conn:
        cur = conn.execute(
            """
            UPDATE jobs
            SET status = 'succeeded',
                result_json = ?,
                lease_until = NULL,
                last_error = NULL,
                error_class = NULL,
                updated_at = ?
            WHERE job_id = ? AND worker_token = ? AND status = 'running' AND lease_until >= ?
            """,
            (canonical_json(validated_result), utc_now_iso(), job_id, worker_token, now),
        )
        if cur.rowcount != 1:
            raise RuntimeError(f"Lost lease for job_id={job_id}; refusing to overwrite result")


def fail_job(
    conn: sqlite3.Connection,
    job_id: str,
    worker_token: str,
    error_class: str,
    message: str,
    retryable: bool = True,
) -> None:
    now = time.time()
    new_status = "retryable_failure" if retryable else "failed_terminal"
    with conn:
        cur = conn.execute(
            """
            UPDATE jobs
            SET status = ?,
                error_class = ?,
                last_error = ?,
                lease_until = NULL,
                updated_at = ?
            WHERE job_id = ? AND worker_token = ? AND status = 'running' AND lease_until >= ?
            """,
            (new_status, error_class, message, utc_now_iso(), job_id, worker_token, now),
        )
        if cur.rowcount != 1:
            raise RuntimeError(f"Lost lease for job_id={job_id}; refusing to update failure")


def supersede_job(
    conn: sqlite3.Connection, job_id: str, worker_token: str, reason: str
) -> None:
    now = time.time()
    with conn:
        cur = conn.execute(
            """
            UPDATE jobs
            SET status = 'superseded',
                last_error = ?,
                lease_until = NULL,
                updated_at = ?
            WHERE job_id = ? AND worker_token = ? AND status = 'running' AND lease_until >= ?
            """,
            (reason, utc_now_iso(), job_id, worker_token, now),
        )
        if cur.rowcount != 1:
            raise RuntimeError(f"Lost lease for job_id={job_id}; refusing to supersede")


def status_summary(conn: sqlite3.Connection, run_id: str) -> dict[str, int]:
    rows = conn.execute(
        "SELECT status, COUNT(*) AS n FROM jobs WHERE run_id = ? GROUP BY status", (run_id,)
    ).fetchall()
    counts = {
        "pending": 0,
        "running": 0,
        "succeeded": 0,
        "retryable_failure": 0,
        "failed_terminal": 0,
        "superseded": 0,
    }
    for r in rows:
        counts[r["status"]] = int(r["n"])
    counts["total"] = sum(counts.values())
    return counts


def backup_sqlite(src_conn: sqlite3.Connection, dst_path: Path) -> None:
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst_path.with_suffix(dst_path.suffix + ".tmp")
    if tmp.exists():
        tmp.unlink()
    dst_conn = sqlite3.connect(str(tmp))
    try:
        src_conn.backup(dst_conn)
        dst_conn.commit()
    finally:
        dst_conn.close()
    tmp.replace(dst_path)
