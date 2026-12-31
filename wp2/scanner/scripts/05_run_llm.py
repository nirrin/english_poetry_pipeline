#!/usr/bin/env python3
"""WP2.2 Stage 05 (Method C): Crash-safe remote Qwen2.5-14B worker via SSH-tunneled Ollama with JSON schema + exact-ID/quote validation."""
from __future__ import annotations

import argparse
import json
import os
import signal
import socket
import sys
import threading
import time
import uuid
from pathlib import Path

import jsonschema
import paramiko
import requests

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from wp2.scanner.lib.ledger import (
    claim_next_job,
    fail_job,
    finish_job,
    open_ledger,
    record_attempt,
    register_or_verify_run,
    status_summary,
)
from wp2.scanner.lib.provenance import atomic_write_json, load_config, resolve_path, utc_now_iso
from wp2.scanner.lib.llm_contracts import (
    CONTEXT_SCHEMA,
    GENERATE_SCHEMA,
    SYSTEM_PROMPT,
    TRIAGE_SCHEMA,
)

STOP_REQUESTED = False


def _handle_sig(signum, frame):
    global STOP_REQUESTED
    STOP_REQUESTED = True


class SSHTunnel:
    """Lightweight Paramiko local TCP port forwarder to remote 127.0.0.1:11434."""

    def __init__(self, remote_host: str, username: str, password: str, remote_port: int = 11434):
        self.remote_host = remote_host
        self.username = username
        self.password = password
        self.remote_port = remote_port
        self.client: paramiko.SSHClient | None = None
        self.server_sock: socket.socket | None = None
        self.local_port: int = 0
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def __enter__(self) -> "SSHTunnel":
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.client.connect(self.remote_host, username=self.username, password=self.password, timeout=15)
        self.server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_sock.bind(("127.0.0.1", 0))
        self.local_port = self.server_sock.getsockname()[1]
        self.server_sock.listen(8)
        self.server_sock.settimeout(1.0)
        self._thread = threading.Thread(target=self._accept_loop, daemon=True)
        self._thread.start()
        return self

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
                chan = transport.open_channel("direct-tcpip", ("127.0.0.1", self.remote_port), ("127.0.0.1", self.local_port))
            except Exception:
                local_conn.close()
                continue
            threading.Thread(target=self._pipe, args=(local_conn, chan), daemon=True).start()
            threading.Thread(target=self._pipe, args=(chan, local_conn), daemon=True).start()

    @staticmethod
    def _pipe(src, dst) -> None:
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

    def __exit__(self, exc_type, exc, tb) -> None:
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


def load_env_creds() -> tuple[str, str, str]:
    env_path = REPO_ROOT / ".env"
    env = dict(
        line.strip().split("=", 1)
        for line in env_path.read_text(encoding="utf-8").splitlines()
        if "=" in line and not line.strip().startswith("#")
    )
    return env["IP"], env["USER"], env["PASSWORD"]


def build_prompt_and_schema(job_type: str, payload: dict) -> tuple[str, dict]:
    if job_type == "GENERATE":
        user_msg = (
            f"Domain: {payload['domain_id']} ({payload['domain_scope']})\n"
            f"Angle: {payload['angle']}\n"
            f"Known seed terms: {', '.join(payload['seed_terms']) if payload['seed_terms'] else '(none)'}\n"
            f"Propose at most {payload['limit']} distinct potentially useful English forms (1798-1929 poetry). "
            "Include historical, dialectal, archaic, or poetic variants as hypotheses. For each provide lemma, form, POS, "
            "a concise <=10-word avian_sense, association_class (A-E), 1-2 domains, concise competing_non_avian_senses (or 'none'), "
            "suggested_policy, and a concise <=8-word verification_hint. Avoid generic nature words (sky, air, tree, dawn, spring)."
        )
        return user_msg, GENERATE_SCHEMA

    if job_type == "TRIAGE":
        cands_json = json.dumps(payload["candidates"], ensure_ascii=False, indent=2)
        user_msg = (
            "Review each supplied candidate_id independently. Return EXACTLY ONE decision per candidate_id "
            "echoing the exact candidate_id string. Assess the claimed avian relation ONLY against the supplied "
            "gloss_snippet, identifying uncertainty, competing_senses, and useful context_cues. "
            "Use supports / does_not_support / insufficient_evidence for source_support. "
            "Recommend standalone_strong / standalone_weak / context_required / phrase_only / manual_only.\n\n"
            f"CANDIDATES:\n{cands_json}"
        )
        return user_msg, TRIAGE_SCHEMA

    if job_type == "CONTEXT":
        pass_json = json.dumps(payload["passages"], ensure_ascii=False, indent=2)
        user_msg = (
            f"Candidate term: {payload['candidate_term']}\n"
            f"Proposed avian sense: {payload['proposed_sense']}\n"
            "Decide per passage_id whether the short excerpt activates the avian sense. Echo EVERY passage_id exactly once. "
            "Distinguish literal, possible_figurative, unrelated, and uncertain. "
            "For evidence_quote, copy the shortest EXACT verbatim substring from the supplied excerpt (or empty string if none). "
            "If insufficient context, set status='uncertain' and needs_full_context=true. "
            "Do not claim historical convention or assess the whole poem.\n\n"
            f"PASSAGES:\n{pass_json}"
        )
        return user_msg, CONTEXT_SCHEMA

    raise ValueError(f"Unknown job_type: {job_type}")


