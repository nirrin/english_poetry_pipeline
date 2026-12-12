#!/usr/bin/env python3
"""Download Gutenberg plain-text sources listed in a vetted CSV manifest.

This downloader retrieves source books only. It does not segment poems, verify
publication dates, or determine analytical eligibility. Requests remain serial
and rate-limited so corpus growth does not create a burst of Gutenberg traffic.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Iterator

USER_AGENT = "AcademicPoetryCorpus/0.1 (individual noncommercial research; rate-limited)"
MINIMUM_BYTES = 1_000
SIGNATURE = b"PROJECT GUTENBERG"


def candidate_urls(pg_id: int, url_template: str | None = None) -> list[str]:
    """Return the approved mirror URL or the supported official URL fallbacks."""
    if url_template:
        return [url_template.format(pg=pg_id)]
    return [
        f"https://www.gutenberg.org/cache/epub/{pg_id}/pg{pg_id}.txt",
        f"https://www.gutenberg.org/files/{pg_id}/{pg_id}-0.txt",
        f"https://www.gutenberg.org/files/{pg_id}/{pg_id}.txt",
        f"https://www.gutenberg.org/ebooks/{pg_id}.txt.utf-8",
    ]


def validate_text(data: bytes) -> None:
    """Reject empty, HTML, or non-Gutenberg responses without decoding all text."""
    if len(data) < MINIMUM_BYTES:
        raise ValueError(f"response is too short ({len(data)} bytes)")
    sample = data[:4_096].lstrip().lower()
    if sample.startswith((b"<!doctype html", b"<html")):
        raise ValueError("response is HTML, not plain text")
    signature_window = data[:20_000] + data[-20_000:]
    if SIGNATURE not in signature_window.upper():
        raise ValueError("response does not contain a Gutenberg marker")


def read_manifest(path: Path) -> list[dict[str, str]]:
    """Load and validate manifest identifiers before making network requests."""
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or not {"pg_id", "title"}.issubset(reader.fieldnames):
            raise ValueError("Manifest must contain pg_id and title columns")
        rows = list(reader)

    seen: set[int] = set()
    for line_number, row in enumerate(rows, start=2):
        raw_id = (row.get("pg_id") or "").strip()
        if not raw_id.isdigit() or int(raw_id) < 1:
            raise ValueError(f"Invalid Gutenberg ID on manifest row {line_number}: {raw_id!r}")
        pg_id = int(raw_id)
        if pg_id in seen:
            raise ValueError(f"Duplicate Gutenberg ID {pg_id} in manifest")
        seen.add(pg_id)
    return rows


def download_one(
    pg_id: int,
    title: str,
    target: Path,
    urls: Iterator[str],
    timeout: int,
    delay: float,
) -> dict:
    """Try candidate URLs, atomically save the first valid response, and log attempts."""
    record = {
        "pg_id": pg_id,
        "title": title,
        "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
        "status": "failed",
        "tried": [],
    }

    for url in urls:
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=timeout) as response:
                data = response.read()
            validate_text(data)

            temporary = target.with_name(target.name + ".part")
            temporary.write_bytes(data)
            temporary.replace(target)
            record.update(
                status="downloaded",
                bytes=len(data),
                source_url=url,
                sha256=hashlib.sha256(data).hexdigest(),
            )
            print(pg_id, "downloaded", len(data), "bytes")
            break
        except (OSError, ValueError, urllib.error.URLError) as error:
            record["tried"].append({"url": url, "error": str(error)[:180]})
        finally:
            # Keep the configured pause between every HTTP request, including fallbacks.
            time.sleep(max(0.0, delay))

    if record["status"] == "failed":
        print(pg_id, "FAILED; inspect Gutenberg page manually")
    return record


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--delay", type=float, default=2.0)
    parser.add_argument("--timeout", type=int, default=25)
    parser.add_argument(
        "--url-template",
        help="Approved mirror URL template, for example https://mirror/path/{pg}.txt",
    )
    parser.add_argument(
        "--acknowledge-policy",
        action="store_true",
        help="Confirm that you reviewed Gutenberg's robot access policy",
    )
    args = parser.parse_args()

    if args.delay < 0:
        parser.error("--delay must be nonnegative")
    if args.timeout < 1:
        parser.error("--timeout must be positive")
    if not args.url_template and not args.acknowledge_policy:
        parser.error(
            "Review https://www.gutenberg.org/policy/robot_access.html and supply "
            "--acknowledge-policy, or set an authorized --url-template mirror"
        )
    if args.url_template and "{pg}" not in args.url_template:
        parser.error("--url-template must contain {pg}")

    args.output.mkdir(parents=True, exist_ok=True)
    logfile = args.output / "download_log.jsonl"
    rows = read_manifest(args.manifest)

    with logfile.open("a", encoding="utf-8") as log:
        for row in rows:
            pg_id = int(row["pg_id"])
            target = args.output / f"pg{pg_id}.txt"
            if target.is_file():
                existing = target.read_bytes()
                try:
                    validate_text(existing)
                except ValueError:
                    print(pg_id, "existing file is invalid; attempting replacement")
                else:
                    record = {
                        "pg_id": pg_id,
                        "title": row["title"],
                        "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
                        "status": "already_present",
                        "bytes": len(existing),
                        "sha256": hashlib.sha256(existing).hexdigest(),
                    }
                    print(pg_id, "already present and valid")
                    log.write(json.dumps(record, ensure_ascii=False) + "\n")
                    log.flush()
                    continue

            record = download_one(
                pg_id=pg_id,
                title=row["title"],
                target=target,
                urls=iter(candidate_urls(pg_id, args.url_template)),
                timeout=args.timeout,
                delay=args.delay,
            )
            log.write(json.dumps(record, ensure_ascii=False) + "\n")
            log.flush()


if __name__ == "__main__":
    main()
