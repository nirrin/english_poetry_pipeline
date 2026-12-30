#!/usr/bin/env python3
"""WP1.1 — Inventory all authoritative inputs and freeze immutable lineage snapshot."""
from __future__ import annotations

import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import pyarrow
import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "wp1/config/wp1_config.yaml"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(s: str) -> str:
    return hashlib.sha256(str(s).encode("utf-8")).hexdigest()


def inspect_file(rel_path: str, role: str) -> dict:
    p = ROOT / rel_path
    if not p.exists():
        raise FileNotFoundError(f"Missing required input: {rel_path}")
    entry: dict = {
        "role": role,
        "path": rel_path,
        "sha256": sha256_file(p),
        "bytes": p.stat().st_size,
        "mtime_utc": datetime.fromtimestamp(p.stat().st_mtime, tz=timezone.utc).isoformat(),
    }
    if p.suffix == ".parquet":
        df = pd.read_parquet(p)
        entry["format"] = "parquet"
        entry["rows"] = int(len(df))
        entry["columns"] = list(df.columns)
    elif p.suffix == ".csv":
        df = pd.read_csv(p, dtype="string", keep_default_na=False)
        entry["format"] = "csv"
        entry["rows"] = int(len(df))
        entry["columns"] = list(df.columns)
    elif p.suffix == ".json":
        entry["format"] = "json"
        obj = json.loads(p.read_text(encoding="utf-8"))
        entry["top_level_type"] = type(obj).__name__
        if isinstance(obj, dict):
            entry["keys"] = list(obj.keys())
        elif isinstance(obj, list):
            entry["rows"] = len(obj)
    return entry


