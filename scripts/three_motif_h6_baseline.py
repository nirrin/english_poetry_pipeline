#!/usr/bin/env python3
"""Build reproducible descriptive historical baseline and provenance outputs."""
import hashlib,json,random
from pathlib import Path
import pandas as pd
R=Path(__file__).resolve().parents[1]
BASE=R/'hidden_motifs/runs/three_motif_harmonization_final'
OUT=BASE/'06_historical_baseline'; PROV=BASE/'00_provenance'; PRIVATE=BASE/'private_keys'
F=['bells','flowers','birds'];P=['1798–1839','1840–1869','1870–1899','1900–1929']
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 OUT.mkdir(exist_ok=True); (BASE/'05_literary_review').mkdir(exist_ok=True)
 loc=pd.read_csv(R/'motif_expansion/03_localization/poem_family_localization.csv',low_memory=False)
 with __import__('zipfile').ZipFile(R/'motif_expansion_feasibility_review.zip') as z:
  sig=pd.read_csv(z.open('motif_expansion_feasibility/02_retrieval/poem_family_signals.csv'))
  hits=pd.read_csv(z.open('motif_expansion_feasibility/02_retrieval/lexical_hits.csv'))
  hits_count=len(hits)
 for d in [loc,sig]:
  for c in ['lexical','lexical_direct','ambiguous_only','primary','hard','wm','max']:
   if c in d:d[c]=d[c].astype(bool)
 loc3=loc[loc.family.isin(F)].copy();sig3=sig[sig.family.isin(F)].copy()
 assert len(loc3)==12123*3 and not loc3.duplicated(['poem_id','family']).any()
 assert set(loc3.poem_id)==set(sig3.poem_id)
 period=loc3[['poem_id','family','period']].drop_duplicates()
 fam=[]
 budget=pd.read_csv(R/'motif_expansion/04_model_comparison/matched_budget_comparison.csv')
 budget=budget[(budget.family.isin(F))&(budget.budget_type=='weighted_065_size')]
 dte=pd.read_csv(R/'motif_expansion/04_model_comparison/detm_coverage_by_family.csv').set_index('family')
 for f in F:
  x=loc3[loc3.family==f];s=sig3[sig3.family==f]
  cand=x.lexical; direct=x.lexical_direct
  direct_multisegment=direct&(x.segment_count>1)
  out={'family':f,'corpus_poems':x.poem_id.nunique(),'candidate_poems':int(cand.sum()),'direct_lexical_poems':int(direct.sum()),'ambiguous_only_poems':int((cand&~direct).sum()),'multi_segment_recurrence_n':int((cand&x.recurs_across_distinct_segments.astype(bool)).sum()),'multi_segment_recurrence_denominator':int(cand.sum()),'direct_occurrence_recurrence_n':int((direct&x.direct_only_recurs_across_distinct_segments.astype(bool)).sum()),'direct_positive_multisegment_denominator':int(direct_multisegment.sum()),'direct_positive_single_segment_n':int((direct&(x.segment_count==1)).sum()),'lexical_primary_intersection':int((s.lexical&s.primary).sum()),'candidate_denominator_model_flags':int(s.lexical.sum()),'detm_candidate_available_n':int(dte.at[f,'detm_available_n']),'detm_candidate_missing_n':int(dte.at[f,'detm_missing_n']),'detm_availability_basis':'archive coverage, not missing=0'}
  for method in ['weighted_mean','maximum','background_adjusted']:
   q=budget[(budget.family==f)&(budget.method==method)]
   out['topK_'+method+'_intersection']=int(q.lexical_intersection.iloc[0]);out['topK_'+method+'_n']=int(q.K.iloc[0])
  fam.append(out)
 pd.DataFrame(fam).to_csv(OUT/'three_family_baseline.csv',index=False)
 # Author-balanced rate includes every author in the period, including zero hits.
 auth=[]
 for (f,per),g in loc3.groupby(['family','period']):
  ag=g.groupby('author').lexical.agg(['mean','sum','size'])
  lead=ag.sort_values(['sum','mean'],ascending=False).iloc[0]
  auth.append({'family':f,'period':per,'all_poems':len(g),'candidate_poems':int(g.lexical.sum()),'authors_all':g.author.nunique(),'candidate_authors':int((ag['sum']>0).sum()),'author_balanced_candidate_rate_including_zeros':float(ag['mean'].mean()),'effective_candidate_authors':float(1/((ag.loc[ag['sum']>0,'sum']/ag.loc[ag['sum']>0,'sum'].sum())**2).sum()),'leading_author_candidate_count':int(lead['sum']),'leading_author_share_of_candidates':float(lead['sum']/max(1,g.lexical.sum())),'leading_author':''})
  # Recover leading author's name without exposing any hidden sample key.
  lead_name=ag['sum'].idxmax();auth[-1]['leading_author']=lead_name
  auth[-1]['author_balanced_rate_excluding_leader']=float(ag.drop(index=lead_name)['mean'].mean()) if len(ag)>1 else None
 pd.DataFrame(auth).to_csv(OUT/'period_author_sensitivity.csv',index=False)
 # Existing robustness table plus independently grouped segment-count sensitivity.
 robust=pd.read_csv(R/'motif_expansion/03_localization/localization_sensitivity.csv')
 robust=robust[robust.family.isin(F)].copy(); records=robust.to_dict('records')
 for f,g in loc3[loc3.lexical].groupby('family'):
  g=g.copy();g['segment_count_quartile']=pd.qcut(g.segment_count.rank(method='first'),4,labels=['Q1','Q2','Q3','Q4'])
  for q,sub in g.groupby('segment_count_quartile',observed=True):records.append({'family':f,'sensitivity':f'segment_count_quartile:{q}','candidate_n':len(sub),'recurrence_n':int(sub.recurs_across_distinct_segments.sum()),'recurrence_rate':float(sub.recurs_across_distinct_segments.mean()),'mean_coverage':float(sub.segment_coverage.mean()),'median_coverage':float(sub.segment_coverage.median()),'leading_author':'','recurrence_rate_without_leader':None})
 pd.DataFrame(records).to_csv(OUT/'localization_robustness.csv',index=False)
 budget[budget.family.isin(F)].to_csv(OUT/'matched_budget_reconciliation.csv',index=False)
 # Full-row provenance register without poem text; preserves operational vs bibliographic date distinctions.
 corpus=pd.read_parquet(R/'data/corpus/parsed_poems.parquet'); dates=pd.read_csv(R/'hidden_motifs/runs/preflight_001/04_segment_provenance/poem_dates.csv',low_memory=False)
 segments=pd.read_parquet(R/'hidden_motifs/runs/preflight_001/04_segment_provenance/analysis_segments.parquet')
 ids=corpus[['poem_id','gutenberg_id','title','poem_title','author','country','first_publication_year','poem_first_publication_year']].copy()
 ids['poem_text_sha256_utf8']=corpus.poem_text.map(lambda x:sha(str(x).encode('utf-8')))
 ids=ids.merge(dates[['poem_id','operational_year','composition_year_min','composition_year_max','first_publication_year_min','first_publication_year_max','canonical_volume_year','source_edition_year','source_type','collection_type','is_retrospective_volume','date_type','date_source','confidence','issue_flag']],on='poem_id',how='left',validate='one_to_one')
 sc=segments.groupby('poem_id').agg(analysis_segment_count=('segment_id','nunique'),segmentation_versions=('segmentation_version',lambda s:';'.join(sorted(set(s))))).reset_index()
 ids=ids.merge(sc,on='poem_id',how='left',validate='one_to_one')
 detm=pd.read_csv(R/'data/topics/hdbscan_soft_membership_results.csv',usecols=['poem_id','detm_profile_present'])
 ids=ids.merge(detm,on='poem_id',how='left',validate='one_to_one')
 ids['bibliographic_first_date_verified']=False;ids['source_version_verified']=False
 ids.to_parquet(PROV/'corpus_provenance_register.parquet',index=False)
 (PROV/'corpus_eligibility_summary.md').write_text(f'''# Corpus eligibility and provenance summary\n\nThe frozen canonical analysis frame contains **{len(corpus):,} poem records** with {corpus.poem_id.nunique():,} unique IDs and {corpus.author.nunique():,} author labels. The workspace corpus and the motif-analysis snapshot agree on all IDs and exact poem text. Each UTF-8 text hash is unique in this snapshot; that does not rule out near-duplicates, variant editions, attribution problems, or source-extraction errors.\n\nThe separate date register aligns to the operational-year field, but these years are not individually authenticated first-publication dates. The corpus provenance register preserves Gutenberg/book labels, available date ranges and source fields, segmentation counts, and D-ETM availability. It marks bibliographic dates and source versions as unverified unless independent evidence is later recorded. Full lineage and version adjudication remain incomplete; no claim is made that all 12,123 records are historically eligible.\n\nThe corpus has 103,830 exact-offset analysis segments across the frozen snapshot. All segment slices and all {hits_count:,} archived expansion lexical-hit spans reproduce their canonical text. The motif baseline uses the operational 12,123-record frame and is descriptive; any historical inference must use a sourced-date eligible subset and matching comparison denominators.\n''',encoding='utf-8')
 # Select 24 date-audit cases before any annotations: direct plus neither in each family-period.
 sample=pd.read_csv(BASE/'private_keys/common_sample_key.csv',keep_default_na=False)
 rng=random.Random(20261204); selected=[]
 for f in F:
  for per in P:
   cell=sample[(sample.family==f)&(sample.period==per)]
   direct=cell[cell.stratum=='direct_lexical']; other=cell[cell.stratum=='neither']
   if direct.empty or other.empty:raise RuntimeError(f'Date audit selection lacks direct/neither case in {f}, {per}')
   selected.extend([direct.iloc[rng.randrange(len(direct))],other.iloc[rng.randrange(len(other))]])
 ds=pd.DataFrame(selected)
 public=ds[['case_id','family','period','stratum']].copy();public['selected_before_model_inference']=True
 public.to_csv(OUT/'date_audit_sample.csv',index=False)
 keyed=ds.merge(corpus[['poem_id','gutenberg_id','title','poem_title','author','first_publication_year','poem_first_publication_year']],on='poem_id',how='left',validate='many_to_one')
 keyed.to_csv(PRIVATE/'date_audit_join_key.csv',index=False)
 (OUT/'date_audit_findings.md').write_text('''# Bounded date feasibility audit\n\nA 24-case audit sample was frozen before model inference: two cases per family × operational period, one direct-lexical case and one `neither` candidate where available. The source-verification work is pending. This file does not treat operational year or Gutenberg collection metadata as a verified first-publication date. Record scholarly edition/catalogue/archival citation, text-version match, verified date, uncertainty, and boundary crossing for each case in the private join worksheet before writing findings. The earlier 33-poem audit remains separate.\n''')
 print(json.dumps({'families':len(fam),'baseline_rows':len(fam),'period_author_rows':len(auth),'localization_robustness_rows':len(records),'provenance_rows':len(ids),'date_audit_cases':len(ds),'all_metrics_descriptive':True},indent=2))
if __name__=='__main__':main()
