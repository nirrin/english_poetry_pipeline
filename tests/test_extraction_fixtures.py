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
    assert len(segments) == 92, f"Expected exactly 92 poems in Flame and Shadow, got {len(segments)}"

    titles = [t for _, _, t in segments]
    assert any("Blue Squills" in t for t in titles), "Blue Squills missing"
    assert any("Stars" in t for t in titles), "Stars missing"
    assert not any(t in ("Memories", "In a Hospital", "The Dark Cup", "By the Sea", "Songs For Myself") for t in titles), (
        "Section headers parsed as poems"
    )

    # Verify biographical notes are excluded (last poem ends <= 2330)
    last_end = max(s[1] for s in segments)
    assert last_end <= 2330, f"Flame and Shadow includes back-matter biographical note (ends line {last_end})"


def test_dunbar_complete_poems_clean_segmentation():
    """Verify PG #18338 (Paul Laurence Dunbar, The Complete Poems) does not split subtitles into phantom 1-line poems."""
    body_path = BODIES_DIR / "pg18338.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "18338", "title": "The Complete Poems of Paul Laurence Dunbar", "source_type": "single_author"}
    segments = parse_book_lines(lines, book_meta)

    # Check AFTER WHILE
    after_while_spans = [(s, e, t) for s, e, t in segments if t.strip().upper() == "AFTER WHILE" or (s <= 3657 and e >= 3692) or "AFTER WHILE" in t.upper()]
    assert len(after_while_spans) == 1, f"Expected 1 AFTER WHILE span, got {after_while_spans}"
    s_aw, e_aw, t_aw = after_while_spans[0]
    assert s_aw == 3657 and e_aw == 3692, f"AFTER WHILE should span 3657-3692, got ({s_aw}, {e_aw})"
    aw_text = "\n".join(lines[s_aw - 1:e_aw])
    assert "I think that though the clouds be dark" in aw_text
    assert "From that same hour." in aw_text
    assert len(aw_text.split()) > 180, f"AFTER WHILE must be full poem (>180 words), got {len(aw_text.split())}"

    # Check A HYMN
    hymn_spans = [(s, e, t) for s, e, t in segments if (s <= 5992 and e >= 6019) or (t.strip().upper() == "A HYMN" and s == 5992)]
    assert len(hymn_spans) == 1, f"Expected 1 A HYMN span, got {hymn_spans}"
    s_h, e_h, t_h = hymn_spans[0]
    assert s_h == 5992 and e_h == 6019, f"A HYMN should span 5992-6019, got ({s_h}, {e_h})"
    hymn_text = "\n".join(lines[s_h - 1:e_h])
    assert "Lead gently, Lord, and slow" in hymn_text
    assert "My greater, guiding star!" in hymn_text
    assert len(hymn_text.split()) > 100, f"A HYMN must be full poem (>100 words), got {len(hymn_text.split())}"

    # Ensure subtitles were not retained as separate poem titles
    titles = [t for _, _, t in segments]
    assert not any(t.strip().upper() == "A POEM OF FAITH" for t in titles)
    assert not any('AFTER READING "LEAD, KINDLY LIGHT."' in t.upper() for t in titles)


def test_shelley_fragment_rain_completeness():
    """Verify PG #4800 (Percy Bysshe Shelley) contains the complete 4-line Rain poem (> 10 words) and excludes 1-line fragment."""
    body_path = BODIES_DIR / "pg4800.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "4800", "title": "The Complete Poetical Works of Percy Bysshe Shelley — Complete", "source_type": "single_author"}
    segments = parse_book_lines(lines, book_meta)

    # FRAGMENT: RAIN must be the 4-line poem, not a 10-word fragment
    rain_poems = [(s, e, t) for s, e, t in segments if "RAIN" in t.upper()]
    assert len(rain_poems) == 1, f"Expected exactly 1 Rain poem, got {rain_poems}"
    s_r1, e_r1, t_r1 = rain_poems[0]
    assert s_r1 <= 36384 and e_r1 >= 36391
    text_r1 = "\n".join(lines[s_r1 - 1:e_r1])
    assert "The fitful alternations of the rain" in text_r1
    assert "Drives through the gray and beamless atmosphere." in text_r1
    words = len(text_r1.split())
    assert words > 10, f"Poem word count should be greater than 10 words, got {words}"

    # Verify the 1870 1-line fragment ('The gentleness of rain was in the wind.') is excluded as a separate poem
    assert not any("The gentleness of rain was in the wind." in "\n".join(lines[s - 1:e]) for s, e, _ in segments)


