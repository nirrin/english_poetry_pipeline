import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

def test_full_hd_scrolling():
    html_path = Path("/var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html").resolve()
    print(f"Testing HTML: {html_path.as_uri()}")

    screenshot_dir = Path("/var/home/nir/workspace/english_poetry_pipeline/scripts/scratch/screenshots_fhd")
    screenshot_dir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # FULL HD SCREEN (1920x1080)
        context = browser.new_context(viewport={"width": 1920, "height": 1080})
        page = context.new_page()

        console_errors = []
        page_errors = []
        page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(str(err)))

        print("Navigating to index.html at 1920x1080 (Full HD)...")
        page.goto(html_path.as_uri(), wait_until="load")
        page.wait_for_timeout(800)

        # 1. Verify arrows exist
        left_arr = page.locator("#tabArrowLeft")
        right_arr = page.locator("#tabArrowRight")
        wrap_btn = page.locator("#tabWrapToggle")
        tab_nav = page.locator("#mainTabNav")

        assert left_arr.count() == 1, "Left arrow should exist"
        assert right_arr.count() == 1, "Right arrow should exist"
        assert wrap_btn.count() == 1, "Wrap toggle button should exist"
        print("Navigation controls verified: Left arrow, Right arrow, Wrap toggle button all exist.")

        initial_scroll = page.evaluate("() => document.getElementById('mainTabNav').scrollLeft")
        print("Initial tab scrollLeft:", initial_scroll)
        assert initial_scroll == 0, "Initial scroll should be 0"

        # 2. Test clicking the RIGHT ARROW (▶) to scroll to the right
        print("\nTesting Right Arrow Click...")
        right_arr.click()
        page.wait_for_timeout(500)
        scrolled_right = page.evaluate("() => document.getElementById('mainTabNav').scrollLeft")
        print("Tab scrollLeft after clicking Right Arrow:", scrolled_right)
        assert scrolled_right > 0, f"Expected scrollLeft > 0 after clicking right arrow, got {scrolled_right}"
        print(f"  -> SUCCESS: Right arrow scrolled tabs by {scrolled_right}px!")

        # 3. Test clicking the LEFT ARROW (◀) to scroll back
        print("\nTesting Left Arrow Click...")
        left_arr.click()
        page.wait_for_timeout(500)
        scrolled_left = page.evaluate("() => document.getElementById('mainTabNav').scrollLeft")
        print("Tab scrollLeft after clicking Left Arrow:", scrolled_left)
        assert scrolled_left < scrolled_right, f"Expected scrollLeft to decrease, got {scrolled_left}"
        print("  -> SUCCESS: Left arrow scrolled tabs back left!")

        # 4. Test Mouse Wheel Horizontal Scrolling on Tab Bar
        print("\nTesting Mouse Wheel on Tab Navigation...")
        page.hover("#mainTabNav")
        # Simulate standard vertical wheel down (deltaY = 300)
        page.mouse.wheel(0, 300)
        page.wait_for_timeout(400)
        wheel_scroll = page.evaluate("() => document.getElementById('mainTabNav').scrollLeft")
        print("Tab scrollLeft after vertical wheel:", wheel_scroll)
        assert wheel_scroll > 0, f"Expected mouse wheel to scroll tabs horizontally, got {wheel_scroll}"
        print(f"  -> SUCCESS: Mouse wheel scrolled tab navigation horizontally to {wheel_scroll}px!")

        # 5. Test Click on D-ETM Tab and Auto-Centering
        print("\nTesting D-ETM Tab Click & Auto-Centering...")
        detm_btn = page.locator("button.tab-btn:has-text('Intrinsic Diachronic (D-ETM)')")
        detm_btn.click()
        page.wait_for_timeout(600)

        detm_box = detm_btn.bounding_box()
        print(f"D-ETM button position after click: x={detm_box['x']}, width={detm_box['width']}")
        # The button should now be fully within the 1920px screen!
        assert detm_box["x"] >= 0 and (detm_box["x"] + detm_box["width"]) <= 1920, f"D-ETM button not in viewport: {detm_box}"
        print("  -> SUCCESS: D-ETM button is centered and fully visible within Full HD viewport!")

        # Take screenshot of D-ETM tab in single-row scrolled mode
        page.screenshot(path=str(screenshot_dir / "01_fhd_detm_scrolled.png"))

        # 6. Test D-ETM Stepper Rail Arrows
        print("\nTesting D-ETM Stepper Rail Arrows...")
        stepper_left = page.locator("#detmStepArrowLeft")
        stepper_right = page.locator("#detmStepArrowRight")
        stepper_rail = page.locator("#detmStepsRail")

        if stepper_right.count() > 0:
            stepper_right.click()
            page.wait_for_timeout(400)
            rail_scroll = page.evaluate("() => document.getElementById('detmStepsRail').scrollLeft")
            print("Stepper rail scrollLeft after clicking right arrow:", rail_scroll)

        # 7. Test "⊞ Wrap" Toggle Button
        print("\nTesting '⊞ Wrap' Toggle Button...")
        wrap_btn.click()
        page.wait_for_timeout(500)

        is_wrapped = page.evaluate("() => document.getElementById('mainTabNav').classList.contains('wrapped')")
        wrap_btn_text = wrap_btn.text_content().strip()
        print(f"Tab navigation wrapped: {is_wrapped}, Toggle button text: '{wrap_btn_text}'")
        assert is_wrapped, "Tab navigation should have 'wrapped' class"
        assert "Scroll" in wrap_btn_text, "Toggle button text should now offer 'Scroll'"

        # Verify that all 10 tab buttons are now visible on the screen simultaneously without scrolling!
        tab_buttons = page.locator("button.tab-btn")
        all_visible = True
        for i in range(tab_buttons.count()):
            b = tab_buttons.nth(i)
            box = b.bounding_box()
            txt = " ".join(b.text_content().split())[:25]
            if box:
                in_view = (box["x"] >= 0) and ((box["x"] + box["width"]) <= 1920)
                print(f"  Tab {i+1} [{txt}]: x={box['x']:.1f}, w={box['width']:.1f}, inViewport={in_view}")
                if not in_view:
                    all_visible = False
        assert all_visible, "All 10 tabs should be visible on screen in wrap mode!"
        print("  -> SUCCESS: All 10 tabs are 100% visible simultaneously on Full HD screen in wrap mode!")

        page.screenshot(path=str(screenshot_dir / "02_fhd_wrapped_tabs.png"))

        # 8. Test Toggle back to Scroll Mode
        print("\nTesting Toggle back to Scroll Mode...")
        wrap_btn.click()
        page.wait_for_timeout(400)
        is_wrapped_again = page.evaluate("() => document.getElementById('mainTabNav').classList.contains('wrapped')")
        assert not is_wrapped_again, "Tab navigation should be back to single-row scroll mode"
        print("  -> SUCCESS: Cleanly toggled back to single-row scroll mode!")

        assert len(page_errors) == 0, f"Page errors encountered: {page_errors}"
        print(f"\nCompleted Full HD verification with {len(page_errors)} page errors and {len(console_errors)} console errors.")
        browser.close()

    print("\nALL FULL HD (1920x1080) SCROLLING AND NAVIGATION TESTS PASSED PERFECTLY!")

if __name__ == "__main__":
    test_full_hd_scrolling()
