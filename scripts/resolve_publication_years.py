#!/usr/bin/env python3
"""Resolve poem first-publication years across Corpus A and Corpus B parquets.

Precedence rule:
1. Individually verified first-publication year (web-verified & Dec 28 audit
   `verified_individual_publication` records preserved unless explicitly corrected).
2. Original first-edition book/section publication year extracted from the raw
   Project Gutenberg volume structure and verified via web bibliographic search.
3. Verified containing-book first-edition year for single-edition original volumes.
4. Emily Dickinson (gid=900002) retains composition years (1850-1886) in `year`
   per user preference; posthumous first-publication years are exported to
   `data/corpus/dickinson_first_publication_audit.csv`.

Outputs:
- Updated `data/corpus/all_poems.parquet` (14-column schema preserved)
- Updated `data/corpus_b_separate/corpus_b_poems.parquet` (14-column schema preserved)
- `data/corpus/publication_year_resolution_log.csv` (full record-level change log with method & source)
- `data/corpus/dickinson_first_publication_audit.csv` (Dickinson composition vs posthumous publication dates)
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PARQUET_A = ROOT / "data/corpus/all_poems.parquet"
PARQUET_B = ROOT / "data/corpus_b_separate/corpus_b_poems.parquet"
AUDIT_DIR = ROOT / "instructions/Where_Motifs_Gather_Publication_Year_Audit"
RAW_DIRS = (ROOT / "data/raw", ROOT / "data/corpus_b_separate/raw")
LOG_OUT = ROOT / "data/corpus/publication_year_resolution_log.csv"
DICKINSON_OUT = ROOT / "data/corpus/dickinson_first_publication_audit.csv"


def get_raw_text(gid: str) -> str | None:
    for d in RAW_DIRS:
        p = d / f"pg{gid}.txt"
        if p.exists():
            return p.read_text(encoding="utf-8", errors="replace")
    return None


def norm_match(s: str) -> str:
    s = unicodedata.normalize("NFKC", str(s)).lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def locate_poem_offset(raw: str, raw_norm: str, norm_to_raw: list[int], poem_text: str, poem_title: str, start_after: int = 0) -> int | None:
    """Locate a poem's character offset in raw text using normalized body/title snippets."""
    lines = [ln.strip() for ln in str(poem_text).splitlines() if ln.strip()]
    candidates = []
    # Prefer body lines (skip line 0 if it duplicates poem_title)
    body_lines = lines[1:] if len(lines) > 1 and norm_match(lines[0]) == norm_match(poem_title) else lines
    if body_lines:
        joined = norm_match(" ".join(body_lines[:4]))
        if len(joined) >= 30:
            candidates.append(joined[:90])
            candidates.append(joined[:55])
            candidates.append(joined[:35])
    full_joined = norm_match(" ".join(lines[:4]))
    if len(full_joined) >= 25:
        candidates.append(full_joined[:70])
        candidates.append(full_joined[:40])
    nt = norm_match(poem_title)
    if len(nt) >= 12:
        candidates.append(nt)

    # Convert raw start_after to approximate raw_norm index via binary search
    lo, hi = 0, len(norm_to_raw) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if norm_to_raw[mid] < start_after:
            lo = mid + 1
        else:
            hi = mid
    norm_start = lo

    for cand in candidates:
        if not cand:
            continue
        pos = raw_norm.find(cand, norm_start)
        if pos != -1:
            return norm_to_raw[pos]
    return None


def build_norm_index(raw: str) -> tuple[str, list[int]]:
    """Build lowercase alphanumeric-collapsed text and char-offset map back to `raw`."""
    out_chars: list[str] = []
    pos_map: list[int] = []
    prev_space = True
    for i, ch in enumerate(raw):
        c = ch.lower()
        if ("a" <= c <= "z") or ("0" <= c <= "9"):
            out_chars.append(c)
            pos_map.append(i)
            prev_space = False
        else:
            if not prev_space:
                out_chars.append(" ")
                pos_map.append(i)
                prev_space = True
    return "".join(out_chars), pos_map


