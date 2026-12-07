#!/usr/bin/env python3
"""Run/resume the locked Qwen three-family panel plus paired bird bridge.

Raw requests and responses are written per case and never overwritten. The
script does not emit any sampling key or author/title/date metadata in prompts.
"""
from __future__ import annotations
import base64,csv,hashlib,json,random,re,time,urllib.request
from datetime import datetime,timezone
from pathlib import Path
import pandas as pd
from validate_three_motif_annotation import validate_annotation, validate_schema, sanitize_annotation

R=Path(__file__).resolve().parents[1];BASE=R/'hidden_motifs/runs/three_motif_harmonization_final'
PROT=BASE/'02_protocol';MODEL='qwen2.5:14b';DIGEST='7cdf5a0187d5c58cc5d369b255592f7841d1c4696d45a8c8a9489440385b22f6'
NUM_CTX=16384;NUM_PREDICT=2000;SEED=1798;TIMEOUT=900
STAGE_A_SCHEMA={'type':'object','additionalProperties':False,'required':['motif_presence','evidence_candidates','ambiguities','coverage_status'],'properties':{
 'motif_presence':{'enum':['Present','Absent','Uncertain']},'evidence_candidates':{'type':'array','items':{'type':'object','additionalProperties':False,'required':['segment_id','quote','role'],'properties':{'segment_id':{'type':'string'},'quote':{'type':'string'},'role':{'enum':['presence','ambiguity','theme','function','link']}}}},'ambiguities':{'type':'array','items':{'type':'string'}},'coverage_status':{'enum':['Complete','Context_limited','Partial','Unknown']}}}
FULL_SCHEMA=json.loads((PROT/'annotation_schema_v2.json').read_text())
STAGE_A_PROMPT=(PROT/'prompt_stage_a.txt').read_text();STAGE_B_PROMPT=(PROT/'prompt_stage_b.txt').read_text()
def sha(x:bytes)->str:return hashlib.sha256(x).hexdigest()
SIGNATURE={'model_digest':DIGEST,'stage_a_sha256':sha((PROT/'prompt_stage_a.txt').read_bytes()),'stage_b_sha256':sha((PROT/'prompt_stage_b.txt').read_bytes()),'schema_sha256':sha((PROT/'annotation_schema_v2.json').read_bytes()),'sample_lock_sha256':sha((BASE/'03_common_panel/sample_lock.json').read_bytes())}
def windows(segments:list[dict],n:int=16):
 if len(segments)<=n:return [segments]
 out=[];i=0
 while i<len(segments):
  j=min(i+n,len(segments));out.append(segments[i:j])
  if j==len(segments):break
  i=j-1
 return out
def call(prompt:str,schema:dict,num_predict:int=NUM_PREDICT):
 body={'model':MODEL,'prompt':prompt,'stream':False,'format':schema,'options':{'temperature':0,'seed':SEED,'num_ctx':NUM_CTX,'num_predict':num_predict}}
 request_bytes=json.dumps(body,ensure_ascii=False).encode()
 req=urllib.request.Request('http://127.0.0.1:11434/api/generate',data=request_bytes,headers={'Content-Type':'application/json'},method='POST')
 start=time.time()
 with urllib.request.urlopen(req,timeout=TIMEOUT) as response:raw=response.read()
 parsed=json.loads(raw);parsed['_wire_capture']={'request_body_base64':base64.b64encode(request_bytes).decode(),'response_body_base64':base64.b64encode(raw).decode()}
 return body,parsed,time.time()-start
def parse(response):
 try:return json.loads(response.get('response','')),None
 except Exception as e:return None,type(e).__name__+':'+str(e)
def segment_prompt(family,segments):
 items='\n'.join(f'<segment id="{s["segment_id"]}">{s["segment_text"]}</segment>' for s in segments)
 return STAGE_A_PROMPT+f'\n\nFocal family: {family}\n<complete_poem_segments_in_source_order>\n{items}\n</complete_poem_segments_in_source_order>\n'
