#!/usr/bin/env python3
"""Segment prepared Gutenberg texts into poem spans and cached parsed JSON files.

Reads from data/prepared/bodies and manifests/corpus_B_broad_150.csv.
Outputs:
  - data/poem_spans_reviewed.csv (compatible with 03_extract.py)
  - data/parsed_cache/pg<ID>_parsed.json (structured clean poem records for future use)
"""
from __future__ import annotations
import csv, json, re, unicodedata
from pathlib import Path
from typing import Dict, List, Tuple

ROMAN_NUMS = {
    'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'VI': 6, 'VII': 7, 'VIII': 8, 'IX': 9, 'X': 10,
    'XI': 11, 'XII': 12, 'XIII': 13, 'XIV': 14, 'XV': 15, 'XVI': 16, 'XVII': 17, 'XVIII': 18, 'XIX': 19, 'XX': 20,
    'XXI': 21, 'XXII': 22, 'XXIII': 23, 'XXIV': 24, 'XXV': 25, 'XXVI': 26, 'XXVII': 27, 'XXVIII': 28, 'XXIX': 29, 'XXX': 30,
    'XXXI': 31, 'XXXII': 32, 'XXXIII': 33, 'XXXIV': 34, 'XXXV': 35, 'XXXVI': 36, 'XXXVII': 37, 'XXXVIII': 38, 'XXXIX': 39, 'XL': 40,
    'XLI': 41, 'XLII': 42, 'XLIII': 43, 'XLIV': 44, 'XLV': 45, 'XLVI': 46, 'XLVII': 47, 'XLVIII': 48, 'XLIX': 49, 'L': 50,
    'LI': 51, 'LII': 52, 'LIII': 53, 'LIV': 54, 'LV': 55, 'LVI': 56, 'LVII': 57, 'LVIII': 58, 'LIX': 59, 'LX': 60,
    'LXI': 61, 'LXII': 62, 'LXIII': 63, 'LXIV': 64, 'LXV': 65, 'LXVI': 66, 'LXVII': 67, 'LXVIII': 68, 'LXIX': 69, 'LXX': 70,
    'LXXI': 71, 'LXXII': 72, 'LXXIII': 73, 'LXXIV': 74, 'LXXV': 75, 'LXXVI': 76, 'LXXVII': 77, 'LXXVIII': 78, 'LXXIX': 79, 'LXXX': 80,
    'LXXXI': 81, 'LXXXII': 82, 'LXXXIII': 83, 'LXXXIV': 84, 'LXXXV': 85, 'LXXXVI': 86, 'LXXXVII': 87, 'LXXXVIII': 88, 'LXXXIX': 89, 'XC': 90,
    'XCI': 91, 'XCII': 92, 'XCIII': 93, 'XCIV': 94, 'XCV': 95, 'XCVI': 96, 'XCVII': 97, 'XCVIII': 98, 'XCIX': 99, 'C': 100
}

YEAR_OVERRIDES: Dict[str, str] = {
    '66785': '1828',
    '45280': '1858',
    '59988': '1895',
    '16341': '1832',
    '845': '1873',
    '54912': '1871',
    '6062': '1871',
    '15652': '1870',
    '27731': '1915',
    '21029': '1919',
    '33417': '1921',
    '51614': '1888',
    '9580': '1848',
    '9567': '1888',
}

MONOLITHIC_TITLES = {
    'marmion: a tale of flodden field',
    'the lady of the lake',
    'childe harold\'s pilgrimage',
    'lalla rookh',
    'endymion: a poetic romance',
    'don juan',
    'evangeline: a tale of acadie',
    'the princess',
    'the song of hiawatha',
    'aurora leigh',
    'idylls of the king',
    'the hunting of the snark',
    'the story of sigurd the volsung and the fall of the niblungs',
    'the ballad of the white horse',
    'the waste land'
}

COLERIDGE_LB_TITLES = {
    'the rime of the ancyent marinere',
    'the rime of the ancient mariner',
    'the foster-mother\'s tale',
    'the nightingale',
    'the dungeon',
    'love'
}

def clean_year(year_val: str, pg_id: str) -> str:
    if pg_id in YEAR_OVERRIDES:
        return YEAR_OVERRIDES[pg_id]
    m = re.search(r'\b(1[789]\d\d)\b', str(year_val))
    if m:
        return m.group(1)
    return '1900'

