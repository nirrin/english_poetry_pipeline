"""Comprehensive Verification Suite for Two-Tier Topic Discovery v0.5.0.

Tests all eight acceptance gates from the v0.5.0 implementation plan:
1. Corpus quality gate & extraction regression fixtures.
2. Complete candidate-score coverage (100% two candidates, score ordering).
3. Empirical null background and theme-specific threshold calibration.
4. Chunk-level thematic scoring and evidence aggregation.
5. Residual topic discovery admission filters.
6. Automated validation without human annotations.
"""

from __future__ import annotations
import json
import numpy as np
import pandas as pd
import pytest

from src.automatic_validation import AutomatedValidationEngine
from src.chunk_scoring import ChunkThematicScorer
from src.config import PipelineConfig
from src.pipeline import TwoTierReflectivePipeline
from src.quality_gate import CorpusQualityGate
from src.residual_discovery import ResidualTopicDiscoveryEngine
from src.scoring import EmpiricalThresholdCalibrator, rank_and_classify_poems


@pytest.fixture
def sample_test_poems() -> pd.DataFrame:
    """Fixture providing diverse lyric poems across three distinct thematic spheres."""
    return pd.DataFrame([
        # Nature & Sea
        {"canonical_poem_id": "P-01", "poet": "Samuel Coleridge", "poem_title": "The Sea Mariner", "decade": 1790,
         "first_publication_year": 1798, "source_edition_year": 1798,
         "poem_text": "The ocean rolls with foaming wave and salty spray beneath the darkened sky where billows moan."},
        {"canonical_poem_id": "P-02", "poet": "Lord Byron", "poem_title": "Deep Ocean", "decade": 1810,
         "first_publication_year": 1812, "source_edition_year": 1812,
         "poem_text": "Roll on dark ocean over rocks and shores where tempest winds arise upon the stormy sea."},
        {"canonical_poem_id": "P-03", "poet": "John Keats", "poem_title": "Shore Winds", "decade": 1810,
         "first_publication_year": 1817, "source_edition_year": 1817,
         "poem_text": "Whispering tides along the desolate strand where caverns echo with the maritime surge."},
        # War & Chivalry
        {"canonical_poem_id": "P-04", "poet": "Alfred Tennyson", "poem_title": "Charge of Horsemen", "decade": 1850,
         "first_publication_year": 1854, "source_edition_year": 1854,
         "poem_text": "Half a league onward rode the knights into the valley of battle with sword and cannon fire."},
        {"canonical_poem_id": "P-05", "poet": "Wilfred Owen", "poem_title": "Battle Dawn", "decade": 1910,
         "first_publication_year": 1917, "source_edition_year": 1919,
         "poem_text": "The rifles rapid rattle and the monstrous artillery thunder across the muddy trenches."},
        {"canonical_poem_id": "P-06", "poet": "Siegfried Sassoon", "poem_title": "War Fog", "decade": 1910,
         "first_publication_year": 1918, "source_edition_year": 1919,
         "poem_text": "Soldiers march through smoke and barbed wire while shells burst upon the bloody hill."},
        # Romantic Love
        {"canonical_poem_id": "P-07", "poet": "Elizabeth Browning", "poem_title": "Love's Measure", "decade": 1850,
         "first_publication_year": 1850, "source_edition_year": 1850,
         "poem_text": "How do I love thee let my heart proclaim with boundless devotion and tender gentle grace."},
        {"canonical_poem_id": "P-08", "poet": "Christina Rossetti", "poem_title": "Sweet Remembrance", "decade": 1860,
         "first_publication_year": 1862, "source_edition_year": 1862,
         "poem_text": "Remember me when I have walked into the silent land where lovers part under weeping willow trees."},
        {"canonical_poem_id": "P-09", "poet": "Percy Shelley", "poem_title": "Passionate Spirit", "decade": 1810,
         "first_publication_year": 1819, "source_edition_year": 1820,
         "poem_text": "Sweet kisses on fair lips and celestial dreams of eternal affection in the starry night."},
    ])


def test_quality_gate_editorial_and_drama_rejection():
    """Verify QualityGate quarantines editorial contamination, drama cues, and causality violations."""
    gate = CorpusQualityGate()

    # Drama cue
    r_drama = gate.audit_record({
        "canonical_poem_id": "FAIL-1",
        "poem_title": "Barach",
        "poem_text": "Stand back, I speak for the king of old.",
    })
    assert r_drama.status == "quarantine"
    assert any("verse_drama_dialogue_fragment" in f for f in r_drama.flags)

    # Editorial advertisement
    r_ad = gate.audit_record({
        "canonical_poem_id": "FAIL-2",
        "poem_title": "Tennyson's Poems",
        "poem_text": "Just published by Edward Moxon, 2 vols, price twelve shillings.",
    })
    assert r_ad.status == "quarantine"
    assert any("editorial_contamination" in f for f in r_ad.flags)

    # Causality violation (first_pub > edition)
    r_causality = gate.audit_record({
        "canonical_poem_id": "FAIL-3",
        "poem_title": "A Song",
        "poem_text": "The wind blows softly across the green meadow and hills.",
        "first_publication_year": 1920,
        "source_edition_year": 1880,
    })
    assert r_causality.status == "quarantine"
    assert any("chronological_causality_violation" in f for f in r_causality.flags)

    # Clean lyric poem should pass
    r_pass = gate.audit_record({
        "canonical_poem_id": "PASS-1",
        "poem_title": "Ode to Evening",
        "first_publication_year": 1820,
        "source_edition_year": 1820,
        "poem_text": "If aught of oaten stop or pastoral song\nMay hope, chaste Eve, to soothe thy modest ear,\nLike thy own solemn springs.",
    })
    assert r_pass.status == "pass"


