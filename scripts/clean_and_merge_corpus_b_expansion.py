#!/usr/bin/env python3
"""Clean, QA, consolidate, and merge the 108 verified non-canonical 1798–1869
Corpus B expansion books into data/corpus_b_separate/corpus_b_poems.parquet
and data/corpus_b_separate/manifest.csv.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SCRATCH = Path("/var/home/nir/.gemini/antigravity-cli/brain/259c35df-51cc-407a-a2ff-01e7ad89f8d0/scratch")
STAGE_PARQUET = SCRATCH / "corpus_b_expansion_stage/expansion_raw_parsed.parquet"
EXP_MANIFEST = ROOT / "data/corpus_b_separate/manifest_expansion_100.csv"
MAIN_MANIFEST = ROOT / "data/corpus_b_separate/manifest.csv"
PARQUET_A = ROOT / "data/corpus/all_poems.parquet"
PARQUET_B = ROOT / "data/corpus_b_separate/corpus_b_poems.parquet"
BODIES_B = ROOT / "data/corpus_b_separate/prepared/bodies"
QUAR_DIR = ROOT / "data/corpus/quarantine"
QUAR_DIR.mkdir(parents=True, exist_ok=True)
QA_LOG_CSV = QUAR_DIR / "corpus_b_expansion_108_qa_log_2026-12-30.csv"

# PG markup strippers
ILLUS_FULL_RE = re.compile(r"[ \t]*\[Illustration[^\]]*\][ \t]*", re.I | re.S)
ILLUS_OPEN_RE = re.compile(r"^[ \t]*\[Illustration:?[^\]]*$", re.I | re.M)
FOOTNOTE_RE = re.compile(r"[ \t]*\[Footnote[^\]]*\][ \t]*", re.I | re.S)
FOOTNOTE_OPEN_RE = re.compile(r"^[ \t]*\[Footnote[^\]]*$", re.I | re.M)
END_OF_RE = re.compile(r"^[ \t]*\[End of [^\]]*\][ \t]*$", re.I | re.M)
GOTHIC_RE = re.compile(r"^[ \t]*\[Gothic:[^\]]*\][ \t]*$", re.I | re.M)
NOTE_DASH_RE = re.compile(r"(?:\n[ \t]*--[ \t]*\n)?[ \t]*\*?[ \t]*\[Note\.--[^\]]*\][ \t]*(?:\n[ \t]*--[ \t]*)?", re.I | re.S)
SIDENOTE_RE = re.compile(r"[ \t]*\[Sidenote:[^\]]*\][ \t]*", re.I | re.S)
PAGE_BRACE_RE = re.compile(r"[ \t]*\{\d+\}[ \t]*")
MULTI_BLANK_RE = re.compile(r"\n{3,}")

TRAILING_COLOPHON_RE = re.compile(
    r"\n+(?:ERRATA\b.*|PRINTED BY\b.*|Printed by\b.*|THE FIRST EDITION OF THIS BOOK\b.*|LONDON:\s*PRINTED BY\b.*|EDINBURGH:\s*PRINTED BY\b.*)\Z",
    re.S,
)

PARATEXT_TITLE_RE = re.compile(
    r"^(?:preface|introduction|memoir|notes?|appendix|glossary|index|contents|"
    r"table of contents|errata|erratum|advertisement|dedication|biographical|"
    r"list of illustrations|catalogue|catalog|argument|preliminary|editorial|"
    r"transcriber|publisher|miscellanies|translations\.?)\b",
    re.I,
)


def clean_text(text: str) -> str:
    t = str(text)
    t = ILLUS_FULL_RE.sub("", t)
    t = ILLUS_OPEN_RE.sub("", t)
    t = FOOTNOTE_RE.sub("", t)
    t = FOOTNOTE_OPEN_RE.sub("", t)
    t = END_OF_RE.sub("", t)
    t = GOTHIC_RE.sub("", t)
    t = NOTE_DASH_RE.sub("", t)
    t = SIDENOTE_RE.sub("", t)
    t = PAGE_BRACE_RE.sub(" ", t)
    t = TRAILING_COLOPHON_RE.sub("", t)
    t = re.sub(r"[ \t]+\n", "\n", t)
    t = MULTI_BLANK_RE.sub("\n\n", t)
    return t.strip()


def is_prose_or_paratext(title: str, text: str) -> tuple[bool, str]:
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    body = lines[1:] if len(lines) > 1 and lines[0].lower().strip(" .,:;") == title.lower().strip(" .,:;") else lines
    nl = len(body)
    nw = len(text.split())
    if nl < 3 or nw < 12:
        return True, f"short_stub(L={nl},W={nw})"

    alpha = [l for l in body if re.search(r"[A-Za-z]", l)]
    cap = sum(1 for l in alpha if re.match(r'^["\'‘“(\[_]*[A-Z]', l)) / max(1, len(alpha))
    wrap = sum(
        1 for i in range(len(body) - 1)
        if len(body[i]) >= 52 and re.search(r"[a-z,\-\.;:]$", body[i]) and re.match(r"^[a-z]", body[i + 1])
    ) / max(1, len(body) - 1)
    mean_len = float(np.mean([len(l) for l in body]))

    if nl >= 4 and wrap >= 0.32 and cap < 0.52:
        return True, f"prose_wrap(wrap={wrap:.2f},cap={cap:.2f},mlen={mean_len:.0f})"
    if nl >= 5 and cap < 0.32 and mean_len >= 48:
        return True, f"prose_lowcap(cap={cap:.2f},mlen={mean_len:.0f})"
    if PARATEXT_TITLE_RE.search(title.strip()) and (wrap >= 0.12 or cap < 0.70 or nl <= 6):
        return True, f"paratext_title({title[:30]})"
    if re.search(r"(\.{3,}\s*\d+|\s{4,}\d{1,4}\s*$)", "\n".join(body[:10])) and sum(1 for l in body if re.search(r"\d+\s*$", l)) / nl >= 0.35:
        return True, "toc_or_index_pagenums"
    if re.search(r"\b(printed by|published by|entered according to act of congress|table of contents|index of first lines|crown 8vo|12mo\.|8vo\.)\b", text, re.I) and cap < 0.65:
        return True, "front_or_back_matter_meta"
    return False, ""


def extract_start(pid: str) -> int:
    m = re.search(r"_(\d{6})_(\d{6})", pid)
    return int(m.group(1)) if m else 0


def extract_end(pid: str) -> int:
    m = re.search(r"_(\d{6})_(\d{6})", pid)
    return int(m.group(2)) if m else 0


def norm_key(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(s).lower()).strip()


def consolidate_rows(rows_df: pd.DataFrame, gid: str, new_title: str) -> dict:
    # Keep only non-prose rows when consolidating (so prose notes inside epic books are excluded!)
    kept_parts = []
    for _, r in rows_df.iterrows():
        ct = clean_text(r["poem_text"])
        bad, _ = is_prose_or_paratext(str(r["poem_title"]), ct)
        if not bad:
            kept_parts.append(ct)
    if not kept_parts:
        kept_parts = [clean_text(r["poem_text"]) for _, r in rows_df.iterrows()]
    s_min = min(extract_start(p) for p in rows_df["poem_id"])
    e_max = max(extract_end(p) for p in rows_df["poem_id"])
    base = rows_df.iloc[0].to_dict()
    base["poem_id"] = f"proposal_pg{gid}_{s_min:06d}_{e_max:06d}_consolidated"
    base["poem_title"] = new_title
    base["poem_text"] = "\n\n".join(kept_parts).strip()
    return base


def main() -> None:
    df_stage = pd.read_parquet(STAGE_PARQUET)
    exp_meta = pd.read_csv(EXP_MANIFEST).set_index(pd.read_csv(EXP_MANIFEST)["pg_id"].astype(str))
    df_a = pd.read_parquet(PARQUET_A)
    df_b = pd.read_parquet(PARQUET_B)

    orig_cols_b = list(df_b.columns)
    orig_dtypes_b = df_b.dtypes.to_dict()
    existing_keys = (
        set(zip(df_a["author"].map(norm_key), df_a["poem_title"].map(norm_key)))
        | set(zip(df_b["author"].map(norm_key), df_b["poem_title"].map(norm_key)))
    )

    log_rows: list[dict] = []
    cleaned_records: list[dict] = []

    # Books that are single long narrative poems (consolidate all verse sections into 1 complete poem)
    SINGLE_EPIC_CONSOLIDATE = {
        "1852": "Lucile",
        "39804": "Thalaba the Destroyer",
        "55458": "The Curse of Kehama (Volume 1)",
        "55459": "The Curse of Kehama (Volume 2)",
        "71470": "Roderick, the Last of the Goths",
        "18739": "Zophiel",
        "65495": "What Cheer; Or, Roger Williams in Banishment",
        "60506": "Powhatan; A Metrical Romance",
        "63423": "Kathrina",
        "27457": "The Woman Who Dared",
        "53855": "Iberia Won",
        "44201": "The Military Adventures of Johnny Newcome",
        "9092": "The Farmer's Boy",
        "9047": "The Banks of Wye",
        "77677": "Dentologia",
        "66950": "The Goblin Groom",
        "57096": "The Battle of Talavera",
        "29606": "The Emigrant",
        "60112": "Ireton",
        "28260": "Captain Sword and Captain Pen",
        "16601": "The Death-Wake, or Lunacy",
        "22626": "An Ode (Boston Centennial)",
        "15618": "The Loving Ballad of Lord Bateman",
        "5868": "Nothing to Eat",
        "27299": "Nothing to Say",
        "16081": "The Anti-Slavery Alphabet",
        "16480": "Beechenbrook: A Rhyme of the War",
    }

    for gid, g in df_stage.groupby("gutenberg_id", sort=False):
        gid = str(gid)
        g = g.reset_index(drop=True)
        m = exp_meta.loc[gid]

        # 1. Single-epic consolidations
        if gid in SINGLE_EPIC_CONSOLIDATE:
            rec = consolidate_rows(g, gid, SINGLE_EPIC_CONSOLIDATE[gid])
            cleaned_records.append(rec)
            log_rows.append({"gid": gid, "action": "consolidated_single_epic", "n_in": len(g), "n_out": 1, "detail": rec["poem_title"]})
            continue

        # 2. Custom surgical book handling for mixed drama/translation books
        if gid == "4096":
            # Calverley: keep original English verses (start <= 1850), drop Latin/Greek Translations section
            sub = g[g["poem_id"].map(extract_start) <= 1850]
            log_rows.append({"gid": gid, "action": "dropped_translations_section", "n_in": len(g), "n_out": len(sub), "detail": "Dropped Latin/Greek Translations (start > 1850)"})
            g = sub.reset_index(drop=True)

        elif gid == "42612":
            # Thomas Hastings: drop the 4 poems attributed to Jane Taylor (3) and Watts (1)
            mask_other = g["poem_title"].str.contains(r"^(?:Jane Taylor|Watts)\b", case=False, regex=True)
            log_rows.append({"gid": gid, "action": "dropped_other_author_poems", "n_in": len(g), "n_out": int((~mask_other).sum()), "detail": "Dropped 4 Jane Taylor / Watts poems"})
            g = g[~mask_other].reset_index(drop=True)

        elif gid == "79089":
            # James Miller: consolidate St Baldred (start <= 2133), drop 5-act tragedy Siege of Berwick (3123..6064), keep ballads/songs!
            st_baldred = g[g["poem_id"].map(extract_start) <= 2133]
            if len(st_baldred):
                cleaned_records.append(consolidate_rows(st_baldred, gid, "Saint Baldred of the Bass"))
            rest = g[(g["poem_id"].map(extract_start) > 2133) & (~g["poem_id"].map(extract_start).between(3123, 6400))]
            log_rows.append({"gid": gid, "action": "consolidated_and_dropped_tragedy", "n_in": len(g), "n_out": 1 + len(rest), "detail": "Consolidated St Baldred; dropped 5-act tragedy The Siege of Berwick"})
            g = rest.reset_index(drop=True)

        elif gid == "2008":
            # George W. Sands: keep Mazelli (row 0), drop prose dedications (1264..1289), consolidate dramatic poem Werner (1661..2755), keep lyrics (>=2794)
            werner = g[g["poem_id"].map(extract_start).between(1661, 2755)]
            if len(werner):
                cleaned_records.append(consolidate_rows(werner, gid, "Werner (Dramatic Poem)"))
            rest = g[(g["poem_id"].map(extract_start) < 1200) | (g["poem_id"].map(extract_start) >= 2794)]
            log_rows.append({"gid": gid, "action": "consolidated_drama_part", "n_in": len(g), "n_out": 1 + len(rest), "detail": "Consolidated Werner dialogue; dropped 2 prose dedications"})
            g = rest.reset_index(drop=True)

        elif gid == "30672":
            # Walter Richard Cassels (Eidolon): consolidate Eidolon (start <= 2380), keep lyrics (>= 2385)
            eid = g[g["poem_id"].map(extract_start) <= 2380]
            if len(eid):
                cleaned_records.append(consolidate_rows(eid, gid, "Eidolon; or, The Course of a Soul"))
            rest = g[g["poem_id"].map(extract_start) >= 2385]
            log_rows.append({"gid": gid, "action": "consolidated_dialogue_poem", "n_in": len(g), "n_out": 1 + len(rest), "detail": "Consolidated Eidolon dialogue"})
            g = rest.reset_index(drop=True)

        elif gid == "10328":
            # Walter Richard Cassels (Poems): consolidate Mabel (<=808) and Llewellyn (2471..2923), keep all 47 lyrics!
            mabel = g[g["poem_id"].map(extract_start) <= 808]
            llew = g[g["poem_id"].map(extract_start).between(2471, 2923)]
            if len(mabel):
                cleaned_records.append(consolidate_rows(mabel, gid, "Mabel"))
            if len(llew):
                cleaned_records.append(consolidate_rows(llew, gid, "Llewellyn"))
            rest = g[(g["poem_id"].map(extract_start) > 808) & (~g["poem_id"].map(extract_start).between(2471, 2923))]
            log_rows.append({"gid": gid, "action": "consolidated_dialogue_poems", "n_in": len(g), "n_out": 2 + len(rest), "detail": "Consolidated Mabel and Llewellyn dialogues"})
            g = rest.reset_index(drop=True)

        elif gid == "56368":
            # Henry Rowe Schoolcraft: consolidate Alhalla (<=2250), drop Miscellanies stub (2255), keep lyrics (>=2267)
            alh = g[g["poem_id"].map(extract_start) <= 2250]
            if len(alh):
                cleaned_records.append(consolidate_rows(alh, gid, "Alhalla, or the Lord of Talladega"))
            rest = g[g["poem_id"].map(extract_start) >= 2267]
            log_rows.append({"gid": gid, "action": "consolidated_dialogue_poem", "n_in": len(g), "n_out": 1 + len(rest), "detail": "Consolidated Alhalla dialogue"})
            g = rest.reset_index(drop=True)

        # 3. Clean every remaining individual poem row & filter prose/paratext/duplicates
        dropped_n = 0
        kept_n = 0
        for _, r in g.iterrows():
            rec = r.to_dict()
            rec["poem_text"] = clean_text(rec["poem_text"])
            bad, reason = is_prose_or_paratext(str(rec["poem_title"]), rec["poem_text"])
            if bad:
                dropped_n += 1
                log_rows.append({"gid": gid, "action": "dropped_paratext_or_prose", "n_in": 1, "n_out": 0, "detail": f"{rec['poem_id']} | {rec['poem_title'][:40]} | {reason}"})
                continue
            if (norm_key(m["author"]), norm_key(rec["poem_title"])) in existing_keys:
                dropped_n += 1
                log_rows.append({"gid": gid, "action": "dropped_duplicate_with_ab", "n_in": 1, "n_out": 0, "detail": f"{rec['poem_id']} | {rec['poem_title'][:40]}"})
                continue
            cleaned_records.append(rec)
            kept_n += 1

    # Assemble DataFrame matching exact 14-column Corpus B schema
    out_rows = []
    for rec in cleaned_records:
        gid = str(rec["gutenberg_id"])
        m = exp_meta.loc[gid]
        out_rows.append({
            "poem_id": str(rec["poem_id"]),
            "gutenberg_id": gid,
            "title": str(m["title"]),
            "author": str(m["author"]),
            "country": str(m["country"]),
            "poem_title": str(rec["poem_title"]).strip(),
            "poem_text": str(rec["poem_text"]).strip(),
            "year": str(int(m["first_year_listed"])),
            "birth": int(m["birth"]),
            "death": int(m["death"]),
            "nationality": str(m["country"]),
            "sex": str(m["sex"]),
            "norton_5th_poems": int(m["norton_5th_poems"]),
            "book_count": 1,  # recomputed cleanly across full Corpus B below
        })

    df_new = pd.DataFrame(out_rows)
    df_new["birth"] = df_new["birth"].astype("Int64")
    df_new["death"] = df_new["death"].astype("Int64")
    df_new["norton_5th_poems"] = df_new["norton_5th_poems"].astype("int64")
    df_new["book_count"] = df_new["book_count"].astype("int64")

    # Strict QA assertions on df_new before merging!
    assert len(df_new) > 1500, f"Too few cleaned poems: {len(df_new)}"
    assert df_new["poem_id"].is_unique, "Duplicate poem_id in df_new!"
    assert (df_new["poem_text"].str.strip() == "").sum() == 0, "Empty poem_text in df_new!"
    assert (df_new["norton_5th_poems"] >= 3).sum() == 0, "Canonical author leaked into df_new!"
    assert df_new["year"].astype(int).between(1798, 1869).all(), "Out-of-range year in df_new!"
    for pat in [r"\[Illustration", r"\[Footnote", r"\[End of ", r"\[Gothic:", r"\[Note\.--", r"\[Sidenote"]:
        cnt = df_new["poem_text"].str.contains(pat, case=False, na=False).sum()
        assert cnt == 0, f"Markup {pat} still present in df_new: {cnt}"

    # Verify every single one of the 108 books produced >= 1 clean poem
    gids_present = set(df_new["gutenberg_id"])
    gids_expected = set(exp_meta.index)
    missing_books = gids_expected - gids_present
    if missing_books:
        print(f"WARNING: {len(missing_books)} books yielded 0 clean poems: {sorted(missing_books)}")

    # Merge into Corpus B & recompute book_count per author across Corpus B
    assert set(df_new["poem_id"]).isdisjoint(set(df_b["poem_id"])), "poem_id collision with existing Corpus B!"
    df_merged = pd.concat([df_b, df_new], ignore_index=True)

    # Recompute book_count = distinct gutenberg_id count per author in Corpus B
    bc_map = df_merged.groupby("author")["gutenberg_id"].nunique().to_dict()
    df_merged["book_count"] = df_merged["author"].map(bc_map).astype("int64")

    assert list(df_merged.columns) == orig_cols_b
    for col, dt in orig_dtypes_b.items():
        if df_merged[col].dtype != dt:
            df_merged[col] = df_merged[col].astype(dt)
    assert df_merged.dtypes.to_dict() == orig_dtypes_b

    df_merged.to_parquet(PARQUET_B, index=False)
    pd.DataFrame(log_rows).to_csv(QA_LOG_CSV, index=False)

    # Append new books to main data/corpus_b_separate/manifest.csv (if not already present)
    with MAIN_MANIFEST.open(encoding="utf-8-sig", newline="") as f:
        existing_manifest = list(csv.DictReader(f))
        m_fields = list(existing_manifest[0].keys())
    existing_m_gids = {str(r["pg_id"]).strip() for r in existing_manifest}
    added_m = 0
    for gid, m in exp_meta.iterrows():
        if gid not in existing_m_gids and gid in gids_present:
            existing_manifest.append({
                "pg_id": gid,
                "title": str(m["title"]),
                "author": str(m["author"]),
                "country": str(m["country"]),
                "first_year_listed": str(m["first_year_listed"]),
                "source_type": "poetry_collection",
                "gutenberg_url": str(m["gutenberg_url"]),
                "candidate_id": str(m["candidate_id"]),
            })
            added_m += 1
    with MAIN_MANIFEST.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=m_fields)
        w.writeheader()
        w.writerows(existing_manifest)

    p1_new = df_new[df_new["year"].astype(int) <= 1839]
    p2_new = df_new[df_new["year"].astype(int) >= 1840]
    print(f"Added {len(df_new):,} cleaned poems across {df_new['gutenberg_id'].nunique()} books ({df_new['author'].nunique()} authors) to Corpus B!")
    print(f"  Period 1 (1798–1839): +{len(p1_new):,} poems across {p1_new['gutenberg_id'].nunique()} books ({p1_new['author'].nunique()} authors)")
    print(f"  Period 2 (1840–1869): +{len(p2_new):,} poems across {p2_new['gutenberg_id'].nunique()} books ({p2_new['author'].nunique()} authors)")
    print(f"Merged Corpus B: {len(df_b):,} -> {len(df_merged):,} rows ({df_merged['gutenberg_id'].nunique()} books, {df_merged['author'].nunique()} authors)")
    print(f"Updated manifest.csv (+{added_m} books) and wrote QA log -> {QA_LOG_CSV.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