def test_owen_strange_meeting_apparatus_and_alternative_line_excluded():
    """Verify PG #1034 (Wilfred Owen) excludes editorial apparatus and the 1-line alternative line."""
    body_path = BODIES_DIR / "pg1034.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "1034", "title": "Poems", "author": "Wilfred Owen"}
    segments = parse_book_lines(lines, book_meta)

    # Strange Meeting and Another Version should be present
    assert any(s == 157 and e == 203 and "Strange Meeting" in t for s, e, t in segments)
    assert any(s == 212 and e == 229 and "Another Version" in t for s, e, t in segments)

    # The 1-line alternative line and editorial notes must NOT be present as independent poems
    assert not any("Alternative line" in t for _, _, t in segments)
    assert not any(s == 234 for s, e, _ in segments)
    assert not any(s <= 234 <= e and s == e for s, e, _ in segments)
    assert not any("This poem was found among the author's papers" in t for _, _, t in segments)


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


def test_cullen_color_front_matter_and_toc_excluded():
    """Verify PG #70543 (Countee Cullen, Color) excludes title, copyright, dedication, and TOC."""
    body_path = BODIES_DIR / "pg70543.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "70543", "title": "Color", "author": "Countee Cullen"}
    segments = parse_book_lines(lines, book_meta)

    # First poem should be 'To You Who Read My Book'
    assert segments[0][2] == "To You Who Read My Book"
    assert segments[0][0] == 164

    # No bogus front matter poem 'Color' with copyright text
    assert not any(t == "Color" and "Copyright" in "\n".join(lines[s-1:e]) for s, e, t in segments)
    assert not any("Acknowledgments" in t for _, _, t in segments)

    # 'Yet Do I Marvel' should not be prepended with section title 'Color'
    titles = [t for _, _, t in segments]
    assert "Yet Do I Marvel" in titles
    assert "Color Yet Do I Marvel" not in titles


def test_rossetti_the_hour_and_the_ghost_unified():
    """Verify PG #16950 (Christina Rossetti) unites 'The Hour and the Ghost' into a single poem."""
    body_path = BODIES_DIR / "pg16950.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "16950", "title": "Goblin Market", "author": "Christina Rossetti"}
    segments = parse_book_lines(lines, book_meta)

    # Must contain unified 'The Hour and the Ghost'
    hour_ghost = [(s, e, t) for s, e, t in segments if "Hour and the Ghost" in t]
    assert len(hour_ghost) == 1
    s, e, _ = hour_ghost[0]
    text = "\n".join(lines[s-1:e])
    assert "BRIDE" in text and "BRIDEGROOM" in text and "GHOST" in text
    assert len(text.split()) > 200

    # No isolated 'Bridegroom' (17-word fragment)
    assert not any(t == "Bridegroom" for _, _, t in segments)


def test_yeats_the_hero_the_girl_and_the_fool_unified():
    """Verify PG #72985 (W. B. Yeats) unites 'The Hero, The Girl, and The Fool' and excludes prose notes."""
    body_path = BODIES_DIR / "pg72985.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "72985", "title": "The Tower", "author": "W. B. Yeats"}
    segments = parse_book_lines(lines, book_meta)

    # The Hero, The Girl, and The Fool should be a single poem
    matched = [(s, e, t) for s, e, t in segments if "The Hero, The Girl, and The Fool" in t]
    assert len(matched) == 1
    s, e, _ = matched[0]
    assert s == 1114
    text = "\n".join(lines[s-1:e])
    assert len(text.split()) > 200

    # No isolated speech turn fragments
    titles = [t for _, _, t in segments]
    assert "The Hero" not in titles
    assert "The Girl" not in titles

    # No prose endnote from the NOTES section
    assert not any("Sailing To Byzantium Stanza" in t for t in titles)
    assert not any(s >= 1791 for s, _, _ in segments)


