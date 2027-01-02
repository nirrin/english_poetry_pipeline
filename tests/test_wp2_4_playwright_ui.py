"""Playwright end-to-end UI tests for the WP2.4 Avian Reader Workbench."""
from __future__ import annotations

import threading
from pathlib import Path

import pytest
from playwright.sync_api import expect, sync_playwright

from wp2.reader_app.app import (
    WorkbenchHandler,
    WorkbenchServer,
    init_db_from_cases,
    sha256_bytes,
)


def _select_poem_substring(page, substring: str) -> None:
    """Create a real browser DOM Selection on the exact substring inside #poem-body."""
    ok = page.evaluate(
        """(substr) => {
            const pre = document.getElementById('poem-body');
            const node = pre.firstChild;
            if (!node || node.nodeType !== Node.TEXT_NODE) return false;
            const idx = node.textContent.indexOf(substr);
            if (idx < 0) return false;
            const range = document.createRange();
            range.setStart(node, idx);
            range.setEnd(node, idx + substr.length);
            const sel = window.getSelection();
            sel.removeAllRanges();
            sel.addRange(range);
            return true;
        }""",
        substring,
    )
    assert ok, f"Could not select {substring!r} in #poem-body"


def test_playwright_workbench_full_flows_and_ui_invariants(tmp_path: Path) -> None:
    body1 = (
        "O nightingale, thy sorrow breaks my heart\n"
        "High in the darkling thorn thy clear notes ring.\n"
        "Teach me half thy art before the spring depart."
    )
    body2 = "The iron crane hoisted the stone above the quiet roof.\nBuilders rested at dusk."

    cases = [
        {
            "packet_version": "v1",
            "round_id": "pw_r1",
            "case_alias": "PW-001",
            "order": 1,
            "input_condition": "body_only",
            "poem_body": body1,
            "body_sha256": sha256_bytes(body1),
            "line_count": 3,
            "char_count": len(body1),
        },
        {
            "packet_version": "v1",
            "round_id": "pw_r1",
            "case_alias": "PW-002",
            "order": 2,
            "input_condition": "body_only",
            "poem_body": body2,
            "body_sha256": sha256_bytes(body2),
            "line_count": 2,
            "char_count": len(body2),
        },
    ]
    db_path = tmp_path / "pw_test.sqlite"
    init_db_from_cases(db_path, cases, mode="dev", source_desc="playwright_test")

    srv = WorkbenchServer(("127.0.0.1", 0), WorkbenchHandler)
    srv.db_path = db_path
    base_url = f"http://127.0.0.1:{srv.server_port}"
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()

    console_errors: list[str] = []
    page_errors: list[str] = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1440, "height": 960})
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda exc: page_errors.append(str(exc)))

            page.goto(base_url, wait_until="networkidle")
            expect(page.locator("#case-alias-display")).to_have_text("PW-001")
            expect(page.locator("#form-heading")).not_to_contain_text("Preselected")
            expect(page.locator("#btn-lock")).to_be_hidden()
            expect(page.locator("#btn-next")).to_be_visible()

            # Check Glossary dialog opens, has examples, and has zero underscores
            page.click("#btn-glossary")
            expect(page.locator("#glossary-dialog")).to_be_visible()
            glossary_text = page.locator("#glossary-body").inner_text()
            assert "_" not in glossary_text, "Visible glossary must not contain underscores"
            assert "Literal Representation" in glossary_text
            assert "Figurative Representation" in glossary_text
            assert "Not applicable" in glossary_text and "Not supported" in glossary_text
            page.locator("#glossary-dialog button[value='close']").click()
            expect(page.locator("#glossary-dialog")).to_be_hidden()

            # Anchor 3 spans, then test removing E3 later to verify dangling-ref cleanup
            _select_poem_substring(page, "O nightingale, thy sorrow breaks my heart")
            page.click("#btn-add-evidence")
            _select_poem_substring(page, "Teach me half thy art before the spring depart.")
            page.click("#btn-add-evidence")
            _select_poem_substring(page, "High in the darkling thorn")
            page.click("#btn-add-evidence")
            expect(page.locator("#ev-count")).to_have_text("3")

            # Step 1: Coverage & Familiarity
            page.locator("input[name='coverage'][value='complete']").check()
            page.locator("input[name='familiarity'][value='unfamiliar']").check()
            page.click("#btn-next")

            # Step 2: Test Absent -> Present transition clears stale not_applicable values
            page.locator("input[name='presence'][value='absent']").check()
            page.locator("input[name='presence'][value='present']").check()
            page.click("#btn-next")

            # Step 3: Occurrences — verify multi-select checkbox persistence & no stale closure bug!
            step3_text = page.locator("#step-container").inner_text()
            assert "Local representation for this occurrence" not in step3_text  # before adding card
            assert "Literal:" in step3_text and "Figurative:" in step3_text
            page.locator("input[name='rep'][value='literal']").check()
            page.get_by_role("button", name="+ Add Avian Occurrence").click()

            occ_card = page.locator(".card").first
            occ_text = occ_card.inner_text()
            assert "Local representation for this occurrence" in occ_text
            assert "Avian imagery salience" in occ_text

            # Check E1, E2, E3 then remove E3 from evidence tray to verify purge!
            occ_card.locator("input[type='checkbox'][value='E1']").check()
            occ_card.locator("input[type='checkbox'][value='E2']").check()
            occ_card.locator("input[type='checkbox'][value='E3']").check()
            page.locator("#evidence-list li").nth(2).get_by_role("button", name="Remove").click()
            expect(page.locator("#ev-count")).to_have_text("2")
            occ_card = page.locator(".card").first
            expect(occ_card.locator("input[type='checkbox'][value='E1']")).to_be_checked()
            expect(occ_card.locator("input[type='checkbox'][value='E2']")).to_be_checked()

            occ_card.locator("input[type='text']").fill("nightingale")
            occ_card.locator("input[name='occ_orig_0'][value='explicit_body']").check()

            # Multi-select subtypes: check 3, uncheck 1 -> 2 must remain!
            occ_card.locator("input[type='checkbox'][value='avian_creature']").check()
            occ_card.locator("input[type='checkbox'][value='identifiable_species_group']").check()
            occ_card.locator("input[type='checkbox'][value='avian_vocalization']").check()
            occ_card.locator("input[type='checkbox'][value='identifiable_species_group']").uncheck()

            occ_card.locator("input[name='occ_rep_0'][value='literal']").check()
            # Voice exclusivity test on occurrence: check audible, then not_applicable (unchecks audible), then audible again
            occ_card.locator("input[type='checkbox'][value='audible_represented']").check()
            occ_card.locator("input[type='checkbox'][value='not_applicable']").check()
            expect(occ_card.locator("input[type='checkbox'][value='audible_represented']")).not_to_be_checked()
            occ_card.locator("input[type='checkbox'][value='audible_represented']").check()
            expect(occ_card.locator("input[type='checkbox'][value='not_applicable']")).not_to_be_checked()
            occ_card.locator("input[name='occ_sal_0'][value='not_applicable']").check()
            page.click("#btn-next")

            # Step 4: Themes
            step4_text = page.locator("#step-container").inner_text()
            assert "Bird is Absent" in step4_text and "Bird =" not in step4_text
            page.locator("input[name='theme_state'][value='supported']").check()
            page.get_by_role("button", name="+ Add Theme").click()
            th_card = page.locator(".card").first
            th_card.locator("input[type='text']").fill("sorrow and poetic inspiration")
            th_card.locator("fieldset").nth(0).locator("input[value='E1']").check()
            th_card.locator("fieldset").nth(0).locator("input[value='E2']").check()
            th_card.locator("input[name='th_rel_0'][value='direct']").check()
            th_card = page.locator(".card").first
            th_card.locator("fieldset").nth(2).locator("input[value='E1']").check()
            th_card.locator("textarea").fill("The nightingale's song directly voices sorrow and poetic longing.")
            page.click("#btn-next")

            # Step 5: Functions & Centrality
            step5_text = page.locator("#step-container").inner_text()
            assert "Literary Functions (own words first):" in step5_text
            assert "Secondary:" in step5_text and "Organizing:" in step5_text
            page.get_by_role("button", name="+ Add Literary Function").click()
            fn_card = page.locator(".card").first
            fn_card.locator("input[type='text']").nth(0).fill("inspires poetic craft through song")
            fn_card.locator("input[name='fn_disp_0'][value='supported']").check()
            fn_card.locator("input[type='checkbox'][value='thematic']").check()
            fn_card.locator("input[type='checkbox'][value='symbolic']").check()
            fn_card.locator("input[type='checkbox'][value='E1']").check()
            fn_card.locator("input[type='checkbox'][value='E2']").check()
            fn_card.locator("textarea").fill("The speaker asks the nightingale to teach poetic art.")
            fn_card.locator("input[type='text']").nth(1).fill("apostrophe")
            fn_card.locator("input[name='fn_alt_0'][value='none_identified']").check()
            fn_card = page.locator(".card").first
            fn_card.locator("input[type='checkbox'][value='none_identified']").check()

            page.locator("input[name='centrality'][value='organizing']").check()
            page.locator("#step-container > fieldset").nth(1).locator("input[value='E1']").check()
            page.locator("#step-container > .field-group textarea").fill("The nightingale governs the poem's entire address and artistic turn.")
            page.click("#btn-next")

            # Step 6: Frames F1-F4
            step6_text = page.locator("#step-container").inner_text()
            assert "Not applicable (vs. Not supported):" in step6_text
            page.locator("input[name='frame_F1'][value='supported']").check()
            f1_card = page.locator(".card").nth(0)
            f1_card.locator("input[value='E2']").check()
            f1_card.locator("textarea").fill("The speaker asks the bird to teach its art directly.")
            page.locator("input[name='frame_F2'][value='not_supported']").check()
            page.locator("input[name='frame_F3'][value='not_supported']").check()
            page.locator("input[name='frame_F4'][value='not_supported']").check()
            page.click("#btn-next")

            # Step 7: Voice & Extent (directly test the multi-select toggle bug that caused voice: []!)
            page.locator("input[type='checkbox'][value='audible_represented']").check()
            page.locator("input[type='checkbox'][value='explicit_silence']").check()
            page.locator("input[type='checkbox'][value='explicit_silence']").uncheck()
            expect(page.locator("input[type='checkbox'][value='audible_represented']")).to_be_checked()
            page.locator("input[name='extent'][value='pervasive']").check()

            # Save Draft, reload browser completely, verify full persistence!
            page.click("#btn-save")
            expect(page.locator("#save-banner")).to_contain_text("Draft saved")
            page.reload(wait_until="networkidle")
            expect(page.locator("#ev-count")).to_have_text("2")

            # Jump to Step 7 and verify voice checkbox survived reload
            page.locator("#step-nav button").nth(6).click()
            expect(page.locator("input[type='checkbox'][value='audible_represented']")).to_be_checked()
            expect(page.locator("input[type='checkbox'][value='explicit_silence']")).not_to_be_checked()
            page.click("#btn-next")

            # Step 8: Language Candidates (optional — leave empty, advance to Step 9)
            page.click("#btn-next")

            # Step 9: Final Review — Next Step MUST be hidden, Lock button MUST be visible!
            expect(page.locator("#btn-next")).to_be_hidden()
            expect(page.locator("#btn-lock")).to_be_visible()
            summary_text = page.locator("#step-container").inner_text()
            assert "Audible in the scene" in summary_text
            assert "_" not in summary_text, f"Visible summary contained underscore: {summary_text}"

            # Lock PW-001!
            page.click("#btn-lock")
            expect(page.locator("#lock-dialog")).to_be_visible()
            page.locator("#lock-dialog button[value='confirm']").click()
            expect(page.locator("#case-alias-display")).to_have_text("PW-002")
            expect(page.locator("#error-summary")).to_be_hidden()

            # --- Case 2: Absent flow (auto-skips motif steps 3, 5, 6, 7, 8 via Next Step!) ---
            _select_poem_substring(page, "The iron crane hoisted the stone above the quiet roof.")
            page.click("#btn-add-evidence")
            page.locator("input[name='coverage'][value='complete']").check()
            page.locator("input[name='familiarity'][value='unfamiliar']").check()
            page.click("#btn-next")

            page.locator("input[name='presence'][value='absent']").check()
            page.click("#btn-next")
            # Should jump straight to Step 4 (Themes)!
            expect(page.locator("#step-nav button[aria-current='step']")).to_contain_text("4. Themes")
            page.locator("input[name='theme_state'][value='supported']").check()
            page.get_by_role("button", name="+ Add Theme").click()
            th2 = page.locator(".card").first
            th2.locator("input[type='text']").fill("heavy construction labor")
            th2.locator("input[value='E1']").check()
            expect(th2.locator("input[name='th_rel_0'][value='not_applicable']")).to_be_checked()

            page.click("#btn-next")
            # Should jump straight to Step 9 (Final Review)!
            expect(page.locator("#step-nav button[aria-current='step']")).to_contain_text("9. Final Review")
            expect(page.locator("#btn-next")).to_be_hidden()
            expect(page.locator("#btn-lock")).to_be_visible()

            page.click("#btn-lock")
            page.locator("#lock-dialog button[value='confirm']").click()
            expect(page.locator("#poem-body")).to_contain_text("All active rounds are locked")
            expect(page.locator("#btn-export")).to_be_visible()

            browser.close()
    finally:
        srv.shutdown()
        srv.server_close()

    unexpected_console = [e for e in console_errors if "422 (Unprocessable Entity)" not in e]
    assert unexpected_console == [], f"Unexpected browser console errors: {unexpected_console}"
    assert page_errors == [], f"Uncaught page errors: {page_errors}"


