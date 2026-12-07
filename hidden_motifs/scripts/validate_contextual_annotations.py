#!/usr/bin/env python3
"""Validate model-output schema and exact evidence offsets; summarize cautiously."""
from pathlib import Path
import json
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'hidden_motifs/runs/preflight_001'
OUT=RUN/'03_retrieval/contextual_validation'
raw_paths=[RUN/'03_retrieval/contextual_validation/feasibility_annotations_raw.jsonl']+[
 Path(f'/tmp/contextual_batch_{start}_{end}.raw.jsonl') for start,end in [('098','107'),('108','122'),('123','137'),('138','152'),('153','160')]]
records=[]
for p in raw_paths:
 if not p.exists(): continue
 for line in p.read_text(encoding='utf-8').splitlines():
  if line.strip(): records.append(json.loads(line))
requests=[json.loads(x) for x in (OUT/'annotation_requests.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
reqmap={r['poem_id']:r for r in requests}
sample=pd.read_csv(OUT/'sample_key.csv')
texts=pd.read_parquet(ROOT/'hidden_motifs/inputs/canonical_poems.parquet')[['poem_id','poem_text']].set_index('poem_id').poem_text.to_dict()
seen=set(); normalized=[]
for r in records:
 pid=r.get('poem_id')
 if pid in seen: continue
 seen.add(pid)
 if pid not in reqmap: continue
 family=reqmap[pid]['family']; poem=texts[pid]; ann=r.get('annotation',{})
 item={'poem_id':pid,'family':family,'model':r.get('model','qwen2.5:14b'),'annotation_status':'error' if 'error' in r else 'parsed',
       'model_error':r.get('error',''),'annotation':ann,'evidence_validation':[]}
 if isinstance(ann,dict) and isinstance(ann.get('evidence'),list):
  for ev in ann['evidence']:
   if not isinstance(ev,dict):
    item['evidence_validation'].append({'valid':False,'reason':'evidence is not an object'}); continue
   quote=str(ev.get('quote','')); start=ev.get('start'); end=ev.get('end')
   valid=isinstance(start,int) and isinstance(end,int) and 0<=start<=end<=len(poem) and poem[start:end]==quote
   if not valid and quote:
    first=poem.find(quote); second=poem.find(quote,first+1) if first>=0 else -1
    if first>=0 and second<0:
     ev['model_start']=start; ev['model_end']=end; ev['start']=first; ev['end']=first+len(quote)
     valid=True; reason='unique_quote_offset_recovered'
    elif first<0: reason='quote_not_found_exactly'
    else: reason='quote_ambiguous_multiple_occurrences'
   else: reason='exact'
   item['evidence_validation'].append({'valid':valid,'reason':reason,'start':ev.get('start'),'end':ev.get('end')})
 item['evidence_valid_count']=sum(bool(x.get('valid')) for x in item['evidence_validation'])
 item['evidence_count']=len(item['evidence_validation'])
 normalized.append(item)

# The scheduled sample is 160 unique poems; only score-blind annotation fields
# appear in the JSONL. Sampling strata are joined only for separate analysis.
expected=set(sample.poem_id.astype(str)); got={r['poem_id'] for r in normalized}
normalized.sort(key=lambda x:(x['family'],x['poem_id']))
with (OUT/'feasibility_annotations.jsonl').open('w',encoding='utf-8') as f:
 for x in normalized: f.write(json.dumps(x,ensure_ascii=False)+'\n')

rows=[]
dimensions=['motif_presence','expression','extent','significance','motif_theme_relationship']
for family in ('bells','flowers'):
 subset=[x for x in normalized if x['family']==family]
 for dim in dimensions:
  values={}
  for x in subset:
   v=x['annotation'].get(dim,'Missing') if isinstance(x['annotation'],dict) else 'Error'
   values[str(v)]=values.get(str(v),0)+1
  for value,n in values.items(): rows.append({'family':family,'dimension':dim,'value':value,'n':n,'denominator':len(subset),'share':n/len(subset) if subset else None})
pd.DataFrame(rows).to_csv(OUT/'annotation_summary.csv',index=False)

bystrata=sample[['poem_id','family','sampling_stratum','redistributed']].merge(
 pd.DataFrame([{'poem_id':x['poem_id'],'annotation':x['annotation']} for x in normalized]),on='poem_id',how='left',validate='one_to_one')
bystrata['motif_presence']=bystrata.annotation.map(lambda x:x.get('motif_presence','Missing') if isinstance(x,dict) else 'Error')
bystrata.groupby(['family','sampling_stratum','motif_presence'],dropna=False).size().rename('n').reset_index().to_csv(OUT/'annotation_summary_by_stratum.csv',index=False)

label_rows=[]
for family in ('bells','flowers'):
 subset=[x for x in normalized if x['family']==family]
 for field in ('symbolic_functions','literary_themes','ambiguities_or_alternative_readings'):
  counts={}
  for x in subset:
   vals=x['annotation'].get(field,[]) if isinstance(x['annotation'],dict) else []
   if not isinstance(vals,list): continue
   for v in vals:
    v=' '.join(str(v).split())
    if v: counts[v]=counts.get(v,0)+1
  for value,n in sorted(counts.items(),key=lambda p:(-p[1],p[0]))[:30]: label_rows.append({'family':family,'field':field,'label':value,'poems_n':n})
pd.DataFrame(label_rows).to_csv(OUT/'annotation_theme_function_summary.csv',index=False)

evidence_count=sum(x.get('evidence_count',0) for x in normalized)
valid_count=sum(x.get('evidence_valid_count',0) for x in normalized)
summary={'sampled_poems':len(expected),'annotated_unique_poems':len(got&expected),'missing_poems':sorted(expected-got),
         'unexpected_poems':sorted(got-expected),'error_records':sum(x['annotation_status']=='error' for x in normalized),
         'poems_by_family':{f:sum(x['family']==f for x in normalized) for f in ('bells','flowers')},
         'evidence_spans':evidence_count,'valid_or_uniquely_recovered_offsets':valid_count,
         'evidence_offset_rate':valid_count/evidence_count if evidence_count else None,
         'model':'qwen2.5:14b','annotation_is_provisional':True}
(OUT/'validation_manifest.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

# Create a blind human review subset covering the comparison groups. The key
# retains strata separately; the review sheet exposes neither strata nor scores.
rng_seed=20261203
alloc={'lexical_and_weighted_mean_agreement':2,'lexical_only':2,'affinity_only':2,
       'maximum_only':2,'adjusted_affinity_only':1,'high_general_affinity':1,'missed_by_all_controls':2}
human=[]; human_key=[]
for fam in ('bells','flowers'):
 family_sample=sample[sample.family.eq(fam)]
 used=set()
 for stratum,n in alloc.items():
  pool=family_sample[family_sample.sampling_stratum.eq(stratum)]
  take=min(n,len(pool))
  if take:
   picked=pool.sample(n=take,random_state=rng_seed+len(human_key))
   for rr in picked.itertuples(index=False):
    used.add(rr.poem_id);human_key.append({'poem_id':rr.poem_id,'family':fam,'hidden_sampling_stratum':stratum})
 if len(used)<12:
  remaining=family_sample[~family_sample.poem_id.isin(used)]
  picked=remaining.sample(n=min(12-len(used),len(remaining)),random_state=rng_seed+len(human_key))
  for rr in picked.itertuples(index=False):
   used.add(rr.poem_id);human_key.append({'poem_id':rr.poem_id,'family':fam,'hidden_sampling_stratum':rr.sampling_stratum})
for k in human_key:
 human.append({'poem_id':k['poem_id'],'family':k['family'],'poem_text':texts[k['poem_id']],
  'motif_presence':'','expression':'','extent':'','significance':'','symbolic_functions':'',
  'literary_themes':'','motif_theme_relationship':'','relationship_rationale':'','evidence_quotes_and_offsets':'',
  'ambiguities_or_alternative_readings':'','reviewer_confidence':'','notes':''})
pd.DataFrame(human).to_csv(OUT/'human_review_blind.csv',index=False)
pd.DataFrame(human_key).to_csv(OUT/'human_review_sample_key.csv',index=False)

presence={}
for family in ('bells','flowers'):
 subset=[x for x in normalized if x['family']==family]
 values={}
 for x in subset:
  if isinstance(x['annotation'],dict):
   val=str(x['annotation'].get('motif_presence','Missing'));values[val]=values.get(val,0)+1
 presence[family]=values
human_counts=pd.Series([k['family'] for k in human_key]).value_counts().to_dict()
report=[
 '# Contextual validation findings','',
 '**Run:** preflight_001; local Qwen 2.5 14B, temperature 0. **Unit:** score-blind structured model annotation of full poem text for bells or flowers/gardens. The model received no title, author, date, topic assignment, affinity value, sample stratum, or expected trend.','',
 '## Sample and annotation status','',
 f"The designed sample contains {len(expected)} unique poems (80 per family). Parsed model annotations are available for {summary['annotated_unique_poems']}; {len(summary['missing_poems'])} are missing and {summary['error_records']} returned request errors. The sample targets lexical/model agreement and disagreement, max-only, adjusted-only, broad-affinity, and missed-by-all controls; shortages were redistributed, especially in the bell adjusted-only pool. See `sample_allocation.csv`.",'',
 '| Family | Present | Absent | Uncertain / other | Annotated n |','|---|---:|---:|---:|---:|']
for fam in ('bells','flowers'):
 v=presence[fam];n=sum(v.values());p=v.get('Present',0);a=v.get('Absent',0);o=n-p-a
 report.append(f"| {fam.title()} | {p} ({p/n:.1%}) | {a} ({a/n:.1%}) | {o} ({o/n:.1%}) | {n} |" if n else f'| {fam.title()} | — | — | — | 0 |')
report += ['', 'These are **sample proportions from a model**, not candidate precision, population prevalence, or human-validated motif rates. The strata are enriched and are not representative without design weighting; the model is not ground truth.','',
 '## Provisional interpretive outputs','',
 'The model returned separate fields for expression, extent, significance, themes, symbolic functions, and motif–theme relationship. `annotation_summary.csv`, `annotation_summary_by_stratum.csv`, and `annotation_theme_function_summary.csv` report their distributions. Open-ended theme/function labels have not been merged into a validated codebook; similar phrases may refer to different readings, and a stable symbolic-function taxonomy cannot yet be claimed.','',
 f"It returned {evidence_count} evidence spans. {valid_count} ({summary['evidence_offset_rate']:.1%} if any spans were returned) have exact or uniquely recovered offsets; ambiguous repeated quotations and non-matching quotations are flagged in `feasibility_annotations.jsonl`, not silently accepted. Exact evidence coverage is a provenance check, not proof that an interpretation is correct.",'',
 '## Human review and reliability','',
 f"A blind human-review packet is ready with {sum(human_counts.values())} poems ({human_counts.get('bells',0)} bells; {human_counts.get('flowers',0)} flowers) sampled across the comparison groups. It contains complete text, motif family, and blank annotation fields; a separate key keeps strata hidden. No human annotations have been entered. Therefore no human–LLM agreement or inter-reader reliability is reported, and symbolic-function judgments remain provisional.",'',
 '## Feasibility decision','',
 'The structured task is operational and returns inspectable contextual judgments with textual evidence. This supports proceeding to a human-checked pilot. It does not establish consistent motif identification or reliable symbolic-function distinctions. Have a reader annotate the blind packet with `annotation_codebook.md`; compare only after the human labels are locked, and retain uncertainty and multiple readings.','',
 '## Files','',
 '- `feasibility_annotations.jsonl`: provisional model outputs and offset validation.','- `annotation_summary.csv` and `annotation_summary_by_stratum.csv`: distributions by family and sample stratum.','- `annotation_theme_function_summary.csv`: common open labels, not an ontology.','- `human_review_blind.csv`: blind review packet; empty annotation fields are intentional.','- `human_review_sample_key.csv`: hidden sampling-stratum key for later error analysis.','- `annotation_codebook.md` and `validation_manifest.json`: schema and run summary.']
(OUT/'CONTEXTUAL_VALIDATION_FINDINGS.md').write_text('\n'.join(report)+'\n',encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