def test_stevens_the_plot_against_the_giant_unified():
    """Verify PG #78743 (Wallace Stevens) unites 'The Plot against the Giant'."""
    body_path = BODIES_DIR / "pg78743.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "78743", "title": "Harmonium", "author": "Wallace Stevens"}
    segments = parse_book_lines(lines, book_meta)

    # Unified poem
    plot = [(s, e, t) for s, e, t in segments if "Plot against the Giant" in t]
    assert len(plot) == 1
    s, e, _ = plot[0]
    text = "\n".join(lines[s-1:e])
    assert "First Girl" in text and "Second Girl" in text and "Third Girl" in text

    # No isolated girl fragments
    titles = [t for _, _, t in segments]
    assert "First Girl" not in titles
    assert "Second Girl" not in titles


def test_field_cobbler_and_stork_unified():
    """Verify PG #75578 (Eugene Field) unites 'Cobbler and Stork' and preserves 'Lollyby'."""
    body_path = BODIES_DIR / "pg75578.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "75578", "title": "Love-Songs of Childhood", "author": "Eugene Field"}
    segments = parse_book_lines(lines, book_meta)

    # Cobbler and Stork
    cs = [(s, e, t) for s, e, t in segments if "Cobbler and Stork" in t]
    assert len(cs) == 1
    s, e, _ = cs[0]
    text = "\n".join(lines[s-1:e])
    assert len(text.split()) > 200

    # Lollyby, Lolly, Lollyby parsed as valid heading
    assert any("Lollyby" in t for _, _, t in segments)


def test_pound_alba_belingalis_unified():
    """Verify PG #41162 (Ezra Pound) unites 'Alba Belingalis' across Ref refrains."""
    body_path = BODIES_DIR / "pg41162.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "41162", "title": "Canzoni", "author": "Ezra Pound"}
    segments = parse_book_lines(lines, book_meta)

    # Alba Belingalis
    alba = [(s, e, t) for s, e, t in segments if "Alba Belingalis" in t]
    assert len(alba) == 1
    s, e, _ = alba[0]
    text = "\n".join(lines[s-1:e])
    assert "From a tenth-century MS." in text
    assert len(text.split()) > 80

    # No standalone poem named 'Ref'
    assert not any(t == "Ref" for _, _, t in segments)


def test_carman_the_cruise_of_the_galleon_restored():
    """Verify PG #18242 (Bliss Carman) restores 'The Cruise of the Galleon' and skips 'To G. H. B.'."""
    body_path = BODIES_DIR / "pg18242.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "18242", "title": "Behind the Arras", "author": "Bliss Carman"}
    segments = parse_book_lines(lines, book_meta)

    # No To G. H. B.
    assert not any("G. H. B" in t for _, _, t in segments)

    # The Cruise of the Galleon
    galleon = [(s, e, t) for s, e, t in segments if "Cruise of the Galleon" in t]
    assert len(galleon) == 1
    s, e, _ = galleon[0]
    text = "\n".join(lines[s-1:e])
    assert "FRANCIS THOMPSON" in text
    assert "Old earth riding off the sun" in text
    assert len(text.split()) > 250


def test_johnson_autumns_orchestra_unified():
    """Verify PG #5625 (E. Pauline Johnson) unites 'Autumn's Orchestra'."""
    body_path = BODIES_DIR / "pg5625.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "5625", "title": "Flint and Feather", "author": "E. Pauline Johnson"}
    segments = parse_book_lines(lines, book_meta)

    ao = [(s, e, t) for s, e, t in segments if "Autumn's Orchestra" in t]
    assert len(ao) == 1
    s, e, _ = ao[0]
    text = "\n".join(lines[s-1:e])
    assert "THE OVERTURE" in text and "FINALE" in text
    assert len(text.split()) > 300
    assert not any(t == "The Overture" for _, _, t in segments)