# Ordered (min_raw_offset, year, section_label, source_note) tables for multi-book collected volumes.
# Offsets are exact byte positions verified against local pg{gid}.txt files; years are web-verified first editions.
SECTION_TABLES: dict[str, tuple[int, list[tuple[int, int, str, str]]]] = {
    # --- CORPUS A ---
    # Felicia Hemans (66785, 678 poems): chronological collected edition (1875) organized by original book
    "66785": (59000, [
        (59000,   1808, "Juvenile Poems / England and Spain", "Hemans: Poems (1808)"),
        (119700,  1812, "The Domestic Affections", "Hemans: The Domestic Affections, and Other Poems (1812)"),
        (154450,  1816, "The Restoration of the Works of Art to Italy", "Hemans: Restoration of the Works of Art to Italy (1816)"),
        (183300,  1817, "Modern Greece", "Hemans: Modern Greece (1817)"),
        (235000,  1818, "Translations from Camoens & Miscellaneous", "Hemans: Translations from Camoens and Other Poets (1818)"),
        (350400,  1819, "Tales and Historic Scenes", "Hemans: Tales and Historic Scenes, in Verse (1819)"),
        (547800,  1820, "The Sceptic / Superstition and Revelation / Italian Literature", "Hemans: The Sceptic (1820)"),
        (711850,  1821, "Dartmoor", "Hemans: Dartmoor (1821)"),
        (732150,  1822, "Welsh Melodies", "Hemans: Welsh Melodies (1822)"),
        (767550,  1823, "The Vespers of Palermo / Siege of Valencia", "Hemans: Siege of Valencia & Vespers of Palermo (1823)"),
        (1487600, 1825, "The Forest Sanctuary & Lays of Many Lands", "Hemans: The Forest Sanctuary, with Lays of Many Lands (1825)"),
        (1774200, 1828, "Records of Woman", "Hemans: Records of Woman: With Other Poems (1828)"),
        (2031450, 1830, "Songs of the Affections", "Hemans: Songs of the Affections, with Other Poems (1830)"),
        (2377400, 1834, "Hymns for Childhood / National Lyrics / Scenes and Hymns of Life", "Hemans: Hymns for Childhood / National Lyrics / Scenes and Hymns of Life (1834)"),
        (2769000, 1836, "Thoughts During Sickness / Poetical Remains", "Hemans: Poetical Remains (posthumous, 1836)"),
    ]),
    # E. Pauline Johnson (5625, 88 poems): Flint and Feather (1912)
    "5625": (27000, [
        (27000,  1895, "The White Wampum", "Pauline Johnson: The White Wampum (1895)"),
        (85600,  1903, "Canadian Born", "Pauline Johnson: Canadian Born (1903)"),
        (122000, 1912, "Miscellaneous Poems (Flint and Feather)", "Pauline Johnson: Flint and Feather (1912)"),
    ]),
    # Julia C. R. Dorr (54912, 210 poems): Poems Complete Edition (1892)
    "54912": (13400, [
        (13400,  1872, "Earlier Poems", "Julia C. R. Dorr: Poems (1872)"),
        (152000, 1879, "Friar Anselmo and Other Poems", "Julia C. R. Dorr: Friar Anselmo, and Other Poems (1879)"),
        (243100, 1885, "Sonnets & Afternoon Songs", "Julia C. R. Dorr: Afternoon Songs (1885)"),
        (372250, 1892, "Later Poems", "Julia C. R. Dorr: Poems, Complete Edition (1892)"),
    ]),
    # George Meredith Vol 1 (1381, 86 poems)
    "1381": (12000, [
        (12000,  1851, "Poems (1851) & Pastorals", "George Meredith: Poems (1851)"),
        (144800, 1862, "Poems of the English Roadside & Modern Love", "George Meredith: Modern Love, and Poems of the English Roadside (1862)"),
    ]),
    # George Meredith Vol 2 (1382, 75 poems)
    "1382": (12000, [
        (12000,  1883, "Poems and Lyrics of the Joy of Earth", "George Meredith: Poems and Lyrics of the Joy of Earth (1883)"),
        (131800, 1887, "Ballads and Poems of Tragic Life", "George Meredith: Ballads and Poems of Tragic Life (1887)"),
        (211900, 1888, "A Reading of Earth", "George Meredith: A Reading of Earth (1888)"),
    ]),
    # Henry Timrod (845, 82 poems)
    "845": (47400, [
        (47400,  1860, "Poems (1860)", "Henry Timrod: Poems (1860)"),
        (187550, 1873, "Poems Written in War Times & Sonnets", "Henry Timrod: The Poems of Henry Timrod (Hayne ed., 1873)"),
        (222850, 1899, "Poems Now First Collected", "Henry Timrod: Poems, Memorial Edition (1899)"),
    ]),
    # Walt Whitman (1322, 359 poems): Leaves of Grass clusters (ONLY applied to unverified 1855-default rows!)
    "1322": (400, [
        (400,    1867, "Book I. Inscriptions", "Whitman: Leaves of Grass (Inscriptions cluster, 1867/1871)"),
        (16000,  1860, "Book II. Starting from Paumanok", "Whitman: Leaves of Grass (3rd ed., 1860)"),
        (35000,  1855, "Book III. Song of Myself", "Whitman: Leaves of Grass (1st ed., 1855)"),
        (126500, 1860, "Book IV. Children of Adam", "Whitman: Leaves of Grass (3rd ed., 1860)"),
        (158200, 1860, "Book V. Calamus", "Whitman: Leaves of Grass (3rd ed., 1860)"),
        (188500, 1856, "Book VI-IX. Salut au Monde / Open Road / Brooklyn Ferry / Answerer", "Whitman: Leaves of Grass (2nd ed., 1856)"),
        (238400, 1860, "Book X-XI. Our Old Feuillage / Song of Joys", "Whitman: Leaves of Grass (3rd ed., 1860)"),
        (259800, 1856, "Book XII. Song of the Broad-Axe", "Whitman: Leaves of Grass (2nd ed., 1856)"),
        (277800, 1871, "Book XIII. Song of the Exposition", "Whitman: After All, Not to Create Only / Leaves of Grass (1871)"),
        (292700, 1874, "Book XIV. Song of the Redwood-Tree", "Whitman: Harper's New Monthly Magazine (Feb 1874)"),
        (299400, 1855, "Book XV. A Song for Occupations", "Whitman: Leaves of Grass (1st ed., 1855)"),
        (312400, 1856, "Book XVI. A Song of the Rolling Earth", "Whitman: Leaves of Grass (2nd ed., 1856)"),
        (321600, 1871, "Book XVII. Birds of Passage", "Whitman: Leaves of Grass (Birds of Passage cluster, 1871/1881)"),
        (342900, 1860, "Book XVIII. A Broadway Pageant", "Whitman: New York Times (June 1860) / Drum-Taps (1865)"),
        (348750, 1860, "Book XIX. Sea-Drift", "Whitman: Leaves of Grass (3rd ed., 1860)"),
        (371550, 1860, "Book XX. By the Roadside", "Whitman: Leaves of Grass (1855-1860; By the Roadside cluster)"),
        (387150, 1865, "Book XXI. Drum-Taps", "Whitman: Drum-Taps (1865)"),
        (452300, 1865, "Book XXII. Memories of President Lincoln", "Whitman: Sequel to Drum-Taps (1865)"),
        (467150, 1856, "Book XXIII. By Blue Ontario's Shore", "Whitman: Leaves of Grass (2nd ed., 1856)"),
        (491900, 1871, "Book XXIV. Autumn Rivulets", "Whitman: Leaves of Grass / Passage to India (1871)"),
        (552150, 1869, "Book XXV. Proud Music of the Storm", "Whitman: Atlantic Monthly (Feb 1869)"),
        (561500, 1871, "Book XXVI. Passage to India", "Whitman: Passage to India (1871)"),
        (575600, 1874, "Book XXVII. Prayer of Columbus", "Whitman: Harper's New Monthly Magazine (March 1874)"),
        (578950, 1855, "Book XXVIII-XXIX. The Sleepers / To Think of Time", "Whitman: Leaves of Grass (1st ed., 1855)"),
        (602350, 1871, "Book XXX. Whispers of Heavenly Death", "Whitman: Passage to India / Leaves of Grass (1871)"),
        (617700, 1872, "Book XXXI. Thou Mother with Thy Equal Brood", "Whitman: As a Strong Bird on Pinions Free (1872)"),
        (627500, 1881, "Book XXXII. From Noon to Starry Night", "Whitman: Leaves of Grass (1881)"),
        (660150, 1860, "Book XXXIII. Songs of Parting", "Whitman: Leaves of Grass (3rd ed., 1860)"),
        (682700, 1888, "Book XXXIV. Sands at Seventy", "Whitman: November Boughs (1888)"),
        (715000, 1891, "Book XXXV. Good-Bye My Fancy", "Whitman: Good-Bye My Fancy (1891)"),
    ]),
    # Percy Bysshe Shelley (4800, 301 poems): Hutchinson Oxford ed. (ONLY applied to unverified 1810-default rows!)
    "4800": (45000, [
        (45000,   1816, "Alastor", "Shelley: Alastor, or The Spirit of Solitude (1816)"),
        (117200,  1818, "The Revolt of Islam", "Shelley: The Revolt of Islam (1818)"),
        (416650,  1819, "Rosalind and Helen / Julian and Maddalo", "Shelley: Rosalind and Helen (1819)"),
        (518000,  1820, "Prometheus Unbound", "Shelley: Prometheus Unbound, with Other Poems (1820)"),
        (679650,  1819, "The Cenci", "Shelley: The Cenci (1819)"),
        (834000,  1832, "The Mask of Anarchy", "Shelley: The Masque of Anarchy (posthumous, 1832)"),
        (856200,  1839, "Peter Bell the Third", "Shelley: Poetical Works (Mary Shelley ed., 1839)"),
        (920300,  1824, "The Witch of Atlas", "Shelley: Posthumous Poems (1824)"),
        (960400,  1820, "Oedipus Tyrannus", "Shelley: Oedipus Tyrannus (1820)"),
        (1007500, 1821, "Epipsychidion", "Shelley: Epipsychidion (1821)"),
        (1053800, 1821, "Adonais", "Shelley: Adonais (1821)"),
        (1089450, 1822, "Hellas", "Shelley: Hellas (1822)"),
        (1268000, 1824, "Early & Posthumous Shorter Poems (1814-1822)", "Shelley: Posthumous Poems (1824) / Poetical Works"),
    ]),

    # --- CORPUS B ---
    # Thomas Moore (8187, 933 poems): Complete Poems organized by original volume
    "8187": (50500, [
        (50500,   1800, "Odes of Anacreon & Greek Anthology", "Thomas Moore: Odes of Anacreon (1800)"),
        (154500,  1801, "Juvenile Poems (Thomas Little)", "Thomas Moore: Poetical Works of the Late Thomas Little (1801)"),
        (311400,  1806, "Poems Relating to America (Epistles, Odes)", "Thomas Moore: Epistles, Odes, and Other Poems (1806)"),
        (412100,  1808, "Irish Melodies", "Thomas Moore: Irish Melodies (first numbers, 1808)"),
        (556450,  1818, "National Airs", "Thomas Moore: A Selection of Popular National Airs (1818)"),
        (607300,  1816, "Sacred Songs", "Thomas Moore: Sacred Songs (1816)"),
        (648200,  1827, "Set of Glees", "Thomas Moore: A Set of Glees (1827)"),
        (653100,  1830, "Legendary Ballads", "Thomas Moore: Legendary Ballads (1830)"),
        (668650,  1841, "Ballads, Songs, Unpublished & Miscellaneous Poems", "Thomas Moore: Poetical Works Collected by Himself (1840-1841)"),
        (846300,  1826, "Evenings in Greece", "Thomas Moore: Evenings in Greece (1826)"),
        (906600,  1839, "Alciphron", "Thomas Moore: Alciphron (1839)"),
        (953950,  1817, "Lalla Rookh", "Thomas Moore: Lalla Rookh (1817)"),
        (1313000, 1823, "The Loves of the Angels & Rhymes on the Road", "Thomas Moore: Loves of the Angels / Rhymes on the Road (1823)"),
        (1452300, 1808, "Corruption and Intolerance", "Thomas Moore: Corruption and Intolerance (1808)"),
        (1500400, 1813, "Intercepted Letters (Twopenny Post-Bag)", "Thomas Moore: Intercepted Letters (1813)"),
        (1542250, 1828, "Satirical and Humorous / Political Poems", "Thomas Moore: Odes upon Cash, Corn, Catholics / Satirical Poems (1828)"),
        (1907200, 1823, "Fables for the Holy Alliance", "Thomas Moore: Fables for the Holy Alliance (1823)"),
        (1948150, 1818, "The Fudge Family in Paris", "Thomas Moore: The Fudge Family in Paris (1818)"),
        (2042800, 1835, "The Fudges in England", "Thomas Moore: The Fudges in England (1835)"),
    ]),
    # William Barnes (21785, 428 poems): Three Dorset Collections
    "21785": (20100, [
        (20100,  1844, "First Collection", "William Barnes: Poems of Rural Life in the Dorset Dialect, First Collection (1844)"),
        (232800, 1859, "Second Collection", "William Barnes: Hwomely Rhymes, Second Collection (1859)"),
        (414300, 1863, "Third Collection", "William Barnes: Poems of Rural Life, Third Collection (1863)"),
    ]),
    # James Russell Lowell (13310, 360 poems): Complete Poetical Works
    "13310": (15000, [
        (15000,   1841, "Earlier Poems (A Year's Life)", "James Russell Lowell: A Year's Life (1841)"),
        (66200,   1844, "Sonnets & Miscellaneous Poems (Legend of Brittany)", "James Russell Lowell: Poems (1844)"),
        (306600,  1848, "Memorial Verses / Vision of Sir Launfal / Fable for Critics / Biglow Papers I", "James Russell Lowell: Poems 2nd Ser. / Launfal / Biglow Papers I (1848)"),
        (730800,  1867, "The Biglow Papers, Second Series", "James Russell Lowell: The Biglow Papers, Second Series (1867)"),
        (975950,  1868, "Under the Willows & Poems of the War", "James Russell Lowell: Under the Willows and Other Poems (1868)"),
        (1196550, 1877, "Three Memorial Poems", "James Russell Lowell: Three Memorial Poems (1877)"),
        (1238100, 1888, "Heartsease and Rue", "James Russell Lowell: Heartsease and Rue (1888)"),
        (1411100, 1895, "Last Poems", "James Russell Lowell: Last Poems (posthumous, 1895)"),
    ]),
    # Henry Kendall (962, 241 poems): Collected Poems
    "962": (23500, [
        (23500,  1862, "Poems and Songs", "Henry Kendall: Poems and Songs (1862)"),
        (117900, 1869, "Leaves from Australian Forests", "Henry Kendall: Leaves from Australian Forests (1869)"),
        (246600, 1880, "Songs from the Mountains", "Henry Kendall: Songs from the Mountains (1880)"),
        (379550, 1886, "Early Poems & Other Poems (Posthumous Collected)", "Henry Kendall: The Poems of Henry Kendall (1886)"),
    ]),
    # Ralph Waldo Emerson (12843, 219 poems): Household Edition
    "12843": (22800, [
        (22800,  1847, "Poems (1847)", "Ralph Waldo Emerson: Poems (1847)"),
        (150700, 1867, "May-Day and Other Pieces", "Ralph Waldo Emerson: May-Day and Other Pieces (1867)"),
        (258900, 1884, "Appendix (Household Edition)", "Ralph Waldo Emerson: Poems, Household Edition Appendix (1884)"),
    ]),
    # Walter de la Mare (12031, 145 poems): Collected Poems 1901-1918 Vol I
    "12031": (3100, [
        (3100,  1906, "Poems: 1906", "Walter de la Mare: Poems (1906)"),
        (47300, 1912, "The Listeners", "Walter de la Mare: The Listeners and Other Poems (1912)"),
        (82900, 1918, "Motley", "Walter de la Mare: Motley and Other Poems (1918)"),
    ]),
    # Francis Ledwidge (53621, 126 poems): Complete Poems
    "53621": (16000, [
        (16000,  1915, "Songs of the Fields", "Francis Ledwidge: Songs of the Fields (1915)"),
        (68450,  1917, "Songs of Peace", "Francis Ledwidge: Songs of Peace (1917)"),
        (101000, 1918, "Last Songs", "Francis Ledwidge: Last Songs (1918)"),
    ]),
    # Edmund Clarence Stedman (70763, 93 poems): Poetical Works
    "70763": (8800, [
        (8800,   1860, "Early Poems (Published 1860)", "E. C. Stedman: Poems, Lyrical and Idyllic (1860)"),
        (100550, 1864, "Alice of Monmouth and Other Poems (Published 1864)", "E. C. Stedman: Alice of Monmouth and Other Poems (1864)"),
        (196800, 1869, "The Blameless Prince and Other Poems (Published 1869)", "E. C. Stedman: The Blameless Prince and Other Poems (1869)"),
        (353300, 1873, "Later Poems", "E. C. Stedman: Poetical Works (1873)"),
    ]),
    # Arthur Hugh Clough (66689, 177 poems): Poems (1862) + Dipsychus (1865) + Amours de Voyage (1858)
    "66689": (9000, [
        (9000,   1862, "Early Poems & Religious Poems", "Arthur Hugh Clough: Poems (1862)"),
        (130400, 1865, "Dipsychus", "Arthur Hugh Clough: Letters and Remains (Dipsychus, 1865)"),
        (220200, 1862, "Poems on Life and Duty", "Arthur Hugh Clough: Poems (1862)"),
        (359200, 1858, "Amours de Voyage", "Arthur Hugh Clough: Amours de Voyage (Atlantic Monthly, 1858)"),
        (446200, 1862, "Mari Magno / Songs in Absence / Miscellaneous", "Arthur Hugh Clough: Poems (1862)"),
    ]),
}

