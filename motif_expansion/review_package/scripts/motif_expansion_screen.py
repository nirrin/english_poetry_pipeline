#!/usr/bin/env python3
"""Non-destructive motif candidate screening. Requires pandas, numpy; pyarrow for Parquet.
Not a motif classifier. Optional full-text retrieval uses exact canonical offsets.
See accompanying plan for localization, contextual assessment and selection gates.
"""
import argparse, hashlib, json, re
from pathlib import Path
import pandas as pd
import numpy as np

BINS=[1798,1840,1870,1900,1930]
PERIODS=['1798–1839','1840–1869','1870–1899','1900–1929']
FACETS=[f'F{i:02d}' for i in range(59)]

def read(p):
    return pd.read_parquet(p) if p.suffix.lower()=='.parquet' else pd.read_csv(p,keep_default_na=False)

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()

def compile_rules(config):
    return {f:[(i,r['tier'],r['subtype'],re.compile(r'(?<!\w)(?:'+r['pattern']+r')(?!\w)',re.I)) for i,r in enumerate(v['rules'])] for f,v in config['families'].items()}

def matches(text,rules):
    # One non-overlapping span per family; prefer longest, then direct, then rule order.
    for f,rr in rules.items():
        candidates=[]
        for i,t,s,p in rr:
            for m in p.finditer(text):candidates.append((m.start(),m.end(),t,s,i))
        # Resolve overlapping chains by greedy longest selection, no cross-family suppression.
        accepted=[]
        for a,b,t,s,i in sorted(candidates,key=lambda x:(-(x[1]-x[0]),x[2]!='direct',x[0],x[4])):
            if any(a<y and b>x for x,y,*_ in accepted):continue
            accepted.append((a,b,t,s,i))
        for a,b,t,s,i in sorted(accepted):yield f,t,s,i,a,b,text[a:b]