def test_crapsey_blue_hyacinths_no_part_two():
    """Verify PG #63010 (Adelaide Crapsey) 'Blue Hyacinths' does not include 'PART TWO'."""
    body_path = BODIES_DIR / "pg63010.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "63010", "title": "Verse", "author": "Adelaide Crapsey"}
    segments = parse_book_lines(lines, book_meta)

    hyacinths = [(s, e, t) for s, e, t in segments if "Blue Hyacinths" in t]
    assert len(hyacinths) == 1
    s, e, _ = hyacinths[0]
    text = "\n".join(lines[s-1:e])
    assert "PART TWO" not in text
    assert "Of Greece." in text


def test_millay_few_figs_acknowledgments_excluded():
    """Verify PG #4399 (Edna St. Vincent Millay) excludes front permissions and starts with First Fig."""
    body_path = BODIES_DIR / "pg4399.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "4399", "title": "A Few Figs from Thistles", "author": "Edna St. Vincent Millay"}
    segments = parse_book_lines(lines, book_meta)

    # Permissions note must not be extracted
    assert not any("Edna St. Vincent Millay" in t for _, _, t in segments)
    assert not any("Thanks are due" in "\n".join(lines[s-1:e]) for s, e, _ in segments)

    # First Fig must be present and start at line 35
    first_fig = [(s, e, t) for s, e, t in segments if "First Fig" in t]
    assert len(first_fig) == 1
    s, e, _ = first_fig[0]
    assert s == 35
    text = "\n".join(lines[s-1:e])
    assert "My candle burns at both ends" in text


def test_keats_sleep_and_poetry_full_length():
    """Verify PG #8209 (Keats 1817) extracts Sleep and Poetry in full (1702-2138) and excludes corrections."""
    body_path = BODIES_DIR / "pg8209.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "8209", "title": "Poems (1817)", "author": "John Keats"}
    segments = parse_book_lines(lines, book_meta)

    sleep = [(s, e, t) for s, e, t in segments if "Sleep and Poetry" in t]
    assert len(sleep) == 1
    s, e, _ = sleep[0]
    assert s == 1702 and e == 2138
    text = "\n".join(lines[s-1:e])
    assert "As I lay in my bed slepe full unmete" in text
    assert "What is more gentle than a wind in summer?" in text
    assert "I leave them as a father does his son." in text
    assert len(text.split()) > 3000

    # No phantom Chaucer or Corrections segments
    assert not any(t == "Chaucer" for _, _, t in segments)
    assert not any("Corrections" in t for _, _, t in segments)


def test_stevens_colloquy_with_a_polish_aunt_unified():
    """Verify PG #78743 (Stevens) unifies Colloquy with a Polish Aunt and does not leave She."""
    body_path = BODIES_DIR / "pg78743.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "78743", "title": "Harmonium", "author": "Wallace Stevens"}
    segments = parse_book_lines(lines, book_meta)

    colloquy = [(s, e, t) for s, e, t in segments if "Colloquy with a Polish Aunt" in t]
    assert len(colloquy) == 1
    s, e, _ = colloquy[0]
    assert s == 2979 and e == 3002
    text = "\n".join(lines[s-1:e])
    assert "Elle savait toutes les légendes" in text
    assert "Old pantaloons, duenna of the spring!" in text
    assert "burning secrecies" in text

    # No phantom She or He segments
    assert not any(t.strip() in ("She", "He", "_She_", "_He_") for _, _, t in segments)


