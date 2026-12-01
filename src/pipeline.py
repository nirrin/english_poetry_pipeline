"""End-to-End Orchestrator for Two-Tier Reflective Topic Discovery (v0.5.0).

Integrates quality auditing, chunk-level thematic scoring, empirical null threshold calibration,
residual topic discovery, and self-supervised automated validation.
"""

from __future__ import annotations
import json
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

from src.automatic_validation import AutomatedValidationEngine, ValidationMetrics
from src.chunk_scoring import ChunkThematicScorer, ChunkScoringResult
from src.config import PipelineConfig
from src.discovery import DiscoveryResult, TopicDiscoveryEngine
from src.hierarchy import HierarchicalTopicAgglomerator, TwoTierTaxonomy
from src.quality_gate import CorpusQualityGate
from src.reflection import DiagnosticReflectionEngine, ReflectionAuditReport
from src.residual_discovery import ResidualDiscoveryResult, ResidualTopicDiscoveryEngine
from src.scoring import EmpiricalThresholdCalibrator, PillarThreshold, rank_and_classify_poems
from src.synthesis import InductiveTopicSynthesizer
from src.thematic_validation import ThematicEvidenceValidator
from src.run_registry import write_manifest, seal_artifacts, content_id
from src.embedding import affinities


@dataclass
class PipelineExecutionMetrics:
    """Detailed runtime latency metrics and per-poem processing benchmarks."""

    total_poems: int
    total_time_seconds: float
    time_per_poem_ms: float
    projected_full_corpus_seconds: float
    stage_latencies: Dict[str, float] = field(default_factory=dict)


@dataclass
class TwoTierPipelineOutput:
    """Complete results artifact from the Two-Tier Reflective Pipeline (v0.5.0)."""

    taxonomy: TwoTierTaxonomy
    discovery: DiscoveryResult
    audit_report: ReflectionAuditReport
    metrics: PipelineExecutionMetrics
    assignments_df: pd.DataFrame
    decadal_trends_df: pd.DataFrame
    thresholds_df: pd.DataFrame
    sensitivity_df: pd.DataFrame
    background_diagnostics_df: pd.DataFrame
    chunk_evidence_df: pd.DataFrame
    quality_audit_df: pd.DataFrame
    historical_metrics_df: pd.DataFrame
    residual_result: Optional[ResidualDiscoveryResult] = None
    validation_metrics: Optional[ValidationMetrics] = None
    pillar_audit_df: Optional[pd.DataFrame] = None
    facet_audit_df: Optional[pd.DataFrame] = None
    thematic_admission_df: Optional[pd.DataFrame] = None
    substantive_theme_trends_df: Optional[pd.DataFrame] = None
    subject_motif_and_style_trends_df: Optional[pd.DataFrame] = None
    admitted_literary_theme_trends_df: Optional[pd.DataFrame] = None
    provisional_theme_trends_df: Optional[pd.DataFrame] = None
    motif_form_style_trends_df: Optional[pd.DataFrame] = None
    thresholds: List[PillarThreshold] = field(default_factory=list)


