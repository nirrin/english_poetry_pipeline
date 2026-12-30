#!/usr/bin/env python3
"""Clean remaining PG editorial markup ([Footnote...], [End of ...], [Gothic: Eclogue.],
[Note.--...]) across Corpus A and Corpus B, and re-merge illustration-split poems in
Corpus B (gid=54003 Will Carleton and gid=75596 Countess of Blessington).
"""
from __future__ import annotations

import re
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PARQUET_A = ROOT / "data/corpus/all_poems.parquet"
PARQUET_B = ROOT / "data/corpus_b_separate/corpus_b_poems.parquet"
BODIES_B = ROOT / "data/corpus_b_separate/prepared/bodies"
QUAR_DIR = ROOT / "data/corpus/quarantine"
QUAR_DIR.mkdir(parents=True, exist_ok=True)

QUAR_B_CSV = QUAR_DIR / "corpus_b_quarantine_markup_and_splits_2026-12-30.csv"
LOG_CSV = QUAR_DIR / "markup_and_splits_log_2026-12-30.csv"

# Regexes for PG markup stripping
ILLUS_FULL_RE = re.compile(r"[ \t]*\[Illustration[^\]]*\][ \t]*", re.I | re.S)
ILLUS_OPEN_RE = re.compile(r"^[ \t]*\[Illustration:?[ \t]*$", re.I | re.M)
FOOTNOTE_RE = re.compile(r"[ \t]*\[Footnote[^\]]*\][ \t]*", re.I | re.S)
END_OF_RE = re.compile(r"^[ \t]*\[End of [^\]]*\][ \t]*$", re.I | re.M)
GOTHIC_RE = re.compile(r"^[ \t]*\[Gothic:[^\]]*\][ \t]*$", re.I | re.M)
NOTE_DASH_RE = re.compile(
    r"(?:\n[ \t]*--[ \t]*\n)?[ \t]*\*?[ \t]*\[Note\.--[^\]]*\][ \t]*(?:\n[ \t]*--[ \t]*)?",
    re.I | re.S,
)
MULTI_BLANK_RE = re.compile(r"\n{3,}")


def normalize_whitespace(text: str) -> str:
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = MULTI_BLANK_RE.sub("\n\n", text)
    return text.strip()


def strip_pg_markup(text: str) -> tuple[str, dict[str, int]]:
    counts = {
        "illustration": 0,
        "footnote": 0,
        "end_of": 0,
        "gothic": 0,
        "note_dash": 0,
    }
    t = text

    n = len(ILLUS_FULL_RE.findall(t))
    if n:
        t = ILLUS_FULL_RE.sub("", t)
        counts["illustration"] += n
    n = len(ILLUS_OPEN_RE.findall(t))
    if n:
        t = ILLUS_OPEN_RE.sub("", t)
        counts["illustration"] += n

    n = len(FOOTNOTE_RE.findall(t))
    if n:
        t = FOOTNOTE_RE.sub("", t)
        counts["footnote"] += n

    n = len(END_OF_RE.findall(t))
    if n:
        t = END_OF_RE.sub("", t)
        counts["end_of"] += n

    n = len(GOTHIC_RE.findall(t))
    if n:
        t = GOTHIC_RE.sub("", t)
        counts["gothic"] += n

    n = len(NOTE_DASH_RE.findall(t))
    if n:
        t = NOTE_DASH_RE.sub("", t)
        counts["note_dash"] += n

    if any(counts.values()):
        t = normalize_whitespace(t)
    return t, counts


def extract_body_lines(gid: str, start_1idx: int, end_1idx: int) -> str:
    lines = (BODIES_B / f"pg{gid}.txt").read_text(encoding="utf-8").splitlines()
    chunk = "\n".join(lines[start_1idx - 1 : end_1idx])
    cleaned, _ = strip_pg_markup(chunk)
    return normalize_whitespace(cleaned)