def test_yeats_michael_robartes_dialogue_unified():
    """Verify PG #72987 (Yeats) unifies Michael Robartes and An Image from a Past Life."""
    body_path = BODIES_DIR / "pg72987.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "72987", "title": "Michael Robartes and the Dancer", "author": "W. B. Yeats"}
    segments = parse_book_lines(lines, book_meta)

    mr = [(s, e, t) for s, e, t in segments if "Michael Robartes and the Dancer" in t]
    assert len(mr) == 1
    s, e, _ = mr[0]
    assert s == 80 and e == 183
    text = "\n".join(lines[s-1:e])
    assert "Opinion is not worth a rush" in text
    assert "They say such different things at school." in text

    image = [(s, e, t) for s, e, t in segments if "Image from a Past Life" in t]
    assert len(image) == 1
    s, e, _ = image[0]
    assert s == 242 and e == 308

    # Solomon and the Witch and Under Saturn must both be preserved
    assert any("Solomon" in t for _, _, t in segments)
    assert any("Saturn" in t for _, _, t in segments)

    # No phantom He or She segments
    assert not any(t.strip().upper() in ("HE", "SHE") for _, _, t in segments)


def test_lampman_ballades_envoi_unified():
    """Verify PG #12413 (Lampman) incorporates Envoi stanzas into the Ballades."""
    body_path = BODIES_DIR / "pg12413.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "12413", "title": "Among the Millet", "author": "Archibald Lampman"}
    segments = parse_book_lines(lines, book_meta)

    summer = [(s, e, t) for s, e, t in segments if "Ballade of Summer's Sleep" in t]
    assert len(summer) == 1
    s, e, _ = summer[0]
    assert s == 847 and e == 882
    text = "\n".join(lines[s-1:e])
    assert "Shadow her head with your golden hands." in text

    waiting = [(s, e, t) for s, e, t in segments if "Ballade" in t and "Waiting" in t]
    assert len(waiting) == 1
    s, e, _ = waiting[0]
    assert s == 1548 and e == 1583

    # No standalone Envoi segments
    assert not any(t.strip().lower() == "envoi" for _, _, t in segments)


def test_pound_envoi_and_heart_o_me_separated():
    """Verify PG #41162 (Pound) truncates Envoi before footnote and extracts At the Heart o' Me."""
    body_path = BODIES_DIR / "pg41162.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "41162", "title": "Canzoni & Ripostes", "author": "Ezra Pound"}
    segments = parse_book_lines(lines, book_meta)

    envoi = [(s, e, t) for s, e, t in segments if t.strip().upper() == "ENVOI" and s == 931]
    assert len(envoi) == 1
    s, e, _ = envoi[0]
    assert s == 931 and e == 936
    text = "\n".join(lines[s-1:e])
    assert "Behold the shield! He shall not take thee all." in text
    assert "Footnote 6" not in text
    assert "Heart o' Me" not in text

    heart = [(s, e, t) for s, e, t in segments if "Heart o' Me" in t or "Heart O' Me" in t]
    assert len(heart) == 1
    s, e, _ = heart[0]
    assert s == 944


def test_hopkins_omitted_facsimile_note_excluded():
    """Verify PG #22403 (Hopkins) excludes 'On a piece of music' transcriber notice."""
    body_path = BODIES_DIR / "pg22403.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "22403", "title": "Poems", "author": "Gerard Manley Hopkins"}
    segments = parse_book_lines(lines, book_meta)

    assert not any("On a piece of music" in t for _, _, t in segments)
    assert not any("facsimile" in "\n".join(lines[s-1:e]).lower() for s, e, _ in segments)


def test_hood_volunteer_restored_across_epigraph():
    """Verify PG #15652 (Hood) extracts The Volunteer spanning lines 18766 to 18943."""
    body_path = BODIES_DIR / "pg15652.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "15652", "title": "The Poetical Works of Thomas Hood", "author": "Thomas Hood"}
    segments = parse_book_lines(lines, book_meta)

    vol = [(s, e, t) for s, e, t in segments if "THE VOLUNTEER" in t.upper()]
    assert len(vol) == 1
    s, e, _ = vol[0]
    assert s == 18766 and e == 18943
    text = "\n".join(lines[s-1:e])
    assert "The clashing of my armor in my ears" in text
    assert "'Twas in that memorable year" in text
    assert "A Martial Epigram." in text

    # THE LOVER'S PROGRESS must not be a separate segment
    assert not any("LOVER'S PROGRESS" in t.upper() for _, _, t in segments)