def main() -> None:
    cfg = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    work_dir = ROOT / cfg["paths"]["work_dir"]
    out_dir = ROOT / cfg["paths"]["output_dir"]
    work_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Inventory all authoritative inputs
    input_roles = [
        ("active_corpus_a", cfg["paths"]["active_corpus_a"]),
        ("active_corpus_b", cfg["paths"]["active_corpus_b"]),
        ("dec28_corpus_a", cfg["paths"]["dec28_corpus_a"]),
        ("dec28_corpus_b", cfg["paths"]["dec28_corpus_b"]),
        ("dec28_book_audit", cfg["paths"]["dec28_book_audit"]),
        ("dec28_pub_changes", cfg["paths"]["dec28_pub_changes"]),
        ("need_verification_revised", cfg["paths"]["need_verification_revised"]),
        ("dickinson_audit", cfg["paths"]["dickinson_audit"]),
        ("book_date_registry", cfg["paths"]["book_date_registry"]),
        ("year_column_audit", cfg["paths"]["year_column_audit"]),
        ("pub_year_resolution_log", cfg["paths"]["pub_year_resolution_log"]),
        ("source_editions", cfg["paths"]["source_editions"]),
        ("json_import_manifest", cfg["paths"]["json_import_manifest"]),
        ("canonical_works_legacy", cfg["paths"]["canonical_works_legacy"]),
        ("corpus_b_manifest", cfg["paths"]["corpus_b_manifest"]),
        ("corpus_b_expansion_manifest", cfg["paths"]["corpus_b_expansion_manifest"]),
        ("norton_counts", cfg["paths"]["norton_counts"]),
        ("topics_two_tier", cfg["paths"]["topics_two_tier"]),
        ("topics_upgraded", cfg["paths"]["topics_upgraded"]),
        ("detm_chunks", cfg["paths"]["detm_chunks"]),
        ("detm_run_metrics", cfg["paths"]["detm_run_metrics"]),
    ]

    manifest_entries = [inspect_file(rel, role) for role, rel in input_roles]

    # Add all quarantine logs
    qdir = ROOT / cfg["paths"]["quarantine_dir"]
    for qp in sorted(qdir.glob("*.csv")):
        rel = str(qp.relative_to(ROOT))
        manifest_entries.append(inspect_file(rel, f"quarantine:{qp.name}"))

    # 2. Load active corpora & Dec 28 baseline corpora strictly preserving text & string IDs
    active_a = pd.read_parquet(ROOT / cfg["paths"]["active_corpus_a"])
    active_b = pd.read_parquet(ROOT / cfg["paths"]["active_corpus_b"])
    dec28_a = pd.read_csv(ROOT / cfg["paths"]["dec28_corpus_a"], dtype="string", keep_default_na=False)
    dec28_b = pd.read_csv(ROOT / cfg["paths"]["dec28_corpus_b"], dtype="string", keep_default_na=False)

    for label, df in [("active_a", active_a), ("active_b", active_b), ("dec28_a", dec28_a), ("dec28_b", dec28_b)]:
        assert df["poem_id"].astype(str).str.strip().ne("").all(), f"Empty poem_id in {label}"
        assert not df["poem_id"].astype(str).duplicated().any(), f"Duplicate poem_id in {label}"
        assert df["poem_text"].astype(str).str.strip().ne("").all(), f"Empty poem_text in {label}"

    # Verify cross-corpus poem_id separation
    assert not (set(active_a["poem_id"]) & set(active_b["poem_id"])), "poem_id overlap between active A and B"

    # Build immutable active source_records table (24,075 rows) with full text & hashes
    active_frames = []
    for corpus, df in [("A", active_a), ("B", active_b)]:
        d = df.copy()
        d["corpus"] = corpus
        d["poem_id"] = d["poem_id"].astype(str)
        d["gutenberg_id"] = d["gutenberg_id"].astype(str)
        d["source_book_id_scheme"] = d["gutenberg_id"].map(
            lambda x: "internal_curated" if (x.isdigit() and int(x) >= 900000) else "project_gutenberg"
        )
        d["text_sha256"] = d["poem_text"].astype(str).map(sha256_text)
        active_frames.append(d)
    active_all = pd.concat(active_frames, ignore_index=True)
    assert not active_all.duplicated(["corpus", "poem_id"]).any()

    # Build Dec 28 baseline table (22,106 rows) with text hashes
    dec28_frames = []
    for corpus, df in [("A", dec28_a), ("B", dec28_b)]:
        d = df.copy()
        d["corpus"] = corpus
        d["text_sha256"] = d["poem_text"].astype(str).map(sha256_text)
        dec28_frames.append(d)
    dec28_all = pd.concat(dec28_frames, ignore_index=True)
    assert not dec28_all.duplicated(["corpus", "poem_id"]).any()

    # Compute lineage comparison between Dec 28 baseline and Active 30 Dec corpus
    active_keys = set(zip(active_all["corpus"], active_all["poem_id"]))
    dec28_keys = set(zip(dec28_all["corpus"], dec28_all["poem_id"]))

    retained_from_dec28 = active_keys & dec28_keys
    removed_since_dec28 = dec28_keys - active_keys
    added_since_dec28 = active_keys - dec28_keys

    # Compare text hashes for retained IDs (markup/paratext hygiene changes)
    dec28_hash_map = dict(zip(zip(dec28_all["corpus"], dec28_all["poem_id"]), dec28_all["text_sha256"]))
    active_all["in_dec28_baseline"] = [k in dec28_keys for k in zip(active_all["corpus"], active_all["poem_id"])]
    active_all["dec28_text_sha256"] = [dec28_hash_map.get(k, None) for k in zip(active_all["corpus"], active_all["poem_id"])]
    active_all["text_changed_since_dec28"] = (
        active_all["in_dec28_baseline"] & (active_all["text_sha256"] != active_all["dec28_text_sha256"])
    )

    # Identify source cohort for newly added records (repaired vs 111-book expansion vs illustration re-merge)
    exp_df = pd.read_csv(ROOT / cfg["paths"]["corpus_b_expansion_manifest"], dtype="string")
    exp_gids = set(exp_df["pg_id"].astype(str))
    active_all["record_origin"] = "dec28_retained"
    new_mask = ~active_all["in_dec28_baseline"]
    active_all.loc[new_mask & active_all["gutenberg_id"].isin(exp_gids), "record_origin"] = "dec30_expansion_111books"
    active_all.loc[
        new_mask & active_all["poem_id"].str.contains("repaired|merged", case=False, na=False),
        "record_origin",
    ] = "dec30_repaired_or_merged"
    active_all.loc[
        new_mask & (active_all["record_origin"] == "dec28_retained"),
        "record_origin",
    ] = "dec30_reextracted_other"

    # Build book register reconciling all 411 active books (166 A + 245 B)
    src_ed = pd.read_csv(ROOT / cfg["paths"]["source_editions"], dtype="string")
    b_man = pd.read_csv(ROOT / cfg["paths"]["corpus_b_manifest"], dtype="string")
    b_url_map = dict(zip(b_man["pg_id"].astype(str), b_man["gutenberg_url"].astype(str)))
    a_type_map = dict(zip(src_ed["gutenberg_id"].astype(str), src_ed["source_type"].astype(str)))

    book_rows = []
    for (corpus, gid), grp in active_all.groupby(["corpus", "gutenberg_id"], sort=True):
        scheme = grp["source_book_id_scheme"].iloc[0]
        url = (
            b_url_map.get(gid, f"https://www.gutenberg.org/ebooks/{gid}")
            if scheme == "project_gutenberg"
            else f"internal_curated:{gid}"
        )
        book_rows.append(
            {
                "corpus": corpus,
                "source_book_id": gid,
                "id_scheme": scheme,
                "source_type": a_type_map.get(gid, "project_gutenberg") if corpus == "A" else ("expansion_111" if gid in exp_gids else "corpus_b_core"),
                "book_title": grp["title"].iloc[0],
                "authors": "; ".join(sorted(grp["author"].astype(str).unique())),
                "poem_count": int(len(grp)),
                "source_locator": url,
            }
        )
    book_register = pd.DataFrame(book_rows)

    # Save immutable snapshots in wp1/work/
    active_all.to_parquet(work_dir / "source_records_active.parquet", index=False)
    dec28_all.to_parquet(work_dir / "source_records_dec28.parquet", index=False)
    book_register.to_csv(work_dir / "book_register.csv", index=False)

    summary = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "release_id": cfg["release_id"],
        "environment": {
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "pandas": pd.__version__,
            "pyarrow": pyarrow.__version__,
        },
        "counts": {
            "dec28_baseline": {
                "A": int(len(dec28_a)),
                "B": int(len(dec28_b)),
                "total": int(len(dec28_all)),
                "books_A": int(dec28_a["gutenberg_id"].nunique()),
                "books_B": int(dec28_b["gutenberg_id"].nunique()),
            },
            "active_30dec": {
                "A": int(len(active_a)),
                "B": int(len(active_b)),
                "total": int(len(active_all)),
                "books_A": int(active_a["gutenberg_id"].nunique()),
                "books_B": int(active_b["gutenberg_id"].nunique()),
                "authors_A": int(active_a["author"].nunique()),
                "authors_B": int(active_b["author"].nunique()),
                "authors_combined_raw": int(active_all["author"].nunique()),
                "internal_curated_book_ids_A": int((book_register["id_scheme"] == "internal_curated").sum()),
            },
            "lineage_delta": {
                "retained_from_dec28": len(retained_from_dec28),
                "removed_since_dec28_A": sum(1 for c, _ in removed_since_dec28 if c == "A"),
                "removed_since_dec28_B": sum(1 for c, _ in removed_since_dec28 if c == "B"),
                "added_since_dec28_A": sum(1 for c, _ in added_since_dec28 if c == "A"),
                "added_since_dec28_B": sum(1 for c, _ in added_since_dec28 if c == "B"),
                "retained_with_text_hygiene_change_A": int(active_all.loc[active_all["corpus"] == "A", "text_changed_since_dec28"].sum()),
                "retained_with_text_hygiene_change_B": int(active_all.loc[active_all["corpus"] == "B", "text_changed_since_dec28"].sum()),
                "record_origin_counts": active_all["record_origin"].value_counts().to_dict(),
            },
        },
        "inputs": manifest_entries,
    }
    (work_dir / "input_manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("=== WP1.1 Inventory Complete ===")
    print(json.dumps(summary["counts"], indent=2))
    print(f"Manifest entries hashed: {len(manifest_entries)}")
    print(f"Book register written: {len(book_register)} books")


if __name__ == "__main__":
    main()