# Individual poem first-publication year overrides verified via web search & primary bibliographic notes
INDIVIDUAL_OVERRIDES_A: dict[str, tuple[int, str]] = {
    # John Greenleaf Whittier: age-1 1808 bug -> verified July 1858 Atlantic Monthly
    "legacy_008279": (1858, "Whittier: The Swan Song of Parson Avery, Atlantic Monthly (July 1858)"),
    # Oliver Wendell Holmes Sr. (45280, 4 poems)
    "legacy_005467": (1858, "Holmes: The Deacon's Masterpiece, Atlantic Monthly (Sept 1858)"),
    "legacy_005468": (1848, "Holmes: On Lending a Punch-Bowl, Poems (1848)"),
    "legacy_005469": (1831, "Holmes: The Last Leaf (1831; collected 1836)"),
    "legacy_005470": (1831, "Holmes: The Star and the Water-Lily, The Amateur (March 26, 1831)"),
    # Walt Whitman: Transpositions first published in 2nd ed. Leaves of Grass (1856)
    "legacy_000593": (1856, "Whitman: Transpositions (as Poem of the Propositions of Nakedness), Leaves of Grass 2nd ed. (1856)"),
    # Percy Bysshe Shelley (4800): 3 poems missed by offset lookup
    "legacy_002675": (1816, "Shelley: Sonnet from the Italian of Dante (Guido, I would...), Alastor and Other Poems (1816)"),
    "legacy_002683": (1824, "Shelley: Scenes from the Faust of Goethe, Posthumous Poems (1824)"),
    "legacy_002743": (1887, "Shelley: Evening: To Harriet, first published in Dowden's Life of Shelley (1886/1887)"),
}

