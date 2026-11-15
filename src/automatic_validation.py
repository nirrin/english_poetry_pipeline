"""Fully Automated Self-Supervised Validation Engine (v0.5.1).

Validates the two-tier topic taxonomy and scoring pipeline without human annotations across
five complementary families: stability across seeds, perturbation consistency, lexical-semantic
agreement, negative controls, and length/author sensitivity.
"""

from __future__ import annotations
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from scipy.stats import spearmanr, pearsonr
from sklearn.metrics.pairwise import cosine_similarity
from datetime import date
from src.embedding import affinities


@dataclass
class ValidationMetrics:
    """Quantitative evaluation metrics across all 5 validation families."""

    # 1. Stability across seeds / subsamples
    seed_stability_mean_cosine: float
    seed_topic_concordance: float
    seed_stability_status: str

    # 2. Perturbation consistency
    perturbation_top1_concordance: float
    perturbation_score_correlation: float
    perturbation_status: str

    # 3. Independent lexical-semantic agreement
    lexical_rank_correlation: float
    lexical_top1_agreement: float
    lexical_status: str

    # 4. Negative controls
    negative_control_mean_score: float
    negative_control_active_rate: float
    negative_control_status: str

    # 5. Length & author sensitivity
    length_spearman_rho: float
    length_p_value: float
    length_status: str
    max_author_concentration: float
    mean_effective_authors: float
    author_status: str

    # Thematic validity (leave-one-author-out stability)
    leave_one_author_stability: float
    min_leave_one_author_stability: float
    thematic_validity_status: str

    # Partition validation
    held_out_coverage_pct: float
    held_out_mean_margin: float
    held_out_status: str

    overall_verdict: str

    # Disaggregated author concentrations
    max_hdbscan_author_concentration: Optional[float] = None
    max_facet_author_concentration: Optional[float] = None
    diagnostics: Dict[str, Any] = field(default_factory=dict)