def verify_candidate(candidate,segments,poem_text):
 sid=str(candidate.get('segment_id',''));quote=candidate.get('quote','');role=candidate.get('role','')
 matches=[s for s in segments if str(s['segment_id'])==sid]
 if len(matches)!=1 or not isinstance(quote,str) or not quote:return {'status':'invalid_segment_or_empty','quote':quote,'segment_id':sid,'role':role}
 seg=matches[0];txt=seg['segment_text'];pos=[];start=0
 while True:
  i=txt.find(quote,start)
  if i<0:break
  pos.append((i,i+len(quote)));start=i+1
 if len(pos)==1:
  a,b=pos[0];ca=int(seg['start_char'])+a;cb=int(seg['start_char'])+b
  if poem_text[ca:cb]!=quote:return {'status':'canonical_slice_mismatch','quote':quote,'segment_id':sid,'role':role}
  return {'status':'exact_unique','quote':quote,'segment_id':sid,'role':role,'start':ca,'end':cb,'canonical_excerpt':poem_text[ca:cb]}
 if len(pos)>1:return {'status':'exact_ambiguous','quote':quote,'segment_id':sid,'role':role,'offset_candidates':pos}
 # Unique whitespace-only match preserves case, punctuation and words.
 pattern=r'\s+'.join(map(re.escape,quote.strip().split()))
 ms=list(re.finditer('(?=('+pattern+'))',txt))
 if len(ms)==1:
  a,b=ms[0].start(1),ms[0].end(1);ca=int(seg['start_char'])+a;cb=int(seg['start_char'])+b
  return {'status':'whitespace_unique','quote':quote,'segment_id':sid,'role':role,'start':ca,'end':cb,'canonical_excerpt':poem_text[ca:cb]}
 return {'status':'unmatched','quote':quote,'segment_id':sid,'role':role}
def stage_a_case(case,segments,poem_text):
 all_candidates=[];presences=[];errors=[];requests=[];responses=[];durations=[];tokens=[];windows_used=0
 queue=windows(segments,16)
 while queue:
  group=queue.pop(0);windows_used+=1;prompt=segment_prompt(case['family'],group)
  try:body,response,dt=call(prompt,STAGE_A_SCHEMA,768)
  except Exception as e:errors.append('runtime_error:'+type(e).__name__+':'+str(e));continue
  obj,parse_error=parse(response);requests.append(body);responses.append(response);durations.append(dt);tokens.append({'prompt':response.get('prompt_eval_count'),'eval':response.get('eval_count')})
  if response.get('done_reason') in ('length','max_tokens'):
   errors.append('output_truncated_stage_a');continue
  if (response.get('prompt_eval_count') or 0)>=NUM_CTX-64 and len(group)>1:
   mid=len(group)//2;queue=[group[:mid+1],group[mid:]]+queue;continue
  if (response.get('prompt_eval_count') or 0)>=NUM_CTX-64 and len(group)==1:
   errors.append('context_limited_single_segment:'+str(group[0]['segment_id']));continue
  if obj is not None:
   try:validate_schema(obj,STAGE_A_SCHEMA)
   except Exception as e:obj=None;parse_error='schema:'+str(e)
  if obj is None:
   # One bounded format repair on the same window only.
   repair=prompt+'\n\nYour previous response was not valid JSON under the required schema. Correct it once. Validation issue: '+str(parse_error)
   try:b2,r2,dt2=call(repair,STAGE_A_SCHEMA,768)
   except Exception as e:errors.append('repair_runtime_error:'+type(e).__name__);continue
   requests.append(b2);responses.append(r2);durations.append(dt2);tokens.append({'prompt':r2.get('prompt_eval_count'),'eval':r2.get('eval_count')});obj,parse_error=parse(r2)
   if obj is not None:
    try:validate_schema(obj,STAGE_A_SCHEMA)
    except Exception as e:obj=None
  if obj is None:errors.append('invalid_schema_after_repair');continue
  presences.append(obj['motif_presence'])
  for c in obj['evidence_candidates']:
   v=verify_candidate(c,group,poem_text);all_candidates.append(v)
 verified=[];seen=set()
 for x in all_candidates:
  if x['status'] not in ('exact_unique','whitespace_unique'):continue
  k=(x['segment_id'],x['start'],x['end'],x['role'])
  if k in seen:continue
  seen.add(k);x['evidence_id']=f'E{len(verified)+1:03d}';verified.append(x)
 if 'Present' in presences and any(x['role']=='presence' for x in verified):presence='Present'
 elif errors or any(x['status'] not in ('exact_unique','whitespace_unique') for x in all_candidates):presence='Uncertain'
 elif any(p=='Uncertain' for p in presences):presence='Uncertain'
 elif presences and all(p=='Absent' for p in presences):presence='Absent'
 else:presence='Uncertain'
 return {'presence':presence,'verified_evidence':verified,'all_candidate_audits':all_candidates,'errors':errors,'requests':requests,'responses':responses,'durations':durations,'tokens':tokens,'windows':windows_used,'coverage_complete':not errors}
