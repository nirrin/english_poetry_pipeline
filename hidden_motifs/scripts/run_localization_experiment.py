#!/usr/bin/env python3
"""Summarize lexical motif span localization on exact analysis segments."""
from pathlib import Path
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'hidden_motifs/runs/preflight_001'
OUT=RUN/'04_segment_provenance/localization'
OUT.mkdir(parents=True,exist_ok=True)

hits=pd.read_csv(RUN/'diagnostics/lexical_hits.csv')
segments=pd.read_parquet(RUN/'04_segment_provenance/analysis_segments.parquet')
poems=pd.read_parquet(ROOT/'hidden_motifs/inputs/canonical_poems.parquet')
scores=pd.read_csv(ROOT/'hidden_motifs/inputs/hdbscan_soft_membership_results.csv')

# Scope families to their predeclared family-relevant final-facet scores.
facets={'bells':[56], 'flowers':[4,46,53], 'seasonal':[5,8,38]}
affinity={}
for family,ids in facets.items():
    for kind in ('soft_weighted_mean','soft_max'):
        cols=[]
        for fid in ids:
            pref=f'{kind}__F{fid:02d}__'
            match=[c for c in scores.columns if c.startswith(pref)]
            if len(match)!=1: raise ValueError(f'{family}/{kind}/F{fid:02d}: {match}')
            cols += match
        affinity[(family,kind)]=scores.set_index('poem_id')[cols].max(axis=1)

segments['start_char']=pd.to_numeric(segments.start_char)
segments['end_char']=pd.to_numeric(segments.end_char)
segments['word_count']=pd.to_numeric(segments.word_count)
seg_groups={str(pid):g.sort_values('start_char') for pid,g in segments.groupby('poem_id',sort=False)}
poem_meta=poems[['poem_id','poem_title','author','poem_text']].copy()
year=scores[['poem_id','year']]
poem_meta=poem_meta.merge(year,on='poem_id',validate='one_to_one')
poem_meta['word_count']=poem_meta.poem_text.fillna('').str.findall(r"\b[\w’'-]+\b").str.len()
meta=poem_meta.set_index('poem_id').to_dict('index')

rows=[]
for (pid,fam),h in hits.groupby(['poem_id','family'],sort=False):
    pid=str(pid); sg=seg_groups.get(pid)
    if sg is None: raise ValueError(f'Missing exact analysis segments for {pid}')
    starts=h.start.astype(int).to_numpy(); ends=h.end.astype(int).to_numpy()
    hit_segment_indices=set()
    for s in sg.itertuples(index=False):
        if np.any((starts < int(s.end_char)) & (ends > int(s.start_char))):
            hit_segment_indices.add(int(s.segment_index))
    nseg=len(sg); n_hit=len(hit_segment_indices); occurrences=len(h)
    m=meta[pid]
    nwords=int(m['word_count'])
    n_occ100=occurrences*100/nwords if nwords else np.nan
    recurring=n_hit>=2
    # A one-segment poem may still contain several mentions; keep mention and
    # segment recurrence distinct so “single passage” is not misread as one hit.
    rec={
        'poem_id':pid,'family':fam,'poem_title':m['poem_title'],'author':m['author'],'year':m['year'],
        'word_count':nwords,'segment_count':nseg,'motif_segment_count':n_hit,
        'segment_coverage':n_hit/nseg if nseg else np.nan,'motif_occurrence_count':occurrences,
        'occurrences_per_100_words':n_occ100,'single_segment_poem':nseg==1,
        'single_passage':n_hit==1,'recurs_across_segments':recurring,
        'recurrence_class':'recurring_across_segments' if recurring else ('single_passage' if n_hit==1 else 'no_hit_segment'),
        'ambiguous_span_count':int(h.tier.eq('ambiguous').sum()),
        'direct_span_count':int(h.tier.eq('direct').sum()),
        'ambiguous_only_candidate':bool(h.tier.eq('ambiguous').all()),
        'family_affinity_weighted_mean':float(affinity[(fam,'soft_weighted_mean')].loc[pid]),
        'family_affinity_max':float(affinity[(fam,'soft_max')].loc[pid]),
        'max_minus_weighted_mean_affinity':float(affinity[(fam,'soft_max')].loc[pid]-affinity[(fam,'soft_weighted_mean')].loc[pid]),
    }
    # Audit all source spans and annotate each with its analysis segment index.
    span_segments=[]
    for a,b in zip(starts,ends):
        span_segments.append(next((int(s.segment_index) for s in sg.itertuples(index=False) if int(s.start_char)<=a and b<=int(s.end_char)),None))
    rec['hit_segment_indices']=';'.join(str(x) for x in sorted(hit_segment_indices))
    rec['span_segment_indices']=';'.join('NA' if x is None else str(x) for x in span_segments)
    rows.append(rec)

