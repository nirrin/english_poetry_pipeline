#!/usr/bin/env python3
"""One bounded Stage A + Stage B targeted repair per queued case; no hidden retries."""
from __future__ import annotations
import argparse,base64,csv,hashlib,json,os,time,urllib.request
from pathlib import Path
from jsonschema import Draft202012Validator
from v31_policy import make_alias_map,targeted_repair_schema

MODEL='qwen2.5:14b';DIGEST='7cdf5a0187d5c58cc5d369b255592f7841d1c4696d45a8c8a9489440385b22f6';SEED=1798;CTX=16384
FAMILIES={'bells':{'bell_object','ringing_sound','bell_setting','Uncertain'},'flowers':{'botanical_flower','garden_setting','Uncertain'},'birds':{'avian_creature','avian_vocalization','flight','nesting','plumage','Uncertain'}}
def sha(b):return hashlib.sha256(b).hexdigest()
def cj(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def atomic(path,obj):
 path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n');os.replace(tmp,path)
def post(url,body,timeout):
 req=urllib.request.Request(url,data=body,headers={'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=timeout) as r:return r.read()
def expected_hash(c):return sha(cj({k:c[k] for k in ('case_id','family','poem_text','segments')}))
def verify_candidate(cand,segments,text):
 sid=str(cand.get('segment_id',''));quote=cand.get('quote','');found=[s for s in segments if s['segment_id']==sid]
 row={'segment_id':sid,'model_quote':quote,'purpose_suggestions':cand.get('purpose_suggestions',[]),'subtypes':cand.get('subtypes',[]),'acoustic_statuses':cand.get('acoustic_statuses',[])}
 if len(found)!=1 or not isinstance(quote,str) or not quote.strip():return {**row,'traceability_status':'invalid_segment_or_empty_quote'}
 segment=found[0];local=segment['segment_text'];matches=[];pos=0
 while True:
  i=local.find(quote,pos)
  if i<0:break
  matches.append(i);pos=i+1
 if len(matches)==1:start,end=matches[0],matches[0]+len(quote);method='exact_unique'
 elif len(matches)>1:return {**row,'traceability_status':'exact_ambiguous'}
 else:
  import re
  pieces=quote.strip().split();matches=list(re.finditer(r'\s+'.join(map(re.escape,pieces)),local)) if pieces else []
  if len(matches)==1:start,end=matches[0].span();method='whitespace_unique'
  elif len(matches)>1:return {**row,'traceability_status':'whitespace_ambiguous'}
  else:
   if '/' not in quote:return {**row,'traceability_status':'unmatched'}
   parts=quote.split('/')
   if len(parts)<2 or not all(x.strip() for x in parts):return {**row,'traceability_status':'unmatched'}
   pattern=r'\s*\n\s*'.join(r'\s+'.join(map(re.escape,x.strip().split())) for x in parts);matches=list(re.finditer(pattern,local))
   if len(matches)!=1:return {**row,'traceability_status':'linebreak_slash_unmatched_or_ambiguous'}
   start,end=matches[0].span();method='linebreak_slash_unique'
 a=int(segment['start_char'])+start;b=int(segment['start_char'])+end;canonical=text[a:b]
 if not canonical or canonical!=local[start:end]:return {**row,'traceability_status':'canonical_slice_mismatch'}
 if method=='exact_unique' and canonical!=quote:return {**row,'traceability_status':'exact_quote_mismatch'}
 return {**row,'traceability_status':method,'start_char':a,'end_char':b,'canonical_quote':canonical,'parent_segment_id':segment.get('parent_segment_id',sid)}

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--bundle',type=Path,required=True);ap.add_argument('--base-url',default='http://127.0.0.1:11434');ap.add_argument('--workers',type=int,default=1);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--resume',action='store_true');ap.add_argument('--timeout',type=int,default=900);args=ap.parse_args()
 if args.workers!=1:raise SystemExit('protocol requires workers=1')
 bundle=args.bundle.resolve();out=args.out.resolve();queue=[json.loads(x) for x in (bundle/'repair_queue.jsonl').read_text().splitlines() if x.strip()]
 cases={x['case_id']:x for x in (json.loads(x) for x in (bundle/'repair_cases.jsonl').read_text().splitlines() if x.strip())}
 manifest_hash=sha((bundle/'SHA256SUMS').read_bytes()); code=(bundle/'01_protocol/common_codebook_v2.md').read_text()+'\n\n'+(bundle/'01_protocol/codebook_v3_addendum.md').read_text()
 pa=(bundle/'01_protocol/stage_a_prompt.txt').read_text();pb=(bundle/'01_protocol/repair_prompt_template.txt').read_text()
 sa=json.loads((bundle/'01_protocol/stage_a_schema.json').read_text())
 sig={'protocol':'three_motif_v3_1_bounded_repairs','model':MODEL,'model_digest':DIGEST,'temperature':0,'seed':SEED,'num_ctx':CTX,'workers':1,
      'codebook_sha256':sha(code.encode()),'stage_a_prompt_sha256':sha(pa.encode()),'targeted_repair_prompt_sha256':sha(pb.encode()),'stage_a_schema_sha256':sha(cj(sa)),'policy_module_sha256':sha((bundle/'v31_policy.py').read_bytes()),'bundle_manifest_sha256':manifest_hash,'max_substantive_requests_per_case':2,'technical_retries':0}
 prior_path=out/'run_manifest.json';done={}
 if args.resume:
  if not prior_path.exists():raise SystemExit('resume requested without existing run manifest')
  prior=json.loads(prior_path.read_text())
  if prior.get('protocol_signature')!=sig or prior.get('bundle_sha256')!=manifest_hash:raise SystemExit('resume refused: bundle or protocol signature changed')
  if (out/'repair_results.jsonl').exists():done={x['case_id']:x for x in (json.loads(x) for x in (out/'repair_results.jsonl').read_text().splitlines() if x.strip())}
 else:
  if out.exists() and any(out.iterdir()):raise SystemExit('output directory is non-empty; use --resume only with identical bundle/signature')
 out.mkdir(parents=True,exist_ok=True)
 tags=get(args.base_url.rstrip('/')+'/api/tags');found=[x for x in tags.get('models',[]) if x.get('name')==MODEL or str(x.get('name','')).startswith(MODEL+':')]
 if not found or found[0].get('digest','').removeprefix('sha256:')!=DIGEST:raise SystemExit('pinned model digest mismatch; refusing fallback')
 atomic(prior_path,{'protocol_signature':sig,'bundle_sha256':manifest_hash,'model_digest_observed':found[0].get('digest'),'base_url':args.base_url,'workers':1,'case_count':len(queue),'started_at_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'technical_retries':0})
 results=list(done.values());timings=[];all_attempt_files=[]
 for qi,q in enumerate(queue,1):
  cid=q['case_id']
  if cid in done:continue
  c=cases[cid]
  if expected_hash(c)!=q['input_sha256']:raise SystemExit(f'input hash mismatch for opaque case {cid}')
  if len(c['poem_text'])>12000:raise SystemExit(f'case {cid} exceeds frozen single-window repair cap; preserve partial')
  attempt_dir=out/'repair_attempts'/cid;attempt_dir.mkdir(parents=True,exist_ok=True);started=time.monotonic();items=[];status='unresolved';reason=''
  # Exactly one evidence-selection request over all source segments (single-window cap).
  scopes=[s['segment_id'] for s in c['segments']]
  apayload={'case_id':cid,'family':c['family'],'window_id':'w000','window_scope':scopes,'segments':c['segments']}
  abody={'model':MODEL,'system':code,'prompt':pa+'\n\n<POEM_AND_EVIDENCE_DATA>\n'+json.dumps(apayload,ensure_ascii=False,separators=(',',':'))+'\n</POEM_AND_EVIDENCE_DATA>','stream':False,'format':sa,'options':{'temperature':0,'seed':SEED,'num_ctx':CTX,'num_predict':1024},'keep_alive':'30m'}
  areq=cj(abody);at=time.monotonic()
  try:araw=post(args.base_url+'/api/generate',areq,args.timeout);aenv=json.loads(araw);aout=json.loads(aenv.get('response',''));aerr=[e.message for e in Draft202012Validator(sa).iter_errors(aout)];aerr += [] if aenv.get('done') is True and aenv.get('done_reason')=='stop' else ['incomplete_or_truncated_response']
  except Exception as e:araw=b'';aenv={};aout=None;aerr=['transport_or_parse_failure:'+type(e).__name__]
  awall=time.monotonic()-at;arow={'stage':'stage_a','scope':'w000','request_sha256':sha(areq),'response_sha256':sha(araw),'request_body_base64':base64.b64encode(areq).decode(),'response_body_base64':base64.b64encode(araw).decode(),'errors':aerr,'prompt_eval_count':aenv.get('prompt_eval_count'),'wall_seconds':awall,'source_case_sha256':q['input_sha256'],'parent_attempt_sha256':q.get('parent_attempt_sha256'),'queue_case_id':cid}
  if not aerr and (not isinstance(aenv.get('prompt_eval_count'),int) or aenv['prompt_eval_count']>CTX):aerr.append('actual_prompt_tokens_outside_num_ctx')
  arow['errors']=aerr;arow['status']='complete' if not aerr else 'failed'
  atomic(attempt_dir/'0001_stage_a.json',arow);all_attempt_files.append(attempt_dir/'0001_stage_a.json')
  if aerr:
   reason='stage_a_response_failed; no retry permitted'
   result={'case_id':cid,'status':'technical_failure','reason':reason,'requested_dimensions':q['requested_dimensions'],'input_sha256':q['input_sha256'],'attempts':[{'stage':'stage_a','request_sha256':arow['request_sha256'],'response_sha256':arow['response_sha256'],'errors':aerr}]}
  else:
   evidence=[]
   for idx,cand in enumerate(aout.get('evidence_candidates',[])):
    e=verify_candidate(cand,c['segments'],c['poem_text'])
    if e['traceability_status'] in {'exact_unique','whitespace_unique','linebreak_slash_unique'}:
     e['evidence_id']='E'+sha(f"{cid}\0{e['start_char']}\0{e['end_char']}\0{e['canonical_quote']}".encode())[:12].upper();e.update({'candidate_index':idx,'window_id':'w000','case_id':cid});evidence.append(e)
   evidence=list({(e['start_char'],e['end_char']):e for e in evidence}.values())
   aliases=make_alias_map(evidence);rev={v:k for k,v in aliases.items()};dynamic=targeted_repair_schema(q['requested_dimensions'],aliases)
   selection_complete=not aout.get('evidence_selection_incomplete',True)
   coverage_status=aout.get('coverage_status','Unknown')
   bpayload={'case_id':cid,'family':c['family'],'requested_dimensions':q['requested_dimensions'],'invalid_claim_ids':q.get('invalid_claim_ids',[]),'technical_coverage':'Complete','model_reported_coverage':coverage_status,'evidence_selection_complete':selection_complete,
     'interpretive_scope':'Complete','verified_evidence_registry':[{'evidence_id':rev[e['evidence_id']],'segment_id':e['segment_id'],'quote':e['canonical_quote'],'start_char':e['start_char'],'end_char':e['end_char']} for e in evidence],
     'local_window_observations':[{'window_id':'w000','window_presence':aout.get('window_presence'),'coverage_status':coverage_status,'evidence_selection_incomplete':aout.get('evidence_selection_incomplete')}],
     'original_function_claims':c.get('original_function_claims',[]) if 'symbolic_functions' in q['requested_dimensions'] else [],
     'whole_poem_text':c['poem_text']}
   bprompt=pb+'\n\n<POEM_AND_EVIDENCE_DATA>\n'+json.dumps(bpayload,ensure_ascii=False,separators=(',',':'))+'\n</POEM_AND_EVIDENCE_DATA>'
   bbody={'model':MODEL,'system':code,'prompt':bprompt,'stream':False,'format':dynamic,'options':{'temperature':0,'seed':SEED,'num_ctx':CTX,'num_predict':2400},'keep_alive':'30m'}
   breq=cj(bbody);bt=time.monotonic()
   try:braw=post(args.base_url+'/api/generate',breq,args.timeout);benv=json.loads(braw);bout=json.loads(benv.get('response',''));berr=[e.message for e in Draft202012Validator(dynamic).iter_errors(bout)];berr += [] if benv.get('done') is True and benv.get('done_reason')=='stop' else ['incomplete_or_truncated_response']
   except Exception as e:braw=b'';benv={};bout=None;berr=['transport_or_parse_failure:'+type(e).__name__]
   bwall=time.monotonic()-bt
   if not berr and (not isinstance(benv.get('prompt_eval_count'),int) or benv['prompt_eval_count']>CTX):berr.append('actual_prompt_tokens_outside_num_ctx')
   brow={'stage':'stage_b','scope':'synthesis','request_sha256':sha(breq),'response_sha256':sha(braw),'request_body_base64':base64.b64encode(breq).decode(),'response_body_base64':base64.b64encode(braw).decode(),'errors':berr,'prompt_eval_count':benv.get('prompt_eval_count'),'wall_seconds':bwall,'source_case_sha256':q['input_sha256'],'parent_attempt_sha256':q.get('parent_attempt_sha256'),'queue_case_id':cid,'protocol_signature':sig,'alias_map':aliases,'dynamic_schema_sha256':sha(cj(dynamic)),'status':'complete' if not berr else 'failed'}
   atomic(attempt_dir/'0002_stage_b.json',brow);all_attempt_files.append(attempt_dir/'0002_stage_b.json')
   if berr:result={'case_id':cid,'status':'unresolved','reason':'stage_b_response_failed; no retry permitted','requested_dimensions':q['requested_dimensions'],'input_sha256':q['input_sha256'],'stage_a':{'response':aout,'evidence_registry':evidence,'coverage_status':coverage_status,'selection_complete':selection_complete},'attempts':[{'stage':'stage_a','request_sha256':arow['request_sha256'],'response_sha256':arow['response_sha256']},{'stage':'stage_b','request_sha256':brow['request_sha256'],'response_sha256':brow['response_sha256'],'errors':berr}]}
   else:
    alias_to_id={a:eid for a,eid in aliases.items()}
    translated={'motif_presence':bout['motif_presence'],'presence_evidence_ids':[alias_to_id[x] for x in bout.get('presence_evidence_aliases',[]) if x in alias_to_id]}
    if 'symbolic_functions' in q['requested_dimensions']:
     translated['symbolic_functions']=[{**{k:v for k,v in f.items() if k!='evidence_aliases'},'evidence_ids':[alias_to_id[x] for x in f.get('evidence_aliases',[]) if x in alias_to_id]} for f in bout.get('symbolic_functions',[])]
     translated['function_status']=bout['function_assessment']
    result={'case_id':cid,'status':'complete','input_sha256':q['input_sha256'],'parent_attempt_sha256':q.get('parent_attempt_sha256'),'requested_dimensions':q['requested_dimensions'],'invalid_claim_ids':q.get('invalid_claim_ids',[]),
      'stage_a':{'response':aout,'evidence_registry':evidence,'coverage_status':coverage_status,'selection_complete':selection_complete},'alias_map':aliases,'annotation_aliases':bout,'annotation_raw':translated,'attempts':[{'stage':'stage_a','request_sha256':arow['request_sha256'],'response_sha256':arow['response_sha256'],'prompt_eval_count':arow['prompt_eval_count'],'wall_seconds':awall},{'stage':'stage_b','request_sha256':brow['request_sha256'],'response_sha256':brow['response_sha256'],'prompt_eval_count':brow['prompt_eval_count'],'wall_seconds':bwall}]}
  results=[x for x in results if x['case_id']!=cid]+[result]
  tmp=out/'repair_results.jsonl.tmp';tmp.write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in sorted(results,key=lambda x:x['case_id'])));os.replace(tmp,out/'repair_results.jsonl')
  timings.append({'case_id':cid,'status':result['status'],'request_count':len(result.get('attempts',[])),'stage_a_seconds':awall,'stage_b_seconds':result.get('attempts',[{},{}])[-1].get('wall_seconds',0) if len(result.get('attempts',[]))>1 else 0,'total_seconds':time.monotonic()-started})
  atomic(out/'checkpoint.json',{'bundle_sha256':manifest_hash,'protocol_signature':sig,'completed_case_ids':sorted(x['case_id'] for x in results),'updated_at_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})
 write_csv(out/'timing.csv',timings)
 write_csv(out/'repair_dispositions.csv',[{'case_id':x['case_id'],'status':x['status'],'requested_dimensions':json.dumps(x.get('requested_dimensions',[])),'reason':x.get('reason',''),'stage_a_evidence_count':len(x.get('stage_a',{}).get('evidence_registry',[])),'repair_request_count':len(x.get('attempts',[]))} for x in results])
 atomic(out/'run_manifest.json',{'protocol_signature':sig,'bundle_sha256':manifest_hash,'model_digest_observed':found[0].get('digest'),'hardware_check_required_outside_runner':True,'workers':1,'case_count':len(queue),'results_count':len(results),'completed_at_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'substantive_request_cap':2,'technical_retries':0,'request_sha256s':[a['request_sha256'] for x in results for a in x.get('attempts',[])]})
 checks=[]
 for p in sorted(x for x in out.rglob('*') if x.is_file() and x.name!='output_checksums.sha256'):checks.append(f'{sha(p.read_bytes())}  {p.relative_to(out).as_posix()}')
 (out/'output_checksums.sha256').write_text('\n'.join(checks)+'\n')
 print(json.dumps({'cases':len(results),'complete':sum(x['status']=='complete' for x in results),'unresolved':sum(x['status']!='complete' for x in results),'requests':sum(len(x.get('attempts',[])) for x in results),'output':str(out)},indent=2))
def get(url):
 with urllib.request.urlopen(url,timeout=20) as r:return json.loads(r.read())
def write_csv(p,rows):
 if not rows:return
 with p.open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
