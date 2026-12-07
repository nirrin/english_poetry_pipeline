#!/usr/bin/env python3
"""Freeze and audit accessible inputs for the three motif harmonization plan."""
from __future__ import annotations
import hashlib, json, platform, subprocess, sys, zipfile
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'hidden_motifs/runs/three_motif_harmonization_final/00_provenance'
CANON = ROOT / 'hidden_motifs/inputs/canonical_poems.parquet'
CANON_SOURCE = ROOT / 'data/corpus/parsed_poems.parquet'
SEG = ROOT / 'hidden_motifs/runs/preflight_001/04_segment_provenance/analysis_segments.parquet'
DATES = ROOT / 'hidden_motifs/runs/preflight_001/04_segment_provenance/poem_dates.csv'
HITS = ROOT / 'hidden_motifs/runs/preflight_001/diagnostics/lexical_hits.csv'
SCORES = ROOT / 'data/topics/hdbscan_soft_membership_results.csv'
EXPANSION = ROOT / 'motif_expansion_feasibility_review.zip'

def sha_bytes(b: bytes) -> str: return hashlib.sha256(b).hexdigest()
def sha_file(p: Path) -> str: return sha_bytes(p.read_bytes())
def git(*args):
    try: return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()
    except Exception: return 'unavailable'

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    poems = pd.read_parquet(CANON)
    source_poems = pd.read_parquet(CANON_SOURCE)
    scores = pd.read_csv(SCORES, low_memory=False)
    segments = pd.read_parquet(SEG)
    dates = pd.read_csv(DATES, low_memory=False)
    hits = pd.read_csv(HITS, low_memory=False)
    assert poems.poem_id.is_unique and scores.poem_id.is_unique
    source_poems=source_poems.set_index('poem_id')
    assert set(source_poems.index)==set(poems.poem_id), 'workspace canonical IDs differ from frozen motif snapshot'
    text_equal=sum(str(source_poems.at[r.poem_id,'poem_text'])==str(r.poem_text) for r in poems.itertuples())
    assert text_equal==len(poems), 'workspace canonical text differs from frozen motif snapshot'
    assert set(poems.poem_id) == set(scores.poem_id), 'canonical/model IDs differ'
    pidx = poems.set_index('poem_id')
    text_hashes = {str(r.poem_id): sha_bytes(str(r.poem_text).encode('utf-8')) for r in poems.itertuples()}
    bad_segments=[]
    for r in segments.itertuples():
        t=str(pidx.at[r.poem_id,'poem_text'])
        if not (0 <= int(r.start_char) <= int(r.end_char) <= len(t)) or t[int(r.start_char):int(r.end_char)] != r.segment_text:
            bad_segments.append(str(r.segment_id))
    assert not bad_segments, f'{len(bad_segments)} segment offsets/texts mismatch'
    bad_hits=[]
    for r in hits.itertuples():
        if r.poem_id not in pidx.index: bad_hits.append('missing_poem'); continue
        t=str(pidx.at[r.poem_id,'poem_text'])
        if not (0 <= int(r.start) <= int(r.end) <= len(t)) or t[int(r.start):int(r.end)] != r.matched_text:
            bad_hits.append(str(r.poem_id))
    ids=set(poems.poem_id)
    year_bad=int((poems.set_index('poem_id').year.astype(str).reindex(scores.set_index('poem_id').index).values != scores.set_index('poem_id').year.astype(str).values).sum())
    author_bad=int((poems.set_index('poem_id').author.astype(str).reindex(scores.set_index('poem_id').index).values != scores.set_index('poem_id').author.astype(str).values).sum())
    with zipfile.ZipFile(EXPANSION) as z:
        signals=pd.read_csv(z.open('motif_expansion_feasibility/02_retrieval/poem_family_signals.csv'))
        expansion_hits_bytes=z.read('motif_expansion_feasibility/02_retrieval/lexical_hits.csv')
        expansion_hits=pd.read_csv(__import__('io').BytesIO(expansion_hits_bytes))
        archive_manifest=json.loads(z.read('motif_expansion_feasibility/00_baseline/input_manifest.json'))
    principal=signals[signals.family.isin(['bells','flowers','birds'])].copy()
    principal['lexical']=principal.lexical.astype(bool)
    baseline={f:int(g.loc[g.lexical,'poem_id'].nunique()) for f,g in principal.groupby('family')}
    union=int(principal.loc[principal.lexical,'poem_id'].nunique())
    pair_count=int(principal.loc[principal.lexical,['poem_id','family']].drop_duplicates().shape[0])
    bad_expansion_hits=[]
    for r in expansion_hits.itertuples():
        if r.poem_id not in pidx.index: bad_expansion_hits.append('missing_poem'); continue
        t=str(pidx.at[r.poem_id,'poem_text'])
        if not (0 <= int(r.start) <= int(r.end) <= len(t)) or t[int(r.start):int(r.end)] != r.matched_text:
            bad_expansion_hits.append(str(r.poem_id))
    principal_hits=expansion_hits[expansion_hits.family.isin(['bells','flowers','birds'])]
    principal_signal_pairs=int(principal[['poem_id','family']].drop_duplicates().shape[0])
    assert len(signals)==84861 and principal_signal_pairs==36369
    assert signals[['poem_id','family']].duplicated().sum()==0
    date_id_match=set(dates.poem_id)==set(poems.poem_id)
    date_year_mismatch=int((pd.to_numeric(dates.set_index('poem_id').operational_year.reindex(poems.poem_id),errors='coerce').fillna(-999).to_numpy() != pd.to_numeric(poems.set_index('poem_id').year,errors='coerce').fillna(-999).to_numpy()).sum())
    summary={'created_utc':datetime.now(timezone.utc).isoformat(),'git_commit':git('rev-parse','HEAD'),'git_status':git('status','--short'),'python':platform.python_version(),
      'canonical':{'path':str(CANON.relative_to(ROOT)),'sha256':sha_file(CANON),'rows':len(poems),'unique_poem_ids':poems.poem_id.nunique(),'poem_text_sha256_count':len(set(text_hashes.values())),'authors':poems.author.nunique(),'columns':list(poems.columns)},
      'workspace_canonical':{'path':str(CANON_SOURCE.relative_to(ROOT)),'sha256':sha_file(CANON_SOURCE),'rows':len(source_poems),'id_set_matches_frozen_snapshot':True,'exact_text_matches':text_equal},
      'model_scores':{'path':str(SCORES.relative_to(ROOT)),'sha256':sha_file(SCORES),'rows':len(scores),'unique_ids':scores.poem_id.nunique(),'id_set_matches_canonical':set(scores.poem_id)==ids,'author_mismatches':author_bad,'year_mismatches':year_bad},
      'segments':{'path':str(SEG.relative_to(ROOT)),'sha256':sha_file(SEG),'rows':len(segments),'unique_segment_ids':segments.segment_id.nunique(),'exact_offset_text_mismatches':len(bad_segments),'segmentation_versions':sorted(map(str,segments.segmentation_version.unique()))},
      'date_register':{'path':str(DATES.relative_to(ROOT)),'sha256':sha_file(DATES),'rows':len(dates),'unique_poem_ids':dates.poem_id.nunique(),'id_set_matches_canonical':date_id_match,'operational_year_mismatches':date_year_mismatch,'bibliographic_date_verified':False},
      'lexical_hits':{'path':str(HITS.relative_to(ROOT)),'sha256':sha_file(HITS),'rows':len(hits),'families':hits.family.value_counts().to_dict(),'missing_or_bad_exact_offsets':len(bad_hits)},
      'expansion_archive':{'path':str(EXPANSION.relative_to(ROOT)),'sha256':sha_file(EXPANSION),'signals_rows':len(signals),'signal_unique_pair_count':signals[['poem_id','family']].drop_duplicates().shape[0],'principal_family_signal_pairs':principal_signal_pairs,'family_counts':signals.family.value_counts().to_dict(),'source_manifest_reference_count_table_status':'see immutable archived input_manifest.json'},
      'expansion_lexical_hits':{'rows':len(expansion_hits),'principal_family_rows':len(principal_hits),'principal_family_poem_family_pairs':int(principal_hits[['poem_id','family']].drop_duplicates().shape[0]),'exact_offset_text_mismatches':len(bad_expansion_hits),'sha256_of_uncompressed_csv':sha_bytes(expansion_hits_bytes)},
      'principal_lexical_baseline':{'candidate_poems_by_family':baseline,'distinct_union':union,'poem_family_pairs':pair_count,'expected_counts_per_plan':{'bells':989,'flowers':3747,'birds':3273,'distinct_union':5581,'poem_family_pairs':8009}},
      'scope_limitations':['First-publication dates are operational metadata, not individually bibliographically verified.','Corpus lineage and duplicate/version treatment are not fully established by these files.','Preflight lexical hits were checked against the canonical text snapshot but require family/subtype-specific review.','No sealed keys were opened or emitted.']}
    (OUT/'input_manifest.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
    pd.DataFrame([{'poem_id':k,'poem_text_sha256_utf8':v} for k,v in text_hashes.items()]).to_csv(OUT/'canonical_text_hashes.csv',index=False)
    print(json.dumps({k:v for k,v in summary.items() if k!='scope_limitations'},indent=2,ensure_ascii=False))
if __name__=='__main__': main()
