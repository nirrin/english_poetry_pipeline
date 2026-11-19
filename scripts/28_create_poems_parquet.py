#!/usr/bin/env python3
"""Write one parsed poem per Parquet row for Corpus B's downloaded books."""
from __future__ import annotations

import argparse
import csv
import importlib
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

parse_book_lines = importlib.import_module("scripts.02c_parse_and_segment").parse_book_lines


def build_rows(manifest_path: Path, bodies_dir: Path) -> list[dict]:
    rows = []
    with manifest_path.open(encoding="utf-8-sig", newline="") as stream:
        for book in csv.DictReader(stream):
            pg_id = str(book["pg_id"]).strip()
            source = bodies_dir / f"pg{pg_id}.txt"
            if not source.is_file():
                raise FileNotFoundError(f"Missing prepared Gutenberg body: {source}")

            lines = source.read_text(encoding="utf-8").splitlines()
            segments = parse_book_lines(lines, {
                "pg_id": pg_id,
                "title": book.get("title", ""),
                "source_type": book.get("source_type", ""),
            })
            for start, end, poem_title in segments:
                rows.append({
                    "gutenberg_id": pg_id,
                    "title": book.get("title", "").strip(),
                    "author": book.get("author", "").strip(),
                    "country": book.get("country", "").strip() or None,
                    # This is the collection's publication year as recorded by
                    # the corpus manifest; preserve ranges such as "1812–1818".
                    "first_publication_year": book.get("first_year_listed", "").strip() or None,
                    "poem_title": poem_title,
                    "poem_text": "\n".join(lines[start - 1:end]).strip("\r\n"),
                })
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "manifests/corpus_B_broad_150.csv")
    parser.add_argument("--bodies", type=Path, default=ROOT / "data/prepared/bodies")
    parser.add_argument("--out", type=Path, default=ROOT / "data/corpus/parsed_poems.parquet")
    args = parser.parse_args()

    rows = build_rows(args.manifest, args.bodies)
    schema = pa.schema([
        ("gutenberg_id", pa.string()),
        ("title", pa.string()),
        ("author", pa.string()),
        ("country", pa.string()),
        ("first_publication_year", pa.string()),
        ("poem_title", pa.string()),
        ("poem_text", pa.string()),
    ])
    table = pa.Table.from_pylist(rows, schema=schema)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, args.out, compression="zstd")
    print(f"Wrote {len(rows):,} parsed poems to {args.out}")

    # A short readable preview; the complete poem text remains in the Parquet file.
    print("\nFirst 10 rows (poem text preview):")
    for i, row in enumerate(rows[:10], start=1):
        excerpt = " ".join(row["poem_text"].split())
        if len(excerpt) > 180:
            excerpt = excerpt[:177] + "..."
        print(
            f"{i}. PG{row['gutenberg_id']} | {row['title']} | {row['author']} | "
            f"{row['country'] or ''} | {row['first_publication_year'] or ''} | "
            f"{row['poem_title']} | {excerpt}"
        )


if __name__ == "__main__":
    main()
