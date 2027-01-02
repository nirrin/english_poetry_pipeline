#!/usr/bin/env python3
"""WP2.6 / WP2.8 Crash-Safe LLM Assessment Runner.

Runs local or SSH-tunneled remote Ollama models on masked WP2 packets
(dev_20_masked.jsonl, audit_96_masked.jsonl, reread_16_masked.jsonl, etc.)
using the exact WP2.5 canonical schema, operational prompt, and validator.

Key guarantees:
- Strict body_only masking (never injects titles, authors, scanner hits, or glosses).
- Exact model manifest capture (digest, quantization, template, GPU, prompt/schema SHA-256).
- Refuses mixed runs on --resume if manifest differs.
- Strict context-budget guard: marks `context_exceeded`, never silently truncates.
- WP2.8 operational status taxonomy:
    not_attempted | runtime_failed | context_exceeded |
    parse_failed | schema_failed | evidence_failed | valid
- Fixed, separately logged retry policy:
    * <= 1 identical transient retry on runtime_failed
    * <= 1 structured syntax/schema/evidence repair retry (preserves original failure!)
- Sealed SQLite WAL/FULL ledger (0600 permissions); --status prints operational
  accounting ONLY and never exposes predictions while sealed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import signal
import socket
import sqlite3
import sys
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

import paramiko
import requests

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from wp2.lib.assessment_validator import (
    SCHEMA_PATH,
    load_annotation_schema,
    validate_assessment,
)

DEFAULT_PROMPT_PATH = REPO_ROOT / "wp2/protocol/operational_prompt_draft.txt"
DEFAULT_RUNS_DIR = REPO_ROOT / "wp2/work/model_runs"

OPERATIONAL_STATUSES = (
    "not_attempted",
    "runtime_failed",
    "context_exceeded",
    "parse_failed",
    "schema_failed",
    "evidence_failed",
    "valid",
)

STOP_REQUESTED = False


def _handle_sig(signum: int, frame: Any) -> None:
    global STOP_REQUESTED
    STOP_REQUESTED = True


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def sha256_json(obj: Any) -> str:
    canonical = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return sha256_text(canonical)


def load_env_creds(env_path: Path | None = None) -> tuple[str, str, str]:
    p = env_path or (REPO_ROOT / ".env")
    if not p.exists():
        raise FileNotFoundError(f"Missing .env credentials file at {p}")
    env = dict(
        line.strip().split("=", 1)
        for line in p.read_text(encoding="utf-8").splitlines()
        if "=" in line and not line.strip().startswith("#")
    )
    return env["IP"], env["USER"], env["PASSWORD"]


class SSHTunnel:
    """Lightweight Paramiko local TCP port forwarder to remote 127.0.0.1:11434."""

    def __init__(
        self,
        remote_host: str,
        username: str,
        password: str,
        remote_port: int = 11434,
        connect_timeout: int = 15,
    ) -> None:
        self.remote_host = remote_host
        self.username = username
        self.password = password
        self.remote_port = remote_port
        self.connect_timeout = connect_timeout
        self.client: paramiko.SSHClient | None = None
        self.server_sock: socket.socket | None = None
        self.local_port: int = 0
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def __enter__(self) -> "SSHTunnel":
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.client.connect(
            self.remote_host,
            username=self.username,
            password=self.password,
            timeout=self.connect_timeout,
        )
        self.server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_sock.bind(("127.0.0.1", 0))
        self.local_port = int(self.server_sock.getsockname()[1])
        self.server_sock.listen(8)
        self.server_sock.settimeout(1.0)
        self._thread = threading.Thread(target=self._accept_loop, daemon=True)
        self._thread.start()
        return self

    def exec_cmd(self, cmd: str, timeout: int = 15) -> str:
        assert self.client is not None
        _, out, _ = self.client.exec_command(cmd, timeout=timeout)
        return out.read().decode("utf-8", errors="replace").strip()

    def _accept_loop(self) -> None:
        assert self.server_sock is not None and self.client is not None
        transport = self.client.get_transport()
        while not self._stop.is_set():
            try:
                local_conn, _ = self.server_sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            try:
                assert transport is not None
                chan = transport.open_channel(
                    "direct-tcpip",
                    ("127.0.0.1", self.remote_port),
                    ("127.0.0.1", self.local_port),
                )
            except Exception:
                local_conn.close()
                continue
            threading.Thread(target=self._pipe, args=(local_conn, chan), daemon=True).start()
            threading.Thread(target=self._pipe, args=(chan, local_conn), daemon=True).start()

    @staticmethod
    def _pipe(src: Any, dst: Any) -> None:
        try:
            while True:
                data = src.recv(65536)
                if not data:
                    break
                dst.sendall(data)
        except Exception:
            pass
        finally:
            try:
                dst.shutdown(socket.SHUT_WR)
            except Exception:
                pass

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self._stop.set()
        if self.server_sock:
            try:
                self.server_sock.close()
            except Exception:
                pass
        if self.client:
            try:
                self.client.close()
            except Exception:
                pass


# ---------------------------------------------------------------------------
# Prompting, Token Budget & Parsing
# ---------------------------------------------------------------------------


def estimate_tokens(text: str, chars_per_token: float = 3.2) -> int:
    """Conservative upper-bound token estimate for English poetry + JSON instructions."""
    if not text:
        return 0
    return int(math.ceil(len(text) / chars_per_token))


def build_user_message(case: dict[str, Any]) -> str:
    """Build strictly masked body_only user message (no title/author/metadata)."""
    body = case["poem_body"]
    condition = case.get("input_condition", "body_only")
    if condition != "body_only":
        raise ValueError(
            f"Unsupported input_condition={condition!r} in baseline runner; expected 'body_only'."
        )
    return (
        'focal_family: "birds"\n'
        'input_condition: "body_only"\n'
        "poem_body:\n"
        "<<<POEM_BODY_START>>>\n"
        f"{body}\n"
        "<<<POEM_BODY_END>>>\n\n"
        "Assess the poem body above strictly according to the system instructions and return ONLY "
        "one valid JSON object matching annotation_schema.json. Omit `familiarity` (or set null). "
        "Every `evidence[].quote` MUST be an exact contiguous verbatim substring of poem_body."
    )


def build_repair_message(
    original_raw: str,
    operational_status: str,
    errors: list[str],
) -> str:
    """Structured syntax/schema/evidence repair prompt (no external hints or metadata)."""
    err_lines = "\n".join(f"- {e}" for e in errors[:25])
    snippet = original_raw[:6000]
    return (
        f"Your previous JSON output failed automated validation with status `{operational_status}`.\n"
        "Validation errors:\n"
        f"{err_lines}\n\n"
        "Fix ONLY the schema, applicability, or exact verbatim quotation errors while preserving "
        "your literary judgment from the supplied poem body. Do NOT invent text, titles, or metadata. "
        "Every `evidence[].quote` must be an exact contiguous verbatim substring copied from poem_body "
        "with enough surrounding words to match uniquely.\n"
        "Return ONLY the corrected JSON object.\n\n"
        "Previous output:\n"
        f"{snippet}"
    )


def extract_json_object(raw_text: str) -> tuple[dict[str, Any] | None, str | None]:
    """Parse strict JSON object (stripping accidental outer markdown fences if present)."""
    s = raw_text.strip()
    if s.startswith("```"):
        lines = s.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        s = "\n".join(lines).strip()
    try:
        obj = json.loads(s)
    except json.JSONDecodeError as exc:
        return None, f"JSONDecodeError: {exc}"
    if not isinstance(obj, dict):
        return None, f"Top-level JSON must be an object, got {type(obj).__name__}"
    return obj, None


def strip_null_offsets(record: dict[str, Any]) -> dict[str, Any]:
    """Ensure model-returned evidence items do not carry spurious offsets (resolver computes them)."""
    if isinstance(record.get("evidence"), list):
        cleaned_ev = []
        for item in record["evidence"]:
            if isinstance(item, dict):
                c = dict(item)
                if c.get("start") is None:
                    c.pop("start", None)
                if c.get("end") is None:
                    c.pop("end", None)
                cleaned_ev.append(c)
            else:
                cleaned_ev.append(item)
        out = dict(record)
        out["evidence"] = cleaned_ev
        return out
    return record


# ---------------------------------------------------------------------------
# SQLite WAL/FULL Sealed Ledger
# ---------------------------------------------------------------------------


def open_model_ledger(db_path: Path, busy_timeout_ms: int = 30000) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not db_path.exists()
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
            manifest_sha256 TEXT NOT NULL,
            manifest_json TEXT NOT NULL,
            sealed INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL,
            unsealed_at TEXT
        );

        CREATE TABLE IF NOT EXISTS model_jobs (
            job_id TEXT PRIMARY KEY,
            run_id TEXT NOT NULL,
            case_alias TEXT NOT NULL,
            case_order INTEGER NOT NULL,
            input_condition TEXT NOT NULL,
            body_sha256 TEXT NOT NULL,
            char_count INTEGER NOT NULL,
            est_prompt_tokens INTEGER NOT NULL,
            poem_body TEXT NOT NULL,
            first_attempt_status TEXT NOT NULL DEFAULT 'not_attempted',
            final_status TEXT NOT NULL DEFAULT 'not_attempted',
            selected_attempt_id INTEGER,
            attempt_count INTEGER NOT NULL DEFAULT 0,
            transient_retries INTEGER NOT NULL DEFAULT 0,
            repair_retries INTEGER NOT NULL DEFAULT 0,
            final_record_json TEXT,
            evidence_resolved_json TEXT,
            last_errors_json TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            UNIQUE(run_id, case_alias)
        );

        CREATE INDEX IF NOT EXISTS idx_model_jobs_run_status
            ON model_jobs(run_id, final_status, case_order);

        CREATE TABLE IF NOT EXISTS model_attempts (
            attempt_id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id TEXT NOT NULL,
            run_id TEXT NOT NULL,
            case_alias TEXT NOT NULL,
            attempt_number INTEGER NOT NULL,
            attempt_kind TEXT NOT NULL,
            worker_token TEXT NOT NULL,
            started_at TEXT NOT NULL,
            finished_at TEXT NOT NULL,
            duration_seconds REAL NOT NULL,
            operational_status TEXT NOT NULL,
            prompt_eval_count INTEGER,
            eval_count INTEGER,
            done_reason TEXT,
            raw_response TEXT,
            parsed_json TEXT,
            evidence_resolved_json TEXT,
            errors_json TEXT,
            FOREIGN KEY (job_id) REFERENCES model_jobs(job_id)
        );

        CREATE INDEX IF NOT EXISTS idx_model_attempts_job
            ON model_attempts(job_id, attempt_number);
        """
    )
    conn.commit()
    if is_new:
        try:
            os.chmod(db_path, 0o600)
        except OSError:
            pass
    return conn