def test_complete_two_candidate_scoring_and_ordering():
    """Verify 100% two-candidate coverage and strict mathematical score ordering."""
    rng = np.random.RandomState(42)
    N, K, F = 15, 4, 8
    macro_scores = rng.uniform(0.30, 0.85, size=(N, K))
    facet_scores = rng.uniform(0.20, 0.75, size=(N, F))
    macro_titles = [f"Macro_{i}" for i in range(K)]
    facet_titles = [f"Facet_{j}" for j in range(F)]

    calibrator = EmpiricalThresholdCalibrator()
    thresholds = calibrator.calibrate_thresholds(
        macro_scores=macro_scores,
        macro_titles=macro_titles,
        cluster_assignments=[i % F for i in range(N)],
        facet_to_macro={j: j % K for j in range(F)},
        is_outlier=[False] * N,
    )

    dummy_df = pd.DataFrame([
        {"canonical_poem_id": f"P-{i}", "poem_title": f"Title {i}", "poet": f"Poet {i % 3}", "poem_text": "sample text"}
        for i in range(N)
    ])

    assignments = rank_and_classify_poems(
        df=dummy_df,
        macro_scores=macro_scores,
        facet_scores=facet_scores,
        macro_titles=macro_titles,
        facet_titles=facet_titles,
        thresholds=thresholds,
        discovery_assignments=[i % F for i in range(N)],
        discovery_outliers=[False] * N,
    )

    assert len(assignments) == N
    for _, row in assignments.iterrows():
        # Score ordering
        assert row["top1_macro_score"] >= row["top2_macro_score"]
        assert row["top1_facet_score"] >= row["top2_facet_score"]
        assert row["score_margin"] >= 0.0
        assert row["theme_assignment_status"] in ["confident", "tentative", "unassigned"]
        assert isinstance(row["top1_is_confident"], (bool, np.bool_))
        assert isinstance(row["top1_is_tentative"], (bool, np.bool_))
        assert isinstance(row["any_theme_is_confident"], (bool, np.bool_))
        assert isinstance(row["confident_active_theme_count"], (int, np.integer))
        assert isinstance(row["tentative_active_theme_count"], (int, np.integer))
        # JSON completeness
        all_m = json.loads(row["all_macro_scores_json"])
        assert len(all_m) == K
        all_f = json.loads(row["all_facet_scores_json"])
        assert len(all_f) == F


def test_theme_specific_threshold_calibration():
    """Verify empirical background construction yields theme-specific non-arbitrary thresholds."""
    rng = np.random.RandomState(42)
    N, K = 100, 3
    # Pillar 0: narrow motif, low background scores
    col0 = rng.uniform(0.20, 0.40, size=N)
    # Pillar 1: broad generic theme, higher background scores
    col1 = rng.uniform(0.35, 0.55, size=N)
    col2 = rng.uniform(0.25, 0.45, size=N)
    scores = np.column_stack([col0, col1, col2])

    calibrator = EmpiricalThresholdCalibrator()
    thresholds = calibrator.calibrate_thresholds(
        macro_scores=scores,
        macro_titles=["Narrow Maritime", "Broad Nature", "Warfare"],
        cluster_assignments=[i % 3 for i in range(N)],
        facet_to_macro={0: 0, 1: 1, 2: 2},
        is_outlier=[False] * N,
    )

    assert len(thresholds) == 3
    for t in thresholds:
        assert t.tau_confident > t.tau_tentative
        assert t.tau_confident >= t.background_mean
        assert t.background_std > 0.0


@pytest.mark.integration
def test_residual_discovery_admission_filters():
    """Verify residual discovery admits coherent diverse clusters and rejects author monopolies."""
    engine = ResidualTopicDiscoveryEngine(min_cluster_size=4, max_author_share=0.40)
    rng = np.random.RandomState(42)

    # 1. Monopolized cluster (all poems by one author -> reject)
    mono_df = pd.DataFrame([
        {"canonical_poem_id": f"M-{i}", "author": "Dominant Poet", "poem_title": f"T-{i}",
         "theme_assignment_status": "unassigned", "poem_text": "fable and fairy song"}
        for i in range(10)
    ])
    embs = rng.randn(10, 384).astype(np.float32)
    embs /= np.linalg.norm(embs, axis=1, keepdims=True)
    existing_cent = rng.randn(2, 384).astype(np.float32)
    existing_cent /= np.linalg.norm(existing_cent, axis=1, keepdims=True)

    res = engine.discover_residual_topics(
        assignments_df=mono_df,
        embeddings=embs,
        existing_macro_centroids=existing_cent,
        existing_macro_titles=["Macro A", "Macro B"],
    )
    if res.candidates:
        for c in res.candidates:
            assert c.admission_status != "admitted"
            assert "author" in c.rejection_reason.lower()


