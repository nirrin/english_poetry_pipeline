"""Read-only corpus audit; writes only to a newly created run directory."""
import sys
import hashlib
import shutil
import csv
import json
from collections import Counter
from pathlib import Path
from src.corpus.integrity import audit_observation


def audit_corpus(input_csv: Path, bodies: Path, out: Path) -> dict:
    csv.field_size_limit(sys.maxsize)
    out.mkdir(parents=True, exist_ok=False)
    with input_csv.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    # Freeze every referenced prepared edition under its content identity.
    source_dir=out/'sources'; source_dir.mkdir()
    source_manifest=[]
    for gid in sorted({str(r.get('gutenberg_id',r.get('pg_id',''))) for r in rows}):
        path=bodies/f'pg{gid}.txt'
        if path.exists():
            data=path.read_bytes();digest=hashlib.sha256(data).hexdigest()
            (source_dir/f'{digest}.txt').write_bytes(data)
            source_manifest.append(dict(gutenberg_id=gid,prepared_sha256=digest,path=f'sources/{digest}.txt'))
    (out/'source_manifest.json').write_text(json.dumps(source_manifest,indent=2)+'\n')
    shutil.copyfile(input_csv,out/'input_snapshot.csv')
    raw_manifest=[]
    raw_dir=out/'raw_sources';raw_dir.mkdir()
    for source in source_manifest:
        raw=bodies.parent.parent/'raw'/f"pg{source['gutenberg_id']}.txt"
        if raw.exists():
            data=raw.read_bytes();digest=hashlib.sha256(data).hexdigest()
            (raw_dir/f'{digest}.txt').write_bytes(data)
            raw_manifest.append(dict(gutenberg_id=source['gutenberg_id'],raw_sha256=digest,path=f'raw_sources/{digest}.txt'))
    (out/'raw_source_manifest.json').write_text(json.dumps(raw_manifest,indent=2)+'\n')
    results = [audit_observation(row, bodies) for row in rows]
    (out / 'poem_completeness_audit.json').write_text(json.dumps(results, indent=2)+'\n')
    counts = Counter(r['status'] for r in results)
    summary = dict(observations=len(rows), status_counts=dict(counts),
                   eligible=sum(r['status']=='PASS' and r.get('reconstruction_status')=='PASS' for r in results),
                   historical_analysis_allowed=False,
                   reason='Independent completeness and thematic evidence must pass before publication.')
    (out / 'corpus_reconciliation.json').write_text(json.dumps(summary, indent=2)+'\n')
    with (out / 'source_review_queue.csv').open('w', newline='', encoding='utf-8') as f:
        fields=['canonical_poem_id','gutenberg_id','poem_title','status','reason','start_line','end_line','prepared_sha256']
        writer=csv.DictWriter(f, fieldnames=fields, extrasaction='ignore');writer.writeheader()
        writer.writerows(r for r in results if r['status']!='PASS')
    from src.run_registry import seal_artifacts
    seal_artifacts(out)
    return summary
