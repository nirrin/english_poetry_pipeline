#!/usr/bin/env python3
"""Build the frozen, stratified 100-case motif feasibility packet and 20-case review subset."""
from pathlib import Path
import hashlib,json,random,re
import pandas as pd
SEED=1798
ROOT=Path('motif_expansion/05_contextual_pilot')
SIG=Path('motif_expansion/02_screen_v1/poem_family_signals.csv')
HITS=Path('motif_expansion/02_screen_v1/lexical_hits.csv')
POEMS=Path('data/corpus/parsed_poems.parquet')
MODEL=Path('data/topics/hdbscan_soft_membership_results.csv')
FAMILIES=['birds','ghosts','rivers','maritime','celestial']
PERIODS=['1798–1839','1840–1869','1870–1899','1900–1929']
STRATA={'direct_lexical':2,'ambiguous_only':1,'model_only':1,'negative_control_neither':1}

s=pd.read_csv(SIG,keep_default_na=False); h=pd.read_csv(HITS,keep_default_na=False)
p=pd.read_parquet(POEMS).set_index('poem_id'); m=pd.read_csv(MODEL).set_index('poem_id')
# Development queue: three exact-span cases per family, excluded from the blinded sample.
dev=[]; exclude=set()
for fam,g in h.groupby('family'):
    ids=sorted(g.poem_id.astype(str).unique())
    chosen=pd.Series(ids).sample(n=min(3,len(ids)),random_state=SEED+sum(map(ord,fam))).sort_values().tolist()
    for idx,pid in enumerate(chosen,1):
        row=g[g.poem_id.astype(str)==pid].sort_values(['start','end']).iloc[0]
        text=p.loc[pid,'poem_text']; a=max(0,int(row.start)-100);b=min(len(text),int(row.end)+130); excerpt=text[a:b]
        assert excerpt[int(row.start)-a:int(row.end)-a]==row.matched_text
        meta=m.loc[pid]
        dev.append({'family':fam,'dev_case':idx,'poem_id':pid,'author':meta.author,'title':meta.poem_title,'operational_year':int(meta.year),'text_sha256':hashlib.sha256(text.encode()).hexdigest(),'hit_start':int(row.start),'hit_end':int(row.end),'matched_text':row.matched_text,'exact_context_excerpt':excerpt,'excluded_from_pilot':True})
        exclude.add((fam,pid))
pd.DataFrame(dev).to_csv(ROOT/'development_examples.csv',index=False)
# Stratified SRS without replacement; strata are disjoint by construction.
alloc=[]; key=[]; blind=[]; n=0
for fam in FAMILIES:
  for period in PERIODS:
    base=s[(s.family==fam)&(s.period==period)].copy()
    base=base[~base.poem_id.astype(str).map(lambda x:(fam,x) in exclude)]
    model_cols=['primary','hard','wm','max']
    any_model=base[model_cols].astype(bool).any(axis=1)
    masks={'direct_lexical':base.lexical_direct.astype(bool),'ambiguous_only':base.ambiguous_only.astype(bool),'model_only':~base.lexical.astype(bool)&any_model,'negative_control_neither':~base.lexical.astype(bool)&~any_model}
    for stratum,target in STRATA.items():
      pool=base.loc[masks[stratum]].sort_values('poem_id')
      cell_seed=SEED+sum(map(ord,f'{fam}|{period}|{stratum}'))
      chosen=pool.sample(n=min(target,len(pool)),random_state=cell_seed).sort_values('poem_id') if len(pool) else pool
      alloc.append({'family':fam,'period':period,'stratum':stratum,'target_n':target,'pool_n':len(pool),'selected_n':len(chosen),'selection_probability':len(chosen)/len(pool) if len(pool) else None,'random_seed':SEED,'cell_seed':cell_seed,'deficit':target-len(chosen)})
      for r in chosen.itertuples(index=False):
        n+=1; old=f'MX{n:03d}'; pid=str(r.poem_id); text=p.loc[pid,'poem_text']; meta=m.loc[pid]
        title=str(meta.poem_title); author=str(meta.author)
        title_embedded=bool(title.strip() and title.casefold() in text.casefold())
        author_embedded=bool(author.split() and re.search(r'(?im)^\s*(?:by\s+)?'+re.escape(author.split()[0])+r'\b',text[:500]))
        key.append({'allocation_case_id':old,'poem_id':pid,'family':fam,'period':period,'stratum':stratum,'selection_probability':len(chosen)/len(pool) if len(pool) else None,'pool_n':len(pool),'selected_n':len(chosen),'random_seed':SEED,'text_sha256':hashlib.sha256(text.encode()).hexdigest(),'author':author,'title':title,'operational_year':int(meta.year),'selected_model_signals':';'.join(c for c in model_cols if bool(getattr(r,c))),'title_string_embedded_in_text':title_embedded,'author_first_name_at_text_start':author_embedded,'duplicate_case_across_families':False})
        blind.append({'allocation_case_id':old,'family':fam,'poem_text':text})
