"""Explicit denominators, sampling estimands, and author-composition sensitivity."""
import json
import numpy as np
import pandas as pd


def truth(value):
    return str(value).lower() in ('true','1','yes')


def historical_summary(assignments, thresholds, admitted_ids=(), seed=1798, bootstrap_replicates=200):
    """Tidy raw/weighted estimates for eligible dates, without population overclaims.

    Bootstrap intervals describe author-composition sensitivity in this observed
    cohort. They are not survey-design confidence intervals or evidence that the
    corpus represents all historical poetry.
    """
    data=assignments.copy()
    years=pd.to_numeric(data['first_publication_year'],errors='coerce')
    verified=data.get('date_verified',pd.Series(False,index=data.index)).map(truth)
    conflicts=data.get('date_conflict',pd.Series(False,index=data.index)).map(truth)
    keep=years.between(1798,1929)&verified&~conflicts
    excluded=int((~keep).sum());data=data[keep].copy()
    if data.empty:
        return pd.DataFrame(),dict(excluded_uncertain_dates=excluded,estimand='no_date_verified_observations')
    data['decade']=(years[keep].astype(int)//10)*10
    rng=np.random.RandomState(seed);records=[]
    for decade,frame in data.groupby('decade'):
        authors=frame['author' if 'author' in frame else 'poet'].astype(str)
        sources=frame.get('gutenberg_id',pd.Series('unknown',index=frame.index)).astype(str)
        weights=pd.to_numeric(frame.get('sampling_weight',pd.Series(np.nan,index=frame.index)),errors='coerce')
        valid=bool(frame.get('design_weights_valid_for_full_frame',pd.Series(False,index=frame.index)).map(truth).all()
                   and weights.notna().all() and np.isfinite(weights).all() and (weights>0).all())
        all_scores=np.asarray([[json.loads(s).get(str(k),0.) for k in range(len(thresholds))]
                            for s in frame['all_macro_scores_by_id_json']])
        for k,tau in enumerate(thresholds):
            active=all_scores[:,k]>=round(tau,4)
            cells=pd.DataFrame({'author':authors.to_numpy(),'active':active.astype(int)}).groupby('author').agg(n=('active','size'),active=('active','sum'))
            means=[]
            if len(cells)>=2:
                for _ in range(bootstrap_replicates):
                    draw=cells.iloc[rng.randint(0,len(cells),size=len(cells))]
                    means.append(float(draw.active.sum()/draw.n.sum()))
            lo,hi=np.quantile(means,[.025,.975]) if means else (np.nan,np.nan)
            records.append(dict(decade=int(decade),pillar_id=k,category='admitted_literary_theme' if k in admitted_ids else 'exploratory_pattern',
                n_poems=len(frame),n_authors=authors.nunique(),n_sources=sources.nunique(),active_count=int(active.sum()),
                raw_sample_prevalence=float(active.mean()),weighted_frame_prevalence=float(np.average(active,weights=weights)) if valid else np.nan,
                weighting_status='frame_inclusion_weights' if valid else 'unavailable_or_restricted_frame',
                max_author_share=float(authors.value_counts(normalize=True).iloc[0]),max_source_share=float(sources.value_counts(normalize=True).iloc[0]),
                author_composition_sensitivity_low=float(lo),author_composition_sensitivity_high=float(hi),
                interval_basis='author_cluster_bootstrap_observed_cohort',confident_threshold=tau))
    return pd.DataFrame(records),dict(excluded_uncertain_dates=excluded,estimand='observed_date_verified_cohort',
        uncertainty='author composition sensitivity; not a design-based historical-population confidence interval')
