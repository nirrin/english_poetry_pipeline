#!/usr/bin/env python3
"""Non-destructive pre-research diagnostics. Python 3.10+, numpy, pandas, scipy.
Optional --poems CSV/Parquet and --segments CSV/Parquet use the schemas in the plan.
No trained model is changed. All scores and lexical hits are exploratory.
"""
import argparse, hashlib, json, re, sys
from pathlib import Path
from itertools import combinations
import numpy as np
import pandas as pd
from scipy.stats import rankdata

METHODS = ['weighted_mean', 'mean', 'max']
FACETS = [f'F{i:02d}' for i in range(59)]
SELECTED = ['F04','F05','F07','F10','F12','F17','F20','F29','F35','F36','F38','F42','F45','F46','F48','F53','F54','F56','F58']
FAMILIES = {'bells':['F56'], 'flowers':['F04','F46','F53'], 'seasonal':['F05','F38']}
PAIRS = [('F53','F35'),('F53','F42'),('F46','F42'),('F46','F45'),('F35','F42'),('F35','F45'),('F46','F53'),('F56','F07'),('F56','F17'),('F38','F10'),('F56','F03'),('F04','F16')]
BINS = [1798,1837,1881,1901,1914,1930]
PERIODS = ['1798–1836','1837–1880','1881–1900','1901–1913','1914–1929']
# Tier 1 = relatively direct candidate words, tier 2 = ambiguous/expansion terms.
# Neither tier is ground truth. Search unaltered body text, not metadata.
LEX = {
 'bells':{'direct':r'bells?|belfr(?:y|ies)|carillons?|knells?|chimes?|chimed|chiming', 'ambiguous':r'tolls?|tolled|tolling|peals?|pealed|pealing|curfew'},
 'flowers':{'direct':r'flowers?|petals?|lil(?:y|ies)|violets?|blossoms?|blossomed|blossoming|gardens?|dais(?:y|ies)|daffodils?', 'ambiguous':r'roses?|blooms?|bloomed|blooming|buds?|budded|budding|wither(?:s|ed|ing)?'},
 'seasonal':{'direct':r'April|Maytime|springtime|autumn|winter|summer|vernal', 'ambiguous':r'springs?|springing|May|season(?:s|al)?'} }

def save(df, out, name):
    df.to_csv(out/name, index=False)

def load(path):
    return pd.read_parquet(path) if path.suffix.lower()=='.parquet' else pd.read_csv(path)

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(2**20), b''): h.update(b)
    return h.hexdigest()

def matrix(d, method):
    prefix=f'soft_{method}__'
    cols={c.split('__')[1]:c for c in d.columns if c.startswith(prefix)}
    assert set(cols)==set(FACETS), (method, set(FACETS)^set(cols))
    x=d[[cols[f] for f in FACETS]].to_numpy(float)
    assert np.isfinite(x).all() and ((x>=0)&(x<=1)).all()
    return x

def ids(d, col):
    x=d[col].to_numpy(float)
    assert np.isfinite(x).all() and (x==x.astype(int)).all()
    assert ((x>=-1)&(x<59)).all()
    return x.astype(int)

def period(year):
    return pd.cut(year, BINS, right=False, labels=PERIODS)

