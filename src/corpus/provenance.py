"""Explicit 4-Tier Provenance Hierarchy Engine (v0.6.0).

Conforms to Plan 2:
Tier 1: Source Editions (Project Gutenberg immutable volumes, print years, raw text hashes)
Tier 2: Canonical Works (Abstract literary works, sequence parents, epics)
Tier 3: Literary Units (Independent poems, sequence members, stanzas, cantos, parts)
Tier 4: Unit Occurrences (Exact byte and 1-indexed line spans in prepared source texts)
"""

from __future__ import annotations
import csv
import hashlib
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional
import pandas as pd
from src.corpus.integrity import source_span


@dataclass
class SourceEdition:
    source_edition_id: str
    gutenberg_id: str
    source_title: str
    source_authors: str
    source_edition_year: str
    source_type: str
    raw_text_hash: str
    line_count: int
    prepared_text_hash: str
    preparation_code_hash: str


@dataclass
class CanonicalWork:
    work_id: str
    gutenberg_id: str
    canonical_title: str
    author_id: str
    first_publication_year: str
    work_type: str
    book_title: str


@dataclass
class LiteraryUnit:
    unit_id: str
    work_id: str
    parent_unit_id: str
    unit_type: str  # independent_poem, sequence_member, narrative_work, dramatic_fragment, canto, part
    unit_title: str
    segment_order: int
    line_count: int


@dataclass
class UnitOccurrence:
    occurrence_id: str
    unit_id: str
    source_edition_id: str
    start_line: int
    end_line: int
    raw_sha256: str
    word_count: int
    prepared_sha256: str
    source_start_char: int
    source_end_char: int