def semantic_validate(job_type: str, payload: dict, parsed: dict) -> None:
    if job_type == "GENERATE":
        cands = parsed.get("candidates", [])
        if not isinstance(cands, list) or len(cands) > int(payload.get("limit", 25)):
            raise ValueError(f"GENERATE returned {len(cands)} candidates > limit")
        return

    if job_type == "TRIAGE":
        expected_ids = [c["candidate_id"] for c in payload["candidates"]]
        got_ids = [d["candidate_id"] for d in parsed["decisions"]]
        if len(got_ids) != len(expected_ids) or set(got_ids) != set(expected_ids):
            raise ValueError(f"TRIAGE ID mismatch: expected={expected_ids}, got={got_ids}")
        return

    if job_type == "CONTEXT":
        passage_map = {p["passage_id"]: p["excerpt"] for p in payload["passages"]}
        got_ids = [d["passage_id"] for d in parsed["decisions"]]
        if len(got_ids) != len(passage_map) or set(got_ids) != set(passage_map.keys()):
            raise ValueError(f"CONTEXT ID mismatch: expected={list(passage_map.keys())}, got={got_ids}")
        for d in parsed["decisions"]:
            q = d.get("evidence_quote", "")
            if q and q not in passage_map[d["passage_id"]]:
                raise ValueError(f"CONTEXT non-exact evidence_quote for {d['passage_id']}: {q!r}")


def call_ollama(url: str, model: str, user_msg: str, schema: dict, cfg: dict, temperature: float) -> dict:
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_msg},
        ],
        "stream": False,
        "format": schema,
        "keep_alive": "30m",
        "options": {
            "temperature": temperature,
            "num_ctx": int(cfg["llm"]["context_tokens"]),
            "num_predict": int(cfg["llm"]["max_output_tokens"]),
            "seed": int(cfg["input"]["seed"]),
        },
    }
    resp = requests.post(
        url,
        json=body,
        timeout=(int(cfg["llm"]["connect_timeout_seconds"]), int(cfg["llm"]["request_timeout_seconds"])),
    )
    resp.raise_for_status()
    return resp.json()