INDIVIDUAL_OVERRIDES_B: dict[str, tuple[int, str]] = {
    # Fitz-Greene Halleck (34762): verified individual debuts
    "proposal_pg34762_000098_000878": (1819, "Halleck: Fanny (standalone 1st ed., 1819)"),
    "proposal_pg34762_002022_002384": (1828, "Halleck: poem dated Dec. 20, 1828"),
    "proposal_pg34762_002389_002405": (1821, "Halleck: Epistle dated 1821 (Fanny 2nd ed., 1821)"),
    "proposal_pg34762_002757_002832": (1831, "Halleck: Address at the Opening of a New Theatre (Nov 1831)"),
    # Edwin Waugh (55921): Come Whoam to thi Childer an' Me -> 1856 Manchester Examiner
    "proposal_pg55921_000063_000118": (1856, "Waugh: Come Whoam to thi' Childer an' Me, Manchester Examiner (June 11, 1856)"),
    # Henry Kendall (962): letter in introductory memoir (1862 date, published in collected memoir 1886)
    "proposal_pg962_000545_000582": (1886, "Henry Kendall: Jan 21, 1862 letter published in Poems of Henry Kendall Memoir (1886)"),
}

# Book-level verified first-edition corrections (where existing single year was inaccurate/placeholder)
BOOK_LEVEL_OVERRIDES_A: dict[str, tuple[int, str]] = {
    # Thoreau Poems of Nature (59988): currently placeholder 1850; first book edition is 1895 (Salt & Sanborn),
    # overridden below for individual poems with verified Dial (1840-1844) / Week (1849) / Walden (1854) / Commonwealth (1863) notes!
    "59988": (1895, "Thoreau: Poems of Nature (Salt & Sanborn 1st ed., 1895)"),
}

