from pathlib import Path
import pandas as pd, numpy as np, json, hashlib, re, itertools
ROOT=Path('.')
O=Path('motif_expansion')
S=O/'02_screen_v1'
OUT=S
hits=pd.read_csv(S/'lexical_hits.csv',keep_default_na=False)
sig=pd.read_csv(S/'poem_family_signals.csv',keep_default_na=False)
model=pd.read_csv('data/topics/hdbscan_soft_membership_results.csv')
poems=pd.read_parquet('data/corpus/parsed_poems.parquet')
segments=pd.read_parquet('hidden_motifs/runs/preflight_001/04_segment_provenance/analysis_segments.parquet')
lex=json.loads(Path('motif_expansion/01_lexicon/motif_expansion_lexicon.json').read_text())
# Full text integrity and offset audit.
text=poems.set_index('poem_id').poem_text
errors=[]
for r in hits.itertuples(index=False):
    t=text.get(r.poem_id)
    if t is None or r.start<0 or r.end>len(t) or t[r.start:r.end]!=r.matched_text:
        errors.append((r.poem_id,r.start,r.end,r.matched_text))
assert not errors, f'{len(errors)} invalid hit offsets; first={errors[:2]}'
hits['matched_lower']=hits.matched_text.str.casefold()
# Reconcile legacy reference candidate sets by poem-family identity and hit-level offsets.
ref=pd.read_csv('hidden_motifs/runs/preflight_001/diagnostics/lexical_hits.csv',keep_default_na=False)
recs=[]
for fam in ['bells','flowers']:
    a=hits[hits.family==fam]; b=ref[ref.family==fam]
    aset=set(a.poem_id); bset=set(b.poem_id)
    arecords={(r.poem_id,int(r.start),int(r.end),str(r.matched_text).casefold()) for r in a.itertuples()}
    brecords={(r.poem_id,int(r.start),int(r.end),str(r.matched_text).casefold()) for r in b.itertuples()}
    recs.append({'family':fam,'new_candidate_poems':len(aset),'reference_candidate_poems':len(bset),'same_candidate_poem_ids':len(aset&bset),'new_only_poems':len(aset-bset),'reference_only_poems':len(bset-aset),'candidate_id_jaccard':len(aset&bset)/len(aset|bset),'new_hit_spans':len(arecords),'reference_hit_spans':len(brecords),'exact_hit_span_intersection':len(arecords&brecords),'new_only_spans':len(arecords-brecords),'reference_only_spans':len(brecords-arecords),'reconciliation':'Compared without changing archived reference; differences retained for manual inspection'})
pd.DataFrame(recs).to_csv(OUT/'reference_reconciliation.csv',index=False)
# M2 period, decade, author concentration summaries.
for groupcol,filename in [('period','family_period_summary.csv'),('decade','family_decade_summary.csv')]:
    rows=[]
    grouper=['family',groupcol]
    for (fam,key),g in sig.groupby(grouper,dropna=False):
        row={'family':fam,groupcol:key,'poems':len(g),'author_labels_all':int(g.author.nunique()),'candidates':int(g.lexical.sum()),'direct_candidates':int(g.lexical_direct.sum()),'ambiguous_only_candidates':int(g.ambiguous_only.sum()),'candidate_rate':float(g.lexical.mean())}
        if groupcol=='period':
            cand=g[g.lexical]; counts=cand.author.value_counts(); shares=counts/counts.sum() if len(counts) else counts
            row.update(candidate_author_labels=int(len(counts)),leading_author=str(counts.index[0]) if len(counts) else '',leading_author_count=int(counts.iloc[0]) if len(counts) else 0,leading_author_share=float(shares.iloc[0]) if len(shares) else None,author_hhi=float((shares**2).sum()) if len(shares) else None,effective_authors=float(1/(shares**2).sum()) if len(shares) else None,author_balanced_candidate_rate=float(g.groupby('author').lexical.mean().mean()),leave_leader_out_rate=float(g[g.author!=counts.index[0]].lexical.mean()) if len(counts)>1 else None)
        rows.append(row)
    pd.DataFrame(rows).to_csv(OUT/filename,index=False)
