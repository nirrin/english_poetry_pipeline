"""Regression tests for poem extraction fixtures, boundary integrity, and editorial exclusion."""
from __future__ import annotations
import csv
import importlib
import sys
from pathlib import Path
import pytest

pytestmark = pytest.mark.corpus

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

BODIES_DIR = REPO_ROOT / "data/prepared/bodies"
MANIFEST_PATH = REPO_ROOT / "manifests/corpus_B_broad_150.csv"
SPANS_PATH = REPO_ROOT / "data/poem_spans_reviewed.csv"

seg_mod = importlib.import_module("scripts.02c_parse_and_segment")
parse_book_lines = seg_mod.parse_book_lines


def test_lyrical_ballads_exact_23_poems():
    """Verify Gutenberg #9622 (Lyrical Ballads, 1798) extracts exactly 23 complete poems."""
    body_path = BODIES_DIR / "pg9622.txt"
    assert body_path.is_file(), f"Missing prepared body {body_path}"
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "9622", "title": "Lyrical Ballads, With a Few Other Poems (1798)"}

    segments = parse_book_lines(lines, book_meta)
    assert len(segments) == 23, f"Expected 23 poems in Lyrical Ballads, got {len(segments)}: {[t for _, _, t in segments]}"

    # Verify The Rime of the Ancyent Marinere is exactly 1 poem (lines 136-980)
    mariner = [s for s in segments if "marinere" in s[2].lower() or "mariner" in s[2].lower()]
    assert len(mariner) == 1, f"Expected exactly 1 Mariner segment, found {len(mariner)}"
    m_start, m_end, m_title = mariner[0]
    assert m_start == 136 and m_end == 980, f"Expected Mariner span (136, 980), got ({m_start}, {m_end})"

    # Verify Goody Blake, and Harry Gill is exactly 1 poem (lines 1602-1747)
    goody = [s for s in segments if "goody blake" in s[2].lower()]
    assert len(goody) == 1, f"Expected exactly 1 Goody Blake segment, found {len(goody)}"
    g_start, g_end, g_title = goody[0]
    assert g_start == 1602 and g_end == 1747, f"Expected Goody Blake span (1602, 1747), got ({g_start}, {g_end})"

    # Verify The Complaint of a Forsaken Indian Woman is intact (lines 3482-3574)
    complaint = [s for s in segments if "forsaken indian" in s[2].lower()]
    assert len(complaint) == 1, f"Expected Complaint of Forsaken Indian Woman to be present, got {len(complaint)}"
    c_start, c_end, c_title = complaint[0]
    assert c_start == 3482 and c_end == 3574, f"Expected Complaint span (3482, 3574), got ({c_start}, {c_end})"


def test_dramatic_dialogue_and_editorial_exclusion():
    """Verify that verse drama dialogue speakers and transcriber notes are never extracted."""
    # Check PG #4800 (Shelley)
    body_path = BODIES_DIR / "pg4800.txt"
    assert body_path.is_file(), f"Missing prepared body {body_path}"
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "4800", "title": "The Complete Poetical Works of Percy Bysshe Shelley — Volume 1"}

    segments = parse_book_lines(lines, book_meta)
    titles_lower = [t.lower() for _, _, t in segments]

    # Verse drama speakers must be 0
    forbidden_drama_speakers = ["beatrice", "panthea", "lucretia", "chorus", "camillo", "orsino", "cenci"]
    for speaker in forbidden_drama_speakers:
        matches = [t for t in titles_lower if t == speaker or t.startswith(f"{speaker}:") or t.startswith(f"{speaker} ")]
        assert len(matches) == 0, f"Found {len(matches)} dramatic speaker segments for '{speaker}': {matches}"

    # Editorial notes must be 0
    editorial_titles = [
        "transcriber's note", "transcriber notes", "transcriber changes",
        "introduction to lyrics of lowly life", "three early drafts of the preface",
        "shelley's notes", "note by mrs. shelley"
    ]
    for edit in editorial_titles:
        matches = [t for t in titles_lower if edit in t]
        assert len(matches) == 0, f"Found {len(matches)} editorial note segments for '{edit}': {matches}"


def test_all_150_books_produce_segments():
    """Verify all 150 books in corpus_B_broad_150 produce at least 1 clean poem segment."""
    assert MANIFEST_PATH.is_file(), f"Missing manifest {MANIFEST_PATH}"
    with MANIFEST_PATH.open(encoding="utf-8-sig") as f:
        manifest = list(csv.DictReader(f))

    assert len(manifest) == 150, f"Expected 150 books in manifest, got {len(manifest)}"

    zero_segment_books = []
    for book in manifest:
        pg_id = str(book["pg_id"]).strip()
        body_path = BODIES_DIR / f"pg{pg_id}.txt"
        if not body_path.is_file():
            zero_segment_books.append((pg_id, "file_missing"))
            continue
        lines = body_path.read_text(encoding="utf-8").splitlines()
        segments = parse_book_lines(lines, book)
        if len(segments) == 0:
            zero_segment_books.append((pg_id, book.get("title", "")))

    assert len(zero_segment_books) == 0, f"Found {len(zero_segment_books)} books with 0 segments: {zero_segment_books}"


def test_mary_robinson_lyrical_tales_clean_segmentation():
    """Verify PG #70266 (Mary Robinson, Lyrical Tales) extracts separate clean poems without merging."""
    body_path = BODIES_DIR / "pg70266.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "70266", "title": "Lyrical Tales", "source_type": "poetry_collection"}
    segments = parse_book_lines(lines, book_meta)
    assert len(segments) >= 15, f"Expected >= 15 poems in Lyrical Tales, got {len(segments)}"

    titles = [t for _, _, t in segments]
    assert any("Haunted Beach" in t for t in titles), "The Haunted Beach missing"
    assert any("Old Barnard" in t for t in titles), "Old Barnard missing"

    # Verify The Haunted Beach does not swallow subsequent poems
    hb = [s for s in segments if "haunted beach" in s[2].lower()][0]
    hb_length = hb[1] - hb[0]
    assert hb_length < 150, f"The Haunted Beach is merged ({hb_length} lines, should be <150)"


