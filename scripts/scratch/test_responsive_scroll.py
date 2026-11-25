import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

def test_responsive_scroll():
    html_path = Path("/var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html").resolve()
    print(f"Testing HTML: {html_path.as_uri()}")

    viewports = [
        {"name": "desktop_1920", "width": 1920, "height": 1080},
        {"name": "tablet_1024", "width": 1024, "height": 768},
        {"name": "small_768", "width": 768, "height": 1024},
        {"name": "mobile_375", "width": 375, "height": 812},
    ]

    screenshot_dir = Path("/var/home/nir/workspace/english_poetry_pipeline/scripts/scratch/screenshots_scroll")
    screenshot_dir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        for vp in viewports:
            print(f"\n================ Viewport: {vp['name']} ({vp['width']}x{vp['height']}) ================")
            context = browser.new_context(viewport={"width": vp["width"], "height": vp["height"]})
            page = context.new_page()

            console_errors = []
            page_errors = []
            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
            page.on("pageerror", lambda err: page_errors.append(str(err)))

            page.goto(html_path.as_uri(), wait_until="load")
            page.wait_for_timeout(1000)

            # Switch to D-ETM tab
            detm_tab_btn = page.locator("button.tab-btn:has-text('Intrinsic Diachronic (D-ETM)')")
            assert detm_tab_btn.count() > 0, "D-ETM tab button not found"
            detm_tab_btn.click()
            page.wait_for_timeout(500)

            # Check that D-ETM pane is visible
            detm_pane = page.locator("#pane-detm")
            assert detm_pane.is_visible(), "D-ETM pane should be visible"

            # Check scroll dimensions
            win_inner_h = page.evaluate("() => window.innerHeight")
            doc_scroll_h = page.evaluate("() => document.documentElement.scrollHeight")
            body_scroll_h = page.evaluate("() => document.body.scrollHeight")
            pane_scroll_h = page.evaluate("() => document.getElementById('pane-detm').scrollHeight")
            pane_client_h = page.evaluate("() => document.getElementById('pane-detm').clientHeight")
            
            print(f"Window: innerHeight={win_inner_h}, docScrollHeight={doc_scroll_h}")
            print(f"Pane: clientHeight={pane_client_h}, scrollHeight={pane_scroll_h}")

            # Verify that either pane or window/document has vertical scroll capability
            can_scroll = (doc_scroll_h > win_inner_h) or (pane_scroll_h > pane_client_h)
            print(f"Vertical scrolling active: {can_scroll}")
            assert can_scroll, f"Expected vertical scrolling to be available for {vp['name']}"

            # Test scrolling down
            if doc_scroll_h > win_inner_h:
                page.evaluate("() => window.scrollTo(0, 1000)")
            else:
                page.evaluate("() => document.getElementById('pane-detm').scrollTo(0, 1000)")
            page.wait_for_timeout(300)

            # Take screenshot of D-ETM tab
            page.screenshot(path=str(screenshot_dir / f"detm_{vp['name']}.png"))

            # Switch to Phase 2 in D-ETM stepper
            p2_btn = page.locator("button.step-node-btn[onclick*=\"showDetmStep('detm-step-2'\"]")
            if p2_btn.count() > 0:
                p2_btn.first.click()
                page.wait_for_timeout(300)

            # Check for console and page errors
            assert len(page_errors) == 0, f"Page errors: {page_errors}"
            print(f"Errors: {len(page_errors)} page errors, {len(console_errors)} console errors")
            print(f"Viewport {vp['name']} PASSED successfully.")

            context.close()

        browser.close()
    print("\nAll responsive viewport vertical scroll checks passed!")

if __name__ == "__main__":
    test_responsive_scroll()