class TwoTierReflectivePipeline:
    """Orchestrates end-to-end Two-Tier Topic Discovery with Reflective Improvement (v0.5.0)."""

    def __init__(self, config: Optional[PipelineConfig] = None):
        self.config = config or PipelineConfig()
        self.quality_gate = CorpusQualityGate(require_provenance=self.config.require_source_provenance, bodies_dir=self.config.bodies_dir)
        self.discovery_engine = TopicDiscoveryEngine(self.config)
        self.hierarchy_engine = HierarchicalTopicAgglomerator(self.config)
        self.reflection_engine = DiagnosticReflectionEngine(self.config)
        self.synthesis_engine = InductiveTopicSynthesizer(self.config)
        self.threshold_calibrator = EmpiricalThresholdCalibrator()
        self.residual_engine = ResidualTopicDiscoveryEngine(self.config)
        self.validation_engine = AutomatedValidationEngine()
        self.thematic_validator = ThematicEvidenceValidator()

    def run(
        self,
        df: pd.DataFrame,
        embeddings: Optional[np.ndarray] = None,
        use_llm: bool = True,
        target_macro_pillars: Optional[int] = None,
        output_dir: Optional[Path | str] = None,
        proposition_dossiers: Optional[dict] = None,
    ) -> TwoTierPipelineOutput:
        """Execute full Two-Tier Topic Discovery v0.5.0 on input poetry DataFrame."""
        stage_latencies: Dict[str, float] = {}
        total_start = time.perf_counter()
        df = df.copy().reset_index(drop=True)
        if "poet" not in df and "author" in df:
            df["poet"] = df["author"]
        required = {"canonical_poem_id", "poem_text", "poet"}
        if required - set(df.columns) or df.empty:
            raise ValueError("A nonempty corpus with canonical_poem_id, poem_text, and poet/author is required")
        if df['canonical_poem_id'].duplicated().any():
            raise ValueError("Canonical poem IDs must be unique")
        if embeddings is not None and (embeddings.ndim != 2 or len(embeddings) != len(df) or not np.isfinite(embeddings).all()):
            raise ValueError("Embeddings must be finite and aligned with input rows")
        if embeddings is not None and self.config.use_chunk_thematic_scoring:
            raise ValueError("External poem embeddings lack fitted chunk transforms; disable chunk scoring or fit from text")
        input_records = df.to_dict('records')
        if output_dir:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=False)
            (output_dir / 'input_snapshot.json').write_text(json.dumps(input_records, default=str, ensure_ascii=False))


        # 0. Corpus Quality Gate Audit
        t0 = time.perf_counter()
        quality_audit_df = self.quality_gate.audit_dataframe(df)
        stage_latencies["0_quality_gate"] = time.perf_counter() - t0

        # Filter strictly to passing records before modeling
        clean_mask = (quality_audit_df["status"] == "pass").to_numpy()
        quarantined_mask = (quality_audit_df["status"] == "quarantine").to_numpy()
        review_mask = (quality_audit_df["status"] == "review_required_by_rules").to_numpy()

        quarantined_df = df[quarantined_mask].copy().reset_index(drop=True)
        review_df = df[review_mask].copy().reset_index(drop=True)

        if not np.all(clean_mask):
            df = df[clean_mask].copy().reset_index(drop=True)
            if embeddings is not None:
                embeddings = embeddings[clean_mask]

        n_poems = len(df)
        if n_poems < 3:
            if output_dir:
                quality_audit_df.to_csv(output_dir / 'corpus_quality_audit.csv', index=False)
                review_df.to_csv(output_dir / 'review_queue.csv', index=False)
                quarantined_df.to_csv(output_dir / 'quarantined_records.csv', index=False)
                (output_dir / 'run_status.json').write_text(json.dumps(dict(status='INSUFFICIENT_DATA',eligible=n_poems,
                    reason='Source/completeness gates leave fewer than three eligible poems; no model fitted.')))
                seal_artifacts(output_dir)
            raise ValueError(f"Only {n_poems} eligible poems after source/completeness gates; review queue must be resolved")

        docs = df["poem_text"].tolist()
        cid_list = [str(r.get("canonical_poem_id", f"P-{i}")) for i, r in df.iterrows()]

        # Adapt hyperparameters if running on a small evaluation cohort
        effective_config = self.config.adapt_for_sample_size(n_poems)
        self.discovery_engine.config = effective_config
        self.hierarchy_engine.config = effective_config
        self.reflection_engine.config = effective_config
        self.synthesis_engine.config = effective_config
        self.residual_engine.config = effective_config

        # 1. Embeddings computation (Hierarchical Chunk-Mean Pooling)
        t0 = time.perf_counter()
        if embeddings is None:
            embeddings = self.discovery_engine.compute_embeddings(docs, show_progress_bar=False)
        stage_latencies["1_embedding"] = time.perf_counter() - t0

        # 2. Unsupervised Granular Discovery (Tier 2 Facets)
        t0 = time.perf_counter()
        discovery = self.discovery_engine.discover_facets(docs, embeddings=embeddings)
        stage_latencies["2_granular_clustering"] = time.perf_counter() - t0

        if not discovery.topic_ids:
            if output_dir:
                (output_dir / 'run_status.json').write_text(json.dumps(dict(status='INSUFFICIENT_DATA',
                    reason='Density discovery found no facets; no taxonomy or historical claims generated.')))
            raise ValueError('Density discovery found no facets; inspect cohort size and structure')

        # 3. Hierarchical Agglomeration (Tier 1 Macro Pillars)
        t0 = time.perf_counter()
        taxonomy = self.hierarchy_engine.build_hierarchy(
            discovery=discovery,
            target_macro_pillars=target_macro_pillars,
        )
        stage_latencies["3_hierarchical_agglomeration"] = time.perf_counter() - t0

        # 4. Diagnostic Reflection Audit
        t0 = time.perf_counter()
        audit_report = self.reflection_engine.audit(
            df=df,
            discovery=discovery,
            taxonomy=taxonomy,
        )
        stage_latencies["4_reflection_audit"] = time.perf_counter() - t0

        # 5. Inductive Title Synthesis
        t0 = time.perf_counter()
        taxonomy = self.synthesis_engine.synthesize_titles(
            docs=docs,
            discovery=discovery,
            taxonomy=taxonomy,
            use_llm=use_llm,
            df=df,
        )
        stage_latencies["5_title_synthesis"] = time.perf_counter() - t0

        # Prepare Macro Pillar & Facet metadata
        macro_ids = sorted(list(taxonomy.macro_pillars.keys()))
        macro_titles = [taxonomy.macro_pillars[m].title for m in macro_ids]
        macro_centroids = np.vstack([taxonomy.macro_pillars[m].centroid for m in macro_ids])

        facet_ids = sorted(list(discovery.topic_ids))
        facet_titles = [taxonomy.facet_titles.get(f, f"Facet_{f}") for f in facet_ids]
        facet_centroids = np.vstack([discovery.centroids[f] for f in facet_ids])

        # Corpus mean vector for isotropic baseline correction (Mu & Viswanath 2018)
        corpus_mu = np.mean(embeddings, axis=0, keepdims=True)

        # 6. Chunk-Level Thematic Scoring & Aggregation
        t0 = time.perf_counter()
        chunk_scorer = None
        if effective_config.use_chunk_thematic_scoring:
            chunk_scorer = ChunkThematicScorer(
                embedder=self.discovery_engine._get_embedder(),
                chunk_max_words=effective_config.chunk_max_tokens,
                chunk_overlap=effective_config.chunk_overlap,
                quantile_weight=effective_config.chunk_quantile_weight,
                chunk_support_threshold=effective_config.chunk_support_threshold,
                chunk_mean=self.discovery_engine.chunk_mean_,
                encoded_chunks=self.discovery_engine.encoded_chunks_,
            )
            chunk_scoring_res = chunk_scorer.score_chunks_and_aggregate(
                docs=docs,poem_ids=cid_list,poem_embeddings=embeddings,
                macro_centroids=macro_centroids,macro_titles=macro_titles,corpus_mu=corpus_mu)
        else:
            chunk_scoring_res = ChunkScoringResult(
                affinities(embeddings,macro_centroids,corpus_mu),pd.DataFrame(),[{} for _ in docs])
        macro_scores = chunk_scoring_res.aggregated_scores
        stage_latencies["6_chunk_thematic_scoring"] = time.perf_counter() - t0

        # Compute facet scores using centered poem embeddings
        p_c = embeddings - corpus_mu
        p_c /= np.maximum(1e-9, np.linalg.norm(p_c, axis=1, keepdims=True))

        f_c = facet_centroids - corpus_mu
        f_c /= np.maximum(1e-9, np.linalg.norm(f_c, axis=1, keepdims=True))

        facet_sims = cosine_similarity(p_c, f_c)
        facet_scores = np.clip(0.20 + 1.25 * facet_sims, 0.0, 1.0)

        # 7. Automated Threshold Selection & Ranking without Annotations
        t0 = time.perf_counter()
        thresholds = self.threshold_calibrator.calibrate_thresholds(
            macro_scores=macro_scores,
            macro_titles=macro_titles,
            cluster_assignments=discovery.doc_assignments,
            facet_to_macro=taxonomy.facet_to_macro,
            is_outlier=discovery.is_outlier,
        )
        sensitivity_df = self.threshold_calibrator.compute_sensitivity_grid(macro_scores)

        thresholds_df = pd.DataFrame([
            {
                "pillar_id": t.pillar_id,
                "title": t.title,
                "tau_tentative": t.tau_tentative,
                "tau_confident": t.tau_confident,
                "threshold_basis": t.threshold_basis,
                "separation_margin": t.separation_margin,
                "tentative_floor": 0.42,
                "confident_floor": 0.47,
                "background_mean": t.background_mean,
                "background_std": t.background_std,
                "background_p50": t.background_p50,
                "background_p85": t.background_p85,
                "background_p95": t.background_p95,
                "background_n": t.background_n,
            }
            for t in thresholds
        ])

        background_diagnostics_df = pd.DataFrame([
            {
                "pillar_id": t.pillar_id,
                "title": t.title,
                "null_mean": t.background_mean,
                "null_std": t.background_std,
                "separation_margin": round(t.tau_confident - t.background_mean, 4),
            }
            for t in thresholds
        ])

        assignments_df = rank_and_classify_poems(
            df=df,
            macro_scores=macro_scores,
            facet_scores=facet_scores,
            macro_titles=macro_titles,
            facet_titles=facet_titles,
            thresholds=thresholds,
            discovery_assignments=discovery.doc_assignments,
            discovery_outliers=discovery.is_outlier,
            poem_chunk_summaries=chunk_scoring_res.poem_chunk_summaries,
            facet_synthesis_source=taxonomy.facet_synthesis_source,
            pillar_synthesis_source=taxonomy.pillar_synthesis_source,
            facet_to_macro=taxonomy.facet_to_macro,
            taxonomy_version=effective_config.taxonomy_version,
            scoring_version=effective_config.scoring_version,
            threshold_version=effective_config.threshold_version,
        )
        stage_latencies["7_threshold_calibration_and_ranking"] = time.perf_counter() - t0

        # 8. Residual Topic Discovery on Uncovered Poems
        t0 = time.perf_counter()
        residual_result: Optional[ResidualDiscoveryResult] = None
        if effective_config.run_residual_discovery:
            residual_result = self.residual_engine.discover_residual_topics(
                assignments_df=assignments_df,
                embeddings=embeddings,
                existing_macro_centroids=macro_centroids,
                existing_macro_titles=macro_titles,
            )
        stage_latencies["8_residual_discovery"] = time.perf_counter() - t0

        # 8b. Thematic Evidence Validation & Multi-Level Author Diversity Accounting (Gate A & B)
        t0 = time.perf_counter()
        pillar_audit_df, facet_audit_df, loao_scores = self.thematic_validator.audit_author_diversity(
            df=assignments_df,
            discovery=discovery,
            taxonomy=taxonomy,
            macro_scores=macro_scores,
            thresholds=thresholds,
            embeddings=embeddings,
        )
        for pillar in taxonomy.macro_pillars.values():
            candidate_id = content_id(dict(facets=pillar.facet_ids,centroid=pillar.centroid,
                title=pillar.title,description=pillar.description,cluster_type=pillar.cluster_type,
                members=sorted((cid_list[i],content_id(docs[i])) for i,f in enumerate(discovery.doc_assignments) if f in pillar.facet_ids),
                facet_centroids={fid:discovery.centroids[fid] for fid in pillar.facet_ids}))
            pillar.evidence_dossier['candidate_pillar_id'] = candidate_id
            if proposition_dossiers and candidate_id in proposition_dossiers:
                dossier = proposition_dossiers[candidate_id]
                if dossier.get('candidate_pillar_id') != candidate_id:
                    raise ValueError('Independent dossier belongs to a different pillar definition')
                if set(cid_list) & {o['poem_id'] for o in dossier.get('observations', [])}:
                    raise ValueError('Independent judgments overlap discovery/labeling observations')
                pillar.evidence_dossier['independent_proposition_dossier'] = dossier
            pillar.evidence_dossier['source_integrity_status'] = 'PASS' if self.config.require_source_provenance else 'NOT_CHECKED'
        thematic_admission_df = self.thematic_validator.evaluate_thematic_admission(
            taxonomy=taxonomy,
            pillar_audit_df=pillar_audit_df,
            loao_scores=loao_scores,
            macro_scores=macro_scores,
            taxonomy_version=effective_config.taxonomy_version,
            bodies_dir=effective_config.bodies_dir,
        )
        stage_latencies["8b_thematic_evidence_validation"] = time.perf_counter() - t0

        manifest = None
        if output_dir:
            np.savez_compressed(output_dir / 'fitted_arrays.npz',embeddings=embeddings,
                macro_centroids=macro_centroids,facet_centroids=facet_centroids,corpus_mean=corpus_mu,
                chunk_mean=self.discovery_engine.chunk_mean_ if self.discovery_engine.chunk_mean_ is not None else np.empty((0,)))
            (output_dir / 'embedding_model.json').write_text(json.dumps(dict(name=effective_config.embedding_model,
                requested_revision=effective_config.embedding_revision,resolved_revision=getattr(self.discovery_engine,'model_revision_',None))))
            manifest = write_manifest(output_dir, effective_config, input_records, taxonomy, discovery,
                                      thematic_admission_df, thresholds)
        else:
            from src.run_registry import taxonomy_snapshot
            revision = content_id(taxonomy_snapshot(taxonomy, discovery, thematic_admission_df))
        taxonomy_revision = manifest['taxonomy_revision'] if manifest else revision
        for pillar in taxonomy.macro_pillars.values():
            pillar.evidence_dossier['taxonomy_version'] = taxonomy_revision
            pillar.evidence_dossier['taxonomy_revision'] = taxonomy_revision
        assignments_df['taxonomy_version'] = taxonomy_revision
        assignments_df['taxonomy_revision'] = taxonomy_revision
        thematic_admission_df['taxonomy_version'] = taxonomy_revision
        for name in ('corpus_snapshot_id','embedding_run_id','clustering_run_id','labeling_run_id','scoring_configuration_id','run_id'):
            if manifest:
                assignments_df[name] = manifest[name]
        def score_texts(texts):
            saved_mean = self.discovery_engine.chunk_mean_.copy()
            vectors = self.discovery_engine.compute_embeddings(texts, fit=False)
            if effective_config.use_chunk_thematic_scoring:
                scorer = ChunkThematicScorer(self.discovery_engine._get_embedder(),
                    effective_config.chunk_max_tokens,effective_config.chunk_overlap,
                    effective_config.chunk_quantile_weight,effective_config.chunk_support_threshold,
                    chunk_mean=saved_mean,encoded_chunks=self.discovery_engine.encoded_chunks_)
                return scorer.score_chunks_and_aggregate(texts,[str(i) for i in range(len(texts))],vectors,
                    macro_centroids,macro_titles,corpus_mu).aggregated_scores
            return affinities(vectors,macro_centroids,corpus_mu)

        # 9. Fully Automated Validation (No Human Annotations)
        t0 = time.perf_counter()
        val_metrics: Optional[ValidationMetrics] = None
        if effective_config.run_automated_validation:
            macro_kws = [taxonomy.macro_pillars[m].top_keywords for m in macro_ids]
            val_report_path = None
            if output_dir:
                out_p = Path(output_dir)
                val_report_path = out_p / "automated_validation_report.md"
            val_metrics = self.validation_engine.run_full_validation(
                df=assignments_df,
                embeddings=embeddings,
                macro_scores=macro_scores,
                macro_centroids=macro_centroids,
                macro_keywords=macro_kws,
                embedder=self.discovery_engine._get_embedder(),
                corpus_mu=corpus_mu,
                thresholds=[t.tau_confident for t in thresholds],
                out_report=val_report_path,
                pillar_audit_df=pillar_audit_df,
                thematic_admission_df=thematic_admission_df,
                score_texts=score_texts if self.discovery_engine.chunk_mean_ is not None else None,
            )
        stage_latencies["9_automated_validation"] = time.perf_counter() - t0

        # 10. Historical Aggregation & Trends
        t0 = time.perf_counter()
        from src.aggregation import aggregate_pattern_trends
        (decadal_trends_df, substantive_theme_trends_df, subject_motif_and_style_trends_df,
         admitted_theme_trends_df, provisional_theme_trends_df, motif_form_style_trends_df,
         historical_metrics_df) = aggregate_pattern_trends(assignments_df,taxonomy,thresholds,macro_ids,macro_titles)
        stage_latencies["10_historical_aggregation"] = time.perf_counter() - t0

        total_elapsed = time.perf_counter() - total_start
        ms_per_poem = (total_elapsed / n_poems) * 1000.0 if n_poems > 0 else 0.0
        projected_full = (total_elapsed / n_poems) * effective_config.full_corpus_size

        metrics = PipelineExecutionMetrics(
            total_poems=n_poems,
            total_time_seconds=total_elapsed,
            time_per_poem_ms=ms_per_poem,
            projected_full_corpus_seconds=projected_full,
            stage_latencies=stage_latencies,
        )

        # Export files if output_dir is given
        if output_dir:
            out_p = Path(output_dir)
            out_p.mkdir(parents=True, exist_ok=True)
            quality_dir = out_p / "quality"
            quality_dir.mkdir(parents=True, exist_ok=True)
            trends_dir = out_p / "trends"
            trends_dir.mkdir(parents=True, exist_ok=True)

            assignments_df.to_csv(out_p / f"two_tier_assignments_{n_poems}.csv", index=False)
            if discovery.soft_membership_vectors is not None:
                np.savez_compressed(
                    out_p / "two_tier_soft_memberships.npz",
                    poem_ids=np.asarray(cid_list, dtype=str),
                    topic_ids=np.asarray(discovery.soft_membership_topic_ids, dtype=np.int32),
                    membership_scores=discovery.soft_membership_vectors,
                )
            decadal_trends_df.to_csv(out_p / f"two_tier_trends_{n_poems}.csv")
            decadal_trends_df.to_csv(trends_dir / f"two_tier_trends_{n_poems}.csv")

            if not admitted_theme_trends_df.empty:
                admitted_theme_trends_df.to_csv(out_p / f"admitted_literary_theme_trends_{n_poems}.csv")
                admitted_theme_trends_df.to_csv(trends_dir / f"admitted_literary_theme_trends_{n_poems}.csv")
                # Legacy alias
                admitted_theme_trends_df.to_csv(out_p / f"substantive_theme_trends_{n_poems}.csv")
                admitted_theme_trends_df.to_csv(trends_dir / f"substantive_theme_trends_{n_poems}.csv")

            if not provisional_theme_trends_df.empty:
                provisional_theme_trends_df.to_csv(out_p / f"provisional_theme_trends_{n_poems}.csv")
                provisional_theme_trends_df.to_csv(trends_dir / f"provisional_theme_trends_{n_poems}.csv")

            if not motif_form_style_trends_df.empty:
                motif_form_style_trends_df.to_csv(out_p / f"motif_form_style_trends_{n_poems}.csv")
                motif_form_style_trends_df.to_csv(trends_dir / f"motif_form_style_trends_{n_poems}.csv")
                # Legacy alias
                motif_form_style_trends_df.to_csv(out_p / f"subject_motif_and_style_trends_{n_poems}.csv")
                motif_form_style_trends_df.to_csv(trends_dir / f"subject_motif_and_style_trends_{n_poems}.csv")

            thresholds_df.to_csv(out_p / "theme_thresholds.csv", index=False)
            sensitivity_df.to_csv(out_p / "threshold_sensitivity.csv", index=False)
            background_diagnostics_df.to_csv(out_p / "background_score_diagnostics.csv", index=False)
            quality_audit_df.to_csv(out_p / "corpus_quality_audit.csv", index=False)
            quality_audit_df.to_csv(quality_dir / "corpus_quality_audit.csv", index=False)
            if len(quarantined_df) > 0 or not (quality_dir / "quarantined_records.csv").exists():
                quarantined_df.to_csv(quality_dir / "quarantined_records.csv", index=False)
            if len(review_df) > 0 or not (quality_dir / "review_queue.csv").exists():
                review_df.to_csv(quality_dir / "review_queue.csv", index=False)
            historical_metrics_df.to_csv(out_p / "historical_metrics_v050.csv", index=False)

            pillar_audit_df.to_csv(out_p / "author_diversity_audit.csv", index=False)
            facet_audit_df.to_csv(out_p / "facet_author_diversity_audit.csv", index=False)
            thematic_admission_df.to_csv(out_p / "thematic_admission_audit.csv", index=False)

            try:
                chunk_scoring_res.chunk_evidence_df.to_parquet(out_p / "chunk_theme_evidence.parquet", index=False)
            except Exception:
                pass
            chunk_scoring_res.chunk_evidence_df.to_csv(out_p / "chunk_theme_evidence.csv", index=False)

            if residual_result:
                residual_result.residual_clusters_df.to_csv(out_p / "residual_clusters.csv", index=False)
                residual_result.candidates_df.to_csv(out_p / "residual_topic_candidates.csv", index=False)
                residual_result.revision_log_df.to_csv(out_p / "taxonomy_revision_log.csv", index=False)

            from src.synthesis import export_evidence_dossiers
            export_evidence_dossiers(taxonomy, out_p / "pillar_evidence_dossiers.json")
            from src.historical import historical_summary
            hist, hist_scope = historical_summary(assignments_df,[t.tau_confident for t in thresholds],
                [int(r['pillar_id']) for r in thematic_admission_df.to_dict('records') if r['admission_decision']=='admitted_literary_theme'])
            hist.to_csv(out_p / 'historical_estimates_and_sensitivity.csv',index=False)
            (out_p / 'historical_scope.json').write_text(json.dumps(hist_scope,indent=2))
            # Explicitly export empty admission families as well; absence is not a missing artifact.
            for family, frame in (("admitted_literary_theme", admitted_theme_trends_df),
                                  ("provisional_theme", provisional_theme_trends_df),
                                  ("motif_form_style", motif_form_style_trends_df)):
                if frame.empty:
                    pd.DataFrame(columns=['decade','sample_size']).to_csv(out_p / f"{family}_trends_{n_poems}.csv", index=False)
            (out_p / 'run_status.json').write_text(json.dumps(dict(status='EXPLORATORY',
                publication_allowed=False,taxonomy_revision=taxonomy_revision,
                reason='Independent source and relational evidence gates govern publication.')))
            (out_p / "labeling_requests.json").write_text(json.dumps(self.synthesis_engine.request_log,indent=2))
            seal_artifacts(out_p)

        return TwoTierPipelineOutput(
            taxonomy=taxonomy,
            discovery=discovery,
            audit_report=audit_report,
            metrics=metrics,
            assignments_df=assignments_df,
            decadal_trends_df=decadal_trends_df,
            thresholds_df=thresholds_df,
            thresholds=thresholds,
            sensitivity_df=sensitivity_df,
            background_diagnostics_df=background_diagnostics_df,
            chunk_evidence_df=chunk_scoring_res.chunk_evidence_df,
            quality_audit_df=quality_audit_df,
            historical_metrics_df=historical_metrics_df,
            residual_result=residual_result,
            validation_metrics=val_metrics,
            pillar_audit_df=pillar_audit_df,
            facet_audit_df=facet_audit_df,
            thematic_admission_df=thematic_admission_df,
            substantive_theme_trends_df=substantive_theme_trends_df,
            subject_motif_and_style_trends_df=subject_motif_and_style_trends_df,
            admitted_literary_theme_trends_df=admitted_theme_trends_df,
            provisional_theme_trends_df=provisional_theme_trends_df,
            motif_form_style_trends_df=motif_form_style_trends_df,
        )
