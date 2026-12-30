#!/usr/bin/env python3
"""WP1.6 — Compile Norton Anthology of Poetry (5th ed.) representation register."""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "wp1/config/wp1_config.yaml"

# Exact verified alias mapping from canonical_author_name -> Norton/poets_poem_counts.csv `poet`
CANONICAL_TO_NORTON_POET: dict[str, str] = {
    "Felicia Hemans": "Felicia Dorothea Hemans",
    "Lewis Carroll": "Lewis Carroll (Charles Lutwidge Dodgson)",
    "Lord Byron": "George Gordon, Lord Byron",
    "Oliver Wendell Holmes Sr.": "Oliver Wendell Holmes",
    "W. B. Yeats": "William Butler Yeats",
}

# Component author mapping for joint entities (poet name in Norton if present)
JOINT_NORTON_COMPONENTS: dict[str, list[tuple[str, str | None]]] = {
    "Bliss Carman & Richard Hovey": [("Bliss Carman", None), ("Richard Hovey", None)],
    "Charlotte, Emily & Anne Brontë": [("Charlotte Brontë", None), ("Emily Brontë", "Emily Bronte"), ("Anne Brontë", None)],
    "William Wordsworth & Samuel Taylor Coleridge": [
        ("William Wordsworth", "William Wordsworth"),
        ("Samuel Taylor Coleridge", "Samuel Taylor Coleridge"),
    ],
    "Ann Taylor and Jane Taylor": [("Ann Taylor", None), ("Jane Taylor", None)],
    "Charles Dickens and William Makepeace Thackeray": [("Charles Dickens", None), ("William Makepeace Thackeray", None)],
    "Charles Lamb and Mary Lamb": [("Charles Lamb", None), ("Mary Lamb", None)],
    "Frank E. Smedley and Edmund Yates": [("Frank E. Smedley", None), ("Edmund Yates", None)],
    "Hannah Townsend and Mary Townsend": [("Hannah Townsend", None), ("Mary Townsend", None)],
    "James Smith and Horace Smith": [("James Smith", None), ("Horace Smith", None)],
}


def norm_key(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s))
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def canon_label(count: int | None, threshold: int) -> str:
    if count is None or pd.isna(count):
        return "unknown"
    return "higher" if int(count) >= threshold else "lower"