# all-author rows including zero candidate counts, full corpus and by period
all_auth=[]
for fam in sig.family.unique():
    for (period,author),g in sig[sig.family==fam].groupby(['period','author'],dropna=False):
        all_auth.append({'family':fam,'period':period,'author':author,'eligible_poems':len(g),'candidate_poems':int(g.lexical.sum()),'direct_candidate_poems':int(g.lexical_direct.sum()),'candidate_rate':float(g.lexical.mean())})
pd.DataFrame(all_auth).to_csv(OUT/'family_author_summary.csv',index=False)
# Explicit period sensitivity for each candidate set.
sens=[]
for (fam,period),g in sig.groupby(['family','period']):
    cand=g[g.lexical]; vc=cand.author.value_counts(); shares=vc/vc.sum() if len(vc) else vc
    leader=vc.index[0] if len(vc) else None
    byauth=g.groupby('author').lexical.agg(['sum','size'])
    sens.append({'family':fam,'period':period,'eligible_poems':len(g),'candidates':int(g.lexical.sum()),'candidate_author_labels':len(vc),'leading_author':leader or '', 'leading_author_n':int(vc.iloc[0]) if len(vc) else 0,'leading_author_share':float(shares.iloc[0]) if len(vc) else None,'author_hhi':float((shares**2).sum()) if len(vc) else None,'effective_authors':float(1/(shares**2).sum()) if len(vc) else None,'author_balanced_candidate_rate':float((byauth['sum']/byauth['size']).mean()),'candidate_rate_without_leader':float(g[g.author!=leader].lexical.mean()) if len(vc)>1 else None})
pd.DataFrame(sens).to_csv(OUT/'family_author_sensitivity.csv',index=False)
# Subtype/term counts, with poem counts per tier and per period.
ph=hits.merge(model[['poem_id','year']],on='poem_id',how='left',validate='many_to_one')
ph['period']=pd.cut(ph.year,[1798,1840,1870,1900,1930],right=False,labels=['1798–1839','1840–1869','1870–1899','1900–1929'])
sub=[]
for (fam,subtype,period),g in ph.groupby(['family','subtype','period'],observed=True):
    sub.append({'family':fam,'subtype':subtype,'period':str(period),'occurrences':len(g),'candidate_poems':g.poem_id.nunique(),'direct_occurrences':int((g.tier=='direct').sum()),'ambiguous_occurrences':int((g.tier=='ambiguous').sum()),'direct_poems':g.loc[g.tier=='direct','poem_id'].nunique(),'ambiguous_only_poems':g.loc[g.tier=='ambiguous','poem_id'].nunique()})
pd.DataFrame(sub).to_csv(OUT/'subtype_period_summary.csv',index=False)
term=ph.groupby(['family','tier','subtype','matched_lower'],dropna=False).agg(occurrences=('poem_id','size'),candidate_poems=('poem_id','nunique')).reset_index().rename(columns={'matched_lower':'matched_term'})
term.sort_values(['family','occurrences'],ascending=[True,False]).to_csv(OUT/'lexical_term_summary.csv',index=False)
# Family overlap: pairwise and exact combination counts; no exclusive partition.
wide=sig.pivot(index='poem_id',columns='family',values='lexical').fillna(False).astype(bool)
ov=[]
for a,b in itertools.combinations(wide.columns,2):
    inter=int((wide[a]&wide[b]).sum()); union=int((wide[a]|wide[b]).sum())
    ov.append({'family_a':a,'family_b':b,'n_a':int(wide[a].sum()),'n_b':int(wide[b].sum()),'intersection':inter,'union':union,'jaccard':inter/union if union else None})
