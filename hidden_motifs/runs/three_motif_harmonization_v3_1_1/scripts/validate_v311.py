#!/usr/bin/env python3
"""Strict offline closure invariants for both v3.1.1 annotation panels."""
import argparse,csv,json,hashlib
from pathlib import Path
from closure_policy_v311 import derive_case_disposition,COVERAGE_FLAGS,is_true

def rows(p): return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
def csvrows(p):
    with p.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def check(panel, records, source, cov, claims, lineage):
    errors=[]; by={r['case_id']:r for r in records}
    if len(by)!=120: errors.append(f'{panel}: expected 120 unique cases, got {len(by)}')
    if set(by)!=set(source): errors.append(f'{panel}: source case keys changed')
    if {x['family'] for x in records} and any(sum(r['family']==f for r in records)!=40 for f in ('bells','flowers','birds')):errors.append(f'{panel}: family allocation')
    for r in records:
        cid=r['case_id']; p=r['presence']; covr=cov[cid]
        if r['case_disposition']!=derive_case_disposition(r):errors.append(f'{panel}/{cid}: case state not derived')
        if r['case_disposition']=='fully_admitted' and r['presence']['value']=='Present':
            if any(r[k]['disposition']!='admitted' for k in ('subtypes','expression','extent','significance')):errors.append(f'{panel}/{cid}: false full core state')
            if r['function_assessment']['disposition']!='complete':errors.append(f'{panel}/{cid}: full without complete function assessment')
        if p['disposition']=='admitted' and p['value']=='Absent':
            if any(r[k]['disposition']!='not_applicable' for k in ('subtypes','expression','extent','significance')) or r['acoustic_status']['disposition']!='not_applicable' or r['function_assessment']['value']!='Not_assessed':errors.append(f'{panel}/{cid}: absence dependency')
        a=r['acoustic_status'];
        if r['family']=='flowers' or (p['disposition']=='admitted' and p['value']=='Absent'):
            if a!={'value':['not_applicable'],'disposition':'not_applicable'}:errors.append(f'{panel}/{cid}: acoustic applicability')
        if r['function_assessment']['value']=='None_supported':
            fs=r['function_assessment']; failed=[x for x in COVERAGE_FLAGS if not is_true(covr.get(x))]
            ln=next((x for x in lineage if x['case_id']==cid and x['panel']==panel),{})
            if not (p['disposition']=='admitted' and p['value']=='Present' and not failed and covr.get('interpretive_scope')=='complete_poem' and ln.get('selected_interpretive_coverage_complete') and fs.get('raw_value')=='None_supported' and ln.get('proposal_count_used_for_none_gate')==0 and not r.get('symbolic_functions')):errors.append(f'{panel}/{cid}: invalid None_supported')
    return errors

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--source-v3',type=Path,required=True);ap.add_argument('--source-v31',type=Path,required=True);ap.add_argument('--root',type=Path,required=True); a=ap.parse_args()
    source={x['case_id']:x for x in rows(a.source_v3/'03_common/inputs/cases.jsonl')}; cov={x['case_id']:x for x in csvrows(a.source_v31/'02_offline/coverage_v31.csv')}; claims=rows(a.source_v31/'02_offline/claim_dispositions.jsonl');lineage=rows(a.root/'00_provenance/closure_lineage.jsonl')
    panels={'offline':rows(a.root/'02_offline/annotations_dimensionwise.jsonl'),'post_repair':rows(a.root/'04_comparison/final_annotations.jsonl')}; errors=[]
    for name,rs in panels.items():errors+=check(name,rs,source,cov,claims,lineage)
    log=rows(a.root/'00_provenance/closure_normalization_log.jsonl')
    if any(not all(x.get(k) for k in ('source_record_sha256','coverage_sha256','rule_id','reason')) for x in log):errors.append('normalization lineage incomplete')
    result={'status':'pass' if not errors else 'fail','panels':{k:{'n':len(v),'dispositions':{d:sum(r['case_disposition']==d for r in v) for d in ('fully_admitted','partially_admitted','unresolved_presence','technical_failure')},'presence':{x:sum(r['presence']['disposition']=='admitted' and r['presence']['value']==x for r in v) for x in ('Present','Absent')},'acoustic_applicable_positive':sum(r['family']!='flowers' and r['presence']['disposition']=='admitted' and r['presence']['value']=='Present' for r in v),'admitted_acoustic':sum(r['family']!='flowers' and r['presence']['disposition']=='admitted' and r['presence']['value']=='Present' and r['acoustic_status']['disposition']=='admitted' for r in v)} for k,v in panels.items()},'errors':errors}
    (a.root/'04_comparison/postrepair_acceptance_audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2)); raise SystemExit(bool(errors))
if __name__=='__main__':main()
