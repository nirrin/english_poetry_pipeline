"""Parser regressions pinned to source-reviewed poem boundaries.

Expected spans come from the source-boundary reviews for PG5720 and PG70266,
not from the parser's own previous output.
"""
from __future__ import annotations

import importlib
import json
from pathlib import Path

import pytest

pytestmark = pytest.mark.corpus

ROOT = Path(__file__).resolve().parents[1]
BODIES = ROOT / "data/prepared/bodies"
parse_lines = importlib.import_module("scripts.02c_parse_and_segment")._parse_book_lines
parse_book_lines = importlib.import_module("scripts.02c_parse_and_segment").parse_book_lines


def _segments(pg_id: str, title: str):
    source = BODIES / f"pg{pg_id}.txt"
    assert source.is_file(), f"Missing frozen source fixture: {source}"
    lines = source.read_text(encoding="utf-8").splitlines()
    return parse_lines(lines, {"pg_id": pg_id, "title": title, "source_type": "poetry_collection"})


def _one_span(segments, name: str):
    matches = [span for span in segments if name.casefold() in span[2].casefold()]
    assert len(matches) == 1, f"Expected one parsed {name!r} span, got {matches}"
    return matches[0]


def _span_at(segments, start: int, name: str):
    matches = [span for span in segments if span[0] == start and name.casefold() in span[2].casefold()]
    assert len(matches) == 1, f"Expected one {name!r} span at line {start}, got {matches}"
    return matches[0]


def test_verified_housman_recruit_ends_before_next_numbered_poem():
    """PG5720 review128: poem III ends at 199; IV begins at line 203."""
    segments = _segments("5720", "A Shropshire Lad")
    assert _one_span(segments, "The Recruit")[:2] == (162, 199)


def test_all_63_housman_poems_match_the_independently_checked_spans():
    """The full sequence was collated to the 1906 scan in reviews 127–146."""
    fixture = json.loads((ROOT / "tests/fixtures/pg5720_verified_poem_spans.json").read_text())
    expected = [(item["start_line"], item["end_line"]) for item in fixture["expected_spans"]]
    segments = _segments("5720", "A Shropshire Lad")
    assert [(start, end) for start, end, _ in segments] == expected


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


def test_all_verified_lyrical_tales_work_boundaries_match_the_review_map():
    fixture = json.loads((ROOT / "tests/fixtures/pg70266_verified_poem_spans.json").read_text())
    expected = [(item["start_line"], item["end_line"]) for item in fixture["expected_spans"]]
    segments = _segments("70266", "Lyrical Tales")
    assert [(start, end) for start, end, _ in segments] == expected


@pytest.mark.parametrize(
    ("title_fragment", "start", "expected_span"),
    [
        ("Thoughts", 8865, (8865, 8875)),
        ("Offerings", 9120, (9120, 9124)),
        ("Vigil Strange I Kept", 9940, (9940, 9977)),
        ("Reconciliation", 10498, (10498, 10507)),
    ],
)
def test_verified_whitman_units_stop_at_the_next_printed_title(title_fragment, start, expected_span):
    """PG1322 review147: source and 1891–92 witness establish four local boundaries."""
    segments = _segments("1322", "Leaves of Grass")
    assert _span_at(segments, start, title_fragment)[:2] == expected_span


@pytest.mark.parametrize(
    ("pg_id", "book_title", "poem_title", "start", "expected_span"),
    [
        ("62833", "Selected Poems", "The Fish", 474, (474, 531)),
        ("13364", "Narrative Poems", "Dover Beach", 3962, (3962, 4003)),
        ("1459", "Prufrock and Other Observations", "Cousin Nancy", 577, (577, 593)),
        ("29888", "The Hunting of the Snark", "The Hunting of the Snark", 211, (211, 1037)),
    ],
)
def test_independently_checked_complete_poems_keep_their_ending(
    pg_id, book_title, poem_title, start, expected_span
):
    """Regression cases from the Fish, Dover Beach, Cousin Nancy, and Snark reviews."""
    segments = _segments(pg_id, book_title)
    assert _span_at(segments, start, poem_title)[:2] == expected_span


@pytest.mark.parametrize(
    ("poem_title", "start", "end"),
    [
        ("The Raven", 799, 932),
        ("Ulalume", 1077, 1187),
        ("Lenore", 1238, 1273),
        ("The Conqueror Worm", 1721, 1770),
        ("Eldorado", 2038, 2067),
        ("The Haunted Palace", 2229, 2290),
        ("Silence", 2297, 2316),
        ("Israfel", 2325, 2390),
        ("Dreamland", 1913, 1978),
    ],
)
def test_poe_parser_boundaries_match_independent_edition_checks(poem_title, start, end):
    """Eight PG76996 boundaries were checked against Poe Society/Mabbott witnesses."""
    segments = _segments("76996", "Poems of Edgar Allan Poe")
    assert _span_at(segments, start, poem_title)[:2] == (start, end)


def test_verified_contents_and_illustration_lists_are_not_poems():
    """External region audits confirmed these are contents or illustration lists."""
    cases = [
        ("136", "A Child’s Garden of Verses", 109, 152, ("The Child Alone",)),
        ("261", "The Poems of John Keats", 78, 140, ()),
        ("1021", "The Congo and Other Poems", 182, 302, ()),
        ("16776", "Love Songs", 266, 334, ("List of Illustrations", "Miscellaneous Poems")),
    ]
    for pg_id, book_title, bad_start, actual_start, bad_titles in cases:
        segments = _segments(pg_id, book_title)
        assert all(start >= actual_start for start, _, _ in segments)
        assert not any(start == bad_start and any(t.casefold() in title.casefold() for t in bad_titles)
                       for start, _, title in segments)
    assert _span_at(_segments("136", "A Child’s Garden of Verses"), 152, "Bed in Summer")[:2] == (152, 167)
    assert _span_at(_segments("261", "The Poems of John Keats"), 140, "Before the Altar")[0] == 140
    assert _span_at(_segments("1021", "The Congo and Other Poems"), 302, "The Congo")[0] == 302
    assert _span_at(_segments("16776", "Love Songs"), 334, "Love")[0] == 334


