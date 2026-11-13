#!/usr/bin/env python3
"""Aggregate model scores by decade: poem-weighted and author-balanced.

This is descriptive over the selected sample. It is NOT a probability-of-theme
estimator without further score calibration and sampling-design assessment.
"""
import argparse
from pathlib import Path
import pandas as pd

def main():
    p=argparse.ArgumentParser();p.add_argument('--sample',required=True)
    p.add_argument('--scores',required=True);p.add_argument('--outdir',required=True)
    a=p.parse_args();out=Path(a.outdir);out.mkdir(parents=True,exist_ok=True)
    poems=pd.read_csv(a.sample,encoding='utf-8-sig',dtype=str,keep_default_na=False)
    scores=pd.read_csv(a.scores,encoding='utf-8-sig')
    assert poems['canonical_poem_id'].is_unique,'Duplicate canonical work in sample'
    assert not scores.duplicated(['canonical_poem_id','topic_id']).any(),'Duplicate poem-topic scores'
    assert set(scores.canonical_poem_id)==set(poems.canonical_poem_id), 'Scores do not cover all sampled poems'
    years=pd.to_numeric(poems.canonical_first_publication_year,errors='raise').astype(int)
    assert years.between(1798,1929).all()
    poems=poems.assign(decade=(years//10)*10)
    x=scores.merge(poems[['canonical_poem_id','decade','poet']],on='canonical_poem_id',how='left',validate='many_to_one')
    # Require a dense matrix with each poem having all topics (not just top 2).
    n_topics=scores.topic_id.nunique()
    if not (scores.groupby('canonical_poem_id').topic_id.nunique()==n_topics).all():
        raise SystemExit('Full topic distribution required; top-two scores alone are not suitable for this aggregation')
    poem=x.groupby(['decade','topic_id']).agg(
        mean_score=('approx_topic_score','mean'),n_poems=('canonical_poem_id','nunique'),
        n_authors=('poet','nunique')).reset_index()
    poem['estimator']='poem_weighted'
    author_mean=x.groupby(['decade','poet','topic_id'],as_index=False).approx_topic_score.mean()
    author=author_mean.groupby(['decade','topic_id']).agg(
        mean_score=('approx_topic_score','mean'),n_authors=('poet','nunique')).reset_index()
    poem_counts=poems.groupby('decade').canonical_poem_id.nunique()
    author['n_poems']=author['decade'].map(poem_counts)
    author['estimator']='author_balanced'
    results=pd.concat([poem,author],ignore_index=True)
    results[['decade','topic_id','estimator','mean_score','n_poems','n_authors']].to_csv(out/'topic_trends_by_decade.csv',index=False)
    print(f'Wrote {len(results)} decade-topic estimators to {out}')

if __name__=='__main__':main()
