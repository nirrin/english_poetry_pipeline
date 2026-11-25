import sys
from playwright.sync_api import sync_playwright

def test_index_detm_cv_browser():
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.on('console', lambda msg: errors.append(f'Console error: {msg.text}') if msg.type == 'error' else None)
        page.on('pageerror', lambda err: errors.append(f'Page error: {err}'))

        # Load index.html
        page.goto('file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html', wait_until='networkidle')
        print('Page loaded successfully:', page.title())

        # Check that CV chips are visible in sticky header
        chips = page.query_selector_all('.metric-chip')
        print(f'Total metric chips found: {len(chips)}')

        # Find the 5-Fold CV chip and click it
        cv_chip = page.query_selector('.metric-chip[title*="5-Fold Cross-Validation"]')
        assert cv_chip is not None, '5-Fold CV metric chip not found!'
        print('Clicking 5-Fold CV metric chip...')
        cv_chip.click()
        page.wait_for_timeout(500)

        # Check pane-detm is active
        pane_detm = page.query_selector('#pane-detm.active')
        assert pane_detm is not None, '#pane-detm is not active after clicking CV chip!'
        print('#pane-detm is active!')

        # Check #detm-cv-summary-section exists and is visible
        cv_sec = page.query_selector('#detm-cv-summary-section')
        assert cv_sec is not None, '#detm-cv-summary-section not found!'
        print('#detm-cv-summary-section is present!')

        # Check CV inside Phase 06 of the 6-Phase Pipeline
        cv_in_phase6 = page.query_selector('#detm-step-viewer-6 #detm-cv-summary-section')
        assert cv_in_phase6 is not None, '#detm-cv-summary-section not embedded inside Phase 06 viewer!'
        flow_node_6 = page.query_selector('#detm-flow-node-6')
        assert flow_node_6 is not None, '#detm-flow-node-6 not found!'
        flow_node_6.click()
        page.wait_for_timeout(300)

        viewer_6 = page.query_selector('#detm-step-viewer-6')
        assert viewer_6 is not None and "active" in (viewer_6.get_attribute("class") or "")

        # Check table rows in CV section
        rows = cv_in_phase6.query_selector_all('tbody tr')
        print(f'CV Phase 06 table rows: {len(rows)}')
        assert len(rows) >= 5, f'Expected at least 5 fold rows, found {len(rows)}'

        # Also test the Trajectory Stability chip
        page.goto('file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/index.html', wait_until='networkidle')
        stab_chip = page.query_selector('.metric-chip[title*="Trajectory Stability"]')
        assert stab_chip is not None, 'Trajectory stability metric chip not found!'
        stab_chip.click()
        page.wait_for_timeout(300)
        assert page.query_selector('#pane-detm.active') is not None, '#pane-detm should be active after clicking trajectory stability chip'

        browser.close()

    assert not errors, f'Console/page errors found: {errors}'
    print('SUCCESS: Zero console/page errors and all D-ETM cross-validation components verified!')

if __name__ == '__main__':
    test_index_detm_cv_browser()
