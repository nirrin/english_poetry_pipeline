"""Regressions from the Corpus B extraction audit (unverified proposal spans)."""
from __future__ import annotations

import importlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PARSER = importlib.import_module("scripts.02c_parse_and_segment")
CORPUS_B_BODIES = ROOT / "data/corpus_b_separate/prepared/bodies"


def _corpus_b_segments(pg_id: str, title: str):
    path = CORPUS_B_BODIES / f"pg{pg_id}.txt"
    if not path.is_file():
        pytest.skip("Corpus B prepared source is not available")
    lines = path.read_text(encoding="utf-8").splitlines()
    segments = PARSER.parse_book_lines(lines, {"pg_id": pg_id, "title": title})
    return lines, segments


def test_contents_listing_detection_does_not_mistake_indented_verse_for_a_toc():
    toc = [
        "Metrical Letter", "Ballads", "    The Cross Roads", "    Jaspar",
        "    Lord William", "English Eclogues", "    The Old Mansion House",
    ]
    stanza = [
        "CHARADES", "I.", "    Sir Hilary charged at Agincourt;",
        "      Sooth, 'twas an awful day!", "    And though in that old age of sport",
        "    The rufflers of the camp and court", "      Had little time to pray,",
    ]
    assert PARSER._is_contents_listing_span(toc)
    assert not PARSER._is_contents_listing_span(stanza)


def test_editor_and_publisher_material_is_rejected_without_dropping_a_satirical_poem():
    assert PARSER._is_unmistakable_paratext("Prefatory Memoir", ["Prefatory Memoir.", "A prose account."])
    assert PARSER._is_unmistakable_paratext("Note to Page 19", ["NOTE TO PAGE 19.", "An explanatory note."])
    assert PARSER._is_unmistakable_paratext("The Camelot Classics Prospectus", ["PROSPECTUS.", "A Prose Library."])
    assert PARSER._is_unmistakable_paratext(
        "Children's Books Published by Harvey and Darton",
        ["Children's Books Published by Harvey and Darton", "Price 3s. cloth."],
    )
    assert not PARSER._is_unmistakable_paratext(
        "The Catalogue", ["The Catalogue.", '"Come, tell me," says Rosa, as kissing and kist,', "One day she reclined on my breast;"]
    )


def test_numbered_contents_entries_do_not_merge_into_the_next_poem():
    lines, segments = _corpus_b_segments("12622", "Poems")
    target = [s for s in segments if "progress of the rose" in s[2].casefold()]
    assert len(target) == 1
    assert target[0][:2] == (7806, 8056)
    assert "109." not in target[0][2] and "wallflower" not in target[0][2].casefold()
    assert "109.  The Daisy." not in "\n".join(lines[target[0][0] - 1:target[0][1]])


def test_contents_before_the_first_southey_poem_are_not_emitted():
    _, segments = _corpus_b_segments("8639", "Poems, 1799")
    assert not any(start <= 51 for start, _, _ in segments)
    assert any(start == 1569 and title == "Metrical Letter Written from London"
               for start, _, title in segments)


def test_southey_prose_rose_legend_is_removed_and_verse_title_is_restored():
    _, segments = _corpus_b_segments("8639", "Poems, 1799")
    assert (1378, 1393, "The Rose") not in segments
    assert (1395, 1498, "The Rose") in segments


def test_dedication_and_book_title_do_not_join_the_poem_title():
    _, segments = _corpus_b_segments("14616", "Thoughts, Moods and Ideals: Crimes of Leisure")
    confused_dawn = [s for s in segments if s[2].casefold() == "the confused dawn"]
    assert len(confused_dawn) == 1
    assert confused_dawn[0][0] == 26
    assert not any("dedicated" in title.casefold() for _, _, title in segments)


def test_campbell_memoir_and_page_notes_are_not_poems():
    _, segments = _corpus_b_segments("59788", "The Poetical Works of Thomas Campbell")
    assert not any("prefatory memoir" in title.casefold() or "note to page" in title.casefold()
                   for _, _, title in segments)


def test_campbell_analyses_are_not_poems():
    _, segments = _corpus_b_segments("59788", "The Poetical Works of Thomas Campbell")
    assert not any(title.casefold().startswith("analysis of part") for _, _, title in segments)


def test_wilde_bibliographical_note_and_envoi_prose_are_not_a_poem():
    _, segments = _corpus_b_segments("35903", "Rose Leaf and Apple Leaf")
    assert not any("bibliographical note" in title.casefold() for _, _, title in segments)
    assert not any(title.casefold() == "bibliographical note l'envoi" for _, _, title in segments)


