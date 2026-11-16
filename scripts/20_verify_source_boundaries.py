#!/usr/bin/env python3
"""Cross-check the entire candidate corpus against frozen Gutenberg HTML headings.

Downloads only selected ebook files, serially with a two-second delay. This is
structural corroboration, not an independent human literary/date judgment.
"""
from __future__ import annotations
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import time
import urllib.request
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))


def fetch_html(rows,out):
    cache=out/'html';cache.mkdir(parents=True,exist_ok=True)
    log=out/'html_acquisition.jsonl'
    gids=sorted({str(r.get('gutenberg_id',r.get('pg_id',''))) for r in rows},key=int)
    for index,gid in enumerate(gids,1):
        path=cache/f'pg{gid}.html'
        if path.exists():
            print(f'{index}/{len(gids)} PG{gid} cached',flush=True);continue
        url=f'https://www.gutenberg.org/cache/epub/{gid}/pg{gid}-images.html'
        record=dict(gutenberg_id=gid,requested_url=url,retrieved_at=datetime.now(timezone.utc).isoformat())
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'PoetrySourceBoundaryAudit/0.6 (selected ebook edition verification)'})
            with urllib.request.urlopen(req,timeout=30) as response:
                data=response.read();record['resolved_url']=response.url
            if b'<html' not in data[:2000].lower() or b'PROJECT GUTENBERG' not in data.upper():
                raise ValueError('Response is not a recognized Gutenberg HTML ebook')
            path.write_bytes(data)
            record.update(status='downloaded',sha256=hashlib.sha256(data).hexdigest(),bytes=len(data))
        except Exception as exc:
            record.update(status='ERROR',reason=str(exc))
        with log.open('a') as f:f.write(json.dumps(record)+'\n')
        print(f'{index}/{len(gids)} PG{gid} {record["status"]}',flush=True)
        time.sleep(2)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,required=True)
    p.add_argument('--bodies',type=Path,default=Path('data/prepared/bodies'))
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--html-cache',type=Path)
    p.add_argument('--workers',type=int,default=1,help='Number of parallel book-audit threads (default: 1)')
    p.add_argument('--fetch-html',action='store_true')
    p.add_argument('--fetch-only',action='store_true')
    a=p.parse_args();csv.field_size_limit(sys.maxsize)
    if a.workers<1:p.error('--workers must be a positive integer')
    with a.input.open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
    a.out.mkdir(parents=True,exist_ok=True)
    if (a.out/'verification_summary.json').exists():
        raise FileExistsError('Verification results are frozen; choose a new output directory and reuse --html-cache')
    if a.fetch_html:fetch_html(rows,a.out)
    if a.fetch_only:return
    from src.corpus.cross_format import verify_corpus
    from shutil import copyfile
    snapshot=a.out/'input_snapshot.csv'
    if not snapshot.exists():copyfile(a.input,snapshot)
    elif snapshot.read_bytes()!=a.input.read_bytes():raise ValueError('An audit directory cannot change input snapshot')
    summary=verify_corpus(rows,a.bodies,a.out,a.html_cache,workers=a.workers)
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
