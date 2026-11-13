#!/usr/bin/env python3
"""Build UNVERIFIED poem span drafts from Gutenberg text headings.

Convenience only. The rows are never safe to extract until a human corrects
line limits, title, poet, genre, bibliographic dates and sets boundary_verified.
"""
import argparse,csv
from collections import defaultdict
from pathlib import Path

FIELDS=['pg_id','start_line','end_line','poem_title','poet','author_id','country','composition_year',
        'sequence_id','source_type','boundary_verified','is_complete','genre','is_translation',
        'first_publication_year','date_verified','source_edition_year','date_evidence','reviewer','boundary_notes']

def load(path):
    with open(path,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def main():
    p=argparse.ArgumentParser();p.add_argument('--prepared',required=True)
    p.add_argument('--manifest',required=True);p.add_argument('--out',required=True)
    a=p.parse_args();prep=Path(a.prepared)
    bypg=defaultdict(list)
    for r in load(prep/'heading_candidates.csv'):
        bypg[r['pg_id']].append(r)
    sources=load(a.manifest);rows=[]
    for source in sources:
        pg=source['pg_id'];path=prep/'bodies'/f'pg{pg}.txt'
        if not path.exists():continue
        lines=path.read_text(encoding='utf-8').split('\n'); headings=sorted(bypg[pg],key=lambda x:int(x['line']))
        author=source.get('author','')
        if '&' in author or ' and ' in author or ',' in author and 'Bront' in author:
            author=''  # joint-author volume: attribute each poem separately
        kind=source.get('source_type','')
        if headings:
            spans=[(int(h['line'])+1, int(headings[i+1]['line'])-1 if i+1<len(headings) else len(lines),h['heading'],
                   'UNVERIFIED HEADING-TO-HEADING PROPOSAL; REMOVE ALL INTRODUCTION/TOC/NOTES') for i,h in enumerate(headings)]
        else:
            spans=[(1,len(lines),source.get('title',''),
                'NO HEADING DETECTED; ENTIRE BODY IS ONLY A PROPOSAL, VERIFY CONTENT')]
        for start,end,title,note in spans:
            start=max(1,start);end=min(len(lines),end)
            while start<=end and not lines[start-1].strip():start+=1
            while end>=start and not lines[end-1].strip():end-=1
            if start>end:continue
            rows.append(dict(pg_id=pg,start_line=start,end_line=end,poem_title=title,
                poet=author,author_id='',country=source.get('country',''),composition_year='',sequence_id='',
                source_type=kind,boundary_verified='false',is_complete='false',
                genre='poetry',is_translation='',first_publication_year='',date_verified='false',
                source_edition_year='',date_evidence='',reviewer='',boundary_notes=note))
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
    print(f'Wrote {len(rows)} strictly UNVERIFIED span suggestions for {len({r["pg_id"] for r in rows})} source books')

if __name__=='__main__':main()