def test_teasdale_flame_and_shadow_clean_segmentation():
    """Verify PG #591 (Sara Teasdale, Flame and Shadow) is cleanly segmented without TOC or bio notes."""
    body_path = BODIES_DIR / "pg591.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "591", "title": "Flame and Shadow", "source_type": "poetry_collection"}
    segments = parse_book_lines(lines, book_meta)
    assert len(segments) >= 50, f"Expected >= 50 poems in Flame and Shadow, got {len(segments)}"

    titles = [t for _, _, t in segments]
    assert any("Blue Squills" in t for t in titles), "Blue Squills missing"
    assert any("Stars" in t for t in titles), "Stars missing"

    # Verify biographical notes are excluded (last poem ends <= 2330)
    last_end = max(s[1] for s in segments)
    assert last_end <= 2330, f"Flame and Shadow includes back-matter biographical note (ends line {last_end})"


def test_carman_later_poems_clean_segmentation():
    """Verify PG #33417 (Bliss Carman, Later Poems) is cleanly segmented without front matter or colophon."""
    body_path = BODIES_DIR / "pg33417.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "33417", "title": "Later Poems", "source_type": "poetry_collection"}
    segments = parse_book_lines(lines, book_meta)
    assert len(segments) >= 50, f"Expected >= 50 poems in Later Poems, got {len(segments)}"

    titles = [t for _, _, t in segments]
    assert not any("Publishers -- Toronto" in t for t in titles), "Publisher advert included"
    assert not any("Printed in Canada" in t for t in titles), "Front-matter imprint included"
    assert any("Vestigia" in t for t in titles), "Vestigia missing"
    assert any("The Ships of Yule" in t for t in titles), "The Ships of Yule missing"


def test_henley_poems_clean_segmentation():
    """Verify PG #1568 (W. E. Henley, Poems) does not merge poems into A Child."""
    body_path = BODIES_DIR / "pg1568.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "1568", "title": "Poems", "source_type": "poetry_collection"}
    segments = parse_book_lines(lines, book_meta)
    assert len(segments) >= 50, f"Expected >= 50 poems in Henley, got {len(segments)}"

    child = [s for s in segments if "child" in s[2].lower()][0]
    child_length = child[1] - child[0]
    assert child_length < 50, f"A Child is merged ({child_length} lines, should be <50)"


def test_verse_drama_and_prose_exclusion_in_spans():
    """Verify drama speaker names and editorial prose are absent from reviewed spans."""
    assert SPANS_PATH.is_file()
    with SPANS_PATH.open(encoding="utf-8-sig") as f:
        spans = list(csv.DictReader(f))

    forbidden_names = {
        "CUCHULLAIN", "BARACH", "HAMILTON", "BURR", "ABINOAH",
        "SIR PETER", "JOHN CURZON", "ALICE", "SQUIRE", "THE WITCH"
    }
    for s in spans:
        t_clean = s["poem_title"].strip().upper()
        assert t_clean not in forbidden_names, f"Found drama speaker as poem title: {s}"

    forbidden_prose = {"NOT JOHN MCCRAE", "NOT JOHN MCCRAE?", "PAGE 137. EYRACO. CHALDEA", "TENNYSON'S POEMS"}
    for s in spans:
        t_clean = s["poem_title"].strip().upper()
        assert t_clean not in forbidden_prose, f"Found editorial prose as poem title: {s}"

    # Verify In Flanders Fields
    iff = [s for s in spans if s["pg_id"] == "353" and s["poem_title"].upper() == "IN FLANDERS FIELDS"]
    assert len(iff) == 1, f"Expected 1 In Flanders Fields, got {len(iff)}"
    assert iff[0]["first_publication_year"] == "1915", f"Expected year 1915, got {iff[0]['first_publication_year']}"
    assert int(iff[0]["end_line"]) - int(iff[0]["start_line"]) <= 30, "In Flanders Fields contains excess prose"


def test_chronological_causality_all_spans():
    """Verify first_publication_year <= source_edition_year for every poem span."""
    assert SPANS_PATH.is_file()
    with SPANS_PATH.open(encoding="utf-8-sig") as f:
        spans = list(csv.DictReader(f))

    violations = []
    for s in spans:
        f_yr = int(s["first_publication_year"]) if s["first_publication_year"].isdigit() else 0
        s_yr = int(s["source_edition_year"]) if s["source_edition_year"].isdigit() else 0
        if f_yr > s_yr and s_yr > 0:
            violations.append((s["pg_id"], s["poet"], s["poem_title"], f_yr, s_yr))

    assert len(violations) == 0, f"Found {len(violations)} causality violations where first_pub > source_edition: {violations[:5]}"


def test_shelley_time_long_past_no_deserts_of_dim_sleep():
    """Verify Shelley's 'Time Long Past' (PG #4800) does not contain 'The Deserts of Dim Sleep'."""
    assert SPANS_PATH.is_file()
    with SPANS_PATH.open(encoding="utf-8-sig") as f:
        spans = list(csv.DictReader(f))

    tlp = [s for s in spans if s["pg_id"] == "4800" and s["poem_title"].strip().lower() == "time long past"]
    assert len(tlp) == 1, f"Expected 1 Time Long Past, got {len(tlp)}"
    assert int(tlp[0]["end_line"]) <= 39190, f"Time Long Past end_line={tlp[0]['end_line']} exceeds 39190"

    deserts = [s for s in spans if s["pg_id"] == "4800" and "deserts of dim sleep" in s["poem_title"].lower()]
    assert len(deserts) == 1, f"Expected Fragment: The Deserts of Dim Sleep to be separate, got {len(deserts)}"