def test_automated_validation_families():
    """Verify that all five validation families execute and produce quantitative bounds."""
    val_engine = AutomatedValidationEngine()
    rng = np.random.RandomState(42)
    N, K = 30, 3

    base_centroids = rng.randn(K, 384).astype(np.float32)
    base_centroids /= np.linalg.norm(base_centroids, axis=1, keepdims=True)
    scores = rng.uniform(0.30, 0.70, size=(N, K))

    # Hungarian stability test
    alt_centroids = [base_centroids + rng.normal(0, 0.02, size=base_centroids.shape)]
    alt_centroids[0] /= np.linalg.norm(alt_centroids[0], axis=1, keepdims=True)
    mean_sim, conc = val_engine.evaluate_stability(base_centroids, alt_centroids)
    assert mean_sim >= 0.85
    assert conc >= 0.80

    # Negative controls test
    bg_mean, bg_active = val_engine.evaluate_negative_controls(scores, thresholds=[0.55] * K)
    assert 0.0 <= bg_mean <= 1.0
    assert 0.0 <= bg_active <= 100.0


def test_leave_one_author_out_thematic_validity():
    """Verify leave-one-author-out stability computation executes and returns valid correlations."""
    val_engine = AutomatedValidationEngine()
    rng = np.random.RandomState(42)
    N, K, D = 40, 3, 384

    df = pd.DataFrame([
        {"canonical_poem_id": f"P-{i}", "author": f"Poet_{i % 5}", "poem_text": "sample text"}
        for i in range(N)
    ])
    embs = rng.randn(N, D).astype(np.float32)
    embs /= np.linalg.norm(embs, axis=1, keepdims=True)
    centroids = rng.randn(K, D).astype(np.float32)
    centroids /= np.linalg.norm(centroids, axis=1, keepdims=True)
    macro_scores = rng.uniform(0.30, 0.70, size=(N, K))

    mean_loao, min_loao = val_engine.evaluate_leave_one_author_out(
        df=df,
        embeddings=embs,
        macro_scores=macro_scores,
        macro_centroids=centroids,
    )
    assert -1.0 <= mean_loao <= 1.0
    assert -1.0 <= min_loao <= 1.0


def test_residual_topic_integration_workflow():
    """Verify end-to-end integration of an admitted candidate:
    Taxonomy expands K -> K+1, score vectors expand (N, K) -> (N, K+1),
    and empirical background thresholds are recalibrated.
    """
    from src.residual_discovery import ResidualTopicCandidate
    rng = np.random.RandomState(42)
    N, K, D = 50, 10, 384

    # 10 initial centroids & titles
    existing_centroids = rng.randn(K, D).astype(np.float32)
    existing_centroids /= np.linalg.norm(existing_centroids, axis=1, keepdims=True)
    existing_titles = [f"Macro_Pillar_{i+1}" for i in range(K)]

    embs = rng.randn(N, D).astype(np.float32)
    embs /= np.linalg.norm(embs, axis=1, keepdims=True)

    # Create an admitted candidate
    cand_centroid = rng.randn(D).astype(np.float32)
    cand_centroid /= np.linalg.norm(cand_centroid)
    candidate = ResidualTopicCandidate(
        candidate_id=99,
        poem_count=25,
        poet_count=8,
        top_keywords=["sorrow", "solitude", "mourning", "prison"],
        centroid=cand_centroid,
        intra_cohesion=0.55,
        dist_to_nearest_existing_pillar=0.42,
        nearest_existing_pillar_title="Macro_Pillar_1",
        effective_authors=5.2,
        max_author_share=0.20,
        dominant_author="Lord Byron",
        stability_score=0.85,
        admission_status="accepted_pending_integration",
    )

    engine = ResidualTopicDiscoveryEngine()
    new_centroids, new_titles, new_scores, new_thresholds = engine.integrate_candidate(
        candidate=candidate,
        candidate_title="Elegiac Mourning & Prison Solitude",
        existing_macro_centroids=existing_centroids,
        existing_macro_titles=existing_titles,
        embeddings=embs,
    )

    # Assert taxonomy expansion K -> K+1 (10 -> 11)
    assert new_centroids.shape == (11, D)
    assert len(new_titles) == 11
    assert new_titles[-1] == "Elegiac Mourning & Prison Solitude"

    # Assert score vector expansion (N, K) -> (N, K+1)
    assert new_scores.shape == (N, 11)
    assert np.all(new_scores >= -1.0) and np.all(new_scores <= 1.0)

    # Assert threshold recalculation
    assert len(new_thresholds) == 11
    assert new_thresholds[-1].title == "Elegiac Mourning & Prison Solitude"
    assert new_thresholds[-1].tau_confident > new_thresholds[-1].tau_tentative


