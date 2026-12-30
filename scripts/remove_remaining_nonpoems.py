#!/usr/bin/env python3
"""Quarantine and remove the 32 confirmed non-poems (3 Corpus A, 29 Corpus B)
and 11 suspected/borderline prose-framed/stub rows (Corpus B) = 43 total rows.
"""
from __future__ import annotations

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PARQUET_A = ROOT / "data/corpus/all_poems.parquet"
PARQUET_B = ROOT / "data/corpus_b_separate/corpus_b_poems.parquet"
QUAR_DIR = ROOT / "data/corpus/quarantine"
QUAR_DIR.mkdir(parents=True, exist_ok=True)

QUAR_A_CSV = QUAR_DIR / "corpus_a_quarantine_nonpoems_2026-12-30.csv"
QUAR_B_CSV = QUAR_DIR / "corpus_b_quarantine_nonpoems_2026-12-30.csv"
LOG_CSV = QUAR_DIR / "nonpoems_deletion_log_2026-12-30.csv"

DELETE_A: dict[str, tuple[str, str]] = {
    "legacy_003299": ("confirmed_non_poem", "Book Table of Contents with page numbers (Charlotte Mew, gid=71305)"),
    "legacy_006590": ("confirmed_non_poem", "Title page, publisher imprint, dedication & TOC (Alice Meynell, gid=30669)"),
    "legacy_001582": ("confirmed_non_poem", "Pure prose NOTE (1845) signed E.A.P., 0 lines of verse (Poe, gid=76996)"),
}

DELETE_B: dict[str, tuple[str, str]] = {
    # Group 1: Confirmed pure non-poems — TOCs, Indexes, Ads, Testimonials, Editorial Keys, Headnotes (16 rows)
    "proposal_pg13310_038606_039608": ("confirmed_non_poem", "III. Index to Biglow Papers (1,003-line alphabetical index)"),
    "proposal_pg13310_040092_040530": ("confirmed_non_poem", "Index of First Lines (439-line back-matter index)"),
    "proposal_pg13310_040532_040597": ("confirmed_non_poem", "Index of Titles (Fable For Critics, A...)"),
    "proposal_pg13310_040599_040869": ("confirmed_non_poem", "Index of Titles continuation (Jonathan to John...)"),
    "proposal_pg10913_000118_000122": ("confirmed_non_poem", "Table of Contents fragment (Richard Le Gallienne)"),
    "proposal_pg10913_000124_000132": ("confirmed_non_poem", "Table of Contents fragment (Richard Le Gallienne)"),
    "proposal_pg16735_006660_006707": ("confirmed_non_poem", "Publisher book-catalogue advertisement (J.W. Randolph, Richmond)"),
    "proposal_pg16735_006709_006719": ("confirmed_non_poem", "Publisher book advertisement continuation (Masonic works)"),
    "proposal_pg53385_001846_001859": ("confirmed_non_poem", "Prose endorsement letter from Julian Hawthorne"),
    "proposal_pg53385_001861_001876": ("confirmed_non_poem", "Prose endorsement letter from Col. A.K. McClure / Thomas Nelson Page"),
    "proposal_pg55716_003741_003766": ("confirmed_non_poem", "Press review blurb from The Scotsman (David Gray)"),
    "proposal_pg29091_001162_001248": ("confirmed_non_poem", "Editorial manuscript abbreviations and errata key (Coleridge)"),
    "proposal_pg44444_005215_005223": ("confirmed_non_poem", "Historical prose headnote only, 0 lines of verse (Hannah Flagg Gould)"),
    "proposal_pg962_013450_013468": ("confirmed_non_poem", "Cantata footnote + prose Argument only, 0 lines of verse (Henry Kendall)"),
    "proposal_pg59153_003841_003877": ("confirmed_non_poem", "Title page + prose preface only (Edward Edwin Foot)"),
    "proposal_pg13224_014571_014582": ("confirmed_non_poem", "Back-matter explanatory note (Page 425, Jean Ingelow)"),
    # Group 1: Confirmed pure non-poems — Lowell Biglow Papers pure-prose prefaces, letters & notes (13 rows)
    "proposal_pg13310_014006_014013": ("confirmed_non_poem", "Biglow Papers mock prose letter (High-Worthy Mister)"),
    "proposal_pg13310_014015_014031": ("confirmed_non_poem", "Biglow Papers mock editorial prose commentary (Von Humbug)"),
    "proposal_pg13310_014346_014579": ("confirmed_non_poem", "Biglow Papers Latin mock-diploma & prose framing"),
    "proposal_pg13310_014913_015066": ("confirmed_non_poem", "Biglow Papers prose essay on Yankee dialect (Columbus Nye)"),
    "proposal_pg13310_015068_015115": ("confirmed_non_poem", "Biglow Papers prose genealogical notes (From Gravestone...)"),
    "proposal_pg13310_015119_015163": ("confirmed_non_poem", "Biglow Papers No. I prose cover letter only"),
    "proposal_pg13310_016421_016499": ("confirmed_non_poem", "Biglow Papers No. V prose introduction & cover letter only"),
    "proposal_pg13310_016673_016734": ("confirmed_non_poem", "Biglow Papers No. VI prose sermon extract intro only"),
    "proposal_pg13310_020650_020745": ("confirmed_non_poem", "Biglow Papers 2nd Series No. V prose Atlantic Monthly letter only"),
    "proposal_pg13310_020747_020812": ("confirmed_non_poem", "Biglow Papers prose runic-inscription parody letter only"),
    "proposal_pg13310_021076_021122": ("confirmed_non_poem", "Biglow Papers 2nd Series No. VI prose Atlantic Monthly letter only"),
    "proposal_pg13310_021812_021893": ("confirmed_non_poem", "Biglow Papers No. VIII prose Preliminary Mote only"),
    "proposal_pg13310_021896_021901": ("confirmed_non_poem", "Biglow Papers 5-line Latin prose blurb only (Kettelopotomachia)"),
    # Group 2: Suspected / Borderline rows — mixed prose/verse or truncated stub (11 rows)
    "proposal_pg36068_007130_007182": ("suspected_borderline", "Prose subscriber thank-you & price ad with 2-line couplet (James McIntyre)"),
    "proposal_pg36068_001440_001481": ("suspected_borderline", "Prose banquet speech ending in 6-line verse peroration (James McIntyre)"),
    "proposal_pg8187_047128_047181": ("suspected_borderline", "Prose appendix note on Pope Joan with brief Latin quotes (Thomas Moore)"),
    "proposal_pg8187_047191_047374": ("suspected_borderline", "Prose appendix summary of mock melodrama with embedded songs (Thomas Moore)"),
    "proposal_pg49684_004232_004240": ("suspected_borderline", "Severely truncated 2-line stub ending mid-sentence (H. Cholmondeley-Pennell)"),
    "proposal_pg13310_017147_017278": ("suspected_borderline", "Biglow Papers short verse P.S. attached to ~100 lines of prose commentary"),
    "proposal_pg13310_020368_020414": ("suspected_borderline", "Biglow Papers 4-line verse Moral attached to prose letter"),
    "proposal_pg13310_015376_015682": ("suspected_borderline", "Biglow Papers No. II prose-framed satire"),
    "proposal_pg13310_015686_015852": ("suspected_borderline", "Biglow Papers No. III prose-framed satire"),
    "proposal_pg13310_016051_016417": ("suspected_borderline", "Biglow Papers No. IV prose-framed satire"),
    "proposal_pg13310_016948_017145": ("suspected_borderline", "Biglow Papers No. VII prose-framed satire"),
}


