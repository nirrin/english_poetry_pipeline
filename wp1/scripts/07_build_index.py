#!/usr/bin/env python3
"""WP1.7 + WP1.9a — Build analysis partitions, corpus_index.parquet, and stratification/concentration tables."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "wp1/config/wp1_config.yaml"


def assign_partition(row) -> tuple[str, bool, str]:
    if row["has_a_source"] and row["has_b_source"]:
        # Prefer A representative for canonical work; B copy excluded from independent transfer test
        if row["representative_corpus"] == "A":
            return "A", False, "cross_corpus_overlap_retained_in_A"
        return "overlap", False, "cross_corpus_overlap"
    if row["representative_corpus"] == "A":
        return "A", False, ""
    # Corpus B-only canonical work
    if bool(row["author_exposed_in_a"]):
        return "B1", True, ""
    return "B2", True, ""


def compute_concentration(df: pd.DataFrame, group_cols: list[str]) -> pd.DataFrame:
    if not len(df):
        return pd.DataFrame()
    counts = (
        df.groupby(group_cols + ["author_id", "canonical_author_name"], dropna=False)
        .size()
        .rename("n_poems")
        .reset_index()
    )
    counts["total_poems"] = counts.groupby(group_cols, dropna=False)["n_poems"].transform("sum")
    counts["share"] = counts["n_poems"] / counts["total_poems"]
    counts["share_sq"] = counts["share"] ** 2

    rows = []
    for keys, grp in counts.groupby(group_cols, dropna=False):
        if not isinstance(keys, tuple):
            keys = (keys,)
        grp_sorted = grp.sort_values(["n_poems", "canonical_author_name"], ascending=[False, True])
        top = grp_sorted.iloc[0]
        hhi = float(grp["share_sq"].sum())
        neff = (1.0 / hhi) if hhi > 0 else np.nan
        # Shannon exp(H)
        p = grp["share"].values
        exp_h = float(np.exp(-np.sum(p * np.log(p)))) if len(p) else np.nan

        def author_share(name: str) -> float:
            sub = grp[grp["canonical_author_name"] == name]
            return round(100.0 * float(sub["share"].sum()), 2) if len(sub) else 0.0

        rec = dict(zip(group_cols, keys))
        rec.update(
            {
                "n_poems": int(grp["n_poems"].sum()),
                "n_authors": int(grp["author_id"].nunique()),
                "top_author": str(top["canonical_author_name"]),
                "top_author_poems": int(top["n_poems"]),
                "largest_author_share": round(float(top["share"]), 4),
                "hhi": round(hhi, 6),
                "effective_authors": round(neff, 2),
                "shannon_exp_h": round(exp_h, 2),
                "dickinson_share_pct": author_share("Emily Dickinson"),
                "hemans_share_pct": author_share("Felicia Hemans"),
                "moore_share_pct": author_share("Thomas Moore"),
            }
        )
        rows.append(rec)
    return pd.DataFrame(rows)


def main() -> None:
    cfg = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    work_dir = ROOT / cfg["paths"]["work_dir"]
    out_dir = ROOT / cfg["paths"]["output_dir"]
    primary_sc = cfg["primary_scenario_id"]
    min_auth = int(cfg["sparse_cell_thresholds"]["min_authors"])
    min_poems = int(cfg["sparse_cell_thresholds"]["min_poems"])

    canon = pd.read_parquet(work_dir / "canonical_works_wp1.parquet")
    authors = pd.read_csv(out_dir / "author_metadata.csv")
    norton = pd.read_csv(out_dir / "norton_representation_register.csv")
    prov = pd.read_csv(out_dir / "date_provenance.csv")
    assign = pd.read_parquet(out_dir / "date_assignments.parquet")
    struct = pd.read_parquet(work_dir / "structural_metrics.parquet")
    topics = pd.read_parquet(work_dir / "topic_links.parquet")

    # 1. Build analysis_partition.csv
    part_base = canon[
        ["canonical_poem_id", "author_id", "representative_corpus", "has_a_source", "has_b_source"]
    ].merge(authors[["author_id", "author_exposed_in_a"]], on="author_id", how="left", validate="many_to_one")
    assert part_base["author_exposed_in_a"].notna().all()

    parts = [assign_partition(r) for _, r in part_base.iterrows()]
    part_base["prior_motif_development_exposure"] = part_base["has_a_source"].astype(bool)
    part_base["partition"] = [p[0] for p in parts]
    part_base["transfer_eligible"] = [p[1] for p in parts]
    part_base["exclusion_reason"] = [p[2] for p in parts]

    part_cols = [
        "canonical_poem_id", "author_id", "representative_corpus",
        "has_a_source", "has_b_source", "author_exposed_in_a",
        "prior_motif_development_exposure", "partition", "transfer_eligible", "exclusion_reason",
    ]
    part_df = part_base[part_cols].copy()
    part_df.to_csv(out_dir / "analysis_partition.csv", index=False)

    # 2. Assemble canonical corpus_index.parquet matching §12.1 contract (with C2 primary convenience fields)
    prim_assign = assign[assign["scenario_id"] == primary_sc][
        [
            "canonical_poem_id", "analysis_year", "analysis_period", "analysis_decade",
            "date_basis", "date_confidence", "scope_status", "period_eligible",
        ]
    ].rename(columns={"scope_status": "date_scope_status"})

    idx = (
        canon[
            [
                "canonical_poem_id", "representative_poem_id", "representative_corpus",
                "text_version_id", "author_id", "canonical_author_name", "poem_title", "poem_text",
                "source_book_id", "source_book_title", "text_sha256",
                "text_eligible", "eligibility_status", "n_source_records", "duplicate_group_id",
            ]
        ]
        .merge(
            authors[
                ["author_id", "gender_group", "gender_source", "geographic_association", "literary_tradition", "authorship_status"]
            ],
            on="author_id", how="left", validate="many_to_one",
        )
        .merge(
            norton[
                ["author_id", "norton_count", "norton_status", "canon_group_3", "canon_group_2", "canon_group_4"]
            ],
            on="author_id", how="left", validate="many_to_one",
        )
        .merge(
            part_df[["canonical_poem_id", "partition", "author_exposed_in_a", "transfer_eligible"]],
            on="canonical_poem_id", how="left", validate="one_to_one",
        )
        .merge(prim_assign, on="canonical_poem_id", how="left", validate="one_to_one")
        .merge(
            prov[
                [
                    "canonical_poem_id", "composition_year", "composition_year_min", "composition_year_max",
                    "first_publication_year_individual", "documented_appearance_year",
                    "source_edition_year", "death_capped_year", "posthumous_publication",
                ]
            ],
            on="canonical_poem_id", how="left", validate="one_to_one",
        )
        .merge(
            struct[
                [
                    "canonical_poem_id", "word_count", "line_count", "stanza_count",
                    "strophic_architecture", "mean_line_length_words", "mean_line_length_chars",
                    "exact_line_repetition_ratio", "stanza_refrain_flag", "anaphora_parallelism_ratio",
                    "length_band",
                ]
            ],
            on="canonical_poem_id", how="left", validate="one_to_one",
        )
        .merge(
            topics[["canonical_poem_id", "topic_coverage_status", "two_tier_primary_macro_id", "two_tier_primary_macro_title", "detm_modeled"]],
            on="canonical_poem_id", how="left", validate="one_to_one",
        )
    )
    idx["primary_scenario_id"] = primary_sc

    for int_col in [
        "norton_count", "analysis_year", "composition_year", "composition_year_min", "composition_year_max",
        "first_publication_year_individual", "documented_appearance_year", "source_edition_year", "death_capped_year",
    ]:
        idx[int_col] = pd.array(idx[int_col], dtype="Int64")

    assert len(idx) == len(canon)
    assert idx["canonical_poem_id"].is_unique
    idx.to_parquet(out_dir / "corpus_index.parquet", index=False)

    # 3. Build population slices: A, B1, B2, B_pooled, Combined
    meta_for_tables = idx[
        [
            "canonical_poem_id", "author_id", "canonical_author_name", "source_book_id",
            "n_source_records", "partition", "gender_group", "literary_tradition",
            "canon_group_3", "topic_coverage_status",
        ]
    ]
    a_all = assign.merge(meta_for_tables, on="canonical_poem_id", how="left", validate="many_to_one")

    pop_filters = {
        "A": lambda d: d[d["partition"] == "A"],
        "B1": lambda d: d[d["partition"] == "B1"],
        "B2": lambda d: d[d["partition"] == "B2"],
        "B_pooled": lambda d: d[d["partition"].isin(["B1", "B2"])],
        "Combined": lambda d: d[d["partition"].isin(["A", "B1", "B2"])],
    }

    # 3a) corpus_descriptives.csv
    desc_rows = []
    for sc in sorted(assign["scenario_id"].unique()):
        sc_df = a_all[a_all["scenario_id"] == sc]
        for pop_name, fn in pop_filters.items():
            sub = fn(sc_df)
            elig = sub[sub["period_eligible"]]
            desc_rows.append(
                {
                    "scenario_id": sc,
                    "population": pop_name,
                    "canonical_works_total": int(len(sub)),
                    "source_records_represented": int(sub["n_source_records"].sum()),
                    "contributing_authors_total": int(sub["author_id"].nunique()),
                    "source_volumes_total": int(sub["source_book_id"].nunique()),
                    "period_eligible_works": int(len(elig)),
                    "period_eligible_authors": int(elig["author_id"].nunique()),
                    "P1_1798_1839": int((elig["analysis_period"] == "P1").sum()),
                    "P2_1840_1869": int((elig["analysis_period"] == "P2").sum()),
                    "P3_1870_1899": int((elig["analysis_period"] == "P3").sum()),
                    "P4_1900_1929": int((elig["analysis_period"] == "P4").sum()),
                    "out_of_window": int((sub["scope_status"] == "out_of_window").sum()),
                    "undated_or_ambiguous": int(sub["scope_status"].isin(["undated_or_one_sided_bound", "ambiguous_boundary"]).sum()),
                    "valid_topic_assigned_works": int((sub["topic_coverage_status"] == "valid_assigned").sum()),
                }
            )
    desc_df = pd.DataFrame(desc_rows)
    desc_df.to_csv(out_dir / "corpus_descriptives.csv", index=False)

    # 3b) gender_canon_period_matrix.csv (primary C2 + C1 + P1_pub_working across all populations)
    matrix_rows = []
    for sc in ["C2_creation_extended", "C1_creation_working", "P1_pub_working"]:
        sc_df = a_all[(a_all["scenario_id"] == sc) & (a_all["period_eligible"])]
        for pop_name, fn in pop_filters.items():
            sub = fn(sc_df)
            if not len(sub):
                continue
            grp = (
                sub.groupby(["analysis_period", "gender_group", "canon_group_3"], dropna=False)
                .agg(
                    n_poems=("canonical_poem_id", "count"),
                    n_authors=("author_id", "nunique"),
                )
                .reset_index()
            )
            grp["scenario_id"] = sc
            grp["population"] = pop_name
            grp["sparse_cell_flag"] = (grp["n_authors"] < min_auth) | (grp["n_poems"] < min_poems)
            grp["sparse_reason"] = grp.apply(
                lambda r: (
                    "lt_5_authors_and_lt_20_poems"
                    if (r["n_authors"] < min_auth and r["n_poems"] < min_poems)
                    else ("lt_5_authors" if r["n_authors"] < min_auth else ("lt_20_poems" if r["n_poems"] < min_poems else ""))
                ),
                axis=1,
            )
            matrix_rows.append(grp)
    matrix_df = pd.concat(matrix_rows, ignore_index=True)[
        ["scenario_id", "population", "analysis_period", "gender_group", "canon_group_3", "n_poems", "n_authors", "sparse_cell_flag", "sparse_reason"]
    ]
    matrix_df.to_csv(out_dir / "gender_canon_period_matrix.csv", index=False)

    # 3c) author_concentration_by_period.csv
    conc_frames = []
    for sc in ["C2_creation_extended", "C1_creation_working", "P1_pub_working"]:
        sc_df = a_all[(a_all["scenario_id"] == sc) & (a_all["period_eligible"])]
        for pop_name, fn in pop_filters.items():
            sub = fn(sc_df).copy()
            if not len(sub):
                continue
            sub["scenario_id"] = sc
            sub["population"] = pop_name
            conc_frames.append(compute_concentration(sub, ["scenario_id", "population", "analysis_period"]))
    conc_df = pd.concat(conc_frames, ignore_index=True)
    conc_df.to_csv(out_dir / "author_concentration_by_period.csv", index=False)

    # 3d) WP6 close-reading sample feasibility summary (4 periods x 10-12 poems = 40-48, max 2/author)
    feas = {}
    c2_comb = matrix_df[(matrix_df["scenario_id"] == primary_sc) & (matrix_df["population"] == "Combined")]
    for p in ["P1", "P2", "P3", "P4"]:
        sub = c2_comb[(c2_comb["analysis_period"] == p) & (c2_comb["gender_group"].isin(["woman", "man"]))]
        cells = {}
        max_sample_at_2_per_author = 0
        for r in sub.itertuples(index=False):
            cap = min(int(r.n_poems), 2 * int(r.n_authors))
            cells[f"{r.gender_group}_{r.canon_group_3}"] = {
                "n_poems": int(r.n_poems),
                "n_authors": int(r.n_authors),
                "max_poems_cap2": cap,
                "sparse": bool(r.sparse_cell_flag),
            }
            max_sample_at_2_per_author += min(3, cap)  # 3 per 4 cells = 12/period
        feas[p] = {"cells": cells, "balanced_3_per_cell_attainable_poems": max_sample_at_2_per_author, "target_range": "10-12"}
    (work_dir / "wp6_sample_feasibility.json").write_text(json.dumps(feas, indent=2), encoding="utf-8")

    print("=== WP1.7 Partitions, Index & Concentration Tables Complete ===")
    print("Partitions:", part_df["partition"].value_counts().to_dict())
    print(f"corpus_index.parquet: {len(idx):,} rows x {len(idx.columns)} cols (primary={primary_sc})")
    print("\nCombined Author Concentration (C2 primary):")
    print(
        conc_df[(conc_df["scenario_id"] == primary_sc) & (conc_df["population"] == "Combined")][
            ["analysis_period", "n_poems", "n_authors", "top_author", "largest_author_share", "effective_authors", "shannon_exp_h"]
        ].to_string(index=False)
    )
    print("\nCombined Sparse Cells (C2 primary):")
    sp = c2_comb[c2_comb["sparse_cell_flag"]]
    print(sp[["analysis_period", "gender_group", "canon_group_3", "n_poems", "n_authors", "sparse_reason"]].to_string(index=False))


if __name__ == "__main__":
    main()
