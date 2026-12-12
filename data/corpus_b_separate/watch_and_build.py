#!/usr/bin/env python3
"""Track incoming Corpus B Gutenberg files and refresh its isolated Parquet."""
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "data/corpus_b_separate"
RAW = BASE / "raw"
PREPARED = BASE / "prepared"
MANIFEST = BASE / "manifest.csv"
TRACKING = BASE / "book_tracking.csv"
PARQUET = BASE / "corpus_b_poems.parquet"
sys.path.insert(0, str(ROOT))


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read_manifest() -> list[dict[str, str]]:
    with MANIFEST.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def valid_source(path: Path) -> bool:
    if not path.is_file() or path.stat().st_size < 1_000 or path.name.endswith(".part"):
        return False
    data = path.read_bytes()
    sample = (data[:20_000] + data[-20_000:]).upper()
    return b"PROJECT GUTENBERG" in sample and re.search(
        rb"\*{0,3}\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK", data, re.I
    ) is not None and re.search(
        rb"\*{0,3}\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK", data, re.I
    ) is not None


def write_tracking(rows: list[dict[str, str]], source_ids: set[str], prepared_ids: set[str],
                   poem_counts: dict[str, int], errors: dict[str, str]) -> None:
    fields = ["candidate_id", "pg_id", "title", "author", "status", "poem_count", "updated_utc", "note"]
    with TRACKING.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            pg = row["pg_id"]
            status = "parsed" if pg in prepared_ids and pg in poem_counts else (
                "downloaded_ready" if pg in source_ids else "pending_download")
            writer.writerow({
                "candidate_id": row.get("candidate_id", ""), "pg_id": pg,
                "title": row.get("title", ""), "author": row.get("author", ""),
                "status": status, "poem_count": poem_counts.get(pg, 0),
                "updated_utc": now(), "note": errors.get(pg, "")})


def main() -> None:
    books = read_manifest()
    all_ids = {r["pg_id"] for r in books}
    previous_signature: tuple[str, ...] = ()
    print(f"Watching {RAW} for {len(books)} manifest books; refreshing {PARQUET}", flush=True)

    while True:
        ready = {str(int(r["pg_id"])) for r in books if valid_source(RAW / f"pg{int(r['pg_id'])}.txt")}
        signature = tuple(sorted(ready, key=int))
        if signature != previous_signature and ready:
            errors: dict[str, str] = {}
            subset = BASE / "manifest_available.csv"
            with subset.open("w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=list(books[0]))
                writer.writeheader()
                writer.writerows(r for r in books if str(int(r["pg_id"])) in ready)

            prepare = subprocess.run(
                [sys.executable, str(ROOT / "scripts/02_prepare.py"), "--raw", str(RAW), "--out", str(PREPARED)],
                cwd=ROOT, text=True, capture_output=True)
            print(prepare.stdout.strip(), flush=True)
            if prepare.returncode:
                print("Preparation failed:", prepare.stderr[-2_000:], flush=True)
                time.sleep(15)
                continue

            # Keep only manifest books with a successfully prepared body.
            prepared_ids = {p.stem[2:] for p in (PREPARED / "bodies").glob("pg*.txt")}
            parse_ids = ready & prepared_ids
            if parse_ids:
                with subset.open("w", newline="", encoding="utf-8-sig") as f:
                    writer = csv.DictWriter(f, fieldnames=list(books[0]))
                    writer.writeheader()
                    writer.writerows(r for r in books if str(int(r["pg_id"])) in parse_ids)
                build = subprocess.run(
                    [sys.executable, str(ROOT / "scripts/28_create_poems_parquet.py"),
                     "--manifest", str(subset), "--bodies", str(PREPARED / "bodies"),
                     "--out", str(PARQUET), "--overwrite"],
                    cwd=ROOT, text=True, capture_output=True)
                print(build.stdout.strip(), flush=True)
                if build.returncode:
                    print("Parquet build failed:", build.stderr[-3_000:], flush=True)
                    for pg in parse_ids:
                        errors[pg] = build.stderr[-500:].replace("\n", " ")
                else:
                    import pyarrow.parquet as pq
                    table = pq.read_table(PARQUET, columns=["gutenberg_id"])
                    poem_counts: dict[str, int] = {}
                    for pg in table.column("gutenberg_id").to_pylist():
                        poem_counts[pg] = poem_counts.get(pg, 0) + 1
                    print(f"Tracking: {len(ready)}/{len(all_ids)} source books ready; "
                          f"{len(parse_ids)} prepared; {len(poem_counts)} represented in Parquet.", flush=True)
                    write_tracking(books, ready, parse_ids, poem_counts, errors)
            previous_signature = signature
        elif not ready:
            write_tracking(books, ready, set(), {}, {})

        if ready >= all_ids:
            print("All manifest books are present and processed; watcher finished.", flush=True)
            return
        time.sleep(15)


if __name__ == "__main__":
    main()