def register_or_verify_manifest(
    conn: sqlite3.Connection,
    run_id: str,
    manifest: dict[str, Any],
    sealed: bool = True,
) -> str:
    m_hash = sha256_json(manifest)
    m_json = json.dumps(manifest, sort_keys=True, ensure_ascii=False, indent=2)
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
            "INSERT INTO run_manifests(run_id, manifest_sha256, manifest_json, sealed, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (run_id, m_hash, m_json, 1 if sealed else 0, utc_now_iso()),
        )
    return m_hash


def load_packet(packet_path: Path) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    for line in packet_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        obj = json.loads(line)
        if "poem_body" not in obj or "case_alias" not in obj:
            raise ValueError(f"Packet row missing required keys: {list(obj.keys())}")
        cases.append(obj)
    return cases


def enqueue_packet(
    conn: sqlite3.Connection,
    run_id: str,
    cases: list[dict[str, Any]],
    system_prompt: str,
) -> int:
    inserted = 0
    now = utc_now_iso()
    sys_tokens = estimate_tokens(system_prompt)
    with conn:
        for idx, c in enumerate(cases, start=1):
            alias = str(c["case_alias"])
            order = int(c.get("order", idx))
            cond = str(c.get("input_condition", "body_only"))
            body = str(c["poem_body"])
            body_sha = str(c.get("body_sha256") or sha256_text(body))
            user_msg = build_user_message(c)
            est_prompt = sys_tokens + estimate_tokens(user_msg)
            job_id = sha256_json({"run_id": run_id, "case_alias": alias, "body_sha256": body_sha})
            cur = conn.execute(
                """
                INSERT OR IGNORE INTO model_jobs(
                    job_id, run_id, case_alias, case_order, input_condition,
                    body_sha256, char_count, est_prompt_tokens, poem_body,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    job_id,
                    run_id,
                    alias,
                    order,
                    cond,
                    body_sha,
                    len(body),
                    est_prompt,
                    body,
                    now,
                    now,
                ),
            )
            inserted += cur.rowcount
    return inserted


# ---------------------------------------------------------------------------
# Ollama API Helpers
# ---------------------------------------------------------------------------


def probe_ollama_model(
    base_url: str,
    model: str,
    timeout: int = 15,
    tunnel: SSHTunnel | None = None,
) -> dict[str, Any]:
    tags_resp = requests.get(f"{base_url}/api/tags", timeout=timeout)
    tags_resp.raise_for_status()
    tags_data = tags_resp.json()
    available = {m["name"]: m for m in tags_data.get("models", [])}

    gpu_info = None
    if tunnel is not None:
        try:
            gpu_info = tunnel.exec_cmd(
                "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader"
            )
        except Exception:
            gpu_info = "unavailable"

    model_entry = available.get(model)
    show_data: dict[str, Any] = {}
    if model_entry is not None:
        show_resp = requests.post(
            f"{base_url}/api/show",
            json={"name": model},
            timeout=timeout,
        )
        show_resp.raise_for_status()
        show_data = show_resp.json()

    details = show_data.get("details", {}) if isinstance(show_data, dict) else {}
    return {
        "available_models": sorted(available.keys()),
        "model_found": model_entry is not None,
        "model_name": model,
        "model_digest": (model_entry or {}).get("digest"),
        "model_size_bytes": (model_entry or {}).get("size"),
        "parameter_size": details.get("parameter_size"),
        "quantization_level": details.get("quantization_level"),
        "family": details.get("family"),
        "template_sha256": sha256_text(show_data.get("template", "")) if show_data.get("template") else None,
        "gpu_info": gpu_info,
    }


def make_ollama_chat_caller(
    base_url: str,
    model: str,
    schema: dict[str, Any],
    *,
    num_ctx: int,
    num_predict: int,
    temperature: float,
    seed: int,
    connect_timeout: int = 15,
    request_timeout: int = 300,
    keep_alive: str = "30m",
) -> Callable[[list[dict[str, str]]], dict[str, Any]]:
    url = f"{base_url}/api/chat"

    def _call(messages: list[dict[str, str]]) -> dict[str, Any]:
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "format": schema,
            "keep_alive": keep_alive,
            "options": {
                "temperature": temperature,
                "num_ctx": int(num_ctx),
                "num_predict": int(num_predict),
                "seed": int(seed),
            },
        }
        resp = requests.post(url, json=payload, timeout=(connect_timeout, request_timeout))
        resp.raise_for_status()
        return resp.json()

    return _call


# ---------------------------------------------------------------------------
# Single-Case Execution with WP2.8 Retry & Repair Policy
# ---------------------------------------------------------------------------


def _record_attempt(
    conn: sqlite3.Connection,
    *,
    job_id: str,
    run_id: str,
    case_alias: str,
    attempt_number: int,
    attempt_kind: str,
    worker_token: str,
    started_at: str,
    finished_at: str,
    duration_seconds: float,
    operational_status: str,
    prompt_eval_count: int | None,
    eval_count: int | None,
    done_reason: str | None,
    raw_response: str | None,
    parsed_json: dict[str, Any] | None,
    evidence_resolved: list[dict[str, Any]] | None,
    errors: list[str],
) -> int:
    with conn:
        cur = conn.execute(
            """
            INSERT INTO model_attempts(
                job_id, run_id, case_alias, attempt_number, attempt_kind,
                worker_token, started_at, finished_at, duration_seconds,
                operational_status, prompt_eval_count, eval_count, done_reason,
                raw_response, parsed_json, evidence_resolved_json, errors_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                job_id,
                run_id,
                case_alias,
                attempt_number,
                attempt_kind,
                worker_token,
                started_at,
                finished_at,
                round(duration_seconds, 4),
                operational_status,
                prompt_eval_count,
                eval_count,
                done_reason,
                raw_response,
                json.dumps(parsed_json, ensure_ascii=False) if parsed_json is not None else None,
                json.dumps(evidence_resolved, ensure_ascii=False) if evidence_resolved is not None else None,
                json.dumps(errors, ensure_ascii=False),
            ),
        )
        return int(cur.lastrowid)