def main() -> None:
    df_a = pd.read_parquet(PARQUET_A)
    df_b = pd.read_parquet(PARQUET_B)

    orig_cols_a, orig_dtypes_a = list(df_a.columns), df_a.dtypes.to_dict()
    orig_cols_b, orig_dtypes_b = list(df_b.columns), df_b.dtypes.to_dict()

    log_rows: list[dict] = []
    quar_b_frames: list[pd.DataFrame] = []

    # ------------------------------------------------------------------
    # PART 1: Re-merge illustration-split poems in Corpus B (54003 & 75596)
    # ------------------------------------------------------------------
    consolidations = [
        # gid=54003 (Will Carleton, Farm Legends) — 6 split poems (15 rows -> 6 rows)
        {
            "gid": "54003",
            "new_id": "proposal_pg54003_000260_000479_consolidated",
            "title": "The School-Master's Guests",
            "start": 260,
            "end": 479,
            "old_ids": [
                "proposal_pg54003_000260_000335",
                "proposal_pg54003_000337_000479",
            ],
        },
        {
            "gid": "54003",
            "new_id": "proposal_pg54003_000484_000838_consolidated",
            "title": "Three Links Of A Life",
            "start": 484,
            "end": 838,
            "old_ids": [
                "proposal_pg54003_000484_000524",
                "proposal_pg54003_000526_000821",
                "proposal_pg54003_000823_000838",
            ],
        },
        {
            "gid": "54003",
            "new_id": "proposal_pg54003_000845_001107_consolidated",
            "title": "Rob, The Pauper",
            "start": 845,
            "end": 1107,
            "old_ids": [
                "proposal_pg54003_000845_000883",
                "proposal_pg54003_000885_000966",
                "proposal_pg54003_000968_001107",
            ],
        },
        {
            "gid": "54003",
            "new_id": "proposal_pg54003_001114_001430_consolidated",
            "title": "The Three Lovers",
            "start": 1114,
            "end": 1430,
            "old_ids": [
                "proposal_pg54003_001114_001275",
                "proposal_pg54003_001277_001330",
                "proposal_pg54003_001332_001430",
            ],
        },
        {
            "gid": "54003",
            "new_id": "proposal_pg54003_001437_001585_consolidated",
            "title": "The Song Of Home",
            "start": 1437,
            "end": 1585,
            "old_ids": [
                "proposal_pg54003_001437_001513",
                "proposal_pg54003_001515_001585",
            ],
        },
        {
            "gid": "54003",
            "new_id": "proposal_pg54003_001994_002126_consolidated",
            "title": "Cover Them Over",
            "start": 1994,
            "end": 2126,
            "old_ids": [
                "proposal_pg54003_001989_002099",
                "proposal_pg54003_002101_002126",
            ],
        },
        # gid=75596 (Countess of Blessington, The Belle of a Season) — 10 rows -> 1 complete poem
        {
            "gid": "75596",
            "new_id": "proposal_pg75596_000059_002363_consolidated",
            "title": "The Belle of a Season",
            "start": 59,
            "end": 2363,
            "old_ids": [
                "proposal_pg75596_000150_000193",
                "proposal_pg75596_000196_000452",
                "proposal_pg75596_000454_000651",
                "proposal_pg75596_000653_000905",
                "proposal_pg75596_000907_001269",
                "proposal_pg75596_001272_001557",
                "proposal_pg75596_001559_001598",
                "proposal_pg75596_001600_002050",
                "proposal_pg75596_002052_002287",
                "proposal_pg75596_002289_002363",
            ],
        },
    ]

    all_old_ids: set[str] = set()
    replacement_rows: dict[int, dict] = {}
    drop_indices: set[int] = set()

    for spec in consolidations:
        old_ids = spec["old_ids"]
        sub = df_b[df_b["poem_id"].isin(old_ids)]
        assert len(sub) == len(old_ids), (
            f"Expected {len(old_ids)} rows for {spec['new_id']}, found {len(sub)}"
        )
        quar_b_frames.append(sub.copy())

        # Keep position of first fragment row
        first_idx = df_b.index[df_b["poem_id"] == old_ids[0]][0]
        template = df_b.loc[first_idx].to_dict()
        full_text = extract_body_lines(spec["gid"], spec["start"], spec["end"])
        assert len(full_text) > 100, f"Extracted text too short for {spec['new_id']}"

        template["poem_id"] = spec["new_id"]
        template["poem_title"] = spec["title"]
        template["poem_text"] = full_text
        if "text_char_count" in template:
            template["text_char_count"] = len(full_text)

        replacement_rows[first_idx] = template
        for oid in old_ids:
            idx = df_b.index[df_b["poem_id"] == oid][0]
            if idx != first_idx:
                drop_indices.add(idx)
            all_old_ids.add(oid)
            log_rows.append(
                {
                    "corpus": "B",
                    "gutenberg_id": spec["gid"],
                    "original_poem_id": oid,
                    "action": "consolidated_into_complete_poem",
                    "target_or_new_id": spec["new_id"],
                    "detail": f"Re-merged illustration-split poem '{spec['title']}' from prepared body lines {spec['start']}-{spec['end']}",
                }
            )

    # Apply replacements and drops in-place preserving order
    for idx, rec in replacement_rows.items():
        for col, val in rec.items():
            df_b.at[idx, col] = val
    df_b = df_b.drop(index=sorted(drop_indices)).reset_index(drop=True)

    # Clean mangled title on proposal_pg54003_002579_002807
    mask_bf = df_b["poem_id"] == "proposal_pg54003_002579_002807"
    if mask_bf.sum() == 1:
        df_b.loc[mask_bf, "poem_title"] = "Brothers And Friends"
        log_rows.append(
            {
                "corpus": "B",
                "gutenberg_id": "54003",
                "original_poem_id": "proposal_pg54003_002579_002807",
                "action": "cleaned_title",
                "target_or_new_id": "proposal_pg54003_002579_002807",
                "detail": "Cleaned mangled bracketed subtitle from title -> 'Brothers And Friends'",
            }
        )

    # Trim duplicate next-poem header (RACKETEN JOE) leaked onto tail of Times O' Year (gid=21785)
    mask_toy = df_b["poem_id"] == "proposal_pg21785_015250_015289"
    if mask_toy.sum() == 1:
        txt_toy = str(df_b.loc[mask_toy, "poem_text"].iloc[0])
        marker = "\n\n\n\n\n[Gothic: Eclogue.]\n\nRACKETEN JOE."
        if marker in txt_toy:
            txt_toy = txt_toy.split(marker)[0].strip()
            df_b.loc[mask_toy, "poem_text"] = txt_toy
            log_rows.append(
                {
                    "corpus": "B",
                    "gutenberg_id": "21785",
                    "original_poem_id": "proposal_pg21785_015250_015289",
                    "action": "trimmed_trailing_header",
                    "target_or_new_id": "proposal_pg21785_015250_015289",
                    "detail": "Removed leaked '[Gothic: Eclogue.] / RACKETEN JOE.' header of following poem from tail",
                }
            )

    # ------------------------------------------------------------------
    # PART 2: Strip PG markup across BOTH Corpus A and Corpus B
    # ------------------------------------------------------------------
    summary = {}
    for label, df in [("A", df_a), ("B", df_b)]:
        totals = {"illustration": 0, "footnote": 0, "end_of": 0, "gothic": 0, "note_dash": 0}
        poems_touched = 0
        new_texts = []
        for idx, row in df.iterrows():
            cleaned, cts = strip_pg_markup(str(row["poem_text"]))
            if any(cts.values()):
                poems_touched += 1
                for k, v in cts.items():
                    totals[k] += v
                log_rows.append(
                    {
                        "corpus": label,
                        "gutenberg_id": str(row["gutenberg_id"]),
                        "original_poem_id": str(row["poem_id"]),
                        "action": "stripped_pg_markup",
                        "target_or_new_id": str(row["poem_id"]),
                        "detail": ", ".join(f"{k}={v}" for k, v in cts.items() if v),
                    }
                )
            new_texts.append(cleaned)
        df["poem_text"] = new_texts
        summary[label] = (poems_touched, totals)

    # ------------------------------------------------------------------
    # PART 3: Safety checks & save
    # ------------------------------------------------------------------
    for label, df, orig_cols, orig_dtypes in [
        ("A", df_a, orig_cols_a, orig_dtypes_a),
        ("B", df_b, orig_cols_b, orig_dtypes_b),
    ]:
        assert list(df.columns) == orig_cols, f"Columns changed in {label}"
        for col, dt in orig_dtypes.items():
            if df[col].dtype != dt:
                df[col] = df[col].astype(dt)
        assert df.dtypes.to_dict() == orig_dtypes, f"Dtypes changed in {label}"
        assert (df["poem_text"].str.strip() == "").sum() == 0, f"Empty text in {label}"
        assert df["poem_id"].is_unique, f"Duplicate poem_id in {label}"

        for pat_name, pat in [
            ("[Illustration", r"\[Illustration"),
            ("[Footnote", r"\[Footnote"),
            ("[End of ", r"\[End of "),
            ("[Gothic:", r"\[Gothic:"),
            ("[Note.--", r"\[Note\.--"),
        ]:
            rem = df["poem_text"].str.contains(pat, case=False, na=False).sum()
            assert rem == 0, f"Remaining {pat_name} in Corpus {label}: {rem}"

    pd.concat(quar_b_frames, ignore_index=True).to_csv(QUAR_B_CSV, index=False)
    pd.DataFrame(log_rows).to_csv(LOG_CSV, index=False)

    df_a.to_parquet(PARQUET_A, index=False)
    df_b.to_parquet(PARQUET_B, index=False)

    print(f"Corpus A: {len(df_a)} rows | markup stripped on {summary['A'][0]} poems: {summary['A'][1]}")
    print(f"Corpus B: {len(df_b)} rows (net -18 from 25 fragments -> 7 complete poems) | markup stripped on {summary['B'][0]} poems: {summary['B'][1]}")
    print(f"Quarantined {sum(len(f) for f in quar_b_frames)} Corpus B fragment rows -> {QUAR_B_CSV.relative_to(ROOT)}")
    print(f"Logged {len(log_rows)} actions -> {LOG_CSV.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
