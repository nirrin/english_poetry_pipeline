"""Explicit crosswalks; between-run changes are not controlled seed experiments."""
import json
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.metrics import adjusted_rand_score
from sklearn.metrics.pairwise import cosine_similarity


def compare_runs(left,right):
    def load(path):
        manifest=json.loads((path/'run_manifest.json').read_text())
        assignments=pd.read_csv(next(path.glob('two_tier_assignments_*.csv')))
        arrays=np.load(path/'fitted_arrays.npz',allow_pickle=False)
        taxonomy=json.loads((path/'taxonomy.json').read_text())
        return manifest,assignments,arrays,taxonomy
    lm,la,lv,lt=load(left);rm,ra,rv,rt=load(right)
    shared=la.merge(ra,on='canonical_poem_id',suffixes=('_left','_right'),validate='one_to_one')
    sims=cosine_similarity(lv['macro_centroids'],rv['macro_centroids'])
    a,b=linear_sum_assignment(1-sims)
    crosswalk=[dict(left_id=int(i),right_id=int(j),cosine=float(sims[i,j]),
        left_label=lt['pillars'][str(i)]['title'],right_label=rt['pillars'][str(j)]['title']) for i,j in zip(a,b)]
    return dict(left_taxonomy_revision=lm['taxonomy_revision'],right_taxonomy_revision=rm['taxonomy_revision'],
        same_corpus_snapshot=lm['corpus_snapshot_id']==rm['corpus_snapshot_id'],shared_canonical_ids=len(shared),
        unchanged_texts=int((shared.poem_text_left==shared.poem_text_right).sum()),
        raw_partition_ari=float(adjusted_rand_score(shared.raw_hdbscan_cluster_left,shared.raw_hdbscan_cluster_right)) if len(shared) else None,
        crosswalk=crosswalk,interpretation='Descriptive between-run comparison; not a controlled seed-stability test')