def stage_b_case(case,segments,stage_a):
 evid=[{'evidence_id':x['evidence_id'],'segment_id':x['segment_id'],'quote':x['canonical_excerpt'],'role':x['role']} for x in stage_a['verified_evidence']]
 groups=windows(segments,16);queue=list(groups);local=[];requests=[];responses=[];durations=[];errors=[];tokens=[]
 gi=0
 while queue:
  group=queue.pop(0);gi+=1
  ids={s['segment_id'] for s in group};ge=[x for x in evid if x['segment_id'] in ids]
  prompt=STAGE_B_PROMPT+f'\n\nFocal family: {case["family"]}\nFocal-family presence from complete evidence pass: {stage_a["presence"]}\n<segments_in_source_order>\n'+'\n'.join(f'<segment id="{s["segment_id"]}">{s["segment_text"]}</segment>' for s in group)+'\n</segments_in_source_order>\nVerified evidence available to this window:\n'+json.dumps(ge,ensure_ascii=False)+'\nUse only evidence IDs listed above for claims.\n'
  try:body,response,dt=call(prompt,FULL_SCHEMA,NUM_PREDICT)
  except Exception as e:errors.append('runtime_error:'+type(e).__name__+':'+str(e));continue
  obj,err=parse(response);requests.append(body);responses.append(response);durations.append(dt);tokens.append({'prompt':response.get('prompt_eval_count'),'eval':response.get('eval_count')})
  if response.get('done_reason') in ('length','max_tokens'):
   errors.append('output_truncated_stage_b');continue
  if (response.get('prompt_eval_count') or 0)>=NUM_CTX-64:
   if len(group)>1:
    mid=len(group)//2;queue=[group[:mid+1],group[mid:]]+queue;continue
   errors.append('context_limited_stage_b_window_'+str(gi));continue
  if obj is not None:
   try:validate_schema(obj,FULL_SCHEMA)
   except Exception as e:obj=None;err='schema:'+str(e)
  if obj is None:
   try:
    repair=prompt+'\n\nRepair your previous output exactly once to satisfy the JSON Schema. Validation issue: '+str(err)
    b2,r2,dt2=call(repair,FULL_SCHEMA,NUM_PREDICT);requests.append(b2);responses.append(r2);durations.append(dt2);tokens.append({'prompt':r2.get('prompt_eval_count'),'eval':r2.get('eval_count')});obj,err=parse(r2)
    if obj is not None:validate_schema(obj,FULL_SCHEMA)
   except Exception as e:obj=None
  if obj is None:errors.append('invalid_schema_after_repair');continue
  obj['evidence']=[e for e in obj['evidence'] if e.get('evidence_id') in {x['evidence_id'] for x in ge}]
  local.append(obj)
 if not local:return {'annotation':None,'errors':errors or ['no_stage_b_windows_valid'],'requests':requests,'responses':responses,'durations':durations,'tokens':tokens,'window_count':len(groups)}
 if len(local)==1:
  annotation=local[0]
 else:
  # Synthesis remains within Stage B: merge window findings against all verified IDs.
  synthesis=STAGE_B_PROMPT+'\n\nSynthesize the following ordered local Stage B outputs for the complete poem. Keep all claims tied to the supplied verified evidence IDs. Set global extent/significance to Uncertain when local context cannot justify a whole-poem judgment. Do not infer absence from a missing window.\nFocal family: '+case['family']+'\nGlobal presence: '+stage_a['presence']+'\nAll verified evidence:\n'+json.dumps(evid,ensure_ascii=False)+'\nOrdered window annotations:\n'+json.dumps(local,ensure_ascii=False)+'\n'
  try:b,response,dt=call(synthesis,FULL_SCHEMA,NUM_PREDICT);requests.append(b);responses.append(response);durations.append(dt);tokens.append({'prompt':response.get('prompt_eval_count'),'eval':response.get('eval_count')});annotation,err=parse(response)
  except Exception as e:annotation=None;errors.append('synthesis_runtime_error:'+type(e).__name__)
  if annotation is not None:
   try:validate_schema(annotation,FULL_SCHEMA)
   except Exception as e:annotation=None;errors.append('synthesis_schema_error:'+str(e))
 if annotation is not None:
  annotation['motif_presence']=stage_a['presence']
  if not stage_a['coverage_complete']:annotation['coverage_status']='Context_limited'
 return {'annotation':annotation,'errors':errors,'requests':requests,'responses':responses,'durations':durations,'tokens':tokens,'window_count':len(groups)}
