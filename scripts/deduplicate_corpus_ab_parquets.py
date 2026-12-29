#!/usr/bin/env python3
"""Deduplicate verified duplicate poems in Corpus A and Corpus B parquets.

Always retains the original (earlier) publication and ensures the verified
first-publication year is recorded on every kept row.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PARQUET_A = ROOT / "data/corpus/all_poems.parquet"
PARQUET_B = ROOT / "data/corpus_b_separate/corpus_b_poems.parquet"

# Verified overrides where the kept original row's year should be corrected to
# its bibliographically verified first-publication year.
YEAR_CORRECTIONS_A: dict[str, tuple[str, str]] = {
    # Walt Whitman — first published after 1865 Drum-Taps (keep Leaves of Grass gid=1322 copy)
    "legacy_000540": ("1871", "Delicate Cluster: first published in Leaves of Grass (5th ed., 1871)"),
    "legacy_000510": ("1872", "Virginia—The West: first published in The Kansas Magazine (March 1872)"),
    # T. S. Eliot — verified first periodical/anthology publication years
    "legacy_003387": ("1915", "The Love Song of J. Alfred Prufrock: Poetry (June 1915)"),
    "legacy_003389": ("1915", "Preludes: Blast (July 1915)"),
    "legacy_003393": ("1915", "Aunt Helen: Poetry / Catholic Anthology (Oct 1915)"),
    "legacy_003396": ("1915", "Hysteria: Catholic Anthology (Nov 1915)"),
    "legacy_003391": ("1916", "Morning at the Window: Poetry (Sept 1916)"),
}

# For these two Whitman poems, Leaves of Grass (gid=1322) is kept (since they
# were NOT in the 1865 Drum-Taps edition; PG #8801 includes the later cluster).
KEEP_GID_OVERRIDES_A: dict[str, str] = {
    "delicate cluster": "1322",
    "virginia the west": "1322",
}

# Preferred original gutenberg_id for each verified overlapping book pair.
ORIGINAL_BOOK_PRIORITY: dict[frozenset[str], str] = {
    frozenset({"8801", "1322"}): "8801",   # Whitman: Drum-Taps (1865) before Leaves of Grass Death-Bed (1891-92)
    frozenset({"400", "442"}): "400",      # Teasdale: Helen of Troy (1911) before Love Songs (1917)
    frozenset({"596", "442"}): "596",      # Teasdale: Rivers to the Sea (1915) before Love Songs (1917)
    frozenset({"1459", "1567"}): "1459",   # Eliot: Prufrock and Other Observations (1917) before Poems (1920)
    frozenset({"23538", "51992"}): "23538",# Pound: Hugh Selwyn Mauberley (1920) before Poems 1918-21 (1921)
    frozenset({"35903", "51592"}): "35903",# Rodd: Rose Leaf and Apple Leaf (1882) before Poems in Many Lands (1883)
}


def norm_alpha(s: object) -> str:
    text = "" if pd.isna(s) else str(s)
    text = unicodedata.normalize("NFKC", text).lower()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def body_only_alpha(text: object, title: object) -> str:
    raw = "" if pd.isna(text) else str(text).strip()
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    if len(lines) > 1 and norm_alpha(lines[0]) == norm_alpha(title):
        raw = "\n".join(lines[1:])
    return norm_alpha(raw)


def find_duplicate_clusters(df: pd.DataFrame) -> list[list[int]]:
    """Return disjoint duplicate index clusters matched by full or title-stripped normalized body."""
    full_key = df["poem_text"].map(norm_alpha)
    body_key = [body_only_alpha(t, ti) for t, ti in zip(df["poem_text"], df["poem_title"])]

    # Union-Find over row positions
    parent = list(range(len(df)))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for keys in (full_key, body_key):
        first_seen: dict[str, int] = {}
        for pos, k in enumerate(keys):
            if not k:
                continue
            if k in first_seen:
                union(first_seen[k], pos)
            else:
                first_seen[k] = pos

    groups: dict[int, list[int]] = {}
    for pos in range(len(df)):
        r = find(pos)
        groups.setdefault(r, []).append(pos)
    return [idxs for idxs in groups.values() if len(idxs) > 1]


def choose_keeper(df: pd.DataFrame, positions: list[int], is_corpus_a: bool) -> tuple[int, list[int]]:
    sub = df.iloc[positions]
    gids = frozenset(sub["gutenberg_id"].astype(str))
    assert len(positions) == 2, f"Expected pair, got cluster of size {len(positions)}"

    # Check explicit poem-level override first (Whitman post-1865 additions)
    if is_corpus_a:
        for title in sub["poem_title"]:
            nt = norm_alpha(title)
            if nt in KEEP_GID_OVERRIDES_A:
                target_gid = KEEP_GID_OVERRIDES_A[nt]
                for pos in positions:
                    if str(df.iloc[pos]["gutenberg_id"]) == target_gid:
                        drops = [p for p in positions if p != pos]
                        return pos, drops

    assert gids in ORIGINAL_BOOK_PRIORITY, f"Unexpected duplicate book pair: {gids}"
    keep_gid = ORIGINAL_BOOK_PRIORITY[gids]
    for pos in positions:
        if str(df.iloc[pos]["gutenberg_id"]) == keep_gid:
            drops = [p for p in positions if p != pos]
            return pos, drops
    raise RuntimeError(f"Could not resolve keeper for {gids}")


def deduplicate_corpus(path: Path, is_corpus_a: bool, expected_drops: int) -> pd.DataFrame:
    df = pd.read_parquet(path)
    orig_len = len(df)
    orig_authors = df["author"].nunique()
    orig_books = df["gutenberg_id"].nunique()
    orig_dtypes = df.dtypes.to_dict()
    orig_cols = list(df.columns)

    clusters = find_duplicate_clusters(df)
    drop_positions: set[int] = set()
    kept_records = []

    for positions in clusters:
        keep_pos, drops = choose_keeper(df, positions, is_corpus_a=is_corpus_a)
        drop_positions.update(drops)
        kept_records.append((keep_pos, drops[0]))

    assert len(drop_positions) == expected_drops, (
        f"Expected {expected_drops} drops in {path.name}, found {len(drop_positions)}"
    )

    # Apply verified year corrections on kept original rows
    if is_corpus_a:
        for pid, (new_yr, reason) in YEAR_CORRECTIONS_A.items():
            mask = df["poem_id"] == pid
            assert mask.sum() == 1, f"Missing poem_id {pid}"
            old_yr = str(df.loc[mask, "year"].iloc[0])
            if old_yr != new_yr:
                df.loc[mask, "year"] = new_yr
                print(f"  Year fix: {pid} ({old_yr} -> {new_yr}) | {reason}")

    # Log dropped pairs
    label = "Corpus A" if is_corpus_a else "Corpus B"
    print(f"\n=== {label} ({path.relative_to(ROOT)}) ===")
    print(f"Deduplicating {len(drop_positions)} pairs ({orig_len} -> {orig_len - len(drop_positions)} rows):")
    for kp, dp in sorted(kept_records, key=lambda x: (str(df.iloc[x[0]]["author"]), str(df.iloc[x[0]]["poem_title"]))):
        kr, dr = df.iloc[kp], df.iloc[dp]
        print(
            f"  KEEP {kr.poem_id} ({kr.author}, gid={kr.gutenberg_id}, yr={kr.year}, {kr.poem_title!r}) "
            f"<- DROP {dr.poem_id} (gid={dr.gutenberg_id}, yr={dr.year}, {dr.poem_title!r})"
        )

    keep_mask = [i not in drop_positions for i in range(len(df))]
    out = df.loc[keep_mask, orig_cols].reset_index(drop=True)

    # Preserve exact dtypes
    for col, dt in orig_dtypes.items():
        if out[col].dtype != dt:
            out[col] = out[col].astype(dt)

    # Verify invariants
    assert len(out) == orig_len - expected_drops
    assert out["author"].nunique() == orig_authors, "Author count changed!"
    assert out["gutenberg_id"].nunique() == orig_books, "Book count changed!"
    assert len(find_duplicate_clusters(out)) == 0, "Remaining duplicate clusters found!"

    out.to_parquet(path, index=False)
    print(f"Wrote {path.relative_to(ROOT)}: {len(out)} poems, {out['author'].nunique()} authors, {out['gutenberg_id'].nunique()} books.")
    return out


def main() -> None:
    out_a = deduplicate_corpus(PARQUET_A, is_corpus_a=True, expected_drops=47)
    out_b = deduplicate_corpus(PARQUET_B, is_corpus_a=False, expected_drops=3)

    # Verify zero cross-corpus duplicates
    body_a = {body_only_alpha(t, ti) for t, ti in zip(out_a["poem_text"], out_a["poem_title"])} - {""}
    body_b = {body_only_alpha(t, ti) for t, ti in zip(out_b["poem_text"], out_b["poem_title"])} - {""}
    assert len(body_a & body_b) == 0, "Cross-corpus body duplicates found!"
    print("\nCross-corpus check: 0 shared normalized bodies between Corpus A and Corpus B.")


if __name__ == "__main__":
    main()