# Opaque IDs independent of family/period/stratum; keep crosswalk inside sealed key materials.
rng=random.Random(SEED+999); numbers=rng.sample(range(100000,999999),len(key)); cross={x['allocation_case_id']:f'P-{num}' for x,num in zip(key,numbers)}
keydf=pd.DataFrame(key); keydf['case_id']=keydf.allocation_case_id.map(cross)
keydf['duplicate_case_across_families']=keydf.poem_id.duplicated(False)
keydf=keydf[['case_id','allocation_case_id','poem_id','family','period','stratum','selection_probability','pool_n','selected_n','random_seed','text_sha256','author','title','operational_year','selected_model_signals','title_string_embedded_in_text','author_first_name_at_text_start','duplicate_case_across_families']]
bdf=pd.DataFrame(blind); bdf['case_id']=bdf.allocation_case_id.map(cross); bdf=bdf[['case_id','family','poem_text']].sample(frac=1,random_state=SEED).reset_index(drop=True)
pd.DataFrame(alloc).to_csv(ROOT/'pilot_allocation.csv',index=False)
keydf.to_csv(ROOT/'pilot_key.csv',index=False)
bdf.to_csv(ROOT/'pilot_blind.csv',index=False)
# Keep old-to-opaque mapping with the key, not with the blind packet.
pd.DataFrame({'allocation_case_id':list(cross),'case_id':list(cross.values())}).to_csv(ROOT/'pilot_case_id_crosswalk.csv',index=False)
# Human subset: one case per period/family, rotating across the four selection strata, sampled before opening model output.
subset=[]
for fam in FAMILIES:
  for i,period in enumerate(PERIODS):
    stratum=list(STRATA)[i]
    pool=keydf[(keydf.family==fam)&(keydf.period==period)&(keydf.stratum==stratum)].sort_values('case_id')
    assert len(pool)>0,(fam,period,stratum)
    subset.append(pool.sample(n=1,random_state=SEED+sum(map(ord,f'{fam}|{period}|human'))).iloc[0])
reviewkey=pd.DataFrame(subset)
reviewkey[['case_id','allocation_case_id','poem_id','family','period','stratum','text_sha256','author','title','operational_year']].to_csv(ROOT/'pilot_review_selection_key.csv',index=False)
review=reviewkey[['case_id','family']].merge(bdf,on=['case_id','family'],validate='one_to_one').sample(frac=1,random_state=SEED+73).reset_index(drop=True)
review.to_csv(ROOT/'pilot_review_20_blind.csv',index=False)
fields=['motif_presence','subtypes','expression','extent','significance','literary_themes','symbolic_functions','motif_theme_relationship','evidence_quotes','alternative_readings','confidence','reviewer_notes','familiarity_or_identification']
form=pd.DataFrame({'case_id':review.case_id,**{x:['']*len(review) for x in fields}})
form.to_csv(ROOT/'pilot_review_20_form.csv',index=False)
status={'status':'sample_frozen; separate LLM pilot may proceed; human labels remain pending','random_seed':SEED,'target_cases':100,'actual_cases':len(bdf),'unique_poem_ids':int(keydf.poem_id.nunique()),'duplicate_case_across_families':int(keydf.duplicate_case_across_families.sum()),'reviewer_subset_n':len(review),'reviewer_subset_design':'one case per family-period, rotating direct/ambiguous/model-only/neither strata; selected before joining predictions','pilot_key_separate':True}
(ROOT/'pilot_sample_manifest.json').write_text(json.dumps(status,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(status,indent=2))
