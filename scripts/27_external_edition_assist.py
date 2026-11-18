#!/usr/bin/env python3
"""Find independent book witnesses and check poem spans against cached texts.

This is a research assistant, not an automatic verifier. Discovery results are
candidates; OCR/transcriptions and edition identity still need review. It never
changes corpus registries or review-queue statuses.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import unicodedata


IA_SEARCH = "https://archive.org/advancedsearch.php"
IA_METADATA = "https://archive.org/metadata/{}"
IA_DOWNLOAD = "https://archive.org/download/{}/{}"
USER_AGENT = "EnglishPoetrySourceAudit/0.1 (noncommercial research; contact: corpus maintainers)"


def request_bytes(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return response.read()


def candidate_query(title: str, author: str, limit: int) -> dict:
    """Search Internet Archive's public metadata API; do not assume a hit is valid."""
    terms = [f'title:"{title}"']
    if author:
        terms.append(f'creator:"{author}"')
    query = " AND ".join(terms) + " AND mediatype:texts"
    params = urllib.parse.urlencode({
        "q": query,
        "fl[]": ["identifier", "title", "creator", "date", "year", "description", "language"],
        "rows": limit,
        "page": 1,
        "output": "json",
    }, doseq=True)
    url = f"{IA_SEARCH}?{params}"
    payload = json.loads(request_bytes(url).decode("utf-8"))
    docs = payload.get("response", {}).get("docs", [])
    return {
        "query": query,
        "requested_url": url,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "total_hits": payload.get("response", {}).get("numFound"),
        "candidates": docs,
    }


def discover(args: argparse.Namespace) -> None:
    with args.manifest.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    row = next((r for r in rows if str(r.get("pg_id", "")).strip() == str(args.pg_id)), None)
    if row is None:
        raise SystemExit(f"PG{args.pg_id} is not present in {args.manifest}")
    title = args.title or row.get("title", "")
    author = args.author or row.get("author", "")
    result = candidate_query(title, author, args.limit)
    result.update({"gutenberg_id": str(args.pg_id), "source_title": title, "source_author": author,
                   "source_print_year": row.get("actual_source_print_year", "")})
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(result['candidates'])} candidate records to {args.out}")
    for i, item in enumerate(result["candidates"], 1):
        print(f"{i}. {item.get('identifier')} | {item.get('title')} | {item.get('date') or item.get('year')}")
    print("Candidates require edition and text-quality review before use as witnesses.")


