#!/usr/bin/env python3
"""Three requests on already-used exposed/synthetic fixtures for minimal repair schemas."""
import base64,hashlib,json,os,time,urllib.request
from pathlib import Path
from jsonschema import Draft202012Validator
from v31_policy import make_alias_map,targeted_repair_schema
ROOT=Path(__file__).resolve().parent;MODEL='qwen2.5:14b';DIGEST='7cdf5a0187d5c58cc5d369b255592f7841d1c4696d45a8c8a9489440385b22f6'
def sha(b):return hashlib.sha256(b).hexdigest()
def cj(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def get(url):
 with urllib.request.urlopen(url,timeout=20) as r:return json.loads(r.read())
def post(body):
 req=urllib.request.Request('http://127.0.0.1:11434/api/generate',data=body,headers={'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=900) as r:return r.read()
def main():
 src={x['case_id']:x for x in (json.loads(l) for l in (ROOT/'smoke_cases_v31.jsonl').read_text().splitlines())};refs={x['case_id']:x for x in (json.loads(l) for l in (ROOT/'targeted_fixtures.jsonl').read_text().splitlines())}
 model=next((x for x in get('http://127.0.0.1:11434/api/tags').get('models',[]) if x.get('name')==MODEL or str(x.get('name','')).startswith(MODEL+':')),None)
 if not model or model.get('digest','').removeprefix('sha256:')!=DIGEST:raise SystemExit('model digest mismatch')
 code=(ROOT/'01_protocol/common_codebook_v2.md').read_text()+'\n\n'+(ROOT/'01_protocol/codebook_v3_addendum.md').read_text();template=(ROOT/'01_protocol/repair_prompt_template.txt').read_text();out=Path(os.environ.get('V31_TARGETED_SMOKE_OUTPUT',str(ROOT/'targeted_smoke_output')));out.mkdir(parents=True,exist_ok=True);results=[]
 for n,(cid,q) in enumerate(refs.items(),1):
  c=src[cid];aliases=make_alias_map(q['verified_evidence_registry']);rev={v:k for k,v in aliases.items()};dimensions=q['requested_dimensions'];schema=targeted_repair_schema(dimensions,aliases)
  payload={'case_id':cid,'family':c['family'],'requested_dimensions':dimensions,'invalid_claim_ids':q.get('invalid_claim_ids',[]),'original_function_claims':q.get('original_function_claims',[]),
   'verified_evidence_registry':[{'evidence_alias':rev[e['evidence_id']],'quote':e['canonical_quote'],'segment_id':e['segment_id']} for e in q['verified_evidence_registry']],'whole_poem_text':c['poem_text']}
  prompt=template+'\n\n<POEM_AND_EVIDENCE_DATA>\n'+json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n</POEM_AND_EVIDENCE_DATA>'
  body={'model':MODEL,'system':code,'prompt':prompt,'stream':False,'format':schema,'options':{'temperature':0,'seed':1798,'num_ctx':16384,'num_predict':1200},'keep_alive':'30m'};rawreq=cj(body);t=time.monotonic();raw=post(rawreq);env=json.loads(raw);obj=json.loads(env.get('response',''));errors=[e.message for e in Draft202012Validator(schema).iter_errors(obj)]
  citations=obj.get('presence_evidence_aliases',[])+[a for f in obj.get('symbolic_functions',[]) for a in f.get('evidence_aliases',[])];unknown=sorted(set(citations)-set(aliases));rec={'case_id':cid,'fixture_type':q['fixture_type'],'schema_sha256':sha(cj(schema)),'request_sha256':sha(rawreq),'response_sha256':sha(raw),'schema_errors':errors,'unknown_aliases':unknown,'well_formed':env.get('done') is True and env.get('done_reason')=='stop' and not errors and not unknown,'prompt_eval_count':env.get('prompt_eval_count'),'wall_seconds':time.monotonic()-t,'parsed_output':obj,'alias_map':aliases}
  (out/f'{n:02d}_{cid}.json').write_text(json.dumps({'request_body_base64':base64.b64encode(rawreq).decode(),'response_body_base64':base64.b64encode(raw).decode(),'record':rec},ensure_ascii=False,indent=2)+'\n');results.append(rec)
 summary={'model_digest':DIGEST,'case_count':len(results),'all_targeted_schemas_valid':all(x['well_formed'] for x in results),'results':[{k:v for k,v in x.items() if k not in {'parsed_output','alias_map'}} for x in results]}
 (out/'targeted_smoke_summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
 if not summary['all_targeted_schemas_valid']:raise SystemExit('targeted repair schema smoke failed')
if __name__=='__main__':main()
