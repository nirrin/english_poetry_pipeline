"""Controlled refits and grouped held-out evaluation, independent of the fitted cohort."""
from dataclasses import replace
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import adjusted_rand_score
from src.discovery import TopicDiscoveryEngine
from src.hierarchy import HierarchicalTopicAgglomerator
from src.chunk_scoring import ChunkThematicScorer
from src.scoring import EmpiricalThresholdCalibrator
from src.embedding import affinities
from src.run_registry import content_id


def independent_experiment(df,config,seeds=(1798,1848,1914)):
    """Fit only training authors, calibrate other authors, evaluate unseen authors.

    Caller must supply source-verified records. This numerical experiment cannot
    replace independent judgments of relational literary propositions.
    """
    if not config.require_source_provenance:
        raise ValueError('Independent corpus experiment requires source provenance gates')
    from src.quality_gate import CorpusQualityGate
    audit=CorpusQualityGate(require_provenance=True,bodies_dir=config.bodies_dir).audit_dataframe(df)
    if not (audit.status=='pass').all():
        raise ValueError('Resolve source integrity/completeness before independent experiments')
    groups=df['author' if 'author' in df else 'poet'].astype(str).to_numpy()
    train_idx,rest_idx=next(GroupShuffleSplit(n_splits=1,test_size=.4,random_state=config.random_state).split(df,groups=groups))
    cal_sub,eval_sub=next(GroupShuffleSplit(n_splits=1,test_size=.5,random_state=config.random_state).split(rest_idx,groups=groups[rest_idx]))
    cal_idx,eval_idx=rest_idx[cal_sub],rest_idx[eval_sub]
    training=df.iloc[train_idx].reset_index(drop=True)
    effective=config.adapt_for_sample_size(len(training))
    engine=TopicDiscoveryEngine(effective)
    train_embeddings=engine.compute_embeddings(training.poem_text.tolist())
    discovered=engine.discover_facets(training.poem_text.tolist(),train_embeddings)
    if not discovered.topic_ids: raise ValueError('Training fit produced no facets')
    tax=HierarchicalTopicAgglomerator(effective).build_hierarchy(discovered)
    macro_ids=sorted(tax.macro_pillars)
    centroids=np.vstack([tax.macro_pillars[i].centroid for i in macro_ids])
    mu=train_embeddings.mean(axis=0,keepdims=True)
    def score(texts):
        vectors=engine.compute_embeddings(texts,fit=False)
        if not effective.use_chunk_thematic_scoring:
            return affinities(vectors,centroids,mu)
        scorer=ChunkThematicScorer(engine._get_embedder(),effective.chunk_max_tokens,effective.chunk_overlap,
            effective.chunk_quantile_weight,effective.chunk_support_threshold,chunk_mean=engine.chunk_mean_,encoded_chunks=engine.encoded_chunks_)
        return scorer.score_chunks_and_aggregate(texts,[str(i) for i in range(len(texts))],vectors,centroids,
            [str(i) for i in macro_ids],mu).aggregated_scores
    cal=df.iloc[cal_idx].reset_index(drop=True);evaluation=df.iloc[eval_idx].reset_index(drop=True)
    cal_scores=score(cal.poem_text.tolist())
    cal_embeddings=engine.compute_embeddings(cal.poem_text.tolist(),fit=False)
    fids=sorted(discovered.centroids)
    facet_matrix=np.vstack([discovered.centroids[f] for f in fids])
    assignments=[fids[i] for i in np.argmax(cal_embeddings @ facet_matrix.T,axis=1)]
    thresholds=EmpiricalThresholdCalibrator().calibrate_thresholds(cal_scores,[str(i) for i in macro_ids],assignments,tax.facet_to_macro,[False]*len(cal))
    eval_scores=score(evaluation.poem_text.tolist())
    eval_embeddings=engine.compute_embeddings(evaluation.poem_text.tolist(),fit=False)
    alternatives=[];refit_records=[]
    for seed in seeds:
        # Whole-author subsampling; refit chunk centering, UMAP, HDBSCAN, hierarchy.
        authors=np.unique(groups[train_idx]);rng=np.random.RandomState(seed)
        keep=set(rng.choice(authors,max(2,int(.85*len(authors))),replace=False))
        subset=training[training['author' if 'author' in training else 'poet'].isin(keep)]
        cfg=replace(effective,random_state=seed).adapt_for_sample_size(len(subset))
        alternate=TopicDiscoveryEngine(cfg);alternate._embedder=engine._get_embedder()
        emb=alternate.compute_embeddings(subset.poem_text.tolist())
        disc=alternate.discover_facets(subset.poem_text.tolist(),emb)
        if not disc.topic_ids: raise ValueError(f'Refit seed {seed} produced no facets')
        tree=HierarchicalTopicAgglomerator(cfg).build_hierarchy(disc)
        alt_centroids=np.vstack([tree.macro_pillars[i].centroid for i in sorted(tree.macro_pillars)])
        alternatives.append(alt_centroids)
        alt_eval=alternate.compute_embeddings(evaluation.poem_text.tolist(),fit=False)
        if cfg.use_chunk_thematic_scoring:
            alt_scorer=ChunkThematicScorer(alternate._get_embedder(),cfg.chunk_max_tokens,cfg.chunk_overlap,
                cfg.chunk_quantile_weight,cfg.chunk_support_threshold,chunk_mean=alternate.chunk_mean_,encoded_chunks=alternate.encoded_chunks_)
            alt_scores=alt_scorer.score_chunks_and_aggregate(evaluation.poem_text.tolist(),evaluation.canonical_poem_id.tolist(),
                alt_eval,alt_centroids,[str(i) for i in range(len(alt_centroids))],emb.mean(axis=0,keepdims=True)).aggregated_scores
        else:
            alt_scores=affinities(alt_eval,alt_centroids,emb.mean(axis=0,keepdims=True))
        refit_records.append(dict(seed=seed,training_ids=subset.canonical_poem_id.tolist(),
            ari_on_shared_heldout=adjusted_rand_score(np.argmax(eval_scores,axis=1),np.argmax(alt_scores,axis=1))))
    from src.automatic_validation import AutomatedValidationEngine
    frozen_fit=content_id(dict(training_ids=training.canonical_poem_id.tolist(),config=effective,centroids=centroids))
    metrics=AutomatedValidationEngine(config.random_state).run_full_validation(evaluation,eval_embeddings,eval_scores,centroids,
        [tax.macro_pillars[i].top_keywords for i in macro_ids],engine._get_embedder(),mu,[t.tau_confident for t in thresholds],
        alt_centroids=alternatives,score_texts=score,lexical_reference_is_held_out=True,
        held_out=dict(scores=eval_scores,thresholds=[t.tau_confident for t in thresholds],training_manifest_id=frozen_fit,disjoint_groups_verified=True))
    return dict(training_ids=training.canonical_poem_id.tolist(),calibration_ids=cal.canonical_poem_id.tolist(),
        evaluation_ids=evaluation.canonical_poem_id.tolist(),training_manifest_id=frozen_fit,refits=refit_records,
        validation=metrics,thresholds=thresholds)
