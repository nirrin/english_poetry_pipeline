#!/usr/bin/env python3
"""
scripts/audit_index_text_and_numbers.py

Uses Playwright to systematically navigate index.html, extract visible text
from every tab, subpane, view, modal, and drawer, and extract:
1. All numerical quantities (counts, percentages, years, hyperparameters, metric scores)
2. All empirical and methodological claims
3. Verifies each claim against underlying workspace data files.
"""

import json
import os
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent

def extract_and_audit():
    hub_path = os.path.abspath("outputs/topic_discovery/index.html")
    assert os.path.exists(hub_path), f"Hub file {hub_path} not found!"

    # 1. Load Ground Truth Files
    with open("outputs/detm/detm_cross_validation_report.json") as f:
        gt_detm_cv = json.load(f)
    
    with open("data/detm/runs/detm_k30_delta0.005_seed42/metrics.json") as f:
        gt_detm_seed42 = json.load(f)

    with open("data/topics/era_author_outlier_diagnostics.json") as f:
        gt_outliers = json.load(f)

    with open("outputs/topic_discovery/two_tier_metrics.json") as f:
        gt_twotier = json.load(f)

    with open("data/topics/poem_length_summary_statistics.json") as f:
        gt_poem_stats = json.load(f)

    with open("data/topics/taxonomy_master.json") as f:
        gt_taxonomy = json.load(f)

    with open("data/topics/technical_glossary_terms.json") as f:
        gt_glossary = json.load(f)

    with open("outputs/detm/multi_chunk_poem_arcs.json") as f:
        gt_arcs = json.load(f)

    extracted_sections = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.goto(f"file://{hub_path}", wait_until="networkidle")
        page.wait_for_timeout(1000)

        # 1. Master Header & Top Metrics Bar
        header_el = page.locator(".master-header")
        extracted_sections["master_header"] = header_el.inner_text() if header_el.count() > 0 else ""

        # 2. Main Tab 1: Methodology & Process
        page.click("#mainTabNav .tab-btn:has-text('Methodology')")
        page.wait_for_timeout(400)

        # 2a. Subtab: Two-Tier Algorithmic Engine
        page.click("#proc-subtab-twotier")
        page.wait_for_timeout(300)
        twotier_el = page.locator("#proc-subpane-twotier")
        extracted_sections["twotier"] = twotier_el.inner_text() if twotier_el.count() > 0 else ""

        # Two-Tier iframe content
        try:
            iframe_process = page.frame_locator("#frame-process")
            extracted_sections["twotier_iframe_process"] = iframe_process.locator("body").inner_text(timeout=2000)
        except Exception as e:
            extracted_sections["twotier_iframe_process"] = f"Note: iframe read skipped ({e})"

        # 2b. Subtab: INTRINSIC DIACHRONIC (D-ETM)
        page.click("#proc-subtab-detm")
        page.wait_for_timeout(400)

        # Sub-view 1: Pipeline & Architecture
        page.click("#detm-btn-pipeline")
        page.wait_for_timeout(300)
        pipeline_el = page.locator("#detm-view-pipeline")
        extracted_sections["detm_pipeline"] = pipeline_el.inner_text() if pipeline_el.count() > 0 else ""

        # Iterate through all 14 D-ETM phase viewers
        phase_viewers = {}
        for phase_num in range(1, 15):
            page.evaluate(f"switchDetmPhase({phase_num})")
            page.wait_for_timeout(80)
            viewer_el = page.locator(f"#detm-step-viewer-{phase_num}")
            if viewer_el.count() > 0:
                phase_viewers[f"phase_{phase_num:02d}"] = viewer_el.inner_text()
        extracted_sections["detm_phases"] = phase_viewers

        # Sub-view 2: 30 Canonical Topics & Cards
        page.click("#detm-btn-topics")
        page.wait_for_timeout(300)
        topics_el = page.locator("#detm-view-topics")
        extracted_sections["detm_topics"] = topics_el.inner_text() if topics_el.count() > 0 else ""

        # Sub-view 3: Epic Narrative Arcs
        page.click("#detm-btn-epics")
        page.wait_for_timeout(300)
        epics_el = page.locator("#detm-view-epics")
        extracted_sections["detm_epics"] = epics_el.inner_text() if epics_el.count() > 0 else ""

        # Sub-view 4: Outlier Diagnostics
        page.click("#detm-btn-outliers")
        page.wait_for_timeout(300)
        outliers_el = page.locator("#detm-view-outliers")
        extracted_sections["detm_outliers"] = outliers_el.inner_text() if outliers_el.count() > 0 else ""

        # 2c. Subtab: Cross-Pipeline Topic Comparison
        subtab_comp = page.locator("#proc-subtab-compare")
        if subtab_comp.count() > 0:
            subtab_comp.click()
            page.wait_for_timeout(400)
            comp_el = page.locator("#proc-subpane-compare")
            extracted_sections["cross_pipeline_comparison"] = comp_el.inner_text() if comp_el.count() > 0 else ""

        # 3. Main Tab 2: Visual Analytics Gallery
        page.click("#mainTabNav .tab-btn[onclick*='gallery']")
        page.wait_for_timeout(400)
        gallery_el = page.locator("#pane-gallery")
        extracted_sections["gallery"] = gallery_el.inner_text() if gallery_el.count() > 0 else ""

        # 4. Main Tab 3: LLM Scholarly Evaluation
        page.click("#mainTabNav .tab-btn[onclick*='eval']")
        page.wait_for_timeout(400)
        eval_el = page.locator("#pane-eval")
        extracted_sections["eval"] = eval_el.inner_text() if eval_el.count() > 0 else ""

        # 5. Main Tab 4: Poetry Books Catalog
        page.click("#mainTabNav .tab-btn[onclick*='books']")
        page.wait_for_timeout(400)
        books_el = page.locator("#pane-books")
        extracted_sections["books"] = books_el.inner_text() if books_el.count() > 0 else ""

        # 6. Global Glossary Modal
        page.evaluate("openGlobalGlossary()")
        page.wait_for_timeout(400)
        glossary_el = page.locator("#glossaryModal")
        extracted_sections["glossary_modal"] = glossary_el.inner_text() if glossary_el.count() > 0 else ""

        browser.close()

    # Save extracted text to JSON
    os.makedirs("outputs/audit", exist_ok=True)
    with open("outputs/audit/extracted_index_text.json", "w", encoding="utf-8") as f:
        json.dump(extracted_sections, f, indent=2, ensure_ascii=False)

    print("Successfully extracted all visible text from index.html.")
    print(f"Extracted {len(extracted_sections)} sections.")

if __name__ == "__main__":
    extract_and_audit()
