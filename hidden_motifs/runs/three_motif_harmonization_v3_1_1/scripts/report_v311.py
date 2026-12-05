#!/usr/bin/env python3
"""Deterministic reports for uniform and adaptive corrected panels."""
import argparse,csv,json,hashlib
from pathlib import Path
def jrows(p):return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
def writecsv(p,rows,fields=None):
 p.parent.mkdir(parents=True,exist_ok=True); fields=fields or list(rows[0])
 with p.open('w',encoding='utf-8',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def counts(rs):
 return {'selected':len(rs),'family_counts':{f:sum(x['family']==f for x in rs) for f in ('bells','flowers','birds')},'presence':{k:sum(x['presence']['disposition']=='admitted' and x['presence']['value']==k for x in rs) for k in ('Present','Absent')},'unresolved_presence':sum(x['presence']['disposition']!='admitted' for x in rs),'case_disposition':{k:sum(x['case_disposition']==k for x in rs) for k in ('fully_admitted','partially_admitted','unresolved_presence','technical_failure')},'function':{'None_supported':sum(x['function_assessment']['value']=='None_supported' for x in rs),'complete':sum(x['function_assessment']['disposition']=='complete' for x in rs),'active_claims':sum(len(x.get('symbolic_functions',[])) for x in rs),'cases_with_claims':sum(bool(x.get('symbolic_functions')) for x in rs)},'acoustic':{'applicable_positive':sum(x['family']!='flowers' and x['presence']['disposition']=='admitted' and x['presence']['value']=='Present' for x in rs),'admitted':sum(x['family']!='flowers' and x['presence']['disposition']=='admitted' and x['presence']['value']=='Present' and x['acoustic_status']['disposition']=='admitted' for x in rs),'unresolved':sum(x['family']!='flowers' and x['presence']['disposition']=='admitted' and x['presence']['value']=='Present' and x['acoustic_status']['disposition']=='unresolved' for x in rs),'not_applicable':sum(x['acoustic_status']['disposition']=='not_applicable' for x in rs)}}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--source-v3',type=Path,required=True);ap.add_argument('--source-v31',type=Path,required=True);ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();root=a.root
 panels={'offline':jrows(root/'02_offline/annotations_dimensionwise.jsonl'),'post_repair':jrows(root/'04_comparison/final_annotations.jsonl')}
 summaries={k:counts(v) for k,v in panels.items()}
 (root/'02_offline/offline_summary.json').write_text(json.dumps({'policy':'v3.1.1','layer':'uniform_offline','summary':summaries['offline']},indent=2)+'\n')
 (root/'04_comparison/postrepair_summary.json').write_text(json.dumps({'policy':'v3.1.1','layer':'adaptive_historical_repair_supplement','historical_repair_cases':5,'new_model_requests':0,'summary':summaries['post_repair']},indent=2)+'\n')
 transitions=[]; ftrans=[]
 old={'offline':jrows(a.source_v31/'02_offline/annotations_dimensionwise.jsonl'),'post_repair':jrows(a.source_v31/'04_comparison/final_annotations.jsonl')}
 for key,rs in panels.items():
  prior={x['case_id']:x for x in old[key]}
  for x in rs:
   y=prior[x['case_id']]
   transitions.append({'panel':key,'case_id':x['case_id'],'prior':y['case_disposition'],'corrected':x['case_disposition'],'reason':'final_dimension_derivation; acoustic applicability and completed-negative gate'})
   ftrans.append({'panel':key,'case_id':x['case_id'],'prior_value':y['function_assessment']['value'],'prior_disposition':y['function_assessment']['disposition'],'corrected_value':x['function_assessment']['value'],'corrected_disposition':x['function_assessment']['disposition'],'active_claims':len(x.get('symbolic_functions',[]))})
 writecsv(root/'04_comparison/case_status_transitions.csv',transitions);writecsv(root/'04_comparison/function_assessment_transitions.csv',ftrans)
 meta={x['case_id']:x for x in __import__('csv').DictReader((a.source_v3/'03_common/output_frozen/v2_2_v3_same_120_comparison.csv').open(encoding='utf-8',newline=''))}; dim=[]
 for panel,rs in panels.items():
  for fam in ('bells','flowers','birds'):
   for period in ('1798–1839','1840–1869','1870–1899','1900–1929'):
    for stratum in ('ambiguous_only','direct_lexical','model_only','neither'):
     group=[x for x in rs if x['family']==fam and meta.get(x['case_id'],{}).get('period')==period and meta.get(x['case_id'],{}).get('stratum')==stratum]
     positive=[x for x in group if x['presence']['disposition']=='admitted' and x['presence']['value']=='Present']
     dim.append({'layer':panel,'family':fam,'period':period,'stratum':stratum,'selected_n':len(group),'admitted_positive_n':len(positive),'usable_presence_n':sum(x['presence']['disposition']=='admitted' for x in group),'unresolved_presence_n':sum(x['presence']['disposition']!='admitted' for x in group),'extent_admitted_n':sum(x['extent']['disposition']=='admitted' for x in positive),'extent_partial_or_unresolved_n':sum(x['extent']['disposition'] not in ('admitted','not_applicable') for x in positive),'acoustic_applicable_n':sum(x['family']!='flowers' for x in positive),'acoustic_admitted_n':sum(x['family']!='flowers' and x['acoustic_status']['disposition']=='admitted' for x in positive),'function_complete_n':sum(x['function_assessment']['disposition']=='complete' for x in positive)})
 writecsv(root/'04_comparison/dimension_coverage_by_family_period_stratum.csv',dim)
 audit=json.loads((root/'04_comparison/postrepair_acceptance_audit.json').read_text())
 audit['report_summaries']=summaries;(root/'04_comparison/postrepair_acceptance_audit.json').write_text(json.dumps(audit,indent=2)+'\n')
 closure={'policy':'v3.1.1','new_llm_requests':0,'gpu_time':0,'panels':summaries,'source_prior_offline_summary_sha256':sha(a.source_v31/'02_offline/offline_summary.json'),'reader_review_status':'0/48','historical_audit':'bounded 24-case record retained; 16-entry bibliography record retained; D-ETM availability 112/120'}
 (root/'07_readiness').mkdir(exist_ok=True);(root/'07_readiness/closure_summary.json').write_text(json.dumps(closure,indent=2)+'\n')
 print(json.dumps(summaries,indent=2))
if __name__=='__main__':main()
