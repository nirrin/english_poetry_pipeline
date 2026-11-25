#!/usr/bin/env python3
"""
scripts/scratch/test_option_a_and_toggle.py

Automated Playwright verification test for:
1. Option A Hyperbolic Soft-Saturation documentation in Phase 02 of D-ETM.
2. Dual-Perspective presentation toggle (Author-Balanced vs. Poem-Weighted) in index.html Sub-pane 1.
3. Dual-Perspective presentation toggle in dedicated detm_topics_over_time.html.
4. Full HD (1920x1080) responsive rendering and horizontal scroll/wrap controls.
"""

import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent.parent
INDEX_HTML = ROOT / "outputs/topic_discovery/index.html"
TOPICS_HTML = ROOT / "outputs/detm/detm_topics_over_time.html"


def test_portal():
    print(f"Testing Index Portal: {INDEX_HTML}")
    assert INDEX_HTML.exists(), f"Missing {INDEX_HTML}"
    assert TOPICS_HTML.exists(), f"Missing {TOPICS_HTML}"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1920, "height": 1080})
        page = context.new_page()

        console_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda exc: console_errors.append(str(exc)))

        # 1. Load index.html
        page.goto(f"file://{INDEX_HTML.resolve()}")
        page.wait_for_timeout(1000)

        # 2. Verify Tab wrapping & Horizontal Scrolling on Full HD
        wrap_btn = page.query_selector("#tabWrapToggle")
        assert wrap_btn is not None, "Missing #tabWrapToggle button"

        # Switch to D-ETM Tab
        detm_tab_btn = page.query_selector(".tab-btn[onclick*='detm']")
        assert detm_tab_btn is not None, "Missing D-ETM tab button"
        detm_tab_btn.click()
        page.wait_for_timeout(600)

        detm_pane = page.query_selector("#pane-detm")
        assert detm_pane is not None and detm_pane.is_visible(), "D-ETM tab pane is not visible"

        # 3. Check Phase 02 in D-ETM Stepper
        step2_btn = page.query_selector("#detm-step-btn-2")
        assert step2_btn is not None, "Missing #detm-step-btn-2"
        step2_btn.click()
        page.wait_for_timeout(400)

        step2_viewer = page.query_selector("#detm-step-viewer-2")
        assert step2_viewer is not None and step2_viewer.is_visible(), "Step 2 viewer not visible"

        # Check documentation of Option A Hyperbolic Soft-Saturation
        step2_text = step2_viewer.inner_text()
        assert "Option A: Hyperbolic Saturation (tanh)" in step2_text or "Hyperbolic Soft-Saturation" in step2_text, "Missing Option A text in Step 2"
        assert "N_eff = C" in step2_text or "N_eff(N)" in step2_text or "tanh" in step2_text, "Missing tanh formula in Step 2"
        assert "Masters" in step2_text and "Hemans" in step2_text, "Missing empirical author references in Step 2"
        print("  ✓ Step 2 Option A Hyperbolic Soft-Saturation documentation verified")

        # 4. Check Sub-pane 1: Decadal Prevalence Trajectories Dual-Perspective Toggle
        prev_subtab_btn = page.query_selector(".detm-subnav-btn[onclick*='prevalence']")
        assert prev_subtab_btn is not None, "Missing Prevalence Subnav button"
        prev_subtab_btn.click()
        page.wait_for_timeout(400)

        btn_author = page.query_selector("#detmPerspBtnAuthor")
        btn_market = page.query_selector("#detmPerspBtnMarket")
        assert btn_author is not None, "Missing #detmPerspBtnAuthor toggle button"
        assert btn_market is not None, "Missing #detmPerspBtnMarket toggle button"

        view_author = page.query_selector("#detm-prev-view-author")
        view_market = page.query_selector("#detm-prev-view-market")
        assert view_author is not None and view_author.is_visible(), "Author-Balanced view should be visible by default"
        assert view_market is not None and not view_market.is_visible(), "Market volume view should be hidden by default"

        # Verify Author SVG is rendered inside
        svg_author = view_author.query_selector("svg")
        assert svg_author is not None, "Missing SVG inside view_author"
        print("  ✓ Default Author-Balanced perspective active and visible")

        # Click Market Volume Perspective
        btn_market.click()
        page.wait_for_timeout(300)
        assert not view_author.is_visible(), "Author view should be hidden after market toggle"
        assert view_market.is_visible(), "Market view should be visible after market toggle"
        svg_market = view_market.query_selector("svg")
        assert svg_market is not None, "Missing SVG inside view_market"
        print("  ✓ Successfully toggled to Poem-Weighted (Print Market Volume) perspective")

        # Click Author-Balanced Perspective back
        btn_author.click()
        page.wait_for_timeout(300)
        assert view_author.is_visible(), "Author view should be visible after toggle back"
        assert not view_market.is_visible(), "Market view should be hidden after toggle back"
        print("  ✓ Successfully toggled back to Author-Balanced perspective")

        # Verify Empirical Divergence Card
        div_card = page.query_selector(".detm-divergence-card")
        assert div_card is not None and div_card.is_visible(), "Missing .detm-divergence-card"
        div_text = div_card.inner_text()
        assert "1900s Topic 08" in div_text or "Topic 08" in div_text, "Missing Topic 08 divergence note"
        assert "1810s Topic 16" in div_text or "Topic 16" in div_text, "Missing Topic 16 divergence note"
        print("  ✓ Empirical Divergence Analysis card verified")

        # 5. Check Dedicated Topics Graph Page
        page.goto(f"file://{TOPICS_HTML.resolve()}")
        page.wait_for_timeout(800)

        dt_btn_author = page.query_selector("#btnPerspAuthor")
        dt_btn_market = page.query_selector("#btnPerspMarket")
        assert dt_btn_author is not None, "Missing #btnPerspAuthor on dedicated page"
        assert dt_btn_market is not None, "Missing #btnPerspMarket on dedicated page"

        chart_title = page.query_selector("#chartTitle")
        assert "Cultural Voice" in chart_title.inner_text(), "Expected Cultural Voice in title initially"

        # Switch to Market Volume on dedicated page
        dt_btn_market.click()
        page.wait_for_timeout(300)
        assert "Market Volume" in chart_title.inner_text(), "Expected Market Volume in title after click"

        dt_btn_author.click()
        page.wait_for_timeout(300)
        assert "Cultural Voice" in chart_title.inner_text(), "Expected Cultural Voice in title after clicking back"
        print("  ✓ Dedicated topics graph dual-perspective toggle verified")

        # Check console errors
        assert len(console_errors) == 0, f"Found console errors: {console_errors}"
        print("  ✓ Zero console errors detected")

        browser.close()
        print("All Option A and Dual-Perspective Playwright tests PASSED successfully!")


if __name__ == "__main__":
    test_portal()
