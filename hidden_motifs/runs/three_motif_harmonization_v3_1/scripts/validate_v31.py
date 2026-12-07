#!/usr/bin/env python3
"""Acceptance audit for the deterministic v3.1 offline replay."""
from __future__ import annotations
import argparse, csv, hashlib, importlib.util, json, sys
from collections import Counter
from pathlib import Path

def rows_jsonl(path):
    return [json.loads(x) for x in path.read_text(encoding='utf-8').splitlines() if x.strip()]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--source',type=Path,required=True)
    ap.add_argument('--offline',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args(); src=a.source.resolve(); off=a.offline.resolve(); out=a.out.resolve()
    v3path=src/'scripts/run_three_motif_v3.py'
    spec=importlib.util.spec_from_file_location('v3runner_validate',v3path); v3=importlib.util.module_from_spec(spec);sys.modules[spec.name]=v3;spec.loader.exec_module(v3)
    cases=[v3.prepare_case(x) for x in rows_jsonl(src/'03_common/inputs/cases.jsonl')]
    ann=rows_jsonl(off/'annotations_dimensionwise.jsonl')
    claims=rows_jsonl(off/'claim_dispositions.jsonl')
    regs=rows_jsonl(off/'evidence_registry_v31.jsonl')
    cov=list(csv.DictReader((off/'coverage_v31.csv').open(encoding='utf-8',newline='')))
    queue=rows_jsonl(off/'repair_queue.jsonl')
    violations=[]
    case_ids=[c['case_id'] for c in cases]; ann_by={x['case_id']:x for x in ann}
    if len(cases)!=120 or len(set(case_ids))!=120: violations.append('source_case_denominator_or_key_not_120_unique')
    if len(ann)!=120 or set(case_ids)!=set(ann_by): violations.append('offline_case_key_set_mismatch')
    if len(cov)!=120 or {x['case_id'] for x in cov}!=set(case_ids): violations.append('coverage_case_key_set_mismatch')
    c_by={x['case_id']:x for x in cases}; cv={x['case_id']:x for x in cov}
    reg_by_case={}
    for e in regs:
        if e.get('v31_verified'):
            reg_by_case.setdefault(e['case_id'],set()).add(e.get('evidence_id'))
            c=c_by.get(e['case_id']); st=e.get('start_char'); en=e.get('end_char')
            if not c or not isinstance(st,int) or not isinstance(en,int) or c['poem_text'][st:en]!=e.get('canonical_quote'):
                violations.append('admitted_evidence_not_exact_canonical_slice:'+str(e.get('case_id')))
    claims_by={}
    for cl in claims: claims_by.setdefault(cl['case_id'],[]).append(cl)
    for cid,x in ann_by.items():
        p=x.get('presence',{}); pres=p.get('value'); disp=p.get('disposition'); known=reg_by_case.get(cid,set())
        ids=p.get('evidence_ids',[]) or []
        if disp in {'admitted','partial'} and pres=='Present':
            if not ids or not set(ids)<=known: violations.append('dangling_admitted_presence_evidence:'+cid)
            if p.get('unverified_ids'): violations.append('admitted_presence_has_unknown_extra_ids:'+cid)
        if disp=='admitted' and pres=='Absent':
            q=cv.get(cid,{})
            flags=['source_interval_coverage','technical_coverage_complete','model_reported_coverage_complete','model_selection_complete','evidence_verification_complete']
            if not all(q.get(k)=='True' for k in flags): violations.append('unsupported_global_absence_coverage:'+cid)
            wins=json.loads(q.get('window_observations') or '[]')
            if not wins or any(w.get('status')!='complete' or w.get('window_presence')!='Absent' for w in wins): violations.append('unsupported_global_absence_window_conflict:'+cid)
            if ids or x.get('symbolic_functions') or x.get('motif_theme_links'): violations.append('global_absence_with_focal_claims:'+cid)
        fs=x.get('function_assessment',{})
        if fs.get('value')=='None_supported':
            q=cv.get(cid,{})
            complete=all(q.get(k)=='True' for k in ['technical_coverage_complete','model_reported_coverage_complete','model_selection_complete'])
            original_none=fs.get('raw_value')=='None_supported'
            proposed=[z for z in claims_by.get(cid,[]) if z.get('claim_type')=='symbolic_function']
            if not complete or not original_none or proposed or x.get('symbolic_functions'):
                violations.append('false_or_inadequate_None_supported:'+cid)
        for kind,field in [('symbolic_function','symbolic_functions'),('motif_theme_link','motif_theme_links')]:
            for claim in x.get(field,[]) or []:
                if not set(claim.get('evidence_ids',[]))<=known: violations.append('dangling_admitted_claim_evidence:'+cid+':'+kind)
                if not set(claim.get('evidence_ids',[])).intersection(set(ids)): violations.append('focal_claim_without_presence_evidence:'+cid+':'+kind)
    for cl in claims:
        if cl.get('disposition')=='admitted':
            ids=json.loads(cl.get('evidence_ids') or '[]')
            if not set(ids)<=reg_by_case.get(cl['case_id'],set()): violations.append('claim_ledger_dangling_reference:'+cl['case_id']+':'+str(cl.get('claim_id')))
    final_path=off.parent/'04_comparison/final_annotations.jsonl'
    postviol=[];postsummary={}
    if final_path.exists():
        final=rows_jsonl(final_path);fby={x['case_id']:x for x in final}
        repairreg=rows_jsonl(off.parent/'03_gpu_repair/repair_evidence_registry.jsonl')
        allverified={k:set(v) for k,v in reg_by_case.items()}
        for e in repairreg:
            c=c_by.get(e.get('case_id'));st=e.get('start_char');en=e.get('end_char')
            if not c or not e.get('v31_verified') or not isinstance(st,int) or not isinstance(en,int) or c['poem_text'][st:en]!=e.get('canonical_quote'):
                postviol.append('repaired_registry_has_unverified_span:'+str(e.get('case_id')))
            else:allverified.setdefault(e['case_id'],set()).add(e.get('evidence_id'))
        if len(final)!=120 or set(fby)!=set(case_ids):postviol.append('postrepair_case_key_set_mismatch')
        finalcov={x['case_id']:x for x in cov}
        for cid,x in fby.items():
            p=x.get('presence',{});ids=set(p.get('evidence_ids',[]) or []);known=allverified.get(cid,set())
            if p.get('disposition')=='admitted' and p.get('value')=='Present' and (not ids or not ids<=known):postviol.append('postrepair_present_has_dangling_evidence:'+cid)
            if p.get('disposition')=='admitted' and p.get('value')=='Absent':
                q=finalcov.get(cid,{})
                if not all(q.get(k)=='True' for k in ['source_interval_coverage','technical_coverage_complete','model_reported_coverage_complete','model_selection_complete','evidence_verification_complete']):postviol.append('postrepair_absence_coverage_failure:'+cid)
            for kind in ('symbolic_functions','motif_theme_links'):
                for claim in x.get(kind,[]) or []:
                    cids=set(claim.get('evidence_ids',[]) or [])
                    if not cids or not cids<=known or not cids&ids:postviol.append('postrepair_claim_dependency_failure:'+cid+':'+kind)
            fs=x.get('function_assessment',{})
            if fs.get('value')=='None_supported':
                q=finalcov.get(cid,{})
                if fs.get('raw_value')!='None_supported' or x.get('symbolic_functions') or not all(q.get(k)=='True' for k in ['technical_coverage_complete','model_reported_coverage_complete','model_selection_complete']):postviol.append('postrepair_false_None_supported:'+cid)
        resultpath=off.parent/'03_gpu_repair/remote_output/repair_results.jsonl'
        results=rows_jsonl(resultpath) if resultpath.exists() else []
        manifest=json.loads((resultpath.parent/'run_manifest.json').read_text()) if results else {}
        if len(results)!=len(queue) or any(x.get('status')!='complete' for x in results):postviol.append('bounded_gpu_queue_not_fully_completed')
        if manifest and (manifest.get('substantive_request_cap')!=2 or manifest.get('technical_retries')!=0 or manifest.get('results_count')!=len(queue)):postviol.append('gpu_manifest_cap_or_completion_mismatch')
        postsummary={'final_cases':len(final),'repair_results':len(results),'repair_requests':sum(len(x.get('attempts',[])) for x in results),'repair_model_digest':manifest.get('model_digest_observed'),'postrepair_case_disposition_counts':dict(Counter(x.get('case_disposition') for x in final)),'postrepair_presence_counts':dict(Counter(f"{x.get('presence',{}).get('value')}|{x.get('presence',{}).get('disposition')}" for x in final)),'postrepair_function_claims':sum(len(x.get('symbolic_functions',[]) or []) for x in final),'postrepair_violations':postviol}
    violations.extend(postviol)
    checks={'source_cases':len(cases),'offline_cases':len(ann),'coverage_rows':len(cov),'claim_rows':len(claims),'verified_registry_rows':sum(bool(x.get('v31_verified')) for x in regs),'repair_queue_cases':len(queue),'case_disposition_counts':dict(Counter(x.get('case_disposition') for x in ann)),'presence_counts':dict(Counter(f"{x.get('presence',{}).get('value')}|{x.get('presence',{}).get('disposition')}" for x in ann)),'function_assessment_counts':dict(Counter(f"{x.get('function_assessment',{}).get('value')}|{x.get('function_assessment',{}).get('disposition')}" for x in ann)),'postrepair':postsummary,'violations':violations,'status':'PASS' if not violations else 'FAIL'}
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(checks,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps(checks,indent=2,sort_keys=True))
    if violations: raise SystemExit(1)
if __name__=='__main__': main()