def self_test(rules):
    def get(t,f):return [(x[1],x[-1]) for x in matches(t,rules) if x[0]==f]
    assert not get('bellows, birdlike, superstar, grassroots','bells')
    assert not get('superstar and starlings','celestial')
    assert get('She rose from her seat','flowers')==[('ambiguous','rose')]
    assert get('swallows and wings','birds')==[('ambiguous','swallows'),('ambiguous','wings')]
    assert get('a bird-song','birds')==[('direct','bird-song')]
    assert get('The ghostly shade','ghosts')==[('direct','ghostly'),('ambiguous','shade')]
    assert get('the river-bank','rivers')==[('direct','river-bank')]
    assert get('sea-shore','maritime')==[('direct','sea-shore')]
    assert get('a moonlit night','celestial')==[('direct','moonlit')]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model',type=Path,required=True);p.add_argument('--lexicon',type=Path,default=Path(__file__).with_name('motif_expansion_lexicon.json'));p.add_argument('--poems',type=Path);p.add_argument('--out',type=Path,required=True); a=p.parse_args()
    cfg=json.loads(a.lexicon.read_text());rules=compile_rules(cfg);self_test(rules)
    d=pd.read_csv(a.model); assert d.poem_id.notna().all() and d.poem_id.is_unique;assert d.year.between(1798,1929).all() and (d.year%1==0).all();assert d.author.notna().all()
    ids=d.poem_id.astype(str).to_numpy(); n=len(d); base=d[['poem_id','author','year']].copy();base['period']=pd.cut(d.year,BINS,right=False,labels=PERIODS);base['decade']=d.year//10*10
    assert base.period.notna().all()
    matrices={}
    for method in ['weighted_mean','max']:
        cols={c.split('__')[1]:c for c in d if c.startswith('soft_'+method+'__')};assert set(cols)==set(FACETS);x=d[[cols[f] for f in FACETS]].to_numpy(float);assert np.isfinite(x).all() and ((x>=0)&(x<=1)).all();matrices[method]=x
    w,m=matrices['weighted_mean'],matrices['max']; assert (m+1e-6>=w).all()
    prim=d.two_tier_primary_facet_id.to_numpy(float);hard=d.soft_hdbscan_hard_facet_id.to_numpy(float)
    for x in [prim,hard]:assert np.isfinite(x).all() and (x==x.astype(int)).all() and ((x>=-1)&(x<59)).all()
    a.out.mkdir(parents=True,exist_ok=False)
    rows=[];hits=None
    if a.poems:
        poems=read(a.poems);assert poems.poem_id.is_unique and set(poems.poem_id)==set(d.poem_id);assert poems.poem_text.map(lambda t:isinstance(t,str) and bool(t.strip())).all()
        rec=[]
        for r in poems[['poem_id','poem_text']].itertuples(index=False):
            for f,t,s,i,b,e,q in matches(r.poem_text,rules):
                assert r.poem_text[b:e]==q
                rec.append((r.poem_id,f,t,s,i,b,e,q))
        hits=pd.DataFrame(rec,columns=['poem_id','family','tier','subtype','rule_index','start','end','matched_text']);hits.to_csv(a.out/'lexical_hits.csv',index=False)
    for f,v in cfg['families'].items():
        js=[int(x[1:]) for x in v['facets']];others=[i for i in range(59) if i not in js]; ws=w[:,js].max(1);ms=m[:,js].max(1);background=w[:,others].mean(1);adj=ws-background
        z=base.assign(family=f,primary=np.isin(prim,js),hard=np.isin(hard,js),wm_score=ws,max_score=ms,wm=ws>=.65,max=ms>=.65,background=background,degree=(w>=.65).sum(1),family_adjusted_score=adj)
        # New family-level comparison: equal budget across scores, K = weighted threshold size.
        # Not the historical per-facet matched adjustment, do not equate the two.
        k=int(z.wm.sum())
        for name,score in [('wm',ws),('max',ms),('adjusted',adj)]:
            chosen=np.zeros(n,dtype=bool);chosen[np.lexsort((ids,-score))[:k]]=True;z[name+'_matched_k']=chosen
        if hits is not None:
            h=hits[hits.family==f];z['lexical']=z.poem_id.isin(h.poem_id);z['lexical_direct']=z.poem_id.isin(h.loc[h.tier=='direct','poem_id']);z['ambiguous_only']=z.lexical&~z.lexical_direct
        rows.append(z)
    allrows=pd.concat(rows,ignore_index=True);allrows.to_csv(a.out/'poem_family_signals.csv',index=False)
    out=[]
    for (f,period),sub in allrows.groupby(['family','period'],observed=True):
        rec={'family':f,'period':str(period),'poems':len(sub),'author_labels':sub.author.nunique()}
        for c in ['primary','hard','wm','max','wm_matched_k','max_matched_k','adjusted_matched_k']:rec[c+'_n']=int(sub[c].sum())
        if hits is not None:
            l=sub[sub.lexical];counts=l.author.value_counts();shares=counts/counts.sum() if len(counts) else counts
            rec.update(lexical_n=len(l),direct_n=int(sub.lexical_direct.sum()),ambiguous_only_n=int(sub.ambiguous_only.sum()),lexical_rate=len(l)/len(sub),candidate_authors=len(counts),leading_author=counts.index[0] if len(counts) else '',leading_author_share=float(shares.max()) if len(counts) else None,author_hhi=float((shares**2).sum()) if len(counts) else None,author_balanced_lexical_rate=float(sub.groupby('author').lexical.mean().mean()))
            for c in ['primary','hard','wm','max','wm_matched_k','max_matched_k','adjusted_matched_k']:rec['lexical_and_'+c]=int(l[c].sum())
        out.append(rec)
    pd.DataFrame(out).to_csv(a.out/'family_period_summary.csv',index=False)
    manifest={'mode':'lexical_and_model' if a.poems else 'model_only','model_sha256':sha(a.model),'lexicon_sha256':sha(a.lexicon),'poems_sha256':sha(a.poems) if a.poems else None,'n_poems':n,'author_labels':int(d.author.nunique()),'periods':PERIODS,'config_version':cfg['version'],'test_status':'passed','threshold':.65,'matched_budget':'per family global count of weighted mean >= .65; tie-break poem_id','pandas':pd.__version__,'numpy':np.__version__,'outputs':{x.name:sha(x) for x in a.out.glob('*.csv')}}
    (a.out/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n');print(json.dumps(manifest,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
