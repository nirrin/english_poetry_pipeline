#!/usr/bin/env python3
"""Create the fresh matched three-family panel and masked reader packet.

Sampling keys are private; this script never prints them. Run once in a trusted
workspace. The outputs are immutable and the command refuses an existing run.
"""
import csv, hashlib, json, secrets, zipfile, re
from pathlib import Path
import pandas as pd

R=Path(__file__).resolve().parents[1]
BASE=R/'hidden_motifs/runs/three_motif_harmonization_final'
OUT=BASE/'03_common_panel'; PRIVATE=BASE/'private_keys'; PACKETS=BASE/'reader_packets'
ZIP=R/'motif_expansion_feasibility_review.zip'
FAMILIES=['bells','flowers','birds']; PERIODS=['1798–1839','1840–1869','1870–1899','1900–1929']
TARGET={'direct_lexical':4,'ambiguous_only':2,'model_only':2,'neither':2}
SEED=1798
def text_hash(s):return hashlib.sha256(str(s).encode('utf-8')).hexdigest()
def old_exposures():
 ids=set(); hashes=set(); sources=[]
 files=[R/'motif_expansion/05_contextual_pilot/pilot_key.csv',R/'hidden_motifs/runs/preflight_001/03_retrieval/contextual_validation/sample_key.csv',R/'hidden_motifs/runs/preflight_001/04_segment_provenance/with_segments/feasibility_sample_key.csv',R/'hidden_motifs/runs/preflight_001/diagnostics/feasibility_sample_key.csv',R/'hidden_motifs/runs/preflight_001/03_retrieval/contextual_validation/human_review_sample_key.csv',R/'hidden_motifs/runs/preflight_002/01_human_review/locked/human_review_sample_key.csv',R/'hidden_motifs/runs/three_motif_harmonization_final/private_keys_superseded_pre_inference/common_sample_key.csv']
 for p in files:
  if not p.exists():continue
  d=pd.read_csv(p,keep_default_na=False)
  if 'poem_id' in d: ids.update(d.poem_id.astype(str))
  if 'text_sha256' in d: hashes.update(d.text_sha256.astype(str))
  sources.append({'path':str(p.relative_to(R)),'rows':len(d),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 # Legacy expansion blind packet carries its own poems/case IDs.
 p=R/'motif_expansion/05_contextual_pilot/pilot_blind.csv'
 if p.exists():
  d=pd.read_csv(p,keep_default_na=False)
  hashes.update(d.poem_text.map(text_hash));sources.append({'path':str(p.relative_to(R)),'rows':len(d),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 # Original human blind packet: exclude all shown text, not only selected key IDs.
 for p in [R/'hidden_motifs/runs/preflight_001/03_retrieval/contextual_validation/human_review_blind.csv',R/'hidden_motifs/runs/preflight_002/01_human_review/private_blind/human_review_blind.csv']:
  if p.exists():
   d=pd.read_csv(p,keep_default_na=False)
   if 'poem_id' in d:ids.update(d.poem_id.astype(str))
   if 'poem_text' in d:hashes.update(d.poem_text.map(text_hash))
   sources.append({'path':str(p.relative_to(R)),'rows':len(d),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 # Exclude works explicitly set in the existing proposal examples (italicized titles only).
 poems=pd.read_parquet(R/'hidden_motifs/inputs/canonical_poems.parquet')
 for p in [R/'hidden_motifs/inputs/current_proposal.md',R/'hidden_motifs/runs/preflight_003/04_proposal/research_proposal_v1_2_final.md']:
  if not p.exists():continue
  body=p.read_text(errors='ignore');italic={x.strip().casefold() for x in re.findall(r'\*([^*]+)\*',body)}
  matched=[]
  for r in poems.itertuples():
   title=str(r.poem_title).strip().casefold()
   if len(title)>=4 and title in italic:
    ids.add(str(r.poem_id));matched.append(str(r.poem_id))
  sources.append({'path':str(p.relative_to(R)),'rows':len(matched),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'exclusion_basis':'poem title explicitly italicized in proposal'})
 return ids,hashes,sources
def main():
 for p in [OUT,PRIVATE,PACKETS]:
  if p.exists():raise FileExistsError(f'Refusing to overwrite {p}')
 for p in [OUT,PRIVATE,PACKETS]:p.mkdir(parents=True,mode=0o700)
 poems=pd.read_parquet(R/'hidden_motifs/inputs/canonical_poems.parquet')
 pidx=poems.set_index('poem_id',drop=False); old_ids,old_hashes,exposure_sources=old_exposures()
 with zipfile.ZipFile(ZIP) as z: sig=pd.read_csv(z.open('motif_expansion_feasibility/02_retrieval/poem_family_signals.csv'))
 # Recompute frozen four-flag sampling strata; adjusted affinities do not enter.
 sig['lexical']=sig['lexical'].astype(bool);sig['lexical_direct']=sig['lexical_direct'].astype(bool);sig['ambiguous_only']=sig['ambiguous_only'].astype(bool)
 for c in ['primary','hard','wm','max']:sig[c]=sig[c].astype(bool)
 assert (sig.lexical==(sig.lexical_direct|sig.ambiguous_only)).all()
 sig['stratum']='neither'; sig.loc[~sig.lexical & (sig[['primary','hard','wm','max']].any(axis=1)),'stratum']='model_only';sig.loc[sig.ambiguous_only,'stratum']='ambiguous_only';sig.loc[sig.lexical_direct,'stratum']='direct_lexical'
 sig['text_sha256']=sig.poem_id.map(lambda x:text_hash(pidx.at[x,'poem_text']))
 sig['prior_exposed']=sig.poem_id.astype(str).isin(old_ids)|sig.text_sha256.isin(old_hashes)
 eligible=sig[~sig.prior_exposed].copy(); rng=pd.Series(range(len(eligible)))
 # Reproducible SRS without replacement within each family-period-stratum cell.
 import random
 rand=random.Random(SEED); selected=[]; pools=[]
 for fam in FAMILIES:
  for per in PERIODS:
   for st,n in TARGET.items():
    cell=eligible[(eligible.family==fam)&(eligible.period==per)&(eligible.stratum==st)].copy().sort_values('poem_id')
    N=len(cell); pools.append({'family':fam,'period':per,'stratum':st,'eligible_pool_n':N,'target_n':n,'feasible':N>=n})
    if N<n: raise RuntimeError(f'Insufficient non-exposed pool in a required cell; no substitution allowed ({fam}/{per}/{st}, {N}<{n})')
    chosen=rand.sample(cell.index.tolist(),n)
    for ix in chosen:
     row=cell.loc[ix]; selected.append({'poem_id':row.poem_id,'family':fam,'period':per,'stratum':st,'pool_n':N,'selection_probability':n/N,'text_sha256':row.text_sha256})
 df=pd.DataFrame(selected)
 seg=pd.read_parquet(R/'hidden_motifs/runs/preflight_001/04_segment_provenance/analysis_segments.parquet')
 segment_map={pid:g.sort_values('start_char')[['segment_id','segment_text']].to_dict('records') for pid,g in seg.groupby('poem_id')}
 # Select 1 case per family × period × stratum before inference; greedily avoid repeated poems.
 chosen=[]; used=set()
 for fam in FAMILIES:
  for per in PERIODS:
   for st in TARGET:
    c=df[(df.family==fam)&(df.period==per)&(df.stratum==st)].sort_values('poem_id')
    fresh=c[~c.poem_id.isin(used)]
    row=(fresh if len(fresh) else c).iloc[0].to_dict(); chosen.append(row);used.add(row['poem_id'])
 review=pd.DataFrame(chosen)
 case_ids=[secrets.token_hex(8) for _ in range(len(df))]
 df['case_id']=case_ids
 case_map={(r.poem_id,r.family):r.case_id for r in df.itertuples()}
 df['poem_text_sha256']=df.text_sha256
 allocation=df[['case_id','poem_id','family','period','stratum','pool_n','selection_probability','text_sha256']].copy()
 allocation.to_csv(PRIVATE/'common_sample_key.csv',index=False)
 pd.DataFrame(pools).to_csv(OUT/'common_sample_pool_audit.csv',index=False)
 allocation.drop(columns=['poem_id','stratum','text_sha256']).to_csv(OUT/'common_sample_allocation.csv',index=False)
 blind=[]
 for row in df.itertuples():blind.append({'case_id':row.case_id,'family':row.family,'poem_text':pidx.at[row.poem_id,'poem_text'],'analysis_segments_json':json.dumps(segment_map[row.poem_id],ensure_ascii=False,separators=(',',':'))})
 pd.DataFrame(blind).to_csv(OUT/'common_panel_blind.csv',index=False)
 rblind=[]
 for row in review.itertuples():
  cid=case_map[(row.poem_id,row.family)];rblind.append({'case_id':cid,'family':row.family,'poem_text':pidx.at[row.poem_id,'poem_text'],'analysis_segments_json':json.dumps(segment_map[row.poem_id],ensure_ascii=False,separators=(',',':'))})
 pd.DataFrame(rblind).to_csv(PACKETS/'common_review_48_blind.csv',index=False)
 form=pd.DataFrame(rblind)
 for c in ['motif_presence','subtypes','expression','extent','significance','presence_evidence_ids','literary_themes','symbolic_functions','motif_theme_links','function_status','ambiguities_or_alternative_readings','confidence','coverage_status','reader_notes']:form[c]=''
 form.to_csv(PACKETS/'common_review_48_form.csv',index=False)
 # Hash-lock both packets before model inference; no predictions or scores are included.
 manifest={'design':'SRS without replacement per family × fixed period × frozen stratum','seed':SEED,'target_n':len(df),'masked_review_target_n':len(rblind),'masked_subset_rule':'one selected case per family-period-stratum, greedily avoids repeated canonical poem IDs','all_cells_feasible_after_exclusions':all(x['feasible'] for x in pools),'prior_exposed_ids_excluded_n':len(old_ids),'prior_exposed_text_hashes_excluded_n':len(old_hashes),'exposure_source_manifests':exposure_sources,'private_key_path':'private_keys/common_sample_key.csv','common_panel_sha256':hashlib.sha256((OUT/'common_panel_blind.csv').read_bytes()).hexdigest(),'reader_packet_sha256':hashlib.sha256((PACKETS/'common_review_48_blind.csv').read_bytes()).hexdigest(),'reader_form_sha256':hashlib.sha256((PACKETS/'common_review_48_form.csv').read_bytes()).hexdigest(),'case_ids_generated_randomly':True,'keys_not_printed':True,'locked_before_inference':True}
 (OUT/'sample_lock.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
 (PRIVATE/'exclusion_register.json').write_text(json.dumps({'excluded_known_poem_ids_n':len(old_ids),'excluded_known_text_hashes_n':len(old_hashes),'sources':exposure_sources,'individual_keys_private':True},indent=2)+'\n')
 print(json.dumps({'selected_cases':len(df),'reader_cases':len(rblind),'all_cells_feasible':manifest['all_cells_feasible_after_exclusions'],'cells':len(pools),'known_exposure_sources':len(exposure_sources),'lock_written':True},indent=2))
if __name__=='__main__':main()
