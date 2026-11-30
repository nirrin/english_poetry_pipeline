import json
from pathlib import Path
import pandas as pd
root=Path.cwd()
df=pd.read_parquet(root/'data/topics/two_tier_assignments_all.parquet')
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
out={'eras':eras,'total_poems':len(df),'total_authors':int(df['author'].nunique()),'authors':authors,
     'source':'data/topics/two_tier_assignments_all.parquet',
     'method':'Recomputed from current poem assignments: is_outlier, is_theme_abstained, and macro_entropy.'}
for path in [root/'data/topics/era_author_outlier_diagnostics.json',root/'outputs/topic_discovery/era_author_outlier_diagnostics.json']:
    path.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
row=next(x for x in authors if x['author']=='Emily Dickinson')
print('poems',out['total_poems'],'authors',out['total_authors'],'Emily',row)