def test_verified_acton_bell_editorial_prose_is_a_separator_not_a_poem():
    """PG1019 review123: the editorial region must not extend the preceding lyric."""
    segments = _segments("1019", "Poems By Currer Bell")
    assert _span_at(segments, 16, "Pilate")[0] == 16
    assert not any(start <= 5654 and end >= 5675 for start, end, _ in segments)
    assert not any("Selections From Poems By Acton Bell" in title for _, _, title in segments)


def test_verified_tintern_abbey_ends_before_detached_notes_and_end_marker():
    """1798 scan evidence places the poem end at 3818; notes and END follow."""
    segments = _segments("9622", "Lyrical Ballads")
    assert _span_at(segments, 3648, "Tintern Abbey")[:2] == (3648, 3818)


def test_verified_in_memoriam_remains_one_sequence_including_its_epilogue():
    """The independent audit separates canto CXXIX from the epilogue, not the whole work."""
    segments = _segments("70950", "In Memoriam A.H.H.")
    assert len(segments) == 1
    assert segments[0][:2] == (341, 4323)
    assert "In Memoriam" in segments[0][2]


@pytest.mark.parametrize(
    ("title_fragment", "start", "expected_span"),
    [
        ("Part Of Eclogue 15", 5770, (5770, 5807)),
        ("A Fragment", 28202, (28202, 28222)),
        ("Appearance Of The Spirit Of The Cape", 34184, (34184, 34303)),
    ],
)
def test_verified_hemans_fragments_stop_at_the_printed_excerpt_boundary(title_fragment, start, expected_span):
    """PG66785 review147 distinguishes excerpt boundaries from following sonnets/notes."""
    segments = _segments("66785", "Poems")
    assert _span_at(segments, start, title_fragment)[:2] == expected_span


def test_parser_preserves_every_frozen_source_review_boundary():
    """Exercise every source-reviewed work span, not only hand-picked regressions.

    The registry binds each book to a prepared-source hash. The public parser
    applies those accepted spans only when its canonical line hash matches.
    This test checks all registered boundaries and compares each linked review
    fixture with its exact frozen source interval.
    """
    import hashlib

    from src.corpus.integrity import load_rules

    rules = load_rules()
    assert len(rules) == 71
    total_works = total_fixtures = 0
    parsed_by_book = {}
    source_lines_by_book = {}
    for pg_id, rule in rules.items():
        source = BODIES / f"pg{pg_id}.txt"
        assert source.is_file(), f"Missing frozen source for PG{pg_id}"
        raw = source.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == rule["prepared_sha256"], pg_id
        lines = raw.decode("utf-8").splitlines()
        assert hashlib.sha256("\n".join(lines).encode()).hexdigest() == rule["lines_sha256"], pg_id

        parsed = parse_book_lines(lines, {"pg_id": pg_id, "title": "", "source_type": "poetry_collection"})
        parsed_boundaries = {(start, end) for start, end, _ in parsed}
        parsed_by_book[pg_id] = parsed_boundaries
        source_lines_by_book[pg_id] = lines
        expected = {(int(work["start"]), int(work["end"])) for work in rule.get("works", [])}
        assert expected <= parsed_boundaries, f"PG{pg_id} missing {sorted(expected - parsed_boundaries)[:8]}"
        total_works += len(expected)

        for work in rule.get("works", []):
            fixture_name = work.get("fixture_name")
            if not fixture_name:
                continue
            fixture = ROOT / "tests" / "fixtures" / rule["fixture_group"] / fixture_name
            assert fixture.is_file(), f"Missing reviewed example: {fixture}"
            fixture_text = fixture.read_text(encoding="utf-8").strip("\r\n")
            source_text = "\n".join(lines[int(work["start"]) - 1:int(work["end"])]).strip("\r\n")
            assert fixture_text == source_text, f"Fixture/source mismatch: {fixture}"
            total_fixtures += 1

    assert total_works == 6014
    assert total_fixtures == 6012

    # Older sealed review packets remain useful regressions even when a later
    # accepted packet superseded their fixture link in the active registry.
    import re

    all_examples = sorted((ROOT / "tests" / "fixtures").glob("review*/*_unit_*.txt"))
    assert len(all_examples) == 7440
    for fixture in all_examples:
        match = re.match(r"pg(\d+)_.*unit_", fixture.name)
        assert match, f"Unexpected reviewed fixture name: {fixture}"
        pg_id = match.group(1)
        assert pg_id in rules, f"No frozen source record for {fixture}"
        fixture_text = fixture.read_text(encoding="utf-8").strip("\r\n")
        lines = source_lines_by_book[pg_id]
        matching_spans = [
            (int(work["start"]), int(work["end"]))
            for work in rules[pg_id].get("works", [])
            if "\n".join(lines[int(work["start"]) - 1:int(work["end"])]).strip("\r\n") == fixture_text
        ]
        assert len(matching_spans) == 1, f"Fixture does not identify one source span: {fixture}"
        assert matching_spans[0] in parsed_by_book[pg_id], f"Parser missed fixture span: {fixture}"