BOOK_LEVEL_OVERRIDES_B: dict[str, tuple[int, str]] = {
    # Edwin Waugh Lancashire Songs (55921): currently 1863 -> verified 1st edition 1865
    "55921": (1865, "Edwin Waugh: Lancashire Songs (1st ed., 1865)"),
}


def parse_rosenberg_toc_years() -> dict[str, tuple[int, str]]:
    """Extract Isaac Rosenberg's exact pamphlet/periodical first-publication years from pg66889.txt."""
    raw = get_raw_text("66889")
    if not raw:
        return {}
    toc_start = raw.find("CONTENTS")
    bib_start = raw.find("BIBLIOGRAPHICAL NOTE")
    toc = raw[toc_start:bib_start]
    mapping: dict[str, tuple[int, str]] = {}
    for ln in toc.splitlines():
        s = ln.strip()
        if not s:
            continue
        # Remove trailing page number
        title_part = re.sub(r"\s+\d+\s*$", "", s).strip()
        if not title_part:
            continue
        if title_part.startswith("*"):
            mapping[norm_match(title_part.lstrip("* "))] = (1912, "Rosenberg: Night and Day pamphlet (1912)")
        elif title_part.startswith("§"):
            mapping[norm_match(title_part.lstrip("§ "))] = (1915, "Rosenberg: Youth pamphlet (1915)")
        elif title_part.startswith("†"):
            mapping[norm_match(title_part.lstrip("† "))] = (1916, "Rosenberg: Moses pamphlet (1916)")
    # Explicit periodical appearances documented in Bibliographical Note
    periodical = {
        "the dead heroes": (1914, "Rosenberg: South African Women in Council (Dec 1914)"),
        "beauty": (1914, "Rosenberg: South African Women in Council (Dec 1914)"),
        "marching": (1916, "Rosenberg: Poetry (Dec 1916)"),
        "break of day in the trenches": (1916, "Rosenberg: Poetry (Dec 1916)"),
        "killed in action": (1919, "Rosenberg: Colour (Oct 1919)"),
    }
    for k, v in periodical.items():
        if k not in mapping or v[0] < mapping[k][0]:
            mapping[k] = v
    return mapping