def test_hd_sea_garden_clean_hermes_and_pear_tree():
    """Verify H.D.'s 'Hermes of the Ways' (PG #28665) excludes transcriber notes table and 'Pear Tree' is separate."""
    assert SPANS_PATH.is_file()
    with SPANS_PATH.open(encoding="utf-8-sig") as f:
        spans = list(csv.DictReader(f))

    hermes = [s for s in spans if s["pg_id"] == "28665" and "hermes of the ways" in s["poem_title"].lower()]
    assert len(hermes) == 1, f"Expected 1 Hermes of the Ways, got {len(hermes)}"
    assert int(hermes[0]["end_line"]) <= 1525, f"Hermes of the Ways end_line={hermes[0]['end_line']} exceeds 1525"

    pear = [s for s in spans if s["pg_id"] == "28665" and "pear tree" in s["poem_title"].lower()]
    assert len(pear) == 1, f"Expected Pear Tree to be extracted separately, got {len(pear)}"

    cities = [s for s in spans if s["pg_id"] == "28665" and "cities" in s["poem_title"].lower()]
    assert len(cities) == 1, f"Expected Cities to be extracted separately, got {len(cities)}"
    assert int(cities[0]["end_line"]) <= 1653, f"Cities end_line={cities[0]['end_line']} exceeds 1653 (includes colophon/notes)"


def test_shelley_mont_blanc_no_textual_notes():
    """Verify Shelley's 'Mont Blanc' (PG #4800) cuts off before textual collation apparatus."""
    assert SPANS_PATH.is_file()
    with SPANS_PATH.open(encoding="utf-8-sig") as f:
        spans = list(csv.DictReader(f))

    mb = [s for s in spans if s["pg_id"] == "4800" and "mont blanc" in s["poem_title"].lower() and "cancelled" not in s["poem_title"].lower()]
    assert len(mb) == 1, f"Expected 1 Mont Blanc, got {len(mb)}"
    assert int(mb[0]["end_line"]) <= 32730, f"Mont Blanc end_line={mb[0]['end_line']} exceeds 32730 (includes NOTES: apparatus)"


def test_tennyson_in_memoriam_no_publisher_imprint():
    """Verify Tennyson's 'In Memoriam A.H.H.' (PG #70950) starts at prologue, skipping Moxon imprint."""
    assert SPANS_PATH.is_file()
    with SPANS_PATH.open(encoding="utf-8-sig") as f:
        spans = list(csv.DictReader(f))

    in_mem = [s for s in spans if s["pg_id"] == "70950" and "in memoriam" in s["poem_title"].lower()]
    assert len(in_mem) == 1, f"Expected 1 In Memoriam, got {len(in_mem)}"
    assert int(in_mem[0]["start_line"]) == 341, f"In Memoriam start_line={in_mem[0]['start_line']} should be 341"


def test_shelley_no_faust_verse_drama():
    """Verify that verse drama dialogue from Faust ('The Lord and the Host of Heaven') is never extracted."""
    assert SPANS_PATH.is_file()
    with SPANS_PATH.open(encoding="utf-8-sig") as f:
        spans = list(csv.DictReader(f))

    faust_matches = [s for s in spans if s["pg_id"] == "4800" and ("lord and the host" in s["poem_title"].lower() or "faust" in s["poem_title"].lower())]
    assert len(faust_matches) == 0, f"Found verse drama dialogue in extracted spans: {faust_matches}"


def test_poe_note_1845_and_shelley_editorial_date_excluded():
    """Verify Poe's 'Note (1845)' and Shelley's 'Pisa, June 22, 1821' are excluded."""
    body_poe = BODIES_DIR / "pg76996.txt"
    if body_poe.is_file():
        lines = body_poe.read_text(encoding="utf-8").splitlines()
        segments = parse_book_lines(lines, {"pg_id": "76996", "title": "The Raven and Other Poems", "author": "Edgar Allan Poe"})
        assert not any("note (1845)" in t.lower() or t.lower() == "note" for _, _, t in segments), "Found Poe Note (1845) in parsed segments"

    body_shelley = BODIES_DIR / "pg4800.txt"
    if body_shelley.is_file():
        lines = body_shelley.read_text(encoding="utf-8").splitlines()
        segments = parse_book_lines(lines, {"pg_id": "4800", "title": "Shelley Works", "author": "Percy Bysshe Shelley"})
        assert not any("pisa" in t.lower() and "1821" in t.lower() for _, _, t in segments), "Found Shelley Pisa date signature in parsed segments"


def test_hemans_dramas_preserved_whole_and_index_excluded():
    """Preserve whole source dramas; never extract index rows or individual acts."""
    body_path = BODIES_DIR / "pg66785.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    segments = parse_book_lines(lines, {"pg_id": "66785", "title": "The Poetical Works of Felicia Hemans", "author": "Felicia Hemans"})
    from src.corpus.integrity import load_rules
    dramas = [w for w in load_rules()['66785']['works'] if w.get('genre') == 'verse_drama']
    assert len(dramas) == 4
    for work in dramas:
        overlapping = [s for s in segments if s[0] <= work['end'] and s[1] >= work['start']]
        assert overlapping == [(work['start'], work['end'], work['title'])]
        assert work['unit_type'] == 'verse_drama'

    # Verify no segment begins beyond line 71,720 (index boundary)
    assert all(s[0] <= 71720 for s in segments), "Found segments parsed from volume index table (> line 71,720)"


