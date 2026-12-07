"""Small retrieval regressions: candidates and exact offsets, not gold labels."""
from __future__ import annotations

import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "pre_research_audit", ROOT / "hidden_motifs/scripts/pre_research_audit.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


def matches(family: str, tier: str, text: str):
    pattern = MODULE.LEX[family][tier]
    return list(re.finditer(r"(?<!\w)(?:" + pattern + r")(?!\w)", text, re.I))


def test_direct_bell_and_ambiguous_toll_spans():
    text = "The funeral bell tolled."
    assert [m.group().lower() for m in matches("bells", "direct", text)] == ["bell"]
    assert [m.group().lower() for m in matches("bells", "ambiguous", text)] == ["tolled"]


def test_toll_as_fee_is_candidate_for_review_not_auto_positive():
    text = "He paid the toll."
    found = matches("bells", "ambiguous", text)
    assert [m.group().lower() for m in found] == ["toll"]
    assert text[found[0].start():found[0].end()] == found[0].group()


def test_botanical_direct_terms_have_exact_spans():
    text = "A lily opened in the garden."
    found = matches("flowers", "direct", text)
    assert [m.group().lower() for m in found] == ["lily", "garden"]
    assert all(text[m.start():m.end()] == m.group() for m in found)


def test_rose_as_verb_is_ambiguous_candidate():
    text = "She rose and left."
    assert [m.group().lower() for m in matches("flowers", "ambiguous", text)] == ["rose"]


def test_spring_water_and_may_modal_are_ambiguous_candidates():
    spring = "They drink from a spring."
    may = "May I go?"
    assert [m.group().lower() for m in matches("seasonal", "ambiguous", spring)] == ["spring"]
    assert [m.group().lower() for m in matches("seasonal", "ambiguous", may)] == ["may"]


def test_case_and_plural_forms():
    assert [m.group() for m in matches("bells", "direct", "BELFRIES and chimes")] == ["BELFRIES", "chimes"]
    assert [m.group().lower() for m in matches("flowers", "direct", "Violets and blossoms")] == ["violets", "blossoms"]


if __name__ == "__main__":
    for test in [
        test_direct_bell_and_ambiguous_toll_spans,
        test_toll_as_fee_is_candidate_for_review_not_auto_positive,
        test_botanical_direct_terms_have_exact_spans,
        test_rose_as_verb_is_ambiguous_candidate,
        test_spring_water_and_may_modal_are_ambiguous_candidates,
        test_case_and_plural_forms,
    ]:
        test()
    print("6 lexical retrieval regressions passed")