pd.DataFrame(ov).to_csv(OUT/'family_overlap.csv',index=False)
combo=wide.astype(int).astype(str).agg(''.join,axis=1).value_counts().rename_axis('family_bit_pattern').reset_index(name='poems')
combo.to_csv(OUT/'family_overlap_patterns.csv',index=False)
# M3: span -> exact segment mapping using half-open intervals; count each span uniquely.
segs_by={pid:g.sort_values(['start_char','end_char']) for pid,g in segments.groupby('poem_id',sort=False)}
maprows=[]
for h in hits.itertuples(index=False):
    sg=segs_by.get(h.poem_id)
    if sg is None: raise AssertionError(f'No segments for {h.poem_id}')
    chosen=sg[(sg.start_char<h.end)&(sg.end_char>h.start)]
    if chosen.empty: raise AssertionError(f'Unmapped hit {(h.poem_id,h.start,h.end)}')
    crossing=len(chosen)>1
    for s in chosen.itertuples():
        maprows.append({'poem_id':h.poem_id,'family':h.family,'tier':h.tier,'subtype':h.subtype,'start':h.start,'end':h.end,'matched_text':h.matched_text,'segment_id':s.segment_id,'segment_index':s.segment_index,'segment_start':s.start_char,'segment_end':s.end_char,'cross_boundary_span':crossing,'fallback_or_version':s.segmentation_version})
mp=pd.DataFrame(maprows)
mp.to_parquet('motif_expansion/03_localization/hit_segment_mapping.parquet',index=False)
# One row for each family-poem, including zero-hit cases, with localization measures.
family_map=[]
for fam in sig.family.unique():
    hh=hits[hits.family==fam]
    hh_by={pid:g for pid,g in hh.groupby('poem_id')}
    mp_by={pid:g for pid,g in mp[mp.family==fam].groupby('poem_id')}
    for row in sig[sig.family==fam].itertuples(index=False):
        sg=segs_by[row.poem_id]; g=hh_by.get(row.poem_id); mg=mp_by.get(row.poem_id)
        nseg=len(sg); words=int(sg.word_count.sum()); spans=0 if g is None else len(g)
        hitseg=set() if mg is None else set(mg.segment_id)
        # recurrence means two separate spans in two distinct segments; cross-boundary single spans do not establish it.
        per_span={} if g is None else {(int(x.start),int(x.end)):str(x.tier) for x in g.itertuples()}
        distinct_segments_by_span={sp:set(mg.loc[(mg.start==sp[0])&(mg.end==sp[1]),'segment_id']) for sp in per_span} if mg is not None else {}
        # Recurrence requires two distinct spans that occupy distinct segments.
        recurrence=False
        span_items=list(distinct_segments_by_span.items())
        for i,(spi,si) in enumerate(span_items):
            for spj,sj in span_items[i+1:]:
                if spi!=spj and any(a!=b for a in si for b in sj): recurrence=True; break
            if recurrence: break
        direct_spans=0 if g is None else int((g.tier=='direct').sum()); amb_spans=0 if g is None else int((g.tier=='ambiguous').sum())
        direct_seg=set() if mg is None else set(mg.loc[mg.tier=='direct','segment_id'])
        direct_span_items=[] if g is None else [(int(x.start),int(x.end)) for x in g[g.tier=='direct'].itertuples()]
        direct_seg_by={sp:set(mg.loc[(mg.start==sp[0])&(mg.end==sp[1]),'segment_id']) for sp in direct_span_items} if mg is not None else {}
        direct_recur=False
        ds=list(direct_seg_by.items())
        for i,(spi,si) in enumerate(ds):
            for spj,sj in ds[i+1:]:
                if spi!=spj and any(a!=b for a in si for b in sj): direct_recur=True; break
            if direct_recur: break
        family_map.append({'poem_id':row.poem_id,'family':fam,'author':row.author,'year':row.year,'period':row.period,'lexical':bool(row.lexical),'lexical_direct':bool(row.lexical_direct),'ambiguous_only':bool(row.ambiguous_only),'segment_count':nseg,'word_count':words,'span_count':spans,'direct_span_count':direct_spans,'ambiguous_span_count':amb_spans,'hit_segment_count':len(hitseg),'segment_coverage':len(hitseg)/nseg if nseg else None,'occurrences_per_100_words':100*spans/words if words else None,'recurs_across_distinct_segments':recurrence,'direct_only_recurs_across_distinct_segments':direct_recur,'single_segment_poem':nseg==1,'fallback_segment':bool(sg.segmentation_version.astype(str).str.contains('fallback',case=False).any()),'cross_boundary_span_count':int(g[['start','end']].drop_duplicates().merge(mg[mg.cross_boundary_span][['start','end']].drop_duplicates(),on=['start','end']).shape[0]) if g is not None and mg is not None else 0,'longer_than_5000_words':words>5000,'hit_segment_indices':';'.join(map(str,sorted(set(mg.segment_index)))) if mg is not None else ''})
