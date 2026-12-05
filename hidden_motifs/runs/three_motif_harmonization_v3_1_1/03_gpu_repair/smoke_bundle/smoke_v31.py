#!/usr/bin/env python3
"""Six-case structured-output compatibility smoke; reads only exposed fixture cases."""
import base64,csv,hashlib,json,time,urllib.request,os
from pathlib import Path
from jsonschema import Draft202012Validator
from v31_policy import make_alias_map,constrained_schema

ROOT=Path(__file__).resolve().parent
MODEL='qwen2.5:14b';DIGEST='7cdf5a0187d5c58cc5d369b255592f7841d1c4696d45a8c8a9489440385b22f6'
FAMILIES={'bells':{'bell_object','ringing_sound','bell_setting','Uncertain'},'flowers':{'botanical_flower','garden_setting','Uncertain'},'birds':{'avian_creature','avian_vocalization','flight','nesting','plumage','Uncertain'}}
def sha(b):return hashlib.sha256(b).hexdigest()
def cj(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def post(url,data):
 req=urllib.request.Request(url,data=data,headers={'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=900) as r:return r.read()
def get(url):
 with urllib.request.urlopen(url,timeout=20) as r:return json.loads(r.read())
def main():
 cases={x['case_id']:x for x in (json.loads(l) for l in (ROOT/'smoke_cases_v31.jsonl').read_text().splitlines() if l.strip())}
 code=(ROOT/'01_protocol/common_codebook_v2.md').read_text()+'\n\n'+(ROOT/'01_protocol/codebook_v3_addendum.md').read_text()
 prompt=(ROOT/'01_protocol/stage_b_prompt.txt').read_text();base=json.loads((ROOT/'01_protocol/stage_b_schema.json').read_text())
 tags=get('http://127.0.0.1:11434/api/tags');models=[x for x in tags.get('models',[]) if x.get('name')==MODEL or str(x.get('name','')).startswith(MODEL+':')]
 if not models or models[0].get('digest','').removeprefix('sha256:')!=DIGEST:raise SystemExit('pinned model digest check failed')
 out=Path(os.environ.get('V31_SMOKE_OUTPUT',str(ROOT/'smoke_output')));(out/'attempts').mkdir(parents=True,exist_ok=True);results=[];started=time.time()
 for i,c in enumerate(cases.values(),1):
  registry=c['verified_evidence_registry'];aliases=make_alias_map(registry);alias_to_id={a:eid for a,eid in aliases.items()};reverse={v:k for k,v in aliases.items()}
  schema=constrained_schema(base,c['family'],FAMILIES,aliases)
  payload={'case_id':c['case_id'],'family':c['family'],'technical_coverage':'Complete','model_reported_coverage':'Complete','evidence_selection_complete':bool(registry),
    'interpretive_scope':'Complete','verified_evidence_registry':[{'evidence_alias':reverse[e['evidence_id']],'segment_id':e['segment_id'],'quote':e['canonical_quote'],'start_char':e['start_char'],'end_char':e['end_char']} for e in registry],
    'whole_poem_text':c['poem_text']}
  rendered=prompt+'\n\n<POEM_AND_EVIDENCE_DATA>\n'+json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n</POEM_AND_EVIDENCE_DATA>'
  fmt=schema
  body={'model':MODEL,'system':code,'prompt':rendered,'stream':False,'format':fmt,'options':{'temperature':0,'seed':1798,'num_ctx':16384,'num_predict':2400},'keep_alive':'30m'}
  req=cj(body);t=time.monotonic()
  try:raw=post('http://127.0.0.1:11434/api/generate',req);wall=time.monotonic()-t;env=json.loads(raw);response=env.get('response','');parsed=json.loads(response);parse_error=None
  except Exception as ex:
   wall=time.monotonic()-t;raw=getattr(ex,'read',lambda:b'')();env={};parsed={};parse_error=type(ex).__name__+': '+str(ex)
  errors=[e.message for e in Draft202012Validator(schema).iter_errors(parsed)] if parsed else ['response_json_parse_failed']
  used=[]
  for k in ('presence_evidence_ids',):used += parsed.get(k,[])
  for k in ('literary_themes','symbolic_functions','motif_theme_links'):
   for q in parsed.get(k,[]):used += q.get('evidence_ids',[])
  dangling=sorted(set(used)-set(alias_to_id));restored=[alias_to_id[x] for x in used if x in alias_to_id]
  case={'case_id':c['case_id'],'family':c['family'],'fixture_type':c['fixture_type'],'bundle_case_sha256':sha(cj(c)),'parse_error':parse_error,
   'request_sha256':sha(req),'response_sha256':sha(raw),'schema_sha256':sha(cj(schema)),'alias_map':alias_to_id,
   'parsed_model_output':parsed,'schema_errors':errors,'unknown_aliases':dangling,'restored_evidence_ids':restored,
   'well_formed':env.get('done') is True and env.get('done_reason')=='stop' and not errors and not dangling,
   'no_function_returned':len(parsed.get('symbolic_functions',[]))==0,'prompt_eval_count':env.get('prompt_eval_count'),'eval_count':env.get('eval_count'),'wall_seconds':wall}
  (out/'attempts'/f'{i:02d}_{c["case_id"]}.json').write_text(json.dumps({'request_sha256':sha(req),'request_body_base64':base64.b64encode(req).decode(),'response_sha256':sha(raw),'response_body_base64':base64.b64encode(raw).decode(),'record':case},ensure_ascii=False,indent=2)+'\n')
  results.append(case)
 summary={'model':MODEL,'model_digest':DIGEST,'cases':len(results),'all_structured_outputs_valid':all(x['well_formed'] for x in results),
  'incidental_controls_no_function':{x['case_id']:x['no_function_returned'] for x in results if x['fixture_type']=='incidental_control'},
  'elapsed_seconds':time.time()-started,'results':[{k:v for k,v in x.items() if k not in {'parsed_model_output','alias_map','restored_evidence_ids'}} for x in results]}
 (out/'smoke_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps(summary,ensure_ascii=False,indent=2))
 if not summary['all_structured_outputs_valid']:raise SystemExit('structured output smoke failed')
 if not all(summary['incidental_controls_no_function'].values()):raise SystemExit('incidental synthetic control proposed a function; stop before repairs')
if __name__=='__main__':main()
