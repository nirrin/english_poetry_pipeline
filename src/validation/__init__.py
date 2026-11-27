"""D-ETM Literary Theme Validation System.

Phase 0 through Phase 8 implementation of auditable, label-free literary
theme validation on top of Dynamic Embedded Topic Models.
"""

from __future__ import annotations

from src.validation.author_robustness import (
    AuthorDiversityMetrics,
    LOAOSensitivityResult,
    compute_effective_author_diversity,
    compute_loao_sensitivity,
)
from src.validation.category_classifier import (
    CategoryClassifier,
    FullTopicClassification,
    PrimaryCategory,
    TopicClassificationOutput,
    classify_all_topics,
)
from src.validation.compositional_cooccurrence import (
    CoDASensitivityReport,
    ThematicProposition,
    clr_transform,
    compute_clr_correlation,
    compute_logratio_variation_matrix,
    multiplicative_zero_replacement,
    run_compositional_sensitivity_analysis,
    synthesize_candidate_propositions,
)
from src.validation.evidence_profiles import (
    build_topic_evidence_profiles,
    get_topic_profile,
)
from src.validation.human_audit import (
    HumanAuditEvaluationReport,
    HumanAuditSample,
    draw_stratified_audit_sample,
    evaluate_human_audit,
)
from src.validation.hypothesis_testing import (
    GateH1Result,
    GateH2Result,
    GateH3Result,
    GatedHypothesisReport,
    evaluate_gate_h1,
    evaluate_gate_h2,
    evaluate_gate_h3,
    run_gated_hypothesis_testing,
)
from src.validation.manifest import (
    generate_manifest,
    get_canonical_t,
    get_slice_lookup,
    load_manifest,
)
from src.validation.poem_theme_evaluator import (
    AggregatedChunkResult,
    ChunkEvaluationVerdict,
    ChunkThemeEvaluation,
    PoemThemeEvaluation,
    PoemThemeEvaluator,
    SecondStageCentralityOutput,
    ThematicCentrality,
    sample_two_stage_corpus,
)
from src.validation.prevalence import (
    compute_author_balanced_prevalence,
    compute_comprehensive_prevalence_trajectory,
    prevalence_estimators,
)
from src.validation.quote_verifier import (
    QuoteVerifier,
    VerifiedQuote,
    find_normalized_span,
    normalize_for_matching,
)
from src.validation.text_registry import (
    DEFAULT_REGISTRY_PARQUET,
    DualOffsetRegistry,
    build_dual_offset_registry,
    slugify_author,
)

__all__ = [
    "AggregatedChunkResult",
    "AuthorDiversityMetrics",
    "CategoryClassifier",
    "ChunkEvaluationVerdict",
    "ChunkThemeEvaluation",
    "CoDASensitivityReport",
    "DEFAULT_REGISTRY_PARQUET",
    "DualOffsetRegistry",
    "FullTopicClassification",
    "GateH1Result",
    "GateH2Result",
    "GateH3Result",
    "GatedHypothesisReport",
    "HumanAuditEvaluationReport",
    "HumanAuditSample",
    "LOAOSensitivityResult",
    "PoemThemeEvaluation",
    "PoemThemeEvaluator",
    "PrimaryCategory",
    "QuoteVerifier",
    "SecondStageCentralityOutput",
    "ThematicCentrality",
    "ThematicProposition",
    "TopicClassificationOutput",
    "VerifiedQuote",
    "build_dual_offset_registry",
    "build_topic_evidence_profiles",
    "classify_all_topics",
    "clr_transform",
    "compute_author_balanced_prevalence",
    "compute_clr_correlation",
    "compute_comprehensive_prevalence_trajectory",
    "compute_effective_author_diversity",
    "compute_loao_sensitivity",
    "compute_logratio_variation_matrix",
    "draw_stratified_audit_sample",
    "evaluate_gate_h1",
    "evaluate_gate_h2",
    "evaluate_gate_h3",
    "evaluate_human_audit",
    "find_normalized_span",
    "generate_manifest",
    "get_canonical_t",
    "get_slice_lookup",
    "get_topic_profile",
    "load_manifest",
    "multiplicative_zero_replacement",
    "normalize_for_matching",
    "prevalence_estimators",
    "run_compositional_sensitivity_analysis",
    "run_gated_hypothesis_testing",
    "sample_two_stage_corpus",
    "slugify_author",
    "synthesize_candidate_propositions",
]