class AutomatedValidationEngine:
    """Diagnostics with explicit missing-evidence and error states.

    Independent refit centroids and held-out production scores must be supplied by
    the experiment runner. Partitioning scores from a fitted cohort is not a
    held-out experiment and is intentionally not offered as one.
    """
    def __init__(self,random_state=1798):
        self.rng=np.random.RandomState(random_state)

    def evaluate_stability(self,base_centroids,alt_centroids=None,embeddings=None,target_macro_pillars=10):
        if alt_centroids is None:
            raise ValueError('Independent discovery refits are required for seed stability')
        alternatives=alt_centroids if isinstance(alt_centroids,list) else [alt_centroids]
        values=[];rates=[]
        for alt in alternatives:
            cost=1-cosine_similarity(base_centroids,alt)
            a,b=linear_sum_assignment(cost)
            matched=1-cost[a,b]
            denominator=max(len(base_centroids),len(alt))
            values.append(float(matched.sum()/denominator))
            rates.append(float(np.sum(matched>=.75)/denominator))
        if not values:
            raise ValueError('No independent refits supplied')
        return float(np.mean(values)),float(np.mean(rates))

    def evaluate_lexical_agreement(self,docs,dense_scores,macro_pillar_keywords,sample_size=500):
        from sklearn.feature_extraction.text import TfidfVectorizer
        # Keyword-only profiles: never weight them using scores of evaluation poems.
        vectorizer=TfidfVectorizer(stop_words='english',sublinear_tf=True)
        profiles=vectorizer.fit_transform([' '.join(words) for words in macro_pillar_keywords])
        lexical=cosine_similarity(vectorizer.transform(docs),profiles)
        corr=[spearmanr(d,l).statistic for d,l in zip(dense_scores,lexical)
              if np.std(d)>1e-9 and np.std(l)>1e-9]
        if not corr:
            raise ValueError('Insufficient nonconstant lexical comparisons')
        return float(np.mean(corr)),float(np.mean(np.argmax(dense_scores,axis=1)==np.argmax(lexical,axis=1)))

    def evaluate_perturbations(self,docs,original_scores,embedder=None,macro_centroids=None,corpus_mu=None,sample_size=150,*,score_texts=None):
        if score_texts is None:
            raise ValueError('Production scoring callback with frozen training transforms is required')
        indices=self.rng.choice(len(docs),min(sample_size,len(docs)),replace=False)
        original=[docs[i] for i in indices]
        perturbed=[re.sub(r'[ \t]+',' ',t.replace('—',' - ').replace('“','"').replace('”','"')).lower() for t in original]
        scores=score_texts(perturbed)
        baseline=original_scores[indices]
        correlations=[pearsonr(a,b).statistic for a,b in zip(baseline,scores) if np.std(a)>1e-9 and np.std(b)>1e-9]
        if not correlations:
            raise ValueError('Insufficient nonconstant score vectors')
        return float(np.mean(np.argmax(baseline,axis=1)==np.argmax(scores,axis=1))),float(np.mean(correlations))

    def evaluate_negative_controls(self,docs_or_scores,thresholds,embedder=None,macro_centroids=None,corpus_mu=None,sample_size=200,*,score_texts=None):
        if isinstance(docs_or_scores,np.ndarray):
            scores=docs_or_scores
        else:
            if score_texts is None:
                raise ValueError('Production scoring callback is required for negative controls')
            # Actual within-poem token shuffling retains motifs/length. Domain controls are separate.
            shuffled=[' '.join(self.rng.permutation(t.split())) for t in docs_or_scores[:sample_size]]
            scores=score_texts(shuffled)
        return float(np.mean(scores)),float(np.mean(np.any(scores>=np.asarray(thresholds),axis=1))*100)

    def evaluate_leave_one_author_out(self,df,embeddings,macro_scores,macro_centroids):
        poets=df['author' if 'author' in df else 'poet'].to_numpy()
        assignment=np.argmax(macro_scores,axis=1);sims=[]
        for k,c in enumerate(macro_centroids):
            indices=np.flatnonzero(assignment==k)
            if len(indices)<5:
                raise ValueError('Insufficient assigned poems for LOAO diagnostic')
            dominant=pd.Series(poets[indices]).value_counts().index[0]
            remaining=indices[poets[indices]!=dominant]
            if len(remaining)<2:
                raise ValueError('Insufficient independent authors for LOAO diagnostic')
            sims.append(float(cosine_similarity(c[None,:],embeddings[remaining].mean(axis=0,keepdims=True))[0,0]))
        return float(np.mean(sims)),float(np.min(sims))

    def run_full_validation(self,df,embeddings,macro_scores,macro_centroids,macro_keywords,embedder,corpus_mu,thresholds,
                            out_report=None,pillar_audit_df=None,thematic_admission_df=None,*,alt_centroids=None,
                            score_texts=None,held_out=None,lexical_reference_is_held_out=False):
        diagnostics={};statuses={}
        def measure(name,call,criterion,available=True):
            if not available:
                statuses[name]='INSUFFICIENT_DATA';diagnostics[name]={'reason':'Independent experiment inputs not supplied'}
                return (float('nan'),float('nan'))
            try:
                values=call()
                if not np.isfinite(values).all():
                    raise ValueError('Non-finite measurement')
                statuses[name]='PASS' if criterion(*values) else 'FAIL'
                diagnostics[name]={'values':list(map(float,values))}
                return values
            except Exception as exc:
                statuses[name]='ERROR';diagnostics[name]={'reason':str(exc)}
                return (float('nan'),float('nan'))
        docs=df['poem_text'].tolist()
        stab=measure('stability',lambda:self.evaluate_stability(macro_centroids,alt_centroids),lambda a,b:a>=.85 and b>=.85,alt_centroids is not None)
        pert=measure('perturbation',lambda:self.evaluate_perturbations(docs,macro_scores,score_texts=score_texts),lambda a,b:a>=.85 and b>=.9,score_texts is not None)
        lex=measure('lexical',lambda:self.evaluate_lexical_agreement(docs,macro_scores,macro_keywords),lambda a,b:a>=.4,lexical_reference_is_held_out)
        neg=measure('negative_control',lambda:self.evaluate_negative_controls(docs,thresholds,score_texts=score_texts),lambda a,b:a<=.3 and b<=5,score_texts is not None)
        active=np.sum(macro_scores>=np.asarray(thresholds),axis=1)
        lengths=[len(t.split()) for t in docs]
        length=measure('length',lambda:tuple(spearmanr(lengths,active)),lambda a,b:abs(a)<=.25,
                       len(set(lengths))>1 and len(set(active))>1)
        poets=df['author' if 'author' in df else 'poet'].to_numpy()
        shares=[];effective=[]
        for k in range(len(macro_centroids)):
            vc=pd.Series(poets[macro_scores[:,k]>=thresholds[k]],dtype=str).value_counts(normalize=True)
            if len(vc): shares.append(float(vc.iloc[0]));effective.append(float(1/np.sum(vc**2)))
        authors=measure('author',lambda:(max(shares),float(np.mean(effective))),lambda a,b:a<=.35,bool(shares))
        if pillar_audit_df is not None and not pillar_audit_df.empty:
            loao_values=pillar_audit_df['leave_one_author_out_stability'].to_numpy()
            loao=measure('loao',lambda:(float(np.mean(loao_values)),float(np.min(loao_values))),lambda a,b:a>=.85)
        else:
            loao=measure('loao',lambda:self.evaluate_leave_one_author_out(df,embeddings,macro_scores,macro_centroids),lambda a,b:a>=.85)
        def heldout_values():
            if not held_out.get('training_manifest_id') or not held_out.get('disjoint_groups_verified'):
                raise ValueError('Held-out experiment must record a frozen fit and verified disjoint groups')
            scores=np.asarray(held_out['scores']);tau=np.asarray(held_out['thresholds'])
            return float(np.mean(np.any(scores>=tau,axis=1))*100),float(np.median(np.sort(scores,axis=1)[:,-1]-np.sort(scores,axis=1)[:,-2]))
        ho=measure('held_out',heldout_values,lambda a,b:b>=.1,held_out is not None)
        overall='AUTOMATED DIAGNOSTICS PASSED; LITERARY VALIDITY REQUIRES INDEPENDENT EVIDENCE' if all(s=='PASS' for s in statuses.values()) else 'NOT VALIDATED'
        m=ValidationMetrics(stab[0],stab[1],statuses['stability'],pert[0],pert[1],statuses['perturbation'],
            lex[0],lex[1],statuses['lexical'],neg[0],neg[1],statuses['negative_control'],length[0],length[1],statuses['length'],
            authors[0],authors[1],statuses['author'],loao[0],loao[1],statuses['loao'],ho[0],ho[1],statuses['held_out'],overall,diagnostics=diagnostics)
        if out_report:
            from dataclasses import asdict
            from src.run_registry import canonical
            p=Path(out_report);p.parent.mkdir(parents=True,exist_ok=True)
            p.with_suffix('.json').write_text(json.dumps(canonical(asdict(m)),indent=2)+'\n')
            text=[f'# Validation report — {date.today()}',f'\nCohort: {len(df)} poems. Verdict: **{overall}**.\n',
                  '| Diagnostic | Status | Measurement or reason |','| --- | --- | --- |']
            for name,status in statuses.items(): text.append(f'| {name} | {status} | {diagnostics[name]} |')
            text += ['\nAuthor summary measures confident active multi-label assignments using each pillar threshold.',
                     f'LOAO criterion is mean >= 0.85. Mean: {loao[0]:.4f}; minimum: {loao[1]:.4f}. This does not assert every pillar passes.',
                     'LOAO here measures centroid sensitivity, not an independent refit or proof of literary interpretation.']
            if pillar_audit_df is not None:
                text+=['\nPopulation-specific author audit (hard / primary-ranked / confident multi-label):','```csv',pillar_audit_df.to_csv(index=False),'```']
            if thematic_admission_df is not None:
                text+=['\nThematic admission decisions:','```csv',thematic_admission_df.to_csv(index=False),'```']
            p.write_text('\n'.join(text)+'\n')
        return m
