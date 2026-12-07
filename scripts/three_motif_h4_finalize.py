#!/usr/bin/env python3
"""Derive common-panel and paired bird-bridge reports from immutable case files."""
import csv,json,hashlib
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
B=ROOT/'hidden_motifs/runs/three_motif_harmonization_final'
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read_records(folder):
 out=[]
 for f in sorted(folder.glob('*.json')):
  x=json.loads(f.read_text());r=x.get('annotation_record')
  if r:out.append((x,r))
 return out
def write_csv(path,rows):
 pd.DataFrame(rows).to_csv(path,index=False)

common=read_records(B/'03_common_panel/common_raw')
bridge=read_records(B/'04_avian_bridge/avian_bridge_raw')
key=pd.read_csv(B/'private_keys/common_sample_key.csv',keep_default_na=False)
records=[]
for _,r in common:
 k=key[key.case_id==r['case_id']].iloc[0]
 a=r.get('annotation') or {}
 records.append({'case_id':r['case_id'],'family':r['family'],'period':k.period,'stratum':k.stratum,'case_status':r['case_status'],'stage_a_presence':r['stage_a_presence'],'coverage_complete':r['coverage_complete'],'valid_presence_evidence':bool(a.get('presence_evidence_ids')),'valid_evidence_n':r['valid_evidence_n'],'model_function_proposals_n':len(a.get('symbolic_functions',[])),'function_status':a.get('function_status',''),'deterministic_validation_errors':'|'.join(r['deterministic_validation_errors']),'duration_seconds':r['duration_seconds']})
write_csv(B/'03_common_panel/common_summary_by_family_stratum.csv',records)
for run,folder,rows,dest in [('common',B/'03_common_panel/common_raw',common,B/'03_common_panel'),('bird_bridge',B/'04_avian_bridge/avian_bridge_raw',bridge,B/'04_avian_bridge')]:
 recs=[r for _,r in rows]
 statuses=[{k:v for k,v in r.items() if k!='annotation'} for r in recs]
 write_csv(dest/('common_case_status.csv' if run=='common' else 'avian_bridge_case_status.csv'),statuses)
 ann=[json.dumps({'case_id':r['case_id'],'family':r['family'],'status':r['case_status'],'annotation':r['annotation']},ensure_ascii=False) for r in recs if r.get('annotation') is not None]
 (dest/('common_annotations.jsonl' if run=='common' else 'avian_bridge_annotations.jsonl')).write_text('\n'.join(ann)+'\n' if ann else '')
 bundles=[x for x,_ in rows]
 led=[z for x,_ in rows for z in x.get('evidence_ledger',[])]
 write_csv(dest/('common_evidence_ledger.csv' if run=='common' else 'avian_bridge_evidence_ledger.csv'),led)
 (dest/('common_requests.jsonl' if run=='common' else 'avian_bridge_requests.jsonl')).write_text('\n'.join(json.dumps({'case_id':r['case_id'],'request_bundle':x['request_bundle']},ensure_ascii=False) for x,r in rows)+'\n' if rows else '')
 (dest/('common_raw.jsonl' if run=='common' else 'avian_bridge_raw.jsonl')).write_text('\n'.join(json.dumps({'case_id':r['case_id'],'raw_response_bundle':x['raw_response_bundle'],'case_status':r['case_status']},ensure_ascii=False) for x,r in rows)+'\n' if rows else '')