def _evaluate_raw_response(
    raw_text: str,
    body: str,
) -> tuple[str, dict[str, Any] | None, list[dict[str, Any]], list[str]]:
    parsed, parse_err = extract_json_object(raw_text)
    if parse_err is not None or parsed is None:
        return "parse_failed", None, [], [parse_err or "parse_failed"]

    cleaned = strip_null_offsets(parsed)
    val = validate_assessment(
        cleaned,
        body,
        assessor_type="llm",
        round_number=1,
        strict_evidence_resolution=True,
    )
    if val["valid"]:
        return "valid", cleaned, val["evidence_resolved"], []

    all_errors = list(val["schema_errors"]) + list(val["semantic_errors"])
    return val["run_status"], cleaned, val["evidence_resolved"], all_errors


def run_single_job(
    conn: sqlite3.Connection,
    job: sqlite3.Row,
    *,
    system_prompt: str,
    chat_fn: Callable[[list[dict[str, str]]], dict[str, Any]],
    num_ctx: int,
    reserve_output_tokens: int,
    worker_token: str,
    allow_transient_retry: bool = True,
    allow_syntax_repair: bool = True,
) -> str:
    """Execute one case job under WP2.8 context-guard and retry/repair rules."""
    job_id = str(job["job_id"])
    run_id = str(job["run_id"])
    alias = str(job["case_alias"])
    body = str(job["poem_body"])
    est_prompt_tokens = int(job["est_prompt_tokens"])

    user_msg = build_user_message({"poem_body": body, "input_condition": job["input_condition"]})
    base_messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_msg},
    ]

    attempt_num = int(job["attempt_count"])
    transient_retries = int(job["transient_retries"])
    repair_retries = int(job["repair_retries"])
    first_status = str(job["first_attempt_status"])

    # 1. Pre-flight context budget guard (never silently truncate)
    max_prompt_budget = int(num_ctx) - int(reserve_output_tokens)
    if max_prompt_budget <= 0 or est_prompt_tokens > max_prompt_budget:
        attempt_num += 1
        now = utc_now_iso()
        err = [
            f"Pre-flight context_exceeded: est_prompt_tokens={est_prompt_tokens} "
            f"> max_prompt_budget={max_prompt_budget} (num_ctx={num_ctx}, reserve={reserve_output_tokens})"
        ]
        att_id = _record_attempt(
            conn,
            job_id=job_id,
            run_id=run_id,
            case_alias=alias,
            attempt_number=attempt_num,
            attempt_kind="primary",
            worker_token=worker_token,
            started_at=now,
            finished_at=now,
            duration_seconds=0.0,
            operational_status="context_exceeded",
            prompt_eval_count=None,
            eval_count=None,
            done_reason="preflight_context_exceeded",
            raw_response=None,
            parsed_json=None,
            evidence_resolved=None,
            errors=err,
        )
        if first_status == "not_attempted":
            first_status = "context_exceeded"
        with conn:
            conn.execute(
                """
                UPDATE model_jobs
                SET first_attempt_status = ?, final_status = 'context_exceeded',
                    selected_attempt_id = ?, attempt_count = ?,
                    last_errors_json = ?, updated_at = ?
                WHERE job_id = ?
                """,
                (first_status, att_id, attempt_num, json.dumps(err), now, job_id),
            )
        return "context_exceeded"

    def _invoke(messages: list[dict[str, str]], kind: str) -> tuple[int, str, str | None, dict[str, Any] | None, list[dict[str, Any]], list[str]]:
        nonlocal attempt_num
        attempt_num += 1
        started_iso = utc_now_iso()
        t0 = time.monotonic()
        try:
            resp = chat_fn(messages)
        except Exception as exc:
            dur = time.monotonic() - t0
            fin_iso = utc_now_iso()
            err = [f"{type(exc).__name__}: {exc}"]
            att_id = _record_attempt(
                conn,
                job_id=job_id,
                run_id=run_id,
                case_alias=alias,
                attempt_number=attempt_num,
                attempt_kind=kind,
                worker_token=worker_token,
                started_at=started_iso,
                finished_at=fin_iso,
                duration_seconds=dur,
                operational_status="runtime_failed",
                prompt_eval_count=None,
                eval_count=None,
                done_reason="exception",
                raw_response=None,
                parsed_json=None,
                evidence_resolved=None,
                errors=err,
            )
            return att_id, "runtime_failed", None, None, [], err

        dur = time.monotonic() - t0
        fin_iso = utc_now_iso()
        prompt_tok = resp.get("prompt_eval_count")
        eval_tok = resp.get("eval_count")
        done_reason = resp.get("done_reason")
        raw_text = ((resp.get("message") or {}).get("content")) or ""

        # Post-flight context check: if actual prompt + output hit num_ctx or output truncated by length
        if isinstance(prompt_tok, int) and prompt_tok >= num_ctx:
            err = [f"Post-flight context_exceeded: prompt_eval_count={prompt_tok} >= num_ctx={num_ctx}"]
            att_id = _record_attempt(
                conn,
                job_id=job_id,
                run_id=run_id,
                case_alias=alias,
                attempt_number=attempt_num,
                attempt_kind=kind,
                worker_token=worker_token,
                started_at=started_iso,
                finished_at=fin_iso,
                duration_seconds=dur,
                operational_status="context_exceeded",
                prompt_eval_count=prompt_tok,
                eval_count=eval_tok,
                done_reason=done_reason,
                raw_response=raw_text,
                parsed_json=None,
                evidence_resolved=None,
                errors=err,
            )
            return att_id, "context_exceeded", raw_text, None, [], err

        status, parsed, ev_res, errs = _evaluate_raw_response(raw_text, body)
        att_id = _record_attempt(
            conn,
            job_id=job_id,
            run_id=run_id,
            case_alias=alias,
            attempt_number=attempt_num,
            attempt_kind=kind,
            worker_token=worker_token,
            started_at=started_iso,
            finished_at=fin_iso,
            duration_seconds=dur,
            operational_status=status,
            prompt_eval_count=prompt_tok,
            eval_count=eval_tok,
            done_reason=done_reason,
            raw_response=raw_text,
            parsed_json=parsed,
            evidence_resolved=ev_res,
            errors=errs,
        )
        return att_id, status, raw_text, parsed, ev_res, errs

    # 2. Primary attempt
    att_id, status, raw_text, parsed, ev_res, errs = _invoke(base_messages, "primary")
    if first_status == "not_attempted":
        first_status = status

    # 3. At most 1 identical transient retry on runtime_failed
    if status == "runtime_failed" and allow_transient_retry and transient_retries < 1:
        transient_retries += 1
        att_id, status, raw_text, parsed, ev_res, errs = _invoke(base_messages, "transient_retry")

    # 4. At most 1 structured repair attempt on parse_failed / schema_failed / evidence_failed
    if (
        status in ("parse_failed", "schema_failed", "evidence_failed")
        and allow_syntax_repair
        and repair_retries < 1
        and raw_text is not None
    ):
        repair_retries += 1
        repair_messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_msg},
            {"role": "assistant", "content": raw_text},
            {"role": "user", "content": build_repair_message(raw_text, status, errs)},
        ]
        # Only run repair if repair conversation still fits in context budget
        repair_est = sum(estimate_tokens(m["content"]) for m in repair_messages)
        if repair_est <= max_prompt_budget:
            r_att_id, r_status, _r_raw, r_parsed, r_ev_res, r_errs = _invoke(
                repair_messages, "syntax_repair"
            )
            att_id, status, parsed, ev_res, errs = r_att_id, r_status, r_parsed, r_ev_res, r_errs

    now = utc_now_iso()
    with conn:
        conn.execute(
            """
            UPDATE model_jobs
            SET first_attempt_status = ?,
                final_status = ?,
                selected_attempt_id = ?,
                attempt_count = ?,
                transient_retries = ?,
                repair_retries = ?,
                final_record_json = ?,
                evidence_resolved_json = ?,
                last_errors_json = ?,
                updated_at = ?
            WHERE job_id = ?
            """,
            (
                first_status,
                status,
                att_id,
                attempt_num,
                transient_retries,
                repair_retries,
                json.dumps(parsed, ensure_ascii=False) if status == "valid" and parsed is not None else None,
                json.dumps(ev_res, ensure_ascii=False) if ev_res else None,
                json.dumps(errs, ensure_ascii=False),
                now,
                job_id,
            ),
        )
    return status