loc=pd.DataFrame(family_map)
loc.to_csv('motif_expansion/03_localization/poem_family_localization.csv',index=False)
# Summary groups, preserve all candidate denominators and zero-hit family population.
loc['candidate_cell']=loc.lexical
sumrows=[]
for (fam,period),g in loc.groupby(['family','period'],dropna=False):
    for subset_name,sub in [('all_poems',g),('lexical_candidates',g[g.lexical]),('multi_segment_candidates',g[g.lexical & (g.segment_count>1)]),('direct_positive_multisegment',g[g.lexical_direct & (g.segment_count>1)]),('direct_hit_only_candidates',g[g.lexical_direct & (g.ambiguous_span_count==0)])]:
        cand=sub[sub.lexical]
        sumrows.append({'family':fam,'period':period,'subset':subset_name,'eligible_n':len(sub),'candidate_n':int(sub.lexical.sum()),'mean_spans':float(cand.span_count.mean()) if len(cand) else None,'median_spans':float(cand.span_count.median()) if len(cand) else None,'mean_segment_coverage':float(cand.segment_coverage.mean()) if len(cand) else None,'median_segment_coverage':float(cand.segment_coverage.median()) if len(cand) else None,'recurrence_n':int(cand.recurs_across_distinct_segments.sum()) if len(cand) else 0,'recurrence_rate':float(cand.recurs_across_distinct_segments.mean()) if len(cand) else None,'direct_only_recurrence_rate':float(cand.direct_only_recurs_across_distinct_segments.mean()) if len(cand) else None,'fallback_candidate_n':int(cand.fallback_segment.sum()) if len(cand) else 0,'single_segment_candidate_n':int(cand.single_segment_poem.sum()) if len(cand) else 0,'longer_5000_candidate_n':int(cand.longer_than_5000_words.sum()) if len(cand) else 0})
pd.DataFrame(sumrows).to_csv('motif_expansion/03_localization/localization_period_summary.csv',index=False)
allrows=[]
for fam,g in loc.groupby('family'):
    for subset_name,sub in [('all',g[g.lexical]),('direct_positive',g[g.lexical_direct]),('direct_positive_multisegment',g[g.lexical_direct & (g.segment_count>1)]),('direct_hit_only',g[g.lexical_direct & (g.ambiguous_span_count==0)]),('direct_hit_only_multisegment',g[g.lexical_direct & (g.ambiguous_span_count==0) & (g.segment_count>1)])]:
        allrows.append({'family':fam,'subset':subset_name,'candidate_n':len(sub),'raw_distinct_segment_recurrence_n':int(sub.recurs_across_distinct_segments.sum()),'raw_distinct_segment_recurrence_rate':float(sub.recurs_across_distinct_segments.mean()) if len(sub) else None,'direct_only_recurrence_n':int(sub.direct_only_recurs_across_distinct_segments.sum()),'direct_only_recurrence_rate':float(sub.direct_only_recurs_across_distinct_segments.mean()) if len(sub) else None,'multi_segment_n':int((sub.segment_count>1).sum()),'single_segment_n':int(sub.single_segment_poem.sum()),'fallback_n':int(sub.fallback_segment.sum()),'cross_boundary_span_n':int(sub.cross_boundary_span_count.sum()),'longer_5000_n':int(sub.longer_than_5000_words.sum()),'candidate_mean_coverage':float(sub.segment_coverage.mean()) if len(sub) else None,'candidate_median_coverage':float(sub.segment_coverage.median()) if len(sub) else None})