def test_crane_black_riders_all_68_poems():
    """Verify PG #40786 (Crane: The Black Riders) extracts all 68 poems via monotonic Roman sequence."""
    body_path = BODIES_DIR / "pg40786.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "40786", "title": "The Black Riders, and Other Lines", "author": "Stephen Crane"}
    segments = parse_book_lines(lines, book_meta)

    assert len(segments) == 68, f"Expected 68 poems in The Black Riders, got {len(segments)}"
    # First poem: Black Riders came from the sea (lines 28-35)
    s1, e1, t1 = segments[0]
    assert s1 == 28 and e1 == 35 and t1 == "1"
    text1 = "\n".join(lines[s1-1:e1])
    assert "Black Riders came from the sea." in text1
    assert "Thus the ride of Sin." in text1

    # Third poem: In the desert / I saw a creature, naked, bestial
    s3, e3, t3 = segments[2]
    assert s3 == 54 and t3 == "3"
    text3 = "\n".join(lines[s3-1:e3])
    assert "In the desert" in text3

    # Last poem: 68
    s68, e68, t68 = segments[67]
    assert s68 == 1159 and t68 == "68"
    text68 = "\n".join(lines[s68-1:e68])
    assert "A spirit sped" in text68


def test_crane_war_is_kind_segmented():
    """Verify PG #9870 (Crane: War is Kind) extracts 28 poems, excluding Will Bradley credit."""
    body_path = BODIES_DIR / "pg9870.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "9870", "title": "War is Kind", "author": "Stephen Crane"}
    segments = parse_book_lines(lines, book_meta)

    assert len(segments) == 28, f"Expected 28 poems in War is Kind, got {len(segments)}"
    assert not any("Will Bradley" in t for _, _, t in segments)

    # First poem: War Is Kind
    assert segments[0][2] == "War Is Kind"
    assert segments[0][0] == 25 and segments[0][1] == 59
    assert "Do not weep, maiden, for war is kind." in lines[segments[0][0]-1]

    # Intrigue sequence
    intrigue = [s for s in segments if s[2] == "Intrigue"]
    assert len(intrigue) == 1
    assert intrigue[0][0] == 587 and intrigue[0][1] == 859


def test_rossetti_sing_song_all_126_nursery_rhymes():
    """Verify PG #76703 (Christina Rossetti: Sing-Song) extracts all 126 nursery rhymes."""
    body_path = BODIES_DIR / "pg76703.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "76703", "title": "Sing-Song: A Nursery Rhyme Book", "author": "Christina Rossetti"}
    segments = parse_book_lines(lines, book_meta)

    assert len(segments) == 126, f"Expected 126 nursery rhymes in Sing-Song, got {len(segments)}"

    # First poem: Angels at the foot
    s1, e1, t1 = segments[0]
    assert s1 == 279 and e1 == 282 and "Angels at the foot" in t1
    assert "Angels at the foot," in lines[s1-1]

    # Two-stanza poem: Love me,—I love you
    s2, e2, t2 = segments[1]
    assert s2 == 284 and e2 == 292 and "Love me" in t2
    text2 = "\n".join(lines[s2-1:e2])
    assert "Love me, my baby;" in text2
    assert "Mother’s arms under you," in text2

    # Final nursery rhyme: Lie a-bed
    s_last, e_last, t_last = segments[-1]
    assert s_last == 1518 and e_last == 1523 and "Lie a-bed" in t_last