def download(args: argparse.Namespace) -> None:
    """Download OCR text for one manually selected Internet Archive item."""
    meta_url = IA_METADATA.format(urllib.parse.quote(args.identifier, safe=""))
    metadata = json.loads(request_bytes(meta_url).decode("utf-8"))
    files = metadata.get("files", [])
    candidates = [f for f in files if f.get("name", "").lower().endswith("_djvu.txt")]
    if not candidates:
        candidates = [f for f in files if f.get("name", "").lower().endswith(".txt")
                      and "scandata" not in f.get("name", "").lower()]
    if not candidates:
        raise SystemExit("No OCR/plain-text file found in item metadata; use a scan or another witness")
    candidates.sort(key=lambda f: ("_djvu.txt" not in f.get("name", "").lower(),
                                  -int(f.get("size", 0) or 0)))
    selected = candidates[0]
    size = int(selected.get("size", 0) or 0)
    if size > args.max_bytes:
        raise SystemExit(f"Selected OCR file is {size} bytes; exceeds --max-bytes={args.max_bytes}")
    filename = selected["name"]
    url = IA_DOWNLOAD.format(urllib.parse.quote(args.identifier, safe=""),
                             urllib.parse.quote(filename, safe="/"))
    payload = request_bytes(url, timeout=args.timeout)
    if len(payload) > args.max_bytes:
        raise SystemExit(f"Downloaded file exceeds --max-bytes={args.max_bytes}")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(payload)
    sidecar = {
        "identifier": args.identifier, "metadata_url": meta_url,
        "requested_download_url": url, "ocr_filename": filename,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest(),
        "item_metadata": {k: metadata.get("metadata", {}).get(k)
                          for k in ("title", "creator", "date", "year", "identifier", "language")},
        "warning": "OCR/plain text is a comparison aid; verify edition and boundaries against scan pages.",
    }
    sidecar_path = args.out.with_suffix(args.out.suffix + ".provenance.json")
    sidecar_path.write_text(json.dumps(sidecar, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Downloaded {len(payload)} bytes to {args.out}; provenance: {sidecar_path}")


def tokens(text: str) -> list[str]:
    text = unicodedata.normalize("NFKC", text).casefold()
    return re.findall(r"[^\W_]+(?:['’][^\W_]+)?", text, flags=re.UNICODE)


def anchor_hits(source: list[str], witness: list[str], width: int) -> list[dict]:
    if len(source) < width or len(witness) < width:
        return []
    index: dict[tuple[str, ...], list[int]] = {}
    for j in range(len(witness) - width + 1):
        index.setdefault(tuple(witness[j:j + width]), []).append(j)
    hits = []
    step = max(1, width // 2)
    starts = list(range(0, len(source) - width + 1, step))
    final_start = len(source) - width
    if starts[-1] != final_start:
        starts.append(final_start)
    for i in starts:
        phrase = tuple(source[i:i + width])
        for j in index.get(phrase, ()):
            hits.append({"source_token_offset": i, "witness_token_offset": j,
                         "anchor_tokens": width, "anchor_text": " ".join(phrase)})
    return hits


def compare(args: argparse.Namespace) -> None:
    with args.spans.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    rows = [r for r in rows if str(r.get("pg_id", "")).strip() == str(args.pg_id)]
    if args.title:
        rows = [r for r in rows if args.title.casefold() in r.get("poem_title", "").casefold()]
    if not rows:
        raise SystemExit("No matching source spans found")

    body_path = args.bodies / f"pg{args.pg_id}.txt"
    raw_lines = body_path.read_text(encoding="utf-8", errors="replace").splitlines()
    witness_text = args.witness.read_text(encoding="utf-8", errors="replace")
    witness_tokens = tokens(witness_text)
    witness_hash = hashlib.sha256(args.witness.read_bytes()).hexdigest()
    out = {"gutenberg_id": str(args.pg_id), "witness_path": str(args.witness),
           "witness_sha256": witness_hash, "witness_tokens": len(witness_tokens),
           "comparison_method": "normalized exact-token anchors; candidate discovery/matching only",
           "created_at": datetime.now(timezone.utc).isoformat(), "poems": []}
    for row in rows:
        start, end = int(row["start_line"]), int(row["end_line"])
        source_text = "\n".join(raw_lines[start - 1:end])
        source_tokens = tokens(source_text)
        hits = anchor_hits(source_tokens, witness_tokens, args.anchor_tokens)
        # Report the longest monotone chain of anchor matches as a transparent
        # coverage hint. It is not a proof: shared refrains can create false hits.
        ordered = sorted(hits, key=lambda h: h["source_token_offset"])
        chain = []
        last_source = last_witness = -1
        for hit in ordered:
            if hit["source_token_offset"] > last_source and hit["witness_token_offset"] > last_witness:
                chain.append(hit)
                last_source, last_witness = hit["source_token_offset"], hit["witness_token_offset"]
        first_anchor = next((h for h in hits if h["source_token_offset"] == 0), None)
        tail_start = max(0, len(source_tokens) - args.anchor_tokens)
        ending_anchor = next((h for h in hits if h["source_token_offset"] >= tail_start), None)
        out["poems"].append({
            "title": row.get("poem_title", ""), "author": row.get("poet", ""),
            "source_lines": [start, end], "source_tokens": len(source_tokens),
            "first_anchor_found": first_anchor is not None,
            "ending_anchor_found": ending_anchor is not None,
            "ending_anchor_source_offset": ending_anchor["source_token_offset"] if ending_anchor else None,
            "anchor_hit_count": len(hits), "monotone_anchor_chain_count": len(chain),
            "anchors": hits[:args.max_anchors],
            "assessment": "REVIEW_MATCH_AND_BOUNDARIES" if first_anchor and ending_anchor else "NO_STRONG_MATCH_FOUND",
        })
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Compared {len(rows)} poem span(s); report: {args.out}")
    for poem in out["poems"]:
        print(f"{poem['title']}: {poem['assessment']}; start={poem['first_anchor_found']}, end={poem['ending_anchor_found']}, anchors={poem['anchor_hit_count']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    d = sub.add_parser("discover", help="find candidate independent editions in Internet Archive metadata")
    d.add_argument("--pg-id", required=True)
    d.add_argument("--manifest", type=Path, default=Path("manifests/corpus_B_broad_150.csv"))
    d.add_argument("--title")
    d.add_argument("--author")
    d.add_argument("--limit", type=int, default=10)
    d.add_argument("--out", type=Path, required=True)
    d.set_defaults(func=discover)
    dl = sub.add_parser("download", help="download OCR text for a manually selected Archive item")
    dl.add_argument("--identifier", required=True, help="Internet Archive item identifier chosen from discovery results")
    dl.add_argument("--out", type=Path, required=True)
    dl.add_argument("--max-bytes", type=int, default=50_000_000)
    dl.add_argument("--timeout", type=int, default=60)
    dl.set_defaults(func=download)
    c = sub.add_parser("compare", help="compare selected source spans to a locally cached external text")
    c.add_argument("--pg-id", required=True)
    c.add_argument("--spans", type=Path, default=Path("data/poem_spans_reviewed.csv"))
    c.add_argument("--bodies", type=Path, default=Path("data/prepared/bodies"))
    c.add_argument("--witness", type=Path, required=True)
    c.add_argument("--title", help="optional case-insensitive title substring")
    c.add_argument("--anchor-tokens", type=int, default=10)
    c.add_argument("--max-anchors", type=int, default=100)
    c.add_argument("--out", type=Path, required=True)
    c.set_defaults(func=compare)
    args = parser.parse_args()
    if ((hasattr(args, "limit") and args.limit < 1)
            or (hasattr(args, "anchor_tokens") and args.anchor_tokens < 3)
            or (hasattr(args, "max_bytes") and args.max_bytes < 1)):
        parser.error("limit and max-bytes must be positive; anchor width must be at least 3")
    try:
        args.func(args)
    except (OSError, urllib.error.URLError, json.JSONDecodeError, ValueError) as exc:
        raise SystemExit(f"Error: {exc}") from exc


if __name__ == "__main__":
    main()