class ProvenanceBuilder:
    """Builds and audits 4-tier provenance relations from manifests and reviewed spans."""

    def __init__(self, repo_root: Optional[Path] = None):
        self.repo_root = repo_root or Path(__file__).resolve().parents[2]

    def build_hierarchy(
        self,
        manifest_path: Optional[Path] = None,
        bodies_dir: Optional[Path] = None,
        spans_path: Optional[Path] = None,
        out_dir: Optional[Path] = None,
    ) -> Dict[str, pd.DataFrame]:
        m_path = manifest_path or (self.repo_root / "manifests/corpus_B_broad_150.csv")
        b_dir = bodies_dir or (self.repo_root / "data/prepared/bodies")
        s_path = spans_path or (self.repo_root / "data/poem_spans_reviewed.csv")
        dest_dir = out_dir or (self.repo_root / "data/corpus")
        dest_dir.mkdir(parents=True, exist_ok=False)

        # 1. Tier 1: Source Editions
        source_editions: List[SourceEdition] = []
        if m_path.exists():
            with m_path.open(encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    gid = str(row.get("pg_id", "")).strip()
                    if not gid:
                        continue
                    body_file = b_dir / f"pg{gid}.txt"
                    text_hash = ""
                    lines_count = 0
                    if body_file.exists():
                        b_bytes = body_file.read_bytes()
                        text_hash = hashlib.sha256(b_bytes).hexdigest()
                        lines_count = len(b_bytes.splitlines())
                    
                    source_editions.append(SourceEdition(
                        source_edition_id=f"edition_pg_{gid}",
                        gutenberg_id=gid,
                        source_title=row.get("title", "").strip(),
                        source_authors=row.get("author", "").strip(),
                        source_edition_year=row.get("actual_source_print_year", "").strip() or row.get("first_year_listed", "").strip(),
                        source_type=row.get("source_type", "poetry_collection").strip(),
                        raw_text_hash=hashlib.sha256((self.repo_root / f"data/raw/pg{gid}.txt").read_bytes()).hexdigest() if (self.repo_root / f"data/raw/pg{gid}.txt").exists() else "",
                        line_count=lines_count,
                        prepared_text_hash=text_hash,
                        preparation_code_hash=hashlib.sha256((self.repo_root / "scripts/02_prepare.py").read_bytes()).hexdigest(),
                    ))
        source_editions_df = pd.DataFrame([asdict(s) for s in source_editions])

        # 2. Tier 2, 3, 4: Canonical Works, Literary Units, and Unit Occurrences
        canonical_works: List[CanonicalWork] = []
        literary_units: List[LiteraryUnit] = []
        unit_occurrences: List[UnitOccurrence] = []
        registry_rows: List[Dict[str, Any]] = []

        seen_works = set()

        if s_path.exists():
            with s_path.open(encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                for idx, row in enumerate(reader, 1):
                    gid = str(row.get("pg_id", "")).strip()
                    title = row.get("poem_title", "").strip()
                    author_id = row.get("author_id", "").strip()
                    first_year = row.get("first_publication_year", "").strip()
                    start_l = int(row.get("start_line", 0))
                    end_l = int(row.get("end_line", 0))
                    line_c = max(0, end_l - start_l + 1)
                    
                    work_id = row.get("work_id", "").strip() or f"work_{gid}_{start_l:06d}"
                    parent_id = row.get("parent_unit_id", "").strip()
                    unit_t = row.get("unit_type", "independent_poem").strip()
                    book_t = row.get("book_title", "").strip()

                    # Register Work
                    if work_id not in seen_works:
                        seen_works.add(work_id)
                        canonical_works.append(CanonicalWork(
                            work_id=work_id,
                            gutenberg_id=gid,
                            canonical_title=title,
                            author_id=author_id,
                            first_publication_year=first_year,
                            work_type=unit_t,
                            book_title=book_t
                        ))

                    # Register Unit
                    unit_id = f"unit_{gid}_{start_l:06d}_{end_l:06d}"
                    literary_units.append(LiteraryUnit(
                        unit_id=unit_id,
                        work_id=work_id,
                        parent_unit_id=parent_id,
                        unit_type=unit_t,
                        unit_title=title,
                        segment_order=idx,
                        line_count=line_c
                    ))

                    # Register Occurrence
                    occ_id = f"PG{gid}-{start_l:06d}-{end_l:06d}"
                    unit_occurrences.append(UnitOccurrence(
                        occurrence_id=occ_id,
                        unit_id=unit_id,
                        source_edition_id=f"edition_pg_{gid}",
                        start_line=start_l,
                        end_line=end_l,
                        raw_sha256=source_span(b_dir / f"pg{gid}.txt", start_l, end_l)["source_span_sha256"],
                        word_count=len(source_span(b_dir / f"pg{gid}.txt", start_l, end_l)["source_text"].split()),
                        prepared_sha256=source_span(b_dir / f"pg{gid}.txt", start_l, end_l)["prepared_sha256"],
                        source_start_char=source_span(b_dir / f"pg{gid}.txt", start_l, end_l)["source_start_char"],
                        source_end_char=source_span(b_dir / f"pg{gid}.txt", start_l, end_l)["source_end_char"],
                    ))

                    registry_rows.append({
                        "book_id": gid,
                        "work_id": work_id,
                        "poem_id": occ_id,
                        "segment_id": unit_id if parent_id else "",
                        "unit_type": unit_t,
                        "parent_unit_id": parent_id,
                        "source_start_line": start_l,
                        "source_end_line": end_l,
                        "title": title,
                        "segment_count": 1,
                        "book_title": book_t,
                        "boundary_confidence": "reviewed" if row.get("verification_method") == "independent_source_review" else "unverified"
                    })

        canonical_works_df = pd.DataFrame([asdict(w) for w in canonical_works])
        literary_units_df = pd.DataFrame([asdict(u) for u in literary_units])
        unit_occurrences_df = pd.DataFrame([asdict(o) for o in unit_occurrences])
        poem_unit_registry_df = pd.DataFrame(registry_rows)

        # Export tables
        source_editions_df.to_csv(dest_dir / "source_editions.csv", index=False)
        canonical_works_df.to_csv(dest_dir / "canonical_works.csv", index=False)
        literary_units_df.to_csv(dest_dir / "literary_units.csv", index=False)
        unit_occurrences_df.to_csv(dest_dir / "unit_occurrences.csv", index=False)

        sample_dir = dest_dir / "registry"
        sample_dir.mkdir(parents=True, exist_ok=True)
        poem_unit_registry_df.to_csv(sample_dir / "poem_unit_registry.csv", index=False)
        try:
            poem_unit_registry_df.to_parquet(sample_dir / "poem_unit_registry.parquet", index=False)
        except Exception:
            pass

        return {
            "source_editions": source_editions_df,
            "canonical_works": canonical_works_df,
            "literary_units": literary_units_df,
            "unit_occurrences": unit_occurrences_df,
            "poem_unit_registry": poem_unit_registry_df,
        }


def build_provenance_hierarchy(repo_root: Optional[Path] = None) -> Dict[str, pd.DataFrame]:
    builder = ProvenanceBuilder(repo_root)
    return builder.build_hierarchy()
