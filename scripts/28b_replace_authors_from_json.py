#!/usr/bin/env python3
"""Replace selected authors in the parsed corpus with supplied poem JSON records.

The source JSON contract is one list of records containing title, writing_year,
text, and book. Writing year is copied to both publication-year fields.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "christina-rossetti-poems.json": ("Christina Rossetti", "England", "christina_rossetti"),
    "edgar-lee-masters-poems.json": ("Edgar Lee Masters", "United States", "edgar_lee_masters"),
    "edwin-arlington-robinson-poems.json": ("Edwin Arlington Robinson", "United States", "edwin_arlington_robinson"),
    "henry-wadsworth-longfellow-poems.json": ("Henry Wadsworth Longfellow", "United States", "henry_wadsworth_longfellow"),
    "w-b-yeats-poems.json": ("W. B. Yeats", "Ireland", "w_b_yeats"),
    "witter-bynner-poems.json": ("Witter Bynner", "United States", "witter_bynner"),
}


def clean_text(value: object) -> str:
    return str(value or "").replace("\r\n", "\n").replace("\r", "\n").strip()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=ROOT / "AdditionalBoks")
    parser.add_argument("--corpus-dir", type=Path, default=ROOT / "data/corpus")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    corpus = args.corpus_dir
    parsed_path = corpus / "parsed_poems.parquet"
    current = pd.read_parquet(parsed_path)
    author_names = {spec[0] for spec in SOURCES.values()}
    missing = [name for name in author_names if name not in set(current["author"].dropna().astype(str))]
    if missing:
        raise ValueError(f"Target authors not present in current corpus: {missing}")

    book_keys: list[tuple[str, str]] = []
    payloads: dict[str, tuple[list[dict], str]] = {}
    counts: Counter[str] = Counter()
    for filename, (author, country, author_id) in SOURCES.items():
        path = args.source_dir / filename
        raw = path.read_bytes()
        rows = json.loads(raw)
        if not isinstance(rows, list) or not rows:
            raise ValueError(f"Expected nonempty JSON list in {path}")
        for i, row in enumerate(rows, start=1):
            if not isinstance(row, dict):
                raise ValueError(f"Record {i} is not an object in {path}")
            title, book, text = clean_text(row.get("title")), clean_text(row.get("book")), clean_text(row.get("text"))
            year = str(row.get("writing_year", "")).strip()
            if not title or not book or not text or not re.fullmatch(r"\d{4}", year):
                raise ValueError(f"Incomplete title/book/text/year at {path}:{i}")
            key = (author, book)
            if key not in book_keys:
                book_keys.append(key)
        payloads[filename] = (rows, hashlib.sha256(raw).hexdigest())
        counts[author] = len(rows)

    existing_ids = pd.to_numeric(current["gutenberg_id"], errors="coerce").dropna().astype(int)
    next_id = max(900015, int(existing_ids.max()) + 1 if len(existing_ids) else 900015)
    book_ids = {key: next_id + idx for idx, key in enumerate(book_keys)}
    if book_ids and max(book_ids.values()) >= 1_000_000:
        raise ValueError("Synthetic book ID range overflow")

    target_mask = current["author"].isin(author_names)
    removed = current.loc[target_mask].copy()
    retained = current.loc[~target_mask].copy()
    new_rows: list[dict] = []
    canonical_rows: list[dict] = []
    unit_rows: list[dict] = []
    occurrence_rows: list[dict] = []
    registry_rows: list[dict] = []
    source_rows: list[dict] = []

    for filename, (author, country, author_id) in SOURCES.items():
        rows, source_hash = payloads[filename]
        per_book_ordinal: Counter[str] = Counter()
        book_lines: Counter[str] = Counter()
        for row in rows:
            book = clean_text(row["book"])
            text = clean_text(row["text"])
            book_id = book_ids[(author, book)]
            per_book_ordinal[book] += 1
            n = per_book_ordinal[book]
            suffix = f"{n:04d}"
            poem_id = f"json_{book_id}_{suffix}"
            work_id = f"work_{book_id}_{suffix}"
            unit_id = f"jsonunit_{book_id}_{suffix}"
            occurrence_id = f"jsonocc_{book_id}_{suffix}"
            year = str(row["writing_year"]).strip()
            poem_title = clean_text(row["title"])
            line_count = max(1, len(text.splitlines()))
            word_count = len(text.split())
            new_rows.append({
                "gutenberg_id": str(book_id), "title": book, "author": author,
                "country": country, "first_publication_year": year,
                "poem_title": poem_title, "poem_text": text,
                "poem_first_publication_year": year, "poem_id": poem_id,
            })
            canonical_rows.append({
                "work_id": work_id, "gutenberg_id": book_id, "canonical_title": poem_title,
                "author_id": author_id, "first_publication_year": year,
                "work_type": "independent_poem", "book_title": book,
            })
            unit_rows.append({
                "unit_id": unit_id, "work_id": work_id, "parent_unit_id": "",
                "unit_type": "independent_poem", "unit_title": poem_title,
                "segment_order": n, "line_count": line_count,
            })
            text_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
            occurrence_rows.append({
                "occurrence_id": occurrence_id, "unit_id": unit_id,
                "source_edition_id": f"edition_json_{book_id}",
                "start_line": 1, "end_line": line_count, "raw_sha256": text_hash,
                "word_count": word_count,
            })
            registry_rows.append({
                "book_id": book_id, "work_id": work_id, "poem_id": occurrence_id,
                "segment_id": "", "unit_type": "independent_poem", "parent_unit_id": "",
                "source_start_line": 1, "source_end_line": line_count, "title": poem_title,
                "segment_count": 1, "book_title": book, "boundary_confidence": "unverified",
            })
            book_lines[book] += line_count
        for book in dict.fromkeys(clean_text(row["book"]) for row in rows):
            bid = book_ids[(author, book)]
            source_rows.append({
                "source_edition_id": f"edition_json_{bid}", "gutenberg_id": bid,
                "source_title": book, "source_authors": author,
                "source_edition_year": "", "source_type": "parsed_json_poetry_collection",
                "raw_text_hash": source_hash, "line_count": book_lines[book],
            })

    new_df = pd.DataFrame(new_rows, columns=current.columns)
    merged = pd.concat([retained, new_df], ignore_index=True)
    if merged["poem_id"].duplicated().any():
        raise ValueError("Replacement introduced duplicate poem_id values")
    if merged["poem_text"].fillna("").eq("").any():
        raise ValueError("Empty poem text found after replacement")
    observed_counts = merged["author"].value_counts()
    if any(int(observed_counts.get(author, 0)) != counts[author] for author in author_names):
        raise ValueError("Replaced author counts do not match source JSON counts")

    old_work_ids = set(removed["poem_id"].astype(str))
    works_path = corpus / "canonical_works.csv"
    works = pd.read_csv(works_path, low_memory=False)
    target_slugs = {spec[2] for spec in SOURCES.values()}
    old_canonical = works[works.author_id.astype(str).isin(target_slugs)]
    removed_work_ids = set(old_canonical.work_id.astype(str))
    works = pd.concat([works[~works.work_id.astype(str).isin(removed_work_ids)], pd.DataFrame(canonical_rows)], ignore_index=True)

    units_path = corpus / "literary_units.csv"
    units = pd.read_csv(units_path, low_memory=False)
    removed_unit_ids = set(units.loc[units.work_id.astype(str).isin(removed_work_ids), "unit_id"].astype(str))
    units = pd.concat([units[~units.work_id.astype(str).isin(removed_work_ids)], pd.DataFrame(unit_rows)], ignore_index=True)

    occurrences_path = corpus / "unit_occurrences.csv"
    occurrences = pd.read_csv(occurrences_path, low_memory=False)
    occurrences = pd.concat([occurrences[~occurrences.unit_id.astype(str).isin(removed_unit_ids)], pd.DataFrame(occurrence_rows)], ignore_index=True)

    source_path = corpus / "source_editions.csv"
    source_editions = pd.read_csv(source_path, low_memory=False)
    valid_book_ids = set(merged.gutenberg_id.astype(str))
    source_editions = source_editions[source_editions.gutenberg_id.astype(str).isin(valid_book_ids)]
    existing_edition_ids = set(source_editions.source_edition_id.astype(str))
    source_editions = pd.concat([source_editions, pd.DataFrame([r for r in source_rows if r["source_edition_id"] not in existing_edition_ids])], ignore_index=True)

    registry_path = corpus / "registry/poem_unit_registry.csv"
    registry = pd.read_csv(registry_path, low_memory=False)
    registry = pd.concat([registry[~registry.work_id.astype(str).isin(removed_work_ids)], pd.DataFrame(registry_rows)], ignore_index=True)

    poem_list = [{
        "poem_id": str(row.poem_id), "book_id": str(row.gutenberg_id), "book": str(row.title),
        "author": str(row.author), "title": str(row.poem_title),
        "first_publication_year": str(row.poem_first_publication_year), "text": str(row.poem_text),
    } for row in merged.itertuples(index=False)]
    work_list = works.to_dict(orient="records")
    manifest_path = corpus / "json_import_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {"sources": []}
    existing_sources = [Path(x).name for x in manifest.get("sources", [])]
    new_source_names = [f"AdditionalBoks/{x}" for x in SOURCES]
    manifest.update({
        "sources": list(dict.fromkeys(existing_sources + new_source_names)),
        "date_mapping": "The supplied writing_year field is used as first_publication_year and poem_first_publication_year.",
        "imported_poem_count": int(sum(manifest.get("author_counts", {}).values()) + len(new_rows)),
        "newly_replaced_poem_count": len(new_rows), "new_author_counts": dict(counts),
        "author_counts": dict(manifest.get("author_counts", {})) | dict(counts),
        "synthetic_book_id_range": [900001, max(book_ids.values())],
        "note": "Synthetic numeric book IDs identify parsed JSON collections and are not Project Gutenberg IDs.",
    })

    print(json.dumps({"old_corpus_count": len(current), "removed_target_count": len(removed),
                      "new_target_count": len(new_rows), "new_corpus_count": len(merged),
                      "author_counts": dict(counts), "book_count": len(book_ids),
                      "removed_legacy_works": len(removed_work_ids)}, indent=2))
    if args.dry_run:
        return

    merged.to_parquet(parsed_path.with_suffix(".parquet.tmp"), index=False, compression="zstd")
    parsed_path.with_suffix(".parquet.tmp").replace(parsed_path)
    works.to_csv(works_path, index=False)
    units.to_csv(units_path, index=False)
    occurrences.to_csv(occurrences_path, index=False)
    source_editions.to_csv(source_path, index=False)
    registry.to_csv(registry_path, index=False)
    try:
        registry.to_parquet(corpus / "registry/poem_unit_registry.parquet", index=False)
    except Exception as exc:
        print(f"Warning: could not refresh registry Parquet: {exc}")
    (corpus / "poems_list.json").write_text(json.dumps(poem_list, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    (corpus / "works_list.json").write_text(json.dumps(work_list, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote replacement corpus: {parsed_path}")


if __name__ == "__main__":
    main()
