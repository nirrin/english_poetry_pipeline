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


class TwoTierReflectivePipeline:
    """Orchestrates end-to-end Two-Tier Topic Discovery with Reflective Improvement (v0.5.0)."""

    def __init__(self, config: Optional[PipelineConfig] = None):
        self.config = config or PipelineConfig()
        self.quality_gate = CorpusQualityGate()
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
    ) -> TwoTierPipelineOutput:
        """Execute full Two-Tier Topic Discovery v0.5.0 on input poetry DataFrame."""
        stage_latencies: Dict[str, float] = {}
        total_start = time.perf_counter()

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
        chunk_scorer = ChunkThematicScorer(
            embedder=self.discovery_engine._get_embedder(),
            chunk_max_words=effective_config.chunk_max_tokens,
            chunk_overlap=effective_config.chunk_overlap,
            quantile_weight=effective_config.chunk_quantile_weight,
            chunk_support_threshold=effective_config.chunk_support_threshold,
        )

        chunk_scoring_res = chunk_scorer.score_chunks_and_aggregate(
            docs=docs,
            poem_ids=cid_list,
            poem_embeddings=embeddings,
            macro_centroids=macro_centroids,
            macro_titles=macro_titles,
            corpus_mu=corpus_mu,
        )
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
        thematic_admission_df = self.thematic_validator.evaluate_thematic_admission(
            taxonomy=taxonomy,
            pillar_audit_df=pillar_audit_df,
            loao_scores=loao_scores,
            macro_scores=macro_scores,
            taxonomy_version=effective_config.taxonomy_version,
        )
        stage_latencies["8b_thematic_evidence_validation"] = time.perf_counter() - t0

        # 9. Fully Automated Validation (No Human Annotations)
        t0 = time.perf_counter()
        val_metrics: Optional[ValidationMetrics] = None
        if effective_config.run_automated_validation:
            macro_kws = [taxonomy.macro_pillars[m].top_keywords for m in macro_ids]
            val_report_path = None
            if output_dir:
                out_p = Path(output_dir)
                val_report_path = out_p.parent / "reports/automated_validation_report.md" if out_p.name in ("topics", "trends", "quality") else out_p / "automated_validation_report.md"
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
            )
        stage_latencies["9_automated_validation"] = time.perf_counter() - t0

        # 10. Historical Aggregation & Trends
        t0 = time.perf_counter()
        decadal_trends_df = pd.DataFrame()
        substantive_theme_trends_df = pd.DataFrame()
        subject_motif_and_style_trends_df = pd.DataFrame()
        hist_records = []

        if "decade" in assignments_df.columns and assignments_df["decade"].notna().any():
            trend_records = []
            theme_trend_records = []
            motif_trend_records = []

            theme_titles = [
                taxonomy.macro_pillars[m].title for m in macro_ids
                if taxonomy.macro_pillars[m].evidence_dossier.get("admission_decision") == "admitted_literary_theme"
            ]
            motif_titles = [
                taxonomy.macro_pillars[m].title for m in macro_ids
                if taxonomy.macro_pillars[m].evidence_dossier.get("admission_decision") != "admitted_literary_theme"
            ]

            for dec, d_df in assignments_df.groupby("decade"):
                row_dict = {"decade": dec, "sample_size": len(d_df)}
                for m_id, m_title in enumerate(macro_titles):
                    tau_conf = thresholds[m_id].tau_confident
                    col_active = [
                        json.loads(s).get(m_title, 0.0) >= tau_conf
                        for s in d_df["all_macro_scores_json"]
                    ]
                    pct = (sum(col_active) / len(d_df)) * 100.0 if len(d_df) > 0 else 0.0
                    row_dict[m_title] = round(pct, 2)
                trend_records.append(row_dict)

                t_row = {"decade": dec, "sample_size": len(d_df)}
                for m_title in theme_titles:
                    m_id = macro_titles.index(m_title)
                    tau_conf = thresholds[m_id].tau_confident
                    col_active = [json.loads(s).get(m_title, 0.0) >= tau_conf for s in d_df["all_macro_scores_json"]]
                    t_row[m_title] = round((sum(col_active) / len(d_df)) * 100.0, 2) if len(d_df) > 0 else 0.0
                theme_trend_records.append(t_row)

                m_row = {"decade": dec, "sample_size": len(d_df)}
                for m_title in motif_titles:
                    m_id = macro_titles.index(m_title)
                    tau_conf = thresholds[m_id].tau_confident
                    col_active = [json.loads(s).get(m_title, 0.0) >= tau_conf for s in d_df["all_macro_scores_json"]]
                    m_row[m_title] = round((sum(col_active) / len(d_df)) * 100.0, 2) if len(d_df) > 0 else 0.0
                motif_trend_records.append(m_row)

            decadal_trends_df = pd.DataFrame(trend_records).set_index("decade")
            if theme_trend_records:
                substantive_theme_trends_df = pd.DataFrame(theme_trend_records).set_index("decade")
            if motif_trend_records:
                subject_motif_and_style_trends_df = pd.DataFrame(motif_trend_records).set_index("decade")

            # 7 Complementary Historical Measurements per Decade
            for dec, d_df in assignments_df.groupby("decade"):
                d_n = len(d_df)
                for m_id, m_title in enumerate(macro_titles):
                    tau_conf = thresholds[m_id].tau_confident
                    tau_tent = thresholds[m_id].tau_tentative

                    scores_in_dec = [
                        json.loads(s).get(m_title, 0.0)
                        for s in d_df["all_macro_scores_json"]
                    ]

                    # 1. Confident prevalence
                    conf_count = sum(s >= tau_conf for s in scores_in_dec)
                    conf_pct = (conf_count / d_n) * 100.0 if d_n > 0 else 0.0

                    # 2. Tentative prevalence
                    tent_count = sum(s >= tau_tent for s in scores_in_dec)
                    tent_pct = (tent_count / d_n) * 100.0 if d_n > 0 else 0.0

                    # 3. Continuous mean affinity
                    mean_aff = float(np.mean(scores_in_dec)) if scores_in_dec else 0.0

                    # 4. Author-balanced prevalence
                    poet_shares = []
                    for poet, p_df in d_df.groupby("author"):
                        p_scores = [json.loads(s).get(m_title, 0.0) for s in p_df["all_macro_scores_json"]]
                        poet_shares.append(sum(s >= tau_conf for s in p_scores) / len(p_scores))
                    author_bal_pct = float(np.mean(poet_shares) * 100.0) if poet_shares else 0.0

                    # 5. Unassigned & Outlier shares in decade
                    unassigned_share = float(np.mean(d_df["theme_assignment_status"] == "unassigned") * 100.0)
                    outlier_share = float(np.mean(d_df["is_outlier"]) * 100.0) if "is_outlier" in d_df.columns else 0.0

                    # 6. Secondary theme co-occurrence rate
                    multi_share = float(np.mean(d_df["active_theme_count"] >= 2) * 100.0)

                    hist_records.append({
                        "decade": dec,
                        "macro_pillar_id": m_id,
                        "macro_pillar_title": m_title,
                        "sample_size": d_n,
                        "confident_prevalence_pct": round(conf_pct, 2),
                        "tentative_prevalence_pct": round(tent_pct, 2),
                        "mean_affinity_continuous": round(mean_aff, 4),
                        "author_balanced_prevalence_pct": round(author_bal_pct, 2),
                        "theme_unassigned_share_pct": round(unassigned_share, 2),
                        "unclassified_share_pct": round(unassigned_share, 2),  # backward compatibility
                        "hdbscan_outlier_share_pct": round(outlier_share, 2),
                        "secondary_co_occurrence_pct": round(multi_share, 2),
                    })

        historical_metrics_df = pd.DataFrame(hist_records)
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
            quality_dir = out_p.parent / "quality" if out_p.name in ("topics", "trends") else out_p / "quality"
            quality_dir.mkdir(parents=True, exist_ok=True)
            trends_dir = out_p.parent / "trends" if out_p.name in ("topics", "quality") else out_p / "trends"
            trends_dir.mkdir(parents=True, exist_ok=True)

            assignments_df.to_csv(out_p / f"two_tier_assignments_{n_poems}.csv", index=False)
            decadal_trends_df.to_csv(out_p / f"two_tier_trends_{n_poems}.csv")
            decadal_trends_df.to_csv(trends_dir / f"two_tier_trends_{n_poems}.csv")

            if not substantive_theme_trends_df.empty:
                substantive_theme_trends_df.to_csv(out_p / f"substantive_theme_trends_{n_poems}.csv")
                substantive_theme_trends_df.to_csv(trends_dir / f"substantive_theme_trends_{n_poems}.csv")
            if not subject_motif_and_style_trends_df.empty:
                subject_motif_and_style_trends_df.to_csv(out_p / f"subject_motif_and_style_trends_{n_poems}.csv")
                subject_motif_and_style_trends_df.to_csv(trends_dir / f"subject_motif_and_style_trends_{n_poems}.csv")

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

        return TwoTierPipelineOutput(
            taxonomy=taxonomy,
            discovery=discovery,
            audit_report=audit_report,
            metrics=metrics,
            assignments_df=assignments_df,
            decadal_trends_df=decadal_trends_df,
            thresholds_df=thresholds_df,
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
        )