# ---------------------------------------------------------------------------
# Operational Accounting (Safe While Sealed!) & Unsealed Export
# ---------------------------------------------------------------------------


def summarize_ledger(conn: sqlite3.Connection, run_id: str) -> dict[str, Any]:
    """Return aggregate operational coverage ONLY (never leaks literary judgments)."""
    mrow = conn.execute(
        "SELECT manifest_sha256, sealed, created_at, unsealed_at FROM run_manifests WHERE run_id = ?",
        (run_id,),
    ).fetchone()
    if mrow is None:
        raise ValueError(f"Unknown run_id={run_id!r}")

    final_counts = {s: 0 for s in OPERATIONAL_STATUSES}
    first_counts = {s: 0 for s in OPERATIONAL_STATUSES}
    total = 0
    for r in conn.execute(
        "SELECT first_attempt_status, final_status FROM model_jobs WHERE run_id = ?", (run_id,)
    ):
        total += 1
        first_counts[r["first_attempt_status"]] = first_counts.get(r["first_attempt_status"], 0) + 1
        final_counts[r["final_status"]] = final_counts.get(r["final_status"], 0) + 1

    att_stats = conn.execute(
        """
        SELECT COUNT(*) AS n_attempts,
               SUM(CASE WHEN attempt_kind='transient_retry' THEN 1 ELSE 0 END) AS n_transient_retries,
               SUM(CASE WHEN attempt_kind='syntax_repair' THEN 1 ELSE 0 END) AS n_repair_retries,
               ROUND(SUM(duration_seconds), 2) AS total_seconds,
               ROUND(AVG(duration_seconds), 2) AS mean_seconds,
               SUM(COALESCE(prompt_eval_count, 0)) AS total_prompt_tokens,
               SUM(COALESCE(eval_count, 0)) AS total_completion_tokens
        FROM model_attempts WHERE run_id = ?
        """,
        (run_id,),
    ).fetchone()

    return {
        "run_id": run_id,
        "manifest_sha256": mrow["manifest_sha256"],
        "sealed": bool(mrow["sealed"]),
        "created_at": mrow["created_at"],
        "unsealed_at": mrow["unsealed_at"],
        "intended_cases": total,
        "first_attempt_status_counts": first_counts,
        "final_status_counts": final_counts,
        "attempts_total": int(att_stats["n_attempts"] or 0),
        "transient_retries": int(att_stats["n_transient_retries"] or 0),
        "syntax_repairs": int(att_stats["n_repair_retries"] or 0),
        "total_duration_seconds": float(att_stats["total_seconds"] or 0.0),
        "mean_attempt_seconds": float(att_stats["mean_seconds"] or 0.0),
        "total_prompt_tokens": int(att_stats["total_prompt_tokens"] or 0),
        "total_completion_tokens": int(att_stats["total_completion_tokens"] or 0),
    }


