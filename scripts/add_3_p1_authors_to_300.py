#!/usr/bin/env python3
"""Add 3 verified non-canonical Period 1 (1798–1839) authors to Corpus B so the
combined Corpus A + B reaches an exact 300 unique authors:
  1. Philip Freneau (pg39909, Norton=2, Part V 1809 & Part VI 1815 only — no pre-1798)
  2. William Lisle Bowles (pg32145, Norton=0, Vol. 2: 1801–1837 sections)
  3. Charlotte Elliott (pg76566, Norton=0, Morning and Evening Hymns for a Week, 1839)
"""
from __future__ import annotations

import csv
import importlib
import re
import shutil
import subprocess
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
parse_book_lines = importlib.import_module("scripts.02c_parse_and_segment").parse_book_lines

SCRATCH = Path("/var/home/nir/.gemini/antigravity-cli/brain/259c35df-51cc-407a-a2ff-01e7ad89f8d0/scratch")
SCRATCH_RAW = SCRATCH / "pg_candidates_raw"
STAGE_DIR = SCRATCH / "stage_3_authors"
STAGE_RAW = STAGE_DIR / "raw"
STAGE_PREP = STAGE_DIR / "prepared"

PARQUET_A = ROOT / "data/corpus/all_poems.parquet"
PARQUET_B = ROOT / "data/corpus_b_separate/corpus_b_poems.parquet"
MAIN_MANIFEST = ROOT / "data/corpus_b_separate/manifest.csv"
EXP_MANIFEST = ROOT / "data/corpus_b_separate/manifest_expansion_100.csv"
CORPUS_B_RAW = ROOT / "data/corpus_b_separate/raw"
CORPUS_B_PREP = ROOT / "data/corpus_b_separate/prepared"

# Clean markup helpers
ILLUS_FULL_RE = re.compile(r"[ \t]*\[Illustration[^\]]*\][ \t]*", re.I | re.S)
ILLUS_OPEN_RE = re.compile(r"^[ \t]*\[Illustration:?[^\]]*$", re.I | re.M)
FOOTNOTE_RE = re.compile(r"[ \t]*\[Footnote[^\]]*\][ \t]*", re.I | re.S)
FOOTNOTE_OPEN_RE = re.compile(r"^[ \t]*\[Footnote[^\]]*$", re.I | re.M)
END_OF_RE = re.compile(r"^[ \t]*\[End of [^\]]*\][ \t]*$", re.I | re.M)
GOTHIC_RE = re.compile(r"^[ \t]*\[Gothic:[^\]]*\][ \t]*$", re.I | re.M)
PAGE_BRACE_RE = re.compile(r"[ \t]*\{\d+\}[ \t]*")
FN_NUM_RE = re.compile(r"\[\d+\]")
MULTI_BLANK_RE = re.compile(r"\n{3,}")


def clean_text(t: str) -> str:
    t = ILLUS_FULL_RE.sub("", t)
    t = ILLUS_OPEN_RE.sub("", t)
    t = FOOTNOTE_RE.sub("", t)
    t = FOOTNOTE_OPEN_RE.sub("", t)
    t = END_OF_RE.sub("", t)
    t = GOTHIC_RE.sub("", t)
    t = PAGE_BRACE_RE.sub(" ", t)
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = MULTI_BLANK_RE.sub("\n\n", t)
    return t.strip()


def is_prose(title: str, text: str) -> bool:
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    body = lines[1:] if len(lines) > 1 and lines[0].lower().strip(" .,:;") == title.lower().strip(" .,:;") else lines
    nl = len(body)
    if nl < 3 or len(text.split()) < 12:
        return True
    alpha = [l for l in body if re.search(r"[A-Za-z]", l)]
    cap = sum(1 for l in alpha if re.match(r'^["\'‘“(\[_]*[A-Z]', l)) / max(1, len(alpha))
    wrap = sum(
        1 for i in range(len(body) - 1)
        if len(body[i]) >= 52 and re.search(r"[a-z,\-\.;:]$", body[i]) and re.match(r"^[a-z]", body[i + 1])
    ) / max(1, len(body) - 1)
    mean_len = float(np.mean([len(l) for l in body]))
    if nl >= 4 and wrap >= 0.32 and cap < 0.52:
        return True
    if nl >= 5 and cap < 0.32 and mean_len >= 48:
        return True
    if re.match(r"^(?:preface|introduction|memoir|notes?|appendix|index|contents|illustrations from speed|transcriber|critical dissertation|part [ivx]+)\b", title.strip(), re.I) and (wrap >= 0.12 or cap < 0.70 or nl <= 6):
        return True
    return False