def main() -> None:
    assert len(DELETE_A) == 3
    assert len(DELETE_B) == 40

    df_a = pd.read_parquet(PARQUET_A)
    df_b = pd.read_parquet(PARQUET_B)

    orig_cols_a, orig_dtypes_a = list(df_a.columns), df_a.dtypes.to_dict()
    orig_cols_b, orig_dtypes_b = list(df_b.columns), df_b.dtypes.to_dict()
    n_a0, n_b0 = len(df_a), len(df_b)

    missing_a = set(DELETE_A) - set(df_a["poem_id"])
    missing_b = set(DELETE_B) - set(df_b["poem_id"])
    assert not missing_a, f"Missing IDs in Corpus A: {missing_a}"
    assert not missing_b, f"Missing IDs in Corpus B: {missing_b}"

    quar_a = df_a[df_a["poem_id"].isin(DELETE_A)].copy()
    quar_b = df_b[df_b["poem_id"].isin(DELETE_B)].copy()
    assert len(quar_a) == 3
    assert len(quar_b) == 40

    quar_a["quarantine_group"] = quar_a["poem_id"].map(lambda x: DELETE_A[x][0])
    quar_a["quarantine_reason"] = quar_a["poem_id"].map(lambda x: DELETE_A[x][1])
    quar_b["quarantine_group"] = quar_b["poem_id"].map(lambda x: DELETE_B[x][0])
    quar_b["quarantine_reason"] = quar_b["poem_id"].map(lambda x: DELETE_B[x][1])

    df_a_clean = df_a[~df_a["poem_id"].isin(DELETE_A)].reset_index(drop=True)
    df_b_clean = df_b[~df_b["poem_id"].isin(DELETE_B)].reset_index(drop=True)

    assert len(df_a_clean) == n_a0 - 3
    assert len(df_b_clean) == n_b0 - 40
    assert list(df_a_clean.columns) == orig_cols_a and df_a_clean.dtypes.to_dict() == orig_dtypes_a
    assert list(df_b_clean.columns) == orig_cols_b and df_b_clean.dtypes.to_dict() == orig_dtypes_b

    log_rows = []
    for _, r in quar_a.iterrows():
        log_rows.append({
            "corpus": "A",
            "gutenberg_id": str(r["gutenberg_id"]),
            "original_poem_id": str(r["poem_id"]),
            "author": str(r["author"]),
            "poem_title": str(r["poem_title"]),
            "group": r["quarantine_group"],
            "action": "deleted_non_poem",
            "detail": r["quarantine_reason"],
        })
    for _, r in quar_b.iterrows():
        log_rows.append({
            "corpus": "B",
            "gutenberg_id": str(r["gutenberg_id"]),
            "original_poem_id": str(r["poem_id"]),
            "author": str(r["author"]),
            "poem_title": str(r["poem_title"]),
            "group": r["quarantine_group"],
            "action": "deleted_non_poem",
            "detail": r["quarantine_reason"],
        })

    quar_a.to_csv(QUAR_A_CSV, index=False)
    quar_b.to_csv(QUAR_B_CSV, index=False)
    pd.DataFrame(log_rows).to_csv(LOG_CSV, index=False)

    df_a_clean.to_parquet(PARQUET_A, index=False)
    df_b_clean.to_parquet(PARQUET_B, index=False)

    print(f"Corpus A: {n_a0} -> {len(df_a_clean)} (-3)")
    print(f"Corpus B: {n_b0} -> {len(df_b_clean)} (-40: 29 confirmed + 11 suspected/borderline)")
    print(f"Total:    {n_a0 + n_b0} -> {len(df_a_clean) + len(df_b_clean)} (-43)")
    print(f"Quarantine saved: {QUAR_A_CSV.relative_to(ROOT)}, {QUAR_B_CSV.relative_to(ROOT)}, {LOG_CSV.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
