#!/usr/bin/env python3
"""Process pending books into isolated source-review packets using worker threads.

Packets contain evidence and proposals only. They never admit complete works,
change source rules, assign dates, or merge literary identities automatically.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor,as_completed
from collections import Counter
import json,re,sys
from pathlib import Path
from threading import Barrier,current_thread
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.corpus import cross_format,integrity,source_profiles
from src.corpus.cross_format import EditionHTML,propose_boundaries
from src.corpus.integrity import sha256
from src.corpus.rebuild import read_csv
from src.run_registry import seal_artifacts


def prepare_packet(gid,records,issues,bodies,html_cache,out,barrier=None):
    if barrier is not None:barrier.wait(timeout=60)
    started=perf_counter();book=out/f'pg{gid}';book.mkdir(exist_ok=False)
    source=bodies/f'pg{gid}.txt';html=html_cache/f'pg{gid}.html'
    source_bytes,html_bytes=source.read_bytes(),html.read_bytes()
    prepared_hash,html_hash=sha256(source_bytes),sha256(html_bytes)
    if any(row['prepared_sha256']!=prepared_hash for row in records):
        raise ValueError(f'Prepared source revision mismatch for PG{gid}')
    html_text=html_bytes.decode('utf-8-sig')
    identity=re.search(r'rel=["\']dcterms\.isFormatOf["\'][^>]*href=["\']https?://(?:www\.)?gutenberg\.org/ebooks/(\d+)',html_text,re.I)
    if identity is None or identity.group(1)!=gid:raise ValueError(f'HTML edition identity mismatch for PG{gid}')
    edition=EditionHTML(html_text);blocks=edition.blocks()
    proposals=propose_boundaries(gid,blocks,records,bodies)
    headings=[dict(tag=edition.elements[i].tag,title=edition.text(edition.elements[i]).strip(),
        html_line=edition.elements[i].source_line) for i in edition.headings]
    lines=source_bytes.decode('utf-8').splitlines()
    markers=[dict(line=n,text=line) for n,line in enumerate(lines,1) if re.fullmatch(r'\s*[IVXLCDM]+\.\s*',line)]
    html_markers=[dict(html_line=e.source_line,text=edition.text(e).strip()) for e in edition.elements
        if not e.blocked and e.tag in ('p','h1','h2','h3','h4','h5','h6') and re.fullmatch(r'[IVXLCDM]+\.',edition.text(e).strip())]
    metadata_hints=[dict(line=n,text=line) for n,line in enumerate(lines,1)
        if re.search(r'\b(?:TRANSLATIONS?|IMITATIONS?|FRAGMENT|PREFACE|CONTENTS|FOOTNOTES)\b',line)]
    (book/'prepared_source.txt').write_bytes(source_bytes);(book/'frozen_edition.html').write_bytes(html_bytes)
    (book/'heading_inventory.json').write_text(json.dumps(headings,indent=2,ensure_ascii=False)+'\n')
    (book/'source_unit_proposals.json').write_text(json.dumps(proposals,indent=2,ensure_ascii=False)+'\n')
    (book/'legacy_review_actions.json').write_text(json.dumps(issues,indent=2,ensure_ascii=False)+'\n')
    (book/'numbering_and_metadata_hints.json').write_text(json.dumps(dict(source_number_markers=markers,html_number_markers=html_markers,
        same_numeric_marker_sequence=[x['text'].strip() for x in markers]==[x['text'] for x in html_markers],
        metadata_hints=metadata_hints,hints_are_not_judgments=True),indent=2,ensure_ascii=False)+'\n')
    summary=dict(gutenberg_id=gid,thread=current_thread().name,legacy_observations=len(records),pending_review_records=len(issues),
        full_source_span_proposals=len(proposals),heading_tags=dict(Counter(h['tag'] for h in headings)),
        prepared_sha256=prepared_hash,html_sha256=html_hash,elapsed_seconds=round(perf_counter()-started,6),
        status='SOURCE_REVIEW_PACKET',complete_works_admitted=0,dates_certified=0,human_reviews=0,
        instruction='Review printed hierarchy, whole-work boundaries, fragments, translations and apparatus before accepting any proposal.')
    (book/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');seal_artifacts(book)
    return summary


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,required=True);p.add_argument('--queue',type=Path,required=True)
    p.add_argument('--books',nargs='+',required=True);p.add_argument('--workers',type=int,default=6)
    p.add_argument('--bodies',type=Path,default=Path('data/prepared/bodies'))
    p.add_argument('--html-cache',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if a.workers<1:p.error('--workers must be positive')
    if len(set(a.books))!=len(a.books) or not all(g.isdigit() for g in a.books):p.error('--books must be distinct Gutenberg IDs')
    records=read_csv(a.input);queue=json.loads(a.queue.read_text())
    grouped={gid:[r for r in records if r['gutenberg_id']==gid] for gid in a.books}
    if any(not rows for rows in grouped.values()):p.error('Every selected book must occur in the input corpus')
    a.out.mkdir(parents=True,exist_ok=False)
    code=[Path(__file__),Path(cross_format.__file__),Path(integrity.__file__),Path(source_profiles.__file__),integrity.RULES,source_profiles.PROFILES]
    snapshots={path:path.read_bytes() for path in code}
    frozen=a.out/'code';frozen.mkdir()
    for path,data in snapshots.items():(frozen/path.name).write_bytes(data)
    started=perf_counter();results=[];initial=min(a.workers,len(a.books));barrier=Barrier(initial)
    with (a.out/'progress.jsonl').open('w') as progress,ThreadPoolExecutor(max_workers=a.workers,thread_name_prefix='source-review') as pool:
        jobs={pool.submit(prepare_packet,gid,grouped[gid],[q for q in queue if q['gutenberg_id']==gid],a.bodies,a.html_cache,a.out,
            barrier if i<initial else None):gid for i,gid in enumerate(a.books)}
        for future in as_completed(jobs):
            result=future.result();results.append(result);progress.write(json.dumps(result)+'\n');progress.flush()
            print(f"Prepared PG{result['gutenberg_id']} [{result['thread']}]: {result['full_source_span_proposals']} source proposals",flush=True)
    if any(path.read_bytes()!=data for path,data in snapshots.items()):raise RuntimeError('Source-review implementation/evidence changed during processing')
    summary=dict(workers_requested=a.workers,threads_observed=sorted({r['thread'] for r in results}),books_processed=len(results),
        books=sorted(results,key=lambda r:int(r['gutenberg_id'])),elapsed_seconds=round(perf_counter()-started,6),
        input_sha256=sha256(a.input.read_bytes()),queue_sha256=sha256(a.queue.read_bytes()),
        code_hashes={path.name:sha256(data) for path,data in snapshots.items()},
        complete_works_admitted=0,dates_certified=0,human_reviews=0,status='SOURCE_REVIEW_REQUIRED')
    (a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');seal_artifacts(a.out);print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