@pytest.mark.parametrize(
    ("pg_id", "title", "bad_start"),
    [
        ("24364", "The Louse-Hunters", 1729),
        ("35903", "Rose Leaf and Apple Leaf", 1629),
        ("49684", "Midsummer Nights Dream", 28),
    ],
)
def test_advertisement_and_preface_spans_are_not_poems(pg_id, title, bad_start):
    _, segments = _corpus_b_segments(pg_id, title)
    assert not any(start == bad_start for start, _, _ in segments)


def test_preface_to_an_edition_detector_rejects_a_preface_only_segment():
    lines = ["Midsummer Nights Dream.", "PREFACE TO THE FOURTH EDITION.",
             "The custom of inditing a preface is one which is honoured.",
             "The author returns thanks to the press."]
    assert PARSER._is_unmistakable_paratext("Poem title", lines)


def test_moore_dedication_and_preface_spans_are_not_poems():
    _, segments = _corpus_b_segments("8187", "The Poetical Works of Thomas Moore")
    assert not any(start in {10645, 45241} for start, _, _ in segments)
    assert any(start == 45352 and title == "Corruption An Epistle" for start, _, title in segments)
    assert any(start == 45677 and title == "Intolerance A Satire" for start, _, title in segments)


def test_davidson_publisher_sales_notice_is_not_a_poem():
    _, segments = _corpus_b_segments("43406", "Selected Poems of John Davidson")
    assert not any(start == 1920 for start, _, _ in segments)
    assert PARSER._is_unmistakable_paratext(
        "Recent Poetry Selected Poems of John Davidson",
        ["RECENT POETRY", "SELECTED POEMS OF JOHN DAVIDSON", "12mo",
         "Leather, $1.50 net      Cloth, $1.25 net"],
    )


def test_godding_poem_excludes_the_biographical_notice():
    lines, segments = _corpus_b_segments("20504", "Poems")
    target = [s for s in segments if s[2] == "Miss Delia Woodruff Godding"]
    assert target == [(5461, 5492, "Miss Delia Woodruff Godding")]
    assert "Thine earnest life is over" in "\n".join(lines[target[0][0] - 1:target[0][1]])
    assert "A faithful Teacher" not in "\n".join(lines[target[0][0] - 1:target[0][1]])


def test_columbus_preface_and_argument_are_not_poems():
    _, segments = _corpus_b_segments("13586", "Poems")
    assert not any(start in {3053, 3136} for start, _, _ in segments)
    assert any(start == 3041 for start, _, _ in segments)
    assert any(start == 3091 for start, _, _ in segments)
    assert any(start == 3169 for start, _, _ in segments)


def test_santa_claus_poem_excludes_advertisement_source_note():
    lines, segments = _corpus_b_segments("304", "Rio Grande's Last Race, and Other Verses")
    assert (3628, 3672, "Santa Claus") in segments
    assert not any(start == 3628 and end > 3672 for start, end, _ in segments)
    assert "From a section of Advertisements" not in "\n".join(lines[3627:3672])


def test_spiritualist_declaration_prose_is_not_a_poem():
    lines, segments = _corpus_b_segments("55032", "Poems of Progress")
    assert not any(start == 166 for start, _, _ in segments)
    assert not any(start in {336, 357} for start, _, _ in segments)
    target = [s for s in segments if s[2] == "The Chemistry of Character"]
    assert target == [(380, 444, "The Chemistry of Character")]
    assert "JOHN, and Peter" in "\n".join(lines[target[0][0] - 1:target[0][1]])
    assert "Letter from Galileo" not in "\n".join(lines[target[0][0] - 1:target[0][1]])


@pytest.mark.parametrize(
    ("pg_id", "book_title", "forbidden"),
    [
        ("52601", "Poems", ("biography and comment", "criticism, etc")),
        ("29091", "The Complete Poetical Works of Samuel Taylor Coleridge", ("end of the poems", "empress of russia")),
        ("50162", "Songs of Love and Empire", ("archibald constable",)),
        ("50162", "Songs of Love and Empire", ("imperial defence",)),
        ("35903", "Rose Leaf and Apple Leaf", ("lecture on the english renaissance",)),
        ("56575", "Poems from the Inner Life", ("a word to the world",)),
        ("13310", "The Complete Poetical Works of James Russell Lowell", ("to the reader", "quid, ingens nicotianum")),
    ],
)
def test_reviewed_editorial_regions_are_not_emitted_as_poems(pg_id, book_title, forbidden):
    _, segments = _corpus_b_segments(pg_id, book_title)
    titles = [title.casefold() for _, _, title in segments]
    assert not any(term in title for title in titles for term in forbidden)