def main() -> None:
    STAGE_RAW.mkdir(parents=True, exist_ok=True)
    STAGE_PREP.mkdir(parents=True, exist_ok=True)

    for gid in (39909, 32145, 76566):
        src = SCRATCH_RAW / f"pg{gid}.txt"
        assert src.exists(), f"Missing {src}"
        shutil.copy2(src, STAGE_RAW / f"pg{gid}.txt")
        shutil.copy2(src, CORPUS_B_RAW / f"pg{gid}.txt")

    subprocess.run(
        [sys.executable, str(ROOT / "scripts/02_prepare.py"), "--raw", str(STAGE_RAW), "--out", str(STAGE_PREP)],
        cwd=ROOT, check=True, capture_output=True, text=True,
    )
    for sub in ("bodies", "numbered"):
        for fp in (STAGE_PREP / sub).glob("pg*.txt"):
            shutil.copy2(fp, CORPUS_B_PREP / sub / fp.name)

    new_rows: list[dict] = []

    # ------------------------------------------------------------------
    # 1. Philip Freneau (pg39909) — ONLY Part V (1798-1809 -> 1809) & Part VI (1810-1815 -> 1815)
    # ------------------------------------------------------------------
    lines_f = (STAGE_PREP / "bodies/pg39909.txt").read_text(encoding="utf-8").splitlines()
    # Find prepared body line numbers for PART V, PART VI, APPENDIX
    p5_line = p6_line = app_line = None
    for i, l in enumerate(lines_f, 1):
        ls = l.strip()
        if i > 500 and ls == "PART V" and p5_line is None:
            p5_line = i
        elif i > 500 and ls == "PART VI" and p6_line is None:
            p6_line = i
        elif i > 500 and ls == "APPENDIX" and app_line is None:
            app_line = i
    assert p5_line and p6_line and app_line and p5_line < p6_line < app_line, (p5_line, p6_line, app_line)

    segs_f = parse_book_lines(lines_f, {"pg_id": "39909", "title": "The Poems of Philip Freneau, Volume III", "source_type": "poetry_collection"})
    f_kept = 0
    for s, e, ptitle in segs_f:
        if s < p5_line or s >= app_line:
            continue
        txt = clean_text("\n".join(lines_f[s - 1 : e]))
        if is_prose(ptitle, txt):
            continue
        yr = 1809 if s < p6_line else 1815
        new_rows.append({
            "poem_id": f"proposal_pg39909_{s:06d}_{e:06d}",
            "gutenberg_id": "39909",
            "title": "The Poems of Philip Freneau, Volume III",
            "author": "Philip Freneau",
            "country": "United States",
            "poem_title": ptitle.strip(),
            "poem_text": txt,
            "year": str(yr),
            "birth": 1752,
            "death": 1832,
            "nationality": "United States",
            "sex": "male",
            "norton_5th_poems": 2,
            "book_count": 1,
        })
        f_kept += 1

    # ------------------------------------------------------------------
    # 2. William Lisle Bowles (pg32145, Vol. 2) — verified 1801-1837 sections
    # ------------------------------------------------------------------
    lines_b = (STAGE_PREP / "bodies/pg32145.txt").read_text(encoding="utf-8").splitlines()
    # Locate major section starts in prepared body (after TOC, line > 250)
    def find_heading(pattern, after=250):
        rx = re.compile(pattern, re.I)
        for i, l in enumerate(lines_b, 1):
            if i >= after and rx.search(l.strip()):
                return i
        return None

    h_banwell = find_heading(r"^BANWELL HILL;$", 700)
    h_saxon = find_heading(r"^GRAVE OF THE LAST SAXON;$", h_banwell + 50)
    h_patmos = find_heading(r"^ST JOHN IN PATMOS\.$", h_saxon + 50)
    h_switz = find_heading(r"^SORROWS OF SWITZERLAND\.$", h_patmos + 50)
    h_villager = find_heading(r"^VILLAGER'S VERSE-BOOK\.$", h_switz + 50)
    h_cid = find_heading(r"^SONG OF THE CID\.", h_villager + 50)
    h_ined = find_heading(r"^INEDITED, UNPUBLISHED, ETC\.$", h_cid + 50)
    assert all([h_banwell, h_saxon, h_patmos, h_switz, h_villager, h_cid]), (h_banwell, h_saxon, h_patmos, h_switz, h_villager, h_cid)

    segs_b = parse_book_lines(lines_b, {"pg_id": "32145", "title": "The Poetical Works of William Lisle Bowles, Vol. 2", "source_type": "poetry_collection"})

    # Consolidate the 4 multi-part long poems (Banwell Hill 1828, Grave of Last Saxon 1822, St John in Patmos 1832, Sorrows of Switzerland 1801)
    # and keep individual lyrics from The Villager's Verse-Book (1826), Song of the Cid (1828), and Inedited/Scenes & Shadows (1837)
    long_specs = [
        (h_banwell, h_saxon, "Banwell Hill: A Lay of the Severn Sea", 1828),
        (h_saxon, h_patmos, "The Grave of the Last Saxon", 1822),
        (h_patmos, h_switz, "St. John in Patmos", 1832),
        (h_switz, h_villager, "The Sorrows of Switzerland", 1801),
    ]
    b_kept = 0
    for lo, hi, ltitle, lyr in long_specs:
        parts = []
        s_min, e_max = None, None
        for s, e, ptitle in segs_b:
            if lo <= s < hi:
                txt = clean_text("\n".join(lines_b[s - 1 : e]))
                if not is_prose(ptitle, txt):
                    parts.append(txt)
                    s_min = s if s_min is None else min(s_min, s)
                    e_max = e if e_max is None else max(e_max, e)
        if parts:
            new_rows.append({
                "poem_id": f"proposal_pg32145_{s_min:06d}_{e_max:06d}_consolidated",
                "gutenberg_id": "32145",
                "title": "The Poetical Works of William Lisle Bowles, Vol. 2",
                "author": "William Lisle Bowles",
                "country": "England",
                "poem_title": ltitle,
                "poem_text": "\n\n".join(parts).strip(),
                "year": str(lyr),
                "birth": 1762,
                "death": 1850,
                "nationality": "England",
                "sex": "male",
                "norton_5th_poems": 0,
                "book_count": 1,
            })
            b_kept += 1

    # Individual poems from Villager's Verse-Book (1826), Song of the Cid (1828), Inedited (1837)
    # Exclude dramatic sketch "The Sanctuary" if speaker-split
    for s, e, ptitle in segs_b:
        if s < h_villager:
            continue
        # Skip speaker-split dramatic sketch "The Sanctuary" (if present between h_ined and Childe Harold)
        if h_ined and s >= h_ined and re.fullmatch(r"(?:[A-Z][a-z]+|First|Second|Third|Spirit|Priest|Chorus|Voice|Monk|Knight|Soldier|Abbot|Herald|King|Queen|Lady|Maid)", ptitle.strip()):
            continue
        txt = clean_text("\n".join(lines_b[s - 1 : e]))
        if is_prose(ptitle, txt):
            continue
        if s < h_cid:
            yr = 1826
        elif h_ined is None or s < h_ined:
            yr = 1828
        else:
            yr = 1837
        new_rows.append({
            "poem_id": f"proposal_pg32145_{s:06d}_{e:06d}",
            "gutenberg_id": "32145",
            "title": "The Poetical Works of William Lisle Bowles, Vol. 2",
            "author": "William Lisle Bowles",
            "country": "England",
            "poem_title": ptitle.strip(),
            "poem_text": txt,
            "year": str(yr),
            "birth": 1762,
            "death": 1850,
            "nationality": "England",
            "sex": "male",
            "norton_5th_poems": 0,
            "book_count": 1,
        })
        b_kept += 1

    # ------------------------------------------------------------------
    # 3. Charlotte Elliott (pg76566) — Morning and Evening Hymns for a Week (1839)
    # ------------------------------------------------------------------
    lines_e = (STAGE_PREP / "bodies/pg76566.txt").read_text(encoding="utf-8").splitlines()
    segs_e = parse_book_lines(lines_e, {"pg_id": "76566", "title": "Morning and Evening Hymns for a Week", "source_type": "poetry_collection"})
    e_kept = 0
    for s, e, ptitle in segs_e:
        txt = clean_text("\n".join(lines_e[s - 1 : e]))
        if is_prose(ptitle, txt):
            continue
        new_rows.append({
            "poem_id": f"proposal_pg76566_{s:06d}_{e:06d}",
            "gutenberg_id": "76566",
            "title": "Morning and Evening Hymns for a Week",
            "author": "Charlotte Elliott",
            "country": "England",
            "poem_title": ptitle.strip(),
            "poem_text": txt,
            "year": "1839",
            "birth": 1789,
            "death": 1871,
            "nationality": "England",
            "sex": "female",
            "norton_5th_poems": 0,
            "book_count": 1,
        })
        e_kept += 1

    print(f"Parsed & cleaned 3 new Period 1 authors: Freneau={f_kept}, Bowles={b_kept}, Elliott={e_kept} (total +{len(new_rows)})")

    df_new = pd.DataFrame(new_rows)
    df_new["birth"] = df_new["birth"].astype("Int64")
    df_new["death"] = df_new["death"].astype("Int64")
    df_new["norton_5th_poems"] = df_new["norton_5th_poems"].astype("int64")
    df_new["book_count"] = df_new["book_count"].astype("int64")

    assert df_new["year"].astype(int).between(1798, 1839).all()
    assert df_new["poem_id"].is_unique
    assert (df_new["poem_text"].str.strip() == "").sum() == 0

    df_a = pd.read_parquet(PARQUET_A)
    df_b = pd.read_parquet(PARQUET_B)
    orig_cols_b, orig_dtypes_b = list(df_b.columns), df_b.dtypes.to_dict()
    assert set(df_new["poem_id"]).isdisjoint(set(df_b["poem_id"]))

    df_merged = pd.concat([df_b, df_new], ignore_index=True)
    bc_map = df_merged.groupby("author")["gutenberg_id"].nunique().to_dict()
    df_merged["book_count"] = df_merged["author"].map(bc_map).astype("int64")
    assert list(df_merged.columns) == orig_cols_b
    for col, dt in orig_dtypes_b.items():
        if df_merged[col].dtype != dt:
            df_merged[col] = df_merged[col].astype(dt)
    assert df_merged.dtypes.to_dict() == orig_dtypes_b

    # Verify exact 300 unique authors combined!
    comb_authors = pd.concat([df_a[["author"]], df_merged[["author"]]])["author"].nunique()
    assert comb_authors == 300, f"Expected 300 combined unique authors, got {comb_authors}"

    df_merged.to_parquet(PARQUET_B, index=False)

    # Update manifest_expansion_100.csv and manifest.csv
    add_meta = [
        ("39909", "The Poems of Philip Freneau, Volume III", "Philip Freneau", "United States", "1809", "B243", "male", "1752", "1832", "2", "1798–1839",
         "Philip Freneau: Part V (1798–1809, Poems 1809) & Part VI (1810–1815, Collection of Poems on American Affairs 1815) in Pattee Vol. III (pg39909.txt)"),
        ("32145", "The Poetical Works of William Lisle Bowles, Vol. 2", "William Lisle Bowles", "England", "1826", "B244", "male", "1762", "1850", "0", "1798–1839",
         "William Lisle Bowles: Vol. 2 original section editions — Sorrows of Switzerland (1801), Grave of Last Saxon (1822), Villager's Verse-Book (1826), Banwell Hill / Song of Cid (1828), St. John in Patmos (1832), Scenes & Shadows (1837) (pg32145.txt)"),
        ("76566", "Morning and Evening Hymns for a Week", "Charlotte Elliott", "England", "1839", "B245", "female", "1789", "1871", "0", "1798–1839",
         "Charlotte Elliott: Morning and Evening Hymns for a Week (privately printed 1839; verified first ed., pg76566.txt)"),
    ]
    # Append to EXP_MANIFEST
    with EXP_MANIFEST.open(encoding="utf-8-sig", newline="") as f:
        erows = list(csv.DictReader(f))
        efields = list(erows[0].keys())
    egids = {r["pg_id"] for r in erows}
    for pg_id, title, author, country, yr, cid, sex, birth, death, norton, per, src in add_meta:
        if pg_id not in egids:
            erows.append({
                "pg_id": pg_id, "title": title, "author": author, "country": country,
                "first_year_listed": yr, "source_type": "poetry_collection",
                "gutenberg_url": f"https://www.gutenberg.org/ebooks/{pg_id}",
                "candidate_id": cid, "sex": sex, "birth": birth, "death": death,
                "norton_5th_poems": norton, "period": per, "verification_source": src,
            })
    with EXP_MANIFEST.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=efields); w.writeheader(); w.writerows(erows)

    # Append to MAIN_MANIFEST
    with MAIN_MANIFEST.open(encoding="utf-8-sig", newline="") as f:
        mrows = list(csv.DictReader(f))
        mfields = list(mrows[0].keys())
    mgids = {r["pg_id"] for r in mrows}
    for pg_id, title, author, country, yr, cid, *_ in add_meta:
        if pg_id not in mgids:
            mrows.append({
                "pg_id": pg_id, "title": title, "author": author, "country": country,
                "first_year_listed": yr, "source_type": "poetry_collection",
                "gutenberg_url": f"https://www.gutenberg.org/ebooks/{pg_id}",
                "candidate_id": cid,
            })
    with MAIN_MANIFEST.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=mfields); w.writeheader(); w.writerows(mrows)

    print(f"SUCCESS! Merged Corpus B = {len(df_merged):,} rows ({df_merged['author'].nunique()} authors) | Combined = {len(df_a)+len(df_merged):,} poems, {comb_authors} unique authors!")


if __name__ == "__main__":
    main()
