#!/usr/bin/env python3
"""Deterministically merge only explicitly queued dimensions from verified P5 results."""
from __future__ import annotations
import argparse,csv,hashlib,importlib.util,json,sys
from pathlib import Path

def readj(path): return [json.loads(x) for x in path.read_text(encoding='utf-8').splitlines() if x.strip()]
def sha(b): return hashlib.sha256(b).hexdigest()
def cj(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def writej(path,rows): path.write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in rows),encoding='utf-8')
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--root',type=Path,required=True);ap.add_argument('--gpu-output',type=Path,required=True);a=ap.parse_args()
 src=a.source.resolve();root=a.root.resolve();gpu=a.gpu_output.resolve()
 rp=src/'scripts/run_three_motif_v3.py';spec=importlib.util.spec_from_file_location('v3runner_merge',rp);v3=importlib.util.module_from_spec(spec);sys.modules[spec.name]=v3;spec.loader.exec_module(v3)
 cases={x['case_id']:x for x in (v3.prepare_case(z) for z in readj(src/'03_common/inputs/cases.jsonl'))}
 base={x['case_id']:x for x in readj(root/'02_offline/annotations_dimensionwise.jsonl')}
 queue={x['case_id']:x for x in readj(root/'02_offline/repair_queue.jsonl')}
 results={x['case_id']:x for x in readj(gpu/'repair_results.jsonl')}
 assert set(results)==set(queue) and set(base)==set(cases)
 final=[];trans=[];newreg=[];newledger=[];claim_rows=[];fatal=[]
 regrows=readj(root/'02_offline/evidence_registry_v31.jsonl')
 for cid,old in base.items():
  cur=json.loads(json.dumps(old));q=queue.get(cid);r=results.get(cid)
  before=old.get('presence',{}).get('value'); before_disp=old.get('presence',{}).get('disposition'); after=before; after_disp=before_disp; transition='unchanged'; added_ids=[]; new_functions=0; flags=[]
  if q and r:
   if r.get('status')!='complete': flags.append('repair_request_unresolved')
   else:
    dims=set(q.get('requested_dimensions',[])); aout=r.get('stage_a',{}).get('response') or {}; stagea_presence=aout.get('window_presence'); stageb=r.get('annotation_raw',{})
    raw_ids=stageb.get('presence_evidence_ids',[]) or []; evidence_by_id={}
    for e0 in r.get('stage_a',{}).get('evidence_registry',[]):
     cand={**e0,'quote':e0.get('canonical_quote',e0.get('model_quote',''))}
     checked=v3.verify_candidate(cand,cases[cid]['segments'],cases[cid]['poem_text'])
     if checked.get('traceability_status') not in {'exact_unique','whitespace_unique','linebreak_slash_unique'}: continue
     eid='E'+sha(f"{cid}\0{checked['start_char']}\0{checked['end_char']}\0{checked['canonical_quote']}".encode())[:12].upper()
     if eid!=e0.get('evidence_id'): flags.append('repair_evidence_stable_id_mismatch');continue
     checked.update({'case_id':cid,'evidence_id':eid,'window_id':'w000','source':'targeted_stage_a','source_attempt_sha256':r['attempts'][0]['response_sha256'],'traceability_status':checked['traceability_status'],'v31_verified':True,'motif_relevance_status':'unreviewed'})
     evidence_by_id[eid]=checked
    if 'presence' in dims:
     rawval=stageb.get('motif_presence'); valid_ids=[x for x in raw_ids if x in evidence_by_id]
     if len(valid_ids)!=len(raw_ids):flags.append('repair_presence_contains_unknown_evidence_id')
     if rawval=='Present' and valid_ids and len(valid_ids)==len(raw_ids) and stagea_presence=='Present':
      cur['presence']={'value':'Present','raw_value':'Present','disposition':'admitted','relevance_status':'unreviewed','evidence_ids':valid_ids,'unverified_ids':[],'source':'targeted_repair','parent_attempt_sha256':q.get('parent_attempt_sha256')}
      added_ids=valid_ids;after='Present';after_disp='admitted';transition='unresolved_to_admitted_present' if before_disp!='admitted' else 'present_reconfirmed'
     elif rawval=='Absent' and not raw_ids and stagea_presence=='Absent' and not aout.get('evidence_candidates'):
      win=aout.get('window_observations') or []
      if stageb.get('function_status') not in {'Supported_proposal'} and win and all(w.get('status')=='complete' and w.get('window_presence')=='Absent' for w in win):
       cur['presence']={'value':'Absent','raw_value':'Absent','disposition':'admitted','relevance_status':'unreviewed','evidence_ids':[],'unverified_ids':[],'source':'targeted_repair'};after='Absent';after_disp='admitted';transition='unresolved_to_admitted_absent'
      else:
       cur['presence']={'value':'Absent','raw_value':'Absent','disposition':'unresolved','relevance_status':'unreviewed','evidence_ids':[],'unverified_ids':[],'source':'targeted_repair'};after='Absent';after_disp='unresolved';transition='unresolved_absence_due_inadequate_gate'
     else:
      val=rawval if rawval in {'Present','Absent','Uncertain'} else None
      cur['presence']={'value':val,'raw_value':val,'disposition':'unresolved','relevance_status':'unreviewed','evidence_ids':valid_ids,'unverified_ids':[x for x in raw_ids if x not in evidence_by_id],'source':'targeted_repair','stage_a_window_presence':stagea_presence}
      after=val;after_disp='unresolved';transition='unresolved_repair_or_stage_conflict'
      if rawval!=stagea_presence:flags.append('stage_a_stage_b_presence_conflict')
     # The new registry is merged only for spans explicitly returned and verified in this request.
     for eid in valid_ids:
      if eid not in {e.get('evidence_id') for e in regrows if e.get('case_id')==cid}:
       newreg.append(evidence_by_id[eid]);newledger.append(evidence_by_id[eid])
    if 'symbolic_functions' in dims:
     proposals=stageb.get('symbolic_functions',[]) or [];presence_ids=set(cur.get('presence',{}).get('evidence_ids',[])); accepted=[]
     for i,f in enumerate(proposals):
      ids=f.get('evidence_ids',[]) or []
      errs=[]
      if not ids or not set(ids)<=set(evidence_by_id):errs.append('unknown_or_unverified_evidence')
      if not set(ids)&presence_ids:errs.append('no_admitted_presence_evidence_intersection')
      for field in ('label','rationale','alternative','uncertainty'):
       if not isinstance(f.get(field),str) or not f[field].strip():errs.append('missing_'+field)
      claim_rows.append({'case_id':cid,'claim_id':'targeted_function_'+str(i),'claim_type':'symbolic_function','disposition':'admitted' if not errs else 'invalid','evidence_ids':json.dumps(ids),'reason_codes':'|'.join(errs),'source':'targeted_repair'})
      if not errs:accepted.append(f)
     if accepted and cur.get('presence',{}).get('disposition')=='admitted' and cur.get('presence',{}).get('value')=='Present':
      existing=[x for x in cur.get('symbolic_functions',[]) if x.get('function_id') not in set(q.get('invalid_claim_ids',[]))]
      cur['symbolic_functions']=existing+accepted;new_functions=len(accepted)
      cur['function_assessment']={'value':'Supported_proposal','raw_value':stageb.get('function_status'),'disposition':'partial' if stageb.get('function_status')!='Supported_proposal' else 'complete','source':'targeted_repair','literary_assessment_status':'not_reviewed'}
     elif proposals and cur.get('presence',{}).get('value')=='Uncertain':
      cur['conditional_symbolic_functions']=proposals;cur['function_assessment']={'value':'Uncertain','raw_value':stageb.get('function_status'),'disposition':'unresolved','source':'targeted_repair'}
     elif 'symbolic_functions' in dims and not accepted:
      cur['function_assessment']={'value':'Uncertain','raw_value':stageb.get('function_status'),'disposition':'unresolved','source':'targeted_repair'}
    cur['case_disposition']='unresolved_presence' if cur.get('presence',{}).get('disposition')!='admitted' else ('fully_admitted' if old.get('case_disposition')=='fully_admitted' else 'partially_admitted')
  final.append(cur)
  trans.append({'case_id':cid,'family':cur['family'],'queued':bool(q),'requested_dimensions':json.dumps(q.get('requested_dimensions',[]) if q else []),'before_presence':before,'before_presence_disposition':before_disp,'after_presence':after,'after_presence_disposition':after_disp,'transition':transition,'new_evidence_ids':json.dumps(added_ids),'new_function_claims_admitted':new_functions,'flags':'|'.join(flags),'gpu_status':r.get('status','not_queued') if r else 'not_queued'})
  if flags:fatal += [f'{cid}:{x}' for x in flags if x in {'repair_evidence_stable_id_mismatch','repair_presence_contains_unknown_evidence_id'}]
 if fatal:raise SystemExit('repair merge integrity failure: '+';'.join(fatal))
 out=root/'04_comparison';writej(out/'final_annotations.jsonl',final);writej(root/'03_gpu_repair/repair_evidence_registry.jsonl',newreg);writej(root/'03_gpu_repair/repair_evidence_ledger.jsonl',newledger);writej(root/'03_gpu_repair/repair_claim_dispositions.jsonl',claim_rows)
 with (out/'repair_transitions.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(trans[0]));w.writeheader();w.writerows(trans)
 print(json.dumps({'cases':len(final),'queued':len(queue),'new_verified_evidence':len(newreg),'new_function_claims_admitted':sum(x['new_function_claims_admitted'] for x in trans),'presence_transitions':dict((k,sum(x['transition']==k for x in trans)) for k in sorted({x['transition'] for x in trans})),'flags':sum(bool(x['flags']) for x in trans)},indent=2))
if __name__=='__main__':main()