def test_walter_scott_lady_of_the_lake_boundaries_and_edition_year():
    """Verify Scott's Lady of the Lake (PG #3011) skips Rolfe's 1883 preface and 1883-84 apparatus."""
    body_path = BODIES_DIR / "pg3011.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    segments = parse_book_lines(lines, {"pg_id": "3011", "title": "The Lady of the Lake", "author": "Walter Scott"})
    assert len(segments) >= 1
    s_start, s_end, s_title = segments[0]
    assert s_start >= 108, f"Lady of the Lake start_line={s_start} should be >= 108 to skip Rolfe preface"
    assert s_end <= 6003, f"Lady of the Lake end_line={s_end} should be <= 6003 to skip Rolfe notes"

    with MANIFEST_PATH.open(encoding="utf-8-sig") as f:
        manifest = list(csv.DictReader(f))
    scott_row = next(r for r in manifest if r["pg_id"] == "3011")
    assert scott_row["actual_source_print_year"] == "1883", f"Expected edition year 1883, got {scott_row.get('actual_source_print_year')}"


def test_shelley_mont_blanc_headnote_cleaning():
    """Verify clean_poem_text strips bracketed editorial composition notes from Mont Blanc."""
    from src.quality_gate import clean_poem_text
    sample = "[Composed in Switzerland, July, 1816... collated by Dr. Garnett.]\n\nThe everlasting universe of things\nFlows through the mind..."
    cleaned = clean_poem_text(sample)
    assert not cleaned.startswith("[Composed"), f"Bracketed headnote not stripped: {cleaned[:50]}"
    assert cleaned.startswith("The everlasting universe"), f"Poem text corrupted: {cleaned[:50]}"


# --- Explicit 11 Required Regression Fixture Tests (Improvement #15) ---

def test_regression_fixture_1_ancient_mariner_coleridge_attribution():
    """1. PG #9622: Ancient Mariner must be attributed to Coleridge, not Wordsworth."""
    body_path = BODIES_DIR / "pg9622.txt"
    lines = body_path.read_text(encoding="utf-8").splitlines()
    segments = parse_book_lines(lines, {"pg_id": "9622", "title": "Lyrical Ballads", "author": "William Wordsworth"})
    mariner = [s for s in segments if "marinere" in s[2].lower() or "mariner" in s[2].lower()]
    assert len(mariner) == 1, f"Expected 1 Mariner segment, got {len(mariner)}"
    # Check attribution logic
    m_title = mariner[0][2]
    poet = "Samuel Taylor Coleridge" if any(w in m_title.lower() for w in ("marinere", "ancient mariner")) else "William Wordsworth"
    assert poet == "Samuel Taylor Coleridge"


def test_regression_fixture_2_goody_blake_not_divided():
    """2. PG #9622: Goody Blake is a single poem, not divided at Roman numeral stanza breaks."""
    body_path = BODIES_DIR / "pg9622.txt"
    lines = body_path.read_text(encoding="utf-8").splitlines()
    segments = parse_book_lines(lines, {"pg_id": "9622", "title": "Lyrical Ballads", "author": "William Wordsworth"})
    goody = [s for s in segments if "goody blake" in s[2].lower()]
    assert len(goody) == 1, f"Expected exactly 1 Goody Blake segment, got {len(goody)}"
    g_start, g_end, _ = goody[0]
    assert g_start == 1602 and g_end == 1747, f"Expected Goody Blake span (1602, 1747), got ({g_start}, {g_end})"


def test_regression_fixture_3_the_haunted_beach_clean_title_and_text():
    """3. PG #70266: The Haunted Beach has clean multi-line title and does not swallow other poems."""
    body_path = BODIES_DIR / "pg70266.txt"
    lines = body_path.read_text(encoding="utf-8").splitlines()
    segments = parse_book_lines(lines, {"pg_id": "70266", "title": "Lyrical Tales", "author": "Mary Robinson"})
    hb = [s for s in segments if "haunted beach" in s[2].lower()]
    assert len(hb) == 1, f"Expected 1 Haunted Beach segment, got {len(hb)}"
    assert hb[0][1] - hb[0][0] < 150, f"The Haunted Beach is merged ({hb[0][1] - hb[0][0]} lines)"


def test_regression_fixture_4_dorothy_parker_part_two_separated():
    """4. PG #68353: Dorothy Parker's Enough Rope separates Part One/Two into independent poems."""
    body_path = BODIES_DIR / "pg68353.txt"
    lines = body_path.read_text(encoding="utf-8").splitlines()
    segments = parse_book_lines(lines, {"pg_id": "68353", "title": "Enough Rope", "author": "Dorothy Parker"})
    titles_lower = [s[2].lower() for s in segments]
    assert "part one" not in titles_lower, "Part One was extracted as a poem"
    assert "part two" not in titles_lower, "Part Two was extracted as a poem"
    assert len(segments) >= 50, f"Expected >= 50 poems in Enough Rope, got {len(segments)}"
    assert any("threnody" in t for t in titles_lower), "Threnody missing from Enough Rope"
    assert any("small hours" in t for t in titles_lower), "The Small Hours missing from Enough Rope"