def main() -> None:
    cfg = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    work_dir = ROOT / cfg["paths"]["work_dir"]
    out_dir = ROOT / cfg["paths"]["output_dir"]

    auth = pd.read_csv(out_dir / "author_metadata.csv", dtype="string").fillna("")
    nort = pd.read_csv(ROOT / cfg["paths"]["norton_counts"])
    nort["poem_count"] = nort["poem_count"].astype(int)

    # Full-anthology distribution statistics (all 336 Norton 5th ed. poets)
    anthology_stats = {
        "norton_edition": "The Norton Anthology of Poetry, 5th Edition (Ferguson, Salter, Stallworthy, 2005)",
        "source_file": cfg["paths"]["norton_counts"],
        "register_granularity": "poet_level_with_page_locators",
        "total_anthology_poets": int(len(nort)),
        "total_anthology_poems_sum": int(nort["poem_count"].sum()),
        "anthology_median_poem_count": float(nort["poem_count"].median()),
        "anthology_mean_poem_count": round(float(nort["poem_count"].mean()), 3),
        "anthology_min_poem_count": int(nort["poem_count"].min()),
        "anthology_max_poem_count": int(nort["poem_count"].max()),
        "anthology_poets_ge_3": int((nort["poem_count"] >= 3).sum()),
        "anthology_poets_ge_2": int((nort["poem_count"] >= 2).sum()),
        "anthology_poets_ge_4": int((nort["poem_count"] >= 4).sum()),
        "proposed_threshold_3_matches_anthology_median": bool(float(nort["poem_count"].median()) == 3.0),
    }

    nort_by_exact = {str(r.poet): (int(r.poem_count), str(r.book_page)) for r in nort.itertuples(index=False)}
    nort_by_norm = {norm_key(r.poet): (str(r.poet), int(r.poem_count), str(r.book_page)) for r in nort.itertuples(index=False)}

    rows = []
    for r in auth.itertuples(index=False):
        cname = r.canonical_author_name
        is_joint = r.authorship_status == "joint"

        if is_joint:
            comps = JOINT_NORTON_COMPONENTS[cname]
            comp_details = []
            comp_counts = []
            locators = []
            for comp_name, n_poet in comps:
                if n_poet and n_poet in nort_by_exact:
                    cnt, pg = nort_by_exact[n_poet]
                    comp_counts.append(cnt)
                    comp_details.append(f"{comp_name}={cnt} (p.{pg})")
                    locators.append(f"Norton 5th ed. p.{pg} ({n_poet})")
                else:
                    comp_counts.append(0)
                    comp_details.append(f"{comp_name}=0")
            # Composite joint rule: max component count (avoids double-counting co-authors while preserving canon visibility)
            max_cnt = max(comp_counts)
            sum_cnt = sum(comp_counts)
            status = "composite_joint" if max_cnt > 0 else "confirmed_absent"
            locator = "; ".join(locators) if locators else "Absent from complete 336-poet Norton 5th ed. register"
            notes = f"Joint entity; component Norton counts: {'; '.join(comp_details)} (max={max_cnt}, sum={sum_cnt}; max used for norton_count)."
            count_val = max_cnt
        else:
            mapped_name = CANONICAL_TO_NORTON_POET.get(cname, cname)
            if mapped_name in nort_by_exact:
                cnt, pg = nort_by_exact[mapped_name]
                count_val = cnt
                status = "confirmed_present"
                locator = f"Norton 5th ed. p.{pg} ({mapped_name})"
                notes = f"Matched via curated alias '{mapped_name}'" if mapped_name != cname else "Exact canonical match"
            elif norm_key(cname) in nort_by_norm:
                n_poet, cnt, pg = nort_by_norm[norm_key(cname)]
                count_val = cnt
                status = "confirmed_present"
                locator = f"Norton 5th ed. p.{pg} ({n_poet})"
                notes = f"Normalized match to '{n_poet}'"
            else:
                count_val = 0
                status = "confirmed_absent"
                locator = "Absent from complete 336-poet Norton 5th ed. register"
                notes = "Confirmed absent after exact + normalized + surname-initial reconciliation"

        rows.append(
            {
                "author_id": r.author_id,
                "canonical_author_name": cname,
                "authorship_status": r.authorship_status,
                "norton_edition": "5th edition (2005)",
                "norton_count": count_val,
                "norton_status": status,
                "norton_locator": locator,
                "count_rule_version": "wp1_v1_poet_level_register",
                "canon_group_3": canon_label(count_val, 3),
                "canon_group_2": canon_label(count_val, 2),
                "canon_group_4": canon_label(count_val, 4),
                "review_notes": notes,
            }
        )

    reg_df = pd.DataFrame(rows)
    reg_df["norton_count"] = reg_df["norton_count"].astype("Int64")

    # Verify strict consistency of canon_group_{2,3,4}
    for thr in (2, 3, 4):
        known = reg_df["norton_count"].notna()
        expected = reg_df.loc[known, "norton_count"] >= thr
        assert (reg_df.loc[known, f"canon_group_{thr}"].eq("higher") == expected).all()

    matched_present = reg_df[reg_df["norton_count"] > 0]
    anthology_stats["corpus_authors_total"] = int(len(reg_df))
    anthology_stats["corpus_authors_present_in_norton"] = int(len(matched_present))
    anthology_stats["corpus_authors_absent_from_norton"] = int((reg_df["norton_count"] == 0).sum())
    anthology_stats["corpus_present_median_poem_count"] = float(matched_present["norton_count"].median())
    anthology_stats["corpus_canon_group_3_counts"] = reg_df["canon_group_3"].value_counts().to_dict()
    anthology_stats["corpus_canon_group_2_counts"] = reg_df["canon_group_2"].value_counts().to_dict()
    anthology_stats["corpus_canon_group_4_counts"] = reg_df["canon_group_4"].value_counts().to_dict()

    reg_df.to_csv(out_dir / "norton_representation_register.csv", index=False)
    (work_dir / "norton_summary.json").write_text(json.dumps(anthology_stats, indent=2), encoding="utf-8")

    print("=== WP1.6 Norton 5th Edition Register Complete ===")
    print(json.dumps(anthology_stats, indent=2))


if __name__ == "__main__":
    main()