def main():
 common_dir=BASE/'03_common_panel';bridge_dir=BASE/'04_avian_bridge';common_raw=common_dir/'common_raw';bridge_raw=bridge_dir/'avian_bridge_raw'
 common_raw.mkdir(exist_ok=True);bridge_raw.mkdir(exist_ok=True)
 ck=pd.read_csv(BASE/'private_keys/common_sample_key.csv',keep_default_na=False)
 segment_meta=pd.read_parquet(R/'hidden_motifs/runs/preflight_001/04_segment_provenance/analysis_segments.parquet').set_index('segment_id')
 cp=pd.read_csv(common_dir/'common_panel_blind.csv',keep_default_na=False)
 cm=cp.set_index('case_id').to_dict('index')
 cases=[]
 for r in ck.itertuples():
  d=cm[r.case_id];ss=json.loads(d['analysis_segments_json'])
  for seg in ss:seg['start_char']=int(segment_meta.at[seg['segment_id'],'start_char'])
  cases.append({'case_id':r.case_id,'family':r.family,'poem_id':r.poem_id,'poem_text':d['poem_text'],'segments':ss,'run':'common'})
 bp=pd.read_csv(bridge_dir/'avian_bridge_blind.csv',keep_default_na=False)
 bkey=pd.read_csv(BASE/'private_keys/avian_bridge_key.csv',keep_default_na=False).set_index('case_id').poem_id.to_dict()
 for r in bp.itertuples():
  ss=json.loads(r.analysis_segments_json)
  for seg in ss:seg['start_char']=int(segment_meta.at[seg['segment_id'],'start_char'])
  cases.append({'case_id':r.case_id,'family':'birds','poem_id':bkey[r.case_id],'poem_text':r.poem_text,'segments':ss,'run':'bird_bridge'})
 random.Random(SEED).shuffle(cases)
 status=[];annotations=[];ledger=[];summary_start=time.time()
 for n,case in enumerate(cases,1):
  d=common_raw if case['run']=='common' else bridge_raw
  f=d/(case['case_id']+'.json')
  if f.exists():
   try:
    existing=json.loads(f.read_text())
    if existing.get('run_signature')!=SIGNATURE:raise RuntimeError(f'Existing case record has a different model/prompt/schema/sample signature: {f}')
    status.append(existing['case_status']);annotations.append(existing.get('annotation_record'))
    if existing.get('evidence_ledger'):ledger.extend(existing['evidence_ledger'])
    continue
   except Exception:raise RuntimeError(f'Existing case record is unreadable and will not be overwritten: {f}')
  start=time.time();a=stage_a_case(case,case['segments'],case['poem_text']);b=None;final=None;errs=list(a['errors'])
  if a['presence']=='Present' and not any(x['role']=='presence' for x in a['verified_evidence']):errs.append('positive_without_verified_presence_evidence')
  if not errs or (a['presence']=='Absent' and a['coverage_complete']):
   b=stage_b_case(case,case['segments'],a);errs.extend(b['errors']);final=b['annotation']
  validation=[];sanitization=[];model_annotation=None
  bounded_repair_attempted=False
  if final is not None:
   byid={x['evidence_id']:{'segment_id':x['segment_id'],'quote':x['canonical_excerpt'],'role':x['role']} for x in a['verified_evidence']}
   model_annotation=final
   validation=validate_annotation(final,evidence_by_id=byid)
   if validation:
    bounded_repair_attempted=True
    repair_prompt=b['requests'][-1]['prompt']+'\n\nA deterministic cross-field and evidence-ID validator rejected your previous JSON for these reasons: '+json.dumps(validation)+'\nPrevious JSON:\n'+json.dumps(final,ensure_ascii=False)+'\nCorrect only these schema-consistency or evidence-ID problems. Preserve the substantive interpretation wherever it remains valid. Use only the verified evidence IDs already listed in this request; if no supplied evidence supports a claim, remove that claim or mark it uncertain. Make one correction only.\n'
    try:
     rb,rr,rd=call(repair_prompt,FULL_SCHEMA,NUM_PREDICT);b['requests'].append(rb);b['responses'].append(rr);b['durations'].append(rd);b['tokens'].append({'prompt':rr.get('prompt_eval_count'),'eval':rr.get('eval_count')})
     repaired,repair_parse_error=parse(rr)
     if repaired is not None:
      validate_schema(repaired,FULL_SCHEMA);final=repaired;validation=validate_annotation(repaired,evidence_by_id=byid)
     else:validation=['repair_invalid_json:'+str(repair_parse_error)]
    except Exception as e:validation=['repair_failed:'+type(e).__name__+':'+str(e)]
   if final is not None:
    candidate, sanitization=sanitize_annotation(final,evidence_by_id=byid)
    validation=validate_annotation(candidate,evidence_by_id=byid)
    if not validation:final=candidate
    else:errs.extend(['post_admission_validation:'+e for e in validation]);final=None
   else:errs.extend(['bounded_repair_failed:'+e for e in validation])
  if any(e.startswith('runtime_error') or 'context_limited' in e for e in errs):case_status='context_limited' if any('context_limited' in e for e in errs) else 'runtime_error'
  elif any(e.startswith('invalid_schema') or 'schema_error' in e for e in errs):case_status='invalid_schema'
  elif final is None:case_status='quarantined'
  else:case_status='valid'
  duration=time.time()-start
  ev_ledger=[]
  for x in a['all_candidate_audits']:
   ev_ledger.append({'case_id':case['case_id'],'family':case['family'],'run':case['run'],'evidence_id':x.get('evidence_id',''),'segment_id':x.get('segment_id',''),'start':x.get('start',''),'end':x.get('end',''),'quote':x.get('quote',''),'canonical_excerpt':x.get('canonical_excerpt',''),'traceability_status':x['status'],'motif_relevance':'not_independently_assessed','interpretive_support':'model_proposal_only','reader_support':'not_assessed'})
  record={'case_id':case['case_id'],'family':case['family'],'run':case['run'],'prompt_version':'stage_a_v2.2+stage_b_v2.2','model_digest':DIGEST,'started_at_utc':datetime.now(timezone.utc).isoformat(),'run_signature':SIGNATURE,'case_status':case_status,'stage_a_presence':a['presence'],'coverage_complete':a['coverage_complete'],'stage_a_windows':a['windows'],'stage_b_windows':b.get('window_count',0) if b else 0,'valid_evidence_n':len(a['verified_evidence']),'bounded_crossfield_repair_attempted':bounded_repair_attempted,'sanitization_edits':sanitization,'errors':errs,'deterministic_validation_errors':validation,'duration_seconds':round(duration,3),'prompt_eval_tokens':sum(x.get('prompt') or 0 for x in (a['tokens']+(b['tokens'] if b else []))),'eval_tokens':sum(x.get('eval') or 0 for x in (a['tokens']+(b['tokens'] if b else []))),'model_annotation_before_admission':model_annotation,'annotation':final}
  payload={'run_signature':SIGNATURE,'request_bundle':{'stage_a':a['requests'],'stage_b':b['requests'] if b else []},'raw_response_bundle':{'stage_a':a['responses'],'stage_b':b['responses'] if b else []},'case_status':case_status,'annotation_record':record,'evidence_ledger':ev_ledger}
  with f.open('x') as out:json.dump(payload,out,ensure_ascii=False)
  status.append(record);annotations.append(record);ledger.extend(ev_ledger)
  print(json.dumps({'completed':n,'total':len(cases),'run':case['run'],'family':case['family'],'status':case_status,'elapsed_seconds':round(duration,1)}),flush=True)
 # Write aggregate deliverables from immutable per-case files in randomized run order.
 for run,dest in [('common',common_dir),('bird_bridge',bridge_dir)]:
  records=[];rows=[]
  rawdir=common_raw if run=='common' else bridge_raw
  for path in sorted(rawdir.glob('*.json')):
   x=json.loads(path.read_text());rec=x.get('annotation_record')
   if rec and rec['run']==run:
    rows.append(rec)
    if rec['annotation'] is not None:records.append(json.dumps({'case_id':rec['case_id'],'family':rec['family'],'status':rec['case_status'],'annotation':rec['annotation']},ensure_ascii=False))
  if run=='common':
   (dest/'common_case_status.csv').write_text(pd.DataFrame(rows).drop(columns=['annotation'],errors='ignore').to_csv(index=False))
   (dest/'common_annotations.jsonl').write_text('\n'.join(records)+'\n' if records else '')
   (dest/'common_evidence_ledger.csv').write_text(pd.DataFrame([z for path in sorted(rawdir.glob('*.json')) for z in json.loads(path.read_text()).get('evidence_ledger',[]) if z.get('run')==run]).to_csv(index=False))
   bundles=[json.loads(path.read_text()) for path in sorted(rawdir.glob('*.json'))]
   (dest/'common_requests.jsonl').write_text('\n'.join(json.dumps({'case_id':x['annotation_record']['case_id'],'request_bundle':x['request_bundle']},ensure_ascii=False) for x in bundles if x.get('annotation_record',{}).get('run')==run)+'\n')
   (dest/'common_raw.jsonl').write_text('\n'.join(json.dumps({'case_id':x['annotation_record']['case_id'],'raw_response_bundle':x['raw_response_bundle'],'case_status':x['case_status']},ensure_ascii=False) for x in bundles if x.get('annotation_record',{}).get('run')==run)+'\n')
  else:
   (dest/'avian_bridge_case_status.csv').write_text(pd.DataFrame(rows).drop(columns=['annotation'],errors='ignore').to_csv(index=False))
   (dest/'avian_bridge_annotations.jsonl').write_text('\n'.join(records)+'\n' if records else '')
   bundles=[json.loads(path.read_text()) for path in sorted(rawdir.glob('*.json'))]
   (dest/'avian_bridge_evidence_ledger.csv').write_text(pd.DataFrame([z for x in bundles for z in x.get('evidence_ledger',[]) if z.get('run')==run]).to_csv(index=False))
   (dest/'avian_bridge_requests.jsonl').write_text('\n'.join(json.dumps({'case_id':x['annotation_record']['case_id'],'request_bundle':x['request_bundle']},ensure_ascii=False) for x in bundles if x.get('annotation_record',{}).get('run')==run)+'\n')
   (dest/'avian_bridge_raw.jsonl').write_text('\n'.join(json.dumps({'case_id':x['annotation_record']['case_id'],'raw_response_bundle':x['raw_response_bundle'],'case_status':x['case_status']},ensure_ascii=False) for x in bundles if x.get('annotation_record',{}).get('run')==run)+'\n')
 common_rows=pd.read_csv(common_dir/'common_case_status.csv') if (common_dir/'common_case_status.csv').exists() else pd.DataFrame()
 bridge_rows=pd.read_csv(bridge_dir/'avian_bridge_case_status.csv') if (bridge_dir/'avian_bridge_case_status.csv').exists() else pd.DataFrame()
 manifest={'model':MODEL,'digest':DIGEST,'ollama_version':'0.40.20','temperature':0,'seed':SEED,'num_ctx':NUM_CTX,'num_predict':NUM_PREDICT,'timeout_seconds':TIMEOUT,'sample_lock_sha256':sha((common_dir/'sample_lock.json').read_bytes()),'prompt_stage_a_sha256':sha((PROT/'prompt_stage_a.txt').read_bytes()),'prompt_stage_b_sha256':sha((PROT/'prompt_stage_b.txt').read_bytes()),'schema_sha256':sha((PROT/'annotation_schema_v2.json').read_bytes()),'common_case_count':len(common_rows),'bird_bridge_case_count':len(bridge_rows),'common_status_counts':common_rows.case_status.value_counts().to_dict() if len(common_rows) else {},'bridge_status_counts':bridge_rows.case_status.value_counts().to_dict() if len(bridge_rows) else {},'outputs_are_model_proposals_not_human_labels':True,'total_wall_seconds':round(time.time()-summary_start,3)}
 (common_dir/'common_run_manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
 print(json.dumps({'common_status_counts':manifest['common_status_counts'],'bridge_status_counts':manifest['bridge_status_counts'],'wall_seconds':manifest['total_wall_seconds']},indent=2),flush=True)
if __name__=='__main__':main()