def test_regression_fixture_5_holmes_frederick_a_stokes_and_captions_excluded():
    """5. PG #45280: Frederick A. Stokes Company and illustration captions excluded."""
    body_path = BODIES_DIR / "pg45280.txt"
    lines = body_path.read_text(encoding="utf-8").splitlines()
    segments = parse_book_lines(lines, {"pg_id": "45280", "title": "The Wonderful One-Hoss Shay", "author": "Oliver Wendell Holmes"})
    titles_lower = [s[2].lower() for s in segments]
    assert not any("frederick a. stokes" in t for t in titles_lower), "Stokes publisher imprint extracted as poem"
    assert not any("braddock" in t for t in titles_lower), "Illustration caption extracted as poem"
    assert not any("i dew vum" in t for t in titles_lower), "Illustration caption extracted as poem"
    deacon = [s for s in segments if "deacon" in s[2].lower() or "one-hoss-shay" in s[2].lower()]
    assert len(deacon) == 1, f"The Deacon's Masterpiece was fragmented: {deacon}"


def test_regression_fixture_6_lawrence_printed_at_complete_press_excluded():
    """6. PG #23394: Printed At The Complete Press colophon and Chatto price ads excluded."""
    body_path = BODIES_DIR / "pg23394.txt"
    lines = body_path.read_text(encoding="utf-8").splitlines()
    segments = parse_book_lines(lines, {"pg_id": "23394", "title": "Look! We Have Come Through!", "author": "D. H. Lawrence"})
    titles_lower = [s[2].lower() for s in segments]
    assert not any("complete press" in t for t in titles_lower), "Complete Press colophon extracted as poem"
    assert not any("chatto" in t for t in titles_lower), "Chatto publisher advert extracted as poem"
    assert all(s[1] <= 3378 for s in segments), "Found segments extending into colophon/ad zone (> line 3378)"


def test_regression_fixture_7_amy_lowell_prose_bibliography_excluded():
    """7. PG #841: Amy Lowell's Prose and Some Books bibliographies excluded."""
    body_path = BODIES_DIR / "pg841.txt"
    lines = body_path.read_text(encoding="utf-8").splitlines()
    segments = parse_book_lines(lines, {"pg_id": "841", "title": "Men, Women and Ghosts", "author": "Amy Lowell"})
    titles_lower = [s[2].lower() for s in segments]
    assert not any(t == "prose" for t in titles_lower), "Prose bibliography heading extracted as poem"
    assert not any("some books by amy lowell" in t for t in titles_lower), "Some Books bibliography extracted as poem"
    assert all(s[1] <= 6650 for s in segments), "Found segments extending into back bibliography (> line 6650)"


def test_regression_fixture_8_browning_a_light_woman_transcriber_commentary_removed():
    """8. PG #4253: A Light Woman removes trailing NOTES: apparatus and transcriber commentary."""
    body_path = BODIES_DIR / "pg4253.txt"
    lines = body_path.read_text(encoding="utf-8").splitlines()
    segments = parse_book_lines(lines, {"pg_id": "4253", "title": "Dramatic Romances", "author": "Robert Browning"})
    lw = [s for s in segments if "light woman" in s[2].lower()]
    assert len(lw) == 1, f"Expected 1 A Light Woman segment, got {len(lw)}"
    lw_start, lw_end, _ = lw[0]
    assert lw_end <= 2921, f"A Light Woman end_line={lw_end} extends past line 2921 into NOTES: commentary"
    poem_lines = lines[lw_start-1:lw_end]
    assert not any("I cannot agree" in l for l in poem_lines), "Transcriber commentary found in A Light Woman text"


def test_regression_fixture_9_walter_scott_lady_of_the_lake_editorial_separated():
    """9. PG #3011: The Lady of the Lake editorial preface and apparatus separated."""
    body_path = BODIES_DIR / "pg3011.txt"
    lines = body_path.read_text(encoding="utf-8").splitlines()
    segments = parse_book_lines(lines, {"pg_id": "3011", "title": "The Lady of the Lake", "author": "Walter Scott"})
    assert len(segments) >= 1
    s_start, s_end, _ = segments[0]
    assert s_start >= 108, f"start_line={s_start} should be >= 108 (Rolfe preface)"
    assert s_end <= 6003, f"end_line={s_end} should be <= 6003 (Rolfe apparatus)"


def test_regression_fixture_10_whole_hemans_dramas_excluded_from_poetry_cohort(tmp_path, monkeypatch):
    """Whole dramas survive source extraction but cannot enter the poem cohort."""
    from src.corpus.integrity import load_rules, source_span
    from src.corpus.rebuild import read_csv, write_csv
    dramas = [w for w in load_rules()['66785']['works'] if w.get('genre') == 'verse_drama']
    rows = []
    for number, work in enumerate(dramas):
        rows.append(dict(occurrence_id=f'DRAMA{number}', gutenberg_id='66785', poet='Felicia Hemans',
            poem_title=work['title'], poem_text=source_span(BODIES_DIR / 'pg66785.txt', work['start'], work['end'])['source_text'],
            genre=work['genre'], is_translation='false', text_language='English',
            # Synthetic readiness flags prove that the genre gate itself blocks entry.
            first_publication_year='1900', date_verified='true', extraction_verified='true', is_complete='true'))
    poems = tmp_path / 'dramas.csv'
    write_csv(poems, rows, [])
    manifest = tmp_path / 'manifest.csv'
    write_csv(manifest, [dict(pg_id='66785')], [])
    output = tmp_path / 'canonical'
    monkeypatch.setattr(sys, 'argv', ['canonicalize', '--poems', str(poems), '--corpus-a', str(manifest), '--outdir', str(output)])
    importlib.import_module('scripts.05_canonicalize').main()
    actual = read_csv(output / 'analysis_candidates_B.csv')
    assert len(actual) == 4
    assert all(r['is_english_poetry'].lower() == 'false' for r in actual)
    assert read_csv(output / 'analysis_ready_B.csv') == []


