import os
import time
from playwright.sync_api import sync_playwright

def run_diagnostic_audit():
    hub_path = os.path.abspath("outputs/topic_discovery/index.html")
    file_url = f"file://{hub_path}"
    print(f"Loading {file_url}...")

    issues = []
    warnings = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1920, "height": 1080})
        page = context.new_page()

        page.on("pageerror", lambda err: issues.append(f"[PAGE ERROR] {err}"))
        page.on("console", lambda msg: issues.append(f"[CONSOLE ERROR] {msg.text}") if msg.type == "error" else None)

        start_time = time.time()
        page.goto(file_url, wait_until="networkidle")
        load_time = time.time() - start_time
        print(f"Page loaded in {load_time:.2f}s")
        if load_time > 5.0:
            warnings.append(f"Slow initial load time: {load_time:.2f}s")

        # 1. Audit Tab 1: Methodology & Process
        print("\n--- Auditing Tab 1: Methodology & Process ---")
        proc_btn = page.query_selector("#mainTabNav .tab-btn[onclick*='process']")
        assert proc_btn is not None, "Process tab button missing"
        proc_btn.click()
        page.wait_for_timeout(300)

        # Check Two-Tier subpane
        subtab_twotier = page.query_selector("#proc-subtab-twotier")
        assert subtab_twotier is not None
        subtab_twotier.click()
        page.wait_for_timeout(200)

        # Check switch between pipeline and hierarchy views
        btn_hier = page.query_selector("#twotier-btn-hierarchy")
        if btn_hier:
            btn_hier.click()
            page.wait_for_timeout(400)
            iframe_h = page.query_selector("#frame-hierarchy")
            if not iframe_h or not iframe_h.get_attribute("srcdoc"):
                issues.append("Two-Tier Hierarchy iframe failed to load srcdoc on view switch")
        btn_pipe = page.query_selector("#twotier-btn-pipeline")
        if btn_pipe:
            btn_pipe.click()
            page.wait_for_timeout(200)

        # Check D-ETM subpane
        subtab_detm = page.query_selector("#proc-subtab-detm")
        if subtab_detm:
            subtab_detm.click()
            page.wait_for_timeout(300)
            detm_btn_pipeline = page.query_selector("#detm-btn-pipeline")
            if detm_btn_pipeline:
                detm_btn_pipeline.click()
                page.wait_for_timeout(200)
            # Test flow nodes
            for i in range(1, 7):
                node = page.query_selector(f"#detm-flow-node-{i}")
                if node:
                    rect = node.query_selector("rect")
                    if rect:
                        rect.click(force=True)
                    else:
                        page.evaluate(f"switchDetmPhase({i})")
                    page.wait_for_timeout(100)
                    viewer = page.query_selector(f"#detm-step-viewer-{i}")
                    if not viewer or not viewer.is_visible():
                        issues.append(f"D-ETM step viewer {i} not visible after clicking flow node")
            
            # Test topic cards subview
            btn_detm_topics = page.query_selector("#detm-btn-topics")
            if btn_detm_topics:
                btn_detm_topics.click()
                page.wait_for_timeout(300)
                cards = page.query_selector_all(".detm-card")
                if len(cards) != 30:
                    issues.append(f"Expected 30 D-ETM topic cards, found {len(cards)}")
                # Expand first card
                if cards:
                    cards[0].query_selector(".detm-card-header").click()
                    page.wait_for_timeout(200)
                    if not cards[0].query_selector(".detm-card-body").is_visible():
                        issues.append("First D-ETM card body did not expand on click")

            # Test epics & outliers views
            btn_detm_epics = page.query_selector("#detm-btn-epics")
            if btn_detm_epics:
                btn_detm_epics.click()
                page.wait_for_timeout(200)
                selA = page.query_selector("#detmPoemSelectA")
                if selA:
                    selA.select_option(index=1)
                    page.wait_for_timeout(200)

        # Check Compare subpane
        subtab_comp = page.query_selector("#proc-subtab-compare")
        if subtab_comp:
            subtab_comp.click()
            page.wait_for_timeout(300)
            comp_pane = page.query_selector("#proc-subpane-compare")
            if not comp_pane or not comp_pane.is_visible():
                issues.append("Comparison subpane not visible after clicking compare subtab")
            # Search filter
            s_input = page.query_selector("#compareCrosswalkSearch")
            if s_input:
                s_input.fill("M01")
                page.wait_for_timeout(100)
                s_input.fill("")

        # 2. Audit Tab 2: Visual Analytics Gallery
        print("\n--- Auditing Tab 2: Visual Analytics Gallery ---")
        gallery_btn = page.query_selector("#mainTabNav .tab-btn[onclick*='gallery']")
        assert gallery_btn is not None
        gallery_btn.click()
        page.wait_for_timeout(300)

        pills = page.query_selector_all(".gallery-pill")
        print(f"Found {len(pills)} gallery pills")
        for pill in pills:
            key = pill.get_attribute("data-key")
            pill.click()
            page.wait_for_timeout(250)
            panel = page.query_selector(f"#panel-{key}")
            if not panel or not panel.is_visible():
                issues.append(f"Gallery panel for key '{key}' did not display after pill click")
            else:
                # Check for iframes in interactive apps
                if key in ["temporal", "landscape", "sunburst"]:
                    iframe = panel.query_selector(f"#frame-{key}")
                    if not iframe:
                        issues.append(f"Missing iframe in interactive panel '{key}'")
                    elif not iframe.get_attribute("srcdoc"):
                        issues.append(f"Iframe srcdoc not loaded in interactive panel '{key}'")

        # Specific audit of #panel-detm_prevalence
        pill_prev = page.query_selector(".gallery-pill[data-key='detm_prevalence']")
        if pill_prev:
            pill_prev.click()
            page.wait_for_timeout(300)
            panel_prev = page.query_selector("#panel-detm_prevalence")
            # Check layout heights and widths
            layout = panel_prev.query_selector(".gallery-viewport-layout")
            sidebar = panel_prev.query_selector(".gallery-legend-sidebar")
            topics_list = panel_prev.query_selector(".gallery-legend-list")
            
            sidebar_box = sidebar.bounding_box() if sidebar else None
            list_box = topics_list.bounding_box() if topics_list else None
            print(f"Sidebar bbox: {sidebar_box}")
            print(f"Topics list bbox: {list_box}")
            if sidebar_box and list_box:
                dead_space = (sidebar_box['y'] + sidebar_box['height']) - (list_box['y'] + list_box['height'])
                print(f"Dead space at bottom of sidebar: {dead_space:.1f}px")
                if dead_space > 30:
                    warnings.append(f"Topic selection list in detm_prevalence has {dead_space:.1f}px empty space at bottom of sidebar")

            # Test selectable Eras in D-ETM Decadal Prevalence Streamgraph
            eras_ribbon = panel_prev.query_selector("#detmErasRibbon")
            if not eras_ribbon:
                issues.append("Missing #detmErasRibbon in panel-detm_prevalence")
            else:
                era_pills = eras_ribbon.query_selector_all(".detm-era-pill")
                print(f"Found {len(era_pills)} D-ETM era pills")
                if len(era_pills) != 5:
                    issues.append(f"Expected 5 D-ETM era pills, found {len(era_pills)}")
                
                # Test selecting Romantic era
                pill_romantic = eras_ribbon.query_selector(".detm-era-pill[data-era='romantic']")
                if pill_romantic:
                    pill_romantic.click()
                    page.wait_for_timeout(300)
                    assert "active" in (pill_romantic.get_attribute("class") or "")
                    # Verify SVG was updated with Romantic decades
                    svg_el = panel_prev.query_selector("#galleryDetmPrevAuthor svg")
                    if not svg_el:
                        issues.append("SVG element missing after selecting Romantic era")
                    else:
                        decade_texts = [t.text_content() for t in svg_el.query_selector_all("text") if "18" in t.text_content()]
                        print(f"Romantic era decade labels: {decade_texts}")
                        if "1800s" not in decade_texts or "1830s" not in decade_texts or "1890s" in decade_texts:
                            issues.append(f"Unexpected decades in Romantic era view: {decade_texts}")
                        # Verify stream ribbons exist
                        ribbons = svg_el.query_selector_all(".detm-prev-stream")
                        if len(ribbons) != 30:
                            issues.append(f"Expected 30 stream ribbons in Romantic view, found {len(ribbons)}")

                # Test selecting Modernism era
                pill_mod = eras_ribbon.query_selector(".detm-era-pill[data-era='modernism']")
                if pill_mod:
                    pill_mod.click()
                    page.wait_for_timeout(300)
                    svg_el = panel_prev.query_selector("#galleryDetmPrevAuthor svg")
                    mod_texts = [t.text_content() for t in svg_el.query_selector_all("text") if "19" in t.text_content()]
                    print(f"Modernism era decade labels: {mod_texts}")
                    if "1910s" not in mod_texts or "1920s" not in mod_texts or "1800s" in [t.text_content() for t in svg_el.query_selector_all("text")]:
                        issues.append(f"Unexpected decades in Modernism view: {mod_texts}")

                # Test resetting to All Eras
                pill_all = eras_ribbon.query_selector(".detm-era-pill[data-era='all']")
                if pill_all:
                    pill_all.click()
                    page.wait_for_timeout(300)
                    svg_el = panel_prev.query_selector("#galleryDetmPrevAuthor svg")
                    all_texts = [t.text_content() for t in svg_el.query_selector_all("text") if ("18" in t.text_content() or "19" in t.text_content())]
                    if len(all_texts) < 13:
                        issues.append(f"Expected 13 decade labels after reset to All Eras, found {len(all_texts)}")

            # Check topic selection spotlighting
            row_0 = panel_prev.query_selector("#detm-topic-row-0")
            if row_0:
                row_0.click()
                page.wait_for_timeout(200)
                assert "selected" in (row_0.get_attribute("class") or "")
                line_0 = panel_prev.query_selector("#detm-prev-line-0")
                if line_0:
                    assert "stroke-width: 5" in (line_0.get_attribute("style") or "") or "stroke-width: 5px" in (line_0.get_attribute("style") or "") or "5.0" in (line_0.get_attribute("style") or "")
                # Reset spotlight
                btn_reset_spot = panel_prev.query_selector("button:has-text('Reset Spotlight')")
                if btn_reset_spot:
                    btn_reset_spot.click()
                    page.wait_for_timeout(150)

            # Check epistemology switch
            btn_market = panel_prev.query_selector("#galleryPerspBtnMarket")
            if btn_market:
                btn_market.click()
                page.wait_for_timeout(250)
                svg_m = panel_prev.query_selector("#galleryDetmPrevMarket svg")
                if not svg_m:
                    issues.append("Poem-weighted market SVG not rendered")
            btn_author = panel_prev.query_selector("#galleryPerspBtnAuthor")
            if btn_author:
                btn_author.click()
                page.wait_for_timeout(250)
                svg_a = panel_prev.query_selector("#galleryDetmPrevAuthor svg")
                if not svg_a:
                    issues.append("Author-balanced SVG not rendered")

        # 3. Audit Tab 3: LLM Scholarly Evaluation
        print("\n--- Auditing Tab 3: LLM Scholarly Evaluation ---")
        eval_btn = page.query_selector("#mainTabNav .tab-btn[onclick*='eval']")
        if eval_btn:
            eval_btn.click()
            page.wait_for_timeout(300)
            pane_eval = page.query_selector("#pane-eval")
            if not pane_eval or not pane_eval.is_visible():
                issues.append("LLM Eval pane not visible after clicking tab")

        # 4. Audit Tab 4: Poetry Books Catalog
        print("\n--- Auditing Tab 4: Poetry Books Catalog ---")
        books_btn = page.query_selector("#mainTabNav .tab-btn[onclick*='books']")
        if books_btn:
            books_btn.click()
            page.wait_for_timeout(300)
            pane_books = page.query_selector("#pane-books")
            if not pane_books or not pane_books.is_visible():
                issues.append("Books catalog pane not visible after clicking tab")
            
            # Test filter and sort
            b_search = page.query_selector("#booksSearchInput")
            if b_search:
                b_search.fill("Wordsworth")
                page.wait_for_timeout(200)
                b_search.fill("")
                page.wait_for_timeout(200)

        # 5. Audit Global Glossary Modal
        print("\n--- Auditing Global Glossary Modal ---")
        # Ensure active input is blurred before testing keyboard shortcut
        page.evaluate("if (document.activeElement) document.activeElement.blur();")
        page.keyboard.press("KeyG")
        page.wait_for_timeout(300)
        glossary = page.query_selector("#globalGlossaryModal")
        if not glossary or not glossary.is_visible():
            issues.append("Global glossary modal did not open on pressing 'G'")
        else:
            # Test search in glossary
            g_input = page.query_selector("#globalGlossarySearch")
            if g_input:
                g_input.fill("D-ETM")
                page.wait_for_timeout(200)
                g_input.fill("")
            # Close glossary
            close_btn = page.query_selector(".global-glossary-close")
            if close_btn:
                close_btn.click()
                page.wait_for_timeout(200)
                if glossary.is_visible():
                    issues.append("Global glossary did not close on clicking close button")

        browser.close()

    print("\n" + "="*50)
    print("AUDIT RESULTS:")
    print(f"Total issues found: {len(issues)}")
    for iss in issues:
        print(f"  ❌ {iss}")
    print(f"Total warnings found: {len(warnings)}")
    for warn in warnings:
        print(f"  ⚠️ {warn}")
    print("="*50)
    return issues, warnings

if __name__ == "__main__":
    run_diagnostic_audit()
