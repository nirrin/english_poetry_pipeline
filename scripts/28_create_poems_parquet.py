#!/usr/bin/env python3
"""Write an unverified parser-proposal Parquet file for Corpus B.

Heuristic spans and inferred years are proposals, not source review. The output
is kept under data/runs by default and never overwrites an existing file unless
the caller explicitly opts in.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

parse_book_lines = importlib.import_module("scripts.02c_parse_and_segment").parse_book_lines
from src.corpus.source_profiles import get_profile, prepare_span
from src.corpus.metadata_audit import PoetryVerificationPipeline


# Whitman's name is the final line of this tiny poem by design, not a byline.
AUTHOR_NAME_TEXT_EXCEPTIONS = {
    ("1322", "[come, said my soul]", "waltwhitman"),
}


def _normalized_credit(value: str) -> str:
    import re

    return re.sub(r"[^a-z0-9]", "", (value or "").casefold())


def is_author_credit_line(line: str, author: str) -> bool:
    """Recognize a standalone author name or a ``By Author`` credit line."""
    normalized = _normalized_credit(line)
    author_name = _normalized_credit(author)
    return bool(author_name) and normalized in {author_name, f"by{author_name}"}


def remove_author_credit_lines(text: str, pg_id: str, poem_title: str, author: str) -> str:
    """Remove standalone name/byline lines while preserving known verse signatures."""
    lines = text.splitlines()
    exception = (str(pg_id), poem_title.strip().casefold(), _normalized_credit(author))
    if exception in AUTHOR_NAME_TEXT_EXCEPTIONS:
        return text

    kept = []
    i = 0
    while i < len(lines):
        line = lines[i]
        # Some source title pages print BY and the author's name on separate lines.
        if _normalized_credit(line) == "by" and i + 1 < len(lines):
            if _normalized_credit(lines[i + 1]) == _normalized_credit(author):
                i += 2
                continue
        if not is_author_credit_line(line, author):
            kept.append(line)
        i += 1
    return remove_sidenote_annotations("\n".join(kept).strip("\r\n"))


def remove_sidenote_annotations(text: str) -> str:
    """Remove explicit bracketed editor sidenotes while preserving poem verse."""
    import re

    return re.sub(r"\[\s*Sidenote\s*:[^\]]*\]", "", text, flags=re.I).strip("\r\n")


def build_book_rows(book: dict, bodies_dir: Path) -> tuple[list[dict], int, int]:
    rows = []
    profiled_transforms = 0
    unmatched_profile_spans = 0
    pg_id = str(book["pg_id"]).strip()
    source = bodies_dir / f"pg{pg_id}.txt"
    if not source.is_file():
        raise FileNotFoundError(f"Missing prepared Gutenberg body: {source}")

    source_bytes = source.read_bytes()
    source_hash = hashlib.sha256(source_bytes).hexdigest()
    lines = source_bytes.decode("utf-8").splitlines()
    profile = get_profile(pg_id, source_hash)
    segments = parse_book_lines(lines, {
        "pg_id": pg_id,
        "title": book.get("title", ""),
        "source_type": book.get("source_type", ""),
    })
    for start, end, poem_title in segments:
        poem_text = "\n".join(lines[start - 1:end]).strip("\r\n")
        if profile:
            profiled_work = any(
                work["start"] == start and work["end"] == end
                for work in profile.get("proposed_works", [])
            )
            if profiled_work:
                poem_text, _, _ = prepare_span(poem_text, pg_id, start, end, source_hash)
                profiled_transforms += 1
            else:
                # Keep unaligned draft spans intact; the profile only
                # authorizes edits for its exact, hash-bound work spans.
                unmatched_profile_spans += 1
        poem_text = remove_author_credit_lines(poem_text, pg_id, poem_title, book.get("author", ""))
        rows.append({
            # Stable proposal identity; this is not a canonical poem identity.
            "poem_id": f"proposal_pg{pg_id}_{start:06d}_{end:06d}",
            "gutenberg_id": pg_id,
            "title": book.get("title", "").strip(),
            "author": book.get("author", "").strip(),
            "country": book.get("country", "").strip() or None,
            # This is the collection's publication year as recorded by
            # the corpus manifest; preserve ranges such as "1812–1818".
            "first_publication_year": book.get("first_year_listed", "").strip() or None,
            "poem_title": poem_title,
            "poem_text": poem_text,
        })
    return rows, profiled_transforms, unmatched_profile_spans


def build_rows(manifest_path: Path, bodies_dir: Path) -> tuple[list[dict], int, int]:
    rows = []
    profiled_transforms = 0
    unmatched_profile_spans = 0
    with manifest_path.open(encoding="utf-8-sig", newline="") as stream:
        for book in csv.DictReader(stream):
            book_rows, transformed, unmatched = build_book_rows(book, bodies_dir)
            rows.extend(book_rows)
            profiled_transforms += transformed
            unmatched_profile_spans += unmatched
    return rows, profiled_transforms, unmatched_profile_spans


def main() -> None:
    import pyarrow as pa
    import pyarrow.parquet as pq

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "manifests/corpus_B_broad_150.csv")
    parser.add_argument("--bodies", type=Path, default=ROOT / "data/prepared/bodies")
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "data/runs/parsed_poem_proposals/parsed_poem_proposals.parquet",
        help="New output path; proposals do not replace the canonical corpus by default",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow replacing an existing output file",
    )
    args = parser.parse_args()

    if args.out.exists() and not args.overwrite:
        parser.error(f"Output already exists: {args.out}; choose a new path or pass --overwrite")

    rows, profiled_transforms, unmatched_profile_spans = build_rows(args.manifest, args.bodies)
    import pandas as pd
    df_raw = pd.DataFrame(rows)
    pipeline = PoetryVerificationPipeline(use_online_wikidata=False)
    df_verified = pipeline.process_dataframe(df_raw)

    schema = pa.schema([
        ("poem_id", pa.string()),
        ("gutenberg_id", pa.string()),
        ("title", pa.string()),
        ("author", pa.string()),
        ("country", pa.string()),
        ("first_publication_year", pa.string()),
        ("poem_title", pa.string()),
        ("poem_text", pa.string()),
        ("poem_first_publication_year", pa.string()),
    ])
    table = pa.Table.from_pandas(df_verified, schema=schema, preserve_index=False)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.out.with_name(args.out.name + ".tmp")
    pq.write_table(table, temporary, compression="zstd")
    temporary.replace(args.out)
    print(f"Wrote {len(df_verified):,} unverified parser proposals to {args.out}")
    print("Poem boundaries and inferred dates still require independent review.")
    print(f"Applied exact source-profile transforms to {profiled_transforms:,} poems")
    if unmatched_profile_spans:
        print(f"Preserved {unmatched_profile_spans:,} spans without an exact source-profile match")

    # A short readable preview; the complete poem text remains in the Parquet file.
    print("\nFirst 10 rows (poem text preview):")
    for i, (_, row) in enumerate(df_verified.head(10).iterrows(), start=1):
        excerpt = " ".join(str(row["poem_text"]).split())
        if len(excerpt) > 180:
            excerpt = excerpt[:177] + "..."
        print(
            f"{i}. PG{row['gutenberg_id']} | {row['title']} | {row['author']} | "
            f"{row['country'] or ''} | {row['first_publication_year'] or ''} | "
            f"poem_yr={row['poem_first_publication_year'] or ''} | "
            f"{row['poem_title']} | {excerpt}"
        )


if __name__ == "__main__":
    main()
