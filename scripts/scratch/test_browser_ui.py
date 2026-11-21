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

            # Test selecting M1
            print(f"  Selecting M1 on #{stage_key}...")
            m1_btn = page.locator(f"#panel-{stage_key} .gallery-legend-item[data-macro-id='1']")
            m1_btn.click()
            page.wait_for_timeout(400)
            page.screenshot(path=str(screenshot_dir / f"stage_{stage_key}_m1.png"))

            # Check elements with data-macro-id="1"
            m1_elems = page.locator(f"#stage-{stage_key} [data-macro-id='1']")
            m2_elems = page.locator(f"#stage-{stage_key} [data-macro-id='2']")
            print(f"  Stage #{stage_key} M1 tagged elements: {m1_elems.count()}, M2 tagged elements: {m2_elems.count()}")
            if m1_elems.count() > 0:
                print(f"  M1 sample style: {m1_elems.first.get_attribute('style')}")
            if m2_elems.count() > 0:
                print(f"  M2 sample style: {m2_elems.first.get_attribute('style')}")

            # Test reset (All)
            all_btn = page.locator(f"#panel-{stage_key} .gallery-reset-btn")
            all_btn.click()
            page.wait_for_timeout(300)
            print(f"  Reset to All. Status badge text: {page.locator(f'#panel-{stage_key} .gallery-legend-status-badge').text_content()}")

            # Test selecting M2
            print(f"  Selecting M2 on #{stage_key}...")
            m2_btn = page.locator(f"#panel-{stage_key} .gallery-legend-item[data-macro-id='2']")
            m2_btn.click()
            page.wait_for_timeout(400)
            page.screenshot(path=str(screenshot_dir / f"stage_{stage_key}_m2.png"))
            print(f"  M2 selected. Status badge text: {page.locator(f'#panel-{stage_key} .gallery-legend-status-badge').text_content()}")

            # Reset back to null
            all_btn.click()
            page.wait_for_timeout(200)

        print("\n--- Final Summary ---")
        print(f"Total Page Errors encountered: {len(page_errors)}")
        for e in page_errors:
            print("  ERROR:", e)

        browser.close()
        print("Playwright test completed successfully!")

if __name__ == "__main__":
    test_hub()