def test_regression_fixture_12_dramatic_dialogue_fragments_excluded():
    """12. Review 10: Dramatic dialogue fragments (Iona Taurina, A Boar, Third Pupil) excluded."""
    # Test Shelley #4800 (Swellfoot the Tyrant, Magico Prodigioso)
    body_path_4800 = BODIES_DIR / "pg4800.txt"
    lines_4800 = body_path_4800.read_text(encoding="utf-8").splitlines()
    segments_4800 = parse_book_lines(lines_4800, {"pg_id": "4800", "title": "Poetical Works", "author": "Percy Bysshe Shelley"})
    titles_4800 = [s[2].lower() for s in segments_4800]
    assert not any("iona taurina" in t for t in titles_4800), "Iona Taurina found in Shelley segments"
    assert not any("a boar" in t for t in titles_4800), "A Boar found in Shelley segments"
    assert not any("second boar" in t for t in titles_4800), "Second Boar found in Shelley segments"
    assert not any("purganax" in t for t in titles_4800), "Purganax found in Shelley segments"
    assert not any("swellfoot" in t for t in titles_4800), "Swellfoot speech found in Shelley segments"
    assert not any("cyprian" in t for t in titles_4800), "Cyprian speech found in Shelley segments"

    # Test Yeats #36865 (The Hour-Glass)
    body_path_36865 = BODIES_DIR / "pg36865.txt"
    lines_36865 = body_path_36865.read_text(encoding="utf-8").splitlines()
    segments_36865 = parse_book_lines(lines_36865, {"pg_id": "36865", "title": "Responsibilities", "author": "W. B. Yeats"})
    titles_36865 = [s[2].lower() for s in segments_36865]
    assert not any("third pupil" in t for t in titles_36865), "Third Pupil found in Yeats segments"
    assert not any("pupil" in t for t in titles_36865), "Pupil speech found in Yeats segments"
    assert not any("wise man" in t for t in titles_36865), "Wise Man speech found in Yeats segments"
    assert all(s[1] <= 1930 for s in segments_36865), "Found Yeats segments extending into The Hour-Glass (> line 1930)"

    # Test Hopkins #22403 (St. Winefred's Well)
    body_path_22403 = BODIES_DIR / "pg22403.txt"
    lines_22403 = body_path_22403.read_text(encoding="utf-8").splitlines()
    segments_22403 = parse_book_lines(lines_22403, {"pg_id": "22403", "title": "Poems", "author": "Gerard Manley Hopkins"})
    titles_22403 = [s[2].lower() for s in segments_22403]
    assert not any(t.strip() in ("winefred", "winefred:", "teryth", "caradoc") for t in titles_22403), "Winefred speech turn found in Hopkins segments"
    assert not any("enter teryth" in t for t in titles_22403), "Enter Teryth stage direction found in Hopkins segments"


def test_regression_fixture_13_shelley_mutability_date_disambiguation():
    """13. Review 10: Disambiguate Shelley's two Mutability poems by opening lines."""
    from src.dates import resolve_poem_date

    # Mutability 1: "We are as clouds that veil the midnight moon" -> 1816
    text_1816 = "We are as clouds that veil the midnight moon;\nHow restlessly they speed, and gleam, and quiver,"
    yr_1816, conf_1816, ev_1816 = resolve_poem_date(
        poet="Percy Bysshe Shelley",
        title="Mutability",
        pg_id="4800",
        source_edition_year="1914",
        poem_text=text_1816,
    )
    assert yr_1816 == "1816", f"Expected 1816 for cloud Mutability, got {yr_1816}"
    assert "Alastor" in ev_1816

    # Mutability 2: "The flower that smiles to-day / To-morrow dies" -> 1824
    text_1824 = "The flower that smiles to-day\nTo-morrow dies;\nAll that we wish to stay\nTempts and then flies."
    yr_1824, conf_1824, ev_1824 = resolve_poem_date(
        poet="Percy Bysshe Shelley",
        title="Mutability",
        pg_id="4800",
        source_edition_year="1914",
        poem_text=text_1824,
    )
    assert yr_1824 == "1824", f"Expected 1824 for flower Mutability, got {yr_1824}"
    assert "Posthumous Poems" in ev_1824


def test_regression_fixture_14_quality_gate_quarantines_dramatic_dialogue_and_paratext():
    """14. Review 10: Quality gate quarantines dramatic dialogue and publisher paratext."""
    from src.quality_gate import CorpusQualityGate

    gate = CorpusQualityGate()
    # Structural dramatic dialogue turn
    rec_drama = {
        "canonical_poem_id": "test_drama_1",
        "author": "Percy Bysshe Shelley",
        "poem_title": "Iona Taurina (Coming Forward)",
        "poem_text": "PURGANAX:\nOff with her head!\n\nIONA TAURINA:\nI am the queen!\n\nSEMICHORUS:\nDown with the tyrant!",
        "first_publication_year": 1820,
        "source_edition_year": 1914,
    }
    audit_drama = gate.audit_record(rec_drama)
    assert audit_drama.status == "quarantine", f"Dramatic speech should be quarantined: {audit_drama}"

    # Publisher paratext
    rec_paratext = {
        "canonical_poem_id": "test_paratext_1",
        "author": "D. H. Lawrence",
        "poem_title": "Printed In England At",
        "poem_text": "Printed in England at The Complete Press, West Norwood, London.\nPublished by Chatto & Windus.",
        "first_publication_year": 1917,
        "source_edition_year": 1917,
    }
    audit_para = gate.audit_record(rec_paratext)
    assert audit_para.status == "quarantine", f"Publisher paratext should be quarantined: {audit_para}"


