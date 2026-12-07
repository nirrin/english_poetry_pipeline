#!/usr/bin/env python3
"""Select a 40-row (20/family) targeted date audit, balanced over five periods."""
from pathlib import Path
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'hidden_motifs/runs/preflight_001'
OUT=RUN/'06_readiness'
OUT.mkdir(parents=True,exist_ok=True)
ov=pd.read_csv(RUN/'diagnostics/lexical_overlap_by_poem.csv')
dates=pd.read_csv(RUN/'04_segment_provenance/poem_dates.csv')
bins=[(1798,1836,'1798–1836'),(1837,1880,'1837–1880'),(1881,1900,'1881–1900'),(1901,1913,'1901–1913'),(1914,1929,'1914–1929')]
x=ov[ov.family.isin(['bells','flowers'])&ov.lexical.astype(bool)][['poem_id','family']].drop_duplicates().merge(dates,on='poem_id',validate='many_to_one')
x['year_mismatch']=x.canonical_volume_year.isna()|(x.operational_year!=x.canonical_volume_year)
x['risk_score']=x.is_retrospective_volume.fillna(False).astype('float').fillna(0)*3+x.year_mismatch.astype(int)*2+x.issue_flag.fillna('').str.contains('no matched|confirm',case=False).astype(int)
rows=[]
for fam in ('bells','flowers'):
 for lo,hi,label in bins:
  g=x[(x.family==fam)&x.operational_year.between(lo,hi)].copy()
  # Prioritize the known high-profile examples and then other retrospective or
  # mismatched records; prefer distinct authors within each period.
  priority_titles={'The Bells','The Raven','The City In The Sea','The City in the Sea','Tamerlane','The Daemon of the World'}
  g['targeted_example']=g.poem_title.isin(priority_titles)
  g=g.sort_values(['targeted_example','risk_score','author','poem_id'],ascending=[False,False,True,True]).drop_duplicates('author').head(4)
  for r in g.itertuples(index=False):
   pg=str(r.gutenberg_id) if pd.notna(r.gutenberg_id) and int(r.gutenberg_id)<900000 else ''
   rows.append({'poem_id':r.poem_id,'family':fam,'poem_title':r.poem_title,'author':r.author,
    'period':label,'current_year':int(r.operational_year),'composition_year':'','first_publication_year':'',
    'collection_publication_year':r.canonical_volume_year if pd.notna(r.canonical_volume_year) else '',
    'source_edition_year':r.source_edition_year if pd.notna(r.source_edition_year) else '',
    'gutenberg_id':r.gutenberg_id if pd.notna(r.gutenberg_id) else '',
    'date_source_url':f'https://www.gutenberg.org/ebooks/{pg}' if pg else '',
    'source_type':r.source_type,'collection_type':r.collection_type,
    'retrospective_volume':r.is_retrospective_volume if pd.notna(r.is_retrospective_volume) else '',
    'original_registry_confidence':r.confidence,'original_issue_flag':r.issue_flag,
    'audit_selection_reason':'cross-period targeted sample; emphasize retrospective collection or mismatch' if r.risk_score else 'cross-period coverage',
    'verified_source_and_evidence':'','corrected_period':'','period_change':'','audited_confidence':'Unknown',
    'auditor_note':'The local date registry does not provide a poem-level composition or first-publication date for this record.'})
out=pd.DataFrame(rows)
assert out.groupby('family').size().eq(20).all(),out.groupby('family').size()
out.to_csv(OUT/'targeted_date_audit.csv',index=False)
print(out.groupby(['family','period']).size().to_string())
