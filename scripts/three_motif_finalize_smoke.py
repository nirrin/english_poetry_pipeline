#!/usr/bin/env python3
"""Validate saved 9-case smoke responses using the frozen protocol schema."""
import csv,json,statistics
from pathlib import Path
from validate_three_motif_annotation import validate_schema

ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'hidden_motifs/runs/three_motif_harmonization_final/02_protocol'
STAGE_A={'type':'object','additionalProperties':False,'required':['motif_presence','evidence_candidates','ambiguities','coverage_status'],'properties':{
 'motif_presence':{'enum':['Present','Absent','Uncertain']},'evidence_candidates':{'type':'array','items':{'type':'object','additionalProperties':False,'required':['segment_id','quote','role'],'properties':{'segment_id':{'type':'string'},'quote':{'type':'string'},'role':{'enum':['presence','ambiguity','theme','function','link']}}}},
 'ambiguities':{'type':'array','items':{'type':'string'}},'coverage_status':{'enum':['Complete','Context_limited','Partial','Unknown']}}}
STAGE_B=json.loads((P/'annotation_schema_v2.json').read_text())
rows=[]
for f in sorted((P/'schema_smoke_raw').glob('*.json')):
 x=json.loads(f.read_text()); rr={'case_id':f.stem,'family':f.stem.split('_',1)[1]}
 for stage,schema in [('a',STAGE_A),('b',STAGE_B)]:
  response=x['response_'+stage];rr[f'stage_{stage}_done_reason']=response.get('done_reason','')
  rr[f'stage_{stage}_prompt_eval_count']=response.get('prompt_eval_count','')
  rr[f'stage_{stage}_eval_count']=response.get('eval_count','')
  rr[f'stage_{stage}_seconds']=round((response.get('total_duration') or 0)/1e9,3)
  try:
   obj=json.loads(response.get('response',''));validate_schema(obj,schema);rr[f'stage_{stage}_schema_valid']=True;rr[f'stage_{stage}_validation_error']=''
  except Exception as e:rr[f'stage_{stage}_schema_valid']=False;rr[f'stage_{stage}_validation_error']=f'{type(e).__name__}:{e}'
 rr['verified_evidence_n']=len(x.get('verified_evidence',[]));rr['context_limit_reached']=any((rr[f'stage_{s}_prompt_eval_count'] or 0)>=16320 for s in ('a','b'))
 rows.append(rr)
out=P/'schema_smoke_results_postvalidated.csv'
with out.open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
totals=[r['stage_a_seconds']+r['stage_b_seconds'] for r in rows]
result={'cases':len(rows),'per_family':{fam:sum(r['family']==fam for r in rows) for fam in ('bells','flowers','birds')},'stage_a_schema_valid':sum(r['stage_a_schema_valid'] for r in rows),'stage_b_schema_valid':sum(r['stage_b_schema_valid'] for r in rows),'context_limit_cases':sum(r['context_limit_reached'] for r in rows),'case_wall_seconds_mean':round(statistics.mean(totals),2),'case_wall_seconds_median':round(statistics.median(totals),2),'case_wall_seconds_max':round(max(totals),2),'source':'independent post-validation of immutable raw responses; original smoke CSV reports validator import errors'}
(P/'schema_smoke_summary.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