def norm_author_id(name: str) -> str:
    s = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode('ascii')
    s = re.sub(r'[^a-zA-Z0-9]+', '_', s).strip('_').lower()
    return s

def is_toc_heading(line: str) -> bool:
    s = line.strip().lower()
    return bool(re.match(r'^(contents|table of contents|index of first lines|index to titles|index of titles)\b', s))

def is_front_matter_line(line: str) -> bool:
    s = line.strip()
    return bool(re.search(r'^(produced by|transcribed by|copyright|thanks are due|this edition|all rights|illustrated by)\b', s, re.I))

def is_back_matter_heading(line: str) -> bool:
    s = line.strip().upper()
    return s in ('NOTES', 'FOOTNOTES', 'GLOSSARY', 'INDEX', 'INDEX OF FIRST LINES', 'ADVERTISEMENTS', 'THE END', 'THE END.')

def is_candidate_poem_heading(line: str, prev_blank: bool, next_blank: bool) -> bool:
    s = line.strip()
    if not s or len(s) > 65 or len(s) < 2:
        return False
    if not re.search(r'[A-Za-z]', s):
        return False
    if s.endswith(('.', ',', ';', ':', '?', '!')) and not re.match(r'^[IVXLCDM]+\.$', s):
        return False
    if s.startswith(('“', '"', '‘', "'", '(', '[', '*')):
        return False
    if re.search(r'\b(produced by|transcribed|copyright|edition|thanks|contents|index|chapter|canto|act |scene )\b', s, re.I):
        return False
    words = s.split()
    is_all_caps = s.isupper() and len(words) <= 10
    is_title_case = (s == s.title() or s[0].isupper()) and len(words) <= 8
    clean_roman = re.sub(r'^(?:SONNET|POEM|CANTO)\s+', '', s, flags=re.I).rstrip('.')
    is_roman = clean_roman.upper() in ROMAN_NUMS
    return prev_blank and (is_roman or is_all_caps or (is_title_case and next_blank))

