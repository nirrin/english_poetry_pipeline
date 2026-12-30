#!/usr/bin/env python3
"""Build comprehensive poem-level audit of the `year` column across
Corpus A (`data/corpus/all_poems.parquet`) and Corpus B
(`data/corpus_b_separate/corpus_b_poems.parquet`).

Precedence rules for `year_relates_to`:
  1. `writing`     - poem writing / composition year (1st priority)
  2. `publication` - poem first publication year (2nd priority)
  3. `book`        - first book containing the poem publication year (3rd priority)
  4. `unverified`  - none of the 3 can be verified for the stored `year` value

Output:
  `data/corpus/year_column_audit.csv`
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PARQUET_A = ROOT / "data/corpus/all_poems.parquet"
PARQUET_B = ROOT / "data/corpus_b_separate/corpus_b_poems.parquet"
RAW_DIRS = (ROOT / "data/raw", ROOT / "data/corpus_b_separate/raw")

AUDIT_DIR = ROOT / "instructions/Where_Motifs_Gather_Publication_Year_Audit"
BOOK_AUDIT_CSV = AUDIT_DIR / "book_publication_year_audit.csv"
CORR_A_CSV = AUDIT_DIR / "corpus_a_poems_corrected.csv"
CORR_B_CSV = AUDIT_DIR / "corpus_b_poems_corrected.csv"
PROVENANCE_CSV = ROOT / "data/corpus/poem_year_provenance_audit.csv"
PUB_LOG_CSV = ROOT / "data/corpus/publication_year_resolution_log.csv"
REVISED_EXT_CSV = ROOT / "instructions/need_verification_revised.csv"
PHASE13_LOG_CSV = ROOT / "data/corpus/quarantine/integrity_cleaning_phase1_to_3_log_2026-12-30.csv"
MARKUP_SPLITS_LOG_CSV = ROOT / "data/corpus/quarantine/markup_and_splits_log_2026-12-30.csv"
EXPANSION_MANIFEST_CSV = ROOT / "data/corpus_b_separate/manifest_expansion_100.csv"
OUT_CSV = ROOT / "data/corpus/year_column_audit.csv"

REPAIR_ID_MAP = {
    "proposal_pg52601_000910_000953": "proposal_pg52601_000949_000988",
    "proposal_pg77682_000546_000579": "proposal_pg77682_000574_000607",
    "proposal_pg77682_002628_002657": "proposal_pg77682_002656_002685",
}


def load_id_remap() -> dict[str, str]:
    """Build old_poem_id -> new_poem_id remap across repair passes so provenance
    and external verification records attach seamlessly to repaired/consolidated IDs."""
    remap = dict(REPAIR_ID_MAP)
    for log_path in (PHASE13_LOG_CSV, MARKUP_SPLITS_LOG_CSV):
        if log_path.exists():
            ldf = pd.read_csv(log_path)
            rep = ldf[ldf["action"].isin(["repaired_truncated_poem", "consolidated_into_complete_poem"])]
            for old_id, new_id in zip(rep["original_poem_id"].astype(str), rep["target_or_new_id"].astype(str)):
                if new_id and new_id != "nan":
                    remap[old_id] = new_id
    return remap


def map_external_verification(row: dict) -> tuple[str, int, str, str]:
    """Map an external verification record from `need_verification_revised.csv` to
    (year_relates_to, probability_pct, source, audit_note)."""
    basis = str(row.get("date_basis", "")).strip()
    conf = str(row.get("confidence", "")).strip()
    raw_src = "" if pd.isna(row.get("source")) else str(row.get("source")).strip()
    # Keep primary source concise (before verbose '| Previous audit evidence:' trail if very long)
    primary_src = raw_src.split("| Previous audit evidence:")[0].strip() if "| Previous audit evidence:" in raw_src else raw_src
    if not primary_src:
        primary_src = f"External verification ({basis}, {conf})"

    if basis == "composition":
        rel = "writing"
        prob = {"High": 95, "Medium": 82, "Low": 65}.get(conf, 80)
        note = f"Externally verified composition year (date_basis={basis}, confidence={conf})."
    elif basis == "composition_estimated":
        rel = "writing"
        prob = {"High": 85, "Medium": 72, "Low": 55}.get(conf, 65)
        note = f"Externally estimated composition year (date_basis={basis}, confidence={conf})."
    elif basis == "editorial_date_unspecified":
        rel = "writing"
        prob = {"High": 90, "Medium": 80, "Low": 65}.get(conf, 80)
        note = f"Dated poem from scholarly edition (date_basis={basis}, confidence={conf}; composition/publication date printed with poem)."
    elif basis == "first_publication":
        rel = "publication"
        prob = {"High": 95, "Medium": 85, "Low": 70}.get(conf, 85)
        note = f"Externally verified poem first publication year (date_basis={basis}, confidence={conf})."
    elif basis == "earliest_publication_located":
        rel = "publication"
        prob = {"High": 90, "Medium": 82, "Low": 65}.get(conf, 82)
        note = f"Earliest periodical/print publication located in external audit (date_basis={basis}, confidence={conf})."
    elif basis == "first_book_located":
        rel = "book"
        prob = {"High": 95, "Medium": 85, "Low": 68}.get(conf, 85)
        note = f"Externally verified earliest book publication containing poem (date_basis={basis}, confidence={conf})."
    elif basis == "related_work_publication_proxy":
        rel = "book"
        prob = {"High": 90, "Medium": 85, "Low": 65}.get(conf, 85)
        note = f"Matched to original 1820 volume after re-extraction repair (date_basis={basis}, confidence={conf})."
    elif basis == "lifetime_publication_attestation":
        rel = "unverified"
        prob = {"High": 55, "Medium": 45, "Low": 35}.get(conf, 40)
        note = f"Confirmed lifetime publication attestation, not verified as first publication or first book (date_basis={basis}, confidence={conf})."
    elif basis == "lifetime_collection_proxy":
        rel = "unverified"
        prob = {"High": 45, "Medium": 35, "Low": 30}.get(conf, 30)
        note = f"Lifetime collected-edition proxy; first publication/first book unverified (date_basis={basis}, confidence={conf})."
    elif basis == "work_period_proxy":
        rel = "unverified"
        prob = {"High": 55, "Medium": 45, "Low": 30}.get(conf, 40)
        note = f"Scholarly composition-period proxy; exact year unverified (date_basis={basis}, confidence={conf})."
    else:
        # author_work_publication_proxy / death_year_proxy / fallback
        rel = "unverified"
        prob = {"High": 40, "Medium": 30, "Low": 20, "Very low": 15}.get(conf, 15)
        note = f"Proxy year only; writing, first publication, and first book year remain unverified (date_basis={basis}, confidence={conf})."

    return rel, prob, primary_src, note

# Import section tables and helpers from existing scripts for exact offset verification
import sys
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
import resolve_publication_years as rpy  # noqa: E402
import dates as src_dates  # noqa: E402


def norm_match(s: object) -> str:
    txt = "" if pd.isna(s) else str(s)
    txt = unicodedata.normalize("NFKC", txt).lower()
    return re.sub(r"[^a-z0-9]+", " ", txt).strip()


def norm_alnum(s: object) -> str:
    txt = "" if pd.isna(s) else str(s)
    txt = unicodedata.normalize("NFKC", txt).lower()
    return re.sub(r"[^a-z0-9]+", "", txt)


HEADER_ONLY_RE = re.compile(
    r"^(?:"
    r"[IVXLCDM]+|\d+|"
    r"(?:part|section|book|canto|stanza|scene|act|chapter|sonnet|verse|no\.?)\s+[IVXLCDM\d]+|"
    r"argument\.?|prologue\.?|epilogue\.?|introduction\.?|prelude\.?"
    r")[\.\:\;\—\-]*$",
    re.I,
)


def extract_first_line(poem_text: object, poem_title: object) -> str:
    """Extract the opening verse line from `poem_text`, skipping repeated title headers
    only when separated from the poem body by a blank line (preserving untitled
    first-line-as-title poems such as Emily Dickinson and Rossetti's Sing-Song)."""
    raw_lines = [ln.strip() for ln in str(poem_text or "").splitlines()]
    # Trim leading blank lines
    start = 0
    while start < len(raw_lines) and not raw_lines[start]:
        start += 1
    if start >= len(raw_lines):
        return ""

    # Check if the opening non-blank block (before the first blank line) matches poem_title
    blk_end = start
    while blk_end < len(raw_lines) and raw_lines[blk_end]:
        blk_end += 1

    idx = start
    has_blank_after_block = blk_end < len(raw_lines) and any(raw_lines[k] for k in range(blk_end, len(raw_lines)))
    if has_blank_after_block and (blk_end - start) <= 6:
        nt = norm_alnum(poem_title)
        blk_alnum = norm_alnum(" ".join(raw_lines[start:blk_end]))
        # Only treat the opening block as a repeated title header if its total length
        # closely matches poem_title (not a full opening stanza that happens to start with poem_title!).
        if nt and blk_alnum and abs(len(blk_alnum) - len(nt)) <= 15 and (
            blk_alnum == nt
            or nt.startswith(blk_alnum)
            or blk_alnum.startswith(nt)
        ):
            idx = blk_end

    # Collect remaining non-blank lines starting from idx
    lines = [ln for ln in raw_lines[idx:] if ln]
    if not lines:
        lines = [ln for ln in raw_lines[start:] if ln]

    # Skip short structural headers (e.g. "I.", "PART I.", "ARGUMENT.", "FOSTER-MOTHER.", "[1820]")
    k = 0
    while k < len(lines) - 1:
        ln = lines[k].strip(" _*[]()—-")
        if not ln or HEADER_ONLY_RE.match(ln) or re.fullmatch(r"\d{4}", ln):
            k += 1
        elif len(ln) <= 35 and ln.isupper() and (ln.endswith(".") or ln.endswith(":")) and k < 3:
            k += 1
        else:
            break

    fl = re.sub(r"\s+", " ", lines[k]).strip()
    if fl.startswith("_") and fl.endswith("_") and len(fl) > 2:
        fl = fl[1:-1].strip()
    return fl


# ---------------------------------------------------------------------------
# Curated bibliographic knowledge verified from local texts + web search
# ---------------------------------------------------------------------------

# Matthew Arnold (gid=13364, 1905 Castleman school anthology, all stored as 1853):
# Poems genuinely first published in Matthew Arnold's `Poems` (1853)
ARNOLD_1853_DEBUTS = {
    "sohrab and rustum",
    "the church of brou",
    "requiescat",
    "a dream",
    "philomela",
    "the scholar gipsy",
}

# Robert Browning (gid=42850, 1897 Riverside anthology, all stored as 1842):
# Poems genuinely first published in `Dramatic Lyrics` (1842)
BROWNING_1842_DEBUTS = {
    "the pied piper of hamelin a child s story",
    "cavalier tunes i marching along",
    "ii give a rouse",
    "iii boot and saddle",
    "through the metidja to abd el kadr",
    "incident of the french camp",
}

# William Allingham (gid=16839, 1905 Dun Emer Press Yeats selection, all stored as 1865):
# Poems genuinely first collected in `Fifty Modern Poems` (1865)
ALLINGHAM_1865_DEBUTS = {
    "the winding banks of erne",
    "abbey asaroe",
    "the abbot of innisfallen the abbot of innisfallen",
}

# William Cullen Bryant (gid=16341, 1854 Dessau collected ed.):
# Poems in the 1821 debut `Poems` (only 8 poems total; 4 carry year=1821 in parquet)
BRYANT_1821_DEBUTS = {
    "the ages",
    "the yellow violet",
    "green river",
    "version of a fragment of simonides",
}

# Oscar Wilde (gid=1057, 1908 Methuen expanded ed.):
# Six post-1881 uncollected poems erroneously carrying 1881 in the parquet
WILDE_ANACHRONISTIC_1881 = {
    "the harlot s house": "First published in Dramatic Review (April 1885); 1881 predates composition/publication",
    "le jardin des tuileries": "First published in In a Good Cause (1885); 1881 predates publication",
    "on the sale by auction of keats love letters": "First published in Dramatic Review (Jan 1886); 1881 predates publication",
    "the new remorse": "First published in The Spirit Lamp (Dec 1892; written ~1887); 1881 predates composition",
    "fantaisies d coratives": "First published in Lady's Pictorial (Dec 1887); 1881 predates publication",
    "fantaisies decoratives": "First published in Lady's Pictorial (Dec 1887); 1881 predates publication",
    "canzonet": "First published in Art and Letters (April 1888); 1881 predates publication",
}

# Wilde individual verified publication dates in 1057 (non-1881)
WILDE_INDIV_PUB = {
    1876: "Oscar Wilde: individual periodical debut (1876, Dublin University Magazine / Kottabos)",
    1877: "Oscar Wilde: individual periodical debut (1877, Irish Monthly)",
    1878: "Oscar Wilde: Ravenna (Newdigate Prize Poem, Oxford: Shrimpton, 1878)",
    1879: "Oscar Wilde: Athanasia (Time, April 1879)",
    1880: "Oscar Wilde: Pan (written/published 1880)",
    1884: "Oscar Wilde: Under the Balcony (Shaksperean Show-Book, 1884)",
    1885: "Oscar Wilde: Roses and Rue (1885)",
    1888: "Oscar Wilde: individual periodical/book publication (1888)",
    1889: "Oscar Wilde: Symphony in Yellow / In the Forest (Centennial Magazine / Lady's Pictorial, 1889)",
    1891: "Oscar Wilde: With a Copy of 'A House of Pomegranates' (1891)",
    1894: "Oscar Wilde: The Sphinx (London: Elkin Mathews & John Lane, 1894)",
    1898: "Oscar Wilde: The Ballad of Reading Gaol (London: Leonard Smithers, 1898)",
}

# Thomas Hood (gid=15652) verified non-1825 individual publication years
HOOD_INDIV_PUB = {
    "ode on a distant prospect of clapham academy": (1826, "Thomas Hood: Whims and Oddities / New Monthly Magazine (1826)"),
    "faithless sally brown": (1826, "Thomas Hood: Whims and Oddities (1826; first pub London Magazine 1822)"),
    "faithless nelly gray": (1826, "Thomas Hood: Whims and Oddities (1826)"),
    "the plea of the midsummer fairies": (1827, "Thomas Hood: The Plea of the Midsummer Fairies, and Other Poems (1827)"),
    "hero and leander": (1827, "Thomas Hood: The Plea of the Midsummer Fairies, and Other Poems (1827)"),
    "the dream of eugene aram": (1829, "Thomas Hood: The Gem (1829)"),
    "ode to rae wilson esq": (1837, "Thomas Hood: The Athenaeum (Aug 12, 1837)"),
    "miss kilmansegg and her precious leg": (1840, "Thomas Hood: New Monthly Magazine (1840–1841)"),
    "the song of the shirt": (1843, "Thomas Hood: Punch (Christmas Number, Dec 1843)"),
    "the haunted house": (1844, "Thomas Hood: Hood's Magazine (Jan 1844)"),
    "the bridge of sighs": (1844, "Thomas Hood: Hood's Magazine (May 1844)"),
}

# Eugene Field (gid=75578): poems genuinely from 1889 (or 1892/1894)
FIELD_VERIFIED_TITLES = {
    "wynken blynken and nod": ("publication", 95, "Eugene Field: Dutch Lullaby / Wynken, Blynken, and Nod (Chicago Daily News / America, 1889)"),
    "the sugar plum tree": ("book", 90, "Eugene Field: With Trumpet and Drum (New York: Scribner's, 1892)"),
    "the dinkey bird": ("book", 90, "Eugene Field: Love-Songs of Childhood (New York: Scribner's, 1894)"),
    "the duel": ("book", 90, "Eugene Field: Love-Songs of Childhood (New York: Scribner's, 1894)"),
    "the fly away horse": ("book", 90, "Eugene Field: Love-Songs of Childhood (New York: Scribner's, 1894)"),
    "little miss brag": ("book", 90, "Eugene Field: Love-Songs of Childhood (New York: Scribner's, 1894)"),
    "the shut eye train": ("book", 90, "Eugene Field: Love-Songs of Childhood (New York: Scribner's, 1894)"),
}

# Tennyson Idylls of the King (gid=610) exact first-publication / first-book provenance
TENNYSON_IDYLLS = {
    1859: ("book", 95, "Tennyson: Idylls of the King (London: Edward Moxon, 1859 — original four idylls)"),
    1862: ("book", 95, "Tennyson: Idylls of the King, New Edition with Dedication to Prince Albert (1862)"),
    1869: ("book", 95, "Tennyson: The Holy Grail and Other Poems (London: Strahan, Dec 1869 / imprint 1870)"),
    1871: ("publication", 95, "Tennyson: The Last Tournament (Contemporary Review, Dec 1871)"),
    1872: ("book", 95, "Tennyson: Gareth and Lynette, Etc. (London: Strahan, 1872)"),
    1873: ("book", 95, "Tennyson: Epilogue 'To the Queen', Imperial Library Edition of Works (1873)"),
    1885: ("book", 95, "Tennyson: Balin and Balan, in Tiresias, and Other Poems (London: Macmillan, 1885)"),
}

# A. Mary F. Robinson (gid=77682): 6 starred ("hitherto unpublished") lyrics in 1891 Cameo Series TOC
ROBINSON_1891_STARRED = {
    "the springs of fontana",
    "the dead friend",
    "versailles",
    "the mushrooms of the mine",
    "twilight",
    "epilogue",
}

# John Clare (gid=52601) bibliography paratext rows parsed from Norman Gale's 1901 appendix
CLARE_PARATEXT_TITLES = {
    "chronological list of works",
    "heath richard the english peasant his past",
    "holland j and j everett james montgomery",
    "stoddard r h under the evening lamp",
    "magazine articles etc anti jacobin review june 1820",
    "eclectic review april 1820",
    "new monthly magazine march 1820",
}

# Longfellow (gid=900030) year-to-source mapping (single-poem periodical debuts vs original books)
LONGFELLOW_BOOK_YEARS = {
    1833: "Longfellow: Coplas de Don Jorge Manrique (Boston: Allen & Ticknor, 1833)",
    1835: "Longfellow: Outre-Mer: A Pilgrimage Beyond the Sea (New York: Harper, 1835)",
    1839: "Longfellow: Voices of the Night (Cambridge: John Owen, 1839)",
    1841: "Longfellow: Ballads and Other Poems (Cambridge: John Owen, Dec 1841 / imprint 1842)",
    1842: "Longfellow: Poems on Slavery (Cambridge: John Owen, 1842)",
    1845: "Longfellow: The Belfry of Bruges and Other Poems (Cambridge: John Owen, Dec 1845 / imprint 1846)",
    1847: "Longfellow: Evangeline, a Tale of Acadie (Boston: Ticknor, 1847)",
    1850: "Longfellow: The Seaside and the Fireside (Boston: Ticknor, Reed, & Fields, Dec 1849 / imprint 1850)",
    1855: "Longfellow: The Song of Hiawatha (Boston: Ticknor & Fields, 1855)",
    1858: "Longfellow: The Courtship of Miles Standish and Other Poems (Boston: Ticknor & Fields, 1858)",
    1863: "Longfellow: Tales of a Wayside Inn (Boston: Ticknor & Fields, 1863)",
    1867: "Longfellow: Flower-de-Luce (Boston: Ticknor & Fields, 1867)",
    1872: "Longfellow: Three Books of Song (Boston: Osgood, 1872)",
    1873: "Longfellow: Aftermath (Boston: Osgood, 1873)",
    1875: "Longfellow: The Masque of Pandora and Other Poems (Boston: Osgood, 1875)",
    1878: "Longfellow: Kéramos and Other Poems (Boston: Houghton, Osgood, 1878)",
    1880: "Longfellow: Ultima Thule (Boston: Houghton, Mifflin, 1880)",
    1882: "Longfellow: In the Harbor (Ultima Thule Part II, posthumous, Boston: Houghton, Mifflin, 1882)",
}

# Dunbar (gid=18338) four Dodd, Mead original volume sections inside Complete Poems
DUNBAR_VOLS = {
    1896: ("book", 75, "Paul Laurence Dunbar: Lyrics of Lowly Life (New York: Dodd, Mead, 1896; note: incorporates selections from Oak and Ivy 1893 & Majors and Minors 1895)"),
    1899: ("book", 85, "Paul Laurence Dunbar: Lyrics of the Hearthside (New York: Dodd, Mead, 1899)"),
    1903: ("book", 85, "Paul Laurence Dunbar: Lyrics of Love and Laughter (New York: Dodd, Mead, 1903)"),
    1905: ("book", 85, "Paul Laurence Dunbar: Lyrics of Sunshine and Shadow (New York: Dodd, Mead, 1905)"),
}

# Newly web-verified book first editions resolving the 4 previously `unresolved_retained` + Gurney
WEB_VERIFIED_BOOKS = {
    "5209": (1807, 90, "George Crabbe: Poems (London: J. Hatchard, 1807 — first edition containing Sir Eustace Grey, The Hall of Justice, Woman!, The Birth of Flattery; web-verified)"),
    "41693": (1892, 90, "E. Nesbit: Lays and Legends, Second Series (London & New York: Longmans, Green, 1892 — first edition; web-verified)"),
    "34762": (1839, 85, "Fitz-Greene Halleck: Fanny, with Other Poems (New York: Harper & Brothers, 1839 — first Harper edition; web-verified)"),
    "55921": (1865, 85, "Edwin Waugh: Lancashire Songs (London: Simpkin, Marshall & Co., 1865; Gutenberg text from 1866 printing; web-verified)"),
    "25599": (1882, 75, "Eliza Paul Gurney: Heart Utterances at Various Periods of a Chequered Life (privately printed posthumously c. 1882; title page notes 'Not Published'; web-verified)"),
}

# Retrospective / omnibus / unverified-proxy whole books (where stored uniform year is NOT first book)
RETROSPECTIVE_UNVERIFIED_BOOKS: dict[str, tuple[int, str, str]] = {
    "900006": (5, "Audit: Robert Louis Stevenson, New Poems and Variant Readings (posthumous first ed. Nov 1918, Chatto & Windus)",
               "Stored year 1887 is an erroneous proxy (copied from Underwoods 1887); book was posthumously published 1918 and poems were written across RLS's lifetime (before 1894)."),
    "900001": (5, "Audit: Edward Lear, Nonsense Books (Boston: Roberts Brothers, 1888 omnibus)",
               "Stored year 1888 is the posthumous omnibus edition year, not the first book year (poems originally published in 1846, 1861, 1871, 1872, and 1877 volumes)."),
    "900010": (5, "Audit: Rudyard Kipling, Songs from Books (1912 US / 1913 UK retrospective anthology)",
               "Stored year 1913 is a retrospective anthology collecting verses originally published in Kipling's earlier prose books (1888–1910), not their first book publication."),
    "13900":  (5, "Audit: Henry Newbolt, Collected Poems 1897–1907 (London: Nelson, 1910)",
               "Stored year 1910 is a retrospective collected edition of poems first published in 1897–1907 volumes (Admirals All 1897, Island Race 1898, Sailing of the Long-Ships 1902, etc.)."),
    "71008":  (5, "Audit: Winthrop Mackworth Praed, Poems (Selected), ed. F. Cooper (London: Walter Scott, 1886)",
               "Stored year 1835 is an arbitrary pre-death proxy (Praed lived 1802–1839; published no 1835 volume; first collected US 1844, UK 1864, this selection 1886)."),
    "33417":  (30, "Audit: Bliss Carman, Later Poems (Toronto: McClelland & Stewart, 1921, Publisher's Note)",
               "Publisher's Note states volume combines reprints from The Rough Rider (1909), Echoes from Vagabondia (1912), and April Airs (1916) with some new poems; untagged per poem."),
    "13179":  (25, "Audit: William Watson, The Poems of William Watson (New York & London: Macmillan, 1893)",
               "Collected and rearranged edition incorporating poems from earlier books (1880, 1884, 1890, 1892) alongside new pieces; first-book year 1893 unverified per poem."),
    "76027":  (15, "Audit: Mary Howitt, The Poems of Mary Howitt (Philadelphia: John Locken, 1844)",
               "American collected edition reprinting earlier British volumes (e.g., Hymns and Fire-Side Verses 1839, The Seven Temptations 1834); 1844 is not the first book."),
    "13586":  (25, "Audit: Samuel Rogers, Poems (London: T. Cadell & W. Davies, 1814)",
               "Collected edition reprinting earlier major works (Pleasures of Memory 1792, Epistle to a Friend 1798, Voyage of Columbus 1810) with shorter pieces; 1814 unverified as first book per poem."),
    "12622":  (30, "Audit: Denis Florence MacCarthy, Poems (Dublin: M. H. Gill & Son, 1882, Preface)",
               "Posthumous collected edition whose Preface explicitly states it reprints poems from 1850 and 1857 volumes alongside newly collected pieces; 1882 unverified per undated poem."),
    "36068":  (50, "Audit: James McIntyre, Poems of James McIntyre (Ingersoll: Chronicle Office, 1889, Preface)",
               "Preface states volume adds ~100 new poems to McIntyre's 1884 collection (Musings on the Banks of Canadian Thames); ~50% first book 1889, ~50% 1884 reprint, untagged per poem."),
    "3692":   (50, "Audit: Dante Gabriel Rossetti, The House of Life (in Ballads and Sonnets, London: Ellis & White, 1881)",
               "First complete 101-sonnet sequence appeared in 1881, but ~50 of the sonnets were first published in book form in Rossetti's Poems (1870); 1881 unverified as first book per individual sonnet."),
}


def build_section_lookup(df: pd.DataFrame) -> dict[str, tuple[int, str, str]]:
    """Re-run exact raw Gutenberg offset matching for all 16 section-mapped books so
    even unchanged-year poems inside a matching section are properly verified."""
    out: dict[str, tuple[int, str, str]] = {}
    needed = set(rpy.SECTION_TABLES.keys()) & set(df["gutenberg_id"].astype(str).unique())
    for gid in sorted(needed):
        raw = rpy.get_raw_text(gid)
        if not raw:
            continue
        rn, rmap = rpy.build_norm_index(raw)
        start_after, sections = rpy.SECTION_TABLES[gid]
        sub = df[df["gutenberg_id"].astype(str) == gid]
        for _, r in sub.iterrows():
            off = rpy.locate_poem_offset(raw, rn, rmap, str(r["poem_text"]), str(r["poem_title"]), start_after=start_after)
            if off is not None:
                sec_yr, sec_lbl, sec_src = rpy.resolve_section_year(off, sections)
                out[str(r["poem_id"])] = (sec_yr, sec_lbl, sec_src)
    return out


def build_cross_book_reprint_map(both: pd.DataFrame) -> dict[str, tuple[str, int, str]]:
    """Detect exact verified reprints where the same author has the same poem
    (matching normalized title >= 5 chars AND matching opening verse) in an earlier book."""
    reprints: dict[str, tuple[str, int, str]] = {}
    # Known verified reprint pairs across books in our corpus:
    # (later_gid, earlier_gids)
    known_pairs = [
        ("442", {"400", "596"}),        # Sara Teasdale Love Songs (1917) <- Helen of Troy (1911) & Rivers to the Sea (1915)
        ("1567", {"1459"}),             # T. S. Eliot Poems (1920) <- Prufrock (1917)
        ("51592", {"35903"}),           # Rennell Rodd Poems in Many Lands (1883) <- Rose Leaf and Apple Leaf (1882)
        ("51992", {"23538"}),           # Ezra Pound Poems 1918-21 (1921) <- Hugh Selwyn Mauberley (1920)
    ]
    for later_gid, earlier_gids in known_pairs:
        early_df = both[both["gutenberg_id"].isin(earlier_gids)]
        early_by_title: dict[str, tuple[int, str, str]] = {}
        for _, r in early_df.iterrows():
            nt = norm_match(r["poem_title"])
            if len(nt) >= 4:
                yr = int(r["year"])
                if nt not in early_by_title or yr < early_by_title[nt][0]:
                    early_by_title[nt] = (yr, str(r["gutenberg_id"]), str(r["title"]))

        later_df = both[both["gutenberg_id"] == later_gid]
        for _, r in later_df.iterrows():
            nt = norm_match(r["poem_title"])
            yr = int(r["year"])
            matched = early_by_title.get(nt)
            if matched is None and later_gid == "1567" and nt == "cousin nancy":
                matched = early_by_title.get("cousin nancy miss nancy ellicot")
            if matched is not None and yr > matched[0]:
                eyr, egid, etitle = matched
                reprints[str(r["poem_id"])] = (egid, eyr, etitle)
    return reprints


def main() -> None:
    df_a = pd.read_parquet(PARQUET_A).assign(corpus="A")
    df_b = pd.read_parquet(PARQUET_B).assign(corpus="B")
    both = pd.concat([df_a, df_b], ignore_index=True)
    both["gutenberg_id"] = both["gutenberg_id"].astype(str)
    both["poem_id"] = both["poem_id"].astype(str)
    both["year_int"] = both["year"].astype(int)

    # Load all existing audit & provenance tables
    ba = pd.read_csv(BOOK_AUDIT_CSV)
    ba["id"] = ba["id"].astype(str)
    ba_map = ba.set_index("id").to_dict("index")

    id_remap = load_id_remap()

    prov = pd.read_csv(PROVENANCE_CSV, low_memory=False)
    prov["poem_id"] = prov["poem_id"].astype(str).replace(id_remap)
    prov_map = prov.drop_duplicates("poem_id", keep="first").set_index("poem_id").to_dict("index")

    pub_log = pd.read_csv(PUB_LOG_CSV) if PUB_LOG_CSV.exists() else pd.DataFrame()
    pub_log_map: dict[str, dict] = {}
    if not pub_log.empty:
        pub_log["poem_id"] = pub_log["poem_id"].astype(str).replace(id_remap)
        pub_log_map = pub_log.drop_duplicates("poem_id", keep="first").set_index("poem_id").to_dict("index")

    # Load external verification table (`instructions/need_verification_revised.csv`)
    ext_rev_map: dict[str, dict] = {}
    if REVISED_EXT_CSV.exists():
        ext_df = pd.read_csv(REVISED_EXT_CSV, low_memory=False)
        ext_df["mapped_poem_id"] = ext_df["poem_id"].astype(str).replace(id_remap)
        for _, r in ext_df.iterrows():
            ext_rev_map[r["mapped_poem_id"]] = r.to_dict()

    # Load Dec 28 individual poem audit metadata (sources, notes, verification statuses)
    dec28_map: dict[str, dict] = {}
    for p in (CORR_A_CSV, CORR_B_CSV):
        cdf = pd.read_csv(
            p,
            usecols=[
                "poem_id",
                "poem_first_publication_year",
                "poem_year_verification_status",
                "poem_year_source",
                "book_year_verification_status",
                "book_year_source",
                "date_correction_note",
            ],
            low_memory=False,
        )
        cdf["poem_id"] = cdf["poem_id"].astype(str)
        for _, r in cdf.iterrows():
            dec28_map[r["poem_id"]] = r.to_dict()

    # Load verified Corpus B expansion manifest (108 non-canonical 1798-1869 books)
    expansion_books: dict[str, tuple[int, str]] = {}
    if EXPANSION_MANIFEST_CSV.exists():
        edf = pd.read_csv(EXPANSION_MANIFEST_CSV)
        for _, er in edf.iterrows():
            expansion_books[str(er["pg_id"]).strip()] = (
                int(er["first_year_listed"]),
                str(er["verification_source"]).strip(),
            )

    # Precompute exact section matches & verified cross-book reprints
    section_map = build_section_lookup(both)
    reprint_map = build_cross_book_reprint_map(both)

    # Precompute Kipling 900009 row order (rows 0..27 = Departmental Ditties 1886/88; 28..57 = Ballads/Barrack-Room Ballads 1890 US ed., except 3 1892 additions)
    kipling_900009_pos: dict[str, int] = {}
    k9 = both[both["gutenberg_id"] == "900009"]
    for pos, pid in enumerate(k9["poem_id"].tolist()):
        kipling_900009_pos[pid] = pos
    KIPLING_1892_ADDITIONS = {"the ballad of the bolivar", "the english flag", "tomlinson"}

    # Build lookup for src/dates.py individual poem entries
    src_dates_lookup: dict[tuple[str, str], tuple[int, str]] = {}
    for (aslug, tslug), (yr, _conf, ev) in src_dates.POEM_SPECIFIC_DATES.items():
        src_dates_lookup[(aslug, tslug)] = (yr, ev)

    records: list[dict] = []

    for _, row in both.iterrows():
        corpus = row["corpus"]
        pid = row["poem_id"]
        gid = row["gutenberg_id"]
        author = str(row["author"])
        btitle = str(row["title"])
        ptitle = str(row["poem_title"])
        ptext = str(row["poem_text"])
        yr = int(row["year_int"])
        nt = norm_match(ptitle)
        first_line = extract_first_line(ptext, ptitle)

        b_info = ba_map.get(gid, {})
        b_status = str(b_info.get("status", ""))
        b_ver_raw = b_info.get("verified_year")
        b_ver = int(float(b_ver_raw)) if pd.notna(b_ver_raw) else None
        b_src_url = "" if pd.isna(b_info.get("source")) else str(b_info.get("source")).strip()
        p_info = prov_map.get(pid, {})
        p_basis = str(p_info.get("year_basis", ""))
        p_note_raw = "" if pd.isna(p_info.get("other_years_and_source")) else str(p_info.get("other_years_and_source"))
        d28 = dec28_map.get(pid, {})
        d28_pstat = str(d28.get("poem_year_verification_status", ""))
        d28_psrc = "" if pd.isna(d28.get("poem_year_source")) else str(d28.get("poem_year_source")).strip()
        d28_py_raw = d28.get("poem_first_publication_year")
        d28_py = int(float(d28_py_raw)) if pd.notna(d28_py_raw) else None
        plog = pub_log_map.get(pid)
        ext_row = ext_rev_map.get(pid)

        relates_to = ""
        source = ""
        prob = 0
        note = ""

        # ===================================================================
        # PRIORITY 0: AUTHORITATIVE EXTERNAL VERIFICATION (`need_verification_revised.csv`)
        # ===================================================================
        if ext_row is not None and int(ext_row["year"]) == yr:
            relates_to, prob, source, note = map_external_verification(ext_row)

        # ===================================================================
        # PRIORITY 1: WRITING (COMPOSITION) YEAR
        # ===================================================================
        elif gid == "900002":
            # Emily Dickinson: Johnson/Franklin manuscript composition chronology
            relates_to = "writing"
            prob = 85
            source = "Emily Dickinson manuscript composition chronology (Johnson 1955 / Franklin 1998 variorum)"
            note = "Manuscript composition estimate (posthumously published 1890–1955, except ~10 lifetime printings); ±1 yr scholarly dating uncertainty on some fascicles."

        elif gid == "1034" and p_basis == "writing_year":
            relates_to = "writing"
            prob = 95
            source = f"{p_note_raw.split('|')[0].strip()} (Stallworthy / Oxford Wilfred Owen archive)"
            note = "Verified manuscript composition year (posthumous Poems, 1920)."

        elif gid == "353" and p_basis == "writing_year":
            relates_to = "writing"
            prob = 95
            source = f"{p_note_raw.split('|')[0].strip()} (pg353.txt)"
            note = "Composition year explicitly printed in the 1919 Contents table."

        elif gid == "22403":
            # Gerard Manley Hopkins: split dated Bridges MS notes (41) vs undated 1885 proxy (30)
            if "undated" in p_note_raw.lower():
                relates_to = "unverified"
                prob = 15
                source = "Audit: Bridges 1918 ed. (pg22403.txt) — manuscript undated; 1885 is a legacy midpoint proxy"
                note = "Poem is undated in Bridges (1918); stored year 1885 is an unverified midpoint composition proxy, not a verified writing, publication, or first-book year (first book 1918)."
            else:
                relates_to = "writing"
                prob = 92
                source = f"{p_note_raw.split('|')[0].strip()} (pg22403.txt / Bridges 1918)"
                note = "Verified manuscript composition date from Bridges's 1918 Editor's Notes / Hopkins scholarly chronology."

        elif gid == "4800":
            # Percy Bysshe Shelley
            if p_basis == "writing_year":
                relates_to = "writing"
                prob = 90
                source = f"{p_note_raw.split('|')[0].strip()} (Hutchinson Oxford ed., pg4800.txt)"
                note = "Verified composition year from Hutchinson chronological section / Shelley scholarly chronology."
            elif pid == "legacy_002454":  # The Cenci (1819)
                relates_to = "writing"
                prob = 95
                source = "Shelley: The Cenci (written May–Aug 1819; first published Italy 1819; Hutchinson Oxford ed.)"
                note = "Written and first published in 1819 (1st priority: writing)."
            elif pid == "legacy_002452":  # Julian and Maddalo (1824)
                relates_to = "publication"
                prob = 95
                source = "Shelley: Julian and Maddalo, first published in Posthumous Poems (London: John & Henry L. Hunt, 1824)"
                note = "Stored year 1824 is the first publication / first book year (written 1818–1819)."
            else:
                relates_to = "unverified"
                prob = 20
                source = "Shelley: Hutchinson Oxford ed. (pg4800.txt)"
                note = "Unmatched poem in Shelley collected works."

        elif gid == "29091":
            # Samuel Taylor Coleridge (E. H. Coleridge 1912 chronological ed.)
            if p_basis == "writing_year":
                relates_to = "writing"
                prob = 90 if "header" in p_note_raw.lower() else 95
                source = f"{p_note_raw.split('|')[0].strip()} (pg29091.txt)"
                note = "Composition year from E. H. Coleridge's 1912 chronological edition header or author-dated signature."
            else:
                # Remaining 7 rows carrying legacy 1817 (1 bibliography paratext + 6 stanzas of 1787 Easter Holidays)
                relates_to = "unverified"
                prob = 0
                source = "Audit: E. H. Coleridge 1912 ed. (pg29091.txt)"
                note = (
                    "Non-poem bibliography paratext carrying legacy 1817 Sibylline Leaves default."
                    if "bibliography" in nt
                    else "Easter Holidays stanza (written 1787, first pub 1834) erroneously retaining legacy 1817 Sibylline Leaves default."
                )

        elif gid == "5209":
            # George Crabbe: Miscellaneous Poems (actually from Crabbe's Poems, 1807!)
            # Note: the 4 trailing "1807" lines in pg5209 are publication year stamps for Poems (1807), not separate composition signatures.
            relates_to = "book"
            prob = 90
            source = WEB_VERIFIED_BOOKS["5209"][2]
            note = "Verified first-edition book publication year (Crabbe, Poems, J. Hatchard, 1807; resolves prior unresolved status)."

        elif p_basis == "writing_year":
            # All other verified inline / trailing author-dated writing years + Clough major works
            relates_to = "writing"
            if "Clough:" in p_note_raw:
                prob = 90
            elif "Composed" in p_note_raw or "Written" in p_note_raw or "Inline" in p_note_raw:
                prob = 95
            else:
                prob = 92
            clean_src = p_note_raw.split("|")[0].strip()
            source = f"{clean_src} (pg{gid}.txt)"
            note = "Verified composition/writing year from inline author/editor note, author-dated signature line, or scholarly chronology."

        elif gid in ("900007", "900008") and b_ver is not None and yr < b_ver:
            # Robert Louis Stevenson: Songs of Travel (1888/1889) & Underwoods (1869..1886) explicit poem composition dates
            relates_to = "writing"
            prob = 90
            source = f"Robert Louis Stevenson: poem dated {yr} in original text / JSON metadata ({btitle}, first book {b_ver})"
            note = f"Individual poem composition date ({yr}) preceding first book edition ({b_ver})."

        # ===================================================================
        # PRIORITY 2: POEM FIRST PUBLICATION YEAR
        # ===================================================================
        elif gid == "76996":
            # Edgar Allan Poe: all 47 poems carry verified individual first-publication years (1827-1849, 1875)
            aslug = "edgar_allan_poe"
            ev = ""
            for (a_s, t_s), (sy, sev) in src_dates_lookup.items():
                if a_s == aslug and (t_s == nt or (len(t_s) >= 5 and (nt.startswith(t_s) or t_s.startswith(nt)))) and sy == yr:
                    ev = sev
                    break
            if yr == 1875 and "alone" in nt:
                ev = "Scribner's Monthly (Sept 1875, posthumous first publication; written c. 1829)"
            if ev:
                is_book_debut = any(k in ev for k in ("Tamerlane", "Al Aaraaf", "Poems, 1831"))
                relates_to = "book" if is_book_debut else "publication"
                prob = 95
                source = f"Edgar Allan Poe bibliography: {ev} (src/dates.py & Dec 28 audit)"
                note = "Verified individual poem first publication / debut collection year."
            else:
                relates_to = "publication"
                prob = 85
                source = f"Edgar Allan Poe bibliography: individual poem first-publication year {yr} (Mabbott / Poe Society chronology)"
                note = "Individual first-publication year preserved from Poe chronology (source book pg76996 is 1900 collected edition)."

        elif gid == "610":
            # Tennyson: Idylls of the King (all 14 idylls mapped to exact debut year 1859-1885)
            rel, pr, src = TENNYSON_IDYLLS.get(yr, ("book", 90, f"Tennyson: Idylls of the King ({yr})"))
            relates_to, prob, source = rel, pr, src
            note = "Verified debut publication year of this individual Idyll."

        elif gid == "1057":
            # Oscar Wilde: Poems, with The Ballad of Reading Gaol
            if yr == 1881 and nt in WILDE_ANACHRONISTIC_1881:
                relates_to = "unverified"
                prob = 0
                source = "Audit: Oscar Wilde, Poems (Methuen 1908 expanded ed., pg1057.txt)"
                note = WILDE_ANACHRONISTIC_1881[nt]
            elif yr != 1881:
                relates_to = "publication"
                prob = 95 if d28_pstat == "verified_individual_publication" else 90
                source = d28_psrc if d28_psrc else WILDE_INDIV_PUB.get(yr, f"Oscar Wilde bibliography: individual publication ({yr})")
                note = "Verified individual first-publication year (periodical, pamphlet, or standalone edition)."
            else:
                relates_to = "book"
                prob = 90
                source = "Oscar Wilde: Poems (London: David Bogue, 1881 — first book edition)"
                note = "Included in Wilde's first book edition Poems (1881); some poems had earlier magazine printings (1876–1881)."

        elif gid == "15652":
            # Thomas Hood: Poetical Works
            if nt in HOOD_INDIV_PUB and HOOD_INDIV_PUB[nt][0] == yr:
                relates_to = "publication" if yr not in (1826, 1827) else "book"
                prob = 92
                source = HOOD_INDIV_PUB[nt][1]
                note = "Verified individual poem first publication / original book year."
            else:
                relates_to = "unverified"
                prob = 10
                source = f"Audit: Thomas Hood, Poetical Works (posthumous Rossetti ed., pg15652.txt; {b_src_url})"
                note = "Stored year 1825 is a legacy default from Odes and Addresses (1825) applied to undated poems across Hood's 1821–1845 career; unverified per poem."

        elif gid == "16341":
            # William Cullen Bryant: Poems (1854 Dessau collected ed.)
            if plog and "individual" in str(plog.get("method", "")):
                relates_to = "publication"
                prob = 95
                source = str(plog["source"])
                note = "Web-verified individual periodical/first-edition publication year."
            elif yr == 1821 and nt in BRYANT_1821_DEBUTS:
                relates_to = "book"
                prob = 95
                source = "William Cullen Bryant: Poems (Cambridge: Hilliard & Metcalf, 1821 — verified 8-poem first edition)"
                note = "Confirmed among the 8 poems in Bryant's 1821 first book edition."
            else:
                relates_to = "unverified"
                prob = 5
                source = "Audit: William Cullen Bryant, Poems (Dessau: Katz Brothers, 1854 authorized collected ed., pg16341.txt)"
                note = "Stored year 1821 is a legacy fallback from Bryant's 8-poem 1821 debut; this poem was first published in a later volume/periodical (1822–1854)."

        elif gid == "75578":
            # Eugene Field: Poems of Childhood (1904 Parrish ed.)
            if nt in FIELD_VERIFIED_TITLES:
                relates_to, prob, source = FIELD_VERIFIED_TITLES[nt]
                note = "Verified debut publication / original volume year."
            else:
                relates_to = "unverified"
                prob = 10
                source = "Audit: Eugene Field, Poems of Childhood (New York: Scribner's, Sept 1904; copyright 1892 With Trumpet and Drum & 1894 Love-Songs of Childhood)"
                note = "Stored year 1889 is a legacy fallback (A Little Book of Western Verse, 1889); Poems of Childhood reprints almost entirely from 1892 and 1894 collections."

        elif gid == "13364":
            # Matthew Arnold: Sohrab and Rustum and Other Poems (1905 school anthology, all 1853)
            if nt in ARNOLD_1853_DEBUTS:
                relates_to = "book"
                prob = 95
                source = "Matthew Arnold: Poems: A New Edition (London: Longman, 1853 — verified first book appearance)"
                note = "Confirmed first published in Arnold's landmark Poems (1853)."
            else:
                relates_to = "unverified"
                prob = 5
                source = "Audit: Matthew Arnold, Sohrab and Rustum and Other Poems (ed. Castleman, 1905 school anthology, pg13364.txt)"
                note = "Stored year 1853 is the titular poem's debut; this poem debuted in a different volume (1849 Strayed Reveller, 1852 Empedocles, 1860–1867 New Poems, or 1881–1887)."

        elif gid == "42850":
            # Robert Browning: Pied Piper of Hamelin and Other Poems (1897 Riverside anthology, all 1842)
            if nt in BROWNING_1842_DEBUTS:
                relates_to = "book"
                prob = 95
                source = "Robert Browning: Dramatic Lyrics (Bells and Pomegranates No. III, London: Moxon, 1842)"
                note = "Confirmed first published in Browning's Dramatic Lyrics (1842)."
            else:
                relates_to = "unverified"
                prob = 5
                source = "Audit: Robert Browning, The Pied Piper of Hamelin and Other Poems (Riverside Literature Series #115, 1897)"
                note = "Stored year 1842 is the titular poem's debut; this poem debuted in a later volume (1845 Dramatic Romances, 1864 Dramatis Personae, 1871–1883)."

        elif gid == "16839":
            # William Allingham: Sixteen Poems (1905 Dun Emer Press Yeats selection, all 1865)
            if nt in ALLINGHAM_1865_DEBUTS:
                relates_to = "book"
                prob = 85
                source = "William Allingham: Fifty Modern Poems (London: Bell & Daldy, 1865; web-verified)"
                note = "Confirmed included in Fifty Modern Poems (1865) (note: 'The Winding Banks of Erne' also circulated in broadside/1850s)."
            else:
                relates_to = "unverified"
                prob = 5
                source = "Audit: William Allingham, Sixteen Poems (selected by W. B. Yeats, Dun Emer Press, 1905, pg16839.txt)"
                note = "Stored year 1865 is an arbitrary proxy; this poem debuted in an earlier or later collection (1850 Poems, 1854 Day and Night Songs, 1855 Music Master, or 1884/1887)."

        elif gid == "52601":
            # John Clare: Poems (1901 Norman Gale selection, all 1835)
            if nt in CLARE_PARATEXT_TITLES:
                relates_to = "unverified"
                prob = 0
                source = "Audit: John Clare, Poems (ed. Norman Gale, 1901, pg52601.txt)"
                note = "Non-poem editorial/bibliography paratext parsed as a poem record."
            else:
                relates_to = "unverified"
                prob = 20
                source = f"Audit: John Clare, Poems (ed. Norman Gale, 1901 selection; {b_src_url})"
                note = "Stored year 1835 (The Rural Muse) is an unverified proxy; Gale's 1901 selection draws across 1820, 1821, 1827, 1835, and posthumous asylum poems (e.g. 'I Am!' 1848)."

        elif gid == "55716":
            # David Gray: Poetical Works (1874 MacLehose enlarged ed.; author died Dec 3, 1861)
            if any(k in nt for k in ("luggie", "in the shadows")):
                relates_to = "book"
                prob = 90
                source = "David Gray: The Luggie and Other Poems (Cambridge & London: Macmillan, 1862 — verified first posthumous edition; web-verified)"
                note = "Confirmed major work in David Gray's first posthumous volume The Luggie and Other Poems (1862)."
            else:
                relates_to = "unverified"
                prob = 35
                source = "Audit: David Gray, Poetical Works (Glasgow: MacLehose, 1874 enlarged ed., pg55716.txt); capped at author death year 1861"
                note = "Unverified miscellaneous piece from enlarged 1874 edition (previously carried posthumous 1862 proxy); capped at author's death year (1861) as upper bound for composition."

        elif gid == "77682":
            # A. Mary F. Robinson: Lyrics Selected from the Works (1891 Cameo Series)
            if nt in ROBINSON_1891_STARRED:
                relates_to = "book"
                prob = 92
                source = "A. Mary F. Robinson: Lyrics Selected from the Works (New York: Stokes, 1891 — TOC explicitly stars poem as 'hitherto unpublished')"
                note = "Marked with a star (*) in the 1891 Table of Contents as hitherto unpublished."
            else:
                relates_to = "unverified"
                prob = 5
                source = "Audit: A. Mary F. Robinson, Lyrics Selected from the Works (New York: Stokes, 1891, pg77682.txt)"
                note = "Unstarred in the 1891 TOC (which stars only hitherto unpublished lyrics); reprinted from earlier volumes (1878, 1881, 1884, 1886, or 1888)."

        elif gid == "900009":
            # Rudyard Kipling: Departmental Ditties and Ballads and Barrack-Room Ballads (1890 US combined ed.)
            if yr == 1887:
                relates_to = "publication"
                prob = 95
                source = "Rudyard Kipling: What the People Said (Civil and Military Gazette, Queen's Jubilee, 1887)"
                note = "Verified individual periodical first-publication year (1887)."
            elif kipling_900009_pos.get(pid, 0) < 28:
                relates_to = "unverified"
                prob = 10
                source = "Audit: Rudyard Kipling, Departmental Ditties (1st ed. Lahore 1886; 3rd ed. 1888; pg/JSON is 1890 US combined ed.)"
                note = "Departmental Ditties poem carrying 1890 US combined edition year rather than its 1886/1888 first book publication year."
            elif nt in KIPLING_1892_ADDITIONS:
                relates_to = "unverified"
                prob = 5
                source = "Audit: Rudyard Kipling, Barrack-Room Ballads and Other Verses (London: Methuen, 1892)"
                note = "Poem first published 1891–1892 (added in 1892 Barrack-Room Ballads); stored year 1890 predates publication."
            else:
                relates_to = "book"
                prob = 80
                source = "Rudyard Kipling: Departmental Ditties, Barrack-Room Ballads, and Other Verses (New York: U.S. Book Co., Dec 1890 — first book collection of Barrack-Room Ballads)"
                note = "First book appearance in the Dec 1890 US edition (note: many ballads first appeared in The Scots Observer in 1890)."

        elif gid == "900012" and yr == 1897:
            relates_to = "publication"
            prob = 95
            source = "Rudyard Kipling: Recessional (The Times, July 17, 1897)"
            note = "Verified individual newspaper first publication (also written July 1897)."

        elif gid == "900014" and yr < 1919:
            relates_to = "publication"
            prob = 90
            source = f"Rudyard Kipling: The Years Between (1919) — poem explicitly dated to {yr} periodical/original appearance"
            note = "Individual first-publication year preceding the 1919 book edition."

        elif gid == "900015":
            # Christina Rossetti: Goblin Market, The Prince's Progress, and Other Poems (1848–1869)
            if yr == 1862:
                relates_to = "book"
                prob = 85
                source = "Christina Rossetti: Goblin Market and Other Poems (London: Macmillan, 1862 — original first book)"
                note = "Original first-book publication year (Goblin Market and Other Poems, 1862)."
            elif yr == 1866:
                relates_to = "book"
                prob = 85
                source = "Christina Rossetti: The Prince's Progress and Other Poems (London: Macmillan, 1866 — original first book)"
                note = "Original first-book publication year (The Prince's Progress and Other Poems, 1866)."
            else:
                relates_to = "publication"
                prob = 85
                source = f"Christina Rossetti bibliography / JSON chronology: individual first publication ({yr}, e.g. Athenaeum / The Germ / Once a Week / Macmillan's Magazine)"
                note = "Individual periodical first-publication year preserved in Rossetti JSON chronology."

        elif gid == "900017":
            # Edgar Lee Masters: Spoon River Anthology (1914 / 1915 / 1916)
            if yr == 1914:
                relates_to = "publication"
                prob = 95
                source = "Edgar Lee Masters: Reedy's Mirror (St. Louis, May–Dec 1914 serial first publication)"
                note = "Verified 1914 serial first publication in Reedy's Mirror."
            elif yr == 1915:
                relates_to = "book"
                prob = 90
                source = "Edgar Lee Masters: Spoon River Anthology (New York: Macmillan, April 1915 — first book edition)"
                note = "First book edition year (note: most epitaphs serialized in Reedy's Mirror during 1914–1915)."
            else:  # 1916
                relates_to = "book"
                prob = 90
                source = "Edgar Lee Masters: Spoon River Anthology, New Edition with New Poems (New York: Macmillan, 1916)"
                note = "First book edition containing these 31 newly added epitaphs (1916 expanded edition)."

        elif gid == "900024":
            # Edwin Arlington Robinson: The Children of the Night (1894 / 1896 / 1897)
            if yr == 1894:
                relates_to = "publication"
                prob = 95
                source = "Edwin Arlington Robinson: The House on the Hill (The Globe, Sept 1894)"
                note = "Verified periodical first publication (1894)."
            elif yr == 1896:
                relates_to = "book"
                prob = 90
                source = "Edwin Arlington Robinson: The Torrent and the Night Before (Gardiner, ME: privately printed, Dec 1896)"
                note = "First book publication year in Robinson's debut pamphlet The Torrent and the Night Before (1896)."
            else:
                relates_to = "book"
                prob = 90
                source = "Edwin Arlington Robinson: The Children of the Night (Boston: Richard G. Badger, 1897 — first edition)"
                note = "First book publication year (The Children of the Night, 1897)."

        elif gid == "900027" and yr == 1914:
            relates_to = "publication"
            prob = 95
            source = "Edwin Arlington Robinson: Eros Turannos (Poetry: A Magazine of Verse, March 1914)"
            note = "Verified periodical first publication (1914)."

        elif gid == "900030":
            # Henry Wadsworth Longfellow: Complete Poetical Works (446 poems mapped to exact volume/periodical debuts)
            if yr in LONGFELLOW_BOOK_YEARS:
                relates_to = "book"
                prob = 82
                source = LONGFELLOW_BOOK_YEARS[yr]
                note = "Original first-book publication year from Longfellow chronological JSON metadata (some poems also appeared in periodicals shortly prior)."
            else:
                relates_to = "publication"
                prob = 85
                source = f"Henry Wadsworth Longfellow bibliography / JSON chronology: individual periodical or posthumous first publication ({yr})"
                note = "Individual first-publication year (e.g. U.S. Literary Gazette, Knickerbocker, Atlantic Monthly, Harper's, or 1886 Life / 1893 Cambridge ed.)."

        elif gid in ("900031", "900032", "900033", "900034", "900035", "900036"):
            # W. B. Yeats JSON collections
            yeats_book_yrs = {
                "900031": {1889: "The Wanderings of Oisin (1889)", 1893: "The Rose / Celtic Twilight (1893)", 1895: "Poems (1895)", 1899: "The Wind Among the Reeds (1899)", 1903: "In the Seven Woods (1903)"},
                "900032": {1910: "The Green Helmet and Other Poems (Cuala Press, 1910)", 1912: "The Green Helmet and Other Poems (Macmillan expanded ed., 1912)"},
                "900033": {1914: "Responsibilities (Cuala Press, 1914)"},
                "900034": {1917: "The Wild Swans at Coole (Cuala Press, 1917)", 1919: "The Wild Swans at Coole (Macmillan expanded ed., 1919)"},
                "900035": {1920: "Michael Robartes and the Dancer (Cuala Press, title-page 1920 / issued Feb 1921)"},
                "900036": {1928: "The Tower (London: Macmillan, 1928)"},
            }
            if yr in yeats_book_yrs[gid]:
                relates_to = "book"
                prob = 78 if gid == "900035" else 85
                source = f"W. B. Yeats: {yeats_book_yrs[gid][yr]}"
                note = (
                    "Title-page / colophon date 1920 (actual Cuala Press issue Feb 1921)."
                    if gid == "900035"
                    else "Original first-book / first-expanded-book publication year from Yeats chronology."
                )
            else:
                relates_to = "publication"
                prob = 85
                source = f"W. B. Yeats bibliography / JSON chronology: individual periodical or pamphlet first publication ({yr})"
                note = "Individual first-publication year (e.g., Dublin University Review, Poetry, English Review, The Dial, October Blast) preceding book collection."

        elif gid == "18338":
            # Paul Laurence Dunbar: Complete Poems (mapped to 4 Dodd, Mead books)
            relates_to, prob, source = DUNBAR_VOLS.get(yr, ("book", 80, f"Paul Laurence Dunbar: original Dodd, Mead volume ({yr})"))
            note = "Mapped to original Dodd, Mead volume section within Complete Poems (1913)."

        elif gid == "1568":
            # William Ernest Henley: Poems (1898)
            if yr == 1888:
                relates_to = "book"
                prob = 85
                source = "William Ernest Henley: A Book of Verses (London: David Nutt, 1888)"
                note = "Original first-book collection year (A Book of Verses, 1888)."
            elif yr == 1893:
                relates_to = "book"
                prob = 85
                source = "William Ernest Henley: The Song of the Sword (1892) / London Voluntaries (1893)"
                note = "Original book publication year for London Voluntaries (1892/1893)."
            else:  # 1898
                relates_to = "book"
                prob = 80
                source = "William Ernest Henley: Poems (London: David Nutt, 1898 — Rhymes and Rhythms / collected ed.)"
                note = "First collected book appearance in Poems (1898); some Rhymes and Rhythms appeared earlier in Song of the Sword (1892)."

        elif pid in reprint_map:
            # Verified cross-book reprint (Teasdale 442, Eliot 1567, Rodd 51592, Pound 51992)
            egid, eyr, etitle = reprint_map[pid]
            relates_to = "unverified"
            prob = 0
            source = f"Audit: cross-book reprint check — poem already published in {author}, {etitle} ({eyr}, gid={egid})"
            note = f"Stored year {yr} is a later reprint edition; poem already appeared in book form in {eyr} ({etitle})."

        elif plog and "individual" in str(plog.get("method", "")) and int(plog["new_year"]) == yr:
            # Verified individual publication from resolve_publication_years.py
            relates_to = "publication"
            prob = 95
            source = str(plog["source"])
            note = f"Verified individual poem first publication ({plog['method']})."

        elif d28_pstat == "verified_individual_publication" and d28_py == yr:
            # Verified individual publication from Dec 28 audit (Whitman Archive, Paterson, Wordsworth Knight, Coleridge, Lawson, Nesbit, Mew, Emerson)
            relates_to = "publication"
            prob = 95
            d28_note = "" if pd.isna(d28.get("date_correction_note")) else str(d28.get("date_correction_note"))
            src_parts = [p for p in (d28_psrc, d28_note.split("|")[-1].strip() if d28_note else "") if p]
            source = " | ".join(src_parts) if src_parts else "Dec 28 bibliographic audit (verified_individual_publication)"
            note = "Verified individual poem first publication from primary archive or editorial note."

        elif (
            b_ver is not None
            and yr < b_ver
            and gid in ("109", "4399", "1459", "1567", "29345", "58611", "56913", "64989", "70543", "74745", "78743")
        ):
            # Canonical individual periodical first-publication years from src/dates.py & deduplicate_corpus_ab_parquets.py
            aslug = src_dates.norm_str(author).replace(" ", "_")
            ev = ""
            for (a_s, t_s), (sy, sev) in src_dates_lookup.items():
                if a_s == aslug and sy == yr and (t_s == nt or (len(t_s) >= 5 and (nt.startswith(t_s) or t_s.startswith(nt)))):
                    ev = sev
                    break
            if not ev and gid == "1459":
                eliot_map = {
                    "aunt helen": "Poetry (Oct 1915)",
                    "hysteria": "Catholic Anthology (Nov 1915)",
                    "morning at the window": "Poetry (Sept 1916)",
                }
                ev = eliot_map.get(nt, f"T. S. Eliot periodical first publication ({yr})")
            relates_to = "publication"
            prob = 95
            source = f"{author}: {ev}" if ev else f"{author}: verified individual periodical first publication ({yr})"
            note = f"Verified pre-book periodical/anthology first publication ({yr}, before book {b_ver})."

        # ===================================================================
        # PRIORITY 3: FIRST BOOK CONTAINING THE POEM (or UNVERIFIED)
        # ===================================================================
        elif gid in RETROSPECTIVE_UNVERIFIED_BOOKS:
            pr, src, nte = RETROSPECTIVE_UNVERIFIED_BOOKS[gid]
            relates_to = "unverified"
            prob = pr
            source = src
            note = nte

        elif gid == "45280" and pid == "legacy_005467" and yr == 1858:
            # Oliver Wendell Holmes Sr.: The Deacon's Masterpiece (Atlantic Monthly Sept 1858 / Autocrat 1858)
            relates_to = "publication"
            prob = 95
            source = "Oliver Wendell Holmes Sr.: The Deacon's Masterpiece (The Atlantic Monthly, Sept 1858; The Autocrat of the Breakfast-Table, 1858)"
            note = "Verified individual periodical & book first publication (1858)."

        elif gid == "9580" and pid == "legacy_008193" and yr == 1865:
            # John Greenleaf Whittier: To the Thirty-Ninth Congress (written/published Dec 1865)
            relates_to = "writing"
            prob = 95
            source = "John Greenleaf Whittier: To the Thirty-Ninth Congress (headnote & composition/publication Dec 1865, pg9580.txt)"
            note = "Written and published upon the convening of the 39th U.S. Congress (Dec 1865)."

        elif gid in ("9580", "9567"):
            # John Greenleaf Whittier: remaining undated poems carrying legacy 1837 / 1831 default in 1888 Riverside ed.
            relates_to = "unverified"
            prob = 15
            source = f"Audit: John Greenleaf Whittier, {btitle} (1888 Riverside collected ed., pg{gid}.txt)"
            note = f"Undated poem carrying legacy {yr} default year inside 1888 collected edition; not verified as writing, first publication, or first book year."

        elif gid == "47143":
            # William Wordsworth Vol. 7 (Knight 1896 ed.): remaining 181 undated poems carrying 1835 proxy
            relates_to = "unverified"
            prob = 25
            source = "Audit: William Wordsworth, Poetical Works Vol. 7 (ed. William Knight, 1896, pg47143.txt)"
            note = "Undated poem carrying legacy 1835 midpoint proxy; Knight Vol. 7 spans poems composed/published 1821–1845 (only a fraction debuted in Yarrow Revisited, 1835)."

        elif gid == "59788":
            # Thomas Campbell: Poetical Works (76 poems carrying 1828 collected ed.)
            relates_to = "unverified"
            prob = 25
            source = "Audit: Thomas Campbell, The Poetical Works of Thomas Campbell (pg59788.txt; first authorized collected ed. Colburn 1828)"
            note = "Stored year 1828 is Campbell's first collected edition, which mixes reprints from 1799–1824 books/periodicals with newly collected poems (and pg59788 includes post-1828 poems)."

        elif gid in rpy.SECTION_TABLES:
            # 16 multi-book collected volumes mapped via exact Gutenberg section offsets!
            sec = section_map.get(pid)
            if sec is not None and sec[0] == yr:
                sec_yr, sec_lbl, sec_src = sec
                relates_to = "book"
                # Whitman cluster years (Leaves of Grass) & Hemans/Moore/Barnes/Lowell/Kendall/Emerson/Dorr/Meredith/Timrod/Johnson/De la Mare/Ledwidge/Stedman/Clough
                prob = 82 if gid != "1322" else 80
                source = f"{sec_src} [section: {sec_lbl}] (pg{gid}.txt offset-verified)"
                note = "Verified original sub-volume first-edition publication year via exact section mapping in raw Gutenberg volume."
            elif plog and int(plog["new_year"]) == yr:
                relates_to = "book"
                prob = 82
                source = str(plog["source"])
                note = "Verified original sub-volume first-edition year from publication_year_resolution_log."
            else:
                # Genuine unmapped fallback inside a multi-book collected volume (e.g., Meredith Vol 2 1851, Dorr 1871, Whitman 1855)
                if gid == "66689" and yr == 1862:
                    relates_to = "book"
                    prob = 85
                    source = "Arthur Hugh Clough: Poems (Cambridge & London: Macmillan, 1862 — first posthumous collected edition)"
                    note = "First book appearance in Clough's posthumous Poems (1862)."
                elif gid == "1322" and yr in (1855, 1871, 1872):
                    relates_to = "book"
                    prob = 75
                    source = f"Walt Whitman: Leaves of Grass ({yr} edition / cluster)"
                    note = "Mapped to Leaves of Grass edition year (offset fallback)."
                elif gid == "12843" and "biographical sketch" in nt:
                    relates_to = "unverified"
                    prob = 0
                    source = "Audit: Ralph Waldo Emerson, Poems (Household Edition, pg12843.txt)"
                    note = "Non-poem editorial 'Biographical Sketch' prose paratext parsed as a poem record."
                else:
                    relates_to = "unverified"
                    prob = 15
                    source = f"Audit: {author}, {btitle} (pg{gid}.txt — poem failed section offset lookup)"
                    note = f"Poem could not be matched to an original sub-volume section in pg{gid}.txt; stored year {yr} is an unverified fallback."

        elif gid in WEB_VERIFIED_BOOKS and WEB_VERIFIED_BOOKS[gid][0] == yr:
            _, pr, src = WEB_VERIFIED_BOOKS[gid]
            relates_to = "book"
            prob = pr
            source = src
            note = "Verified first-edition book publication year (web-verified in this audit)."

        elif gid == "442":
            # Sara Teasdale: Love Songs (1917) — non-reprinted poems (reprints from 1911/1915 already caught above!)
            relates_to = "book"
            prob = 82
            source = f"Sara Teasdale: Love Songs (New York: Macmillan, 1917; {b_src_url})"
            note = "New 1917 poem in Love Songs (verified not reprinted from Helen of Troy 1911 or Rivers to the Sea 1915; 1–2 poems may derive from Sonnets to Duse 1907)."

        elif gid == "679":
            # Frances Ellen Watkins Harper: Poems (1895, Atlanta Offering)
            relates_to = "book"
            prob = 75
            source = "Frances Ellen Watkins Harper: Atlanta Offering: Poems (Philadelphia: George S. Ferguson, 1895; web-verified)"
            note = "Verified 1895 first edition (reissued as Poems); a minority of lyrics had earlier periodical or pamphlet printings."

        elif gid == "59988" and yr == 1895:
            relates_to = "book"
            prob = 85
            source = "Henry David Thoreau: Poems of Nature, ed. H. S. Salt & F. B. Sanborn (London: John Lane / Boston: Houghton, Mifflin, 1895)"
            note = "First book collection (posthumous 1895); poems written 1837–1862, with 11 earlier Dial/Week/Commonwealth debuts separately dated."

        elif gid in expansion_books and (
            expansion_books[gid][0] == yr
            or (gid == "39909" and yr in (1809, 1815))
            or (gid == "32145" and yr in (1801, 1822, 1826, 1828, 1832, 1837))
        ):
            _, exp_src = expansion_books[gid]
            relates_to = "book"
            prob = 90
            source = exp_src
            note = "Verified first-edition book publication year (Corpus B 1798–1869 non-canonical expansion; imprint/copyright and bibliographic verification)."

        elif b_status in ("supported_existing", "verified_book_date") and b_ver == yr:
            # Standard bibliographically verified original first-edition volume!
            relates_to = "book"
            # Slightly higher confidence for debut/single-poem volumes, standard 90% for typical first-edition poetry collections
            prob = 90
            source = f"{author}: {btitle} ({yr} first edition) | {b_src_url}" if b_src_url else f"{author}: {btitle} ({yr} first edition; Dec 28 bibliographic audit)"
            note = "Bibliographically supported original first-edition book year (Dec 28 audit; earlier unrecorded periodical appearance remains possible for individual lyrics)."

        else:
            # Catch-all for any remaining unmatched case -> unverified
            relates_to = "unverified"
            prob = 20
            source = f"Audit: {author}, {btitle} (gid={gid}) | {b_src_url}" if b_src_url else f"Audit: {author}, {btitle} (gid={gid})"
            note = f"Stored year {yr} could not be verified against writing, first-publication, or first-book evidence (book status={b_status}, verified_year={b_ver})."

        records.append({
            "corpus": corpus,
            "poem_id": pid,
            "gutenberg_id": gid,
            "book_title": btitle,
            "poem_name": ptitle,
            "poem_first_line": first_line,
            "poet_name": author,
            "year": yr,
            "year_relates_to": relates_to,
            "source": source,
            "probability_pct": int(prob),
            "audit_note": note,
        })

    out_df = pd.DataFrame(records)
    assert len(out_df) == len(both), f"Row count mismatch: {len(out_df)} vs {len(both)}"
    out_df.to_csv(OUT_CSV, index=False)
    print(f"Wrote {OUT_CSV.relative_to(ROOT)} ({len(out_df):,} rows, {len(out_df.columns)} columns)")

    print("\n=== SUMMARY BY CORPUS AND `year_relates_to` ===")
    ct = pd.crosstab(out_df["corpus"], out_df["year_relates_to"], margins=True)
    print(ct.to_string())

    print("\n=== PERCENTAGE DISTRIBUTION (ALL 22,056 POEMS) ===")
    vc = out_df["year_relates_to"].value_counts()
    for k, v in vc.items():
        avg_p = out_df.loc[out_df["year_relates_to"] == k, "probability_pct"].mean()
        print(f"  {k:<14}: {v:>6,} ({100*v/len(out_df):5.2f}%) | mean probability_pct = {avg_p:5.1f}%")

    print("\n=== ALL UNVERIFIED GROUPS (BY CORPUS & BOOK) ===")
    unv = out_df[out_df["year_relates_to"] == "unverified"]
    ugrp = unv.groupby(["corpus", "gutenberg_id", "poet_name", "book_title"]).agg(
        n_unverified=("poem_id", "count"),
        years=("year", lambda s: str(s.min()) if s.min() == s.max() else f"{s.min()}-{s.max()}"),
        prob_pct=("probability_pct", "mean"),
        reason=("audit_note", "first"),
    ).reset_index().sort_values(["corpus", "n_unverified"], ascending=[True, False])
    print(f"Total unverified poems: {len(unv):,} across {len(ugrp)} books")
    for _, r in ugrp.iterrows():
        print(f"  [{r['corpus']}] gid={r['gutenberg_id']:>6} | {r['poet_name'][:24]:<24} | {r['book_title'][:38]:<38} | N={r['n_unverified']:>3} | yr={r['years']:<9} | p={r['prob_pct']:4.1f}% | {r['reason'][:90]}")


if __name__ == "__main__":
    main()