def main() -> None:
    signal.signal(signal.SIGINT, _handle_sig)
    signal.signal(signal.SIGTERM, _handle_sig)

    ap = argparse.ArgumentParser(description="WP2.2 Stage 05 (Method C): Run remote Qwen2.5-14B lexical jobs")
    ap.add_argument("--config", default="wp2/scanner/config/wp22.yaml")
    ap.add_argument("--run-id", default="wp22_llm_v1")
    ap.add_argument("--task", choices=["GENERATE", "TRIAGE", "CONTEXT", "ALL"], default="ALL")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--limit", type=int, default=0, help="Optional cap for benchmarking/pilot")
    ap.add_argument("--status", action="store_true")
    args = ap.parse_args()

    cfg = load_config(args.config)
    db_path = resolve_path(cfg["paths"]["inference_db"])
    conn = open_ledger(db_path, busy_timeout_ms=cfg["persistence"]["busy_timeout_ms"])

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
        conn.close()
        return

    worker_token = f"w-{os.getpid()}-{uuid.uuid4().hex[:8]}"
    ip, user, pwd = load_env_creds()
    job_filter = None if args.task == "ALL" else args.task

    processed = 0
    latencies: list[float] = []
    t_run_start = time.time()

    with SSHTunnel(ip, user, pwd, remote_port=11434) as tunnel:
        url = f"http://127.0.0.1:{tunnel.local_port}/api/chat"
        print(f"[05_run_llm] SSH tunnel open on 127.0.0.1:{tunnel.local_port} -> {ip}:11434 | worker={worker_token}")

        while not STOP_REQUESTED:
            if args.limit and processed >= args.limit:
                break
            job = claim_next_job(
                conn,
                args.run_id,
                worker_token,
                lease_seconds=int(cfg["persistence"]["lease_seconds"]),
                max_attempts=int(cfg["llm"]["max_attempts"]),
                job_type=job_filter,
            )
            if job is None:
                break

            jid = job["job_id"]
            jtype = job["job_type"]
            payload = job["payload"]
            att_no = job["attempt_number"]
            started_iso = utc_now_iso()
            t0 = time.time()
            raw_text = None

            try:
                user_msg, schema = build_prompt_and_schema(jtype, payload)
                raw = call_ollama(
                    url,
                    cfg["llm"]["model"],
                    user_msg,
                    schema,
                    cfg,
                    temperature=float(payload.get("temperature", 0.0)),
                )
                raw_text = json.dumps(raw, ensure_ascii=False)
                done_reason = raw.get("done_reason", "")
                if done_reason not in ("stop", ""):
                    raise ValueError(f"Incomplete response done_reason={done_reason!r}")
                content = raw["message"]["content"]
                parsed = json.loads(content)
                jsonschema.validate(parsed, schema)
                semantic_validate(jtype, payload, parsed)

                dur = time.time() - t0
                latencies.append(dur)
                record_attempt(
                    conn,
                    job_id=jid,
                    run_id=args.run_id,
                    attempt_number=att_no,
                    worker_token=worker_token,
                    started_at=started_iso,
                    duration_seconds=dur,
                    outcome="succeeded",
                    raw_response=raw_text,
                    prompt_tokens=raw.get("prompt_eval_count"),
                    completion_tokens=raw.get("eval_count"),
                )
                finish_job(conn, jid, worker_token, parsed)
                processed += 1
                if processed % 5 == 0 or processed == 1:
                    s = status_summary(conn, args.run_id)
                    mean_s = sum(latencies) / len(latencies)
                    print(
                        f"[05_run_llm] done={processed} | {jtype} {dur:.1f}s (mean {mean_s:.1f}s) | "
                        f"succeeded={s['succeeded']}/{s['total']} pending={s['pending']} failed={s['failed_terminal']}",
                        flush=True,
                    )
            except Exception as exc:
                dur = time.time() - t0
                err_cls = type(exc).__name__
                err_msg = str(exc)[:500]
                retryable = not isinstance(exc, (KeyError,))
                record_attempt(
                    conn,
                    job_id=jid,
                    run_id=args.run_id,
                    attempt_number=att_no,
                    worker_token=worker_token,
                    started_at=started_iso,
                    duration_seconds=dur,
                    outcome="failed",
                    raw_response=raw_text,
                    error_class=err_cls,
                    error_message=err_msg,
                )
                fail_job(conn, jid, worker_token, err_cls, err_msg, retryable=retryable)
                print(f"[05_run_llm] ERROR job={jid[:10]} ({jtype}) att={att_no}: {err_cls}: {err_msg[:120]}", flush=True)
                time.sleep(min(15, 3 * att_no))

    summary = {
        "run_id": args.run_id,
        "task_filter": args.task,
        "processed_this_session": processed,
        "wall_seconds": round(time.time() - t_run_start, 2),
        "mean_latency_s": round(sum(latencies) / len(latencies), 2) if latencies else None,
        "p50_latency_s": round(sorted(latencies)[len(latencies) // 2], 2) if latencies else None,
        "p95_latency_s": round(sorted(latencies)[int(len(latencies) * 0.95)], 2) if latencies else None,
        "ledger_summary": status_summary(conn, args.run_id),
        "updated_at": utc_now_iso(),
    }
    conn.close()
    bench_out = resolve_path(cfg["paths"]["benchmarks_dir"]) / f"llm_benchmark_{args.task.lower()}.json"
    atomic_write_json(bench_out, summary)
    print(f"[05_run_llm] Finished session: {json.dumps(summary)}")


if __name__ == "__main__":
    main()
