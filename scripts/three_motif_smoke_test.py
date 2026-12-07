#!/usr/bin/env python3
"""Run the plan's three-case-per-family exposed Ollama format/runtime smoke test."""
import hashlib, json, time, urllib.request
from pathlib import Path
import pandas as pd
R=Path(__file__).resolve().parents[1]
OUT=R/'hidden_motifs/runs/three_motif_harmonization_final/02_protocol'
MODEL='qwen2.5:14b'
SCHEMA={'type':'object','additionalProperties':False,'required':['motif_presence','evidence','coverage_status'],'properties':{
 'motif_presence':{'enum':['Present','Absent','Uncertain']},
 'evidence':{'type':'array','items':{'type':'object','additionalProperties':False,'required':['segment_id','quote','role'],'properties':{'segment_id':{'type':'string'},'quote':{'type':'string'},'role':{'enum':['presence','ambiguity','theme','function','link']}}}},
 'coverage_status':{'enum':['Complete','Context_limited','Partial','Unknown']}}}
def api(body):
 req=urllib.request.Request('http://127.0.0.1:11434/api/generate',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'},method='POST')
 with urllib.request.urlopen(req,timeout=900) as r:return json.loads(r.read())
def main():
 rawdir=OUT/'smoke_raw';rawdir.mkdir(exist_ok=False)
 bird=pd.read_csv(R/'motif_expansion/05_contextual_pilot/pilot_blind.csv',keep_default_na=False)
 bird=bird[bird.family=='birds'][['case_id','family','poem_text']]
 old=pd.read_csv(R/'hidden_motifs/runs/preflight_001/03_retrieval/contextual_validation/human_review_blind.csv',keep_default_na=False)
 old=old[old.family.isin(['bells','flowers'])][['poem_id','family','poem_text']].rename(columns={'poem_id':'case_id'})
 source=pd.concat([bird,old],ignore_index=True)
 chosen=[]
 for family in ['bells','flowers','birds']:
  g=source[source.family==family].copy();g['words']=g.poem_text.str.split().str.len();r=g.sort_values(['words','case_id']).iloc[0]
  chosen.append({'case_id':r.case_id,'family':family,'poem_text':r.poem_text})
 records=[];prompt_template=(OUT/'prompt_stage_a.txt').read_text()
 for i,row in enumerate(chosen,1):
  prompt=prompt_template+'\n\nFocal family: '+row['family']+'\nSegment ID: SMOKE_FULL\n\n<poem>\n'+row['poem_text']+'\n</poem>\n'
  request={'model':MODEL,'prompt':prompt,'stream':False,'format':SCHEMA,'options':{'temperature':0,'seed':1798,'num_ctx':16384,'num_predict':512}}
  t=time.time();resp=api(request);duration=time.time()-t
  try:obj=json.loads(resp.get('response',''));valid=all(k in obj for k in ['motif_presence','evidence','coverage_status'])
  except Exception:obj=None;valid=False
  rec={'case_id':row['case_id'],'family':row['family'],'request_sha256':hashlib.sha256(json.dumps(request,ensure_ascii=False,sort_keys=True).encode()).hexdigest(),'prompt_chars':len(prompt),'prompt_eval_count':resp.get('prompt_eval_count'),'eval_count':resp.get('eval_count'),'total_duration_ns':resp.get('total_duration'),'wall_seconds':round(duration,3),'done_reason':resp.get('done_reason'),'json_parse_valid':obj is not None,'schema_shape_valid':valid,'raw_response':resp.get('response','')}
  with (rawdir/f'{i:02d}_{row["family"]}.json').open('x') as f:json.dump({'request':request,'request_metadata':{k:v for k,v in rec.items() if k!='raw_response'},'raw_response':resp},f,ensure_ascii=False,indent=2)
  records.append(rec)
 pd.DataFrame([{k:v for k,v in r.items() if k!='raw_response'} for r in records]).to_csv(OUT/'smoke_test_results.csv',index=False)
 report=['# Model smoke test','',f'Model: `{MODEL}`','',f'Cases: {len(records)} exposed cases (one per principal family).','',f'Valid JSON/schema-shape responses: {sum(bool(r["schema_shape_valid"]) for r in records)}/{len(records)}.','', 'This is a runtime and structured-output check, not annotation validation or reliability evidence. See the raw request/response JSON files and results CSV.']
 (OUT/'smoke_test_report.md').write_text('\n'.join(report)+'\n')
 print(json.dumps({'cases':len(records),'schema_shape_valid':sum(bool(r['schema_shape_valid']) for r in records),'mean_wall_seconds':round(sum(r['wall_seconds'] for r in records)/len(records),2),'sum_eval_tokens':sum(r.get('eval_count') or 0 for r in records)},indent=2))
if __name__=='__main__':main()
