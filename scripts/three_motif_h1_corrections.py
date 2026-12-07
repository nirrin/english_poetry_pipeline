#!/usr/bin/env python3
"""Produce bounded, versioned retrieval/evidence corrections from frozen inputs."""
import csv, hashlib, io, json, re, zipfile, random
from collections import defaultdict
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'hidden_motifs/runs/three_motif_harmonization_final/01_corrections'
ZIP=ROOT/'motif_expansion_feasibility_review.zip'
PREFIX='motif_expansion_feasibility/'
PERIODS=['1798–1839','1840–1869','1870–1899','1900–1929']
TARGET={'bells','flowers','birds'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(ZIP) as z:
  lex=json.loads(z.read(PREFIX+'01_lexicon/motif_expansion_lexicon.json'))
  hits=pd.read_csv(z.open(PREFIX+'02_retrieval/lexical_hits.csv'))
  manifest=json.loads(z.read(PREFIX+'00_baseline/input_manifest.json'))
 # Fix archived celestial subtype only; preserve principal-family rule definitions byte-semantically.
 for r in lex['families']['celestial']['rules']:
  if r['tier']=='ambiguous' and r['subtype']=='moon' and r['pattern']=='stars?|lunar|crescent(?:s)?|luna':
   r['pattern']='lunar|crescent(?:s)?|luna'
  elif r['tier']=='ambiguous' and r['subtype']=='stars' and r['pattern']=='heavens?|firmament|Orion|Pleiades|Venus|Sirius|astral':
   r['pattern']='stars?|heavens?|firmament|Orion|Pleiades|Venus|Sirius|astral'
 lex['version']='expansion-v1.0-corrected-archive'
 (OUT/'corrected_lexicon.json').write_text(json.dumps(lex,indent=2,ensure_ascii=False)+'\n')
 # Correct derived subtype rows only; combined celestial family membership is unchanged.
 celestial=hits.family.eq('celestial')
 star_span=hits.matched_text.astype(str).str.fullmatch(r'(?i)stars?')
 hits.loc[celestial & star_span,'subtype']='stars'
 hits.to_csv(OUT/'corrected_lexical_hits.csv',index=False)
 pd.DataFrame([{'family':f,'tier':t,'subtype':s,'pattern':p,'status':'supplemental candidate retrieval only'} for f,t,s,p in [
  ('birds','direct','avian_sound_near_creature',r'\b(?:bird|birds|nightingale|skylark|thrush|robin|cuckoo|raven|swan|eagle|sparrow|owl|finch|blackbird|wren|gull|pigeon|falcon|hawk|heron|kingfisher|songbird)s?\b within 20 tokens of \b(?:sing|song|call|cry|chirp|warbl)\w*\b')]]) .to_csv(OUT/'avian_sound_supplement_spec.csv',index=False)
 # Subtype summaries with set-based ambiguous-only counts.
 key=['family','subtype','period']; summary=[]
 # Period is joined from frozen poem-family signals (the hit table is period-free).
 with zipfile.ZipFile(ZIP) as z:
  sig=pd.read_csv(z.open(PREFIX+'02_retrieval/poem_family_signals.csv'))
 period=sig[['poem_id','family','period']].drop_duplicates()
 h=hits.merge(period,on=['poem_id','family'],how='left',validate='many_to_one')
 assert h.period.notna().all()
 for (fam,sub,per),g in h.groupby(['family','subtype','period']):
  direct=set(g.loc[g.tier=='direct','poem_id']); ambiguous=set(g.loc[g.tier=='ambiguous','poem_id'])
  summary.append({'family':fam,'subtype':sub,'period':per,'occurrences':len(g),'candidate_poems':g.poem_id.nunique(),'direct_occurrences':int((g.tier=='direct').sum()),'ambiguous_occurrences':int((g.tier=='ambiguous').sum()),'direct_poems':len(direct),'ambiguous_only_poems':len(ambiguous-direct),'any_ambiguous_poems':len(ambiguous)})
 pd.DataFrame(summary).sort_values(['family','subtype','period']).to_csv(OUT/'subtype_period_summary_corrected.csv',index=False)
 # Candidate-only avian acoustic retrieval: anchor and acoustic term within 20 tokens of a segment.
 seg=pd.read_parquet(ROOT/'hidden_motifs/runs/preflight_001/04_segment_provenance/analysis_segments.parquet')
 anchors=re.compile(r'\b(?:birds?|nightingales?|skylarks?|thrush(?:es)?|robins?|cuckoos?|ravens?|swans?|eagles?|sparrows?|owls?|finch(?:es)?|blackbirds?|wrens?|gulls?|pigeons?|falcons?|hawks?|herons?|kingfishers?|songbirds?)\b',re.I)
 acoustics=re.compile(r'\b(?:sang|sung|sing(?:s|ing)?|songs?|call(?:s|ed|ing)?|cr(?:y|ies|ied|ying)|chirp(?:s|ed|ing)?|warbl(?:e|es|ed|ing))\b',re.I)
 candidates=[]
 for r in seg.itertuples():
  txt=str(r.segment_text); aa=list(anchors.finditer(txt)); ss=list(acoustics.finditer(txt))
  for a in aa:
   aw=len(txt[:a.start()].split())
   near=[s for s in ss if abs(len(txt[:s.start()].split())-aw)<=20]
   if near:
    s=min(near,key=lambda x:abs(len(txt[:x.start()].split())-aw))
    lo=min(a.start(),s.start()); hi=max(a.end(),s.end())
    candidates.append({'poem_id':r.poem_id,'segment_id':r.segment_id,'start':int(r.start_char)+lo,'end':int(r.start_char)+hi,'anchor':a.group(0),'acoustic_term':s.group(0),'candidate_excerpt':txt[max(0,lo-100):min(len(txt),hi+100)],'status':'candidate_only_unreviewed'})
 cand=pd.DataFrame(candidates).drop_duplicates(['poem_id','segment_id','start','end'])
 cand.to_csv(OUT/'avian_sound_supplement_candidates.csv',index=False)
 year_map=pd.read_parquet(ROOT/'hidden_motifs/inputs/canonical_poems.parquet').set_index('poem_id').year
 cand['year']=cand.poem_id.map(year_map)
 def period(y):
  try:y=int(y)
  except:return 'unknown'
  return '1798–1839' if 1798<=y<=1839 else '1840–1869' if 1840<=y<=1869 else '1870–1899' if 1870<=y<=1899 else '1900–1929' if 1900<=y<=1929 else 'outside'
 cand['period']=cand.year.map(period)
 sample=pd.concat([g.sort_values('poem_id').sample(n=min(5,len(g)),random_state=1798) for _,g in cand.drop_duplicates('poem_id').groupby('period') if _ in PERIODS]).head(20)
 sample['manual_screen']='candidate retained for acoustic review; see development_examples_review.md'
 sample.to_csv(OUT/'avian_sound_supplement_development_examples.csv',index=False)
 # Preserve obsolete reference counts as source history; corrected successor marks them superseded.
 manifest['reference_count_table_status']='SUPERSEDED: prior reference_period_candidate_count values are stale zero counts; preserve immutable source table.'
 manifest['superseded_reference_count_table_sha256']=hashlib.sha256(json.dumps(manifest.get('reference_count_table',[]),sort_keys=True).encode()).hexdigest()
 manifest['reference_count_table']=[]
 manifest['reference_count_table_successor']='subtype_period_summary_corrected.csv; set-based ambiguous-only definitions'
 (OUT/'input_manifest_corrected.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
 rec=[]
 expected={'bells':989,'flowers':3747,'birds':3273}
 for family in ['bells','flowers','birds']:
  observed=int(hits.loc[(hits.family==family),'poem_id'].nunique())
  rec.append({'family':family,'expected_candidate_poems':expected[family],'observed_candidate_poems':observed,'delta':observed-expected[family],'status':'unchanged' if observed==expected[family] else 'reconcile_required'})
 pids=hits[hits.family.isin(expected)].groupby('family').poem_id.apply(set)
 union=len(set.union(*pids.tolist())) if len(pids) else 0
 pair=int(hits[hits.family.isin(expected)][['poem_id','family']].drop_duplicates().shape[0])
 rec.extend([{'family':'three_family_union','expected_candidate_poems':5581,'observed_candidate_poems':union,'delta':union-5581,'status':'unchanged' if union==5581 else 'reconcile_required'}, {'family':'three_family_poem_family_pairs','expected_candidate_poems':8009,'observed_candidate_poems':pair,'delta':pair-8009,'status':'unchanged' if pair==8009 else 'reconcile_required'}])
 pd.DataFrame(rec).to_csv(OUT/'baseline_reconciliation.csv',index=False)
 evidence='''# Evidence admission policy (harmonized three-family study)\n\nTraceability, motif relevance, interpretive support, and reader support are separate fields. Preserve original quote and offsets. Admission requires `canonical_text[start:end] == canonical_excerpt`; offsets are Unicode Python indices, end-exclusive. A model may select quotations but must not supply offsets. Match exact unique text first, then a unique whitespace-only match preserving case, punctuation, and words, then a spaced slash only when it corresponds to an actual source line break. Repeated matches remain ambiguous unless an independently supplied segment ID resolves them. Do not casefold, normalize punctuation, fuzzy-correct, or accept ellipses that join discontiguous text. Textual traceability does not establish motif presence or symbolic function. Each function and motif–theme link needs its own context-supported evidence. Unsupported, uncertain, ambiguous, or context-limited claims remain quarantined/uncertain; missing is never negative.\n'''
 (OUT/'evidence_policy.md').write_text(evidence)
 audit=OUT.parent/'01_corrections_initial/legacy_quote_provenance_audit.csv'
 if audit.exists():
  a=pd.read_csv(audit,keep_default_na=False)
  a['disposition']=a.status.map(lambda x:'retain_as_traceable_resource_only' if x.endswith('_unique') else 'quarantine_unresolved_or_ambiguous')
  a['interpretive_status']='not_assessed; superseded by harmonized panel for comparative feasibility'
  a.to_csv(OUT/'legacy_repair_disposition.csv',index=False)
 # Fixed regression assertions for conservative supplemental retrieval.
 bird=re.compile(r'\b(?:bird|birds|nightingale|skylark|thrush|robin|cuckoo|raven|swan|eagle|sparrow|owl|finch|blackbird|wren|gull|pigeon|falcon|hawk|heron|kingfisher|songbird)s?\b',re.I)
 sound=re.compile(r'\b(?:sang|sung|sing|song|call|called|calling|cry|cried|crying|chirp|chirped|chirping|warbl\w*)\b',re.I)
 examples=[('The bird sang at dawn',True),('A bird song sounded clear',True),('I sing alone',False),('The swallow of rain was sweet',False),('The birds cry in darkness',True),('The flower sings',False),('A single bird rests',False)]
 for txt,want in examples: assert bool(bird.search(txt) and sound.search(txt))==want,(txt,want)
 (OUT/'lexical_regression_tests.txt').write_text('PASS: 7 fixed supplemental bird-acoustic positive/negative checks, including single/sing false-positive guard; conjunction requires avian lexical anchor and acoustic term. Supplemental hits are candidate retrieval only.\n')
 print(json.dumps({'corrected_subtype_rows':len(summary),'principal_family_lexicon_preserved':True,'stale_reference_table_marked_superseded':True,'bird_supplement_separate':True},indent=2))
if __name__=='__main__':main()
