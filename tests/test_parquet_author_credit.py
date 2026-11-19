"""Keep source author credits out of parsed poem text."""
from __future__ import annotations

import csv
import importlib
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
EXPORT = importlib.import_module("scripts.28_create_poems_parquet")
with (ROOT / "manifests/corpus_B_broad_150.csv").open(encoding="utf-8-sig", newline="") as stream:
    BOOKS = list(csv.DictReader(stream))


@pytest.mark.parametrize("book", BOOKS, ids=lambda book: f"PG{book['pg_id']}")
def test_parsed_poems_do_not_contain_standalone_author_credits(book):
    rows, _, _ = EXPORT.build_book_rows(book, ROOT / "data/prepared/bodies")
    observed_exceptions = set()

    for row in rows:
        exception = (
            row["gutenberg_id"],
            row["poem_title"].strip().casefold(),
            EXPORT._normalized_credit(row["author"]),
        )
        for line in row["poem_text"].splitlines():
            if EXPORT.is_author_credit_line(line, row["author"]):
                assert exception in EXPORT.AUTHOR_NAME_TEXT_EXCEPTIONS, (
                    f"PG{row['gutenberg_id']} {row['poem_title']!r} contains author-credit line {line!r}"
                )
                observed_exceptions.add(exception)

    # This author-name line is a deliberate closing signature in the poem.
    expected_for_book = {
        item for item in EXPORT.AUTHOR_NAME_TEXT_EXCEPTIONS if item[0] == str(book["pg_id"])
    }
    assert observed_exceptions == expected_for_book
