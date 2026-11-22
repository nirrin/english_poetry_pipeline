import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

def test_hub():
    html_path = Path("/var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html").resolve()
    print(f"Testing HTML: {html_path.as_uri()}")

    console_messages = []
    page_errors = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1920, "height": 1080})
        page = context.new_page()

        page.on("console", lambda msg: console_messages.append(f"[{msg.type}] {msg.text}"))
        page.on("pageerror", lambda err: page_errors.append(f"{err.name}: {err.message}\n{err.stack}"))

        print("Navigating to page...")
        page.goto(html_path.as_uri(), wait_until="load")
        page.wait_for_timeout(2000)

        print(f"\n--- Page Errors on Load ({len(page_errors)}) ---")
        for e in page_errors:
            print("  ERROR:", e)

        # Tab 6 is the Visual Analytics Gallery: onclick="switchMainTab('gallery', this)"
        print("\nClicking Tab 6 (Visual Analytics Gallery)...")
        gallery_btn = page.locator("button.tab-btn:has-text('Visual Analytics Gallery')")
        gallery_btn.click()
        page.wait_for_timeout(1000)

        screenshot_dir = Path("/var/home/nir/workspace/english_poetry_pipeline/scripts/scratch/screenshots")
        screenshot_dir.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(screenshot_dir / "01_gallery_default.png"))

        # Inspect Gallery Stages and Legend
        legend_items = page.locator(".gallery-legend-item")
        count = legend_items.count()
        print(f"Found {count} .gallery-legend-item elements in sidebar across 6 panels.")

        # Test stages:
        stages = [
            ("dendrogram", "Hierarchical Agglomeration Dendrogram"),
            ("network", "Two-Tier Topic Hierarchy Network Graph"),
            ("heatmaps", "Dual-Panel Cosine Similarity Heatmaps"),
            ("trends", "Decadal Longitudinal Trajectory Matrix"),
            ("donut", "Corpus Thematic Share Distribution Donut"),
            ("radars", "Author Thematic Profiles & Radar Small Multiples"),
        ]

        for stage_key, stage_title in stages:
            print(f"\n=== Testing Stage: {stage_key} ({stage_title}) ===")
            pill = page.locator(f"button.gallery-pill:has-text('{stage_title.split()[0]}')")
            if pill.count() > 0:
                pill.first.click()
                page.wait_for_timeout(400)

            # Check that panel is visible
            panel = page.locator(f"#panel-{stage_key}")
            print(f"Panel #{stage_key} visible: {panel.is_visible()}")

            # Stage-specific checks:
            if stage_key == "network":
                # Check outside network legend exists in right sidebar
                net_legend = page.locator("#panel-network .network-outside-legend")
                print(f"  Network outside legend visible: {net_legend.is_visible()}")
                assert net_legend.is_visible(), "Network outside legend should be visible"
                # Check that in-graph legends were dropped
                in_canvas_legend = page.locator("#stage-network #legend_network")
                print(f"  In-canvas legend count (should be 0): {in_canvas_legend.count()}")
                assert in_canvas_legend.count() == 0

            elif stage_key == "dendrogram":
                # In-graph legend was dropped
                dendro_legend = page.locator("#stage-dendrogram #legend_panel, #stage-dendrogram .legend")
                print(f"  Dendrogram in-graph legend count: {dendro_legend.count()}")

            elif stage_key == "trends":
                # In-graph right legend was dropped
                trends_legend = page.locator("#stage-trends #legend_panel")
                print(f"  Trends in-graph legend count (should be 0): {trends_legend.count()}")
                assert trends_legend.count() == 0

            elif stage_key == "donut":
                # In-graph cards panel was dropped
                donut_cards = page.locator("#stage-donut #cards_panel")
                print(f"  Donut in-graph cards count (should be 0): {donut_cards.count()}")
                assert donut_cards.count() == 0

            elif stage_key == "radars":
                # Check author sidebar on left
                author_sidebar = page.locator("#panel-radars .gallery-author-sidebar")
                print(f"  Author sidebar visible on left: {author_sidebar.is_visible()}")
                assert author_sidebar.is_visible()

                # Check author items
                author_items = page.locator("#galleryAuthorList .gallery-author-item")
                print(f"  Initial author items count: {author_items.count()}")
                assert author_items.count() > 0

                # Check default poet name
                poet_name_el = page.locator("#radar-poet-name")
                print(f"  Default focused poet: '{poet_name_el.text_content()}'")
                assert poet_name_el.text_content() == "Canonical Archetypes Comparison"

                # Test clicking an author: Emily Dickinson
                print("  Clicking Emily Dickinson in author list...")
                # First let's search for Dickinson
                search_input = page.locator("#galleryAuthorSearch")
                search_input.fill("Dickinson")
                page.wait_for_timeout(300)

                dickinson_item = page.locator(".gallery-author-item[data-author='Emily Dickinson']")
                assert dickinson_item.is_visible(), "Emily Dickinson should be in search results"
                dickinson_item.click()
                page.wait_for_timeout(400)

                poet_name = page.locator("#radar-poet-name").text_content()
                print(f"  Focused poet after click: '{poet_name}'")
                assert poet_name == "Emily Dickinson"

                # Check dynamic polygon has points
                poly = page.locator("#stage-radars #radar-poly-dynamic")
                poly_pts = poly.get_attribute("points")
                print(f"  Dynamic polygon points for Dickinson: {poly_pts[:50]}...")
                assert len(poly_pts) > 20

                # Check macro bar widths
                bar_13 = page.locator("#macro-bar-13")
                print(f"  Dickinson M13 bar: {bar_13.get_attribute('style') or bar_13.get_attribute('width')}")

                # Test Clear button
                page.locator("#gallery-author-clear-btn").click()
                page.wait_for_timeout(300)
                assert page.locator("#radar-poet-name").text_content() == "Canonical Archetypes Comparison"

                # Test clicking another author: Walt Whitman
                search_input.fill("Whitman")
                page.wait_for_timeout(300)
                whitman_item = page.locator(".gallery-author-item[data-author='Walt Whitman']")
                whitman_item.click()
                page.wait_for_timeout(400)

                poet_name2 = page.locator("#radar-poet-name").text_content()
                print(f"  Focused poet after clicking Whitman: '{poet_name2}'")
                assert poet_name2 == "Walt Whitman"
                poly_pts2 = poly.get_attribute("points")
                assert poly_pts != poly_pts2, "Polygon points should change when switching authors"

                # Reset search with clear search button
                page.locator("#galleryAuthorSearchClear").click()
                page.wait_for_timeout(200)

                # Test Canonical Archetypes Comparison table outside radar plot (Fix 9)
                archetypes_section = page.locator("#archetypes-comparison-section")
                assert archetypes_section.is_visible(), "Archetypes comparison section should be visible"
                table_rows = page.locator("#archetypesTableBody tr.archetype-row")
                print(f"  Archetypes table rows count (initial): {table_rows.count()}")
                assert table_rows.count() == 8

                # Verify Whitman row exists and is already active from earlier selection
                whitman_row = page.locator("#archetypesTableBody tr[data-author='Walt Whitman']")
                assert whitman_row.is_visible()
                assert "active-row" in (whitman_row.get_attribute("class") or "")

                # Click Sara Teasdale row to test switching selection via table
                teasdale_row = page.locator("#archetypesTableBody tr[data-author='Sara Teasdale']")
                assert teasdale_row.is_visible()
                teasdale_row.click()
                page.wait_for_timeout(300)
                assert "active-row" in (teasdale_row.get_attribute("class") or "")
                assert "active-row" not in (whitman_row.get_attribute("class") or "")
                assert page.locator("#radar-poet-name").text_content() == "Sara Teasdale"

                # Click "All 8 Canonical Masters" filter pill
                all_masters_btn = page.locator(".arch-filter-pill:has-text('All 8 Canonical Masters')")
                all_masters_btn.click()
                page.wait_for_timeout(200)
                hardy_row = page.locator("#archetypesTableBody tr[data-author='Thomas Hardy']")
                assert hardy_row.is_visible()

                # Click Hardy row
                hardy_row.click()
                page.wait_for_timeout(300)
                assert page.locator("#radar-poet-name").text_content() == "Thomas Hardy"
                assert "active-row" in (hardy_row.get_attribute("class") or "")

                # Click "Compare All Archetypes" button
                compare_all_btn = page.locator(".archetypes-action-btn:has-text('Compare All Archetypes')")
                compare_all_btn.click()
                page.wait_for_timeout(300)
                assert page.locator("#radar-poet-name").text_content() == "Canonical Archetypes Comparison"
                assert "active-row" not in (hardy_row.get_attribute("class") or "")

            # Test selecting M1
            print(f"  Selecting M1 on #{stage_key}...")
            if stage_key == "radars":
                m1_btn = page.locator(f"#panel-{stage_key} .author-macro-bar-row[data-macro-id='1']")
                m1_btn.click()
                page.wait_for_timeout(300)
                all_btn = page.locator(f"#panel-{stage_key} .author-bars-hdr .gallery-reset-btn")
                all_btn.click()
                page.wait_for_timeout(200)
            else:
                m1_btn = page.locator(f"#panel-{stage_key} .gallery-legend-item[data-macro-id='1']")
                m1_btn.click()
                page.wait_for_timeout(300)
                all_btn = page.locator(f"#panel-{stage_key} .gallery-legend-sidebar .gallery-reset-btn")
                all_btn.click()
                page.wait_for_timeout(200)

        # Final screenshot of radars stage with author selection
        page.locator("button.gallery-pill:has-text('Author')").first.click()
        page.wait_for_timeout(400)
        page.screenshot(path=str(screenshot_dir / "02_radars_author_selected.png"))

        print("\n--- Final Summary ---")
        print(f"Total Page Errors encountered: {len(page_errors)}")
        for e in page_errors:
            print("  ERROR:", e)

        assert len(page_errors) == 0, f"Encountered {len(page_errors)} page errors!"
        browser.close()
        print("ALL PLAYWRIGHT TESTS PASSED WITH ZERO ERRORS!")

if __name__ == "__main__":
    test_hub()
