#!/usr/bin/env python3
"""Prepare Gutenberg plain text for span annotation; NEVER assert headings are poems.

Input: raw/pg<id>.txt; output bodies/pg<id>.txt, numbered/pg<id>.txt,
heading_candidates.csv, preparation_audit.csv.

Line numbers in span annotations refer to bodies/pg<ID>.txt (1-indexed,
inclusive). The body is not language-normalized or flattened.
"""
from __future__ import annotations
import argparse, csv, re
from pathlib import Path

START = re.compile(r'^\s*\*{0,3}\s*START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK', re.I)
END = re.compile(r'^\s*\*{0,3}\s*END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK', re.I)


def decode(raw: bytes):
    for enc in ('utf-8-sig', 'utf-8', 'cp1252'):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            pass
    return raw.decode('utf-8', errors='replace'), 'utf-8-replacement'


def probable_heading(lines, idx):
    stripped = lines[idx].strip()
    if not stripped or len(stripped) > 85 or len(stripped) < 3:
        return False
    if not re.search('[A-Za-z]', stripped):
        return False
    if re.fullmatch(r'[IVXLCDM]+[.\-]?', stripped, re.I):
        return False
    if stripped.startswith(('*', '[', '(', 'Copyright', 'http')):
        return False
    # Loose heuristics for REVIEW, not automatic segmentation.
    prev_blank = idx == 0 or not lines[idx-1].strip()
    next_blank = idx == len(lines)-1 or not lines[idx+1].strip()
    cap = stripped.upper() == stripped and len(stripped.split()) <= 12
    title_case = stripped == stripped.title() and len(stripped.split()) <= 8
    return prev_blank and (cap or (title_case and next_blank))


def main():
    p=argparse.ArgumentParser(); p.add_argument('--raw', required=True)
    p.add_argument('--out', required=True); args=p.parse_args()
    raw_dir, out=Path(args.raw),Path(args.out)
    (out/'bodies').mkdir(parents=True,exist_ok=True)
    (out/'numbered').mkdir(parents=True,exist_ok=True)
    audits=[]; heads=[]
    paths=sorted(raw_dir.glob('pg*.txt'), key=lambda x:x.name)
    if not paths: raise SystemExit('No pg*.txt files found in --raw')
    for path in paths:
        m=re.fullmatch(r'pg(\d+)\.txt',path.name)
        if not m: continue
        pg=m.group(1)
        txt, encoding=decode(path.read_bytes())
        lines=txt.replace('\r\n','\n').replace('\r','\n').split('\n')
        starts=[i for i,line in enumerate(lines) if START.search(line)]
        ends=[i for i,line in enumerate(lines) if END.search(line)]
        if len(starts)!=1 or len(ends)!=1 or ends[0]<=starts[0]:
            audits.append(dict(pg_id=pg,status='quarantined_header_footer',encoding=encoding,
                               raw_lines=len(lines),body_lines='',suggested_headings=0,
                               note=f'starts={len(starts)} ends={len(ends)}'))
            continue
        body=lines[starts[0]+1:ends[0]]
        (out/'bodies'/f'pg{pg}.txt').write_text('\n'.join(body),encoding='utf-8')
        (out/'numbered'/f'pg{pg}.txt').write_text(
            '\n'.join(f'{i+1:06d} | {line}' for i,line in enumerate(body)),encoding='utf-8')
        n=0
        for ix in range(len(body)):
            if probable_heading(body,ix):
                n+=1
                heads.append(dict(pg_id=pg,line=ix+1,heading=body[ix].strip(),
                                  following=' '.join(x.strip() for x in body[ix+1:ix+4])[:170],
                                  role='unverified_candidate'))
        audits.append(dict(pg_id=pg,status='prepared_unverified_body',encoding=encoding,
                           raw_lines=len(lines),body_lines=len(body),suggested_headings=n,note=''))
    for filename,cols,rows in [
        ('preparation_audit.csv',['pg_id','status','encoding','raw_lines','body_lines','suggested_headings','note'],audits),
        ('heading_candidates.csv',['pg_id','line','heading','following','role'],heads)]:
        with (out/filename).open('w',newline='',encoding='utf-8-sig') as f:
            w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(rows)
    print(f'{sum(x["status"]=="prepared_unverified_body" for x in audits)}/{len(audits)} sources prepared; review numbered/ and heading_candidates.csv')

if __name__=='__main__':main()
