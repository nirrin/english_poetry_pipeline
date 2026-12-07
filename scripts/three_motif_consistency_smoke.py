#!/usr/bin/env python3
"""Three-case exposed cross-field smoke for the harmonized Stage A/B protocol."""
import base64,hashlib,json,time,urllib.request
from pathlib import Path
import pandas as pd
from validate_three_motif_annotation import SCHEMA,validate_annotation,validate_schema,sanitize_annotation
from three_motif_run_harmonized import verify_candidate

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'hidden_motifs/runs/three_motif_harmonization_final'
P=BASE/'02_protocol';OUT=P/'consistency_smoke_v23_raw'
A_SCHEMA={'type':'object','additionalProperties':False,'required':['motif_presence','evidence_candidates','ambiguities','coverage_status'],'properties':{
 'motif_presence':{'enum':['Present','Absent','Uncertain']},'evidence_candidates':{'type':'array','items':{'type':'object','additionalProperties':False,'required':['segment_id','quote','role'],'properties':{'segment_id':{'type':'string'},'quote':{'type':'string'},'role':{'enum':['presence','ambiguity','theme','function','link']}}}},'ambiguities':{'type':'array','items':{'type':'string'}},'coverage_status':{'enum':['Complete','Context_limited','Partial','Unknown']}}}
def call(prompt,schema,num_predict):
 body={'model':'qwen2.5:14b','prompt':prompt,'stream':False,'format':schema,'options':{'temperature':0,'seed':1798,'num_ctx':16384,'num_predict':num_predict}}
 rb=json.dumps(body,ensure_ascii=False).encode();req=urllib.request.Request('http://127.0.0.1:11434/api/generate',data=rb,headers={'Content-Type':'application/json'},method='POST')
 t=time.time()
 with urllib.request.urlopen(req,timeout=900) as response:raw=response.read()
 obj=json.loads(raw);obj['_wire_capture']={'request_body_base64':base64.b64encode(rb).decode(),'response_body_base64':base64.b64encode(raw).decode()}
 return body,obj,time.time()-t