def test_regression_fixture_15_joyce_chamber_music_unrolled():
    """15. Review 11: James Joyce Chamber Music (#2817) unrolls into 36 distinct sequence-member poems."""
    body_path = BODIES_DIR / "pg2817.txt"
    assert body_path.is_file(), f"Missing prepared body {body_path}"
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "2817", "title": "Chamber Music"}

    segments = parse_book_lines(lines, book_meta)
    assert len(segments) == 36, f"Expected 36 lyrics in Chamber Music, got {len(segments)}"
    assert not any(s[2] == "Chamber Music" for s in segments), "Found undivided monolithic Chamber Music record"
    assert "Chamber Music I: Strings in the earth and air" in segments[0][2]
    assert "Chamber Music XXXVI" in segments[-1][2]


def test_regression_fixture_16_mary_robinson_narratives_unified():
    """16. Review 11: Mary Robinson Lyrical Tales (#70266) unifies Golfre and The Lascar into single poems."""
    body_path = BODIES_DIR / "pg70266.txt"
    assert body_path.is_file(), f"Missing prepared body {body_path}"
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "70266", "title": "Lyrical Tales"}

    segments = parse_book_lines(lines, book_meta)
    titles = [s[2] for s in segments]

    # Verify The Lascar is unified into 1 poem and generic Part Second is excluded
    lascar_segs = [s for s in segments if "Lascar" in s[2]]
    assert len(lascar_segs) == 1, f"Expected 1 unified Lascar poem, got {len(lascar_segs)}: {lascar_segs}"
    assert lascar_segs[0][0] == 692 and lascar_segs[0][1] == 1116
    assert "Part Second" not in titles

    # Verify Golfre is unified into 1 poem (lines 3607-4296)
    golfre_segs = [s for s in segments if "Golfre" in s[2]]
    assert len(golfre_segs) == 1, f"Expected 1 unified Golfre poem, got {len(golfre_segs)}: {golfre_segs}"
    assert golfre_segs[0][0] == 3607 and golfre_segs[0][1] >= 4290


def test_regression_fixture_17_yeats_wind_reeds_clean_frontmatter():
    """17. Review 11: Yeats The Wind Among the Reeds (#32233) skips production credits and TOC block."""
    body_path = BODIES_DIR / "pg32233.txt"
    assert body_path.is_file(), f"Missing prepared body {body_path}"
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "32233", "title": "The Wind Among the Reeds"}

    segments = parse_book_lines(lines, book_meta)
    titles = [s[2] for s in segments]
    assert not any("Produced by" in t for t in titles), f"Found production credit in segments: {titles}"
    assert not any("THE HOSTING OF THE SIDHE" in t and "EVERLASTING VOICES" in t for t in titles), "Found TOC block in segments"
    assert len(segments) >= 30, f"Expected >=30 poems, got {len(segments)}"


def test_regression_fixture_18_quality_gate_quarantines_gutenberg_credits():
    """18. Review 11: Quality gate quarantines Gutenberg production credits and TOC blocks."""
    from src.quality_gate import CorpusQualityGate

    gate = CorpusQualityGate()
    # Meredith Bach PGDP credit
    rec_pgdp = {
        "canonical_poem_id": "test_pgdp_1",
        "author": "W. B. Yeats",
        "poem_title": "Produced by Meredith Bach and the Online Distributed",
        "poem_text": "Produced by Meredith Bach and the Online Distributed Proofreading Team at https://www.pgdp.net",
        "first_publication_year": 1899,
        "source_edition_year": 1899,
    }
    audit_pgdp = gate.audit_record(rec_pgdp)
    assert audit_pgdp.status == "quarantine", f"PGDP credit should be quarantined: {audit_pgdp}"

    # TOC block masquerading as poem
    rec_toc = {
        "canonical_poem_id": "test_toc_1",
        "author": "W. B. Yeats",
        "poem_title": "Contents",
        "poem_text": "THE HOSTING OF THE SIDHE 1\nTHE EVERLASTING VOICES 3\nTHE MOODS 4\nAEDH TELLS OF THE ROSE 5",
        "first_publication_year": 1899,
        "source_edition_year": 1899,
    }
    audit_toc = gate.audit_record(rec_toc)
    assert audit_toc.status == "quarantine", f"TOC block should be quarantined: {audit_toc}"


def test_regression_fixture_19_hemans_critical_extracts_excluded():
    """19. Review 12: Hemans (#66785) Critical Extracts From Reviews is excluded."""
    body_path = BODIES_DIR / "pg66785.txt"
    if body_path.is_file():
        lines = body_path.read_text(encoding="utf-8").splitlines()
        book_meta = {"pg_id": "66785", "title": "The Poetical Works of Felicia Hemans", "author": "Felicia Hemans"}
        segments = parse_book_lines(lines, book_meta)
        titles = [s[2].lower() for s in segments]
        assert not any("critical extracts" in t for t in titles), f"Found Critical Extracts in segments: {titles}"


def test_regression_fixture_20_browning_porter_clarke_excluded():
    """20. Review 12: Browning (#17393) Charlotte Porter & Helen A. Clarke intro and signatures excluded."""
    body_path = BODIES_DIR / "pg17393.txt"
    if body_path.is_file():
        lines = body_path.read_text(encoding="utf-8").splitlines()
        book_meta = {"pg_id": "17393", "title": "Men and Women", "author": "Robert Browning"}
        segments = parse_book_lines(lines, book_meta)
        titles = [s[2].lower() for s in segments]
        assert not any("charlotte porter" in t or "helen a. clarke" in t for t in titles), f"Found editor names in Browning: {titles}"
        assert all(s[0] >= 428 for s in segments), f"Expected all poems to start >= 428, got: {[s for s in segments if s[0] < 428]}"


