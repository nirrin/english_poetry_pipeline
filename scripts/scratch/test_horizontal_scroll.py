import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

def test_horizontal_scroll():
    html_path = Path("/var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html").resolve()
    print(f"Testing HTML: {html_path.as_uri()}")

    viewports = [
        {"name": "desktop_1920", "width": 1920, "height": 1080},
        {"name": "laptop_1200", "width": 1200, "height": 800},
        {"name": "tablet_1024", "width": 1024, "height": 768},
        {"name": "small_768", "width": 768, "height": 1024},
        {"name": "mobile_375", "width": 375, "height": 812},
    ]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        for vp in viewports:
            print(f"\n================ Testing Viewport: {vp['name']} ({vp['width']}x{vp['height']}) ================")
            context = browser.new_context(viewport={"width": vp["width"], "height": vp["height"]})
            page = context.new_page()

            console_errors = []
            page_errors = []
            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
            page.on("pageerror", lambda err: page_errors.append(str(err)))

            page.goto(html_path.as_uri(), wait_until="load")
            page.wait_for_timeout(500)

            # 1. Master Tab Navigation Horizontal Scroll
            tab_nav_info = page.evaluate("""() => {
                const el = document.querySelector('.tab-navigation');
                return el ? { scrollWidth: el.scrollWidth, clientWidth: el.clientWidth } : null;
            }""")
            if tab_nav_info:
                can_scroll_tabs = tab_nav_info["scrollWidth"] > tab_nav_info["clientWidth"]
                print(f"  Tab Navigation: clientW={tab_nav_info['clientWidth']}, scrollW={tab_nav_info['scrollWidth']}, horizScroll={can_scroll_tabs}")
                if vp["width"] <= 1200:
                    assert can_scroll_tabs, f"Expected tab navigation to have horizontal scroll at {vp['width']}px"

            # 2. Metrics Strip Horizontal Scroll
            metrics_info = page.evaluate("""() => {
                const el = document.querySelector('.metrics-strip');
                return el ? { scrollWidth: el.scrollWidth, clientWidth: el.clientWidth } : null;
            }""")
            if metrics_info:
                can_scroll_metrics = metrics_info["scrollWidth"] > metrics_info["clientWidth"]
                print(f"  Metrics Strip: clientW={metrics_info['clientWidth']}, scrollW={metrics_info['scrollWidth']}, horizScroll={can_scroll_metrics}")

            # Switch to D-ETM Tab
            detm_btn = page.locator("button.tab-btn:has-text('Intrinsic Diachronic (D-ETM)')")
            detm_btn.click()
            page.wait_for_timeout(400)

            # 3. D-ETM Stepper Rail Horizontal Scroll
            stepper_rail_info = page.evaluate("""() => {
                const el = document.getElementById('detmStepsRail');
                return el ? { scrollWidth: el.scrollWidth, clientWidth: el.clientWidth } : null;
            }""")
            if stepper_rail_info:
                can_scroll_stepper = stepper_rail_info["scrollWidth"] > stepper_rail_info["clientWidth"]
                print(f"  D-ETM Stepper Rail: clientW={stepper_rail_info['clientWidth']}, scrollW={stepper_rail_info['scrollWidth']}, horizScroll={can_scroll_stepper}")
                if vp["width"] <= 768:
                    assert can_scroll_stepper, f"Expected stepper rail to have horizontal scroll at {vp['width']}px"

            # 4. Flowchart SVG Container Horizontal Scroll (min-width: 1050px)
            flowchart_info = page.evaluate("""() => {
                const el = document.querySelector('.flowchart-svg-container');
                return el ? { scrollWidth: el.scrollWidth, clientWidth: el.clientWidth } : null;
            }""")
            if flowchart_info:
                can_scroll_flow = flowchart_info["scrollWidth"] > flowchart_info["clientWidth"]
                print(f"  Flowchart SVG: clientW={flowchart_info['clientWidth']}, scrollW={flowchart_info['scrollWidth']}, horizScroll={can_scroll_flow}")
                if vp["width"] < 1050:
                    assert can_scroll_flow, f"Expected flowchart SVG to have horizontal scroll at {vp['width']}px"

            # 5. D-ETM Subnav Horizontal Scroll
            subnav_info = page.evaluate("""() => {
                const el = document.querySelector('.detm-subnav');
                return el ? { scrollWidth: el.scrollWidth, clientWidth: el.clientWidth } : null;
            }""")
            if subnav_info:
                can_scroll_subnav = subnav_info["scrollWidth"] > subnav_info["clientWidth"]
                print(f"  D-ETM Subnav: clientW={subnav_info['clientWidth']}, scrollW={subnav_info['scrollWidth']}, horizScroll={can_scroll_subnav}")
                if vp["width"] <= 768:
                    assert can_scroll_subnav, f"Expected D-ETM subnav to have horizontal scroll at {vp['width']}px"

            # 6. D-ETM SVG Wrapper (Prevalence Graph min-width: 850px)
            svg_wrapper_info = page.evaluate("""() => {
                const el = document.querySelector('#detm-subpane-prevalence .detm-svg-wrapper');
                return el ? { scrollWidth: el.scrollWidth, clientWidth: el.clientWidth } : null;
            }""")
            if svg_wrapper_info:
                can_scroll_svg = svg_wrapper_info["scrollWidth"] > svg_wrapper_info["clientWidth"]
                print(f"  Prevalence SVG Wrapper: clientW={svg_wrapper_info['clientWidth']}, scrollW={svg_wrapper_info['scrollWidth']}, horizScroll={can_scroll_svg}")
                if vp["width"] < 850:
                    assert can_scroll_svg, f"Expected prevalence graph to have horizontal scroll at {vp['width']}px"

            # 7. Check Heatmaps sub-tab and selector
            page.evaluate("() => { const b = document.querySelectorAll('.detm-subnav-btn')[2]; if (b) b.click(); }")
            page.wait_for_timeout(300)
            hm_sel_info = page.evaluate("""() => {
                const el = document.querySelector('.detm-heatmap-selector');
                return el ? { scrollWidth: el.scrollWidth, clientWidth: el.clientWidth } : null;
            }""")
            if hm_sel_info:
                can_scroll_hm = hm_sel_info["scrollWidth"] > hm_sel_info["clientWidth"]
                print(f"  Heatmap Topic Selector: clientW={hm_sel_info['clientWidth']}, scrollW={hm_sel_info['scrollWidth']}, horizScroll={can_scroll_hm}")
                if vp["width"] <= 768:
                    assert can_scroll_hm, f"Expected heatmap selector to have horizontal scroll at {vp['width']}px"

            # 8. Check Cross-Validation table in CV sub-tab
            page.evaluate("() => { const b = document.querySelectorAll('.detm-subnav-btn')[5]; if (b) b.click(); }")
            page.wait_for_timeout(300)
            cv_table_info = page.evaluate("""() => {
                const el = document.querySelector('#detm-subpane-cv .detm-table-scroll');
                return el ? { scrollWidth: el.scrollWidth, clientWidth: el.clientWidth } : null;
            }""")
            if cv_table_info:
                can_scroll_cv = cv_table_info["scrollWidth"] > cv_table_info["clientWidth"]
                print(f"  CV Table Scroll Container: clientW={cv_table_info['clientWidth']}, scrollW={cv_table_info['scrollWidth']}, horizScroll={can_scroll_cv}")
                if vp["width"] <= 768:
                    assert can_scroll_cv, f"Expected CV table to have horizontal scroll at {vp['width']}px"

            assert len(page_errors) == 0, f"Page errors: {page_errors}"
            print(f"  -> Viewport {vp['name']} PASSED with 0 errors!")

            context.close()

        browser.close()
    print("\nAll horizontal scroll tests passed across all screen viewports!")

if __name__ == "__main__":
    test_horizontal_scroll()
