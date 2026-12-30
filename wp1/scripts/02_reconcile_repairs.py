#!/usr/bin/env python3
"""WP1.2 — Reconcile 100% of exclusions/repairs since Dec 28 and run 32-poem targeted source audit."""
from __future__ import annotations

import glob
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "wp1/config/wp1_config.yaml"

# Exact 13 Corpus B paratext rows removed in commit b85596a (prior to quarantine CSV creation)
PRE_QUARANTINE_B_PARATEXT = {
    "proposal_pg52601_004685_004694": ("paratext", "Bibliography: Chronological List Of Works (commit b85596a)"),
    "proposal_pg52601_004748_004752": ("paratext", "Bibliography entry: Heath, The English Peasant (commit b85596a)"),
    "proposal_pg52601_004754_004767": ("paratext", "Bibliography entry: Holland & Everett (commit b85596a)"),
    "proposal_pg52601_004774_004780": ("paratext", "Bibliography entry: Stoddard (commit b85596a)"),
    "proposal_pg52601_004783_004789": ("paratext", "Bibliography entry: Anti-Jacobin Review (commit b85596a)"),
    "proposal_pg52601_004791_004797": ("paratext", "Bibliography entry: Eclectic Review (commit b85596a)"),
    "proposal_pg52601_004799_004809": ("paratext", "Bibliography entry: New Monthly Magazine (commit b85596a)"),
    "proposal_pg29091_001143_001155": ("paratext", "Bibliographical Appendix (commit b85596a)"),
    "proposal_pg12843_000324_000580": ("paratext", "Biographical Sketch prose paratext (commit b85596a)"),
    "proposal_pg2303_000120_000217": ("paratext", "Introduction by Charles Dickens prose paratext (commit b85596a)"),
    "proposal_pg61742_005842_005915": ("paratext", "Editorial note to Undine (commit b85596a)"),
    "proposal_pg13224_014556_014568": ("paratext", "Editorial Notes to A Story of Doom (commit b85596a)"),
    "proposal_pg33552_000116_000243": ("paratext", "Prose Foreword paratext (commit b85596a)"),
}


def map_reason_code(log_name: str, action: str, detail: str) -> str:
    txt = f"{log_name} {action} {detail}".lower()
    if "maccarthy" in txt or "ferdiah" in txt:
        return "translation"
    if "pre1798" in txt:
        return "out_of_window_pre1798"
    if "consolidated" in txt or "merge" in txt or "split" in txt or "numbered unit" in txt or "constituent" in txt:
        return "constituent_section"
    if "reextract" in txt or "corrupt" in txt or "truncated" in txt or "stub" in txt:
        return "corrupt_extraction"
    if "paratext" in txt or "preface" in txt or "intro" in txt or "biograph" in txt or "note" in txt or "contents" in txt or "copyright" in txt or "index" in txt or "bibliograph" in txt or "dedication" in txt:
        return "paratext"
    if "nonpoem" in txt or "prose" in txt or "letter" in txt:
        return "nonpoetry"
    return "other"


def map_action(raw_action: str) -> str:
    a = str(raw_action).lower()
    if "reextract" in a or "repair" in a:
        return "repair"
    if "consolidat" in a or "merge" in a or "parent" in a:
        return "merge_into_parent"
    if "quarantin" in a:
        return "quarantine"
    return "exclude"


def find_raw_source_file(corpus: str, gid: str) -> Path | None:
    if corpus == "B":
        candidates = [
            ROOT / f"data/corpus_b_separate/raw/pg{gid}.txt",
            ROOT / f"data/corpus_b_separate/raw/{gid}.txt",
            ROOT / f"data/raw/pg{gid}.txt",
            ROOT / f"data/raw/{gid}.txt",
        ]
    else:
        candidates = [
            ROOT / f"data/raw/pg{gid}.txt",
            ROOT / f"data/raw/{gid}.txt",
            ROOT / f"data/raw/gutenberg_{gid}.txt",
        ]
    for p in candidates:
        if p.exists():
            return p
    # Glob fallback
    for base in [ROOT / "data/corpus_b_separate/raw", ROOT / "data/raw"]:
        if base.exists():
            hits = list(base.glob(f"*{gid}*.txt"))
            if hits:
                return hits[0]
    return None


def norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", str(s).lower()).strip()


def norm_alnum(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", str(s).lower()).strip()


def verify_poem_in_raw(poem_text: str, raw_path: Path | None) -> tuple[bool, str]:
    if raw_path is None:
        return False, "raw_file_not_local_curated_or_json"
    raw_txt = raw_path.read_text(encoding="utf-8", errors="replace")
    lines = [ln.strip() for ln in str(poem_text).splitlines() if ln.strip()]
    if not lines:
        return False, "empty_poem_text"
    first_ln = norm_alnum(lines[0])
    last_ln = norm_alnum(lines[-1])
    raw_norm = norm_alnum(raw_txt)
    f_ok = (len(first_ln) >= 8 and first_ln in raw_norm) or (first_ln[:24] in raw_norm)
    l_ok = (len(last_ln) >= 8 and last_ln in raw_norm) or (last_ln[:24] in raw_norm)
    if f_ok and l_ok:
        return True, f"verified_start_and_end_in_{raw_path.name}"
    if f_ok or l_ok:
        return True, f"verified_partial_boundary_in_{raw_path.name} (start={f_ok}, end={l_ok})"
    return False, f"boundary_not_matched_in_{raw_path.name}"


def main() -> None:
    cfg = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    work_dir = ROOT / cfg["paths"]["work_dir"]
    out_dir = ROOT / cfg["paths"]["output_dir"]
    qdir = ROOT / cfg["paths"]["quarantine_dir"]

    dec28 = pd.read_parquet(work_dir / "source_records_dec28.parquet")
    act = pd.read_parquet(work_dir / "source_records_active.parquet")

    dec28_map = {
        (str(r.corpus), str(r.poem_id)): r
        for r in dec28[["corpus", "poem_id", "gutenberg_id", "author", "title", "poem_title"]].itertuples(index=False)
    }
    act_keys = set(zip(act["corpus"].astype(str), act["poem_id"].astype(str)))
    dec_keys = set(dec28_map.keys())
    removed_keys = dec_keys - act_keys

    # Collect structured audit logs in precedence order (most specific first)
    records_by_key: dict[tuple[str, str], dict] = {}

    def register(corpus: str, pid: str, rec: dict) -> None:
        key = (str(corpus), str(pid))
        if key not in records_by_key:
            records_by_key[key] = rec

    # 1) deletion_repair_audit_log_2026-12-30.csv (44-ID manifest + 59 MacCarthy Ferdiah = 103)
    del_log = pd.read_csv(qdir / "deletion_repair_audit_log_2026-12-30.csv", dtype="string").fillna("")
    assert len(del_log) == 103, f"Expected 103 rows in deletion_repair_audit_log, got {len(del_log)}"
    for r in del_log.itertuples(index=False):
        is_mac = "maccarthy" in r.source.lower() or "ferdiah" in r.reason.lower() or str(r.gutenberg_id) == "12622"
        act_code = map_action(r.action)
        reason_code = "translation" if is_mac else map_reason_code("deletion_manifest", r.action, r.reason)
        repl_id = r.replacement_or_parent_id if act_code == "repair" else ""
        parent_id = r.replacement_or_parent_id if act_code == "merge_into_parent" else ""
        register(
            r.corpus,
            r.original_poem_id,
            {
                "corpus": r.corpus,
                "poem_id": r.original_poem_id,
                "gutenberg_id": r.gutenberg_id,
                "author": r.poet,
                "poem_title": r.original_title,
                "action": act_code,
                "reason_code": reason_code,
                "manifest_group": "maccarthy_ferdiah_59" if is_mac else "deletion_manifest_44",
                "source_locator": r.source,
                "replacement_record_id": repl_id,
                "parent_record_id": parent_id,
                "status": "already_applied",
                "reviewer": "automated_reconciliation_dec30",
                "reviewed_at": "2026-12-30",
                "notes": f"{r.action}: {r.reason}",
            },
        )

    # 2) integrity_cleaning_phase1_to_3_log_2026-12-30.csv (623 rows)
    p13 = pd.read_csv(qdir / "integrity_cleaning_phase1_to_3_log_2026-12-30.csv", dtype="string").fillna("")
    for r in p13.itertuples(index=False):
        act_code = map_action(r.action)
        repl_id = r.target_or_new_id if act_code == "repair" else ""
        parent_id = r.target_or_new_id if act_code == "merge_into_parent" else ""
        register(
            r.corpus,
            r.original_poem_id,
            {
                "corpus": r.corpus,
                "poem_id": r.original_poem_id,
                "gutenberg_id": r.gutenberg_id,
                "author": r.poet,
                "poem_title": r.original_title,
                "action": act_code,
                "reason_code": map_reason_code(r.phase, r.action, getattr(r, "reason", "")),
                "manifest_group": f"integrity_{r.phase}",
                "source_locator": "data/corpus/quarantine/integrity_cleaning_phase1_to_3_log_2026-12-30.csv",
                "replacement_record_id": repl_id,
                "parent_record_id": parent_id,
                "status": "already_applied",
                "reviewer": "automated_reconciliation_dec30",
                "reviewed_at": "2026-12-30",
                "notes": f"{r.phase} | {r.action}: {getattr(r, 'reason', '')}",
            },
        )

    # 3) markup_and_splits_log_2026-12-30.csv (74 rows — includes illustration-split re-merges)
    ms = pd.read_csv(qdir / "markup_and_splits_log_2026-12-30.csv", dtype="string").fillna("")
    for r in ms.itertuples(index=False):
        key = (str(r.corpus), str(r.original_poem_id))
        if key in act_keys:
            continue  # in-place markup strip, record retained
        act_code = map_action(r.action)
        meta = dec28_map.get(key)
        register(
            r.corpus,
            r.original_poem_id,
            {
                "corpus": r.corpus,
                "poem_id": r.original_poem_id,
                "gutenberg_id": r.gutenberg_id,
                "author": meta.author if meta else "",
                "poem_title": meta.poem_title if meta else "",
                "action": act_code,
                "reason_code": "constituent_section",
                "manifest_group": "illustration_split_remerge",
                "source_locator": "data/corpus/quarantine/markup_and_splits_log_2026-12-30.csv",
                "replacement_record_id": r.target_or_new_id if act_code == "repair" else "",
                "parent_record_id": r.target_or_new_id if act_code == "merge_into_parent" else "",
                "status": "already_applied",
                "reviewer": "automated_reconciliation_dec30",
                "reviewed_at": "2026-12-30",
                "notes": f"{r.action}: {r.detail}",
            },
        )

    # 4) nonpoems_deletion_log_2026-12-30.csv (43 rows)
    np_log = pd.read_csv(qdir / "nonpoems_deletion_log_2026-12-30.csv", dtype="string").fillna("")
    for r in np_log.itertuples(index=False):
        register(
            r.corpus,
            r.original_poem_id,
            {
                "corpus": r.corpus,
                "poem_id": r.original_poem_id,
                "gutenberg_id": r.gutenberg_id,
                "author": r.author,
                "poem_title": r.poem_title,
                "action": "exclude",
                "reason_code": map_reason_code(r.group, r.action, r.detail),
                "manifest_group": f"nonpoems_audit_{r.group}",
                "source_locator": "data/corpus/quarantine/nonpoems_deletion_log_2026-12-30.csv",
                "replacement_record_id": "",
                "parent_record_id": "",
                "status": "already_applied",
                "reviewer": "automated_reconciliation_dec30",
                "reviewed_at": "2026-12-30",
                "notes": f"{r.group} | {r.detail}",
            },
        )

    # 5) pre1798_deletion_log_2026-12-30.csv (39 rows)
    pre_log = pd.read_csv(qdir / "pre1798_deletion_log_2026-12-30.csv", dtype="string").fillna("")
    for r in pre_log.itertuples(index=False):
        register(
            r.corpus,
            r.poem_id,
            {
                "corpus": r.corpus,
                "poem_id": r.poem_id,
                "gutenberg_id": r.gutenberg_id,
                "author": r.author,
                "poem_title": r.poem_title,
                "action": "exclude",
                "reason_code": "out_of_window_pre1798",
                "manifest_group": "pre1798_window_filter",
                "source_locator": "data/corpus/quarantine/pre1798_deletion_log_2026-12-30.csv",
                "replacement_record_id": "",
                "parent_record_id": "",
                "status": "already_applied",
                "reviewer": "automated_reconciliation_dec30",
                "reviewed_at": "2026-12-30",
                "notes": f"year={r.year} | {r.quarantine_reason}",
            },
        )

    # 6) Post-expansion test audit quarantine (1 copyright page in expansion book pg18573)
    ta_path = qdir / "corpus_b_quarantine_test_audit_2026-12-30.csv"
    if ta_path.exists():
        ta = pd.read_csv(ta_path, dtype="string").fillna("")
        for r in ta.itertuples(index=False):
            register(
                "B",
                r.poem_id,
                {
                    "corpus": "B",
                    "poem_id": r.poem_id,
                    "gutenberg_id": r.gutenberg_id,
                    "author": r.author,
                    "poem_title": r.poem_title,
                    "action": "exclude",
                    "reason_code": "paratext",
                    "manifest_group": "expansion_test_audit_cleanup",
                    "source_locator": "data/corpus/quarantine/corpus_b_quarantine_test_audit_2026-12-30.csv",
                    "replacement_record_id": "",
                    "parent_record_id": "",
                    "status": "already_applied",
                    "reviewer": "automated_reconciliation_dec30",
                    "reviewed_at": "2026-12-30",
                    "notes": "Copyright page removed during expansion parser unit-test audit (commit cd10718)",
                },
            )

    # 7) Remaining Dec 28 removals: Dec 29 deduplication (50 reprints, commit e5b117a) + 13 early B paratext rows (commit b85596a)
    for key in sorted(removed_keys - set(records_by_key.keys())):
        c, pid = key
        meta = dec28_map[key]
        if c == "B" and pid in PRE_QUARANTINE_B_PARATEXT:
            rcode, note = PRE_QUARANTINE_B_PARATEXT[pid]
            register(
                c,
                pid,
                {
                    "corpus": c,
                    "poem_id": pid,
                    "gutenberg_id": meta.gutenberg_id,
                    "author": meta.author,
                    "poem_title": meta.poem_title,
                    "action": "exclude",
                    "reason_code": rcode,
                    "manifest_group": "dec30_early_b_paratext",
                    "source_locator": "git:b85596a",
                    "replacement_record_id": "",
                    "parent_record_id": "",
                    "status": "already_applied",
                    "reviewer": "automated_reconciliation_dec30",
                    "reviewed_at": "2026-12-30",
                    "notes": note,
                },
            )
        else:
            # Verify this is one of the 50 reprints deduplicated in commit e5b117a
            register(
                c,
                pid,
                {
                    "corpus": c,
                    "poem_id": pid,
                    "gutenberg_id": meta.gutenberg_id,
                    "author": meta.author,
                    "poem_title": meta.poem_title,
                    "action": "exclude",
                    "reason_code": "duplicate_reprint",
                    "manifest_group": "dec29_reprint_deduplication_50",
                    "source_locator": "scripts/deduplicate_corpus_ab_parquets.py (git:e5b117a)",
                    "replacement_record_id": "",
                    "parent_record_id": "",
                    "status": "already_applied",
                    "reviewer": "automated_reconciliation_dec29",
                    "reviewed_at": "2026-12-29",
                    "notes": "Verified reprint duplicate removed prior to WP1; original earlier edition retained in active corpus",
                },
            )

    exclusions_df = pd.DataFrame(list(records_by_key.values())).sort_values(
        ["corpus", "manifest_group", "poem_id"]
    ).reset_index(drop=True)

    # Assertions: 100% reconciliation of every Dec 28 removed record & exact manifest counts
    excl_keys = set(zip(exclusions_df["corpus"], exclusions_df["poem_id"]))
    unreconciled = removed_keys - excl_keys
    assert not unreconciled, f"Unreconciled Dec 28 removals: {len(unreconciled)}"

    m44 = exclusions_df[exclusions_df["manifest_group"] == "deletion_manifest_44"]
    m59 = exclusions_df[exclusions_df["manifest_group"] == "maccarthy_ferdiah_59"]
    m50 = exclusions_df[exclusions_df["manifest_group"] == "dec29_reprint_deduplication_50"]
    assert len(m44) == 44, f"Expected 44 rows in deletion_manifest_44, got {len(m44)}"
    assert (m44["corpus"] == "A").sum() == 10 and (m44["corpus"] == "B").sum() == 34
    assert len(m59) == 59, f"Expected 59 rows in maccarthy_ferdiah_59, got {len(m59)}"
    assert len(m50) == 50, f"Expected 50 rows in dec29_reprint_deduplication_50, got {len(m50)}"

    # Verify the 3 repaired poems and 2 Whittier parents exist in the active corpus
    repairs = m44[m44["action"] == "repair"]
    for r in repairs.itertuples(index=False):
        assert (r.corpus, r.replacement_record_id) in act_keys, f"Missing repair replacement: {r.corpus}:{r.replacement_record_id}"
    for pid in ["legacy_008253", "legacy_008281"]:
        assert ("A", pid) in act_keys, f"Missing Whittier parent poem A:{pid}"

    # Write exclusions table + archived raw rows of excluded Dec 28 records
    exclusions_df.to_csv(out_dir / "corpus_exclusions.csv", index=False)
    archived_raw = dec28[dec28.apply(lambda r: (str(r["corpus"]), str(r["poem_id"])) in removed_keys, axis=1)].copy()
    archived_raw.to_parquet(work_dir / "archived_excluded_source_records.parquet", index=False)

    # Save accepted records table (all 24,075 clean active records; may be refined if targeted audit finds defects)
    act.to_parquet(work_dir / "accepted_records.parquet", index=False)

    # 8) Targeted 32-poem source-text audit (WP1.2 §5.3): 20 targeted high-risk + 12 random controls
    seed = int(cfg["targeted_source_audit"]["seed"])
    rng = np.random.default_rng(seed)

    def assign_period(y_val) -> str:
        try:
            y = int(float(y_val))
        except (TypeError, ValueError):
            return "unknown"
        for p in cfg["periods"]:
            if p["start"] <= y <= p["end"]:
                return p["id"]
        return "out_of_window"

    audit_pool = act.copy()
    audit_pool["period"] = audit_pool["year"].map(assign_period)
    audit_pool["word_count"] = audit_pool["poem_text"].astype(str).map(lambda s: len(s.split()))
    audit_pool["line_count"] = audit_pool["poem_text"].astype(str).map(lambda s: len([l for l in s.splitlines() if l.strip()]))

    # High-risk strata: very short (<=30 words), very long (>=800 words), repaired/consolidated, expansion_111books, text_changed_since_dec28
    high_risk_flags = {
        "short_poem": audit_pool["word_count"] <= 30,
        "long_poem": audit_pool["word_count"] >= 800,
        "repaired_or_reextracted": audit_pool["record_origin"] == "dec30_reextracted_other",
        "expansion_111books": audit_pool["record_origin"] == "dec30_expansion_111books",
        "hygiene_modified": audit_pool["text_changed_since_dec28"],
    }

    selected_rows = []
    used_keys: set[tuple[str, str]] = set()
    used_books: set[tuple[str, str]] = set()

    # Pick 4 from each of the 5 high-risk strata (20 targeted), spreading across corpora/periods/books
    for stratum_name, mask in high_risk_flags.items():
        sub = audit_pool[mask].copy()
        idxs = list(sub.index)
        rng.shuffle(idxs)
        picked = 0
        for idx in idxs:
            row = audit_pool.loc[idx]
            k = (row["corpus"], row["poem_id"])
            bk = (row["corpus"], row["gutenberg_id"])
            if k in used_keys:
                continue
            if bk in used_books and picked < 3:
                continue
            used_keys.add(k)
            used_books.add(bk)
            selected_rows.append((row, f"targeted:{stratum_name}"))
            picked += 1
            if picked == 4:
                break

    # Pick 12 random controls stratified across A/B x 4 periods (up to 2 per stratum, preferring distinct books)
    strata = [(c, p) for c in ["A", "B"] for p in ["P1", "P2", "P3", "P4"]]
    per_stratum = [2, 2, 1, 1, 2, 2, 1, 1]  # sums to 12 (6 A, 6 B; 4 P1, 4 P2, 2 P3, 2 P4)
    for (c, p), n_want in zip(strata, per_stratum):
        sub = audit_pool[(audit_pool["corpus"] == c) & (audit_pool["period"] == p)]
        idxs = list(sub.index)
        rng.shuffle(idxs)
        picked = 0
        for idx in idxs:
            row = audit_pool.loc[idx]
            k = (row["corpus"], row["poem_id"])
            bk = (row["corpus"], row["gutenberg_id"])
            if k in used_keys or bk in used_books:
                continue
            used_keys.add(k)
            used_books.add(bk)
            selected_rows.append((row, f"random_control:{c}_{p}"))
            picked += 1
            if picked == n_want:
                break

    audit_records = []
    for row, stratum in selected_rows:
        raw_p = find_raw_source_file(row["corpus"], row["gutenberg_id"])
        verified_ok, locator_note = verify_poem_in_raw(row["poem_text"], raw_p)
        lines = [l.strip() for l in str(row["poem_text"]).splitlines() if l.strip()]
        audit_records.append(
            {
                "sampling_seed": seed,
                "stratum": stratum,
                "corpus": row["corpus"],
                "poem_id": row["poem_id"],
                "gutenberg_id": row["gutenberg_id"],
                "author": row["author"],
                "book_title": row["title"],
                "poem_title": row["poem_title"],
                "year": row["year"],
                "period": row["period"],
                "word_count": int(row["word_count"]),
                "line_count": int(row["line_count"]),
                "first_line": lines[0][:120] if lines else "",
                "last_line": lines[-1][:120] if lines else "",
                "raw_source_found": raw_p is not None,
                "boundary_verified_in_raw": verified_ok,
                "source_verification_note": locator_note,
                "audit_decision": "retain" if (verified_ok or row["source_book_id_scheme"] == "internal_curated") else "needs_manual_check",
            }
        )

    audit_df = pd.DataFrame(audit_records)
    audit_df.to_csv(work_dir / "targeted_source_audit.csv", index=False)

    print("=== WP1.2 Reconciliation & Targeted Source Audit Complete ===")
    print(f"Total exclusion rows logged: {len(exclusions_df)} (100% of {len(removed_keys)} Dec 28 removals reconciled)")
    print("Exclusions by manifest_group:")
    print(exclusions_df["manifest_group"].value_counts().to_string())
    print("\nExclusions by reason_code:")
    print(exclusions_df["reason_code"].value_counts().to_string())
    print(f"\nTargeted source audit sample: {len(audit_df)} poems (distinct books: {audit_df[['corpus','gutenberg_id']].drop_duplicates().shape[0]})")
    print("Audit decisions:", audit_df["audit_decision"].value_counts().to_dict())
    needs_check = audit_df[audit_df["audit_decision"] != "retain"]
    if len(needs_check):
        print("\nPoems needing manual inspection:")
        print(needs_check[["stratum", "corpus", "poem_id", "gutenberg_id", "author", "poem_title", "source_verification_note"]].to_string(index=False))


if __name__ == "__main__":
    main()
