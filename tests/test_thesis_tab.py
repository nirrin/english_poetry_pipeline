"""
tests/test_thesis_tab.py
=========================
Unit tests for the B.A. Thesis metapoetics computation and visualization module.
"""

import pytest
from src.thesis_tab import (
    compute_thesis_payload,
    get_thesis_tab_nav_button_html,
    get_thesis_tab_pane_html,
    get_thesis_tab_css,
    get_thesis_tab_js,
    highlight_poem_text
)


def test_highlight_poem_text():
    text = "The bard sang a song of verse with his lyre."
    hl = highlight_poem_text(text)
    assert 'class="hl-bard"' in hl
    assert 'class="hl-craft"' in hl
    assert 'class="hl-song"' in hl
    assert "bard" in hl
    assert "verse" in hl
    assert "song" in hl
    assert "lyre" in hl


def test_thesis_payload_structure():
    payload = compute_thesis_payload()
    assert "decades_collection" in payload
    assert "decades_poem" in payload
    assert "terms_census" in payload
    assert "macros_data" in payload
    assert "quadrants" in payload
    assert "corpus_totals" in payload

    # Check 14 decades
    assert len(payload["decades_collection"]) == 14
    assert len(payload["decades_poem"]) == 14

    # Check total counts
    totals = payload["corpus_totals"]
    assert totals["total_poems"] == 8955
    assert totals["bard_poems"] > 500
    assert totals["craft_poems"] > 800
    assert totals["song_poems"] > 2000

    # Check 4 quadrants
    quads = payload["quadrants"]
    for qk in ["q1", "q2", "q3", "q4"]:
        assert qk in quads
        q = quads[qk]
        assert "title" in q
        assert "author" in q
        assert "poem_year" in q
        assert "highlighted_html" in q
        assert len(q["highlighted_html"]) > 50

    # Specific poem assertions
    assert "Keats" in quads["q1"]["author"]
    assert "Poe" in quads["q2"]["author"]
    assert "Marianne Moore" in quads["q3"]["author"]
    assert "Shelley" in quads["q4"]["author"]


def test_thesis_html_generation():
    payload = compute_thesis_payload()
    nav_btn = get_thesis_tab_nav_button_html()
    pane_html = get_thesis_tab_pane_html(payload)
    css = get_thesis_tab_css()
    js = get_thesis_tab_js()

    assert 'switchMainTab(\'thesis\'' in nav_btn
    assert 'id="pane-thesis"' in pane_html
    assert 'id="thesisSvgStage"' in pane_html
    assert 'id="quadrantDisplayCard"' in pane_html
    assert 'id="qStanzaViewport"' in pane_html
    assert 'THESIS_RAW_DATA' in pane_html
    assert '.thesis-container' in css
    assert 'initThesisTab' in js
