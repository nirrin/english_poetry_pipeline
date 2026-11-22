import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

def test_alternatives_side_tab():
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

        print("Navigating to index.html...")
        page.goto(html_path.as_uri(), wait_until="load")
        page.wait_for_timeout(2000)

        # 1. Check parent toolbar button
        toolbar_btn = page.locator("#pane-process .pane-toolbar button:has-text('Architectural Alternatives')")
        assert toolbar_btn.is_visible(), "Parent toolbar button for Architectural Alternatives is not visible!"
        print("  ✓ Parent toolbar button is visible.")

        # 2. Access frame-process iframe
        frame_element = page.locator("#frame-process")
        assert frame_element.is_visible(), "Iframe #frame-process is not visible!"
        iframe = page.frame(name="frame-process") or page.frame_locator("#frame-process")

        # 3. Check floating side tab button inside iframe
        side_tab_btn = iframe.locator("#alternativesSideTabBtn")
        assert side_tab_btn.is_visible(), "Floating side tab button is not visible inside iframe!"
        print("  ✓ Floating side tab button is visible on right edge.")

        # 4. Check nav button inside iframe
        nav_alt_btn = iframe.locator("button.alternatives-toggle-btn")
        assert nav_alt_btn.is_visible(), "Alternatives button in stepper nav is not visible!"
        print("  ✓ Stepper nav bar button is visible.")

        # 5. Click floating side tab button to open drawer
        print("Clicking floating side tab button...")
        side_tab_btn.click()
        page.wait_for_timeout(600)

        drawer = iframe.locator("#alternativesDrawer")
        backdrop = iframe.locator("#alternativesDrawerBackdrop")
        assert backdrop.is_visible(), "Drawer backdrop is not visible after clicking side tab!"
        print("  ✓ Alternatives drawer opened successfully.")

        # 6. Verify all 6 tabs in side navigation rail
        tab_keys = [
            ("prosodic", "Form-Aware Multimodal"),
            ("dynamic", "Diachronic Latent Spaces"),
            ("hsbm", "Hierarchical SBM"),
            ("agentic", "Recursive Agentic Swarm"),
            ("dapt", "Historical Contrastive DAPT"),
            ("matrix", "Comparative Matrix"),
        ]

        for key, expected_title in tab_keys:
            tab_btn = iframe.locator(f"button.alt-tab-btn[onclick*=\"'{key}'\"]")
            assert tab_btn.is_visible(), f"Tab button for {key} is not visible!"
            tab_btn.click()
            page.wait_for_timeout(300)

            pane = iframe.locator(f"#alt-pane-{key}")
            assert pane.is_visible(), f"Content pane for {key} is not visible after clicking tab!"
            print(f"  ✓ Verified alternative tab '{key}' ({expected_title}).")

        # Take screenshot of the Comparative Matrix
        screenshot_dir = Path("/var/home/nir/workspace/english_poetry_pipeline/scripts/scratch/screenshots")
        screenshot_dir.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(screenshot_dir / "05_alternatives_drawer_matrix.png"))
        print(f"  ✓ Saved screenshot to {screenshot_dir / '05_alternatives_drawer_matrix.png'}")

        # 7. Test closing drawer
        close_btn = iframe.locator(".drawer-close-btn")
        close_btn.click()
        page.wait_for_timeout(500)
        assert not backdrop.is_visible(), "Drawer did not close after clicking close button!"
        print("  ✓ Drawer closed successfully via close button.")

        # 8. Test parent toolbar button triggering drawer opening
        print("Testing parent toolbar trigger...")
        toolbar_btn.click()
        page.wait_for_timeout(600)
        assert backdrop.is_visible(), "Parent toolbar button failed to open drawer via postMessage!"
        print("  ✓ Parent toolbar button opened drawer via postMessage.")

        # 9. Test closing drawer via Escape key
        page.keyboard.press("Escape")
        page.wait_for_timeout(500)
        assert not backdrop.is_visible(), "Drawer did not close after pressing Escape!"
        print("  ✓ Drawer closed successfully via Escape key.")

        browser.close()

    print(f"\nTotal page errors encountered: {len(page_errors)}")
    assert len(page_errors) == 0, f"Page errors encountered: {page_errors}"
    print("ALL ALTERNATIVES SIDE TAB TESTS PASSED WITH 100% SUCCESS!")

if __name__ == "__main__":
    test_alternatives_side_tab()
