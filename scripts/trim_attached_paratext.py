#!/usr/bin/env python3
"""Trim attached book front-matter (2 Corpus A poems) and trailing book
errata/printer colophons (6 Corpus B poems) while keeping all 8 poems intact.
"""
from __future__ import annotations

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PARQUET_A = ROOT / "data/corpus/all_poems.parquet"
PARQUET_B = ROOT / "data/corpus_b_separate/corpus_b_poems.parquet"
LOG_CSV = ROOT / "data/corpus/quarantine/paratext_trim_log_2026-12-30.csv"


def trim_before_marker(text: str, marker: str) -> tuple[str, str]:
    idx = text.find(marker)
    assert idx > 0, f"Leading marker not found or already at start: {marker!r}"
    removed = text[:idx].strip()
    kept = text[idx:].strip()
    return kept, removed


def trim_from_marker(text: str, marker: str) -> tuple[str, str]:
    idx = text.rfind(marker)
    assert idx > 0, f"Trailing marker not found: {marker!r}"
    kept = text[:idx].rstrip()
    removed = text[idx:].strip()
    return kept, removed


def main() -> None:
    df_a = pd.read_parquet(PARQUET_A)
    df_b = pd.read_parquet(PARQUET_B)

    orig_cols_a, orig_dtypes_a = list(df_a.columns), df_a.dtypes.to_dict()
    orig_cols_b, orig_dtypes_b = list(df_b.columns), df_b.dtypes.to_dict()
    n_a0, n_b0 = len(df_a), len(df_b)

    log_rows: list[dict] = []

    # Corpus A: trim leading front matter on 2 poems
    a_specs = [
        ("legacy_000787", "                   AURORA LEIGH.", "Removed leading Chapman & Hall ads, 1857 title page, imprint & prose dedication"),
        ("legacy_000151", "ENDYMION.\n\nBOOK I.", "Removed leading preface dateline (_Teignmouth, April 10, 1818._) and ERRATUM block"),
    ]
    for pid, marker, desc in a_specs:
        mask = df_a["poem_id"] == pid
        assert mask.sum() == 1, f"Expected 1 row for {pid}, found {mask.sum()}"
        orig = str(df_a.loc[mask, "poem_text"].iloc[0])
        kept, removed = trim_before_marker(orig, marker)
        df_a.loc[mask, "poem_text"] = kept
        log_rows.append({
            "corpus": "A",
            "poem_id": pid,
            "gutenberg_id": str(df_a.loc[mask, "gutenberg_id"].iloc[0]),
            "poem_title": str(df_a.loc[mask, "poem_title"].iloc[0]),
            "action": "trimmed_leading_paratext",
            "chars_removed": len(orig) - len(kept),
            "lines_removed": len(orig.splitlines()) - len(kept.splitlines()),
            "detail": desc,
        })

    # Corpus B: trim trailing errata / printer colophons on 6 poems
    b_specs = [
        ("proposal_pg32146_002390_002446", "ERRATA.--16th page", "Removed trailing 5-line book ERRATA block"),
        ("proposal_pg56448_000860_000907", "ERRATA. (corrected in this etext.)", "Removed trailing book ERRATA block"),
        ("proposal_pg51592_002606_002628", "PRINTED BY BALLANTYNE, HANSON AND CO", "Removed trailing printer colophon"),
        ("proposal_pg75538_001772_001954", "Printed by T. and A. CONSTABLE", "Removed trailing Edinburgh University Press printer colophon"),
        ("proposal_pg70763_010115_010210", "Cambridge: Electrotyped and Printed by Welch, Bigelow, & Co.", "Removed trailing printer colophon"),
        ("proposal_pg42668_001950_001975", "THE FIRST EDITION OF THIS BOOK CONSISTS", "Removed trailing Rockwell & Churchill edition colophon"),
    ]
    for pid, marker, desc in b_specs:
        mask = df_b["poem_id"] == pid
        assert mask.sum() == 1, f"Expected 1 row for {pid}, found {mask.sum()}"
        orig = str(df_b.loc[mask, "poem_text"].iloc[0])
        kept, removed = trim_from_marker(orig, marker)
        df_b.loc[mask, "poem_text"] = kept
        log_rows.append({
            "corpus": "B",
            "poem_id": pid,
            "gutenberg_id": str(df_b.loc[mask, "gutenberg_id"].iloc[0]),
            "poem_title": str(df_b.loc[mask, "poem_title"].iloc[0]),
            "action": "trimmed_trailing_paratext",
            "chars_removed": len(orig) - len(kept),
            "lines_removed": len(orig.splitlines()) - len(kept.splitlines()),
            "detail": desc,
        })

    assert len(df_a) == n_a0 and list(df_a.columns) == orig_cols_a and df_a.dtypes.to_dict() == orig_dtypes_a
    assert len(df_b) == n_b0 and list(df_b.columns) == orig_cols_b and df_b.dtypes.to_dict() == orig_dtypes_b
    assert (df_a["poem_text"].str.strip() == "").sum() == 0
    assert (df_b["poem_text"].str.strip() == "").sum() == 0

    df_a.to_parquet(PARQUET_A, index=False)
    df_b.to_parquet(PARQUET_B, index=False)
    pd.DataFrame(log_rows).to_csv(LOG_CSV, index=False)

    print(f"Trimmed 8 poems (2 Corpus A, 6 Corpus B). Logged -> {LOG_CSV.relative_to(ROOT)}")
    for r in log_rows:
        print(f"  [{r['corpus']}] {r['poem_id']} ({r['poem_title']}): -{r['lines_removed']} lines (-{r['chars_removed']} chars)")


if __name__ == "__main__":
    main()