pd.DataFrame(allrows).to_csv('motif_expansion/03_localization/localization_summary.csv',index=False)
# Sensitivities: all/direct, excluding fallback and long poems; period-specific author-balanced + leave leading author out.
sens=[]
global_wc=loc[['poem_id','word_count']].drop_duplicates().set_index('poem_id').word_count
try:
    length_bins=pd.qcut(global_wc,4,labels=['Q1_shortest','Q2','Q3','Q4_longest'],duplicates='drop')
except ValueError:
    length_bins=pd.Series('all_lengths',index=global_wc.index)
loc['length_quartile']=loc.poem_id.map(length_bins.astype(str))
for fam,g in loc.groupby('family'):
    for name,sub in [('all_candidates',g[g.lexical]),('direct_tier_candidates',g[g.lexical_direct]),('candidates_no_fallback',g[g.lexical & ~g.fallback_segment]),('candidates_le_5000_words',g[g.lexical & ~g.longer_than_5000_words])]:
        sens.append({'family':fam,'sensitivity':name,'candidate_n':len(sub),'recurrence_n':int(sub.recurs_across_distinct_segments.sum()),'recurrence_rate':float(sub.recurs_across_distinct_segments.mean()) if len(sub) else None,'mean_coverage':float(sub.segment_coverage.mean()) if len(sub) else None,'median_coverage':float(sub.segment_coverage.median()) if len(sub) else None})
    for period,sub in g[g.lexical].groupby('period'):
        counts=sub.author.value_counts(); leader=counts.index[0] if len(counts) else None
        sens.append({'family':fam,'sensitivity':f'period_author_balanced:{period}','candidate_n':len(sub),'recurrence_n':int(sub.recurs_across_distinct_segments.sum()),'recurrence_rate':float(sub.groupby('author').recurs_across_distinct_segments.mean().mean()) if len(sub) else None,'mean_coverage':float(sub.groupby('author').segment_coverage.mean().mean()) if len(sub) else None,'median_coverage':float(sub.segment_coverage.median()) if len(sub) else None,'leading_author':leader or '', 'recurrence_rate_without_leader':float(sub[sub.author!=leader].recurs_across_distinct_segments.mean()) if len(sub)>0 and sub.author.nunique()>1 else None})
    for quartile,sub in g[g.lexical].groupby('length_quartile'):
        sens.append({'family':fam,'sensitivity':f'length_quartile:{quartile}','candidate_n':len(sub),'recurrence_n':int(sub.recurs_across_distinct_segments.sum()),'recurrence_rate':float(sub.recurs_across_distinct_segments.mean()) if len(sub) else None,'mean_coverage':float(sub.segment_coverage.mean()) if len(sub) else None,'median_coverage':float(sub.segment_coverage.median()) if len(sub) else None})
