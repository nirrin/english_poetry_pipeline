"""Intrinsic Dynamic Embedded Topic Modeling (D-ETM) package.

Phase 1 - Phase 6 implementation of intrinsic diachronic topic modeling
for 150 English poetry books (1798–1929).
"""

from __future__ import annotations

from src.detm.dataset import (
    CORE_POETIC_ANCHORS,
    DETMDataset,
    build_detm_vocabulary,
    collate_detm_batch,
    export_detm_bundle,
    load_detm_bundle,
    prepare_detm_corpus,
)
from src.detm.embeddings import (
    extract_aligned_word_embeddings,
    tokenize_sentences_for_word2vec,
    train_in_domain_word2vec,
)
from src.detm.evaluation import (
    compute_dynamic_topic_coherence,
    compute_post_training_topic_author_entropy,
    compute_topic_diversity,
    run_full_detm_evaluation,
)
from src.detm.model import DETM
from src.detm.trainer import DETMTrainer
from src.detm.visualization import (
    DETM_TOPIC_NAMES,
    compute_detm_author_macro_prevalence,
    compute_detm_dual_perspective_prevalence,
    generate_decadal_prevalence_svg,
    generate_intra_topic_lexical_drift_heatmap_svg,
    generate_topic_inspection_card,
    render_topic_inspection_cards_html,
)

__all__ = [
    "CORE_POETIC_ANCHORS",
    "DETM",
    "DETMDataset",
    "DETM_TOPIC_NAMES",
    "DETMTrainer",
    "build_detm_vocabulary",
    "collate_detm_batch",
    "compute_detm_author_macro_prevalence",
    "compute_detm_dual_perspective_prevalence",
    "compute_dynamic_topic_coherence",
    "compute_post_training_topic_author_entropy",
    "compute_topic_diversity",
    "export_detm_bundle",
    "extract_aligned_word_embeddings",
    "generate_decadal_prevalence_svg",
    "generate_intra_topic_lexical_drift_heatmap_svg",
    "generate_topic_inspection_card",
    "load_detm_bundle",
    "prepare_detm_corpus",
    "render_topic_inspection_cards_html",
    "run_full_detm_evaluation",
    "tokenize_sentences_for_word2vec",
    "train_in_domain_word2vec",
]