def main():
 OUT.mkdir(exist_ok=False)
 birds=pd.read_csv(ROOT/'motif_expansion/05_contextual_pilot/pilot_blind.csv',keep_default_na=False);birds=birds[birds.family=='birds'][['case_id','family','poem_text']]
 old=pd.read_csv(ROOT/'hidden_motifs/runs/preflight_001/03_retrieval/contextual_validation/human_review_blind.csv',keep_default_na=False);old=old[old.family.isin(['bells','flowers'])][['poem_id','family','poem_text']].rename(columns={'poem_id':'case_id'})
 data=pd.concat([birds,old],ignore_index=True);segments=pd.read_parquet(ROOT/'hidden_motifs/runs/preflight_001/04_segment_provenance/analysis_segments.parquet');sm={p:g.sort_values('start_char')[['segment_id','segment_text','start_char']].to_dict('records') for p,g in segments.groupby('poem_id')}
 # Match the same stable shortest exposed examples used in the first smoke.
 cases=[]
 for fam in ['bells','flowers','birds']:
  d=data[data.family==fam].copy();d['words']=d.poem_text.str.split().str.len();cases.append(d.sort_values(['words','case_id']).iloc[0])
 pa=(P/'prompt_stage_a.txt').read_text();pb=(P/'prompt_stage_b.txt').read_text();records=[]
 for i,row in enumerate(cases,1):
  pid=row.case_id
  if pid.startswith('P-'):
   key=pd.read_csv(ROOT/'motif_expansion/05_contextual_pilot/pilot_key.csv',keep_default_na=False).set_index('case_id').poem_id;pid=key.loc[pid]
  elif row.family in ['bells','flowers']:pid=row.case_id
  ss=sm[pid];segdata='\n'.join(f'<segment id="{x["segment_id"]}">{x["segment_text"]}</segment>' for x in ss)
  prompt_a=pa+f'\n\nFocal family: {row.family}\n<complete_poem_segments_in_source_order>\n{segdata}\n</complete_poem_segments_in_source_order>\n'
  req_a,res_a,ta=call(prompt_a,A_SCHEMA,768);a=json.loads(res_a['response']);validate_schema(a,A_SCHEMA)
  (OUT/f'{i:02d}_{row.family}_stage_a.json').open('x').write(json.dumps({'request':req_a,'response':res_a},ensure_ascii=False,indent=2)+'\n')
  ev=[]
  for c in a['evidence_candidates']:
   verified=verify_candidate(c,ss,row.poem_text)
   if verified['status'] in ('exact_unique','whitespace_unique'):
    ev.append({'evidence_id':f'E{len(ev)+1:03d}','segment_id':verified['segment_id'],'quote':verified['canonical_excerpt'],'role':verified['role']})
  presence='Present' if a['motif_presence']=='Present' and any(e['role']=='presence' for e in ev) else a['motif_presence']
  if a['motif_presence']=='Present' and presence!='Present':presence='Uncertain'
  prompt_b=pb+f'\n\nFocal family: {row.family}\nFocal-family presence from complete evidence pass: {presence}\n<segments_in_source_order>\n{segdata}\n</segments_in_source_order>\nVerified evidence IDs and exact source spans:\n'+json.dumps(ev,ensure_ascii=False)+'\nUse only evidence IDs listed above.\n'
  req_b,res_b,tb=call(prompt_b,SCHEMA,2000);b=json.loads(res_b['response']);schema_ok=True;errors=[];repaired=False
  (OUT/f'{i:02d}_{row.family}_stage_b_initial.json').open('x').write(json.dumps({'request':req_b,'response':res_b,'verified_evidence':ev},ensure_ascii=False,indent=2)+'\n')
  try:validate_schema(b,SCHEMA)
  except Exception as e:schema_ok=False;errors.append(f'schema:{e}')
  byid={e['evidence_id']:{'segment_id':e['segment_id'],'quote':e['quote'],'role':e['role']} for e in ev}
  if schema_ok:
   b['motif_presence']=presence;errors=validate_annotation(b,evidence_by_id=byid)
  if schema_ok and errors:
   repair_prompt=prompt_b+'\n\nA deterministic validator rejected your previous JSON for: '+json.dumps(errors)+'\nPrevious JSON:\n'+json.dumps(b,ensure_ascii=False)+'\nCorrect only the consistency/evidence-ID errors. Preserve valid interpretation. Use only evidence IDs supplied above; remove unsupported claims. Make one correction only.\n'
   rrq,rr,rt=call(repair_prompt,SCHEMA,2000);tb+=rt;repaired=True
   (OUT/f'{i:02d}_{row.family}_stage_b_repair.json').open('x').write(json.dumps({'request':rrq,'response':rr,'initial_validation_errors':errors},ensure_ascii=False,indent=2)+'\n')
   try:
    b=json.loads(rr['response']);validate_schema(b,SCHEMA);b['motif_presence']=presence;errors=validate_annotation(b,evidence_by_id=byid)
   except Exception as e:errors=[f'repair:{type(e).__name__}:{e}']
   res_b={'initial':res_b,'repair':rr};req_b={'initial':req_b,'repair':rrq}
  admitted=None;sanitization=[]
  if schema_ok:
   admitted,sanitization=sanitize_annotation(b,evidence_by_id=byid);errors=validate_annotation(admitted,evidence_by_id=byid)
  valid=schema_ok and not errors
  rec={'case_id':f'CONSISTENCY-SMOKE-{i:02d}','family':row.family,'stage_a_seconds':round(ta,3),'stage_b_seconds':round(tb,3),'stage_a_schema_valid':True,'stage_a_presence_claim_consistent':a['motif_presence']!='Present' or any(e['role']=='presence' for e in ev),'stage_b_schema_valid':schema_ok,'admitted_cross_field_valid':valid,'bounded_repair_attempted':repaired,'sanitization_edits':sanitization,'validation_errors':errors,'stage_a_presence':presence,'stage_a_evidence_n':len(ev),'prompt_stage_a_sha256':hashlib.sha256(pa.encode()).hexdigest(),'prompt_stage_b_sha256':hashlib.sha256(pb.encode()).hexdigest()}
  (OUT/f'{i:02d}_{row.family}.json').write_text(json.dumps({'case_summary':rec,'stage_a_request':req_a,'stage_a_response':res_a,'stage_b_request':req_b,'stage_b_response':res_b,'verified_evidence':ev,'admitted_annotation':admitted},ensure_ascii=False,indent=2)+'\n')
  records.append(rec);print(json.dumps(rec),flush=True)
 (P/'consistency_smoke_v23_results.json').write_text(json.dumps(records,indent=2)+'\n')
 print(json.dumps({'cases':len(records),'admitted_cross_field_valid':sum(r['admitted_cross_field_valid'] for r in records)},indent=2))
if __name__=='__main__':main()
