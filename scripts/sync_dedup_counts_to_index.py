#!/usr/bin/env python3
"""Sync deduplicated Corpus A poem counts & BOOKS_DATA into both dashboard index.html files."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PARQUET_A = ROOT / "data/corpus/all_poems.parquet"
TARGETS = [
    ROOT / "outputs/topic_discovery/index.html",
    ROOT / "data/topics/index.html",
]


def load_book_stats() -> tuple[int, dict[str, dict[str, object]]]:
    df = pd.read_parquet(PARQUET_A, columns=["gutenberg_id", "year"])
    df["gid"] = df["gutenberg_id"].astype(str)
    df["yr"] = df["year"].astype(int)
    stats: dict[str, dict[str, object]] = {}
    for gid, grp in df.groupby("gid"):
        y_min, y_max = int(grp["yr"].min()), int(grp["yr"].max())
        span = str(y_min) if y_min == y_max else f"{y_min}–{y_max}"
        stats[gid] = {"count": int(len(grp)), "span": span}
    return int(len(df)), stats


def update_html(path: Path, total_poems: int, book_stats: dict[str, dict[str, object]]) -> None:
    html = path.read_text(encoding="utf-8")
    total_fmt = f"{total_poems:,}"

    # 1. Update BOOKS_DATA array (drives Tab 8 Books Catalog and Gallery Poet Demographics chart)
    m = re.search(r"(const\s+BOOKS_DATA\s*=\s*)(\[.*?\])(;)", html)
    assert m, f"BOOKS_DATA not found in {path}"
    books = json.loads(m.group(2))
    updated_books = 0
    for b in books:
        gid = str(b["id"])
        assert gid in book_stats, f"Book {gid} missing from parquet"
        new_cnt = book_stats[gid]["count"]
        new_span = book_stats[gid]["span"]
        changed = False
        if b.get("poem_count") != new_cnt or b.get("modeled_poem_count") != new_cnt or b.get("raw_poem_count") != new_cnt:
            b["poem_count"] = new_cnt
            b["modeled_poem_count"] = new_cnt
            b["raw_poem_count"] = new_cnt
            changed = True
        if b.get("poem_span") != new_span:
            b["poem_span"] = new_span
            changed = True
        if changed:
            updated_books += 1
    assert sum(b["poem_count"] for b in books) == total_poems
    new_books_json = json.dumps(books, ensure_ascii=False)
    html = html[: m.start(2)] + new_books_json + html[m.end(2) :]

    # 2. Update live corpus counts in master header chip, Books Catalog hero, stat card, and eval note
    replacements = [
        (
            '<span class="val">12,123 Poems</span>',
            f'<span class="val">{total_fmt} Poems</span>',
        ),
        (
            "The live parsed corpus contains 12,123 poems",
            f"The live parsed corpus contains {total_fmt} poems",
        ),
        (
            "containing <strong>12,123 poems by 89 authors</strong>",
            f"containing <strong>{total_fmt} poems by 89 authors</strong>",
        ),
        (
            'id="stat-poems-count">12,123</div>',
            f'id="stat-poems-count">{total_fmt}</div>',
        ),
        (
            "The live catalog above contains 12,123 poems across 166 volumes",
            f"The live catalog above contains {total_fmt} poems across 166 volumes",
        ),
        (
            "Frozen Core A: <strong>12,123 poems, 166 volumes, 89 author labels and 3,273 avian lexical candidates</strong>. Earlier Gutenberg-only snapshot: <strong>8,955 poems across 150 volumes</strong> (historical reference only; do not mix with Core A). D-ETM profiles 9,543 of 12,123 poems;",
            f"Deduplicated Core A: <strong>{total_fmt} poems, 166 volumes, 89 author labels</strong> (47 same-author reprints removed from the frozen 12,123-poem pre-dedup snapshot / 3,273 avian lexical candidates). Earlier Gutenberg-only snapshot: <strong>8,955 poems across 150 volumes</strong> (historical reference only; do not mix with Core A). D-ETM profiles 9,543 of 12,123 pre-dedup poems;",
        ),
        (
            "Live corpus: <strong>12,123 poems across 166 volumes</strong>.",
            f"Live corpus: <strong>{total_fmt} poems across 166 volumes</strong> (deduplicated; 47 same-author reprints removed from the 12,123-poem pre-dedup snapshot).",
        ),
    ]
    for old, new in replacements:
        if old in html:
            html = html.replace(old, new, 1)

    path.write_text(html, encoding="utf-8")
    print(f"Synced {path.relative_to(ROOT)}: {updated_books} book records updated, live catalog total = {total_fmt} poems.")


def main() -> None:
    total_poems, book_stats = load_book_stats()
    for target in TARGETS:
        update_html(target, total_poems, book_stats)


if __name__ == "__main__":
    main()
