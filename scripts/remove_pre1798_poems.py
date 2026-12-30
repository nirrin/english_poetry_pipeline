#!/usr/bin/env python3
"""Quarantine and remove all pre-1798 poems (year < 1798) from Corpus A / Corpus B
so both corpora strictly span the canonical 1798–1929 window.
"""
from __future__ import annotations

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PARQUET_A = ROOT / "data/corpus/all_poems.parquet"
PARQUET_B = ROOT / "data/corpus_b_separate/corpus_b_poems.parquet"
QUAR_DIR = ROOT / "data/corpus/quarantine"
QUAR_DIR.mkdir(parents=True, exist_ok=True)

QUAR_B_CSV = QUAR_DIR / "corpus_b_quarantine_pre1798_2026-12-30.csv"
LOG_CSV = QUAR_DIR / "pre1798_deletion_log_2026-12-30.csv"


def main() -> None:
    df_a = pd.read_parquet(PARQUET_A)
    df_b = pd.read_parquet(PARQUET_B)

    assert (df_a["year"].astype(int) < 1798).sum() == 0, "Unexpected pre-1798 rows in Corpus A"
    assert (df_a["year"].astype(int) > 1929).sum() == 0, "Unexpected post-1929 rows in Corpus A"
    assert (df_b["year"].astype(int) > 1929).sum() == 0, "Unexpected post-1929 rows in Corpus B"

    orig_cols_b, orig_dtypes_b = list(df_b.columns), df_b.dtypes.to_dict()
    n_b0 = len(df_b)

    mask_pre = df_b["year"].astype(int) < 1798
    quar_b = df_b[mask_pre].copy()
    assert len(quar_b) == 39, f"Expected 39 pre-1798 rows in Corpus B, found {len(quar_b)}"

    quar_b["quarantine_reason"] = "Pre-1798 poem outside canonical 1798-1929 corpus window"
    df_b_clean = df_b[~mask_pre].reset_index(drop=True)

    assert len(df_b_clean) == n_b0 - 39
    assert list(df_b_clean.columns) == orig_cols_b
    assert df_b_clean.dtypes.to_dict() == orig_dtypes_b
    assert int(df_b_clean["year"].astype(int).min()) >= 1798
    assert int(df_b_clean["year"].astype(int).max()) <= 1929

    quar_b.to_csv(QUAR_B_CSV, index=False)
    log_df = quar_b[["gutenberg_id", "poem_id", "author", "poem_title", "year", "quarantine_reason"]].copy()
    log_df.insert(0, "corpus", "B")
    log_df["action"] = "deleted_pre1798"
    log_df.to_csv(LOG_CSV, index=False)

    df_b_clean.to_parquet(PARQUET_B, index=False)
    print(f"Corpus B: {n_b0} -> {len(df_b_clean)} (-39 pre-1798 poems)")
    print(f"New Corpus B year range: {int(df_b_clean['year'].astype(int).min())}–{int(df_b_clean['year'].astype(int).max())}")
    print(f"Quarantine saved: {QUAR_B_CSV.relative_to(ROOT)}, {LOG_CSV.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
