#!/usr/bin/env python3
"""Extract ONLY manually approved poem spans (1-indexed inclusive body lines).

This script does not infer that headings or stanza breaks mark poem boundaries.
It does not certify dates or the literary genre; those flags come from reviewers.
"""

from __future__ import annotations
import argparse, csv, hashlib, re, sys, json
from bisect import bisect_left
from functools import lru_cache
from pathlib import Path

csv.field_size_limit(sys.maxsize)

REQUIRED = [
    "pg_id",
    "start_line",
    "end_line",
    "poem_title",
    "poet",
    "boundary_verified",
    "is_complete",
    "genre",
    "is_translation",
    "first_publication_year",
    "date_verified",
]
OUTPUT = [
    "occurrence_id",
    "gutenberg_id",
    "poet",
    "author_id",
    "country",
    "poem_title",
    "poem_text",
    "first_publication_year",
    "composition_year",
    "sequence_id",
    "source_edition_year",
    "is_complete",
    "date_verified",
    "extraction_verified",
    "is_translation",
    "genre",
    "source_type",
    "raw_sha256",
    "start_line",
    "end_line",
    "reviewer",
    "date_evidence",
    "date_confidence",
    "boundary_notes",
    "book_title",
    "work_id",
    "parent_unit_id",
    "unit_type",
    "poetic_form",
    "prepared_sha256",
    "source_span_sha256",
    "source_start_char",
    "source_end_char",
    "model_text_sha256",
    "text_transform",
    "source_profile_id",
    "verification_method",
    "boundary_evidence",
    "region_type",
    "source_model_mapping_json",
]


def truth(v):
    return str(v).strip().casefold() in ("true", "yes", "1", "y")