def test_playwright_partial_coverage_validation_errors_and_no_underscores(tmp_path: Path) -> None:
    """Verify partial-coverage flow, friendly error reporting on incomplete lock, and zero underscores across all 9 steps."""
    body = "...the small grey wing stirred in the thorn—[text cut off]"
    cases = [
        {
            "packet_version": "v1",
            "round_id": "pw_part",
            "case_alias": "PART-001",
            "order": 1,
            "input_condition": "body_only",
            "poem_body": body,
            "body_sha256": sha256_bytes(body),
            "line_count": 1,
            "char_count": len(body),
        }
    ]
    db_path = tmp_path / "pw_partial.sqlite"
    init_db_from_cases(db_path, cases, mode="practice", source_desc="playwright_partial")

    srv = WorkbenchServer(("127.0.0.1", 0), WorkbenchHandler)
    srv.db_path = db_path
    base_url = f"http://127.0.0.1:{srv.server_port}"
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()

    console_errors: list[str] = []
    page_errors: list[str] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1440, "height": 960})
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda exc: page_errors.append(str(exc)))

            page.goto(base_url, wait_until="networkidle")

            # Attempt to lock completely blank draft on Step 9 -> friendly Step-labelled validation errors
            page.locator("#step-nav button").nth(8).click()
            page.click("#btn-lock")
            page.locator("#lock-dialog button[value='confirm']").click()
            expect(page.locator("#error-summary")).to_be_visible()
            err_text = page.locator("#error-summary").inner_text()
            assert "Step 1 (Coverage)" in err_text
            assert "Step 7 (Voice & Extent)" in err_text

            # Fill valid Partial Coverage + Present (local) flow and inspect all 9 steps for zero underscores
            _select_poem_substring(page, "small grey wing stirred")
            page.click("#btn-add-evidence")

            # Step 1: Partial + 2 coverage reasons
            page.locator("#step-nav button").nth(0).click()
            page.locator("input[name='coverage'][value='partial']").check()
            page.locator("input[type='checkbox'][value='truncated_or_garbled']").check()
            page.locator("input[type='checkbox'][value='fragment_missing_context']").check()
            page.locator("input[name='familiarity'][value='unfamiliar']").check()
            assert "_" not in page.locator("#step-container").inner_text()

            # Step 2: Present
            page.click("#btn-next")
            page.locator("input[name='presence'][value='present']").check()
            assert "_" not in page.locator("#step-container").inner_text()

            # Step 3: Local occurrence
            page.click("#btn-next")
            page.locator("input[name='rep'][value='literal']").check()
            page.get_by_role("button", name="+ Add Avian Occurrence").click()
            occ = page.locator(".card").first
            occ.locator("input[value='E1']").check()
            occ.locator("input[type='text']").fill("unidentified bird")
            occ.locator("input[name='occ_orig_0'][value='implicit_body']").check()
            occ.locator("input[value='plumage_body']").check()
            occ.locator("input[name='occ_rep_0'][value='literal']").check()
            occ.locator("input[value='non_vocal']").check()
            occ.locator("input[name='occ_sal_0'][value='not_applicable']").check()
            assert "_" not in page.locator("#step-container").inner_text()

            # Step 4: Themes -> Uncertain under partial coverage
            page.click("#btn-next")
            page.locator("input[name='theme_state'][value='uncertain']").check()
            assert "_" not in page.locator("#step-container").inner_text()

            # Step 5: Centrality -> Uncertain under partial coverage
            page.click("#btn-next")
            page.locator("input[name='centrality'][value='uncertain']").check()
            assert "_" not in page.locator("#step-container").inner_text()

            # Step 6: All frames -> Uncertain under partial coverage (never Not supported!)
            page.click("#btn-next")
            for fid in ("F1", "F2", "F3", "F4"):
                page.locator(f"input[name='frame_{fid}'][value='uncertain']").check()
            assert "_" not in page.locator("#step-container").inner_text()

            # Step 7: Voice & Extent -> non_vocal, uncertain
            page.click("#btn-next")
            page.locator("input[value='non_vocal']").check()
            page.locator("input[name='extent'][value='uncertain']").check()
            assert "_" not in page.locator("#step-container").inner_text()

            # Step 8: Language Candidates (check label rendering with one added then removed)
            page.click("#btn-next")
            page.get_by_role("button", name="+ Add Language or Culture Candidate").click()
            assert "_" not in page.locator("#step-container").inner_text()
            page.locator(".card .btn-danger").click()

            # Step 9: Lock succeeds!
            page.click("#btn-next")
            expect(page.locator("#btn-next")).to_be_hidden()
            page.click("#btn-lock")
            page.locator("#lock-dialog button[value='confirm']").click()
            expect(page.locator("#poem-body")).to_contain_text("All active rounds are locked")
            browser.close()
    finally:
        srv.shutdown()
        srv.server_close()

    unexpected_console = [e for e in console_errors if "422 (Unprocessable Entity)" not in e]
    assert unexpected_console == [], f"Unexpected browser console errors: {unexpected_console}"
    assert page_errors == [], f"Uncaught page errors: {page_errors}"

