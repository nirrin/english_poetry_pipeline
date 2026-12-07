#!/usr/bin/env python3
"""Build mutually exclusive score-blind motif review samples and prompts."""
from pathlib import Path
import json
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'hidden_motifs/runs/preflight_001'
OUT=RUN/'03_retrieval/contextual_validation'
OUT.mkdir(parents=True,exist_ok=True)
ov=pd.read_csv(RUN/'diagnostics/lexical_overlap_by_poem.csv')
poems=pd.read_parquet(ROOT/'hidden_motifs/inputs/canonical_poems.parquet')
scores=pd.read_csv(ROOT/'hidden_motifs/inputs/hdbscan_soft_membership_results.csv')
texts=poems[['poem_id','poem_text']].merge(scores[['poem_id','year']],on='poem_id',validate='one_to_one')
texts=texts[texts.poem_text.fillna('').str.strip().ne('')].copy()
texts['word_count']=texts.poem_text.str.findall(r"\b[\w’'-]+\b").str.len()
mean_affinity=scores.set_index('poem_id')[[c for c in scores if c.startswith('soft_weighted_mean__F')]].mean(axis=1)
targets={'lexical_and_weighted_mean_agreement':8,'lexical_only':16,'affinity_only':12,'maximum_only':12,'adjusted_affinity_only':12,'high_general_affinity':10,'missed_by_all_controls':10}
definitions={
 'bells':'Bell, chime, knell, carillon, belfry, or bell-like ringing sound/image. Distinguish literal/figurative bell imagery from unrelated senses (e.g. toll as fee), names, and incidental mentions.',
 'flowers':'Botanical flowers, petals, blossoms, named flowers, or gardens as concrete/figurative imagery. Distinguish botanical use from rose as rise, abstract bloom, names, and incidental mentions.'}
rng=np.random.default_rng(20261202)
chosen_all=set(); selected=[]; allocation=[]
for family in ('bells','flowers'):
 d=ov[ov.family.eq(family)].copy(); d=d[~d.poem_id.isin(chosen_all)].copy()
 for k in ('lexical','wm','max','adjusted'): d[k]=d[k].fillna(False).astype(bool)
 d['general_affinity']=d.poem_id.map(mean_affinity)
 threshold=float(mean_affinity.quantile(.90))
 masks={'lexical_and_weighted_mean_agreement':d.lexical&d.wm,
        'lexical_only':d.lexical&~d.wm,
        'affinity_only':~d.lexical&d.wm,
        'maximum_only':~d.lexical&~d.wm&d['max'],
        'adjusted_affinity_only':~d.lexical&~d.wm&~d['max']&d.adjusted}
 covered=pd.Series(False,index=d.index)
 for mask in masks.values(): covered|=mask
 masks['high_general_affinity']=~covered&d.general_affinity.ge(threshold)
 covered|=masks['high_general_affinity']
 masks['missed_by_all_controls']=~covered
 local=[]; deficits={}; pool_sizes={}
 for stratum,target in targets.items():
  pool=d[masks[stratum]&d.poem_id.isin(texts.poem_id)&d.poem_id.map(texts.set_index('poem_id').word_count).gt(0)&d.poem_id.map(texts.set_index('poem_id').poem_text.str.len()).le(100000)]
  pool_sizes[stratum]=len(pool)
  n=min(target,len(pool)); deficits[stratum]=target-n
  if n:
   picked=pool.iloc[rng.permutation(len(pool))[:n]]
   for row in picked.itertuples(index=False):
    local.append({'poem_id':row.poem_id,'family':family,'sampling_stratum':stratum,'redistributed':False,'stratum_pool_size':len(pool),'initial_target':target,'general_affinity_decile_threshold':threshold})
  allocation.append({'family':family,'stratum':stratum,'target':target,'pool_n':len(pool),'initial_selected':n,'shortfall':target-n})
 if sum(deficits.values()):
  used={x['poem_id'] for x in local}
  available={k:d[masks[k]&~d.poem_id.isin(used)&d.poem_id.isin(texts.poem_id)] for k in targets}
  need=sum(deficits.values())
  while need:
   opts=[k for k in targets if len(available[k])]
   if not opts: break
   for k in opts:
    if not need: break
    pool=available[k]; idx=int(rng.integers(len(pool))); row=pool.iloc[idx]
    local.append({'poem_id':row.poem_id,'family':family,'sampling_stratum':k,'redistributed':True,'stratum_pool_size':pool_sizes[k],'initial_target':0,'general_affinity_decile_threshold':threshold})
    available[k]=pool.drop(pool.index[idx]); need-=1
 for item in local:
  if item['poem_id'] in chosen_all: raise ValueError('Cross-family duplicate in sample')
  chosen_all.add(item['poem_id']); selected.append(item)
 got=pd.Series([x['sampling_stratum'] for x in local]).value_counts()
 for row in allocation[-len(targets):]: row['actual_selected_including_redistribution']=int(got.get(row['stratum'],0))
 for x in local: x['selection_probability']=int(got[x['sampling_stratum']])/pool_sizes[x['sampling_stratum']]

sample=pd.DataFrame(selected).merge(texts[['poem_id','poem_text','year','word_count']],on='poem_id',validate='one_to_one')
sample.drop(columns=['poem_text']).to_csv(OUT/'sample_key.csv',index=False)
pd.DataFrame(allocation).to_csv(OUT/'sample_allocation.csv',index=False)

def prompt(family,text):
 return f'''Make a provisional, evidence-grounded literary annotation of the complete poem below. Do not infer a topic-model label, historical trend, author intention, or expected result. A lexical match does not automatically constitute a motif.\n\nMotif definition ({family}): {definitions[family]}\n\nRead the entire poem. Judge whether this motif is textually present (including figurative/implicit cases), distinguishing a word-form match from a meaningful motif. Return: motif_presence Present/Absent/Uncertain; expression Literal/Figurative/Implicit/Mixed/Not_applicable/Uncertain; extent Localized/Recurring/Pervasive/Not_applicable/Uncertain; significance Incidental/Supporting/Central/Not_applicable/Uncertain. Multiple words in one passage do not establish recurrence. Identify themes independently. Relationship Direct/Contextual/Incidental/None/Uncertain; explain briefly. List symbolic functions only when supported; allow alternative readings. Provide up to three exact evidence quotations with zero-based Python Unicode code-point start and exclusive end offsets, quote exactly equal to poem_text[start:end]. For absent/uncertain, include an ambiguous candidate span if useful, otherwise [].\n\nReturn ONLY a JSON object: {{"motif_presence":"...","expression":"...","extent":"...","significance":"...","symbolic_functions":["..."],"literary_themes":["..."],"motif_theme_relationship":"...","relationship_rationale":"...","evidence":[{{"quote":"...","start":0,"end":0,"role":"..."}}],"ambiguities_or_alternative_readings":["..."],"confidence":"High|Medium|Low"}}\n\nCOMPLETE POEM TEXT:\n{text}'''

with (OUT/'annotation_requests.jsonl').open('w',encoding='utf-8') as f:
 for row in sample.itertuples(index=False): f.write(json.dumps({'poem_id':row.poem_id,'family':row.family,'prompt':prompt(row.family,row.poem_text)},ensure_ascii=False)+'\n')
category_counts={f'{a}|{b}':int(n) for (a,b),n in sample.groupby(['family','sampling_stratum']).size().items()}
print(json.dumps({'n':len(sample),'family_counts':sample.family.value_counts().to_dict(),'category_counts':category_counts},ensure_ascii=False,indent=2))