def concentration(authors):
    counts=authors.value_counts(); shares=counts/counts.sum() if len(counts) else counts
    return {'authors':len(counts),'largest_author':counts.index[0] if len(counts) else '', 'largest_author_share':float(shares.max()) if len(counts) else np.nan,'hhi':float((shares**2).sum()) if len(counts) else np.nan}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--csv',required=True,type=Path); p.add_argument('--html',type=Path)
    p.add_argument('--poems',type=Path); p.add_argument('--segments',type=Path)
    p.add_argument('--out',required=True,type=Path); a=p.parse_args()
    o=a.out; o.mkdir(parents=True,exist_ok=True)
    d=pd.read_csv(a.csv); n=len(d); assert d.poem_id.notna().all() and d.poem_id.is_unique
    assert d.author.notna().all() and d.year.notna().all()
    assert d.year.between(1798,1929).all()
    d['period']=period(d.year); d['decade']=(d.year//10)*10
    hard=ids(d,'soft_hdbscan_hard_facet_id'); primary=ids(d,'two_tier_primary_facet_id'); valid=hard>=0
    macro=d.two_tier_primary_macro_id.to_numpy(int)
    assert ((macro>=-1)&(macro<=12)).all()
    m={key:matrix(d,key) for key in METHODS}; x=m['weighted_mean']; k=x.shape[1]
    assert (m['max']+1e-6>=m['mean']).all() and (m['max']+1e-6>=x).all()
    manifest={'csv_sha256':sha(a.csv),'poems':n,'authors':d.author.nunique(),'nonoutliers':int(valid.sum()),'hard_primary_disagree':int((hard!=primary).sum()),'thresholds':{'multi':.65,'abstain':.55,'margin':.05},'python':sys.version,'numpy':np.__version__,'pandas':pd.__version__}
    audit=[]; flags=[]
    for method,z in m.items():
        top=z.argmax(1); sorted_z=np.sort(z,axis=1); best=sorted_z[:,-1]; gap=best-sorted_z[:,-2]; ties=(z==best[:,None]).sum(1)>1
        audit.append({'method':method,'hard_match_n':int((top[valid]==hard[valid]).sum()),'hard_match_rate':float((top[valid]==hard[valid]).mean()),'own_median':float(np.median(z[valid,hard[valid]])),'top_ties':int(ties.sum()),'multi':int(((z>=.65).sum(1)>=2).sum()),'abstain':int((best<.55).sum()),'ambiguous':int((gap<.05).sum())})
        if method=='weighted_mean':
            for col,expected in [('soft_hdbscan_multi_topic',(z>=.65).sum(1)>=2),('soft_hdbscan_abstained',best<.55),('soft_hdbscan_ambiguous',gap<.05),('soft_hdbscan_residual_outlier',~valid),('two_tier_is_outlier',~valid)]:
                # The final comparison is diagnostic only: stages may differ legitimately.
                if col in d:
                    actual=d[col]; assert pd.api.types.is_bool_dtype(actual), col
                    flags.append({'field':col,'mismatch_n':int((actual.to_numpy()!=expected).sum())})
    save(pd.DataFrame(audit),o,'aggregation_audit.csv'); save(pd.DataFrame(flags),o,'flag_audit.csv')
    pc=[c for c in d if c.startswith('detm_probability__')]; assert len(pc)==30
    theta=d[pc]; present=theta.notna().all(axis=1); partial=theta.notna().any(axis=1)&~present
    assert not partial.any(); assert pd.api.types.is_bool_dtype(d.detm_profile_present)
    assert np.array_equal(present.to_numpy(),d.detm_profile_present.to_numpy())
    assert np.isfinite(theta[present]).all().all() and theta[present].ge(0).all().all() and theta[present].le(1).all().all()
    manifest['detm_present']=int(present.sum()); manifest['detm_max_sum_error']=float((theta[present].sum(axis=1)-1).abs().max())
    cov=d.assign(detm_present=present)
    for group in ['author','period','decade']:
        save(cov.groupby(group,observed=True).detm_present.agg(n='size',modeled='sum',coverage='mean').reset_index(),o,f'detm_coverage_{group}.csv')
    if a.html:
        raw=a.html.read_text(encoding='utf-8'); match=re.search(r'<script\b[^>]*id="two-tier-soft-membership-review-json"[^>]*>(.*?)</script>',raw,re.S); assert match,'Missing dashboard JSON'
        payload=json.loads(match.group(1)); h=pd.DataFrame(payload['poems']).set_index('poem_id'); assert h.index.is_unique and set(h.index)==set(d.poem_id)
        h=h.loc[d.poem_id]; manifest['html_sha256']=sha(a.html); manifest['html_hard_mismatches']=int((h.hard_facet_id.to_numpy()!=hard).sum())
        for method in METHODS:
            hz=np.asarray([r[method] for r in h.membership_scores_by_method],float)
            assert hz.shape==m[method].shape
            manifest[f'html_{method}_max_abs_diff']=float(np.abs(hz-m[method]).max())
        manifest['html_pre_export_audit']=payload.get('pre_export_audit'); manifest['html_summary_by_method']=payload.get('summary_by_method')
    y=x>=.65; degree=y.sum(1); pair_counts=degree*(degree-1)//2
    manifest.update({'pair_occurrences':int(pair_counts.sum()),'degree_ge10':int((degree>=10).sum()),'pair_share_degree_ge10':float(pair_counts[degree>=10].sum()/max(1,pair_counts.sum()))})
    save(pd.DataFrame({'degree':degree}).value_counts().sort_index().rename('poems').reset_index(),o,'degree_distribution.csv')
    frows=[]
    for j,f in enumerate(FACETS):
        hit=y[:,j]; ph=primary==j; hh=hard==j
        frows.append({'facet':f,'label':next(c.split('__',2)[2] for c in d if c.startswith(f'soft_weighted_mean__{f}__')),'hard_count':int(hh.sum()),'primary_count':int(ph.sum()),'primary_pct_all':float(ph.mean()*100),'wm_support':int(hit.sum()),'wm_non_top':int((hit&(x.argmax(1)!=j)).sum()),'wm_multi':int((hit&(degree>=2)).sum()),'max_support':int((m['max'][:,j]>=.65).sum()),'primary_and_wm':int((ph&hit).sum()),'hard_and_wm':int((hh&hit).sum()),**concentration(d.loc[hit,'author'])})
    save(pd.DataFrame(frows),o,'facet_summary.csv')
    save(pd.crosstab(d.two_tier_primary_facet_id,d.two_tier_primary_macro_id).reset_index(),o,'observed_primary_facet_macro_crosstab.csv')
    # Five score representations. E: pair-specific residuals are calculated separately below.
    row_mean=x.mean(1); other=(x.sum(1)[:,None]-x)/(k-1)
    centered=x-other; sd=x.std(1,ddof=0)
    z=np.divide(x-row_mean[:,None],sd[:,None],out=np.zeros_like(x),where=sd[:,None]>1e-12)
    percentile=rankdata(x,axis=0,method='average')/n
    versions={'raw':x,'background':centered,'within_poem_z':z,'facet_percentile':percentile}
    # Target-specific residual: remove linear dependence on mean of the OTHER facets.
    residual=np.empty_like(x)
    for j in range(k):
        g=other[:,j]; design=np.column_stack([np.ones(n),g]); residual[:,j]=x[:,j]-design@np.linalg.lstsq(design,x[:,j],rcond=None)[0]
    versions['residual']=residual
    corr=np.corrcoef(x,rowvar=False); manifest['mean_pairwise_raw_correlation']=float(corr[np.triu_indices(k,1)].mean())
    pd.DataFrame(corr,index=FACETS,columns=FACETS).to_csv(o/'raw_correlation.csv')
    save(d[['poem_id','author','year','period']].assign(mean_affinity=row_mean,supported_facets=degree,pair_occurrences=pair_counts),o,'poem_affinity_diagnostics.csv')
    # Match raw per-facet support counts exactly to compare ranked representations.
    # Stable poem_id tie-breaking is reproducible, not a substantive distinction.
    # Zero support remains zero. Percentile is monotonic, so ranks normally coincide with raw.
    matched={}
    for name,v in versions.items():
        hit=np.zeros_like(y); idkey=d.poem_id.to_numpy(str)
        for j in range(k):
            count=int(y[:,j].sum()); order=np.lexsort((idkey,-v[:,j])); hit[order[:count],j]=True
        matched[name]=hit if name!='raw' else y
    def pair_stats(hit,i,j):
        aa=hit[:,i]; bb=hit[:,j]; both=aa&bb; ni=int(aa.sum()); nj=int(bb.sum()); nb=int(both.sum())
        return {'n_a':ni,'n_b':nj,'joint':nb,'conditional_b_given_a':nb/ni if ni else np.nan,'lift':nb*n/(ni*nj) if ni*nj else np.nan,'joint_degree_ge5':int((both&(degree>=5)).sum()),'joint_degree_ge10':int((both&(degree>=10)).sum()),**concentration(d.loc[both,'author'])}
    pairs=[]; trends=[]; selected_rows=[]; rankings=[]
    for name,v in versions.items():
        for f in SELECTED:
            j=int(f[1:]); order=np.lexsort((d.poem_id.to_numpy(str),-v[:,j]))[:20]
            for rank,ii in enumerate(order,1): rankings.append({'method':name,'facet':f,'rank':rank,'poem_id':d.poem_id.iloc[ii],'score':v[ii,j],'raw_score':x[ii,j],'degree':degree[ii]})
        for f,g in PAIRS:
            i,j=int(f[1:]),int(g[1:]); hits=matched[name]; both=hits[:,i]&hits[:,j]
            common=(x.sum(1)-x[:,i]-x[:,j])/(k-2); design=np.column_stack([np.ones(n),common]); pair_r=x[:,[i,j]]-design@np.linalg.lstsq(design,x[:,[i,j]],rcond=None)[0]
            pairs.append({'method':name,'facet_a':f,'facet_b':g,'score_corr':float(np.corrcoef(v[:,i],v[:,j])[0,1]),'pair_residual_raw_corr':float(np.corrcoef(pair_r,rowvar=False)[0,1]),**pair_stats(hits,i,j)})
            frame=d[['period','author']].assign(a=hits[:,i],b=hits[:,j],joint=both)
            for period_name,sub in frame.groupby('period',observed=True):
                no=sub[sub.author!='Felicia Hemans']; aa=int(sub.a.sum()); ab=int(sub.joint.sum()); per_author=sub.groupby('author').joint.mean(); cond=sub[sub.a].groupby('author').b.mean()
                trends.append({'method':name,'facet_a':f,'facet_b':g,'period':period_name,'n':len(sub),'n_a':aa,'joint':ab,'joint_rate':sub.joint.mean(),'equal_author_joint_rate':per_author.mean(),'without_hemans_joint_rate':no.joint.mean(),'conditional_b_given_a':ab/aa if aa else np.nan,'equal_author_conditional':cond.mean(),'authors_with_a':len(cond)})
    save(pd.DataFrame(pairs),o,'specificity_pair_comparison.csv'); save(pd.DataFrame(trends),o,'specificity_period_comparison.csv'); save(pd.DataFrame(rankings),o,'candidate_rankings.csv')
    for name,v in versions.items():
        for f in SELECTED:
            j=int(f[1:]); selected_rows.append(pd.DataFrame({'poem_id':d.poem_id,'method':name,'facet':f,'score':v[:,j],'matched_support':matched[name][:,j]}))
    save(pd.concat(selected_rows,ignore_index=True),o,'selected_scores.csv')
    sensitivity=[]
    for t in [.45,.50,.55,.60,.65,.70,.75]:
        hit=x>=t; dg=hit.sum(1); sensitivity.append({'threshold':t,'no_support':int((dg==0).sum()),'multi':int((dg>=2).sum()),'F53_F35_joint':int((hit[:,53]&hit[:,35]).sum())})
    save(pd.DataFrame(sensitivity),o,'threshold_sensitivity.csv')
    # Preserve independently retrieved spans and explicit no-match rows.
    if a.poems:
        poems=load(a.poems); assert {'poem_id','poem_text'}<=set(poems); assert poems.poem_id.is_unique and set(poems.poem_id)==set(d.poem_id)
        assert poems.poem_text.notna().all() and poems.poem_text.str.strip().ne('').all()
        manifest['poems_sha256']=sha(a.poems)
        def matches(text):
            for family,tiers in LEX.items():
                for tier,pattern in tiers.items():
                    for hit in re.finditer(r'(?<!\w)(?:'+pattern+r')(?!\w)',text,re.I):
                        yield family,tier,hit.start(),hit.end(),hit.group(),text[max(0,hit.start()-100):min(len(text),hit.end()+100)]
        rows=[]
        for r in poems.itertuples(index=False):
            for f,t,b,e,w,c in matches(r.poem_text): rows.append((r.poem_id,f,t,b,e,w,c))
        hits=pd.DataFrame(rows,columns=['poem_id','family','tier','start','end','matched_text','context']); save(hits,o,'lexical_hits.csv')
        idx=d[['poem_id','author','year','decade','period']].copy(); comp=[]; strata=[]
        for family,fs in FAMILIES.items():
            js=[int(f[1:]) for f in fs]; group=hits[hits.family==family]; lx=idx.poem_id.isin(group.poem_id).to_numpy(); direct=idx.poem_id.isin(group.loc[group.tier=='direct','poem_id']).to_numpy()
            wm=y[:,js].any(1); mx=(m['max'][:,js]>=.65).any(1); pr=np.isin(primary,js); hc=np.isin(hard,js)
            fr=idx.assign(family=family,lexical=lx,lexical_direct=direct,primary=pr,hard=hc,wm=wm,max=mx,degree=degree,adjusted=matched['background'][:,js].any(1))
            fr['stratum']=np.select([lx&wm,lx&~wm&mx,lx&~wm&~mx,~lx&wm,~lx&~wm&mx,~lx&~wm&~mx&(pr|hc)],['lex_wm','lex_max_only','lex_no_affinity','wm_no_lex','max_no_lex','assignment_only'],default='missed_all')
            comp.append(fr)
            # Small feasibility sample; review blind to system scores; no claim of population recall.
            for name,sub in fr.groupby('stratum'):
                sample=sub.sample(min(12,len(sub)),random_state=42).copy(); sample['stratum_size']=len(sub); sample['sample_size']=len(sample); sample['inclusion_probability']=len(sample)/len(sub); strata.append(sample)
        comp=pd.concat(comp,ignore_index=True); save(comp,o,'lexical_overlap_by_poem.csv');
        summaries=[]
        for (family,period_name),sub in comp.groupby(['family','period'],observed=True):
            lx=sub.lexical; summaries.append({'family':family,'period':period_name,'poems':len(sub),'lexical_candidates':int(lx.sum()),'direct_candidates':int(sub.lexical_direct.sum()),'lex_and_wm':int((lx&sub.wm).sum()),'lex_and_max':int((lx&sub['max']).sum()),'lex_and_primary':int((lx&sub.primary).sum()),'lex_without_any_model':int((lx&~(sub.wm|sub['max']|sub.primary|sub.hard)).sum()),**concentration(sub.loc[lx,'author'])})
        save(pd.DataFrame(summaries),o,'lexical_period_summary.csv')
        s=pd.concat(strata,ignore_index=True); save(s,o,'feasibility_sample_key.csv'); blind=s[['poem_id','family']].merge(poems[['poem_id','poem_text']],on='poem_id',validate='many_to_one'); blind=blind.sample(frac=1,random_state=42).assign(motif_present='',extent='',function='',evidence='',notes=''); save(blind,o,'feasibility_sample_blind.csv')
        if a.segments:
            seg=load(a.segments); assert {'poem_id','segment_id','segment_index','segment_text','start_char','end_char','word_count'}<=set(seg)
            assert not seg.duplicated(['poem_id','segment_id']).any() and not seg.duplicated(['poem_id','segment_index']).any()
            assert set(seg.poem_id)==set(d.poem_id)
            joined=seg.merge(poems[['poem_id','poem_text']],on='poem_id',validate='many_to_one'); assert all(0<=r.start_char<r.end_char<=len(r.poem_text) and r.poem_text[r.start_char:r.end_char]==r.segment_text for r in joined.itertuples(index=False))
            ordered=seg.sort_values(['poem_id','start_char']); prev=ordered.groupby('poem_id').end_char.shift(); assert not (ordered.start_char<prev).any(), 'Use non-overlapping analysis segments for extent; preserve overlapping model chunks separately.'
            rr=[]
            for family in LEX:
                pat=re.compile(r'(?<!\w)(?:'+'|'.join(LEX[family].values())+r')(?!\w)',re.I); tmp=seg.assign(hit=seg.segment_text.str.contains(pat)); tmp['hit_words']=tmp.word_count*tmp.hit
                st=tmp.groupby('poem_id').agg(segments=('segment_id','size'),hit_segments=('hit','sum'),words=('word_count','sum'),hit_words=('hit_words','sum')).reset_index(); st['family']=family; st['segment_fraction']=st.hit_segments/st.segments; st['word_fraction']=st.hit_words/st.words.replace(0,np.nan); rr.append(st)
            save(pd.concat(rr),o,'lexical_localization.csv'); manifest['segments_sha256']=sha(a.segments)
    elif a.segments: raise ValueError('--segments requires --poems for source-span validation')
    (o/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf-8'); print(json.dumps(manifest,indent=2,ensure_ascii=False))

if __name__=='__main__': main()