def parse_shelley_published_year(raw: str, offset: int) -> tuple[int, str] | None:
    """Check if Hutchinson's Oxford Shelley text prints an explicit `Published ... YYYY` note right near a poem."""
    # Look in a narrow window around the poem start/header (250 chars before to 450 chars after)
    window = raw[max(0, offset - 250) : min(len(raw), offset + 500)]
    m = re.search(r"Published\s+(?:in\s+[^,.\n]{0,40},?\s*)?(18[1-7]\d)", window)
    if m:
        yr = int(m.group(1))
        return yr, f"Shelley (Hutchinson 1914 editorial note: {m.group(0).strip()})"
    return None


def parse_thoreau_notes() -> dict[str, tuple[int, str]]:
    """Verified first publications for Thoreau poems in Poems of Nature (59988)."""
    return {
        "sympathy": (1840, "Thoreau: The Dial (July 1840)"),
        "smoke": (1843, "Thoreau: The Dial (April 1843) / Walden (1854)"),
        "haze": (1843, "Thoreau: The Dial (April 1843) / A Week (1849)"),
        "mist": (1849, "Thoreau: A Week on the Concord and Merrimack Rivers (1849)"),
        "inspiration": (1863, "Thoreau: Boston Commonwealth (1863)"),
        "the fisher s boy": (1849, "Thoreau: A Week on the Concord and Merrimack Rivers (1849)"),
        "sic vita": (1841, "Thoreau: The Dial (July 1841)"),
        "rumors from an aeolian harp": (1842, "Thoreau: The Dial (Oct 1842)"),
        "to the maiden in the east": (1842, "Thoreau: The Dial (Oct 1842)"),
        "the summer rain": (1842, "Thoreau: The Dial (Oct 1842)"),
        "within the circuit of this plodding life": (1842, "Thoreau: The Dial (July 1842)"),
        "the mountain": (1849, "Thoreau: A Week on the Concord and Merrimack Rivers (1849)"),
        "the fall of the leaf": (1863, "Thoreau: Boston Commonwealth (1863)"),
        "the black knight": (1842, "Thoreau: The Dial (Oct 1842)"),
        "nature": (1842, "Thoreau: The Dial (1842)"),
    }


def parse_campbell_known() -> dict[str, tuple[int, str]]:
    """Verified first publications for major Thomas Campbell works in pg59788."""
    return {
        "the pleasures of hope": (1799, "Thomas Campbell: The Pleasures of Hope (1799)"),
        "gertrude of wyoming": (1809, "Thomas Campbell: Gertrude of Wyoming (1809)"),
        "o connor s child": (1809, "Thomas Campbell: Gertrude of Wyoming, 2nd ed. (1809/1810)"),
        "theodric": (1824, "Thomas Campbell: Theodric; a Domestic Tale (1824)"),
        "lochiel s warning": (1802, "Thomas Campbell: Lochiel's Warning (1802)"),
        "hohenlinden": (1802, "Thomas Campbell: Hohenlinden (1802)"),
        "ye mariners of england": (1801, "Thomas Campbell: Morning Chronicle (March 1801)"),
        "battle of the baltic": (1809, "Thomas Campbell: Gertrude of Wyoming and Other Poems (1809)"),
        "lord ullin s daughter": (1809, "Thomas Campbell: Gertrude of Wyoming and Other Poems (1809)"),
        "the exile of erin": (1801, "Thomas Campbell: Morning Chronicle (Jan 1801)"),
        "the soldier s dream": (1804, "Thomas Campbell: The Soldier's Dream (1804)"),
    }


