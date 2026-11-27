"""
Integration and Playwright UI tests for the reorganized D-ETM and Two-Tier architecture:
1. Sub-tabs under 'Methodology & Process':
   - 'Two-Tier Algorithmic Engine' (incorporating 11-Phase Architecture and Multi-Tier Topic Hierarchy)
   - 'INTRINSIC DIACHRONIC (D-ETM)' (incorporating 5-Fold Cross-Validation inside the pipeline)
2. Removed standalone 'Multi-Tier Topic Hierarchy' from top-level navbar #mainTabNav.
3. Two-Tier Engine sub-view switching between:
   - '11-Phase Engine Architecture & Mathematical Derivations'
   - 'Multi-Tier Topic Hierarchy'
4. 3 Publication-grade D-ETM SVG views integrated into 'Visual Analytics Gallery':
   - 'detm_prevalence': Decadal Prevalence Trajectories with:
     * In-graph legend removed from SVG
     * Selectable HTML table with full descriptive topic titles (e.g. 'Sensory Color & Verdant Nature')
     * Dynamic polyline spotlighting / dimming on click and hover
     * Quick search filtering by title and lemmas
     * Epistemology mode toggle (Author-Balanced vs. Poem-Weighted)
   - 'detm_drift': Intra-Topic Lexical Drift Heatmaps with Topic Selector
   - 'detm_arcs': Canonical Long Works Internal Arcs with Multi-Poem Dynamic Explorer
"""
import os
from playwright.sync_api import sync_playwright