pd.DataFrame(sens).to_csv('motif_expansion/03_localization/localization_sensitivity.csv',index=False)
# M4 threshold/overlap and matched-budget ranking comparison.
facets={f: [int(x[1:]) for x in v['facets']] for f,v in lex['families'].items()}
model_cmp=[]; budgets=[]; thresholds=[]; rank_sets=[]
ids=model.poem_id.astype(str).to_numpy()
for fam,js in facets.items():
    cols_w={c.split('__')[1]:c for c in model.columns if c.startswith('soft_weighted_mean__')}
    cols_m={c.split('__')[1]:c for c in model.columns if c.startswith('soft_max__')}
    wmat=model[[cols_w[f'F{i:02d}'] for i in range(59)]].to_numpy(float); mmat=model[[cols_m[f'F{i:02d}'] for i in range(59)]].to_numpy(float)
    w=wmat[:,js].max(axis=1); mx=mmat[:,js].max(axis=1); bg=wmat[:,[i for i in range(59) if i not in js]].mean(axis=1); adj=w-bg
    lexset=set(hits.loc[hits.family==fam,'poem_id'].astype(str))
    primary=model.two_tier_primary_facet_id.isin(js).to_numpy(); hard=model.soft_hdbscan_hard_facet_id.isin(js).to_numpy()
    sets={'primary':primary,'hard':hard,'weighted_mean_065':w>=.65,'maximum_065':mx>=.65}
    for name,arr in sets.items():
        aset=set(ids[arr]); inter=len(aset&lexset); union=len(aset|lexset)
        model_cmp.append({'family':fam,'method':name,'eligible_n':len(ids),'lexical_candidates':len(lexset),'model_selected':len(aset),'intersection':inter,'lexical_overlap_fraction':inter/len(lexset) if lexset else None,'model_overlap_fraction':inter/len(aset) if len(aset) else None,'jaccard':inter/union if union else None,'lexical_only':len(lexset-aset),'model_only':len(aset-lexset),'missed_by_both':len(ids)-len(lexset|aset)})
    k=int((w>=.65).sum())
    for K,tag in [(k,'weighted_065_size'),(100,'fixed_100'),(250,'fixed_250'),(500,'fixed_500')]:
        if K>len(ids): continue
        selected_by_method={}
        for method,score in [('weighted_mean',w),('maximum',mx),('background_adjusted',adj)]:
            ix=np.lexsort((ids,-score))[:K]; chosen=set(ids[ix]); inter=len(chosen&lexset); ties=int(np.sum(score==score[ix[-1]])) if K else 0
            selected_by_method[method]=chosen
            budgets.append({'family':fam,'budget_type':tag,'K':K,'method':method,'lexical_candidates':len(lexset),'selected':len(chosen),'lexical_intersection':inter,'fraction_lexical_candidates_selected':inter/len(lexset) if lexset else None,'selected_lexical_fraction':inter/len(chosen) if chosen else None,'cutoff_score':float(score[ix[-1]]) if K else None,'n_tied_at_cutoff':ties,'tie_break':'stable poem_id ascending'})
        for a,b in itertools.combinations(selected_by_method,2):
            sa,sb=selected_by_method[a],selected_by_method[b]; u=sa|sb; inter=sa&sb
            rank_sets.append({'family':fam,'budget_type':tag,'K':K,'method_a':a,'method_b':b,'selection_intersection':len(inter),'selection_union':len(u),'selection_jaccard':len(inter)/len(u) if u else None,'a_only_candidates':len((sa-sb)&lexset),'b_only_candidates':len((sb-sa)&lexset),'shared_candidates':len(inter&lexset),'a_only_candidate_ids':';'.join(sorted((sa-sb)&lexset)),'b_only_candidate_ids':';'.join(sorted((sb-sa)&lexset))})
    for threshold in [.55,.60,.65,.70,.75]:
        for method,score in [('weighted_mean',w),('maximum',mx)]:
            selected=score>=threshold; aset=set(ids[selected]); inter=len(aset&lexset)
            thresholds.append({'family':fam,'method':method,'threshold':threshold,'selected_n':len(aset),'lexical_overlap':inter,'lexical_overlap_fraction':inter/len(lexset) if lexset else None,'selected_overlap_fraction':inter/len(aset) if len(aset) else None})