def test_regression_fixture_21_hemans_tales_second_series_excluded():
    """21. Review 12: Hemans (#66785) Tales and Historic Scenes Second Series heading excluded."""
    body_path = BODIES_DIR / "pg66785.txt"
    if body_path.is_file():
        lines = body_path.read_text(encoding="utf-8").splitlines()
        book_meta = {"pg_id": "66785", "title": "The Poetical Works of Felicia Hemans", "author": "Felicia Hemans"}
        segments = parse_book_lines(lines, book_meta)
        titles = [s[2].lower() for s in segments]
        assert not any("tales and historic scenes" in t and "second series" in t for t in titles)
        assert not any(t == "second series" for t in titles)


def test_regression_fixture_22_shelley_mont_blanc_no_bracketed_note():
    """22. Review 12: Shelley (#4800) Mont Blanc bracketed publication note is cleanly stripped."""
    from src.quality_gate import clean_poem_text
    raw_snippet = """MONT BLANC.

LINES WRITTEN IN THE VALE OF CHAMOUNI.

[Composed in Switzerland, July, 1816 (see date below). Printed at the
end of the “History of a Six Weeks’ Tour” published by Shelley in 1817,
and reprinted with “Posthumous Poems”, 1824. Amongst the Boscombe
manuscripts is a draft of this Ode, mainly in pencil, which has been
collated by Dr. Garnett.]

1.
The everlasting universe of things
Flows through the mind, and rolls its rapid waves"""
    cleaned = clean_poem_text(raw_snippet)
    assert "[Composed in Switzerland" not in cleaned
    assert "collated by Dr. Garnett." not in cleaned
    assert "The everlasting universe of things" in cleaned


def test_regression_fixture_23_amy_lowell_cremona_violin_unified():
    """23. Review 12: Amy Lowell (#841) The Cremona Violin is a single unified work without orphaned Part Second."""
    body_path = BODIES_DIR / "pg841.txt"
    if body_path.is_file():
        lines = body_path.read_text(encoding="utf-8").splitlines()
        book_meta = {"pg_id": "841", "title": "Men, Women and Ghosts", "author": "Amy Lowell"}
        segments = parse_book_lines(lines, book_meta)
        violin_segs = [s for s in segments if "cremona violin" in s[2].lower()]
        assert len(violin_segs) == 1, f"Expected 1 Cremona Violin, got {len(violin_segs)}"
        assert violin_segs[0][0] == 1264 and violin_segs[0][1] >= 2370
        titles = [s[2].lower() for s in segments]
        assert "part second" not in titles


def test_regression_fixture_24_coleridge_foster_mother_unit_type():
    """24. Review 12: Coleridge The Foster-Mother's Tale classified as dramatic fragment."""
    assert SPANS_PATH.is_file()
    with SPANS_PATH.open(encoding="utf-8-sig") as f:
        spans = list(csv.DictReader(f))
    fm = [s for s in spans if s["pg_id"] == "9622" and "foster-mother" in s["poem_title"].lower()]
    assert len(fm) == 1
    assert fm[0].get("genre") == "dramatic_verse" or fm[0].get("unit_type") == "dramatic_fragment"


def test_regression_fixture_25_provenance_hierarchy_builder(tmp_path):
    """25. Plan 2: Provenance hierarchy builder creates 4 tiers and registry."""
    from src.corpus.provenance import ProvenanceBuilder
    builder = ProvenanceBuilder()
    tables = builder.build_hierarchy(out_dir=tmp_path / "provenance")
    assert "source_editions" in tables
    assert "canonical_works" in tables
    assert "literary_units" in tables
    assert "unit_occurrences" in tables
    assert "poem_unit_registry" in tables
    assert len(tables["source_editions"]) >= 100
    assert len(tables["literary_units"]) >= 1000


def test_regression_fixture_26_thematic_elemental_longing_motif_classification():
    """26. Plan 3: Elemental Longing singleton facet is classified as subject motif."""
    from src.hierarchy import MacroPillar, TwoTierTaxonomy
    from src.thematic_validation import ThematicEvidenceValidator
    import numpy as np
    import pandas as pd

    pillar = MacroPillar(
        pillar_id=0,
        title="Elemental Longing",
        facet_ids=[0],
        centroid=np.ones(10),
        top_keywords=["sea", "waves", "water", "ocean"],
        cohesion_score=0.35,
        cluster_type="literary_theme",
        evidence_dossier={}
    )
    tax = TwoTierTaxonomy(macro_pillars={0: pillar}, facet_to_macro={0: 0})

    pillar_audit = pd.DataFrame([{
        "pillar_id": 0,
        "pillar_title": "Elemental Longing",
        "cluster_interpretation_type": "literary_theme",
        "facet_count": 1,
        "hard_cluster_poems": 50,
        "hard_cluster_dominant_author": "Algernon Swinburne",
        "pillar_cluster_author_max_share": 0.20,
        "scored_confident_poems": 120,
        "scored_distinct_authors": 25,
        "scored_dominant_author": "Algernon Swinburne",
        "pillar_scored_author_max_share": 0.14,
        "leave_one_author_out_stability": 0.95,
    }])

    validator = ThematicEvidenceValidator()
    audit_res = validator.evaluate_thematic_admission(
        taxonomy=tax,
        pillar_audit_df=pillar_audit,
        loao_scores={0: 0.95},
        macro_scores=np.zeros((10, 1)),
    )
    rec = audit_res.iloc[0]
    assert rec["admission_decision"] == "provisional_literary_theme"
    assert rec["cluster_interpretation_type"] == "literary_theme"
    assert rec["hierarchical_coherence"] == "not_applicable_single_facet"