def test_sidenote_only_span_is_suppressed_and_inline_sidenote_is_removed():
    _, segments = _corpus_b_segments("8639", "Poems, 1799")
    assert not any("grateful servant" in title.casefold() for _, _, title in segments)

    builder = importlib.import_module("scripts.28_create_poems_parquet")
    source = "THE LAST RIDE.\n[Sidenote: Editorial explanation.]\nI knew of it ages before."
    assert builder.remove_sidenote_annotations(source) == "THE LAST RIDE.\n\nI knew of it ages before."


@pytest.mark.parametrize(
    ("pg_id", "title", "forbidden"),
    [
        ("71008", "The Poems of Winthrop Mackworth Praed (selected)", ("introductory notice", "prospectus", "volumes already issued")),
        ("76716", "The Palace of Fantasy; or, The Bard's Imagery; with Other Poems", ("catalogue", "just published", "historical record")),
        ("77549", "Rhymes for the Nursery", ("children's books published",)),
        ("42301", "Poems", ("stowe catalogue", "european library", "books reduced in price")),
    ],
)
def test_publisher_catalogues_are_not_parsed_as_poems(pg_id, title, forbidden):
    _, segments = _corpus_b_segments(pg_id, title)
    titles = [name.casefold() for _, _, name in segments]
    assert not any(term in name for name in titles for term in forbidden)


def test_embedded_long_poems_keep_their_full_source_spans():
    _, palace = _corpus_b_segments("76716", "The Palace of Fantasy; or, The Bard's Imagery; with Other Poems")
    palace_span = [s for s in palace if s[2] == "The Palace of Fantasy"]
    assert palace_span == [(152, 3144, "The Palace of Fantasy")]

    _, praed = _corpus_b_segments("71008", "The Poems of Winthrop Mackworth Praed (selected)")
    charades = [s for s in praed if s[2] == "Charades"]
    assert charades == [(10089, 10312, "Charades")]


def test_publisher_tail_cut_keeps_verse_and_removes_clustered_ads():
    lines = ["Poem title", "A line of verse."] + [""] * 40 + ["London: Printed by X.", "Catalogue", "Just published", "Price 5s"]
    cut = PARSER._publisher_backmatter_start(lines, 0, len(lines))
    assert cut == 42


def test_dates_under_titles_are_metadata_not_poem_titles():
    assert PARSER.is_date_or_editorial_subtitle("(_July 7th, 1836._)")
    assert PARSER.is_date_or_editorial_subtitle("February 12th, 1838")
    assert not PARSER.is_date_or_editorial_subtitle("The Fourteenth of February")


# ---------------------------------------------------------------------------
# Session audit regressions (2026-12-30): non-poem material discovered across
# Corpus A, Corpus B, and the 111-book 1798–1869 non-canonical expansion
# ---------------------------------------------------------------------------

def test_page_numbered_toc_is_detected_as_contents_listing():
    toc = [
        "  THE FARMER'S BRIDE                                                11",
        "  FAME                                                              13",
        "  THE NARROW DOOR                                                   14",
        "  THE FETE                                                          15",
        "  BESIDE THE BED                                                    20",
        "  IN NUNHEAD CEMETERY                                               21",
    ]
    assert PARSER._is_contents_listing_span(toc)