def test_detm_reorganization_and_gallery():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page_errors = []
        page.on("pageerror", lambda err: page_errors.append(str(err)))
        page.on("console", lambda msg: page_errors.append(msg.text) if msg.type == "error" else None)

        os.makedirs("outputs/detm/screenshots", exist_ok=True)

        # 1. Load consolidated hub index.html
        hub_path = os.path.abspath("outputs/topic_discovery/index.html")
        page.goto(f"file://{hub_path}", wait_until="networkidle")

        # 2. Verify standalone Multi-Tier Topic Hierarchy was REMOVED from top-level navbar
        main_nav_hierarchy = page.query_selector("#mainTabNav .tab-btn:has-text('Multi-Tier Topic Hierarchy')")
        assert main_nav_hierarchy is None, "Standalone 'Multi-Tier Topic Hierarchy' button still present in #mainTabNav!"

        # 2b. Verify Longitudinal Dynamics and 2D Semantic Landscape were moved to Gallery (removed from #mainTabNav)
        main_nav_temporal = page.query_selector("#mainTabNav .tab-btn:has-text('Longitudinal Dynamics')")
        main_nav_landscape = page.query_selector("#mainTabNav .tab-btn:has-text('2D Semantic Landscape')")
        assert main_nav_temporal is None, "Standalone 'Longitudinal Dynamics' button still in #mainTabNav!"
        assert main_nav_landscape is None, "Standalone '2D Semantic Landscape' button still in #mainTabNav!"

        # 2c. Verify Thesis tab and standalone Sunburst tab were REMOVED from top-level navbar
        main_nav_thesis = page.query_selector("#mainTabNav .tab-btn:has-text('Thesis')")
        main_nav_sunburst = page.query_selector("#mainTabNav .tab-btn:has-text('Sunburst')")
        assert main_nav_thesis is None, "Standalone 'Thesis' button still in #mainTabNav!"
        assert main_nav_sunburst is None, "Standalone 'Sunburst & Treemap' button still in #mainTabNav!"
        assert page.query_selector("#pane-thesis") is None, "#pane-thesis should be removed from DOM!"
        assert page.query_selector("#pane-sunburst") is None, "#pane-sunburst should be removed from DOM!"

        # 3. Verify Methodology & Process subtabs
        proc_tab = page.query_selector("#mainTabNav .tab-btn:has-text('Methodology')")
        assert proc_tab is not None, "Methodology tab button not found!"
        proc_tab.click()
        page.wait_for_timeout(300)

        subtab_twotier = page.query_selector("#proc-subtab-twotier")
        subtab_detm = page.query_selector("#proc-subtab-detm")
        assert subtab_twotier is not None, "#proc-subtab-twotier not found!"
        assert subtab_detm is not None, "#proc-subtab-detm not found!"

        # Default sub-tab is Two-Tier
        assert "active" in (subtab_twotier.get_attribute("class") or "")
        pane_twotier = page.query_selector("#proc-subpane-twotier")
        assert pane_twotier is not None and "active" in (pane_twotier.get_attribute("class") or "")

        # 4. Verify Two-Tier Engine Sub-Views (Pipeline vs Hierarchy)
        btn_pipeline = page.query_selector("#twotier-btn-pipeline")
        btn_hierarchy = page.query_selector("#twotier-btn-hierarchy")
        view_pipeline = page.query_selector("#twotier-view-pipeline")
        view_hierarchy = page.query_selector("#twotier-view-hierarchy")

        assert btn_pipeline is not None, "#twotier-btn-pipeline not found!"
        assert btn_hierarchy is not None, "#twotier-btn-hierarchy not found!"
        assert view_pipeline is not None and "active" in (view_pipeline.get_attribute("class") or "")
        assert view_hierarchy is not None

        # Switch to Hierarchy sub-view under Two-Tier Engine
        btn_hierarchy.click()
        page.wait_for_timeout(300)
        assert "active" in (btn_hierarchy.get_attribute("class") or "")
        assert "active" in (view_hierarchy.get_attribute("class") or "")
        frame_hierarchy = view_hierarchy.query_selector("#frame-hierarchy")
        assert frame_hierarchy is not None, "#frame-hierarchy iframe not found in twotier hierarchy view!"
        page.screenshot(path="outputs/detm/screenshots/twotier_hierarchy_subview.png")

        # Switch back to Pipeline view
        btn_pipeline.click()
        page.wait_for_timeout(300)
        assert "active" in (btn_pipeline.get_attribute("class") or "")
        assert "active" in (view_pipeline.get_attribute("class") or "")

        # 5. Switch to D-ETM sub-tab under Methodology & Process
        subtab_detm.click()
        page.wait_for_timeout(300)
        assert "active" in (subtab_detm.get_attribute("class") or "")
        pane_detm = page.query_selector("#pane-detm")
        assert pane_detm is not None
        assert "active" in (pane_detm.get_attribute("class") or "")
        assert "proc-subpane" in (pane_detm.get_attribute("class") or "")

        # 5a. Verify D-ETM Harmonized Sub-Views (Pipeline vs Topics)
        detm_btn_pipeline = page.query_selector("#detm-btn-pipeline")
        detm_btn_topics = page.query_selector("#detm-btn-topics")
        detm_view_pipeline = page.query_selector("#detm-view-pipeline")
        detm_view_topics = page.query_selector("#detm-view-topics")

        assert detm_btn_pipeline is not None, "#detm-btn-pipeline button not found!"
        assert detm_btn_topics is not None, "#detm-btn-topics button not found!"
        assert detm_view_pipeline is not None, "#detm-view-pipeline not found!"
        assert detm_view_topics is not None, "#detm-view-topics not found!"

        # Default sub-view is 6-Phase Architecture & Mathematical Derivations
        assert "active" in (detm_btn_pipeline.get_attribute("class") or "")
        assert "active" in (detm_view_pipeline.get_attribute("class") or "")
        assert detm_view_pipeline.is_visible()
        page.screenshot(path="outputs/detm/screenshots/detm_architecture_view.png")

        # Switch to 30 Canonical Topics & Inspection Cards sub-view
        detm_btn_topics.click()
        page.wait_for_timeout(300)
        assert "active" in (detm_btn_topics.get_attribute("class") or "")
        assert "active" in (detm_view_topics.get_attribute("class") or "")
        assert detm_view_topics.is_visible()

        # Verify graph redirection banner was REMOVED as requested
        redirect_banner = detm_view_topics.query_selector(".gallery-redirect-banner")
        assert redirect_banner is None, "gallery-redirect-banner should be removed from D-ETM topics view!"

        # Verify 30 canonical topic cards are present
        topic_cards = detm_view_topics.query_selector_all(".detm-card")
        assert len(topic_cards) == 30, f"Expected 30 topic cards, found {len(topic_cards)}"

        # Verify topic cards are initially collapsed to title
        card_0 = topic_cards[0]
        body_0 = card_0.query_selector(".detm-card-body")
        assert body_0 is not None
        assert not body_0.is_visible(), "Topic card body should be collapsed initially!"

        # Test expanding topic card by clicking its header
        header_0 = card_0.query_selector(".detm-card-header")
        assert header_0 is not None
        header_0.click()
        page.wait_for_timeout(200)
        assert "expanded" in (card_0.get_attribute("class") or "")
        assert body_0.is_visible(), "Topic card body should be visible when expanded!"

        # Test collapsing topic card
        header_0.click()
        page.wait_for_timeout(200)
        assert not body_0.is_visible(), "Topic card body should collapse when clicked again!"

        # Test Expand All button
        btn_expand_all = detm_view_topics.query_selector("button:has-text('Expand All')")
        assert btn_expand_all is not None, "Expand All button not found!"
        btn_expand_all.click()
        page.wait_for_timeout(200)
        assert body_0.is_visible(), "Topic card should be expanded after Expand All!"

        # Test Collapse All button
        btn_collapse_all = detm_view_topics.query_selector("button:has-text('Collapse All')")
        assert btn_collapse_all is not None, "Collapse All button not found!"
        btn_collapse_all.click()
        page.wait_for_timeout(200)
        assert not body_0.is_visible(), "Topic card should be collapsed after Collapse All!"

        page.screenshot(path="outputs/detm/screenshots/detm_topics_collapsed_view.png")

        # Expand first card for detailed view screenshot
        header_0.click()
        page.wait_for_timeout(200)

        census_table = detm_view_topics.query_selector("#detmCensusTable")
        assert census_table is not None, "#detmCensusTable not found in author census section!"
        page.screenshot(path="outputs/detm/screenshots/detm_topics_inspection_view.png")

        # Switch back to 6-Phase Architecture view
        detm_btn_pipeline.click()
        page.wait_for_timeout(300)
        assert "active" in (detm_btn_pipeline.get_attribute("class") or "")
        assert "active" in (detm_view_pipeline.get_attribute("class") or "")

        # 6. Verify 5-Fold Cross-Validation is embedded inside D-ETM Pipeline Phase 06
        cv_in_phase6 = page.query_selector("#detm-step-viewer-6 #detm-cv-summary-section")
        assert cv_in_phase6 is not None, "#detm-cv-summary-section not embedded inside Phase 06 viewer!"

        # Click flow node 6 in the stepper flowchart
        flow_node_6 = page.query_selector("#detm-flow-node-6")
        assert flow_node_6 is not None, "#detm-flow-node-6 not found!"
        flow_node_6.click()
        page.wait_for_timeout(300)
        viewer_6 = page.query_selector("#detm-step-viewer-6")
        assert viewer_6 is not None and "active" in (viewer_6.get_attribute("class") or "")
        page.screenshot(path="outputs/detm/screenshots/detm_phase06_cross_validation.png")

        # 7. Verify Visual Analytics Gallery integration
        gallery_tab = page.query_selector("#mainTabNav .tab-btn:has-text('Visual Analytics Gallery')")
        assert gallery_tab is not None, "Gallery tab button not found!"
        gallery_tab.click()
        page.wait_for_timeout(300)

        # 7a. Verify Gallery Pipeline Filter Bar & Badges
        filter_bar = page.query_selector(".gallery-pipeline-filter-bar")
        assert filter_bar is not None, ".gallery-pipeline-filter-bar not found in gallery!"

        filter_all = page.query_selector(".gallery-pipeline-btn[data-pipeline='all']")
        filter_twotier = page.query_selector(".gallery-pipeline-btn[data-pipeline='twotier']")
        filter_detm = page.query_selector(".gallery-pipeline-btn[data-pipeline='detm']")
        filter_diag = page.query_selector(".gallery-pipeline-btn[data-pipeline='diagnostics']")

        assert filter_all is not None, "Filter button 'all' not found!"
        assert filter_twotier is not None, "Filter button 'twotier' not found!"
        assert filter_detm is not None, "Filter button 'detm' not found!"
        assert filter_diag is not None, "Filter button 'diagnostics' not found!"

        # Verify pipeline badges exist on pills
        badges = page.query_selector_all(".gallery-pill-pipeline-badge")
        assert len(badges) >= 13, f"Expected >= 13 pipeline badges, found {len(badges)}"

        # Test filtering by D-ETM pipeline
        filter_detm.click()
        page.wait_for_timeout(300)
        assert "active" in (filter_detm.get_attribute("class") or "")
        detm_pills = page.query_selector_all(".gallery-pill[data-pipeline='detm']")
        assert len(detm_pills) == 3, f"Expected 3 D-ETM pills, found {len(detm_pills)}"
        for dp in detm_pills:
            assert dp.is_visible(), f"D-ETM pill {dp.get_attribute('data-key')} should be visible"

        twotier_pills = page.query_selector_all(".gallery-pill[data-pipeline='twotier']")
        for tp in twotier_pills:
            assert not tp.is_visible(), f"Two-Tier pill {tp.get_attribute('data-key')} should be hidden under D-ETM filter"

        page.screenshot(path="outputs/detm/screenshots/gallery_pipeline_filter_detm.png")

        # Test filtering by Two-Tier pipeline
        filter_twotier.click()
        page.wait_for_timeout(300)
        assert "active" in (filter_twotier.get_attribute("class") or "")
        for tp in twotier_pills:
            assert tp.is_visible(), f"Two-Tier pill {tp.get_attribute('data-key')} should be visible"
        for dp in detm_pills:
            assert not dp.is_visible(), f"D-ETM pill {dp.get_attribute('data-key')} should be hidden under Two-Tier filter"

        # Restore all visualizations
        filter_all.click()
        page.wait_for_timeout(300)
        assert "active" in (filter_all.get_attribute("class") or "")
        for p in page.query_selector_all(".gallery-pill"):
            assert p.is_visible(), f"Gallery pill {p.get_attribute('data-key')} should be visible under 'all' filter"

        # Verify temporal, sunburst, and landscape gallery pills exist under Two-Tier Engine
        pill_temporal = page.query_selector(".gallery-pill[data-key='temporal']")
        pill_sunburst = page.query_selector(".gallery-pill[data-key='sunburst']")
        pill_landscape = page.query_selector(".gallery-pill[data-key='landscape']")
        assert pill_temporal is not None, "Pill 'temporal' not found in gallery!"
        assert pill_sunburst is not None, "Pill 'sunburst' not found in gallery!"
        assert pill_landscape is not None, "Pill 'landscape' not found in gallery!"
        assert "Two-Tier Engine" in pill_temporal.text_content()
        assert "Two-Tier Engine" in pill_sunburst.text_content()
        assert "Two-Tier Engine" in pill_landscape.text_content()

        # Test switching to sunburst view in gallery
        pill_sunburst.click()
        page.wait_for_timeout(400)
        panel_sunburst = page.query_selector("#panel-sunburst")
        assert panel_sunburst is not None and "active" in (panel_sunburst.get_attribute("class") or "")
        assert panel_sunburst.is_visible()
        frame_sunburst = panel_sunburst.query_selector("#frame-sunburst")
        assert frame_sunburst is not None
        assert frame_sunburst.get_attribute("srcdoc") is not None
        page.screenshot(path="outputs/detm/screenshots/gallery_sunburst_view.png")

        # Test switching to temporal view in gallery
        pill_temporal.click()
        page.wait_for_timeout(400)
        panel_temporal = page.query_selector("#panel-temporal")
        assert panel_temporal is not None and "active" in (panel_temporal.get_attribute("class") or "")
        assert panel_temporal.is_visible()
        frame_temporal = panel_temporal.query_selector("#frame-temporal")
        assert frame_temporal is not None
        assert frame_temporal.get_attribute("srcdoc") is not None
        page.screenshot(path="outputs/detm/screenshots/gallery_temporal_view.png")

        # Test switching to landscape view in gallery
        pill_landscape.click()
        page.wait_for_timeout(400)
        panel_landscape = page.query_selector("#panel-landscape")
        assert panel_landscape is not None and "active" in (panel_landscape.get_attribute("class") or "")
        assert panel_landscape.is_visible()
        frame_landscape = panel_landscape.query_selector("#frame-landscape")
        assert frame_landscape is not None
        assert frame_landscape.get_attribute("srcdoc") is not None
        page.screenshot(path="outputs/detm/screenshots/gallery_landscape_view.png")

        # Verify all 3 D-ETM gallery pills exist
        pill_prev = page.query_selector(".gallery-pill[data-key='detm_prevalence']")
        pill_drift = page.query_selector(".gallery-pill[data-key='detm_drift']")
        pill_arcs = page.query_selector(".gallery-pill[data-key='detm_arcs']")
        assert pill_prev is not None, "detm_prevalence pill not found!"
        assert pill_drift is not None, "detm_drift pill not found!"
        assert pill_arcs is not None, "detm_arcs pill not found!"

        # 8. Test detm_prevalence panel with Selectable HTML Table & Highlighting
        pill_prev.click()
        page.wait_for_timeout(300)
        panel_prev = page.query_selector("#panel-detm_prevalence")
        assert panel_prev is not None and "active" in (panel_prev.get_attribute("class") or "")
        assert panel_prev.is_visible()

        # 8a. Verify Pipeline Provenance Banner & Navigation Jump
        provenance_banner = panel_prev.query_selector(".gallery-pipeline-provenance")
        assert provenance_banner is not None, ".gallery-pipeline-provenance banner not found in detm_prevalence!"
        prov_pill = provenance_banner.query_selector(".provenance-pill")
        assert prov_pill is not None
        assert "D-ETM" in prov_pill.text_content(), f"Unexpected provenance pill: {prov_pill.text_content()}"
        prov_text = provenance_banner.query_selector(".provenance-text")
        assert prov_text is not None
        assert "Dynamic State-Space" in prov_text.text_content() or "Phases 1–6" in prov_text.text_content()
        jump_btn = provenance_banner.query_selector(".provenance-jump-btn")
        assert jump_btn is not None, ".provenance-jump-btn not found!"
        page.screenshot(path="outputs/detm/screenshots/gallery_provenance_banner.png")

        # Test Jump to Methodology & Process
        jump_btn.click()
        page.wait_for_timeout(300)
        proc_tab = page.query_selector("#mainTabNav .tab-btn:has-text('Methodology')")
        assert "active" in (proc_tab.get_attribute("class") or ""), "Methodology tab should be active after jump!"
        subtab_detm = page.query_selector("#proc-subtab-detm")
        assert "active" in (subtab_detm.get_attribute("class") or ""), "D-ETM sub-tab should be active after jump!"
        detm_btn_pipeline = page.query_selector("#detm-btn-pipeline")
        assert "active" in (detm_btn_pipeline.get_attribute("class") or ""), "D-ETM pipeline view should be active after jump!"

        # Return to Gallery for remaining assertions
        gallery_tab.click()
        page.wait_for_timeout(300)
        pill_prev.click()
        page.wait_for_timeout(300)

        svg_prev = panel_prev.query_selector("#galleryDetmPrevAuthor svg")
        assert svg_prev is not None, "Author-balanced SVG not found in panel-detm_prevalence!"

        # Verify SVG polylines and stream ribbons
        prev_lines = svg_prev.query_selector_all(".detm-prev-line")
        assert len(prev_lines) == 30, f"Expected 30 polylines with .detm-prev-line, found {len(prev_lines)}"
        stream_ribbons = svg_prev.query_selector_all(".detm-prev-stream")
        assert len(stream_ribbons) == 30, f"Expected 30 stream ribbons with .detm-prev-stream, found {len(stream_ribbons)}"

        # Verify Selectable HTML Table exists
        sel_table = panel_prev.query_selector(".detm-selectable-topics-table")
        assert sel_table is not None, ".detm-selectable-topics-table not found in gallery sidebar!"

        # Verify 30 rows in table
        table_rows = panel_prev.query_selector_all(".detm-topic-table-row")
        assert len(table_rows) == 30, f"Expected 30 topic table rows, found {len(table_rows)}"

        # Verify rows use actual descriptive topic titles (e.g. 'Sensory Color & Verdant Nature', 'Chivalric Romance & Verse Saga')
        first_row_title = panel_prev.query_selector("#detm-topic-row-0 .detm-topic-title").text_content().strip()
        second_row_title = panel_prev.query_selector("#detm-topic-row-1 .detm-topic-title").text_content().strip()
        assert len(first_row_title) > 5 and not first_row_title.startswith("T00: Topic 0"), f"Expected descriptive title, got: {first_row_title}"
        assert len(second_row_title) > 5 and not second_row_title.startswith("T01: Topic 1"), f"Expected descriptive title, got: {second_row_title}"

        # Test selecting a topic via the table row (click on row 0)
        row_0 = panel_prev.query_selector("#detm-topic-row-0")
        row_0.click()
        page.wait_for_timeout(300)

        # Row should be marked selected
        assert "selected" in (row_0.get_attribute("class") or "")

        # Pinned polyline 0 should have stroke-width 5 and not be dimmed
        line_0 = svg_prev.query_selector("#detm-prev-line-0")
        assert line_0 is not None
        assert "stroke-width: 5" in (line_0.get_attribute("style") or "") or "stroke-width: 5px" in (line_0.get_attribute("style") or "") or "5.0" in (line_0.get_attribute("style") or "")

        # Other polyline (e.g. line 1) should be dimmed (opacity: 0.12)
        line_1 = svg_prev.query_selector("#detm-prev-line-1")
        assert line_1 is not None
        assert "0.12" in (line_1.get_attribute("style") or "") or "dimmed" in (line_1.get_attribute("class") or "")

        page.screenshot(path="outputs/detm/screenshots/gallery_detm_prev_table_selected.png")

        # Test filter input in sidebar table
        filter_input = panel_prev.query_selector("#detmGalleryTopicFilter")
        assert filter_input is not None, "#detmGalleryTopicFilter input not found!"
        filter_input.fill(first_row_title.split()[0])  # Search for the first word of topic 0
        page.wait_for_timeout(300)

        # Row 0 should be visible, others should be display: none
        assert row_0.is_visible(), "Matching topic row should be visible after filtering"
        visible_rows = [r for r in table_rows if r.is_visible()]
        assert len(visible_rows) < 30, f"Expected filtered rows < 30, got {len(visible_rows)}"

        # Clear filter
        filter_input.fill("")
        page.wait_for_timeout(200)

        # Test epistemology toggle in detm_prevalence
        toggle_vol = panel_prev.query_selector("#galleryPerspBtnMarket")
        assert toggle_vol is not None, "#galleryPerspBtnMarket button not found!"
        toggle_vol.click()
        page.wait_for_timeout(300)
        assert "active" in (toggle_vol.get_attribute("class") or "")
        svg_market = panel_prev.query_selector("#galleryDetmPrevMarket svg")
        assert svg_market is not None and panel_prev.query_selector("#galleryDetmPrevMarket").is_visible()

        # Switch back to author-balanced
        toggle_auth = panel_prev.query_selector("#galleryPerspBtnAuthor")
        assert toggle_auth is not None
        toggle_auth.click()
        page.wait_for_timeout(300)
        assert "active" in (toggle_auth.get_attribute("class") or "")

        # 9. Test detm_drift panel
        pill_drift.click()
        page.wait_for_timeout(300)
        panel_drift = page.query_selector("#panel-detm_drift")
        assert panel_drift is not None and "active" in (panel_drift.get_attribute("class") or "")
        assert panel_drift.is_visible()
        svg_drift = panel_drift.query_selector(".gallery-detm-hm-view svg")
        assert svg_drift is not None

        # Test topic switch in detm_drift
        t1_btn = panel_drift.query_selector(".gallery-detm-hm-btn:nth-child(2)")
        assert t1_btn is not None
        t1_btn.click()
        page.wait_for_timeout(300)

        # 10. Test detm_arcs panel
        pill_arcs.click()
        page.wait_for_timeout(300)
        panel_arcs = page.query_selector("#panel-detm_arcs")
        assert panel_arcs is not None and "active" in (panel_arcs.get_attribute("class") or "")
        assert panel_arcs.is_visible()
        svg_arc = panel_arcs.query_selector("#stage-detm_arcs svg")
        assert svg_arc is not None

        # Test dynamic multi-poem explorer
        poem_sel = panel_arcs.query_selector("#detmPoemSelectGallery")
        assert poem_sel is not None
        options = poem_sel.query_selector_all("option")
        assert len(options) > 10, f"Expected > 10 poem options, found {len(options)}"
        poem_sel.select_option(index=2)
        page.wait_for_timeout(300)
        assert panel_arcs.query_selector("#dynamicArcSvgGallery") is not None

        # Test pan/zoom toolbar
        zoom_in = panel_arcs.query_selector(".zoom-btn[title*='Zoom In']")
        assert zoom_in is not None
        zoom_in.click()
        page.wait_for_timeout(100)

        # Save final verification screenshots
        page.screenshot(path="outputs/detm/screenshots/gallery_detm_arcs_verified.png")
        pill_drift.click()
        page.wait_for_timeout(200)
        page.screenshot(path="outputs/detm/screenshots/gallery_detm_drift_verified.png")
        pill_prev.click()
        page.wait_for_timeout(200)
        page.screenshot(path="outputs/detm/screenshots/gallery_detm_prev_verified.png")
        proc_tab.click()
        subtab_detm.click()
        page.wait_for_timeout(200)
        page.screenshot(path="outputs/detm/screenshots/methodology_detm_subtab_verified.png")

        browser.close()

    assert len(page_errors) == 0, f"Page errors encountered: {page_errors}"

if __name__ == "__main__":
    test_detm_reorganization_and_gallery()
    print("ALL TESTS PASSED!")
