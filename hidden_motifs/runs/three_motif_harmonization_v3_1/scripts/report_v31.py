#!/usr/bin/env python3
"""Local case-level accounting tables for original v3 and offline v3.1."""
import csv,json
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];V3=ROOT.parent/'three_motif_harmonization_v3'/'03_common'/'output_frozen'
def jl(p):return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
def csvr(p):return list(csv.DictReader(p.open(encoding='utf-8')))
def wc(p,rows):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
raw={x['case_id']:x for x in jl(V3/'annotations_raw.jsonl')}; cases={x['case_id']:x for x in csvr(V3/'case_dispositions.csv')}
adm={x['case_id']:x for x in jl(V3/'annotations_admitted.jsonl')};out={x['case_id']:x for x in jl(ROOT/'02_offline/annotations_dimensionwise.jsonl')};final={x['case_id']:x for x in jl(ROOT/'04_comparison/final_annotations.jsonl')};cov={x['case_id']:x for x in csvr(ROOT/'02_offline/coverage_v31.csv')}
newclaims=jl(ROOT/'02_offline/claim_dispositions.jsonl'); oldclaims=csvr(V3/'claim_dispositions.csv')
summary=[];families=['bells','flowers','birds']
repairq={q['case_id']:q for q in jl(ROOT/'02_offline/repair_queue.jsonl')};repairres={x['case_id']:x for x in jl(ROOT/'03_gpu_repair/remote_output/repair_results.jsonl')}; repairclaims=jl(ROOT/'03_gpu_repair/repair_claim_dispositions.jsonl')
for version in ['v3_original','v3_1_offline','v3_1_post_repair']:
 for fam in families+['TOTAL']:
  ids=[i for i,c in cases.items() if fam=='TOTAL' or c['family']==fam]; rr=[raw[i] for i in ids];dd=[out[i] for i in ids];aa=[adm[i].get('annotation_admitted') for i in ids];cc=[cov[i] for i in ids]
  rawp=Counter((r.get('annotation_raw') or {}).get('motif_presence','null') for r in rr)
  if version=='v3_original':
   pres=Counter(a.get('motif_presence') for a in aa if isinstance(a,dict)); fns=sum(len(a.get('symbolic_functions',[]) or []) for a in aa if isinstance(a,dict)); func_cases=sum(bool(a.get('symbolic_functions')) for a in aa if isinstance(a,dict));
   casecounts=Counter(cases[i]['case_status'] for i in ids); retained=sum(q['claim_type']=='symbolic_functions' and q['disposition']=='admit' for q in oldclaims if q['case_id'] in ids)
   # Frozen v3 case_status values are kept in their own columns below; do not map them to v3.1 dispositions.
   disp={'fully_admitted':'','partially_admitted':'','unresolved_presence':'','technical_failure':''}
  elif version=='v3_1_offline':
   pres=Counter(d['presence']['value'] for d in dd if d['presence']['disposition'] in {'admitted','partial'});fns=sum(len(d['symbolic_functions']) for d in dd);func_cases=sum(bool(d['symbolic_functions']) for d in dd);retained=sum(q['claim_type']=='symbolic_function' and q['disposition']=='admitted' for q in newclaims if q['case_id'] in ids);disp=Counter(d['case_disposition'] for d in dd)
  else:
   dd=[final[i] for i in ids]
   pres=Counter(d['presence']['value'] for d in dd if d['presence']['disposition'] in {'admitted','partial'});fns=sum(len(d['symbolic_functions']) for d in dd);func_cases=sum(bool(d['symbolic_functions']) for d in dd);retained=sum(len(d['symbolic_functions']) for d in dd);disp=Counter(d['case_disposition'] for d in dd)
  proposed=sum(len((r.get('annotation_raw') or {}).get('symbolic_functions',[]) or []) for r in rr)
  targeted_proposed=sum(len(repairres[i].get('annotation_raw',{}).get('symbolic_functions',[]) or []) for i in ids if i in repairres)
  rejected=max(0,proposed-retained)
  summary.append({'version':version,'family':fam,'selected':len(ids),'raw_present':rawp['Present'],'raw_absent':rawp['Absent'],'raw_uncertain':rawp['Uncertain'],'raw_null':rawp['null'],
   'admitted_present':pres['Present'],'admitted_absent':pres['Absent'],'admitted_uncertain':pres['Uncertain'],'fully_admitted_cases':disp.get('fully_admitted',0),'partially_admitted_cases':disp.get('partially_admitted',0),'unresolved_presence_cases':disp.get('unresolved_presence',0),'technical_failure_cases':disp.get('technical_failure',0),
   'original_v3_valid_cases':sum(cases[i]['case_status']=='valid' for i in ids),'original_v3_partial_coverage_cases':sum(cases[i]['case_status']=='valid_partial_coverage' for i in ids),'original_v3_quarantined_cases':sum(cases[i]['case_status']=='quarantined' for i in ids),
   'function_claims_proposed_in_saved_annotations':proposed,'targeted_function_claims_proposed':targeted_proposed,'function_claims_retained':retained,'function_claims_not_retained':rejected,'positive_cases_with_retained_functions':func_cases,
   'function_supported_status':sum(d['function_assessment']['value']=='Supported_proposal' for d in dd) if version!='v3_original' else sum((a or {}).get('function_status')=='Supported_proposal' for a in aa),
   'function_none_supported_status':sum(d['function_assessment']['value']=='None_supported' for d in dd) if version!='v3_original' else sum((a or {}).get('function_status')=='None_supported' for a in aa),
   'function_uncertain_status':sum(d['function_assessment']['value']=='Uncertain' for d in dd) if version!='v3_original' else sum((a or {}).get('function_status')=='Uncertain' for a in aa),
   'function_not_assessed_status':sum(d['function_assessment']['value']=='Not_assessed' for d in dd) if version!='v3_original' else sum((a or {}).get('function_status')=='Not_assessed' for a in aa),
   'technical_coverage_cases':sum(c['technical_coverage_complete']=='True' for c in cc),'evidence_verification_complete_cases':sum(c['evidence_verification_complete']=='True' for c in cc),'targeted_repairs_completed':sum(i in repairres and repairres[i]['status']=='complete' for i in ids) if version=='v3_1_post_repair' else 0,
   'targeted_raw_present':sum(repairres[i].get('annotation_raw',{}).get('motif_presence')=='Present' for i in ids if i in repairres) if version=='v3_1_post_repair' else 0,'targeted_raw_absent':sum(repairres[i].get('annotation_raw',{}).get('motif_presence')=='Absent' for i in ids if i in repairres) if version=='v3_1_post_repair' else 0,'targeted_raw_uncertain':sum(repairres[i].get('annotation_raw',{}).get('motif_presence')=='Uncertain' for i in ids if i in repairres) if version=='v3_1_post_repair' else 0,'targeted_function_claims_proposed':targeted_proposed if version=='v3_1_post_repair' else 0,'targeted_function_claims_admitted':sum(x['claim_type']=='symbolic_function' and x['disposition']=='admitted' and x['case_id'] in ids for x in repairclaims) if version=='v3_1_post_repair' else 0})