def test_session_non_poem_paratext_patterns_are_rejected():
    # Back-matter indexes (Lowell gid=13310)
    assert PARSER._is_unmistakable_paratext(
        "Iii. Index To Biglow Papers A",
        ["III. INDEX TO BIGLOW PAPERS", "A.", "A. wants his axe ground."],
    )
    assert PARSER._is_unmistakable_paratext(
        "Zack, Old",
        ["Zack, Old.", "", "INDEX OF FIRST LINES", "A beggar through the world am I,"],
    )
    # Manuscript abbreviations & errata key (Coleridge gid=29091)
    assert PARSER._is_unmistakable_paratext(
        "Abbreviations",
        ["ABBREVIATIONS", "MS. B. M. = MS. preserved in the British Museum."],
    )
    # Bookseller / publisher advertisements with 8vo/12mo muslin (Bartley gid=16735)
    assert PARSER._is_unmistakable_paratext(
        "J.W. Randolph 121 Main Street, Richmond, Va",
        [
            "J.W. RANDOLPH, 121 MAIN STREET, RICHMOND, VA.",
            "offers for sale the following works on Masonry:",
            "THE KNIGHT TEMPLARS' MANUAL, with plates. 12mo. muslin, $1 25",
        ],
    )
    # Prose endorsement / testimonial letters (McGirt gid=53385)
    assert PARSER._is_unmistakable_paratext(
        "Thomas Nelson Page",
        [
            "Mr. James E. McGirt, Philadelphia,",
            "My Dear Sir:--I have given some spare hours to the reading of your poems.",
            "Yours truly, (Col.) A. K. McCLURE.",
        ],
    )
    # Prose-only editorial note (Poe gid=76996) & page endnote (Ingelow gid=13224)
    assert PARSER._is_unmistakable_paratext(
        "Poems Written In Youth",
        [
            "POEMS WRITTEN IN YOUTH",
            "NOTE (1845)",
            "Private reasons have induced me to republish these compositions.—E. A. P.",
        ],
    )
    assert PARSER._is_unmistakable_paratext(
        "Page 425",
        ["PAGE 425.", "This beautiful comparison is taken from The Naturalist on the River Amazons."],
    )
    # Prose-only Argument headnote (Kendall gid=962)
    assert PARSER._is_unmistakable_paratext(
        "Euterpe",
        [
            "Euterpe",
            "Argument.",
            "Hail to thee, Sound! The power of Euterpe in all the scenes of life—ending with an allegorical chorus.",
        ],
    )
    # Orphaned illustration caption mis-parsed as title (Carleton gid=54003)
    assert PARSER._is_unmistakable_paratext(
        'A CLASS IN THE FRONT, WITH THEIR READERS, WERE TELLING..."]',
        ['"A CLASS IN THE FRONT..."]', "Some trailing verse line."],
    )
    # 5-act tragedy & classical translations (Miller gid=79089, Calverley gid=4096)
    assert PARSER._is_unmistakable_paratext(
        "THE SIEGE OF BERWICK OR, THE MURDERED HOSTAGE A Tragedy. IN FIVE ACTS",
        ["THE SIEGE OF BERWICK", "A Tragedy. IN FIVE ACTS"],
    )
    assert PARSER._is_unmistakable_paratext(
        "Translations From Horace",
        ["TRANSLATIONS FROM HORACE", "O fons Bandusiae..."],
    )
    # Biographical sketch & subscriber address (Emerson gid=12843, McIntyre gid=36068)
    assert PARSER._is_unmistakable_paratext(
        "Biographical Sketch",
        ["BIOGRAPHICAL SKETCH.", "Ralph Waldo Emerson was born in Boston in 1803."],
    )
    assert PARSER._is_unmistakable_paratext(
        "Final Address To Our Patrons",
        ["FINAL ADDRESS TO OUR PATRONS.", "To those who have subscribed for our poetic works..."],
    )


def test_real_poems_are_not_falsely_flagged_as_paratext():
    # Genuine verse poems with words like "Postscript", "Catalogue", "Introduction", or "Note"
    assert not PARSER._is_unmistakable_paratext(
        "Postscript, 1887",
        [
            "POSTSCRIPT, 1887.",
            "Curtis, so wrote I thirteen years ago,",
            "Tost it unfinished by, and left it so;",
            "Found lately, I have pieced it out, or tried,",
        ],
    )
    assert not PARSER._is_unmistakable_paratext(
        "The Parted Family",
        [
            "THE PARTED FAMILY.",
            "We are all here!",
            "Father, mother,",
            "Sister, brother,",
            "All who hold each other dear.",
        ],
    )


@pytest.mark.parametrize(
    ("pg_id", "book_title", "forbidden"),
    [
        ("16735", "Lays of Ancient Virginia", ("j.w. randolph", "ancient craft masonry")),
        ("29091", "The Complete Poetical Works of Samuel Taylor Coleridge", ("abbreviations",)),
        ("53385", "Avenging the Maine", ("thomas nelson page", "mr. james e. mcgirt")),
        ("13310", "The Complete Poetical Works of James Russell Lowell", ("index to biglow papers",)),
        ("13224", "Poems by Jean Ingelow, Volume II", ("page 425",)),
    ],
)
def test_session_non_poem_spans_are_excluded_from_real_books(pg_id, book_title, forbidden):
    _, segments = _corpus_b_segments(pg_id, book_title)
    titles = [title.casefold() for _, _, title in segments]
    assert not any(term in title for title in titles for term in forbidden)