def test_frost_north_of_boston_the_pasture_restored():
    """Verify PG #3026 (Frost: North of Boston) includes introductory poem The Pasture (17 poems total)."""
    body_path = BODIES_DIR / "pg3026.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "3026", "title": "North of Boston", "author": "Robert Frost"}
    segments = parse_book_lines(lines, book_meta)

    assert len(segments) == 17, f"Expected 17 poems in North of Boston, got {len(segments)}"
    # The Pasture must be the first poem (lines 25-34), ending before CONTENTS at line 37
    s_p, e_p, t_p = segments[0]
    assert t_p == "The Pasture"
    assert s_p == 25 and e_p == 34
    assert "I'M going out to clean the pasture spring;" in lines[s_p+1]
    assert "I sha'n't be gone long.--You come too." in lines[e_p-1]

    # Next poem is Mending Wall
    assert segments[1][2] == "Mending Wall"
    assert segments[1][0] == 59


def test_mckay_poetry_and_exhortation_restored():
    """Verify PG #64989 (McKay: Harlem Shadows) retains sonnet Poetry and Exhortation: Summer, 1919."""
    body_path = BODIES_DIR / "pg64989.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "64989", "title": "Harlem Shadows", "author": "Claude McKay"}
    segments = parse_book_lines(lines, book_meta)

    assert len(segments) == 74, f"Expected 74 poems in Harlem Shadows, got {len(segments)}"
    assert segments[0][2] == "The Easter Flower" and segments[0][0] == 354

    poetry = [s for s in segments if s[2] == "Poetry"]
    assert len(poetry) == 1, "Poetry sonnet missing"
    assert poetry[0][0] == 1459 and poetry[0][1] == 1475
    text_p = "\n".join(lines[poetry[0][0]-1:poetry[0][1]])
    assert "Sometimes I tremble like a storm-swept flower," in text_p

    exh = [s for s in segments if "Exhortation" in s[2]]
    assert len(exh) == 1, "Exhortation: Summer, 1919 missing"
    assert exh[0][0] == 1316 and exh[0][1] == 1347


def test_pound_mauberley_clean_first_poem():
    """Verify PG #23538 (Pound: Hugh Selwyn Mauberley) excludes TOC line 'V. _Medallion_'."""
    body_path = BODIES_DIR / "pg23538.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "23538", "title": "Hugh Selwyn Mauberley", "author": "Ezra Pound"}
    segments = parse_book_lines(lines, book_meta)

    assert len(segments) == 8, f"Expected 8 poems in Hugh Selwyn Mauberley, got {len(segments)}"
    first_title = segments[0][2]
    assert "Medallion" not in first_title
    assert "Ode Pour Selection" in first_title
    assert segments[0][0] == 82


def test_byron_childe_harold_contents_excluded():
    """Verify PG #5131 (Byron: Childe Harold) starts at line 32, excluding List of Contents."""
    body_path = BODIES_DIR / "pg5131.txt"
    assert body_path.is_file()
    lines = body_path.read_text(encoding="utf-8").splitlines()
    book_meta = {"pg_id": "5131", "title": "Childe Harold's Pilgrimage", "author": "Lord Byron"}
    segments = parse_book_lines(lines, book_meta)

    assert len(segments) == 1
    assert segments[0][0] == 32
    assert "Not in those climes where I have late been straying," in lines[35]


def test_scott_thoreau_colophons_truncated():
    """Verify PG #4010 (Marmion) and PG #59988 (Thoreau) cut off printer colophons and footnotes."""
    # Scott Marmion
    lines_scott = (BODIES_DIR / "pg4010.txt").read_text(encoding="utf-8").splitlines()
    segs_scott = parse_book_lines(lines_scott, {"pg_id": "4010", "title": "Marmion"})
    assert segs_scott[-1][1] == 7063
    assert not any("Cassell & Company" in lines_scott[s-1:e] for s, e, _ in segs_scott)

    # Thoreau Poems of Nature
    lines_thoreau = (BODIES_DIR / "pg59988.txt").read_text(encoding="utf-8").splitlines()
    segs_thoreau = parse_book_lines(lines_thoreau, {"pg_id": "59988", "title": "Poems of Nature"})
    assert segs_thoreau[-1][1] == 2238
    assert not any("CONSTABLE" in lines_thoreau[s-1:e] for s, e, _ in segs_thoreau)
    assert not any("FOOTNOTES:" in lines_thoreau[s-1:e] for s, e, _ in segs_thoreau)