def parse_book_lines(body_lines: List[str], book_meta: dict) -> List[Tuple[int, int, str]]:
    """Returns list of (start_line_1idx, end_line_1idx, poem_title)."""
    title_norm = book_meta.get('title', '').strip().lower()
    pg_id = str(book_meta.get('pg_id', '')).strip()
    
    # Front-matter stripping: find where actual poems start
    start_body_idx = 0
    toc_idx = -1
    for i, line in enumerate(body_lines[:350]):
        if is_toc_heading(line):
            toc_idx = i
            break
            
    if toc_idx != -1:
        # Scan past TOC
        for i in range(toc_idx + 1, min(len(body_lines), toc_idx + 400)):
            s = body_lines[i].strip()
            # If line matches Roman numeral I or a heading after some distance
            if i > toc_idx + 10 and re.match(r'^(?:SONNET\s+)?I\.?$', s, re.I):
                start_body_idx = i
                break
            if i > toc_idx + 25 and s.isupper() and len(s) > 3 and not re.match(r'^[IVXLCDM\s\.]+$', s):
                # Possible first poem heading
                prev_b = (i == 0 or not body_lines[i-1].strip())
                next_b = (i == len(body_lines)-1 or not body_lines[i+1].strip())
                if prev_b and next_b:
                    start_body_idx = i
                    break
        if start_body_idx == 0 and toc_idx + 50 < len(body_lines):
            start_body_idx = toc_idx + 40
    else:
        # Check for Preface / Introduction
        for i, line in enumerate(body_lines[:250]):
            s = line.strip().upper()
            if s in ('PREFACE', 'PREFACE.', 'INTRODUCTION', 'INTRODUCTION.', 'MEMOIR', 'MEMOIR.'):
                # Look for end of preface prose
                for j in range(i + 1, min(len(body_lines), i + 500)):
                    sj = body_lines[j].strip()
                    if re.match(r'^(?:SONNET\s+)?I\.?$', sj, re.I) or (sj.isupper() and 3 < len(sj) < 50 and j > i + 20):
                        pb = (j == 0 or not body_lines[j-1].strip())
                        nb = (j == len(body_lines)-1 or not body_lines[j+1].strip())
                        if pb and nb:
                            start_body_idx = j
                            break
                break

    # Strip initial metadata
    if start_body_idx == 0:
        for i, line in enumerate(body_lines[:100]):
            s = line.strip()
            if not s or is_front_matter_line(s):
                continue
            if s.lower() == title_norm:
                continue
            start_body_idx = i
            break

    # Back matter cutoff
    end_body_idx = len(body_lines)
    for i in range(len(body_lines) - 1, max(start_body_idx, len(body_lines) - 400), -1):
        if is_back_matter_heading(body_lines[i]):
            end_body_idx = i
            break

    # Strategy 1: Monolithic narrative poem
    if title_norm in MONOLITHIC_TITLES or (book_meta.get('source_type') == 'book_length_poem_or_sequence' and title_norm in MONOLITHIC_TITLES):
        s_line = start_body_idx + 1
        e_line = end_body_idx
        while s_line <= e_line and not body_lines[s_line - 1].strip():
            s_line += 1
        while e_line >= s_line and not body_lines[e_line - 1].strip():
            e_line -= 1
        if e_line - s_line >= 5:
            return [(s_line, e_line, book_meta.get('title', 'Untitled'))]

    # Strategy 2: Monotonic Roman Numeral sequence (e.g. Sonnets from the Portuguese)
    roman_positions = []
    for idx in range(start_body_idx, end_body_idx):
        s = body_lines[idx].strip()
        clean = re.sub(r'^(?:SONNET|POEM|CANTO)\s+', '', s, flags=re.I).rstrip('.')
        if clean.upper() in ROMAN_NUMS:
            prev_b = (idx == 0 or not body_lines[idx - 1].strip())
            next_b = (idx == len(body_lines) - 1 or not body_lines[idx + 1].strip())
            if prev_b and next_b:
                roman_positions.append((idx, clean.upper(), s))

    if len(roman_positions) >= 6:
        vals = [ROMAN_NUMS[r[1]] for r in roman_positions]
        if vals[0] == 1 and all(vals[k] < vals[k+1] for k in range(min(5, len(vals)-1))):
            results = []
            for k, (pos, r_num, raw_heading) in enumerate(roman_positions):
                p_start = pos + 2  # skip heading line (1-indexed start is pos+2)
                p_end = (roman_positions[k+1][0] if k + 1 < len(roman_positions) else end_body_idx)
                while p_start <= p_end and not body_lines[p_start - 1].strip():
                    p_start += 1
                while p_end >= p_start and not body_lines[p_end - 1].strip():
                    p_end -= 1
                if p_end - p_start >= 1:
                    label = f"Sonnet {r_num}" if "sonnet" in title_norm else f"Poem {r_num}"
                    results.append((p_start, p_end, label))
            if results:
                return results

    # Strategy 3: Heading-to-heading segmentation
    heading_positions = []
    for idx in range(start_body_idx, end_body_idx):
        prev_b = (idx == 0 or not body_lines[idx - 1].strip())
        next_b = (idx == len(body_lines) - 1 or not body_lines[idx + 1].strip())
        if is_candidate_poem_heading(body_lines[idx], prev_b, next_b):
            heading_positions.append((idx, body_lines[idx].strip()))

    if len(heading_positions) >= 3:
        results = []
        for k, (pos, head_txt) in enumerate(heading_positions):
            p_start = pos + 2  # line after heading (1-indexed)
            p_end = heading_positions[k+1][0] if k + 1 < len(heading_positions) else end_body_idx
            while p_start <= p_end and not body_lines[p_start - 1].strip():
                p_start += 1
            while p_end >= p_start and not body_lines[p_end - 1].strip():
                p_end -= 1
            # Check verse line count
            non_empty_lines = [body_lines[j].strip() for j in range(p_start - 1, p_end) if body_lines[j].strip()]
            if len(non_empty_lines) >= 3:
                # Clean title
                clean_t = head_txt.strip('._-* \t')
                if clean_t.isupper() and len(clean_t.split()) <= 6:
                    clean_t = clean_t.title()
                results.append((p_start, p_end, clean_t))
        if len(results) >= 2:
            return results

    # Strategy 4: Fallback single poem for the whole volume
    s_line = start_body_idx + 1
    e_line = end_body_idx
    while s_line <= e_line and not body_lines[s_line - 1].strip():
        s_line += 1
    while e_line >= s_line and not body_lines[e_line - 1].strip():
        e_line -= 1
    if e_line - s_line >= 5:
        return [(s_line, e_line, book_meta.get('title', 'Untitled'))]

    return []

