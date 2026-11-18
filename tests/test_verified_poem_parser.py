"""Parser regressions pinned to source-reviewed poem boundaries.

Expected spans come from the source-boundary reviews for PG5720 and PG70266,
not from the parser's own previous output.
"""
from __future__ import annotations

import importlib
from pathlib import Path

import pytest

pytestmark = pytest.mark.corpus

ROOT = Path(__file__).resolve().parents[1]
BODIES = ROOT / "data/prepared/bodies"
parse_lines = importlib.import_module("scripts.02c_parse_and_segment")._parse_book_lines


def _segments(pg_id: str, title: str):
    source = BODIES / f"pg{pg_id}.txt"
    assert source.is_file(), f"Missing frozen source fixture: {source}"
    lines = source.read_text(encoding="utf-8").splitlines()
    return parse_lines(lines, {"pg_id": pg_id, "title": title, "source_type": "poetry_collection"})


def _one_span(segments, name: str):
    matches = [span for span in segments if name.casefold() in span[2].casefold()]
    assert len(matches) == 1, f"Expected one parsed {name!r} span, got {matches}"
    return matches[0]


def test_verified_housman_recruit_ends_before_next_numbered_poem():
    """PG5720 review128: poem III ends at 199; IV begins at line 203."""
    segments = _segments("5720", "A Shropshire Lad")
    assert _one_span(segments, "The Recruit")[:2] == (164, 199)


@pytest.mark.parametrize(
    ("title_fragment", "expected_span"),
    [
        ("Deserted Cottage", (2566, 2686)),
        ("Fortune-Teller", (2691, 2872)),
        ("Poor Marguerite", (2877, 3056)),
        ("Confessor", (3061, 3186)),
        ("Alien Boy", (3305, 3451)),
        ("Granny Grey", (3456, 3602)),
    ],
)
def test_verified_robinson_poems_are_separate_complete_units(title_fragment, expected_span):
    """PG70266 reviews 131–137: adjacent tales must not be swallowed by prior spans."""
    segments = _segments("70266", "Lyrical Tales")
    assert _one_span(segments, title_fragment)[:2] == expected_span