@lru_cache(maxsize=4)
def read_body_lines(path: str) -> tuple[str, ...]:
    """Read each source book once while keeping the working set bounded."""
    return tuple(Path(path).read_text(encoding="utf-8").split("\n"))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--bodies", required=True)
    p.add_argument("--spans", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    bodies = Path(a.bodies)
    rows = []
    errors = []
    seen = set()
    occupancy = {}
    with open(a.spans, encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        absent = set(REQUIRED) - set(r.fieldnames or [])
        if absent:
            raise SystemExit(f"Missing span fields: {sorted(absent)}")
        spans = list(r)
    manifest_titles = {}
    manifest_csv = (
        Path(__file__).resolve().parents[1] / "manifests/corpus_B_broad_150.csv"
    )
    if manifest_csv.exists():
        with open(manifest_csv, encoding="utf-8-sig") as mf:
            for m_row in csv.DictReader(mf):
                manifest_titles[str(m_row.get("pg_id", "")).strip()] = m_row.get(
                    "title", ""
                ).strip()

    for lineno, s in enumerate(spans, start=2):
        pg = s.get("pg_id", "").strip()
        if not pg or not pg.isdigit():
            errors.append(f"row {lineno}: missing numeric pg_id")
            continue
        if not truth(s.get("boundary_verified", "")):
            # Skip draft rows safely; only verified candidates are extracted.
            continue
        path = bodies / f"pg{pg}.txt"
        if not path.exists():
            errors.append(f"row {lineno}: missing prepared source {path}")
            continue
        try:
            start, end = int(s["start_line"]), int(s["end_line"])
        except ValueError:
            errors.append(f"row {lineno}: invalid line limits")
            continue
        # Many poem spans can refer to one Gutenberg book. Cache its line table
        # so extracting a large anthology does not reread and resplit it per poem.
        lines = read_body_lines(str(path.resolve()))
        if not 1 <= start <= end <= len(lines):
            errors.append(f"row {lineno}: lines {start}-{end} outside 1..{len(lines)}")
            continue
        if (pg, start, end) in seen:
            errors.append(f"row {lineno}: repeated span {pg}:{start}-{end}")
            continue
        seen.add((pg, start, end))
        intervals = occupancy.setdefault(pg, [])
        interval_index = bisect_left(intervals, (start, end))
        overlap = (
            interval_index > 0 and intervals[interval_index - 1][1] >= start
        ) or (interval_index < len(intervals) and intervals[interval_index][0] <= end)
        if overlap:
            errors.append(f"row {lineno}: overlapping span {pg}:{start}-{end}")
            continue
        from src.corpus.integrity import (
            source_span,
            region_type,
            completeness,
            source_model_mapping,
        )

        provenance = source_span(path, start, end)
        region = region_type(pg, start, end, provenance["prepared_sha256"])
        if region not in ("unknown", "poem_body"):
            errors.append(f"row {lineno}: non-poem or changed source region {region}")
            continue
        complete = completeness(
            pg, s.get("poem_title", ""), start, end, provenance["prepared_sha256"]
        )
        if complete["status"] in ("FAIL", "ERROR"):
            errors.append(f"row {lineno}: completeness {complete}")
            continue
        from src.corpus.source_profiles import prepare_span, model_view

        content, transform, profile_id = prepare_span(
            provenance["source_text"], pg, start, end, provenance["prepared_sha256"]
        )
        content = model_view(content, transform)
        title = s.get("poem_title", "").strip()
        poet = s.get("poet", "").strip()
        if not content.strip() or not poet or not title:
            errors.append(f"row {lineno}: blank poem/title/poet")
            continue
        year = s.get("first_publication_year", "").strip()
        if year and (not re.fullmatch(r"\d{4}", year) or not 1700 <= int(year) <= 2100):
            errors.append(f"row {lineno}: invalid first year {year}")
            continue
        oid = f"PG{pg}-{start:06d}-{end:06d}"
        book_t = s.get("book_title", "").strip() or manifest_titles.get(pg, "Unknown")
        # Only accepted spans should reserve source lines; an invalid candidate
        # must not prevent a later valid span from being extracted.
        intervals.insert(interval_index, (start, end))
        rows.append(
            dict(
                occurrence_id=oid,
                gutenberg_id=pg,
                poet=poet,
                author_id=s.get("author_id", "").strip(),
                country=s.get("country", "").strip(),
                poem_title=title,
                poem_text=content,
                first_publication_year=year,
                composition_year=s.get("composition_year", "").strip(),
                sequence_id=s.get("sequence_id", "").strip(),
                source_edition_year=s.get("source_edition_year", "").strip(),
                is_complete=str(truth(s.get("is_complete", ""))).lower(),
                date_verified=str(truth(s.get("date_verified", ""))).lower(),
                extraction_verified="true",
                is_translation=(
                    str(truth(s["is_translation"])).lower()
                    if s.get("is_translation", "").strip().lower()
                    in ("true", "false", "yes", "no", "1", "0", "y", "n")
                    else "unknown"
                ),
                genre=s.get("genre", "poetry"),
                source_type=s.get("source_type", ""),
                raw_sha256=hashlib.sha256(content.encode()).hexdigest(),
                start_line=start,
                end_line=end,
                reviewer=s.get("reviewer", ""),
                date_evidence=s.get("date_evidence", ""),
                date_confidence=s.get("date_confidence", "medium"),
                boundary_notes=s.get("boundary_notes", ""),
                book_title=book_t,
                work_id=s.get("work_id", f"work_{pg}_{start:06d}").strip(),
                parent_unit_id=s.get("parent_unit_id", "").strip(),
                unit_type=s.get("unit_type", "independent_poem").strip(),
                poetic_form=s.get("poetic_form", "lyric").strip(),
                prepared_sha256=provenance["prepared_sha256"],
                source_span_sha256=provenance["source_span_sha256"],
                source_start_char=provenance["source_start_char"],
                source_end_char=provenance["source_end_char"],
                model_text_sha256=hashlib.sha256(content.encode()).hexdigest(),
                text_transform=transform,
                source_profile_id=profile_id,
                verification_method=s.get("verification_method", "legacy_review_claim"),
                boundary_evidence=s.get("boundary_evidence", ""),
                region_type=region,
                source_model_mapping_json=json.dumps(
                    source_model_mapping(provenance["source_text"], content)
                ),
            )
        )
    if errors:
        for err in errors[:50]:
            print("ERROR:", err)
        raise SystemExit(
            f"{len(errors)} extraction errors; nothing written. Fix spans and rerun."
        )
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=OUTPUT)
        w.writeheader()
        w.writerows(rows)
    print(
        f"Wrote {len(rows)} reviewed poem occurrences from {len({r['gutenberg_id'] for r in rows})} source books"
    )


if __name__ == "__main__":
    main()