loc=pd.DataFrame(rows).sort_values(['family','poem_id']).reset_index(drop=True)
loc.to_csv(OUT/'lexical_localization.csv',index=False)

summary=[]
for fam,g in loc.groupby('family',sort=False):
    summary.append({
        'family':fam,'lexical_candidate_poems':len(g),
        'multi_segment_candidate_poems':int(g.motif_segment_count.ge(2).sum()),
        'single_segment_candidate_poems':int(g.single_segment_poem.sum()),
        'single_passage_poems':int(g.single_passage.sum()),
        'recurring_across_segments_poems':int(g.recurs_across_segments.sum()),
        'single_passage_occurrence_rate':float(g.single_passage.mean()),
        'recurring_occurrence_rate':float(g.recurs_across_segments.mean()),
        'median_segment_coverage':float(g.segment_coverage.median()),
        'median_occurrences_per_100_words':float(g.occurrences_per_100_words.median()),
        'mean_occurrences_per_100_words':float(g.occurrences_per_100_words.mean()),
        'mean_affinity_max_minus_weighted_mean':float(g.max_minus_weighted_mean_affinity.mean()),
        'median_affinity_max_minus_weighted_mean':float(g.max_minus_weighted_mean_affinity.median()),
        'ambiguous_only_candidate_poems':int(g.ambiguous_only_candidate.sum()),
        'poems_with_any_ambiguous_span':int(g.ambiguous_span_count.gt(0).sum()),
        'leading_author':str(g.author.value_counts().index[0]),
        'leading_author_share':float(g.author.value_counts(normalize=True).iloc[0]),
        'author_hhi':float((g.author.value_counts(normalize=True)**2).sum()),
    })
pd.DataFrame(summary).to_csv(OUT/'localization_summary.csv',index=False)

loc['weighted_mean_supported']=loc.family_affinity_weighted_mean.ge(.65)
loc['max_supported']=loc.family_affinity_max.ge(.65)
loc.groupby(['family','recurs_across_segments'],dropna=False).agg(
    candidate_poems=('poem_id','size'),median_segment_coverage=('segment_coverage','median'),
    weighted_mean_support_rate=('weighted_mean_supported','mean'),max_support_rate=('max_supported','mean'),
    mean_weighted_mean_affinity=('family_affinity_weighted_mean','mean'),
    mean_max_affinity=('family_affinity_max','mean')
).reset_index().to_csv(OUT/'localization_by_detection.csv',index=False)

loc.groupby(['family','author'],dropna=False).agg(candidate_poems=('poem_id','size'),
    recurring_rate=('recurs_across_segments','mean'),median_coverage=('segment_coverage','median'),
    median_occurrences_per_100_words=('occurrences_per_100_words','median')).reset_index().to_csv(OUT/'localization_by_author.csv',index=False)

loc['length_bin']=pd.qcut(loc.word_count,5,duplicates='drop')
bylen=loc.groupby(['family','length_bin'],observed=True).agg(
    candidate_poems=('poem_id','size'),median_words=('word_count','median'),
    median_segment_count=('segment_count','median'),multi_segment_rate=('recurs_across_segments','mean'),
    median_segment_coverage=('segment_coverage','median'),median_occurrences_per_100_words=('occurrences_per_100_words','median'),
    ambiguous_only_rate=('ambiguous_only_candidate','mean'),median_max_minus_weighted_mean=('max_minus_weighted_mean_affinity','median')
).reset_index()
bylen['length_bin']=bylen.length_bin.astype(str)
bylen.to_csv(OUT/'localization_by_length.csv',index=False)

# Additional segment-count and ambiguity controls, still descriptive.
byseg=loc.assign(segment_count_bin=pd.cut(loc.segment_count,[-1,1,2,4,8,10000],labels=['1','2','3–4','5–8','9+']))
byseg.groupby(['family','segment_count_bin'],observed=False).agg(candidate_poems=('poem_id','size'),
    recurring_rate=('recurs_across_segments','mean'),median_coverage=('segment_coverage','median')).reset_index().to_csv(OUT/'localization_by_segment_count.csv',index=False)
loc.groupby(['family','ambiguous_only_candidate'],dropna=False).agg(candidate_poems=('poem_id','size'),
    recurring_rate=('recurs_across_segments','mean'),median_coverage=('segment_coverage','median'),
    median_occurrences_per_100_words=('occurrences_per_100_words','median')).reset_index().to_csv(OUT/'localization_by_ambiguity.csv',index=False)
print(pd.DataFrame(summary).to_json(orient='records',indent=2))