wc(ROOT/'04_comparison/comparative_feasibility_table.csv',summary)
# Keep the frozen period/stratum join local to the analysis package.
groups=defaultdict(list)
for i,c in cases.items():groups[(c['family'],c['period'],c['stratum'])].append(i)
cell=[]
for (fam,period,stratum),ids in sorted(groups.items()):
 dd=[out[i] for i in ids];ff=[final[i] for i in ids];cc=[cov[i] for i in ids]
 cell.append({'family':fam,'period':period,'stratum':stratum,'selected':len(ids),'admitted_present':sum(d['presence']['disposition'] in {'admitted','partial'} and d['presence']['value']=='Present' for d in dd),'admitted_absent':sum(d['presence']['disposition']=='admitted' and d['presence']['value']=='Absent' for d in dd),'unresolved_presence':sum(d['presence']['disposition']=='unresolved' for d in dd),'technical_failure':sum(d['presence']['disposition']=='technical_failure' for d in dd),'functions_retained':sum(len(d['symbolic_functions']) for d in dd),'postrepair_admitted_present':sum(d['presence']['disposition']=='admitted' and d['presence']['value']=='Present' for d in ff),'postrepair_unresolved_presence':sum(d['presence']['disposition']=='unresolved' for d in ff),'targeted_repair_cases':sum(i in repairq for i in ids),'targeted_repair_completed':sum(i in repairres and repairres[i]['status']=='complete' for i in ids),'targeted_functions_admitted':sum(len(final[i]['symbolic_functions'])-len(out[i]['symbolic_functions']) for i in ids),'source_interval_coverage_complete':sum(c['source_interval_coverage']=='True' for c in cc),'evidence_verification_complete':sum(c['evidence_verification_complete']=='True' for c in cc)})
wc(ROOT/'04_comparison/dimension_coverage_by_family_period_stratum.csv',cell)
queue={q['case_id'] for q in jl(ROOT/'02_offline/repair_queue.jsonl')}
wc(ROOT/'04_comparison/v3_offline_repaired_transitions.csv',[{'case_id':i,'family':cases[i]['family'],'period':cases[i]['period'],'stratum':cases[i]['stratum'],'v3_status':cases[i]['case_status'],'v3_presence':(raw[i].get('annotation_raw') or {}).get('motif_presence','null'),'v31_disposition':out[i]['case_disposition'],'v31_presence':out[i]['presence']['value'],'v31_presence_disposition':out[i]['presence']['disposition'],'postrepair_disposition':final[i]['case_disposition'],'postrepair_presence':final[i]['presence']['value'],'postrepair_presence_disposition':final[i]['presence']['disposition'],'repair_queued':i in queue,'repair_status':repairres.get(i,{}).get('status','not_queued')} for i in cases])
wc(ROOT/'04_comparison/function_dispositions.csv',[{'case_id':q['case_id'],'family':cases[q['case_id']]['family'],'period':cases[q['case_id']]['period'],'stratum':cases[q['case_id']]['stratum'],'source':'offline_v3_1',**q} for q in newclaims if q['claim_type']=='symbolic_function']+[{'case_id':q['case_id'],'family':cases[q['case_id']]['family'],'period':cases[q['case_id']]['period'],'stratum':cases[q['case_id']]['stratum'],'source':'targeted_postrepair',**q} for q in repairclaims if q['claim_type']=='symbolic_function'])
print(json.dumps({'summary_rows':len(summary),'stratum_cells':len(cell),'selected_cases':sum(int(x['selected']) for x in cell)},indent=2))