if len(bridge)==20:
 old={}
 for line in (ROOT/'motif_expansion/05_contextual_pilot/pilot_annotations.jsonl').read_text().splitlines():
  x=json.loads(line)
  if x.get('family')=='birds':old[x['case_id']]=x
 legacy=pd.read_csv(B/'01_corrections/legacy_quote_provenance_canonical.csv',keep_default_na=False)
 legacy=legacy[legacy.family=='birds']
 traces=set(legacy.loc[legacy.claim_type.eq('general_evidence') & legacy.canonical_status.isin(['exact_unique','whitespace_unique','linebreak_slash_unique']),'case_id'])
 comparisons=[]
 for _,r in bridge:
  o=old.get(r['case_id'],{});a=r.get('annotation') or {}
  comparisons.append({'case_id':r['case_id'],'old_model':'llama3:latest','old_presence':o.get('motif_presence',''),'old_run_status':o.get('run_status',''),'old_reported_traceable_positive':o.get('positive_has_traceable_evidence',''),'old_case_has_strict_traceable_general_evidence':r['case_id'] in traces,'qwen_status':r['case_status'],'qwen_presence':r['stage_a_presence'],'qwen_valid_presence_evidence':bool(a.get('presence_evidence_ids')),'qwen_context_supported_function_proposals_n':len(a.get('symbolic_functions',[])),'qwen_validation_errors':'|'.join(r['deterministic_validation_errors'])})
 write_csv(B/'04_avian_bridge/avian_bridge_comparison.csv',comparisons)
 counts={}
 for x in comparisons:
  k=(x['old_presence'],x['qwen_presence'],x['qwen_status']);counts[k]=counts.get(k,0)+1
 lines=['# Paired avian bridge findings','',f"Qwen attempts: {len(bridge)} of 20. Valid case records: {sum(r['case_status']=='valid' for _,r in bridge)}. Old Llama statuses and strict quote traceability are kept as separate fields.",'','| Old presence | Qwen Stage A presence | Qwen status | Cases |','|---|---|---|---:|']
 lines += [f'| {x or "(blank)"} | {y or "(blank)"} | {z} | {n} |' for (x,y,z),n in sorted(counts.items())]
 lines += ['', 'This is a paired model-and-pipeline comparison, not an isolated model-size effect. Old labels are not reference truth. Traceability does not establish motif relevance or interpretive support.']
 (B/'04_avian_bridge/avian_bridge_findings.md').write_text('\n'.join(lines)+'\n')
 manifest=json.loads((B/'04_avian_bridge/bridge_manifest.json').read_text());manifest['qwen_status']='completed' if len(bridge)==20 else 'in_progress';manifest['qwen_attempted_cases']=len(bridge);manifest['qwen_valid_cases']=sum(r['case_status']=='valid' for _,r in bridge);(B/'04_avian_bridge/bridge_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')


# Record execution code provenance and make bridge status explicit after the
# paired comparison is derived.
common_manifest_path=B/'03_common_panel/common_run_manifest.json'
if common_manifest_path.exists():
 manifest=json.loads(common_manifest_path.read_text())
else:
 manifest={'common_case_count':len(common),'bird_bridge_case_count':len(bridge),'outputs_are_model_proposals_not_human_labels':True}
manifest['common_case_count']=len(common)
manifest['bird_bridge_case_count']=len(bridge)
manifest['runner_sha256']=sha(ROOT/'scripts/three_motif_run_harmonized.py')
manifest['validator_sha256']=sha(ROOT/'scripts/validate_three_motif_annotation.py')
manifest['finalizer_sha256']=sha(ROOT/'scripts/three_motif_h4_finalize.py')
common_manifest_path.write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
bridge_manifest_path=B/'04_avian_bridge/bridge_manifest.json'
bridge_manifest=json.loads(bridge_manifest_path.read_text())
bridge_manifest['qwen_status']='completed' if len(bridge)==20 else 'in_progress'
bridge_manifest['qwen_attempted_cases']=len(bridge)
bridge_manifest['qwen_valid_cases']=sum(r['case_status']=='valid' for _,r in bridge)
bridge_manifest['output_status']='Qwen paired rerun completed' if len(bridge)==20 else 'Qwen paired rerun in progress'
bridge_manifest['runner_sha256']=manifest['runner_sha256']
bridge_manifest['validator_sha256']=manifest['validator_sha256']
bridge_manifest['finalizer_sha256']=manifest['finalizer_sha256']
bridge_manifest_path.write_text(json.dumps(bridge_manifest,indent=2)+'\n')

print(json.dumps({'common_cases':len(common),'common_status':pd.Series([r['case_status'] for _,r in common]).value_counts().to_dict(),'bridge_cases':len(bridge),'bridge_status':pd.Series([r['case_status'] for _,r in bridge]).value_counts().to_dict()},indent=2))
