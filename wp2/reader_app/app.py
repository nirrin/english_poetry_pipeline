#!/usr/bin/env python3
"""WP2.4 Standalone Avian Reader Workbench (local-only, body_only masked, SQLite WAL/FULL immutable locks).

Leaves legacy three-family reader_app/ completely untouched.
Uses canonical WP2.5 annotation_schema.json and wp2/lib/assessment_validator.py for server-side validation.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import os
import sqlite3
import sys
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

APP_ROOT = Path(__file__).resolve().parent
REPO_ROOT = APP_ROOT.parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from wp2.lib.assessment_validator import (
    FRAME_DISPLAY_LABELS,
    SCHEMA_PATH,
    load_annotation_schema,
    validate_assessment,
)
from wp2.scanner.lib.tokenizer import compute_line_stanza_structure, span_to_line_stanza_ids

UTC = dt.timezone.utc
SPEC = json.loads((APP_ROOT / "assessment_spec.json").read_text(encoding="utf-8"))
FORM_VERSION = SPEC["form_version"]
PROTOCOL_ID = SPEC["protocol_id"]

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


def utc_now() -> str:
    return dt.datetime.now(UTC).replace(microsecond=0).isoformat()


def sha256_bytes(data: bytes | str) -> str:
    b = data if isinstance(data, bytes) else data.encode("utf-8")
    return hashlib.sha256(b).hexdigest()


def canonical(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def spec_artifacts_hashes() -> dict[str, str]:
    out = {name: sha256_bytes((APP_ROOT / name).read_bytes()) for name in SPEC["hashed_release_artifacts"]}
    out["annotation_schema.json"] = sha256_bytes(SCHEMA_PATH.read_bytes())
    return out


def spec_bundle_hash() -> str:
    return sha256_bytes(canonical(spec_artifacts_hashes()))


def open_db(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(path), timeout=20)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=FULL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA busy_timeout=20000")
    return conn


DB_SCHEMA = """
CREATE TABLE meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE cases (
    case_alias TEXT PRIMARY KEY,
    round_number INTEGER NOT NULL CHECK(round_number IN (1, 2)),
    round_id TEXT NOT NULL,
    position INTEGER NOT NULL,
    packet_version TEXT NOT NULL,
    input_condition TEXT NOT NULL CHECK(input_condition = 'body_only'),
    poem_body TEXT NOT NULL,
    body_sha256 TEXT NOT NULL,
    line_count INTEGER NOT NULL,
    char_count INTEGER NOT NULL,
    UNIQUE(round_number, position)
);

CREATE TABLE assessments (
    case_alias TEXT PRIMARY KEY REFERENCES cases(case_alias),
    round_number INTEGER NOT NULL CHECK(round_number IN (1, 2)),
    draft_json TEXT NOT NULL DEFAULT '{}',
    revision INTEGER NOT NULL DEFAULT 0,
    active_seconds INTEGER NOT NULL DEFAULT 0,
    locked_at TEXT,
    lock_hash TEXT,
    updated_at TEXT
);

CREATE TABLE amendments (
    amendment_id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_alias TEXT NOT NULL REFERENCES assessments(case_alias),
    original_lock_hash TEXT NOT NULL,
    amended_json TEXT NOT NULL,
    amendment_reason TEXT NOT NULL,
    amended_at TEXT NOT NULL,
    amendment_hash TEXT NOT NULL
);

CREATE TABLE session_events (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_alias TEXT REFERENCES cases(case_alias),
    at TEXT NOT NULL,
    kind TEXT NOT NULL,
    seconds INTEGER NOT NULL DEFAULT 0,
    step INTEGER,
    detail TEXT
);

CREATE TABLE round_seals (
    round_number INTEGER PRIMARY KEY CHECK(round_number IN (1, 2)),
    sealed_at TEXT NOT NULL,
    seal_hash TEXT NOT NULL
);

CREATE TRIGGER immutable_locked_assessment
BEFORE UPDATE ON assessments
WHEN OLD.locked_at IS NOT NULL
BEGIN
    SELECT RAISE(ABORT, 'Locked assessment is immutable; log a separate amendment instead');
END;