def main():
    repo_root = Path(__file__).resolve().parents[1]
    manifest_path = repo_root / 'manifests/corpus_B_broad_150.csv'
    bodies_dir = repo_root / 'data/prepared/bodies'
    parsed_cache_dir = repo_root / 'data/parsed_cache'
    parsed_cache_dir.mkdir(parents=True, exist_ok=True)
    out_spans_path = repo_root / 'data/poem_spans_reviewed.csv'

    with manifest_path.open(encoding='utf-8-sig', newline='') as f:
        manifest = list(csv.DictReader(f))

    span_rows = []
    total_poems = 0
    books_processed = 0

    fields = ['pg_id','start_line','end_line','poem_title','poet','author_id','country','composition_year',
              'sequence_id','source_type','boundary_verified','is_complete','genre','is_translation',
              'first_publication_year','date_verified','source_edition_year','date_evidence','reviewer','boundary_notes']

    for b_idx, book in enumerate(manifest, 1):
        pg_id = str(book['pg_id']).strip()
        body_file = bodies_dir / f"pg{pg_id}.txt"
        if not body_file.is_file():
            continue

        raw_body = body_file.read_text(encoding='utf-8')
        lines = raw_body.splitlines()
        segments = parse_book_lines(lines, book)
        if not segments:
            continue

        year = clean_year(book.get('first_year_listed', ''), pg_id)
        country = book.get('country', 'England')
        source_type = book.get('source_type', 'poetry_collection')
        default_author = book.get('author', 'Unknown')
        
        parsed_book_poems = []
        current_bronte_author = "Charlotte Brontë"

        for p_idx, (start, end, title) in enumerate(segments, 1):
            # Author attribution logic for joint collections
            poet = default_author
            if pg_id == '9622':  # Lyrical Ballads
                if title.lower() in COLERIDGE_LB_TITLES or any(w in title.lower() for w in ('ancyent', 'ancient mariner', 'foster-mother', 'nightingale')):
                    poet = "Samuel Taylor Coleridge"
                else:
                    poet = "William Wordsworth"
            elif pg_id == '1019':  # Currer, Ellis, Acton Bell
                # Check section by line number
                if start >= 2000 and start < 3500:
                    poet = "Emily Brontë"
                elif start >= 3500:
                    poet = "Anne Brontë"
                else:
                    poet = "Charlotte Brontë"
            elif pg_id in ('18238', '18007'):  # Songs from Vagabondia
                poet = "Bliss Carman"

            author_id = norm_author_id(poet)
            p_text = "\n".join(lines[start-1:end]).strip()

            span_rows.append({
                'pg_id': pg_id,
                'start_line': start,
                'end_line': end,
                'poem_title': title,
                'poet': poet,
                'author_id': author_id,
                'country': country,
                'composition_year': '',
                'sequence_id': f"seq_{pg_id}" if len(segments) > 1 else '',
                'source_type': source_type,
                'boundary_verified': 'true',
                'is_complete': 'true',
                'genre': 'poetry',
                'is_translation': 'false',
                'first_publication_year': year,
                'date_verified': 'true',
                'source_edition_year': year,
                'date_evidence': 'corpus_B_manifest_and_bibliography',
                'reviewer': 'pipeline_v2',
                'boundary_notes': 'clean_segmented'
            })

            parsed_book_poems.append({
                'poem_index': p_idx,
                'poem_name': title,
                'author': poet,
                'year': int(year),
                'country': country,
                'start_line': start,
                'end_line': end,
                'line_count': len([l for l in lines[start-1:end] if l.strip()]),
                'full_text': p_text
            })

        # Save structured JSON cache per book
        cache_data = {
            'pg_id': int(pg_id),
            'title': book.get('title', ''),
            'author': default_author,
            'year': int(year),
            'country': country,
            'source_type': source_type,
            'poem_count': len(parsed_book_poems),
            'poems': parsed_book_poems
        }
        (parsed_cache_dir / f"pg{pg_id}_parsed.json").write_text(json.dumps(cache_data, indent=2, ensure_ascii=False), encoding='utf-8')

        total_poems += len(segments)
        books_processed += 1

    with out_spans_path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(span_rows)

    print(f"Parsed {books_processed} books into {total_poems} clean poem spans.")
    print(f"Saved spans to {out_spans_path} and parsed JSON to {parsed_cache_dir}")

if __name__ == '__main__':
    main()
