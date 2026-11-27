import os
import re
from playwright.sync_api import sync_playwright, expect

def test_cross_pipeline_comparison_subtab():
    """
    Automated regression test verifying that the Cross-Pipeline Topic Comparison
    sub-tab in Tab 1 renders properly, displays all sections, filters the crosswalk table,
    and switches cleanly between Two-Tier, D-ETM, and Comparison sub-tabs.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1600, "height": 1000})

        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)

        file_url = f"file://{os.path.abspath('outputs/topic_discovery/index.html')}"
        page.goto(file_url, wait_until="networkidle")

        # 1. Verify initial state: pane-process is active
        pane_process = page.locator("#pane-process")
        expect(pane_process).to_be_visible()

        # 2. Verify sub-tab button exists and click it
        compare_btn = page.locator("#proc-subtab-compare")
        expect(compare_btn).to_be_visible()
        compare_btn.click()
        page.wait_for_timeout(300)

        # 3. Verify comparison subpane is active and visible
        compare_pane = page.locator("#proc-subpane-compare")
        expect(compare_pane).to_be_visible()
        expect(compare_btn).to_have_class(re.compile(r"active"))

        # Verify hero header and title
        hero_title = compare_pane.locator("h1")
        expect(hero_title).to_contain_text("Algorithmic Topic Discovery Comparison")

        # 4. Verify Architectural Foundations section and formulas
        foundations_sec = compare_pane.locator("#compare-sec-foundations")
        expect(foundations_sec).to_be_visible()
        engine_cards = foundations_sec.locator(".compare-engine-card")
        expect(engine_cards).to_have_count(2)

        # 5. Verify Thematic Crosswalk Matrix table
        crosswalk_sec = compare_pane.locator("#compare-sec-crosswalk")
        expect(crosswalk_sec).to_be_visible()
        table_rows = crosswalk_sec.locator(".compare-crosswalk-row")
        expect(table_rows).to_have_count(13)

        # 6. Test Crosswalk Search filter
        search_input = crosswalk_sec.locator("#compareCrosswalkSearch")
        search_input.fill("M01")
        page.wait_for_timeout(200)
        visible_rows = crosswalk_sec.locator(".compare-crosswalk-row:visible")
        expect(visible_rows).to_have_count(1)
        expect(visible_rows.first).to_contain_text("Chivalric Romance")

        # Clear search
        search_input.fill("")
        page.wait_for_timeout(200)
        expect(crosswalk_sec.locator(".compare-crosswalk-row:visible")).to_have_count(13)

        # 7. Test Alignment Filter Pills
        direct_pill = crosswalk_sec.locator(".compare-filter-pill", has_text="Direct 1:1 Alignment")
        direct_pill.click()
        page.wait_for_timeout(200)
        expect(crosswalk_sec.locator(".compare-crosswalk-row:visible")).to_have_count(6)

        split_pill = crosswalk_sec.locator(".compare-filter-pill", has_text="Granular 1:Many Split")
        split_pill.click()
        page.wait_for_timeout(200)
        expect(crosswalk_sec.locator(".compare-crosswalk-row:visible")).to_have_count(5)

        all_pill = crosswalk_sec.locator(".compare-filter-pill", has_text="All (13)")
        all_pill.click()
        page.wait_for_timeout(200)
        expect(crosswalk_sec.locator(".compare-crosswalk-row:visible")).to_have_count(13)

        # 8. Test Temporal Modeling Dynamics section
        dynamics_sec = compare_pane.locator("#compare-sec-dynamics")
        expect(dynamics_sec).to_be_visible()

        # 9. Test sub-tab switching roundtrip
        # Switch to Two-Tier
        page.locator("#proc-subtab-twotier").click()
        page.wait_for_timeout(300)
        expect(compare_pane).not_to_be_visible()
        expect(page.locator("#proc-subpane-twotier")).to_be_visible()

        # Switch to D-ETM
        page.locator("#proc-subtab-detm").click()
        page.wait_for_timeout(300)
        expect(compare_pane).not_to_be_visible()
        expect(page.locator("#pane-detm")).to_be_visible()

        # Switch back to Comparison
        compare_btn.click()
        page.wait_for_timeout(300)
        expect(compare_pane).to_be_visible()
        expect(page.locator("#proc-subpane-twotier")).not_to_be_visible()
        expect(page.locator("#pane-detm")).not_to_be_visible()

        # Assert 0 console errors
        assert len(errors) == 0, f"Encountered console/page errors: {errors}"

        browser.close()
