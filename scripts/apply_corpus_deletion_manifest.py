#!/usr/bin/env python3
"""Apply `instructions/corpus_deletion_instructions.md` safely to Corpus A and Corpus B.

Actions:
1. Validate all 44 exact poem IDs (10 in Corpus A, 34 in Corpus B) against current parquets.
2. Archive all 44 removed records into quarantine CSVs before deletion.
3. Preserve Whittier parent texts in Corpus A (`legacy_008253` The Bridal of Pennacook
   and `legacy_008281` Mabel Martin) by appending the constituent sections being deleted
   as standalone rows (`legacy_008255`–`8260` and `legacy_008284`–`8287`).
4. Quarantine the 3 defective Corpus B poem records and re-extract clean canonical copies
   from raw Gutenberg texts:
   - John Clare (gid=52601): "What Is Life?" (`proposal_pg52601_000949_000988`)
   - A. Mary F. Robinson (gid=77682): "Posies" (`proposal_pg77682_000574_000607`, no [Illustration])
   - A. Mary F. Robinson (gid=77682): "Spring" (`proposal_pg77682_002656_002685`, no [Illustration])
5. Write updated parquets (preserving exact 14-column schemas & dtypes) and a versioned
   audit log in `data/corpus/quarantine/`.
"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_MD = ROOT / "instructions/corpus_deletion_instructions.md"
PARQUET_A = ROOT / "data/corpus/all_poems.parquet"
PARQUET_B = ROOT / "data/corpus_b_separate/corpus_b_poems.parquet"
RAW_B_DIR = ROOT / "data/corpus_b_separate/raw"
QUAR_DIR = ROOT / "data/corpus/quarantine"
QUAR_A_CSV = QUAR_DIR / "corpus_a_quarantine_2026-12-30.csv"
QUAR_B_CSV = QUAR_DIR / "corpus_b_quarantine_2026-12-30.csv"
AUDIT_LOG_CSV = QUAR_DIR / "deletion_repair_audit_log_2026-12-30.csv"

WHITTIER_PENNACOOK_PARENT = "legacy_008253"
WHITTIER_PENNACOOK_PARTS = [
    "legacy_008255",
    "legacy_008256",
    "legacy_008257",
    "legacy_008258",
    "legacy_008259",
    "legacy_008260",
]
WHITTIER_MABEL_PARENT = "legacy_008281"
WHITTIER_MABEL_PARTS = [
    "legacy_008284",
    "legacy_008285",
    "legacy_008286",
    "legacy_008287",
]

REPAIR_IDS = {
    "proposal_pg52601_000910_000953",
    "proposal_pg77682_000546_000579",
    "proposal_pg77682_002628_002657",
}


def parse_manifest_ids() -> list[str]:
    text = MANIFEST_MD.read_text(encoding="utf-8")
    m = re.search(r"```text\n(.*?)\n```", text, re.S)
    assert m is not None, "Could not locate ```text block in manifest"
    ids = [ln.strip() for ln in m.group(1).splitlines() if ln.strip()]
    assert len(ids) == 44 and len(set(ids)) == 44, f"Expected 44 unique IDs, got {len(ids)}"
    return ids


def parse_manifest_reasons() -> dict[str, str]:
    text = MANIFEST_MD.read_text(encoding="utf-8")
    reasons: dict[str, str] = {}
    for ln in text.splitlines():
        m = re.match(r"^\|\s*[AB]\s*\|\s*`([^`]+)`\s*\|\s*[^|]+\|\s*[^|]+\|\s*(.+?)\s*\|$", ln)
        if m:
            reasons[m.group(1).strip()] = m.group(2).strip()
    return reasons


def extract_clean_lines(raw_path: Path, start_line_1idx: int, end_line_1idx: int, drop_illustration: bool = False) -> str:
    raw_lines = raw_path.read_text(encoding="utf-8", errors="replace").splitlines()
    chunk = raw_lines[start_line_1idx - 1 : end_line_1idx]
    cleaned: list[str] = []
    for ln in chunk:
        if drop_illustration and ln.strip() == "[Illustration]":
            continue
        cleaned.append(ln.rstrip())
    # Collapse excess consecutive blank lines to max 2 and strip leading/trailing blanks
    out_lines: list[str] = []
    blank_run = 0
    for ln in cleaned:
        if not ln.strip():
            blank_run += 1
            if blank_run <= 2:
                out_lines.append("")
        else:
            blank_run = 0
            out_lines.append(ln)
    return "\n".join(out_lines).strip()


def main() -> None:
    manifest_ids = parse_manifest_ids()
    manifest_set = set(manifest_ids)
    reasons = parse_manifest_reasons()

    df_a = pd.read_parquet(PARQUET_A)
    df_b = pd.read_parquet(PARQUET_B)
    cols_a, dtypes_a = list(df_a.columns), df_a.dtypes.to_dict()
    cols_b, dtypes_b = list(df_b.columns), df_b.dtypes.to_dict()

    # Step 1: Validate exact IDs across both corpora (no duplicates, no missing, exact split 10 A / 34 B)
    assert not df_a["poem_id"].duplicated().any(), "Duplicate poem_id in Corpus A"
    assert not df_b["poem_id"].duplicated().any(), "Duplicate poem_id in Corpus B"
    assert not (set(df_a["poem_id"]) & set(df_b["poem_id"])), "Overlapping poem_id across A and B"

    rem_a = df_a[df_a["poem_id"].isin(manifest_set)].copy()
    rem_b = df_b[df_b["poem_id"].isin(manifest_set)].copy()
    assert len(rem_a) == 10, f"Expected 10 Corpus A deletions, found {len(rem_a)}"
    assert len(rem_b) == 34, f"Expected 34 Corpus B deletions, found {len(rem_b)}"
    assert (set(rem_a["poem_id"]) | set(rem_b["poem_id"])) == manifest_set, "ID mismatch"

    # Step 2: Archive quarantined records before modification
    QUAR_DIR.mkdir(parents=True, exist_ok=True)
    rem_a.to_csv(QUAR_A_CSV, index=False)
    rem_b.to_csv(QUAR_B_CSV, index=False)
    print(f"Archived quarantine CSVs: A={len(rem_a)} rows -> {QUAR_A_CSV.relative_to(ROOT)}, B={len(rem_b)} rows -> {QUAR_B_CSV.relative_to(ROOT)}")

    # Step 3: Consolidate Whittier constituent sections into parent poems before deleting standalone rows
    a_text_by_id = dict(zip(df_a["poem_id"], df_a["poem_text"]))

    def append_sections(parent_id: str, part_ids: list[str]) -> None:
        idx = df_a.index[df_a["poem_id"] == parent_id]
        assert len(idx) == 1, f"Parent {parent_id} not found"
        i = idx[0]
        base = str(df_a.at[i, "poem_text"]).rstrip()
        additions = [str(a_text_by_id[p]).strip() for p in part_ids]
        df_a.at[i, "poem_text"] = base + "\n\n\n" + "\n\n\n".join(additions)

    append_sections(WHITTIER_PENNACOOK_PARENT, WHITTIER_PENNACOOK_PARTS)
    append_sections(WHITTIER_MABEL_PARENT, WHITTIER_MABEL_PARTS)

    # Delete the 10 standalone rows from Corpus A
    df_a_clean = df_a[~df_a["poem_id"].isin(manifest_set)].reset_index(drop=True)[cols_a]
    for c, dt in dtypes_a.items():
        if df_a_clean[c].dtype != dt:
            df_a_clean[c] = df_a_clean[c].astype(dt)

    # Step 4: Re-extract the 3 Corpus B repair candidates cleanly from raw Gutenberg texts
    clare_text = extract_clean_lines(RAW_B_DIR / "pg52601.txt", 949, 988, drop_illustration=False)
    assert clare_text.startswith("WHAT IS LIFE?") and "And what is Life?--An hour-glass on the run," in clare_text
    assert "NORMAN GALE" not in clare_text

    posies_text = extract_clean_lines(RAW_B_DIR / "pg77682.txt", 574, 607, drop_illustration=True)
    assert "_Posies._" in posies_text and "I made a posy for my Love" in posies_text and "Come let us a posy make" in posies_text
    assert "[Illustration]" not in posies_text

    spring_text = extract_clean_lines(RAW_B_DIR / "pg77682.txt", 2656, 2685, drop_illustration=True)
    assert "_Spring._" in spring_text and "Spring, the tender maiden," in spring_text and "That forgotten radiance of our youth!" in spring_text
    assert "[Illustration]" not in spring_text

    repairs = {
        "proposal_pg52601_000910_000953": ("proposal_pg52601_000949_000988", "What Is Life?", clare_text),
        "proposal_pg77682_000546_000579": ("proposal_pg77682_000574_000607", "Posies", posies_text),
        "proposal_pg77682_002628_002657": ("proposal_pg77682_002656_002685", "Spring", spring_text),
    }

    # Ensure none of the replacement IDs already exist in Corpus B
    existing_b_ids = set(df_b["poem_id"])
    for _old_id, (new_id, _nt, _txt) in repairs.items():
        assert new_id not in existing_b_ids, f"Replacement ID {new_id} already exists!"

    # Build cleaned Corpus B preserving original ordering (replacing the 3 repaired rows in-place with new IDs, dropping the other 31)
    kept_b_rows: list[dict] = []
    for _, r in df_b.iterrows():
        pid = str(r["poem_id"])
        if pid in repairs:
            new_id, new_title, new_text = repairs[pid]
            rec = r.to_dict()
            rec["poem_id"] = new_id
            rec["poem_title"] = new_title
            rec["poem_text"] = new_text
            kept_b_rows.append(rec)
        elif pid in manifest_set:
            continue
        else:
            kept_b_rows.append(r.to_dict())

    df_b_clean = pd.DataFrame(kept_b_rows)[cols_b]
    for c, dt in dtypes_b.items():
        if df_b_clean[c].dtype != dt:
            df_b_clean[c] = df_b_clean[c].astype(dt)

    # Final sanity assertions before writing
    assert len(df_a_clean) == len(df_a) - 10
    assert len(df_b_clean) == len(df_b) - 34 + 3
    assert not df_a_clean["poem_id"].isin(manifest_set).any()
    assert not df_b_clean["poem_id"].isin(manifest_set).any()
    assert not df_a_clean["poem_id"].duplicated().any()
    assert not df_b_clean["poem_id"].duplicated().any()

    # Step 5: Write updated parquets and versioned audit log
    df_a_clean.to_parquet(PARQUET_A, index=False)
    df_b_clean.to_parquet(PARQUET_B, index=False)

    log_rows: list[dict] = []
    for _, r in rem_a.iterrows():
        pid = str(r["poem_id"])
        parent = WHITTIER_PENNACOOK_PARENT if pid in WHITTIER_PENNACOOK_PARTS else WHITTIER_MABEL_PARENT
        log_rows.append({
            "corpus": "A",
            "original_poem_id": pid,
            "action": "deleted_and_consolidated_into_parent",
            "replacement_or_parent_id": parent,
            "poet": str(r["author"]),
            "gutenberg_id": str(r["gutenberg_id"]),
            "original_title": str(r["poem_title"]),
            "repaired_title": "",
            "reason": reasons.get(pid, "Constituent unit"),
            "source": "instructions/corpus_deletion_instructions.md",
        })
    for _, r in rem_b.iterrows():
        pid = str(r["poem_id"])
        if pid in repairs:
            new_id, new_title, _ = repairs[pid]
            log_rows.append({
                "corpus": "B",
                "original_poem_id": pid,
                "action": "quarantined_and_reextracted",
                "replacement_or_parent_id": new_id,
                "poet": str(r["author"]),
                "gutenberg_id": str(r["gutenberg_id"]),
                "original_title": str(r["poem_title"]),
                "repaired_title": new_title,
                "reason": reasons.get(pid, "Defective extraction repaired"),
                "source": "instructions/corpus_deletion_instructions.md",
            })
        else:
            log_rows.append({
                "corpus": "B",
                "original_poem_id": pid,
                "action": "deleted",
                "replacement_or_parent_id": "",
                "poet": str(r["author"]),
                "gutenberg_id": str(r["gutenberg_id"]),
                "original_title": str(r["poem_title"]),
                "repaired_title": "",
                "reason": reasons.get(pid, "Paratext or pre-1798 constituent unit"),
                "source": "instructions/corpus_deletion_instructions.md",
            })

    log_df = pd.DataFrame(log_rows)
    log_df.to_csv(AUDIT_LOG_CSV, index=False)

    print(f"Updated Corpus A ({PARQUET_A.relative_to(ROOT)}): {len(df_a):,} -> {len(df_a_clean):,} rows (-10)")
    print(f"Updated Corpus B ({PARQUET_B.relative_to(ROOT)}): {len(df_b):,} -> {len(df_b_clean):,} rows (-34 quarantined, +3 repaired = -31 net)")
    print(f"Wrote audit log ({len(log_df)} entries) -> {AUDIT_LOG_CSV.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