pd.DataFrame(model_cmp).to_csv('motif_expansion/04_model_comparison/model_overlap_summary.csv',index=False)
pd.DataFrame(budgets).to_csv('motif_expansion/04_model_comparison/matched_budget_comparison.csv',index=False)
pd.DataFrame(rank_sets).to_csv('motif_expansion/04_model_comparison/matched_budget_set_overlap.csv',index=False)
pd.DataFrame(thresholds).to_csv('motif_expansion/04_model_comparison/threshold_sensitivity.csv',index=False)
# Affinity degree audit and D-ETM coverage, by family.
wcols=[c for c in model.columns if c.startswith('soft_weighted_mean__F')]
wmat=model[wcols].to_numpy(float); degree=(wmat>=.65).sum(axis=1)
detm=[c for c in model.columns if c.startswith('detm_probability__')]
detm_avail=model[detm].notna().any(axis=1) if detm else pd.Series(False,index=model.index)
coverage=[]
for fam,js in facets.items():
    lset=set(hits.loc[hits.family==fam,'poem_id'].astype(str)); sub=model[model.poem_id.astype(str).isin(lset)]
    coverage.append({'family':fam,'candidate_n':len(sub),'detm_available_n':int(detm_avail.loc[sub.index].sum()),'detm_missing_n':int((~detm_avail.loc[sub.index]).sum()),'detm_available_rate':float(detm_avail.loc[sub.index].mean()) if len(sub) else None,'mean_affinity_degree_065':float(degree[sub.index].mean()) if len(sub) else None,'median_affinity_degree_065':float(np.median(degree[sub.index])) if len(sub) else None})
pd.DataFrame(coverage).to_csv('motif_expansion/04_model_comparison/detm_coverage_by_family.csv',index=False)
rows=[]
for period,g in model.assign(period=pd.cut(model.year,[1798,1840,1870,1900,1930],right=False,labels=['1798–1839','1840–1869','1870–1899','1900–1929']),degree=degree).groupby('period',observed=True):
    rows.append({'period':str(period),'poems':len(g),'mean_degree_065':g.degree.mean(),'median_degree_065':g.degree.median(),'zero_degree_n':int((g.degree==0).sum()),'degree_10plus_n':int((g.degree>=10).sum())})
pd.DataFrame(rows).to_csv('motif_expansion/04_model_comparison/affinity_degree_audit.csv',index=False)
# Stable-ID examples expose disagreement pools without treating any pool as labeled truth.
examples=[]
hits_by_pid={pid:g for pid,g in hits.groupby('poem_id')}
for fam,g in sig.groupby('family'):
    any_model=g[['primary','hard','wm','max']].astype(bool).any(axis=1)
    pools={
      'lexical_only_no_global_model':g[g.lexical.astype(bool)&~any_model],
      'primary_or_hard_only_model':g[~g.lexical.astype(bool)&(g.primary.astype(bool)|g.hard.astype(bool))],
      'maximum_only_model':g[~g.lexical.astype(bool)&g['max'].astype(bool)&~g.primary.astype(bool)&~g.hard.astype(bool)&~g.wm.astype(bool)],
      'weighted_affinity_only_model':g[~g.lexical.astype(bool)&g.wm.astype(bool)&~g.primary.astype(bool)&~g.hard.astype(bool)],
      'lexical_model_overlap':g[g.lexical.astype(bool)&any_model],
      'missed_by_all':g[~g.lexical.astype(bool)&~any_model]}
    for kind,pool in pools.items():
        for r in pool.sort_values('poem_id').head(5).itertuples(index=False):
            hh=hits_by_pid.get(r.poem_id)
            terms='; '.join(hh[hh.family==fam].matched_text.astype(str).head(4)) if hh is not None and len(hh[hh.family==fam]) else ''
            examples.append({'family':fam,'disagreement_type':kind,'poem_id':r.poem_id,'author':r.author,'year_operational_proxy':r.year,'poem_title':getattr(r,'poem_title',''),'lexical_terms':terms,'primary':bool(r.primary),'hard':bool(r.hard),'weighted_mean_065':bool(r.wm),'maximum_065':bool(getattr(r,'max'))})
pd.DataFrame(examples).to_csv('motif_expansion/04_model_comparison/retrieval_disagreement_examples.csv',index=False)
print('M2/M3/M4 outputs generated; offsets validated:',len(hits),'hits;',len(mp),'hit-segment links')
print(pd.DataFrame(recs).to_string(index=False))
