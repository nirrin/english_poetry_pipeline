"""Unit and Integration Tests for D-ETM Literary Theme Validation.

Covers:
- Phase 0: Manifest T resolution, dual-offset text registry.
- Phase 1: Blind evidence profiles, Option A weight auditing.
- Phase 2: Category classifier schema and combinational gating.
- Phase 3: CoDA CLR, variational mean mu replicate, log-ratio variance.
- Phase 4: Two-stage probability sampling, quote verification, extent vs centrality.
- Phase 5: Author diversity (exp_shannon), inverse Herfindahl, LOAO.
- Phase 6 & 7: Horvitz-Thompson, Hajek, author-balanced prevalence, audit scaffold.
- Phase 8: Gated hypothesis testing (H1, H2, H3).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.validation import (
    CategoryClassifier,
    DualOffsetRegistry,
    PoemThemeEvaluator,
    PrimaryCategory,
    QuoteVerifier,
    ThematicCentrality,
    ThematicProposition,
    TopicClassificationOutput,
    clr_transform,
    compute_author_balanced_prevalence,
    compute_effective_author_diversity,
    compute_loao_sensitivity,
    compute_logratio_variation_matrix,
    draw_stratified_audit_sample,
    evaluate_gate_h1,
    evaluate_gate_h2,
    evaluate_gate_h3,
    evaluate_human_audit,
    generate_manifest,
    get_canonical_t,
    get_slice_lookup,
    get_topic_profile,
    load_manifest,
    multiplicative_zero_replacement,
    prevalence_estimators,
    run_compositional_sensitivity_analysis,
    run_gated_hypothesis_testing,
    sample_two_stage_corpus,
)


def test_manifest_resolution(tmp_path: Path):
    manifest_file = tmp_path / "manifest.json"
    m = generate_manifest(output_path=manifest_file)
    assert m["temporal_slice_resolution"]["canonical_T"] == 13
    assert len(m["temporal_slice_resolution"]["slice_details"]) == 13
    assert get_canonical_t(manifest_file) == 13
    lookup = get_slice_lookup(manifest_file)
    assert lookup[0] == "1800s"
    assert lookup[12] == "1920s"
    # Verify folded year in 1800s
    slice_0 = m["temporal_slice_resolution"]["slice_details"][0]
    assert 1798 in slice_0["folded_years"]


def test_dual_offset_registry_structure():
    reg = DualOffsetRegistry()
    assert len(reg) == 13871
    chunk = reg.get_chunk("poem_00000_c000")
    assert chunk is not None
    assert "cleaned_text" in chunk
    assert "raw_text" in chunk
    assert "option_a_weight" in chunk
    assert "source_checksum" in chunk
    assert chunk["raw_stanza_ref"] == "poem_00000:chunk_000"


def test_quote_verifier():
    verifier = QuoteVerifier()
    cleaned = "The Bridegroom's doors are opened wide and I am next of kin"
    raw = "The Bridegroom’s doors are open’d wide\n      And I am next of kin;"

    # 1. Exact quote in cleaned
    vq1 = verifier.verify_quote("Bridegroom's doors are opened wide", cleaned, raw)
    assert vq1.verified is True
    assert vq1.cleaned_span is not None

    # 2. Quote with smart quotes and archaic elision
    vq2 = verifier.verify_quote("Bridegroom’s doors are open’d wide", cleaned, raw)
    assert vq2.verified is True
    assert vq2.raw_span is not None

    # 3. Fabricated quote
    vq3 = verifier.verify_quote("A completely fabricated line of modern text", cleaned, raw)
    assert vq3.verified is False
    assert vq3.cleaned_span is None
    assert vq3.raw_span is None


def test_topic_evidence_profiles_blinded():
    prof = get_topic_profile("T25")
    assert prof["topic_id"] == "T25"
    assert prof["is_blinded"] is True
    assert len(prof["top_terms_static"]) >= 20
    assert "author_diversity_diagnostics" in prof
    assert "exp_shannon" in prof["author_diversity_diagnostics"]
    assert "exemplars" in prof
    for ex in prof["exemplars"]:
        assert "theta_loading" in ex
        assert "option_a_weight" in ex
        assert "raw_stanza_ref" in ex


def test_category_classifier_mock():
    classifier = CategoryClassifier(backend="mock")
    prof = get_topic_profile("T25")
    res = classifier.classify_topic(prof)
    assert res.topic_id == "T25"
    assert res.llm_classification.primary_category in PrimaryCategory
    assert isinstance(res.is_statistically_idiolect, bool)
    assert res.theme_generation_path in {"direct_proposition", "combinational_synthesis", "excluded"}


def test_coda_transformations():
    # Synthetic simplex data
    rng = np.random.default_rng(42)
    raw = rng.dirichlet(np.ones(5), size=10)

    # Multiplicative replacement
    raw_with_zeros = raw.copy()
    raw_with_zeros[0, 0] = 0.0
    replaced = multiplicative_zero_replacement(raw_with_zeros, epsilon=1e-6)
    assert np.all(replaced > 0)
    assert np.allclose(replaced.sum(axis=1), 1.0)

    # CLR transform
    clr = clr_transform(raw)
    assert clr.shape == raw.shape
    # CLR rows sum to 0
    assert np.allclose(clr.sum(axis=1), 0.0)

    # Log-ratio variation
    var_mat = compute_logratio_variation_matrix(raw)
    assert var_mat.shape == (5, 5)
    assert np.allclose(np.diag(var_mat), 0.0)


def test_two_stage_sampling():
    reg = DualOffsetRegistry()
    sampled_poems, sampled_chunks = sample_two_stage_corpus(
        reg.df, target_poems=25, seed=42, evaluate_all_chunks_if_below=8
    )
    assert len(sampled_poems) >= 25
    assert (sampled_poems["inclusion_probability"] > 0).all()
    for p_id in sampled_poems["poem_id"]:
        assert p_id in sampled_chunks
        assert len(sampled_chunks[p_id]) >= 1


def test_poem_theme_evaluator_unresolved_trigger():
    evaluator = PoemThemeEvaluator(backend="mock", min_chunk_coverage_for_centrality=0.20)
    prop = ThematicProposition(
        theme_id="PROP_TEST",
        primary_topic="T25",
        associated_topics=[],
        working_label="Test Proposition",
        inclusion_criteria=["hard objects"],
        exclusion_criteria=["vague scenery"],
        counter_examples=[],
    )
    meta = {"poem_title": "Long Test Poem", "author": "Test Author", "publication_year": 1820}

    # Coverage 0.10 (< 0.20) with no decisive chunk results
    out = evaluator.evaluate_centrality_synthesis(
        poem_meta=meta,
        chunk_results=[],
        coverage=0.10,
        proposition=prop,
    )
    assert out.thematic_centrality == ThematicCentrality.unresolved


def test_prevalence_estimators_mathematical_contract():
    # 5 poems sample, known population = 100
    df = pd.DataFrame({
        "poem_id": [f"p_{i}" for i in range(5)],
        "final_decision": ["supported", "supported", "partial", "not_supported", "insufficient_context"],
        "inclusion_probability": [0.1, 0.1, 0.2, 0.2, 0.1],
    })

    # Primary run
    res_prim = prevalence_estimators(
        sample=df,
        known_population_poems=100,
        positive_labels=("supported",),
        exclude_unresolved=True,
    )
    # Supported: p_0 (wt 10), p_1 (wt 10) -> total weighted positive = 20
    # Population = 100 -> HT = 20 / 100 = 0.20
    # Excluded p_4 (unresolved, wt 10); evaluated weights = 10 + 10 + 5 + 5 = 30 -> Hajek = 20 / 30 = 0.6667
    assert pytest.approx(res_prim["horvitz_thompson"], rel=1e-3) == 0.20
    assert pytest.approx(res_prim["hajek"], rel=1e-3) == 20.0 / 30.0
    # Unresolved share = 10 / 40 = 0.25
    assert pytest.approx(res_prim["unresolved_weight_share"], rel=1e-3) == 0.25

    # Sensitivity run
    res_sens = prevalence_estimators(
        sample=df,
        known_population_poems=100,
        positive_labels=("supported", "partial"),
        exclude_unresolved=True,
    )
    # Supported + partial: p_0 (10), p_1 (10), p_2 (5) = 25
    assert pytest.approx(res_sens["horvitz_thompson"], rel=1e-3) == 0.25
    assert pytest.approx(res_sens["hajek"], rel=1e-3) == 25.0 / 30.0


def test_author_robustness_metrics():
    df = pd.DataFrame({
        "author_id": ["author_a", "author_a", "author_b", "author_c"],
        "final_decision": ["supported", "supported", "supported", "supported"],
        "inclusion_probability": [0.5, 0.5, 0.5, 0.5],
    })
    div = compute_effective_author_diversity(df)
    assert div.effective_author_count > 1.0
    assert div.top_author_id == "author_a"
    assert div.top_author_share == 0.50

    loao = compute_loao_sensitivity(df, author_id_to_hold_out="author_a")
    assert loao.held_out_author_id == "author_a"
    assert loao.held_out_theme_rate == 1.0


def test_human_audit_scaffold():
    evals = [
        {"chunk_id": f"c_{i}", "verdict": "supported"} for i in range(20)
    ] + [
        {"chunk_id": f"c_{i+20}", "verdict": "partial"} for i in range(20)
    ] + [
        {"chunk_id": f"c_{i+40}", "verdict": "not_supported"} for i in range(20)
    ]
    audit_sample = draw_stratified_audit_sample(evals, theme_id="PROP_TEST", target_size=15)
    assert len(audit_sample.sampled_chunk_records) == 15
    assert audit_sample.class_distribution["supported"] == 5

    # Inter-rater agreement
    human_labels = ["supported", "supported", "partial", "not_supported"]
    llm_labels = ["supported", "partial", "partial", "not_supported"]
    rep = evaluate_human_audit(human_labels, llm_labels, theme_id="PROP_TEST")
    assert rep.sample_size == 4
    assert rep.raw_agreement == 0.75
    assert rep.cohen_kappa > 0.0


def test_gated_hypothesis_pipeline():
    # Mock CoDA report
    corr = np.eye(30)
    corr[25, 28] = 0.88
    corr[28, 25] = 0.88
    var_mat = np.zeros((30, 30))
    var_mat[25, 28] = 0.06
    var_mat[28, 25] = 0.06

    from src.validation.compositional_cooccurrence import CoDASensitivityReport
    report = CoDASensitivityReport(
        has_actual_zeros=False,
        zero_fraction=0.0,
        clr_corr_by_epsilon={"eps_1e-06": corr},
        max_epsilon_drift=0.0,
        mu_correlation=corr,
        clr_vs_mu_correlation_agreement=0.999,
        variation_matrix=var_mat,
    )

    # Gate H1
    h1 = evaluate_gate_h1(25, 28, report)
    assert h1.passed is True

    # Gate H2
    from src.validation.poem_theme_evaluator import PoemThemeEvaluation
    mock_pe = [
        PoemThemeEvaluation(
            poem_id="p1", theme_id="PROP_COMB", author="A", author_id="a",
            decade_idx=11, decade_label="1910s", publication_year=1915,
            thematic_extent=0.5, extent_uncertainty=0.0,
            thematic_centrality=ThematicCentrality.central,
            final_decision="supported", sampled_chunk_coverage=1.0,
            evaluated_chunk_ids=["c1"], supported_chunk_ids=["c1"],
            verified_quotes=[], poem_inclusion_prob=0.1,
        )
    ]
    h2 = evaluate_gate_h2(mock_pe, human_audit_enabled=False)
    assert h2.passed is True
    assert h2.is_provisional is True

    # Gate H3
    traj_df = pd.DataFrame({
        "decade_idx": list(range(13)),
        "primary_author_balanced": [0.05] * 10 + [0.25, 0.30, 0.28],
    })
    h3 = evaluate_gate_h3(traj_df)
    assert h3.passed is True
    assert h3.modern_rate > h3.pre_modern_rate
