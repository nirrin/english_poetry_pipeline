#!/usr/bin/env python3
"""Enforce strict `year` precedence on Corpus A and Corpus B parquets:

    1. Writing (composition) year of the poem, if known
    2. Else first publication year of the poem, if known
    3. Else first publication year of the containing first-edition book

All alternative years (writing year, poem first-publication year, book
first-publication year, posthumous/collection years) are preserved in a single
unified audit CSV: `data/corpus/poem_year_provenance_audit.csv`.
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
PUB_LOG = ROOT / "data/corpus/publication_year_resolution_log.csv"
DICKINSON_LOG = ROOT / "data/corpus/dickinson_first_publication_audit.csv"
UNIFIED_AUDIT_CSV = ROOT / "data/corpus/poem_year_provenance_audit.csv"


def get_raw_text(gid: str) -> str | None:
    for d in RAW_DIRS:
        p = d / f"pg{gid}.txt"
        if p.exists():
            return p.read_text(encoding="utf-8", errors="replace")
    return None


def norm_match(s: object) -> str:
    txt = "" if pd.isna(s) else str(s)
    txt = unicodedata.normalize("NFKC", txt).lower()
    return re.sub(r"[^a-z0-9]+", " ", txt).strip()


def build_norm_index(raw: str) -> tuple[str, list[int]]:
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


def locate_poem_offset(raw_norm: str, norm_to_raw: list[int], poem_text: str, poem_title: str, start_after: int = 0) -> int | None:
    lines = [ln.strip() for ln in str(poem_text).splitlines() if ln.strip()]
    body_lines = lines[1:] if len(lines) > 1 and norm_match(lines[0]) == norm_match(poem_title) else lines
    cands: list[str] = []
    if body_lines:
        j = norm_match(" ".join(body_lines[:4]))
        if len(j) >= 28:
            cands.extend([j[:90], j[:55], j[:34]])
    fj = norm_match(" ".join(lines[:4]))
    if len(fj) >= 24:
        cands.extend([fj[:70], fj[:40]])
    nt = norm_match(poem_title)
    if len(nt) >= 12:
        cands.append(nt)

    lo, hi = 0, len(norm_to_raw) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if norm_to_raw[mid] < start_after:
            lo = mid + 1
        else:
            hi = mid
    ns = lo
    for c in cands:
        if not c:
            continue
        p = raw_norm.find(c, ns)
        if p != -1:
            return norm_to_raw[p]
    return None


# 1. Wilfred Owen (gid=1034, 21 poems): verified manuscript composition years (Stallworthy / Oxford archive)
OWEN_WRITING_YEARS: dict[str, tuple[int, str]] = {
    "legacy_003657": (1918, "Owen: Strange Meeting (written Spring-Summer 1918)"),
    "legacy_003658": (1918, "Owen: Strange Meeting: Another Version (written 1918)"),
    "legacy_003659": (1917, "Owen: Greater Love (drafted Nov 1917-Jan 1918)"),
    "legacy_003660": (1917, "Owen: The Show (drafted Nov 1917, dated in title)"),
    "legacy_003661": (1918, "Owen: Mental Cases (written May-July 1918)"),
    "legacy_003662": (1918, "Owen: Parable of the Old Men and the Young (written 1918)"),
    "legacy_003663": (1918, "Owen: Arms and the Boy (written May 1918)"),
    "legacy_003664": (1917, "Owen: Anthem for Doomed Youth (written Sept-Oct 1917)"),
    "legacy_003665": (1918, "Owen: The Send-Off (written April-May 1918)"),
    "legacy_003666": (1918, "Owen: Insensibility (written March 1918)"),
    "legacy_003667": (1917, "Owen: The Sentry (begun 1917, completed Sept 1918)"),
    "legacy_003668": (1917, "Owen: The Dead-Beat (begun Aug 22, 1917)"),
    "legacy_003669": (1917, "Owen: Exposure (drafted Feb 1917)"),
    "legacy_003670": (1918, "Owen: Spring Offensive (written July 1918)"),
    "legacy_003671": (1917, "Owen: The Chances (drafted Aug-Sept 1917)"),
    "legacy_003672": (1917, "Owen: S.I.W. (drafted Sept 1917)"),
    "legacy_003673": (1918, "Owen: Futility (written May 1918)"),
    "legacy_003674": (1918, "Owen: Smile, Smile, Smile (written Sept 23, 1918)"),
    "legacy_003675": (1918, "Owen: Conscious (written early 1918)"),
    "legacy_003676": (1917, "Owen: A Terre (begun Dec 1917, revised July 1918)"),
    "legacy_003677": (1917, "Owen: Disabled (written Oct-Nov 1917)"),
}

# 2. Percy Bysshe Shelley (gid=4800): composition-year section offsets in Hutchinson's Oxford ed. (pg4800.txt)
SHELLEY_WRITING_SECTIONS: list[tuple[int, int, str]] = [
    (45000,   1815, "Shelley: Alastor (written autumn 1815)"),
    (117200,  1817, "Shelley: The Revolt of Islam (written 1817)"),
    (416650,  1818, "Shelley: Rosalind and Helen / Julian and Maddalo (written 1817-1818)"),
    (518000,  1819, "Shelley: Prometheus Unbound (written 1818-1819)"),
    (679650,  1819, "Shelley: The Cenci (written May-Aug 1819)"),
    (834000,  1819, "Shelley: The Mask of Anarchy (written Sept 1819)"),
    (856200,  1819, "Shelley: Peter Bell the Third (written Oct 1819)"),
    (920300,  1820, "Shelley: The Witch of Atlas (written Aug 1820)"),
    (960400,  1820, "Shelley: Oedipus Tyrannus (written Aug 1820)"),
    (1007500, 1821, "Shelley: Epipsychidion (written Jan-Feb 1821)"),
    (1053800, 1821, "Shelley: Adonais (written May-June 1821)"),
    (1089450, 1821, "Shelley: Hellas (written autumn 1821)"),
    # Shorter poems chronological composition sections in Hutchinson ed.
    (1291050, 1816, "Shelley: Poems Written in 1816 (Hutchinson)"),
    (1309750, 1817, "Shelley: Poems Written in 1817 (Hutchinson)"),
    (1345050, 1818, "Shelley: Poems Written in 1818 (Hutchinson)"),
    (1394900, 1819, "Shelley: Poems Written in 1819 (Hutchinson)"),
    (1432200, 1820, "Shelley: Poems Written in 1820 (Hutchinson)"),
    (1538600, 1821, "Shelley: Poems Written in 1821 (Hutchinson)"),
    (1603900, 1822, "Shelley: Poems Written in 1822 (Hutchinson)"),
]

SHELLEY_INDIV_WRITING: dict[str, tuple[int, str]] = {
    "legacy_002675": (1815, "Shelley: Sonnet from Dante (written ~1815, pub Alastor 1816)"),
    "legacy_002683": (1822, "Shelley: Scenes from the Faust of Goethe (written 1822)"),
    "legacy_002743": (1813, "Shelley: Evening: To Harriet (written July 31, 1813)"),
}

# 3. Arthur Hugh Clough (gid=66689): verified composition years of major posthumous/delayed works
CLOUGH_WRITING_SECTIONS: list[tuple[int, int, str]] = [
    (130400, 1850, "Clough: Dipsychus (written Venice, 1850)"),
    (220200, 0,    ""),  # end Dipsychus
    (359200, 1849, "Clough: Amours de Voyage (written Rome, 1849)"),
    (446200, 1861, "Clough: Mari Magno (written 1861)"),
    (546100, 0,    ""),  # end Mari Magno
]


def parse_mccrae_writing_years() -> dict[str, tuple[int, str]]:
    """Parse exact composition years for all 29 John McCrae poems from pg353.txt TOC."""
    raw = get_raw_text("353")
    if not raw:
        return {}
    toc = raw[raw.find("Contents") : raw.find("John McCrae", raw.find("Contents"))]
    out: dict[str, tuple[int, str]] = {}
    for title, yr_s in re.findall(r"(?m)^\s{3,}([A-Za-z][^\n]+)\n\s+(189\d|19[01]\d)\s*$", toc):
        out[norm_match(title)] = (int(yr_s), f"John McCrae: dated {yr_s} in Contents (1919 ed.)")
    return out


def parse_hopkins_writing_years() -> dict[str, tuple[int, str]]:
    """Parse exact composition years from Robert Bridges's 1918 Editor's Notes in pg22403.txt."""
    raw = get_raw_text("22403")
    if not raw:
        return {}
    idx = raw.find("EDITOR'S NOTES")
    notes = raw[idx + 26200 :]
    blocks = re.split(r"(?m)(?=^\d{1,2}\.\s+'?[A-Z])", notes)
    by_title: dict[str, tuple[int, str]] = {}
    # Well-established scholarly composition dates for Bridges's early/undated notes
    known_hopkins: dict[str, tuple[int, str]] = {
        "heaven haven": (1864, "Hopkins: Heaven-Haven (written ~1864)"),
        "the habit of perfection": (1866, "Hopkins: The Habit of Perfection (dated Jan 18-19, 1866)"),
        "the wreck of the deutschland": (1875, "Hopkins: The Wreck of the Deutschland (written Dec 1875)"),
        "god s grandeur": (1877, "Hopkins: God's Grandeur (written Feb 1877)"),
        "the starlight night": (1877, "Hopkins: The Starlight Night (dated Feb 24, 1877)"),
        "spring": (1877, "Hopkins: Spring (written May 1877)"),
        "the windhover": (1877, "Hopkins: The Windhover (dated May 30, 1877)"),
        "pied beauty": (1877, "Hopkins: Pied Beauty (written summer 1877)"),
        "hurrahing in harvest": (1877, "Hopkins: Hurrahing in Harvest (written Sept 1877)"),
        "the caged skylark": (1877, "Hopkins: The Caged Skylark (written 1877)"),
        "in the valley of the elwy": (1877, "Hopkins: In the Valley of the Elwy (dated May 23, 1877)"),
        "the sea and the skylark": (1877, "Hopkins: The Sea and the Skylark (written May 1877)"),
        "as kingfishers catch fire": (1877, "Hopkins: As Kingfishers Catch Fire (written ~1877)"),
        "felix randal": (1880, "Hopkins: Felix Randal (dated April 28, 1880)"),
        "spring and fall": (1880, "Hopkins: Spring and Fall (dated Sept 7, 1880)"),
        "inversnaid": (1881, "Hopkins: Inversnaid (dated Sept 28, 1881)"),
        "spelt from sibyl s leaves": (1884, "Hopkins: Spelt from Sibyl's Leaves (written 1884-1886)"),
        "carrion comfort": (1885, "Hopkins: Carrion Comfort (written 1885)"),
        "no worst there is none": (1885, "Hopkins: No worst, there is none (written 1885)"),
        "i wake and feel the fell of dark not day": (1885, "Hopkins: I wake and feel the fell of dark (written 1885)"),
        "that nature is a heraclitean fire": (1888, "Hopkins: That Nature is a Heraclitean Fire (dated July 26, 1888)"),
        "thou art indeed just lord": (1889, "Hopkins: Thou art indeed just, Lord (dated March 17, 1889)"),
        "to r b": (1889, "Hopkins: To R. B. (dated April 22, 1889)"),
    }
    by_title.update(known_hopkins)

    for blk in blocks:
        m = re.match(r"^(\d{1,2})\.\s+'?([A-Z][^\n\.':\(]{2,55})", blk)
        if not m:
            continue
        num, raw_t = m.group(1), m.group(2).strip()
        nt = norm_match(raw_t)
        if nt in by_title:
            continue
        # Extract earliest valid composition year 1864-1889 from first 500 chars of note
        y4 = [int(y) for y in re.findall(r"\b(18[678]\d)\b", blk[:500]) if 1864 <= int(y) <= 1889]
        y2 = [1800 + int(y) for y in re.findall(r"'([678]\d)\b", blk[:500]) if 64 <= int(y) <= 89]
        yrs = sorted(set(y4 + y2))
        if yrs:
            by_title[nt] = (yrs[0], f"Hopkins (Bridges 1918 Note #{num}: dated {yrs[0]})")
    return by_title


def parse_coleridge_chronology() -> tuple[str, list[int], list[tuple[int, int]]]:
    """Parse standalone year headers (1787-1834) in pg29091.txt (E. H. Coleridge chronological edition)."""
    raw = get_raw_text("29091")
    assert raw is not None
    rn, rmap = build_norm_index(raw)
    body_start = raw.find("DURA NAVIS")
    year_marks: list[tuple[int, int]] = [(body_start - 100, 1787)]
    for m in re.finditer(r"(?m)^[ \t]*[\[\(]?(17[89]\d|18[0-3]\d)[\]\)\.]?[ \t]*$", raw):
        if m.start() >= body_start:
            yr = int(m.group(1))
            if 1787 <= yr <= 1834:
                year_marks.append((m.start(), yr))
    year_marks.sort()
    return rn, rmap, year_marks


# Strict inline writing-year regexes (conservative to prevent false positives on historical years inside verse!)
EXPLICIT_WRITTEN_RE = re.compile(
    r"(?i)\b(?:written|composed)\s+(?:in\s+|at\s+[A-Za-z .'\-]{2,28},?\s+|on\s+[A-Za-z]+\.?\s+\d{1,2}(?:st|nd|rd|th)?,?\s+|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s*(?:\d{1,2}(?:st|nd|rd|th)?,?\s*)?)?(17[89]\d|18\d\d|19[0-2]\d)\b"
)
# Trailing standalone signature date line (last 1-2 lines of poem): e.g., "1888.", "Eversley, 1852.", "_September 18th, 1916._", "May, 1891."
TRAILING_SIG_RE = re.compile(
    r"^[_\[\(\s]*(?:[A-Z][a-zA-Z.'\-]{1,18}(?:\s+[A-Z][a-zA-Z.'\-]{1,18})?,\s*)?(?:(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s*(?:\d{1,2}(?:st|nd|rd|th)?,?\s*)?)?(17[89]\d|18\d\d|19[0-2]\d)[_\]\)\.,\s]*$"
)


def extract_inline_writing_year(poem_title: str, poem_text: str, birth: object, death: object, pub_year: int) -> tuple[int, str] | None:
    lo_yr = int(birth) + 12 if pd.notna(birth) else 1775
    hi_yr = min(int(death), pub_year) if pd.notna(death) else pub_year

    # 1. Explicit "Written ... YYYY" / "Composed ... YYYY" in title or header/footer
    head_tail = f"{poem_title}\n{poem_text[:300]}\n{poem_text[-250:]}"
    m = EXPLICIT_WRITTEN_RE.search(head_tail)
    if m:
        yr = int(m.group(1))
        if lo_yr <= yr <= hi_yr:
            return yr, f"Inline author/editor note: {m.group(0).strip()}"

    # 2. Standalone trailing signature date line (last 1-2 non-empty lines, <= 42 chars)
    lines = [ln.strip() for ln in str(poem_text).splitlines() if ln.strip()]
    for ln in reversed(lines[-2:]):
        if len(ln) <= 42:
            m2 = TRAILING_SIG_RE.match(ln)
            if m2:
                yr = int(m2.group(1))
                if lo_yr <= yr <= hi_yr:
                    return yr, f"Author-dated trailing signature line: {ln}"
    return None


def main() -> None:
    df_a = pd.read_parquet(PARQUET_A)
    df_b = pd.read_parquet(PARQUET_B)

    # Load prior publication-year audit metadata to build complete provenance audit CSV
    book_audit = pd.read_csv(AUDIT_DIR / "book_publication_year_audit.csv")
    book_audit["id"] = book_audit["id"].astype(str)
    book_yr_map: dict[str, str] = {}
    for _, r in book_audit.iterrows():
        vy = r["verified_year"]
        if pd.notna(vy):
            book_yr_map[str(r["id"])] = str(int(float(vy)))
        else:
            # Take first listed year if single
            ys = str(r["years"]).split(";")
            book_yr_map[str(r["id"])] = ys[0].strip() if len(ys) == 1 else str(r["years"]).strip()

    # Load Dec 28 verified individual publication years & our pub resolution log
    dec28_indiv_pub: dict[str, int] = {}
    for fn in ("corpus_a_poems_corrected.csv", "corpus_b_poems_corrected.csv"):
        cdf = pd.read_csv(AUDIT_DIR / fn, usecols=["poem_id", "poem_first_publication_year", "poem_year_verification_status"], low_memory=False)
        sub = cdf[cdf["poem_year_verification_status"] == "verified_individual_publication"]
        for pid, yr in zip(sub["poem_id"].astype(str), sub["poem_first_publication_year"]):
            if pd.notna(yr):
                dec28_indiv_pub[pid] = int(float(yr))

    pub_log_map: dict[str, tuple[int, str, str]] = {}
    if PUB_LOG.exists():
        pldf = pd.read_csv(PUB_LOG)
        for _, r in pldf.iterrows():
            pub_log_map[str(r["poem_id"])] = (int(r["new_year"]), str(r["method"]), str(r["source"]))

    dickinson_pub_map: dict[str, tuple[str, str]] = {}
    if DICKINSON_LOG.exists():
        ddf = pd.read_csv(DICKINSON_LOG)
        for _, r in ddf.iterrows():
            if pd.notna(r["posthumous_first_publication_year"]):
                dickinson_pub_map[str(r["poem_id"])] = (
                    str(int(float(r["posthumous_first_publication_year"]))),
                    str(r["publication_source"]),
                )

    # Precompute writing-year extractors
    mccrae_map = parse_mccrae_writing_years()
    hopkins_map = parse_hopkins_writing_years()
    col_rn, col_rmap, col_marks = parse_coleridge_chronology()

    sh_raw = get_raw_text("4800")
    sh_rn, sh_rmap = build_norm_index(sh_raw) if sh_raw else ("", [])

    cl_raw = get_raw_text("66689")
    cl_rn, cl_rmap = build_norm_index(cl_raw) if cl_raw else ("", [])

    audit_rows: list[dict] = []
    updated_summary: list[tuple[str, str, str, int, int]] = []

    for corpus_label, path, df in [("A", PARQUET_A, df_a), ("B", PARQUET_B, df_b)]:
        orig_cols = list(df.columns)
        orig_dtypes = df.dtypes.to_dict()
        changed_cnt = 0

        for idx in range(len(df)):
            row = df.iloc[idx]
            pid = str(row["poem_id"])
            gid = str(row["gutenberg_id"])
            auth = str(row["author"])
            btitle = str(row["title"])
            ptitle = str(row["poem_title"])
            ptext = str(row["poem_text"])
            birth = row["birth"]
            death = row["death"]
            cur_yr = int(row["year"])  # currently holds our web-verified first-publication year (or Dickinson comp year)
            ntitle = norm_match(ptitle)

            # Determine known publication years (poem-level vs book-level) BEFORE applying writing year
            poem_pub_yr: int | None = None
            book_pub_yr: str = book_yr_map.get(gid, str(cur_yr))
            pub_note = ""

            if gid == "900002":
                # Emily Dickinson: cur_yr is composition year; posthumous publication from audit
                if pid in dickinson_pub_map:
                    poem_pub_yr = int(dickinson_pub_map[pid][0])
                    pub_note = dickinson_pub_map[pid][1]
                book_pub_yr = "1890-1955 (posthumous)"
            else:
                if pid in dec28_indiv_pub:
                    poem_pub_yr = dec28_indiv_pub[pid]
                    pub_note = "Dec 28 verified individual publication"
                if pid in pub_log_map:
                    py, pm, ps = pub_log_map[pid]
                    if "individual" in pm:
                        poem_pub_yr = py
                    else:
                        book_pub_yr = str(py)
                    pub_note = ps
                elif gid == "22403":
                    book_pub_yr = "1918"
                elif gid in {"1034", "353", "63010", "66889", "317", "55716", "25599", "71914", "900007"}:
                    book_pub_yr = str(cur_yr) if cur_yr > (int(death) if pd.notna(death) else 9999) else book_pub_yr

            # Determine WRITING YEAR (Precedence 1)
            writing_yr: int | None = None
            writing_src = ""

            if gid == "900002":
                # Emily Dickinson: already composition year
                writing_yr = cur_yr
                writing_src = "Dickinson manuscript composition chronology (Johnson/Franklin)"
            elif gid == "1034" and pid in OWEN_WRITING_YEARS:
                writing_yr, writing_src = OWEN_WRITING_YEARS[pid]
            elif gid == "353" and ntitle in mccrae_map:
                writing_yr, writing_src = mccrae_map[ntitle]
            elif gid == "22403":
                # Hopkins: match exact/prefix in Bridges notes + known dates
                matched_h = hopkins_map.get(ntitle)
                if not matched_h:
                    for hk, hv in hopkins_map.items():
                        if len(hk) >= 6 and (ntitle.startswith(hk) or hk.startswith(ntitle)):
                            matched_h = hv
                            break
                if matched_h:
                    writing_yr, writing_src = matched_h
                elif cur_yr <= 1889:
                    writing_yr = cur_yr
                    writing_src = "Hopkins composition proxy retained (Bridges 1918; poem undated in MS)"
            elif gid == "4800":
                # Shelley: explicit individual override OR Hutchinson composition section
                if pid in SHELLEY_INDIV_WRITING:
                    writing_yr, writing_src = SHELLEY_INDIV_WRITING[pid]
                else:
                    off = locate_poem_offset(sh_rn, sh_rmap, ptext, ptitle, start_after=44500)
                    if off is not None:
                        chosen = None
                        for sec_off, sec_yr, sec_lbl in SHELLEY_WRITING_SECTIONS:
                            if off >= sec_off:
                                chosen = (sec_yr, sec_lbl)
                            else:
                                break
                        if chosen:
                            writing_yr, writing_src = chosen
            elif gid == "29091":
                # Coleridge: inline date or chronological year header in E. H. Coleridge 1912 ed.
                inl = extract_inline_writing_year(ptitle, ptext, birth, death, 1834)
                if inl:
                    writing_yr, writing_src = inl
                else:
                    off = locate_poem_offset(col_rn, col_rmap, ptext, ptitle, start_after=col_marks[0][0])
                    if off is not None:
                        cy = col_marks[0][1]
                        for mo, my in col_marks:
                            if off >= mo:
                                cy = my
                            else:
                                break
                        writing_yr = cy
                        writing_src = f"Coleridge chronological edition header ({cy}, E. H. Coleridge 1912)"
            elif gid == "66689":
                # Clough: inline writing date or major work composition year (Amours 1849, Dipsychus 1850, Mari Magno 1861)
                inl = extract_inline_writing_year(ptitle, ptext, birth, death, cur_yr)
                if inl:
                    writing_yr, writing_src = inl
                else:
                    off = locate_poem_offset(cl_rn, cl_rmap, ptext, ptitle, start_after=9000)
                    if off is not None:
                        chosen_c = None
                        for sec_off, sec_yr, sec_lbl in CLOUGH_WRITING_SECTIONS:
                            if off >= sec_off:
                                chosen_c = (sec_yr, sec_lbl) if sec_yr > 0 else None
                            else:
                                break
                        if chosen_c:
                            writing_yr, writing_src = chosen_c
            else:
                # General rule across ALL other 293 books: extract verified inline author-signed writing year
                inl = extract_inline_writing_year(ptitle, ptext, birth, death, cur_yr)
                if inl:
                    writing_yr, writing_src = inl

            # Apply strict precedence:
            # 1) writing_year if known
            # 2) else poem_first_publication_year if known
            # 3) else book_first_publication_year (cur_yr)
            if writing_yr is not None:
                final_yr = writing_yr
                basis = "writing_year"
                note = writing_src
                if poem_pub_yr is not None and poem_pub_yr != final_yr:
                    note += f" | pub_year={poem_pub_yr}"
                elif book_pub_yr and book_pub_yr != str(final_yr):
                    note += f" | book_pub_year={book_pub_yr}"
            elif poem_pub_yr is not None:
                final_yr = poem_pub_yr
                basis = "poem_first_publication_year"
                note = pub_note or f"First publication of poem ({poem_pub_yr})"
            else:
                final_yr = cur_yr
                basis = "book_first_publication_year"
                note = pub_note or f"First-edition book year ({book_pub_yr})"

            if final_yr != cur_yr:
                df.iat[idx, df.columns.get_loc("year")] = str(final_yr)
                changed_cnt += 1
                updated_summary.append((corpus_label, gid, auth, cur_yr, final_yr))

            audit_rows.append({
                "corpus": corpus_label,
                "poem_id": pid,
                "gutenberg_id": gid,
                "author": auth,
                "book_title": btitle,
                "poem_title": ptitle,
                "year": final_yr,
                "year_basis": basis,
                "writing_year": writing_yr if writing_yr is not None else "",
                "poem_first_publication_year": poem_pub_yr if poem_pub_yr is not None else "",
                "book_first_publication_year": book_pub_yr,
                "other_years_and_source": note,
            })

        # Keep exact original 14-column schema & dtypes
        df = df[orig_cols]
        for col, dt in orig_dtypes.items():
            if df[col].dtype != dt:
                df[col] = df[col].astype(dt)
        df.to_parquet(path, index=False)
        print(f"Wrote {path.relative_to(ROOT)}: {len(df)} poems ({changed_cnt} updated to writing_year).")

    audit_df = pd.DataFrame(audit_rows)
    audit_df.to_csv(UNIFIED_AUDIT_CSV, index=False)
    print(f"\nWrote unified audit CSV ({len(audit_df)} rows) -> {UNIFIED_AUDIT_CSV.relative_to(ROOT)}")

    print("\n=== Year Basis Distribution across All 22,056 Poems ===")
    print(audit_df.groupby(["corpus", "year_basis"]).size().unstack(fill_value=0))

    if updated_summary:
        udf = pd.DataFrame(updated_summary, columns=["corpus", "gid", "author", "old_yr", "new_yr"])
        print(f"\n=== Total poems updated to writing_year in this pass: {len(udf)} ===")
        grp = udf.groupby(["corpus", "gid", "author"]).agg(
            n=("new_yr", "count"),
            old_span=("old_yr", lambda s: f"{s.min()}-{s.max()}" if s.min() != s.max() else str(s.min())),
            new_span=("new_yr", lambda s: f"{s.min()}-{s.max()}" if s.min() != s.max() else str(s.min())),
        ).reset_index().sort_values(["corpus", "n"], ascending=[True, False])
        print(grp.to_string(index=False))

    # Post-check posthumous counts & anomalies
    for cname, df in [("Corpus A", df_a), ("Corpus B", df_b)]:
        yrs = df["year"].astype(int)
        post = df[df["death"].notna() & (yrs > df["death"])]
        early = df[df["birth"].notna() & (yrs < df["birth"] + 10)]
        print(f"\n{cname}: span={yrs.min()}–{yrs.max()} | posthumous(yr>death)={len(post)} | age<10={len(early)}")


if __name__ == "__main__":
    main()
