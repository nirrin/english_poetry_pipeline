"""Unit tests for the Intrinsic Diachronic Topic Modeling (D-ETM) tab module."""

import pytest

from src.detm_tab import (
    compute_detm_payload,
    get_detm_tab_css,
    get_detm_tab_js,
    get_detm_tab_nav_button_html,
    get_detm_tab_pane_html,
)


def test_detm_payload_structure():
    payload = compute_detm_payload()
    assert "metrics" in payload
    assert "cards" in payload
    assert "author_audit" in payload
    assert "author_census" in payload
    assert "multi_arcs" in payload
    assert "cross_validation" in payload
    assert "svgs" in payload

    m = payload["metrics"]
    assert m["num_topics"] == 30
    assert m["num_times"] == 13
    assert m["vocab_size"] == 12668
    assert m["mean_dynamic_cv"] > 0.40
    assert m["topic_diversity"] >= 0.60
    assert m["flagged_author_topics_count"] <= 5

    # Check inspection cards
    assert len(payload["cards"]) == 30
    first_card = payload["cards"][0]
    assert "topic_id" in first_card
    assert "top_lemmas" in first_card
    assert len(first_card["top_lemmas"]) >= 10

    # Check expanded census & multi-arcs
    assert len(payload["author_census"]) == 30
    assert len(payload["multi_arcs"]) > 1000

    # Check cross-validation
    cv = payload["cross_validation"]
    assert "cross_validation" in cv
    assert len(cv["cross_validation"]["folds"]) == 5
    assert cv["multi_seed_stability"]["mean_trajectory_stability_r"] > 0.85

    # Check SVGs
    assert "prevalence" in payload["svgs"]
    assert "<svg" in payload["svgs"]["prevalence"]


def test_detm_tab_html_and_assets():
    payload = compute_detm_payload()

    nav_btn = get_detm_tab_nav_button_html()
    assert "switchMainTab('detm'" in nav_btn
    assert "Intrinsic Diachronic (D-ETM)" in nav_btn

    pane_html = get_detm_tab_pane_html(payload)
    assert 'id="pane-detm"' in pane_html
    assert "Phase 01" in pane_html
    assert "Phase 02" in pane_html
    assert "Phase 03" in pane_html
    assert "Phase 04" in pane_html
    assert "Phase 05" in pane_html
    assert "Phase 06" in pane_html

    # Check detailed NLP/Math & References
    assert "Lyrical Ballads" in pane_html
    assert "Dieng, Ruiz &amp; Blei" in pane_html or "Dieng" in pane_html
    assert "Blei &amp; Lafferty" in pane_html
    assert "Mikolov et al." in pane_html
    assert "Röder, Both &amp; Hinneburg" in pane_html
    assert "detm-formula" in pane_html

    # Check Subpanes
    assert "detm-subpane-prevalence" in pane_html
    assert "detm-subpane-cards" in pane_html
    assert "detm-subpane-heatmaps" in pane_html
    assert "detm-subpane-epics" in pane_html
    assert "detm-subpane-census" in pane_html
    assert "detm-subpane-cv" in pane_html

    # Check separate page link
    assert "detm_topics_over_time.html" in pane_html

    # Check absence of word 'Motif' in titles
    assert "Motif</span>" not in pane_html
    assert "T01: Sensory Color &amp; Verdant Nature" in pane_html

    # Check expanded author census & multi-chunk explorer
    assert "detmPoemSelect" in pane_html
    assert "dynamicArcSvg" in pane_html
    assert "detm-census-drawer-row" in pane_html
    assert "toggleCensusDrawer" in pane_html

    # Check prominent cross-validation section & metrics
    assert "detm-cv-summary-section" in pane_html
    assert "detm-cv-banner-section" in pane_html
    assert "D-ETM 5-Fold Cross-Validation &amp; Multi-Seed Stability Benchmark" in pane_html
    assert "2773.8" in pane_html
    assert "0.8801" in pane_html

    # Check all 14 phases
    for p_num in range(1, 15):
        assert f"Phase {p_num:02d}" in pane_html

    # Check side-by-side narrative arc explorer & outlier diagnostics views
    assert "detm-view-epics" in pane_html
    assert "detm-view-outliers" in pane_html
    assert "detmPoemSelectB" in pane_html
    assert "dynamicArcSvgB" in pane_html
    assert "epicComparativeSynthesis" in pane_html
    assert "outlierCensusTable" in pane_html
    assert "Romantic Era (1790s–1830s)" in pane_html
    assert "Modernist (1900s–1920s)" in pane_html

    css = get_detm_tab_css()
    assert ".detm-container" in css
    assert ".detm-hero" in css
    assert ".detm-step-card" in css
    assert ".detm-cv-card" in css
    assert ".detm-cv-banner-section" in css
    assert ".detm-cv-table" in css
    assert ".epic-dual-grid" in css

    js = get_detm_tab_js()
    assert "switchDetmSubTab" in js
    assert "filterDetmCards" in js
    assert "switchHeatmapSvg" in js
    assert "renderDynamicPoemArc" in js
    assert "renderDynamicPoemArcB" in js
    assert "loadEpicComparisonPreset" in js
    assert "toggleCensusDrawer" in js
    assert "filterCensusByAuthor" in js
    assert "filterOutlierAuthorsTable" in js
    assert "sortOutlierTable" in js