def export_run(conn: sqlite3.Connection, run_id: str, out_dir: Path, force_unseal: bool = False) -> Path:
    """Export predictions + coverage report ONLY after explicit unseal."""
    mrow = conn.execute(
        "SELECT manifest_json, sealed FROM run_manifests WHERE run_id = ?", (run_id,)
    ).fetchone()
    if mrow is None:
        raise ValueError(f"Unknown run_id={run_id!r}")
    if mrow["sealed"] and not force_unseal:
        raise RuntimeError(
            f"Run {run_id!r} is SEALED to protect blind human reading. "
            "Pass --unseal ONLY after human reading for this packet is locked."
        )
    if mrow["sealed"] and force_unseal:
        with conn:
            conn.execute(
                "UPDATE run_manifests SET sealed = 0, unsealed_at = ? WHERE run_id = ?",
                (utc_now_iso(), run_id),
            )

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{run_id}_manifest.json").write_text(mrow["manifest_json"], encoding="utf-8")
    summary = summarize_ledger(conn, run_id)
    (out_dir / f"{run_id}_coverage_report.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    jsonl_path = out_dir / f"{run_id}_predictions.jsonl"
    with jsonl_path.open("w", encoding="utf-8") as fh:
        for row in conn.execute(
            """
            SELECT case_alias, case_order, input_condition, body_sha256,
                   first_attempt_status, final_status, selected_attempt_id,
                   attempt_count, transient_retries, repair_retries,
                   final_record_json, evidence_resolved_json, last_errors_json
            FROM model_jobs
            WHERE run_id = ?
            ORDER BY case_order ASC
            """,
            (run_id,),
        ):
            rec = {
                "run_id": run_id,
                "case_alias": row["case_alias"],
                "case_order": row["case_order"],
                "input_condition": row["input_condition"],
                "body_sha256": row["body_sha256"],
                "first_attempt_status": row["first_attempt_status"],
                "final_status": row["final_status"],
                "selected_attempt_id": row["selected_attempt_id"],
                "attempt_count": row["attempt_count"],
                "transient_retries": row["transient_retries"],
                "repair_retries": row["repair_retries"],
                "record": json.loads(row["final_record_json"]) if row["final_record_json"] else None,
                "evidence_resolved": json.loads(row["evidence_resolved_json"]) if row["evidence_resolved_json"] else [],
                "last_errors": json.loads(row["last_errors_json"]) if row["last_errors_json"] else [],
            }
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return jsonl_path


# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------


def main() -> None:
    signal.signal(signal.SIGINT, _handle_sig)
    signal.signal(signal.SIGTERM, _handle_sig)

    ap = argparse.ArgumentParser(description="WP2.6/WP2.8 Crash-Safe Sealed LLM Assessment Runner")
    ap.add_argument("--packet", type=Path, help="Path to masked JSONL packet (e.g. wp2/work/development/dev_20_masked.jsonl)")
    ap.add_argument("--prompt", type=Path, default=DEFAULT_PROMPT_PATH, help="Path to operational prompt text")
    ap.add_argument("--model", default="qwen2.5:14b", help="Ollama model tag")
    ap.add_argument("--run-id", default="", help="Unique run identifier (required unless --probe-only)")
    ap.add_argument("--db", type=Path, help="Path to SQLite ledger (default: wp2/work/model_runs/<run_id>.sqlite)")
    ap.add_argument("--endpoint", default="ssh", help="'ssh' (tunnel via .env to 11434) or HTTP base URL (e.g. http://127.0.0.1:11434)")
    ap.add_argument("--num-ctx", type=int, default=8192, help="Context window tokens")
    ap.add_argument("--num-predict", type=int, default=2048, help="Max output tokens")
    ap.add_argument("--reserve-output-tokens", type=int, default=2048, help="Reserved output budget for pre-flight context check")
    ap.add_argument("--temperature", type=float, default=0.0, help="Decoding temperature")
    ap.add_argument("--seed", type=int, default=20261231, help="Decoding seed")
    ap.add_argument("--request-timeout", type=int, default=300, help="Per-request HTTP timeout in seconds")
    ap.add_argument("--no-transient-retry", action="store_true", help="Disable transient runtime retry")
    ap.add_argument("--no-syntax-repair", action="store_true", help="Disable structured syntax/schema/evidence repair retry")
    ap.add_argument("--limit", type=int, default=0, help="Optional cap on cases processed in this invocation")
    ap.add_argument("--probe-only", action="store_true", help="Probe Ollama host, GPU, and installed models, then exit")
    ap.add_argument("--status", action="store_true", help="Print operational accounting ONLY (safe while sealed)")
    ap.add_argument("--export-dir", type=Path, help="Export predictions/coverage JSONL (requires --unseal if sealed)")
    ap.add_argument("--unseal", action="store_true", help="Explicitly unseal run during --export-dir (ONLY after human lock)")
    args = ap.parse_args()

    # Status or export mode (offline, no Ollama connection needed)
    if args.status or args.export_dir:
        if not args.run_id:
            ap.error("--run-id is required for --status or --export-dir")
        db_path = args.db or (DEFAULT_RUNS_DIR / f"{args.run_id}.sqlite")
        conn = open_model_ledger(db_path)
        try:
            if args.status:
                print(json.dumps(summarize_ledger(conn, args.run_id), indent=2))
            if args.export_dir:
                out = export_run(conn, args.run_id, args.export_dir, force_unseal=args.unseal)
                print(f"Exported unsealed predictions to {out}")
        finally:
            conn.close()
        return

    def _run_with_endpoint(base_url: str, tunnel: SSHTunnel | None) -> None:
        probe = probe_ollama_model(base_url, args.model, tunnel=tunnel)
        if args.probe_only:
            print(json.dumps(probe, indent=2))
            return

        if not probe["model_found"]:
            raise RuntimeError(
                f"Model {args.model!r} not installed on Ollama host. Available: {probe['available_models']}"
            )
        if not args.packet or not args.run_id:
            ap.error("--packet and --run-id are required for inference runs")

        prompt_text = args.prompt.read_text(encoding="utf-8")
        schema = load_annotation_schema()
        cases = load_packet(args.packet)

        manifest = {
            "run_id": args.run_id,
            "packet_path": str(args.packet),
            "packet_sha256": sha256_bytes(args.packet.read_bytes()),
            "packet_cases": len(cases),
            "prompt_path": str(args.prompt),
            "prompt_sha256": sha256_text(prompt_text),
            "schema_path": str(SCHEMA_PATH),
            "schema_sha256": sha256_bytes(SCHEMA_PATH.read_bytes()),
            "model": args.model,
            "model_digest": probe["model_digest"],
            "parameter_size": probe["parameter_size"],
            "quantization_level": probe["quantization_level"],
            "template_sha256": probe["template_sha256"],
            "gpu_info": probe["gpu_info"],
            "backend": "ollama",
            "decoding": {
                "temperature": args.temperature,
                "seed": args.seed,
                "num_ctx": args.num_ctx,
                "num_predict": args.num_predict,
                "reserve_output_tokens": args.reserve_output_tokens,
            },
            "retry_policy": {
                "allow_transient_retry": not args.no_transient_retry,
                "allow_syntax_repair": not args.no_syntax_repair,
            },
        }

        db_path = args.db or (DEFAULT_RUNS_DIR / f"{args.run_id}.sqlite")
        conn = open_model_ledger(db_path)
        try:
            register_or_verify_manifest(conn, args.run_id, manifest, sealed=True)
            enqueue_packet(conn, args.run_id, cases, prompt_text)

            chat_fn = make_ollama_chat_caller(
                base_url,
                args.model,
                schema,
                num_ctx=args.num_ctx,
                num_predict=args.num_predict,
                temperature=args.temperature,
                seed=args.seed,
                request_timeout=args.request_timeout,
            )

            worker_token = f"w-{uuid.uuid4().hex[:10]}"
            pending = conn.execute(
                """
                SELECT * FROM model_jobs
                WHERE run_id = ? AND final_status = 'not_attempted'
                ORDER BY case_order ASC
                """,
                (args.run_id,),
            ).fetchall()

            processed = 0
            for job in pending:
                if STOP_REQUESTED:
                    print("Stop signal received; exiting cleanly after committed case.", flush=True)
                    break
                if args.limit and processed >= args.limit:
                    break
                t0 = time.monotonic()
                status = run_single_job(
                    conn,
                    job,
                    system_prompt=prompt_text,
                    chat_fn=chat_fn,
                    num_ctx=args.num_ctx,
                    reserve_output_tokens=args.reserve_output_tokens,
                    worker_token=worker_token,
                    allow_transient_retry=not args.no_transient_retry,
                    allow_syntax_repair=not args.no_syntax_repair,
                )
                processed += 1
                print(
                    f"[{processed}/{len(pending)}] {job['case_alias']}: "
                    f"operational_status={status} ({time.monotonic() - t0:.1f}s) [SEALED]",
                    flush=True,
                )

            print(json.dumps(summarize_ledger(conn, args.run_id), indent=2))
        finally:
            conn.close()

    if args.endpoint == "ssh":
        ip, user, pwd = load_env_creds()
        with SSHTunnel(ip, user, pwd) as tunnel:
            _run_with_endpoint(f"http://127.0.0.1:{tunnel.local_port}", tunnel)
    else:
        _run_with_endpoint(args.endpoint.rstrip("/"), None)


if __name__ == "__main__":
    main()
