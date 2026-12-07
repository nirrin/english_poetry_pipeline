#!/usr/bin/env python3
"""Three exposed examples per family through the frozen two-stage schema."""
import hashlib,json,time,urllib.request
from pathlib import Path
import pandas as pd
R=Path(__file__).resolve().parents[1];P=R/'hidden_motifs/runs/three_motif_harmonization_final/02_protocol'
MODEL='qwen2.5:14b'
STAGE_A={'type':'object','additionalProperties':False,'required':['motif_presence','evidence_candidates','ambiguities','coverage_status'],'properties':{
 'motif_presence':{'enum':['Present','Absent','Uncertain']},
 'evidence_candidates':{'type':'array','items':{'type':'object','additionalProperties':False,'required':['segment_id','quote','role'],'properties':{'segment_id':{'type':'string'},'quote':{'type':'string'},'role':{'enum':['presence','ambiguity','theme','function','link']}}}},
 'ambiguities':{'type':'array','items':{'type':'string'}},'coverage_status':{'enum':['Complete','Context_limited','Partial','Unknown']}}}
def generate(prompt,schema):
 body={'model':MODEL,'prompt':prompt,'stream':False,'format':schema,'options':{'temperature':0,'seed':1798,'num_ctx':16384,'num_predict':1200}}
 req=urllib.request.Request('http://127.0.0.1:11434/api/generate',data=json.dumps(body,ensure_ascii=False).encode(),headers={'Content-Type':'application/json'},method='POST')
 t=time.time()
 with urllib.request.urlopen(req,timeout=900) as r:out=json.loads(r.read())
 return body,out,time.time()-t
def main():
 rawdir=P/'schema_smoke_raw';rawdir.mkdir(exist_ok=False)
 bird=pd.read_csv(R/'motif_expansion/05_contextual_pilot/pilot_blind.csv',keep_default_na=False)
 bkey=pd.read_csv(R/'motif_expansion/05_contextual_pilot/pilot_key.csv',keep_default_na=False).set_index('case_id').poem_id
 bird['poem_id']=bird.case_id.map(bkey)
 old=pd.read_csv(R/'hidden_motifs/runs/preflight_001/03_retrieval/contextual_validation/human_review_blind.csv',keep_default_na=False)
 old=old[old.family.isin(['bells','flowers'])][['poem_id','family','poem_text']]
 bird=bird[bird.family=='birds'][['case_id','poem_id','family','poem_text']]
 old['case_id']=old.poem_id.astype(str)
 allx=pd.concat([bird,old],ignore_index=True);allx['words']=allx.poem_text.str.split().str.len()
 seg=pd.read_parquet(R/'hidden_motifs/runs/preflight_001/04_segment_provenance/analysis_segments.parquet')
 segmap={pid:g.sort_values('start_char')[['segment_id','segment_text']].to_dict('records') for pid,g in seg.groupby('poem_id')}
 stagea=(P/'prompt_stage_a.txt').read_text();stageb=(P/'prompt_stage_b.txt').read_text();fullschema=json.loads((P/'annotation_schema_v2.json').read_text())
 results=[];counter=0
 for family in ['bells','flowers','birds']:
  cases=allx[allx.family==family].nsmallest(3,'words')
  if len(cases)<3:raise RuntimeError(f'Need three exposed smoke examples for {family}')
  for row in cases.itertuples():
   counter+=1;cid=f'SMOKE-{counter:02d}';segments=segmap[row.poem_id]
   segtext='\n'.join(f'<segment id="{x["segment_id"]}">{x["segment_text"]}</segment>' for x in segments)
   prompt=stagea+f'\n\nFocal family: {family}\n<poem>\n{row.poem_text}\n</poem>\n<segments>\n{segtext}\n</segments>\n'
   reqa,ra,ta=generate(prompt,STAGE_A)
   try:oa=json.loads(ra.get('response',''))
   except Exception:oa=None
   verified=[]
   if oa:
    for item in oa.get('evidence_candidates',[]):
     src=next((s for s in segments if s['segment_id']==item.get('segment_id')),None)
     q=item.get('quote','')
     if src and q and src['segment_text'].count(q)==1:
      verified.append({'evidence_id':f'E{len(verified)+1:02d}','segment_id':src['segment_id'],'quote':q,'role':item['role']})
   evidence_payload=json.dumps(verified,ensure_ascii=False)
   promptb=stageb+f'\n\nFocal family: {family}\nComplete poem:\n{row.poem_text}\nVerified evidence IDs and exact source spans:\n{evidence_payload}\n'
   reqb,rb,tb=generate(promptb,fullschema)
   try:
    ob=json.loads(rb.get('response',''))
    from jsonschema import validate
    validate(ob,fullschema);valid=True
   except Exception as e:ob=None;valid=False;err=type(e).__name__
   else:err=''
   results.append({'case_id':cid,'family':family,'stage_a_wall_seconds':round(ta,3),'stage_b_wall_seconds':round(tb,3),'stage_a_prompt_eval_count':ra.get('prompt_eval_count'),'stage_b_prompt_eval_count':rb.get('prompt_eval_count'),'stage_a_eval_count':ra.get('eval_count'),'stage_b_eval_count':rb.get('eval_count'),'stage_a_done_reason':ra.get('done_reason'),'stage_b_done_reason':rb.get('done_reason'),'stage_a_json_valid':oa is not None,'verified_evidence_count':len(verified),'stage_b_full_schema_valid':valid,'stage_b_validation_error':err})
   path=rawdir/f'{counter:02d}_{family}.json'
   with path.open('x') as f:json.dump({'source_case_id':row.case_id,'request_a':reqa,'response_a':ra,'verified_evidence':verified,'request_b':reqb,'response_b':rb,'validation':{'stage_b_full_schema_valid':valid,'error':err}},f,ensure_ascii=False,indent=2)
 pd.DataFrame(results).to_csv(P/'schema_smoke_results.csv',index=False)
 print(json.dumps({'cases':len(results),'stage_b_schema_valid':sum(x['stage_b_full_schema_valid'] for x in results),'mean_case_wall_seconds':round(sum(x['stage_a_wall_seconds']+x['stage_b_wall_seconds'] for x in results)/len(results),2),'mean_prompt_eval_tokens':round(sum((x['stage_a_prompt_eval_count'] or 0)+(x['stage_b_prompt_eval_count'] or 0) for x in results)/len(results))},indent=2))
if __name__=='__main__':main()
