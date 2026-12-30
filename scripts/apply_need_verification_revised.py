#!/usr/bin/env python3
"""Apply externally verified years from `instructions/need_verification_revised.csv`
to `data/corpus/all_poems.parquet` and `data/corpus_b_separate/corpus_b_poems.parquet`.

Maps the 3 repaired Corpus B IDs (`proposal_pg52601_000910_000953`,
`proposal_pg77682_000546_000579`, `proposal_pg77682_002628_002657`) to their clean
re-extracted canonical IDs, skips the 100 already-deleted IDs, preserves exact
14-column schemas & dtypes, and logs all year changes.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REVISED_CSV = ROOT / "instructions/need_verification_revised.csv"
PARQUET_A = ROOT / "data/corpus/all_poems.parquet"
PARQUET_B = ROOT / "data/corpus_b_separate/corpus_b_poems.parquet"

REPAIR_ID_MAP = {
    "proposal_pg52601_000910_000953": "proposal_pg52601_000949_000988",
    "proposal_pg77682_000546_000579": "proposal_pg77682_000574_000607",
    "proposal_pg77682_002628_002657": "proposal_pg77682_002656_002685",
}


def main() -> None:
    rev = pd.read_csv(REVISED_CSV, low_memory=False)
    rev["mapped_poem_id"] = rev["poem_id"].astype(str).replace(REPAIR_ID_MAP)
    assert not rev["mapped_poem_id"].duplicated().any(), "Duplicate mapped_poem_id in revised CSV"

    year_map = dict(zip(rev["mapped_poem_id"], rev["year"].astype(int).astype(str)))

    for label, path in [("A", PARQUET_A), ("B", PARQUET_B)]:
        df = pd.read_parquet(path)
        orig_cols, orig_dtypes = list(df.columns), df.dtypes.to_dict()
        pids = df["poem_id"].astype(str)
        matched_mask = pids.isin(year_map)
        new_years = pids.map(year_map)
        changed_mask = matched_mask & (df["year"].astype(str) != new_years)

        n_matched = int(matched_mask.sum())
        n_changed = int(changed_mask.sum())
        df.loc[changed_mask, "year"] = new_years[changed_mask]

        # Enforce schema & dtypes
        df = df[orig_cols]
        for col, dt in orig_dtypes.items():
            if df[col].dtype != dt:
                df[col] = df[col].astype(dt)

        # Verify no matched row exceeds author death year
        yrs_int = df.loc[matched_mask, "year"].astype(int)
        deaths = df.loc[matched_mask, "death"]
        over = deaths.notna() & (yrs_int > deaths.fillna(9999).astype(int))
        assert int(over.sum()) == 0, f"Corpus {label}: {int(over.sum())} updated rows exceed death year!"

        df.to_parquet(path, index=False)
        print(
            f"Corpus {label} ({path.relative_to(ROOT)}): matched={n_matched:,}, "
            f"year_changed={n_changed:,}, total_rows={len(df):,}, span={df['year'].astype(int).min()}–{df['year'].astype(int).max()}"
        )


if __name__ == "__main__":
    main()
