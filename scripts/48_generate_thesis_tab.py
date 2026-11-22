#!/usr/bin/env python3
"""
scripts/48_generate_thesis_tab.py
==================================
CLI wrapper for the Thesis Tab generator module.
"""

from src.thesis_tab import (
    compute_thesis_payload,
    get_thesis_tab_nav_button_html,
    get_thesis_tab_pane_html,
    get_thesis_tab_css,
    get_thesis_tab_js,
)

if __name__ == "__main__":
    print("Testing compute_thesis_payload() from src.thesis_tab...")
    payload = compute_thesis_payload()
    print("Decades collection count:", len(payload["decades_collection"]))
    print("Decades poem count:", len(payload["decades_poem"]))
    print("Quadrants count:", len(payload["quadrants"]))
    for qk, q in payload["quadrants"].items():
        print(f"  {qk}: {q['author']} — '{q['title']}' ({q['poem_year']}), Bard={q['bard_count']}, Craft={q['craft_count']}, Song={q['song_count']}")
    print("Thesis Tab module verified successfully!")
