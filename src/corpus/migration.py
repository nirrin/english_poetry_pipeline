"""Reconstruct legacy metadata without inventing independent verification."""
import csv
import json
import sys
from pathlib import Path
from src.corpus.integrity import source_span,completeness,region_type,sha256
from src.quality_gate import clean_poem_text
import re


def migrate_legacy(input_csv: Path,bodies: Path,out: Path):
    csv.field_size_limit(sys.maxsize)
    out.mkdir(parents=True,exist_ok=False)
    with input_csv.open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
    migrated=[];excluded=[];repairs=[];unmatched=[]
    for old in rows:
        row=dict(old);gid=str(row.get('gutenberg_id',row.get('pg_id','')))
        start,end=int(row['start_line']),int(row['end_line'])
        span=source_span(bodies/f'pg{gid}.txt',start,end)
        region=region_type(gid,start,end,span['prepared_sha256'])
        if region not in ('unknown','poem_body'):
            excluded.append(dict(canonical_poem_id=row.get('canonical_poem_id'),gutenberg_id=gid,
                poem_title=row['poem_title'],reason='typed_non_poem_source_region',region_type=region))
            continue
        complete=completeness(gid,row['poem_title'],start,end,span['prepared_sha256'])
        if complete['status']=='FAIL':
            new_start,new_end=complete['expected_start'],complete['expected_end']
            span=source_span(bodies/f'pg{gid}.txt',new_start,new_end)
            repairs.append(dict(canonical_poem_id=row.get('canonical_poem_id'),poem_title=row['poem_title'],
                old_start=start,old_end=end,new_start=new_start,new_end=new_end,old_text_sha256=sha256(row['poem_text'].encode())))
            row['start_line'],row['end_line']=str(new_start),str(new_end)
            row['legacy_occurrence_id']=row.get('occurrence_id','')
            row['occurrence_id']=f'PG{gid}-{new_start:06d}-{new_end:06d}'
        content=re.sub(r'\[Illustration(?::[^\]]*)?\]', '', span['source_text'], flags=re.I).strip('\n')
        reconstructed=re.sub(r'\n{3,}','\n\n',clean_poem_text(content))
        if complete['status']!='FAIL' and reconstructed!=row['poem_text']:
            unmatched.append(dict(canonical_poem_id=row.get('canonical_poem_id'),poem_title=row['poem_title'],reason='legacy_text_does_not_reconstruct'))
            continue
        row.update({k:str(v) for k,v in span.items() if k!='source_text'})
        row.update(poem_text=reconstructed,text_transform='clean_poem_text_v1',model_text_sha256=sha256(reconstructed.encode()),
            verification_method='legacy_review_claim',region_type=region,
            source_metadata_migration='reconstructed_not_independently_reviewed')
        # Old derived eligibility fields are not certifications for the corrected text.
        for flag in ('ready_A','ready_B','basic_ready','extraction_verified','is_complete','date_verified','canonical_date_verified'):
            row[flag]='false'
        row['boundary_verified']='false'
        migrated.append(row)
    fields=sorted(set().union(*(set(r) for r in migrated))) if migrated else ['canonical_poem_id']
    with (out/'reconstructed_review_candidates.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(migrated)
    result=dict(input_observations=len(rows),reconstructed_candidates=len(migrated),excluded_nonpoems=len(excluded),
        repaired_work_boundaries=repairs,unmatched_texts=unmatched,excluded=excluded,
        status='REVIEW_REQUIRED',instruction='Review completeness and date evidence, then rerun extraction, canonicalization, sampling, and fitting. Do not reuse stale text-derived eligibility or centroids.')
    (out/'migration_report.json').write_text(json.dumps(result,indent=2)+'\n')
    from src.run_registry import seal_artifacts
    seal_artifacts(out)
    return result
