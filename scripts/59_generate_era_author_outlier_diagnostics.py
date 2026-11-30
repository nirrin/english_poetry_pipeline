import json
from pathlib import Path
import pandas as pd
root=Path.cwd()
df=pd.read_parquet(root/'data/topics/two_tier_assignments_all.parquet')
with open(root/'outputs/topic_discovery/two_tier_metrics.json',encoding='utf-8') as f:
    tier2_metrics=json.load(f).get('tier2_detailed',{})
for col in ['is_outlier','is_theme_abstained']:
    df[col]=df[col].fillna(False).astype(bool)

def era_from_decade(value):
    s=str(value)
    try: start=int(s[:4])
    except (TypeError, ValueError): return 'Unknown'
    if start <= 1830: return 'Romantic (1790s–1830s)'
    if start <= 1860: return 'Early Victorian (1840s–1860s)'
    if start <= 1890: return 'Late Victorian / Decadence (1870s–1890s)'
    return 'Modernist (1900s–1920s)'

df['era']=df['decade'].map(era_from_decade)
def summarize(group):
    n=len(group)
    out=int(group['is_outlier'].sum())
    abst=int(group['is_theme_abstained'].sum())
    entropy=float(group['macro_entropy'].dropna().mean()) if n else 0.0
    return {'n_poems':n,'outlier_count':out,'outlier_pct':round(out/n*100,2) if n else 0.0,
            'abstain_count':abst,'abstain_pct':round(abst/n*100,2) if n else 0.0,
            'mean_entropy':round(entropy,4)}

eras={}
for era,g in df.groupby('era',sort=False): eras[era]={'era':era,**summarize(g)}
authors=[]
for author,g in df.groupby('author',sort=False):
    item={'author':author,**summarize(g),'primary_era':g['era'].value_counts().idxmax()}
    if item['abstain_pct']>=45:
        item.update(typology='Anti-Genre / Idiosyncratic',badge_cls='badge-flagged')
    elif item['outlier_pct']>=20:
        item.update(typology='High Outlier Rate',badge_cls='badge-flagged')
    else:
        item.update(typology='High Conformity',badge_cls='badge-clean')
    authors.append(item)
raw_outliers=int(tier2_metrics.get('raw_outliers',0))
final_outliers=int(tier2_metrics.get('final_outliers',0))
reassignment_threshold=tier2_metrics.get('outlier_reassignment_threshold')
out={'eras':eras,'total_poems':len(df),'total_authors':int(df['author'].nunique()),'authors':authors,
     'raw_hdbscan_outliers':raw_outliers,
     'raw_hdbscan_outlier_pct':round(raw_outliers/len(df)*100,2) if len(df) else 0.0,
     'remaining_outliers_after_reassignment':final_outliers,
     'remaining_outlier_pct_after_reassignment':round(final_outliers/len(df)*100,2) if len(df) else 0.0,
     'outlier_reassignment_threshold':reassignment_threshold,
     'source':'data/topics/two_tier_assignments_all.parquet',
     'method':f'Per-author/era outliers are final noise after BERTopic embedding-based reduce_outliers (threshold={reassignment_threshold}). Raw HDBSCAN noise totals come from two_tier_metrics.json. Abstentions and HDBSCAN noise are separate measures.'}
for path in [root/'data/topics/era_author_outlier_diagnostics.json',root/'outputs/topic_discovery/era_author_outlier_diagnostics.json']:
    path.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
row=next(x for x in authors if x['author']=='Emily Dickinson')
print('poems',out['total_poems'],'authors',out['total_authors'],'Emily',row)