def parse_bryant_known() -> dict[str, tuple[int, str]]:
    """Verified first publications for major William Cullen Bryant poems in pg16341."""
    return {
        "thanatopsis": (1817, "Bryant: North American Review (Sept 1817)"),
        "to a waterfowl": (1818, "Bryant: North American Review (March 1818)"),
        "the yellow violet": (1821, "Bryant: Poems (1821)"),
        "green river": (1821, "Bryant: The Idle Man / Poems (1821)"),
        "the ages": (1821, "Bryant: Poems (1821)"),
        "inscription for the entrance to a wood": (1817, "Bryant: North American Review (Sept 1817)"),
        "a forest hymn": (1825, "Bryant: United States Literary Gazette (April 1825)"),
        "the death of the flowers": (1825, "Bryant: New York Review (Nov 1825)"),
        "to the fringed gentian": (1832, "Bryant: Poems (1832)"),
        "the prairies": (1833, "Bryant: Knickerbocker Magazine (Dec 1833)"),
        "oh fairest of the rural maids": (1832, "Bryant: Poems (1832)"),
        "the battlefield": (1837, "Bryant: Democratic Review (Oct 1837)"),
        "the antiquity of freedom": (1842, "Bryant: Knickerbocker / The Fountain (1842)"),
    }


def load_dec28_verified_ids() -> tuple[set[str], pd.DataFrame]:
    """Load poem_ids with `verified_individual_publication` from the Dec 28 audit + Dickinson collection dates."""
    ver_ids: set[str] = set()
    dickinson_rows = pd.DataFrame()
    for fname in ("corpus_a_poems_corrected.csv", "corpus_b_poems_corrected.csv"):
        p = AUDIT_DIR / fname
        if not p.exists():
            continue
        df = pd.read_csv(
            p,
            usecols=["poem_id", "gutenberg_id", "poem_title", "poem_first_publication_year", "poem_year_verification_status", "documented_collection_year", "documented_collection_source"],
            low_memory=False,
        )
        ver_ids.update(df.loc[df["poem_year_verification_status"] == "verified_individual_publication", "poem_id"].astype(str))
        if fname.startswith("corpus_a"):
            dickinson_rows = df[df["gutenberg_id"].astype(str) == "900002"].copy()
    # Also include our 5 newly web-verified deduplication years
    ver_ids.update({"legacy_000540", "legacy_000510", "legacy_003387", "legacy_003389", "legacy_003393", "legacy_003396", "legacy_003391"})
    return ver_ids, dickinson_rows


def resolve_section_year(offset: int, sections: list[tuple[int, int, str, str]]) -> tuple[int, str, str]:
    chosen = sections[0]
    for sec in sections:
        if offset >= sec[0]:
            chosen = sec
        else:
            break
    return chosen[1], chosen[2], chosen[3]


def process_corpus(
    path: Path,
    corpus_label: str,
    verified_ids: set[str],
    indiv_overrides: dict[str, tuple[int, str]],
    book_overrides: dict[str, tuple[int, str]],
    rosenberg_map: dict[str, tuple[int, str]],
    thoreau_map: dict[str, tuple[int, str]],
    campbell_map: dict[str, tuple[int, str]],
    bryant_map: dict[str, tuple[int, str]],
) -> tuple[pd.DataFrame, list[dict]]:
    df = pd.read_parquet(path)
    orig_cols = list(df.columns)
    orig_dtypes = df.dtypes.to_dict()
    changes: list[dict] = []

    # Cache normalized raw texts only for gids we actually scan
    needed_gids = set(SECTION_TABLES.keys()) & set(df["gutenberg_id"].astype(str).unique())
    raw_cache: dict[str, tuple[str, str, list[int]]] = {}
    for gid in sorted(needed_gids):
        raw = get_raw_text(gid)
        if raw:
            rn, rmap = build_norm_index(raw)
            raw_cache[gid] = (raw, rn, rmap)

    for idx in range(len(df)):
        row = df.iloc[idx]
        pid = str(row["poem_id"])
        gid = str(row["gutenberg_id"])
        old_yr = int(row["year"])
        title = str(row["poem_title"])
        ntitle = norm_match(title)

        # Skip Emily Dickinson (900002) per user choice A1
        if gid == "900002":
            continue

        new_yr: int | None = None
        method = ""
        source = ""

        # 1. Explicit web-verified individual poem override
        if pid in indiv_overrides:
            new_yr, source = indiv_overrides[pid]
            method = "verified_individual_web"

        # 2. Isaac Rosenberg (66889): bibliographical note & TOC pamphlet symbols (*, §, †)
        elif gid == "66889" and ntitle in rosenberg_map:
            new_yr, source = rosenberg_map[ntitle]
            method = "verified_individual_bibliographical_note"

        # 3. Thoreau (59988): Dial/Week/Walden/Commonwealth verified debuts vs 1895 1st edition
        elif gid == "59988":
            if ntitle in thoreau_map:
                new_yr, source = thoreau_map[ntitle]
                method = "verified_individual_web"
            else:
                new_yr, source = book_overrides["59988"]
                method = "verified_book_first_edition"

        # 4. Thomas Campbell (59788): known debuts + inline years in title
        elif gid == "59788":
            matched = None
            for k, v in campbell_map.items():
                if ntitle == k or ntitle.startswith(k):
                    matched = v
                    break
            if matched:
                new_yr, source = matched
                method = "verified_individual_web"

        # 5. William Cullen Bryant (16341): iconic verified periodical debuts
        elif gid == "16341" and ntitle in bryant_map:
            new_yr, source = bryant_map[ntitle]
            method = "verified_individual_web"

        # 6. Multi-book collected volumes mapped via exact raw Gutenberg offset -> original edition
        elif gid in SECTION_TABLES and gid in raw_cache:
            # For Whitman (1322) and Shelley (4800), preserve already-verified individual poem years
            # and only resolve unverified default-year rows (1855 for Whitman, 1810 for Shelley)!
            if pid in verified_ids:
                continue
            if gid == "1322" and old_yr != 1855:
                continue
            if gid == "4800" and old_yr != 1810:
                continue

            raw, rn, rmap = raw_cache[gid]
            start_after, sections = SECTION_TABLES[gid]
            off = locate_poem_offset(raw, rn, rmap, str(row["poem_text"]), title, start_after=start_after)
            if off is not None:
                # Special check for Shelley: extract Hutchinson's inline `Published ... YYYY` if present
                if gid == "4800":
                    sh_pub = parse_shelley_published_year(raw, off)
                    if sh_pub is not None:
                        new_yr, source = sh_pub
                        method = "verified_individual_editorial_note"
                if new_yr is None:
                    sec_yr, sec_lbl, sec_src = resolve_section_year(off, sections)
                    new_yr = sec_yr
                    source = f"{sec_src} [section: {sec_lbl}]"
                    method = "verified_original_section_edition"

        # 7. Book-level verified first-edition override (e.g., Waugh 55921: 1863 -> 1865)
        elif gid in book_overrides and pid not in verified_ids:
            new_yr, source = book_overrides[gid]
            method = "verified_book_first_edition"

        if new_yr is not None and new_yr != old_yr:
            df.iat[idx, df.columns.get_loc("year")] = str(new_yr)
            changes.append({
                "corpus": corpus_label,
                "poem_id": pid,
                "gutenberg_id": gid,
                "author": str(row["author"]),
                "book_title": str(row["title"]),
                "poem_title": title,
                "old_year": old_yr,
                "new_year": new_yr,
                "method": method,
                "source": source,
            })

    # Preserve exact columns & dtypes
    df = df[orig_cols]
    for col, dt in orig_dtypes.items():
        if df[col].dtype != dt:
            df[col] = df[col].astype(dt)
    df.to_parquet(path, index=False)
    return df, changes