CREATE TRIGGER no_delete_assessment
BEFORE DELETE ON assessments
BEGIN
    SELECT RAISE(ABORT, 'Cannot delete assessment');
END;

CREATE TRIGGER immutable_cases
BEFORE UPDATE ON cases
BEGIN
    SELECT RAISE(ABORT, 'Frozen case cannot be modified');
END;

CREATE TRIGGER no_delete_cases
BEFORE DELETE ON cases
BEGIN
    SELECT RAISE(ABORT, 'Frozen case cannot be deleted');
END;

CREATE TRIGGER immutable_round_seals
BEFORE UPDATE ON round_seals
BEGIN
    SELECT RAISE(ABORT, 'Sealed round cannot be modified');
END;
"""


def get_meta(conn: sqlite3.Connection, key: str) -> str:
    row = conn.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
    if row is None:
        raise KeyError(f"Missing meta key: {key}")
    return str(row["value"])


def get_workflow_state(conn: sqlite3.Connection, now_dt: dt.datetime | None = None) -> dict[str, Any]:
    clock = now_dt or dt.datetime.now(UTC)
    seals = {int(r["round_number"]): dict(r) for r in conn.execute("SELECT * FROM round_seals")}
    has_r2 = conn.execute("SELECT COUNT(*) FROM cases WHERE round_number = 2").fetchone()[0] > 0
    totals = {
        int(r["round_number"]): int(r["n"])
        for r in conn.execute("SELECT round_number, COUNT(*) AS n FROM cases GROUP BY round_number")
    }
    locked = {
        int(r["round_number"]): int(r["n"])
        for r in conn.execute(
            "SELECT round_number, COUNT(*) AS n FROM assessments WHERE locked_at IS NOT NULL GROUP BY round_number"
        )
    }
    delay_sec = int(get_meta(conn, "delay_seconds"))
    unlock_at = None
    if 1 not in seals:
        stage = "round1"
        active_round = 1
    elif not has_r2 or 2 in seals:
        stage = "complete"
        active_round = None
    else:
        unlock_dt = dt.datetime.fromisoformat(seals[1]["sealed_at"]) + dt.timedelta(seconds=delay_sec)
        unlock_at = unlock_dt.isoformat()
        if clock < unlock_dt:
            stage = "waiting_delay"
            active_round = None
        else:
            stage = "round2"
            active_round = 2

    return {
        "mode": get_meta(conn, "mode"),
        "protocol_id": get_meta(conn, "protocol_id"),
        "form_version": get_meta(conn, "form_version"),
        "stage": stage,
        "active_round": active_round,
        "has_round2": has_r2,
        "round1_total": totals.get(1, 0),
        "round1_locked": locked.get(1, 0),
        "round2_total": totals.get(2, 0),
        "round2_locked": locked.get(2, 0),
        "round1_sealed_at": seals.get(1, {}).get("sealed_at"),
        "round2_unlock_at": unlock_at,
        "round2_sealed_at": seals.get(2, {}).get("sealed_at"),
        "server_now": clock.isoformat(),
    }


def _load_masked_packet_jsonl(path: Path) -> list[dict[str, Any]]:
    records = []
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not raw.strip():
            continue
        obj = json.loads(raw)
        if set(obj.keys()) != ALLOWED_PACKET_KEYS:
            raise ValueError(f"{path.name} line {lineno}: forbidden or missing keys {set(obj.keys()) ^ ALLOWED_PACKET_KEYS}")
        if obj["input_condition"] != "body_only":
            raise ValueError(f"{path.name} line {lineno}: expected body_only")
        if sha256_bytes(obj["poem_body"]) != obj["body_sha256"]:
            raise ValueError(f"{path.name} line {lineno}: body_sha256 mismatch")
        records.append(obj)
    if not records:
        raise ValueError(f"Empty packet file: {path}")
    return records


def init_db_from_cases(
    db_path: Path,
    round1_records: list[dict[str, Any]],
    *,
    mode: str,
    source_desc: str,
    round2_records: list[dict[str, Any]] | None = None,
    delay_seconds: int = 14 * 86400,
) -> None:
    if db_path.exists():
        raise FileExistsError(f"Database already exists (never overwrite): {db_path}")
    db_path.parent.mkdir(parents=True, exist_ok=True)
    os.chmod(db_path.parent, 0o700)

    conn = open_db(db_path)
    try:
        conn.executescript(DB_SCHEMA)
        codebook_sha = sha256_bytes((REPO_ROOT / "wp2/protocol/avian_codebook_draft.md").read_bytes())
        meta_rows = {
            "mode": mode,
            "protocol_id": PROTOCOL_ID,
            "form_version": FORM_VERSION,
            "codebook_version": SPEC["codebook_version"],
            "codebook_sha256": codebook_sha,
            "schema_sha256": sha256_bytes(SCHEMA_PATH.read_bytes()),
            "spec_bundle_hash": spec_bundle_hash(),
            "source_desc": source_desc,
            "delay_seconds": str(delay_seconds),
            "created_at": utc_now(),
        }
        with conn:
            for k, v in meta_rows.items():
                conn.execute("INSERT INTO meta(key, value) VALUES (?, ?)", (k, v))
            for rec in round1_records:
                conn.execute(
                    "INSERT INTO cases VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (
                        rec["case_alias"],
                        1,
                        rec["round_id"],
                        int(rec["order"]),
                        rec["packet_version"],
                        rec["input_condition"],
                        rec["poem_body"],
                        rec["body_sha256"],
                        int(rec["line_count"]),
                        int(rec["char_count"]),
                    ),
                )
                conn.execute("INSERT INTO assessments(case_alias, round_number) VALUES (?, 1)", (rec["case_alias"],))
            for rec in (round2_records or []):
                conn.execute(
                    "INSERT INTO cases VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (
                        rec["case_alias"],
                        2,
                        rec["round_id"],
                        int(rec["order"]),
                        rec["packet_version"],
                        rec["input_condition"],
                        rec["poem_body"],
                        rec["body_sha256"],
                        int(rec["line_count"]),
                        int(rec["char_count"]),
                    ),
                )
                conn.execute("INSERT INTO assessments(case_alias, round_number) VALUES (?, 2)", (rec["case_alias"],))
    finally:
        conn.close()
    os.chmod(db_path, 0o600)


def load_synthetic_practice_records() -> list[dict[str, Any]]:
    """Load S01-S30 (with S11A/S11B) strictly as body_only masked practice cases."""
    prac = json.loads((REPO_ROOT / "wp2/protocol/synthetic_practice_cases.json").read_text(encoding="utf-8"))
    out = []
    for idx, c in enumerate(prac["numbered_cases"], start=1):
        body = c["baseline_body_text"]
        out.append(
            {
                "packet_version": "synthetic_practice_v0.4",
                "round_id": "practice_synthetic",
                "case_alias": f"PRAC-{c['case_id']}",
                "order": idx,
                "input_condition": "body_only",
                "poem_body": body,
                "body_sha256": sha256_bytes(body),
                "line_count": len(body.splitlines()),
                "char_count": len(body),
            }
        )
    return out


def validate_draft_shape(draft: dict[str, Any], body: str) -> None:
    """Lightweight integrity check for partial in-progress drafts (allows incomplete fields, verifies any provided spans)."""
    if not isinstance(draft, dict):
        raise ValueError("Draft must be a JSON object")
    if len(canonical(draft).encode("utf-8")) > 300_000:
        raise ValueError("Draft exceeds 300 KB limit")
    for ev in draft.get("evidence", []):
        if not isinstance(ev, dict):
            raise ValueError("Invalid evidence entry")
        s, e, q = ev.get("start"), ev.get("end"), ev.get("quote")
        if isinstance(s, int) and isinstance(e, int):
            if not (0 <= s < e <= len(body)) or body[s:e] != q:
                raise ValueError(f"Evidence {ev.get('id')} does not match frozen poem body at [{s}:{e}]")


def save_draft(
    conn: sqlite3.Connection,
    case_alias: str,
    draft: dict[str, Any],
    revision: int,
    active_seconds_delta: int,
    step: int,
    now_dt: dt.datetime | None = None,
) -> dict[str, Any]:
    st = get_workflow_state(conn, now_dt)
    row = conn.execute(
        "SELECT a.*, c.poem_body FROM assessments a JOIN cases c ON c.case_alias = a.case_alias WHERE a.case_alias = ?",
        (case_alias,),
    ).fetchone()
    if row is None or int(row["round_number"]) != st["active_round"]:
        raise PermissionError("Case is not available in the active round")
    if row["locked_at"] is not None:
        raise PermissionError("Assessment is locked and immutable")
    if int(row["revision"]) != int(revision):
        raise RuntimeError("Stale draft revision; reload case before saving")
    if not (isinstance(active_seconds_delta, int) and 0 <= active_seconds_delta <= 86400):
        raise ValueError("Invalid active_seconds increment")

    validate_draft_shape(draft, row["poem_body"])
    ts = utc_now()
    new_rev = int(row["revision"]) + 1
    new_sec = int(row["active_seconds"]) + active_seconds_delta
    with conn:
        conn.execute(
            "UPDATE assessments SET draft_json = ?, revision = ?, active_seconds = ?, updated_at = ? WHERE case_alias = ?",
            (canonical(draft), new_rev, new_sec, ts, case_alias),
        )
        conn.execute(
            "INSERT INTO session_events(case_alias, at, kind, seconds, step, detail) VALUES (?, ?, 'save', ?, ?, '')",
            (case_alias, ts, active_seconds_delta, step),
        )
    return {"revision": new_rev, "active_seconds": new_sec, "updated_at": ts}


def lock_assessment(
    conn: sqlite3.Connection,
    case_alias: str,
    assessment: dict[str, Any],
    revision: int,
    active_seconds_delta: int,
    now_dt: dt.datetime | None = None,
) -> dict[str, Any]:
    st = get_workflow_state(conn, now_dt)
    row = conn.execute(
        "SELECT a.*, c.poem_body, c.body_sha256, c.packet_version, c.round_id "
        "FROM assessments a JOIN cases c ON c.case_alias = a.case_alias WHERE a.case_alias = ?",
        (case_alias,),
    ).fetchone()
    if row is None or int(row["round_number"]) != st["active_round"]:
        raise PermissionError("Case is not available in the active round")
    if row["locked_at"] is not None:
        raise PermissionError("Assessment is already locked and immutable")
    if int(row["revision"]) != int(revision):
        raise RuntimeError("Stale draft revision; reload case before locking")
    if not (isinstance(active_seconds_delta, int) and 0 <= active_seconds_delta <= 86400):
        raise ValueError("Invalid active_seconds increment")

    # Full WP2.5 schema + semantic + verbatim offset validation
    res = validate_assessment(
        assessment,
        row["poem_body"],
        assessor_type="human",
        round_number=int(row["round_number"]),
        strict_evidence_resolution=True,
    )
    if not res["valid"]:
        return {
            "locked": False,
            "errors": res["schema_errors"] + res["semantic_errors"],
        }

    ts = utc_now()
    new_rev = int(row["revision"]) + 1
    total_sec = int(row["active_seconds"]) + active_seconds_delta
    lock_payload = {
        "case_alias": case_alias,
        "round_number": int(row["round_number"]),
        "round_id": row["round_id"],
        "packet_version": row["packet_version"],
        "body_sha256": row["body_sha256"],
        "protocol_id": get_meta(conn, "protocol_id"),
        "form_version": get_meta(conn, "form_version"),
        "codebook_sha256": get_meta(conn, "codebook_sha256"),
        "schema_sha256": get_meta(conn, "schema_sha256"),
        "assessment": assessment,
        "locked_at": ts,
        "active_seconds": total_sec,
    }
    lock_hash = sha256_bytes(canonical(lock_payload))

    with conn:
        conn.execute(
            "UPDATE assessments SET draft_json = ?, revision = ?, active_seconds = ?, locked_at = ?, lock_hash = ?, updated_at = ? "
            "WHERE case_alias = ?",
            (canonical(assessment), new_rev, total_sec, ts, lock_hash, ts, case_alias),
        )
        conn.execute(
            "INSERT INTO session_events(case_alias, at, kind, seconds, step, detail) VALUES (?, ?, 'lock', ?, 9, ?)",
            (case_alias, ts, active_seconds_delta, lock_hash[:16]),
        )
        # Auto-seal round when every case in the round is locked
        rnd = int(row["round_number"])
        remaining = conn.execute(
            "SELECT COUNT(*) FROM assessments WHERE round_number = ? AND locked_at IS NULL", (rnd,)
        ).fetchone()[0]
        if remaining == 0:
            hashes = [
                r["lock_hash"]
                for r in conn.execute(
                    "SELECT a.lock_hash FROM assessments a JOIN cases c ON c.case_alias = a.case_alias "
                    "WHERE a.round_number = ? ORDER BY c.position",
                    (rnd,),
                )
            ]
            conn.execute(
                "INSERT INTO round_seals(round_number, sealed_at, seal_hash) VALUES (?, ?, ?)",
                (rnd, ts, sha256_bytes(canonical(hashes))),
            )

    return {"locked": True, "lock_hash": lock_hash, "state": get_workflow_state(conn, now_dt)}


def add_amendment(
    conn: sqlite3.Connection, case_alias: str, amended_assessment: dict[str, Any], reason: str
) -> dict[str, Any]:
    """Record a separate post-lock amendment without modifying the immutable original lock."""
    row = conn.execute(
        "SELECT a.*, c.poem_body FROM assessments a JOIN cases c ON c.case_alias = a.case_alias WHERE a.case_alias = ?",
        (case_alias,),
    ).fetchone()
    if row is None or row["locked_at"] is None:
        raise ValueError("Amendments apply only to already locked assessments")
    if not reason.strip():
        raise ValueError("Amendment requires a non-empty reason")
    res = validate_assessment(
        amended_assessment,
        row["poem_body"],
        assessor_type="human",
        round_number=int(row["round_number"]),
        strict_evidence_resolution=True,
    )
    if not res["valid"]:
        raise ValueError("Invalid amended assessment: " + "; ".join(res["schema_errors"] + res["semantic_errors"]))
    ts = utc_now()
    ahash = sha256_bytes(canonical({"case_alias": case_alias, "orig": row["lock_hash"], "amended": amended_assessment, "reason": reason, "at": ts}))
    with conn:
        conn.execute(
            "INSERT INTO amendments(case_alias, original_lock_hash, amended_json, amendment_reason, amended_at, amendment_hash) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (case_alias, row["lock_hash"], canonical(amended_assessment), reason.strip(), ts, ahash),
        )
    return {"case_alias": case_alias, "original_lock_hash": row["lock_hash"], "amendment_hash": ahash, "amended_at": ts}


def export_masked_zip(conn: sqlite3.Connection, allow_partial_export: bool = False) -> bytes:
    """Export locked assessments, resolved evidence spans, normalized tables, and manifest (ZERO private maps!)."""
    st = get_workflow_state(conn)
    if not allow_partial_export and st["stage"] != "complete":
        raise PermissionError("Export is sealed until all active rounds are locked and sealed")

    rows = conn.execute(
        "SELECT a.*, c.round_id, c.position, c.packet_version, c.input_condition, c.poem_body, c.body_sha256 "
        "FROM assessments a JOIN cases c ON c.case_alias = a.case_alias "
        "WHERE a.locked_at IS NOT NULL ORDER BY a.round_number, c.position"
    ).fetchall()

    assessments_out, evidence_out, occ_out, themes_out, funcs_out, frames_out, cand_out = [], [], [], [], [], [], []
    for r in rows:
        d = json.loads(r["draft_json"])
        struct = compute_line_stanza_structure(r["poem_body"])
        base = {
            "case_alias": r["case_alias"],
            "round_number": int(r["round_number"]),
            "round_id": r["round_id"],
            "packet_version": r["packet_version"],
            "input_condition": r["input_condition"],
            "body_sha256": r["body_sha256"],
            "locked_at": r["locked_at"],
            "lock_hash": r["lock_hash"],
            "active_seconds": int(r["active_seconds"]),
        }
        assessments_out.append(
            {
                **base,
                "coverage": d["coverage"],
                "coverage_reasons": d["coverage_reasons"],
                "familiarity": d.get("familiarity"),
                "presence": d["presence"],
                "presence_uncertainty": d["presence_uncertainty"],
                "representation": d["representation"],
                "extent": d["extent"],
                "centrality": d["centrality"],
                "centrality_evidence_ids": d["centrality_evidence_ids"],
                "centrality_rationale": d["centrality_rationale"],
                "voice": d["voice"],
                "theme_state": d["theme_state"],
                "confidence": d.get("confidence"),
                "notes": d.get("notes", ""),
            }
        )
        for ev in d["evidence"]:
            s, e = ev["start"], ev["end"]
            lids, sids = span_to_line_stanza_ids(s, e, struct)
            evidence_out.append(
                {
                    "case_alias": r["case_alias"],
                    "round_number": int(r["round_number"]),
                    "body_sha256": r["body_sha256"],
                    "evidence_id": ev["id"],
                    "start": s,
                    "end": e,
                    "exact_text": ev["quote"],
                    "line_ids": ",".join(str(x) for x in lids),
                    "stanza_ids": ",".join(str(x) for x in sids),
                }
            )
        for occ in d["occurrences"]:
            occ_out.append({"case_alias": r["case_alias"], "round_number": int(r["round_number"]), **occ})
        for idx, th in enumerate(d["themes"], start=1):
            themes_out.append({"case_alias": r["case_alias"], "round_number": int(r["round_number"]), "theme_idx": idx, **th})
        for idx, fn in enumerate(d["functions"], start=1):
            funcs_out.append({"case_alias": r["case_alias"], "round_number": int(r["round_number"]), "function_idx": idx, **fn})
        for fr in d["frames"]:
            frames_out.append({"case_alias": r["case_alias"], "round_number": int(r["round_number"]), **fr})
        for idx, lc in enumerate(d["language_candidates"], start=1):
            cand_out.append({"case_alias": r["case_alias"], "round_number": int(r["round_number"]), "candidate_idx": idx, **lc})

    amendments_out = [dict(x) for x in conn.execute("SELECT * FROM amendments ORDER BY amendment_id")]
    events_out = [dict(x) for x in conn.execute("SELECT * FROM session_events ORDER BY event_id")]
    seals_out = [dict(x) for x in conn.execute("SELECT * FROM round_seals ORDER BY round_number")]
    meta_out = {x["key"]: x["value"] for x in conn.execute("SELECT * FROM meta")}

    def to_csv_bytes(items: list[dict[str, Any]]) -> bytes:
        if not items:
            return b""
        cols = list(dict.fromkeys(k for row in items for k in row.keys()))
        sio = io.StringIO()
        w = csv.DictWriter(sio, fieldnames=cols)
        w.writeheader()
        for row in items:
            w.writerow({k: canonical(v) if isinstance(v, (dict, list)) else v for k, v in row.items()})
        return sio.getvalue().encode("utf-8-sig")

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, items in [
            ("assessments", assessments_out),
            ("evidence_spans", evidence_out),
            ("occurrences", occ_out),
            ("themes", themes_out),
            ("functions", funcs_out),
            ("frames", frames_out),
            ("language_candidates", cand_out),
            ("amendments", amendments_out),
            ("session_events", events_out),
        ]:
            zf.writestr(f"{name}.json", json.dumps(items, ensure_ascii=False, indent=2))
            zf.writestr(f"{name}.csv", to_csv_bytes(items))
        zf.writestr(
            "manifest.json",
            json.dumps(
                {
                    "exported_at": utc_now(),
                    "meta": meta_out,
                    "seals": seals_out,
                    "n_locked_assessments": len(assessments_out),
                    "n_amendments": len(amendments_out),
                    "masking_guarantee": "Masked export contains opaque case_alias and body_sha256 only; no private poem IDs, authors, titles, periods, or scanner strata.",
                },
                indent=2,
            ),
        )
    return buf.getvalue()


class WorkbenchServer(ThreadingHTTPServer):
    daemon_threads = True
    db_path: Path


class WorkbenchHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args: Any) -> None:
        pass  # Never log case aliases or text to stdout

    def _reply(self, payload: Any, status: int = 200, ctype: str = "application/json; charset=utf-8", headers: dict[str, str] | None = None) -> None:
        data = payload if isinstance(payload, bytes) else canonical(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'",
        )
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def _host_ok(self) -> bool:
        port = self.server.server_port
        return self.headers.get("Host", "") in (f"127.0.0.1:{port}", f"localhost:{port}")

    def _dispatch(self, is_post: bool) -> None:
        if not self._host_ok():
            return self._reply({"error": "Local host access only"}, 403)
        path = urlsplit(self.path).path
        body_json = None
        if is_post:
            if self.headers.get("X-WP2-Local") != "1":
                return self._reply({"error": "Missing local CSRF header"}, 403)
            length = int(self.headers.get("Content-Length", "0"))
            if length > 350_000:
                return self._reply({"error": "Payload too large"}, 413)
            body_json = json.loads(self.rfile.read(length).decode("utf-8"))

        conn = open_db(self.server.db_path)
        try:
            if not is_post:
                if path == "/api/state":
                    st = get_workflow_state(conn)
                    cases_list = []
                    if st["active_round"]:
                        for r in conn.execute(
                            "SELECT c.case_alias, c.position, a.revision, a.locked_at "
                            "FROM cases c JOIN assessments a ON a.case_alias = c.case_alias "
                            "WHERE c.round_number = ? ORDER BY c.position",
                            (st["active_round"],),
                        ):
                            cases_list.append(
                                {
                                    "case_alias": r["case_alias"],
                                    "position": int(r["position"]),
                                    "status": "locked" if r["locked_at"] else ("draft" if int(r["revision"]) > 0 else "new"),
                                }
                            )
                    st["cases"] = cases_list
                    st["frame_display_labels"] = FRAME_DISPLAY_LABELS
                    return self._reply(st)

                if path.startswith("/api/case/"):
                    alias = path.rsplit("/", 1)[-1]
                    st = get_workflow_state(conn)
                    r = conn.execute(
                        "SELECT c.case_alias, c.round_number, c.position, c.input_condition, c.poem_body, "
                        "c.body_sha256, c.line_count, c.char_count, a.draft_json, a.revision, a.active_seconds, a.locked_at "
                        "FROM cases c JOIN assessments a ON a.case_alias = c.case_alias WHERE c.case_alias = ?",
                        (alias,),
                    ).fetchone()
                    if r is None or int(r["round_number"]) != st["active_round"]:
                        return self._reply({"error": "Case unavailable in active round"}, 403)
                    if r["locked_at"] is not None:
                        return self._reply({"error": "Case is locked; prior answers hidden during active round"}, 403)
                    return self._reply(
                        {
                            "case_alias": r["case_alias"],
                            "round_number": int(r["round_number"]),
                            "position": int(r["position"]),
                            "focal_family": "birds",
                            "input_condition": r["input_condition"],
                            "poem_body": r["poem_body"],
                            "body_sha256": r["body_sha256"],
                            "line_count": int(r["line_count"]),
                            "char_count": int(r["char_count"]),
                            "draft": json.loads(r["draft_json"]),
                            "revision": int(r["revision"]),
                            "active_seconds": int(r["active_seconds"]),
                        }
                    )

                if path == "/api/export":
                    zbytes = export_masked_zip(conn, allow_partial_export=(get_meta(conn, "mode") == "practice"))
                    return self._reply(
                        zbytes,
                        ctype="application/zip",
                        headers={"Content-Disposition": 'attachment; filename="wp2_avian_masked_export.zip"'},
                    )

                static_map = {
                    "/": ("index.html", "text/html; charset=utf-8"),
                    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
                    "/style.css": ("style.css", "text/css; charset=utf-8"),
                    "/glossary.json": ("glossary.json", "application/json; charset=utf-8"),
                }
                if path in static_map:
                    fname, ctype = static_map[path]
                    return self._reply((APP_ROOT / "static" / fname).read_bytes(), ctype=ctype)
                return self._reply({"error": "Not found"}, 404)

            if path == "/api/save":
                res = save_draft(
                    conn,
                    body_json["case_alias"],
                    body_json["draft"],
                    int(body_json["revision"]),
                    int(body_json.get("active_seconds", 0)),
                    int(body_json.get("step", 1)),
                )
                return self._reply(res)

            if path == "/api/lock":
                res = lock_assessment(
                    conn,
                    body_json["case_alias"],
                    body_json["draft"],
                    int(body_json["revision"]),
                    int(body_json.get("active_seconds", 0)),
                )
                if not res["locked"]:
                    return self._reply({"error": "Validation errors found", "errors": res["errors"]}, 422)
                return self._reply(res)

            return self._reply({"error": "Not found"}, 404)
        finally:
            conn.close()

    def _safe(self, is_post: bool) -> None:
        try:
            self._dispatch(is_post)
        except PermissionError as exc:
            self._reply({"error": str(exc)}, 403)
        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
            self._reply({"error": str(exc)}, 400)
        except RuntimeError as exc:
            self._reply({"error": str(exc)}, 409)
        except sqlite3.Error:
            self._reply({"error": "Database operation failed; draft not committed"}, 409)
        except Exception:
            self._reply({"error": "Unexpected internal error"}, 500)

    def do_GET(self) -> None:
        self._safe(False)

    def do_POST(self) -> None:
        self._safe(True)


def main() -> None:
    ap = argparse.ArgumentParser(description="WP2.4 Standalone Avian Reader Workbench")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_demo = sub.add_parser("demo", help="Initialize synthetic practice DB (S01-S30 masked)")
    p_demo.add_argument("--db", default="wp2/reader_app/data/practice_avian.sqlite")

    p_imp = sub.add_parser("import-packet", help="Initialize masked reading DB from WP2.3 JSONL packet(s)")
    p_imp.add_argument("round1_jsonl", help="Masked body_only Round 1 JSONL packet")
    p_imp.add_argument("--reread-jsonl", default="", help="Optional masked Round 2 delayed reread JSONL packet")
    p_imp.add_argument("--mode", choices=["development", "audit", "supplement"], default="audit")
    p_imp.add_argument("--delay-days", type=int, default=14)
    p_imp.add_argument("--db", required=True)

    p_srv = sub.add_parser("serve", help="Serve local-only Avian Reader Workbench")
    p_srv.add_argument("--db", default="wp2/reader_app/data/practice_avian.sqlite")
    p_srv.add_argument("--port", type=int, default=8766)

    p_bk = sub.add_parser("backup", help="Consistent online SQLite backup")
    p_bk.add_argument("--db", required=True)
    p_bk.add_argument("destination")

    args = ap.parse_args()
    if args.cmd == "demo":
        recs = load_synthetic_practice_records()
        init_db_from_cases(Path(args.db), recs, mode="practice", source_desc="synthetic_practice_cases_v0.4", delay_seconds=10)
        print(f"Practice Avian DB initialized ({len(recs)} masked synthetic cases) -> {args.db}")
    elif args.cmd == "import-packet":
        r1 = _load_masked_packet_jsonl(Path(args.round1_jsonl))
        r2 = _load_masked_packet_jsonl(Path(args.reread_jsonl)) if args.reread_jsonl else None
        init_db_from_cases(
            Path(args.db),
            r1,
            mode=args.mode,
            source_desc=f"{Path(args.round1_jsonl).name}" + (f"+{Path(args.reread_jsonl).name}" if r2 else ""),
            round2_records=r2,
            delay_seconds=int(args.delay_days) * 86400,
        )
        print(f"Imported masked packet(s): round1={len(r1)}, round2={len(r2) if r2 else 0} -> {args.db}")
    elif args.cmd == "backup":
        dst = Path(args.destination)
        if dst.exists():
            raise SystemExit("Destination already exists")
        dst.parent.mkdir(parents=True, exist_ok=True)
        src_conn = open_db(Path(args.db))
        dst_conn = sqlite3.connect(str(dst))
        try:
            src_conn.backup(dst_conn)
            dst_conn.commit()
        finally:
            dst_conn.close()
            src_conn.close()
        os.chmod(dst, 0o600)
        print(f"Consistent SQLite backup saved -> {dst}")
    else:
        dbp = Path(args.db)
        if not dbp.exists():
            raise SystemExit(f"Database not found: {dbp}")
        srv = WorkbenchServer(("127.0.0.1", int(args.port)), WorkbenchHandler)
        srv.db_path = dbp
        print(f"Avian Reader Workbench running at http://127.0.0.1:{args.port} (local only). Ctrl+C to stop.")
        srv.serve_forever()


if __name__ == "__main__":
    main()