def main() -> None:
    verified_ids, dickinson_df = load_dec28_verified_ids()
    rosenberg_map = parse_rosenberg_toc_years()
    thoreau_map = parse_thoreau_notes()
    campbell_map = parse_campbell_known()
    bryant_map = parse_bryant_known()

    df_a, changes_a = process_corpus(
        PARQUET_A, "A", verified_ids, INDIVIDUAL_OVERRIDES_A, BOOK_LEVEL_OVERRIDES_A,
        rosenberg_map, thoreau_map, campbell_map, bryant_map,
    )
    df_b, changes_b = process_corpus(
        PARQUET_B, "B", verified_ids, INDIVIDUAL_OVERRIDES_B, BOOK_LEVEL_OVERRIDES_B,
        rosenberg_map, thoreau_map, campbell_map, bryant_map,
    )

    all_changes = changes_a + changes_b
    log_df = pd.DataFrame(all_changes)
    log_df.to_csv(LOG_OUT, index=False)

    # Export Emily Dickinson separate audit CSV (composition year vs posthumous first-publication year)
    if not dickinson_df.empty:
        a_dick = df_a[df_a["gutenberg_id"].astype(str) == "900002"][["poem_id", "poem_title", "year"]].rename(
            columns={"year": "composition_year_retained"}
        )
        merged_d = a_dick.merge(
            dickinson_df[["poem_id", "documented_collection_year", "documented_collection_source"]],
            on="poem_id",
            how="left",
        ).rename(columns={
            "documented_collection_year": "posthumous_first_publication_year",
            "documented_collection_source": "publication_source",
        })
        merged_d.to_csv(DICKINSON_OUT, index=False)
        print(f"Wrote Dickinson audit CSV ({len(merged_d)} rows, {int(merged_d['posthumous_first_publication_year'].notna().sum())} with documented posthumous publication year) -> {DICKINSON_OUT.relative_to(ROOT)}")

    print(f"\nTotal poem years updated: {len(log_df)} (Corpus A: {len(changes_a)}, Corpus B: {len(changes_b)})")
    print("\nBreakdown by Corpus & Author/Book:")
    summary = log_df.groupby(["corpus", "gutenberg_id", "author", "book_title"]).agg(
        updated=("poem_id", "count"),
        old_span=("old_year", lambda s: f"{s.min()}-{s.max()}" if s.min() != s.max() else str(s.min())),
        new_span=("new_year", lambda s: f"{s.min()}-{s.max()}" if s.min() != s.max() else str(s.min())),
    ).reset_index().sort_values(["corpus", "updated"], ascending=[True, False])
    print(summary.to_string(index=False))

    # Sanity checks: check remaining year bounds & any age < 14 anomalies
    for cname, df in [("Corpus A", df_a), ("Corpus B", df_b)]:
        yrs = df["year"].astype(int)
        early = df[df["birth"].notna() & (yrs < df["birth"] + 14)]
        print(f"\n{cname}: {len(df)} poems, year range {yrs.min()}–{yrs.max()}, age<14 anomalies={len(early)}")


if __name__ == "__main__":
    main()
