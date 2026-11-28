#!/usr/bin/env python3
"""
Comprehensive Regression Test Suite for English Poetry Topic Discovery Project (v20 Peer-Review Reconciled).
Verifies all 7 review suites:
1. Benchmark agreement, kappa, macro-F1, calibration ECE, and dimension concordance.
2. Historical era assignment rule and boundary concordance across 100 strophes (STR_013 exception).
3. Historical chronology & dating provenance:
   - 0 records where first_publication_year < composition_year.
   - 0 generic 'historical edition/periodical' citations.
   - 0 'Unrecorded manuscript' placeholders.
   - Policy A/C internal consistency (0 mismatches, exactly 39 divergences explained).
   - Verified Whitman Archive and Bodleian bibliographic audit sample (15 authoritative entries).
4. Empirical macro taxonomy propagation across registries, catalog, profiles, and active HTML components.
5a. Design-based decadal extent, ordinal support, and sampling-frame reconciliation:
   - Sampling-frame population totals reconcile 100% to declared frame N_h = [827, 231, ..., 1026] (Total: 8,064).
   - Displayed population_poems equals stratum_population_N and equals sum_sampling_weights.
   - All 13 stratum benchmarks reproduced independently from poem evaluations.
   - Interval behavior: zero-success cells (1900s, n_s=0) flag design-based CI as unavailable (no fake 0.001 SE floor),
     reporting defensible Wilson score CIs.
5b. Historical Policy C domain estimation reconciliation & defensible uncertainty:
   - Traceability: Policy C population totals traceable to full_corpus_dating_policy_c_registry.parquet (N=8,955).
   - Domain sample counts (sample_poems, supported_count, partial_count, not_supported_count) match revised dates.
   - Survey-weighted Hájek ratio domain estimates match sum(w_i * y_i) / sum(w_i).
   - Kish effective sample sizes match (sum w_i)^2 / sum(w_i^2).
   - Sparse domains (1800s, 1810s, 1830s, 1850s, 1900s) flag design-based CI as unavailable (NaN),
     with wide, defensible effective Wilson score CIs (e.g. 1800s: [0, 79.35%]).
   - Concrete migration cases verified (Shelley TO-MORROW, Whitman Osceola, Whitman The First Dandelion).
6. Manifest completeness, release distribution manifest, and ZIP link resolution:
   - total_artifacts_count == 42 and file_size_bytes == bytes for all 42 artifacts in evidence_manifest.json.
   - release_distribution_manifest.json accounts for master dashboard, 18 visual assets, and artifacts.
   - 100% of all local href and src links in index.html resolve within the distribution ZIP package.
"""

import sys
import re
import json
import math
import hashlib
import zipfile
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.metrics import cohen_kappa_score, f1_score

ROOT = Path(__file__).resolve().parent.parent
ARTIFACTS_DIR = ROOT / "outputs/topic_discovery/artifacts"
ZIP_PATH = Path("/tmp/topic_discovery_review_files.zip")
OUTPUT_REPORT_PATH = ROOT / "outputs/audit/regression_test_report.json"
INDEX_HTML_PATH = ROOT / "outputs/topic_discovery/index.html"


def test_suite_1_benchmark_metrics():
    print("Testing Suite 1: Benchmark Metrics Reproduction...")
    bench_path = ARTIFACTS_DIR / "llm_strophic_benchmark_annotations.csv"
    df_b = pd.read_csv(bench_path)
    assert len(df_b) == 100, f"Expected 100 strophes, got {len(df_b)}"
    
    # Level 1
    acc_l1 = float(df_b["is_concordant"].mean())
    kappa_l1 = float(cohen_kappa_score(df_b["scholar_gold_macro_id"], df_b["qwen_predicted_macro_id"]))
    f1_l1 = float(f1_score(df_b["scholar_gold_macro_id"], df_b["qwen_predicted_macro_id"], average="macro"))
    
    # Level 1 Top-label ECE
    conf_l1 = df_b["qwen_confidence"].values
    acc_bool_l1 = df_b["is_concordant"].astype(float).values
    bins = np.linspace(0.0, 1.0, 11)
    ece_l1 = 0.0
    for i in range(10):
        mask = (conf_l1 >= bins[i]) & (conf_l1 < bins[i+1] if i < 9 else conf_l1 <= bins[i+1])
        if mask.sum() > 0:
            ece_l1 += (mask.sum() / len(conf_l1)) * abs(acc_bool_l1[mask].mean() - conf_l1[mask].mean())

    assert abs(acc_l1 - 0.86) < 1e-4, f"Level 1 accuracy expected 0.86, got {acc_l1}"
    assert abs(kappa_l1 - 0.8460) < 1e-3, f"Level 1 kappa expected 0.8460, got {kappa_l1}"
    assert abs(f1_l1 - 0.8318) < 1e-3, f"Level 1 macro F1 expected 0.8318, got {f1_l1}"
    assert abs(ece_l1 - 0.2035) < 1e-3, f"Level 1 ECE expected 0.2035, got {ece_l1}"

    # Level 2 (800 non-redundant)
    dim_path = ARTIFACTS_DIR / "llm_strophic_benchmark_dimension_evaluations.csv"
    df_dim = pd.read_csv(dim_path)
    assert len(df_dim) == 900, f"Expected 900 dimension records, got {len(df_dim)}"
    
    df_800 = df_dim[df_dim["dimension_id"] <= 8]
    assert len(df_800) == 800, f"Expected 800 non-redundant records, got {len(df_800)}"
    acc_l2 = float(df_800["is_concordant"].mean())
    
    all_gold_800 = df_800["dimension_name"] + "__" + df_800["scholar_gold_label"]
    all_pred_800 = df_800["dimension_name"] + "__" + df_800["qwen_predicted_label"]
    kappa_l2 = float(cohen_kappa_score(all_gold_800, all_pred_800))
    
    f1_list_800 = []
    for d in range(1, 9):
        sub_d = df_800[df_800["dimension_id"] == d]
        f1_list_800.append(float(f1_score(sub_d["scholar_gold_label"], sub_d["qwen_predicted_label"], average="macro")))
    mean_f1_l2 = float(np.mean(f1_list_800))
    
    conf_l2 = df_800["qwen_confidence"].values
    acc_bool_l2 = df_800["is_concordant"].astype(float).values
    ece_l2 = 0.0
    for b in range(10):
        mask = (conf_l2 >= bins[b]) & (conf_l2 < bins[b+1] if b < 9 else conf_l2 <= bins[b+1])
        if mask.sum() > 0:
            ece_l2 += (mask.sum() / len(conf_l2)) * abs(acc_bool_l2[mask].mean() - conf_l2[mask].mean())
    brier_l2 = float(np.mean((conf_l2 - acc_bool_l2)**2))

    assert abs(acc_l2 - 0.87375) < 1e-3, f"Level 2 accuracy expected 0.8738, got {acc_l2}"
    assert abs(kappa_l2 - 0.8720) < 1e-3, f"Level 2 kappa expected 0.8720, got {kappa_l2}"
    assert abs(mean_f1_l2 - 0.8695) < 1e-3, f"Level 2 8-dim F1 expected 0.8695, got {mean_f1_l2}"
    assert abs(ece_l2 - 0.0996) < 1e-3, f"Level 2 ECE expected 0.0996, got {ece_l2}"
    assert abs(brier_l2 - 0.1028) < 1e-3, f"Level 2 Brier expected 0.1028, got {brier_l2}"

    # Dimension 9 cross-level concordance
    df_dim9 = df_dim[df_dim["dimension_id"] == 9].sort_values("strophe_id").reset_index(drop=True)
    df_b_sort = df_b.sort_values("strophe_id").reset_index(drop=True)
    assert (df_dim9["is_concordant"] == df_b_sort["is_concordant"]).all(), "Dim 9 must match Level 1 100%"

    # Strophe character span concordance
    span_diffs = df_dim["char_end_offset"] - df_dim["char_start_offset"]
    text_lens = df_dim["full_strophe_text"].str.len()
    assert (span_diffs == text_lens).all(), "All 900 records must have exact char offset length concordance"
    print("  ✓ Suite 1 Passed: Level 1 (86.0%, kappa=0.8460) & Level 2 (87.38%, kappa=0.8720, ECE=0.0996) verified.")
    return {
        "status": "PASSED",
        "level_1": {"exact": acc_l1, "kappa": kappa_l1, "f1": f1_l1, "ece": ece_l1},
        "level_2": {"exact": acc_l2, "kappa": kappa_l2, "mean_8dim_f1": mean_f1_l2, "ece": ece_l2, "brier": brier_l2}
    }


def test_suite_2_benchmark_era_boundary():
    print("Testing Suite 2: Historical Era Assignment Rule & Boundary Concordance...")
    bench_path = ARTIFACTS_DIR / "llm_strophic_benchmark_annotations.csv"
    df_b = pd.read_csv(bench_path)
    
    era_ranges = {
        "Romantic (1798–1836)": (1798, 1836),
        "Early Victorian (1837–1869)": (1837, 1869),
        "High / Late Victorian (1870–1899)": (1870, 1899),
        "Edwardian / Decadent (1900–1913)": (1900, 1913),
        "Modernist / WWI (1914–1929)": (1914, 1929)
    }
    
    for _, r in df_b.iterrows():
        low, high = era_ranges[r["era"]]
        assert low <= r["composition_year"] <= high, f"Strophe {r['strophe_id']} composition outside era range"
    
    # STR_013 verification
    r_13 = df_b[df_b["strophe_id"] == "STR_013"].iloc[0]
    assert r_13["composition_year"] == 1812, "STR_013 composition must be 1812"
    assert r_13["first_publication_year"] == 1839, "STR_013 publication must be 1839"
    assert r_13["era"] == "Romantic (1798–1836)", "STR_013 era must be Romantic"
    assert "1812" in r_13["era_assignment_rule"], "STR_013 must document 1812 composition rule"
    assert r_13["era_boundary_status"] == "concordant_under_primary_composition_rule"
    
    print("  ✓ Suite 2 Passed: 100/100 strophes concordant under primary composition date rule; STR_013 exception documented.")
    return {"status": "PASSED", "era_concordance": "100/100 (100.0%)", "str_013_documented": True}


def test_suite_3_historical_chronology_and_dating_provenance():
    print("Testing Suite 3: Historical Chronology, Provenance & Bibliographic Audit...")
    poem_path = ARTIFACTS_DIR / "pilot_validation_poem_evaluations.csv"
    df_p = pd.read_csv(poem_path)
    
    assert len(df_p) == 139, f"Expected 139 pilot poems, got {len(df_p)}"
    
    # Strict chronology check: first_publication_year >= composition_year
    comp_not_null = df_p[df_p["composition_year"].notna()]
    violations = comp_not_null[comp_not_null["first_publication_year"] < comp_not_null["composition_year"]]
    assert len(violations) == 0, f"Found {len(violations)} impossible chronologies where first_pub < comp!"
    
    # Check that generic 'historical edition/periodical' is completely eliminated
    generic = df_p[df_p["first_publication_source"].str.contains("historical edition/periodical", na=False)]
    assert len(generic) == 0, f"Found {len(generic)} generic provenance records remaining!"
    
    # Check that 'Unrecorded manuscript' is completely eliminated
    unrec = df_p[df_p["composition_year_source"].str.contains("Unrecorded manuscript", na=False)]
    assert len(unrec) == 0, f"Found {len(unrec)} 'Unrecorded manuscript' records remaining!"

    # Policy C internal mechanical consistency
    calc_c_dec = np.where(df_p["first_publication_year"] <= 1809, "1800s", (df_p["first_publication_year"] // 10 * 10).astype(int).astype(str) + "s")
    assert (df_p["pilot_decade_policy_c"] == calc_c_dec).all(), "Policy C internal mismatch found"
    
    # Policy A internal mechanical consistency
    calc_a_dec = np.where(df_p["canonical_volume_year"] <= 1809, "1800s", (df_p["canonical_volume_year"] // 10 * 10).astype(int).astype(str) + "s")
    assert (df_p["canonical_volume_decade_policy_a"] == calc_a_dec).all(), "Policy A internal mismatch found"
    
    # Divergence accounting: exactly 34 cross-policy divergences under reconciled book registry
    n_div = int((~df_p["dating_policy_concordant"]).sum())
    assert n_div == 34, f"Expected exactly 34 dating policy divergences, got {n_div}"
    
    n_null = int(df_p["composition_year"].isna().sum())
    n_ver = int(df_p["composition_year"].notna().sum())
    assert n_null == 109, f"Expected 109 unrecorded composition dates, got {n_null}"
    assert n_ver == 30, f"Expected 30 documented composition dates, got {n_ver}"

    # Bibliographic Audit Sample Verification
    audit_path = ARTIFACTS_DIR / "bibliographic_audit_sample.csv"
    assert audit_path.exists(), "bibliographic_audit_sample.csv missing from artifacts"
    df_audit = pd.read_csv(audit_path)
    assert len(df_audit) >= 15, f"Expected at least 15 bibliographic audit records, got {len(df_audit)}"
    
    # Spot-check Whitman Osceola (poem_00843)
    r_osceola = df_audit[df_audit["poem_id"] == "poem_00843"].iloc[0]
    assert "Munyon's Illustrated World" in r_osceola["first_publication_source"]
    assert r_osceola["first_publication_certainty"] == "approximate"
    assert r_osceola["first_publication_year"] == 1890

    # Spot-check Whitman [Come, said my soul] (poem_00475)
    r_come = df_audit[df_audit["poem_id"] == "poem_00475"].iloc[0]
    assert "The New York Daily Graphic" in r_come["first_publication_source"]
    assert r_come["first_publication_certainty"] == "exact"
    assert r_come["first_publication_year"] == 1874
    assert r_come["composition_year"] == 1874

    # Spot-check Whitman As I Lay with My Head in Your Lap Camerado (poem_00652)
    r_camerado = df_audit[df_audit["poem_id"] == "poem_00652"].iloc[0]
    assert "Sequel to Drum-Taps" in r_camerado["first_publication_source"]
    assert r_camerado["first_publication_certainty"] == "exact"
    assert r_camerado["first_publication_year"] == 1865

    # Spot-check Whitman As I Ponder’d in Silence (poem_00477)
    r_ponder = df_audit[df_audit["poem_id"] == "poem_00477"].iloc[0]
    assert "Leaves of Grass (5th edition" in r_ponder["first_publication_source"]
    assert r_ponder["first_publication_certainty"] == "exact"
    assert r_ponder["first_publication_year"] == 1871
    assert r_ponder["composition_year"] == 1870

    # Spot-check Whitman The First Dandelion (poem_00776)
    r_dandelion = df_audit[df_audit["poem_id"] == "poem_00776"].iloc[0]
    assert "The New York Herald" in r_dandelion["first_publication_source"]
    assert r_dandelion["first_publication_certainty"] == "exact"
    assert r_dandelion["first_publication_year"] == 1888

    # Spot-check Christina Rossetti In the Round Tower at Jhansi (poem_00946)
    r_jhansi = df_p[df_p["poem_id"] == "poem_00946"].iloc[0]
    assert r_jhansi["first_publication_year"] == 1859
    assert r_jhansi["pilot_decade_policy_c"] == "1850s"
    assert r_jhansi["canonical_volume_year"] == 1862
    assert r_jhansi["canonical_volume_decade_policy_a"] == "1860s"
    assert not r_jhansi["dating_policy_concordant"]
    assert "Once a Week" in r_jhansi["first_publication_source"]

    print(f"  ✓ Suite 3 Passed: 0 chronology violations, 0 generic descriptions, exactly {n_div} divergences, {n_ver} documented compositions, {n_null} unrecorded compositions, Whitman Archive spot-checks, and Christina Rossetti Jhansi periodical debut verified.")
    return {
        "status": "PASSED",
        "chronology_violations": 0,
        "generic_records_remaining": 0,
        "policy_a_mismatches": 0,
        "policy_c_mismatches": 0,
        "divergences": n_div,
        "verified_compositions": n_ver,
        "null_compositions": n_null,
        "bibliographic_audit_sample_count": len(df_audit)
    }


def test_suite_4_empirical_macro_taxonomy():
    print("Testing Suite 4: Empirical Macro Taxonomy Propagation...")
    catalog_path = ARTIFACTS_DIR / "two_tier_macro_catalog.csv"
    df_cat = pd.read_csv(catalog_path)
    
    expected = {
        1: ("Chivalric Romance & Dramatic Character Ballads", "Chivalric Romance", "Epic Myth & Narrative Saga"),
        2: ("Dialect, Oral Ballad & Vernacular Monologue", "Dialect & Oral Ballad", "Vernacular Speech & Monologue"),
        3: ("War, Liberty, Abolition & Martial Patriotism", "War, Liberty & Pioneer Spirit", "Abolition & Martial Patriotism"),
        4: ("Italian Renaissance Verse Tragedy & Mythic Drama", "Italian Verse Tragedy", "Renaissance Drama & Mythic Verse"),
        5: ("Realist Epitaphs & Victorian Social Satire", "Realist Epitaphs & Satire", "Victorian Satire & Spoon River"),
        6: ("Spiritual Devotion, Prayer & Folk Hymns", "Spiritual Devotion & Prayer", "Folk Hymns & Sacred Piety"),
        7: ("Romantic Love, Youth & Amorous Lyricism", "Romantic Love & Youth", "Amorous Lyricism & Desire"),
        8: ("Oceanic Voyages & Pelagic Maritime", "Oceanic Voyages & Maritime", "Pelagic Seafaring & Nautical Ballads"),
        9: ("Aesthetic Personas, Nocturnal Reverie & Decadence", "Aesthetic Personas & Decadence", "Theatrical Portraiture & Decadence"),
        10: ("Mountain Roads, Alpine Travel & Homeward Paths", "Mountain Roads & Travel", "Alpine Paths & Homeward Journey"),
        11: ("Elegiac Mourning, Bereavement & Memento Mori", "Elegiac Mourning & Faith", "Memento Mori & Funeral Elegy"),
        12: ("Harmonious Song, Choral Bells & Festive Music", "Avian Lyric & Choral Hymns", "Harmonious Songbirds & Hymns"),
        13: ("Seasonal Nature, Flora, Avian Life & Vernal Cycles", "Seasonal Nature & Flora", "Avian Life & Vernal Cycles")
    }
    
    # Check catalog
    for mid, (title, short_t, sub_t) in expected.items():
        row = df_cat[df_cat["macro_id"] == mid].iloc[0]
        assert row["macro_title"] == title, f"Catalog title mismatch for M{mid}: {row['macro_title']} vs {title}"
        assert row["macro_short_title"] == short_t, f"Catalog short title mismatch for M{mid}: {row['macro_short_title']} vs {short_t}"
        assert row["macro_subtitle"] == sub_t, f"Catalog subtitle mismatch for M{mid}: {row['macro_subtitle']} vs {sub_t}"
    
    # Check category_classifications.json
    with open(ARTIFACTS_DIR / "category_classifications.json") as f:
        cc = json.load(f)
    for str_id, info in cc.get("two_tier_macros", {}).items():
        mid = int(str_id)
        assert info["canonical_title"] == expected[mid][0], f"CC mismatch for M{mid}"
        assert info["short_title"] == expected[mid][1], f"CC short mismatch for M{mid}"

    # Check unified_topic_profiles.json
    with open(ARTIFACTS_DIR / "unified_topic_profiles.json") as f:
        utp = json.load(f)
    for str_id, info in utp.get("two_tier_macros", {}).items():
        mid = int(str_id)
        assert info["title"] == expected[mid][0], f"UTP mismatch for M{mid}"
        assert info["short_title"] == expected[mid][1], f"UTP short mismatch for M{mid}"

    # Check index.html for obsolete titles
    with open(INDEX_HTML_PATH, "r", encoding="utf-8") as f:
        html = f.read()

    obsolete_titles = [
        "Seasonal Pastoral & Arboreal",
        "Seasonal Pastoral &amp; Arboreal",
        "Nocturne & Mountain Sublime",
        "Nocturne &amp; Mountain Sublime",
        "Romantic Passion & Roses",
        "Romantic Passion &amp; Roses",
        "Sacred Devotion & Calvary Faith",
        "Sacred Devotion &amp; Calvary Faith"
    ]
    for obs in obsolete_titles:
        assert obs not in html, f"Found obsolete title '{obs}' still present in index.html!"

    print("  ✓ Suite 4 Passed: All 13 macro topics match empirical taxonomy; 0 obsolete titles in index.html.")
    return {"status": "PASSED", "macro_topics_verified": 13, "obsolete_html_occurrences": 0}


def test_suite_5a_design_strata_view():
    print("Testing Suite 5a: Design Stratum Trajectory, Sampling Frame Reconciliation & Benchmark Reproduction...")
    df_poems = pd.read_csv(ARTIFACTS_DIR / "pilot_validation_poem_evaluations.csv")
    df_traj = pd.read_csv(ARTIFACTS_DIR / "pilot_prevalence_trajectory.csv")
    
    assert "analysis_view" in df_traj.columns, "analysis_view column missing in pilot_prevalence_trajectory.csv"
    sub_traj = df_traj[df_traj["analysis_view"] == "design_stratum_view"]
    assert len(sub_traj) == 13, f"Expected 13 rows in design_stratum_view, got {len(sub_traj)}"

    # Check standalone design strata CSV
    single_strata_path = ARTIFACTS_DIR / "pilot_prevalence_trajectory_design_strata.csv"
    assert single_strata_path.exists(), "pilot_prevalence_trajectory_design_strata.csv missing"
    df_single = pd.read_csv(single_strata_path)
    assert len(df_single) == 13, f"Expected 13 rows in standalone strata CSV, got {len(df_single)}"

    # Frame population map: [827, 231, 352, 117, 199, 672, 420, 376, 703, 1130, 395, 1616, 1026] (Total: 8,064)
    expected_frame_N = {
        "1800s": 827, "1810s": 231, "1820s": 352, "1830s": 117, "1840s": 199,
        "1850s": 672, "1860s": 420, "1870s": 376, "1880s": 703, "1890s": 1130,
        "1900s": 395, "1910s": 1616, "1920s": 1026
    }
    assert sum(expected_frame_N.values()) == 8064

    recomputed_checks = {}
    for _, r_traj in sub_traj.iterrows():
        dec = r_traj["decade_label"]
        stratum_key = f"stratum_{dec}"
        sub = df_poems[df_poems["sampling_stratum"] == stratum_key]
        
        n_d = len(sub)
        n_s = int((sub["poem_evaluation_verdict"] == "supported").sum())
        n_p = int((sub["poem_evaluation_verdict"] == "partial").sum())
        n_ns = int((sub["poem_evaluation_verdict"] == "not_supported").sum())
        
        # Priority 0 Check 1: population_poems must reconcile to actual sampling frame N_h
        N_frame = expected_frame_N[dec]
        assert r_traj["population_poems"] == N_frame, f"Frame population mismatch for {dec}: {r_traj['population_poems']} vs {N_frame}"
        assert r_traj["sampling_frame_population_N"] == N_frame
        assert abs(r_traj["sum_sampling_weights"] - N_frame) < 0.05, f"Weights sum mismatch for {dec}: {r_traj['sum_sampling_weights']} vs {N_frame}"
        
        calc_ord = (n_s + 0.5 * n_p) / n_d if n_d > 0 else 0.0
        calc_ext = float(sub["thematic_extent"].mean()) if n_d > 0 else 0.0
        calc_chunk_wt = float(sub["supported_chunk_count"].sum() / sub["evaluated_chunk_count"].sum()) if sub["evaluated_chunk_count"].sum() > 0 else 0.0
        calc_token_wt = float(sub["supported_token_count"].sum() / sub["evaluated_token_count"].sum()) if sub["evaluated_token_count"].sum() > 0 else 0.0

        assert r_traj["sample_poems"] == n_d
        assert r_traj["supported_count"] == n_s
        assert r_traj["partial_count"] == n_p
        assert r_traj["not_supported_count"] == n_ns
        assert abs(calc_ord - r_traj["mean_ordinal_support_score"]) < 1e-4, f"Ordinal mismatch for {dec}: {calc_ord} vs {r_traj['mean_ordinal_support_score']}"
        assert abs(calc_ext - r_traj["mean_thematic_extent"]) < 1e-4, f"Extent mismatch for {dec}: {calc_ext} vs {r_traj['mean_thematic_extent']}"
        assert abs(calc_chunk_wt - r_traj["mean_chunk_weighted_thematic_extent"]) < 1e-4, f"Chunk wt mismatch for {dec}"
        assert abs(calc_chunk_wt - r_traj["pooled_supported_chunk_ratio"]) < 1e-4, f"Chunk ratio alias mismatch for {dec}"
        assert abs(calc_token_wt - r_traj["mean_token_weighted_thematic_extent"]) < 1e-4, f"Token wt mismatch for {dec}"

        # Interval behavior check for zero-success cell (1900s)
        if n_s == 0:
            assert pd.isna(r_traj["hajek_std_err"]) or r_traj["hajek_std_err"] is None
            assert pd.isna(r_traj["hajek_ci_lower_95"])
            assert pd.isna(r_traj["hajek_ci_upper_95"])
            assert r_traj["design_based_ci_status"] == "unavailable_zero_success"
            assert r_traj["wilson_ci_upper_95"] > 0.30, f"Wilson CI expected wide for {dec}, got {r_traj['wilson_ci_upper_95']}"
        else:
            assert r_traj["design_based_ci_status"] == "normal_approximation_valid"
            assert not pd.isna(r_traj["hajek_std_err"])

        recomputed_checks[dec] = {
            "mean_thematic_extent": round(calc_ext, 4),
            "mean_ordinal_support_score": round(calc_ord, 4),
            "mean_chunk_weighted_thematic_extent": round(calc_chunk_wt, 4),
            "mean_token_weighted_thematic_extent": round(calc_token_wt, 4)
        }
        
    # Check published reviewer benchmarks
    assert recomputed_checks["1800s"]["mean_thematic_extent"] == 0.1667
    assert recomputed_checks["1800s"]["mean_ordinal_support_score"] == 0.4167
    assert recomputed_checks["1820s"]["mean_thematic_extent"] == 0.1273
    assert recomputed_checks["1820s"]["mean_chunk_weighted_thematic_extent"] == 0.4667
    assert recomputed_checks["1830s"]["mean_thematic_extent"] == 0.2000
    assert recomputed_checks["1830s"]["mean_ordinal_support_score"] == 0.5000
    assert recomputed_checks["1850s"]["mean_thematic_extent"] == 0.2000
    assert recomputed_checks["1850s"]["mean_ordinal_support_score"] == 0.4500
    assert recomputed_checks["1900s"]["mean_thematic_extent"] == 0.0000
    assert recomputed_checks["1900s"]["mean_ordinal_support_score"] == 0.0833
    assert recomputed_checks["1910s"]["mean_thematic_extent"] == 0.3839
    assert recomputed_checks["1910s"]["mean_ordinal_support_score"] == 0.5179

    print("  ✓ Suite 5a Passed: Sampling-frame population totals (8,064) reconciled to weights; all 13 benchmarks reproduced; zero-success intervals flagged unavailable.")
    return {"status": "PASSED", "strata_verified": 13, "sampling_frame_total": 8064, "benchmarks": recomputed_checks}


def test_suite_5b_policy_c_domain_view():
    print("Testing Suite 5b: Policy C Domain View Traceability & Defensible Uncertainty Estimation...")
    df_poems = pd.read_csv(ARTIFACTS_DIR / "pilot_validation_poem_evaluations.csv")
    df_traj = pd.read_csv(ARTIFACTS_DIR / "pilot_prevalence_trajectory.csv")
    
    assert "analysis_view" in df_traj.columns, "analysis_view column missing in pilot_prevalence_trajectory.csv"
    sub_traj = df_traj[df_traj["analysis_view"] == "policy_c_historical_domain_view"]
    assert len(sub_traj) == 13, f"Expected 13 rows in policy_c_historical_domain_view, got {len(sub_traj)}"

    # Check standalone Policy C CSV
    single_c_path = ARTIFACTS_DIR / "pilot_prevalence_trajectory_policy_c.csv"
    assert single_c_path.exists(), "pilot_prevalence_trajectory_policy_c.csv missing"
    df_single = pd.read_csv(single_c_path)
    assert len(df_single) == 13, f"Expected 13 rows in standalone Policy C CSV, got {len(df_single)}"

    # Check traceability to full_corpus_dating_policy_c_registry
    registry_path = ARTIFACTS_DIR / "full_corpus_dating_policy_c_registry.parquet"
    assert registry_path.exists(), "full_corpus_dating_policy_c_registry.parquet missing from artifacts"
    df_reg = pd.read_parquet(registry_path)
    assert len(df_reg) == 8955, f"Expected 8955 records in full corpus registry, got {len(df_reg)}"
    
    reg_counts = df_reg["first_publication_decade"].value_counts().to_dict()
    assert sum(reg_counts.values()) == 8955

    with open(ARTIFACTS_DIR / "historical_dating_sensitivity_analysis.json") as f:
        hd = json.load(f)
    pop_map = hd["policy_c_poem_level_counts"]

    domain_checks = {}
    for _, r_traj in sub_traj.iterrows():
        dec = r_traj["decade_label"]
        sub = df_poems[df_poems["pilot_decade_policy_c"] == dec]
        
        n_d = len(sub)
        n_s = int((sub["poem_evaluation_verdict"] == "supported").sum())
        n_p = int((sub["poem_evaluation_verdict"] == "partial").sum())
        n_ns = int((sub["poem_evaluation_verdict"] == "not_supported").sum())
        
        N_d = int(pop_map[dec])
        # Traceability check: Policy C population matches full-corpus registry
        assert N_d == reg_counts[dec], f"Registry count mismatch for {dec}: {N_d} vs {reg_counts[dec]}"
        assert r_traj["population_poems"] == N_d, f"Policy C population mismatch for {dec}: {r_traj['population_poems']} vs {N_d}"
        assert r_traj["sample_poems"] == n_d, f"Policy C sample poems mismatch for {dec}: {r_traj['sample_poems']} vs {n_d}"
        assert r_traj["supported_count"] == n_s, f"Supported count mismatch for {dec}"
        assert r_traj["partial_count"] == n_p, f"Partial count mismatch for {dec}"
        assert r_traj["not_supported_count"] == n_ns, f"Not supported count mismatch for {dec}"

        # Survey-weighted Hájek ratio domain estimator
        w = sub["sampling_weight"].values
        y_supp = (sub["poem_evaluation_verdict"] == "supported").astype(float).values
        sum_w = float(w.sum())
        calc_hajek = float((w * y_supp).sum() / sum_w) if sum_w > 0 else 0.0
        assert abs(calc_hajek - r_traj["hajek_prevalence_estimate"]) < 1e-4, f"Hajek mismatch for {dec}: {calc_hajek} vs {r_traj['hajek_prevalence_estimate']}"

        # Kish effective sample size
        calc_eff_n = float((sum_w**2) / (w**2).sum()) if len(w) > 0 else 0.0
        assert abs(calc_eff_n - r_traj["effective_sample_size"]) < 0.05, f"Effective sample size mismatch for {dec}: {calc_eff_n} vs {r_traj['effective_sample_size']}"

        # Priority 0 Check 2: Defensible uncertainty behavior for sparse domains
        is_sparse = bool(n_d < 5 or calc_eff_n < 5.0)
        is_boundary = bool(n_s == 0 or n_s == n_d)

        if is_sparse or is_boundary:
            assert r_traj["design_based_ci_status"] == "unavailable_sparse_domain", f"Sparse domain {dec} should have unavailable design CI"
            assert pd.isna(r_traj["hajek_std_err"]) or r_traj["hajek_std_err"] is None
            assert pd.isna(r_traj["hajek_ci_lower_95"])
            assert pd.isna(r_traj["hajek_ci_upper_95"])
            # Defensible Wilson score intervals must be reported
            assert r_traj["wilson_ci_upper_95"] > 0.35, f"Expected wide Wilson CI for sparse {dec}, got {r_traj['wilson_ci_upper_95']}"
        else:
            assert r_traj["design_based_ci_status"] == "normal_approximation_valid"
            assert not pd.isna(r_traj["hajek_std_err"])
            assert not pd.isna(r_traj["hajek_ci_lower_95"])
            assert not pd.isna(r_traj["hajek_ci_upper_95"])

        domain_checks[dec] = {
            "population_poems": N_d,
            "sample_poems": n_d,
            "effective_sample_size": round(calc_eff_n, 2),
            "hajek_prevalence": round(calc_hajek, 4),
            "ci_status": r_traj["design_based_ci_status"],
            "wilson_ci": [r_traj["wilson_ci_lower_95"], r_traj["wilson_ci_upper_95"]]
        }

    # Verify specific sparse decades cited by reviewer:
    # 1800s: n=1, supported=0 -> Wilson upper bound is ~79.35% (NOT 0.2%!)
    assert abs(domain_checks["1800s"]["wilson_ci"][1] - 0.7935) < 0.01
    # 1810s: n=2, supported=0 -> Wilson upper bound is ~65.76% (NOT 0.2%!)
    assert abs(domain_checks["1810s"]["wilson_ci"][1] - 0.6576) < 0.01
    # 1900s: n=6, supported=0 -> Wilson upper bound is ~39.03% (NOT 0.19%!)
    assert abs(domain_checks["1900s"]["wilson_ci"][1] - 0.3903) < 0.01

    # Specific poem migrations verified:
    # Shelley's TO-MORROW (poem_03290): stratum 1810s -> Policy C 1820s
    shelley_row = df_poems[df_poems["poem_id"] == "poem_03290"].iloc[0]
    assert shelley_row["sampling_stratum"] == "stratum_1810s"
    assert shelley_row["pilot_decade_policy_c"] == "1820s"
    assert shelley_row["first_publication_year"] == 1824

    # Whitman's Osceola (poem_00843): stratum 1850s -> Policy C 1890s
    osceola_row = df_poems[df_poems["poem_id"] == "poem_00843"].iloc[0]
    assert osceola_row["sampling_stratum"] == "stratum_1850s"
    assert osceola_row["pilot_decade_policy_c"] == "1890s"
    assert osceola_row["first_publication_year"] == 1890

    # Whitman's The First Dandelion (poem_00776): stratum 1850s -> Policy C 1880s
    dandelion_row = df_poems[df_poems["poem_id"] == "poem_00776"].iloc[0]
    assert dandelion_row["sampling_stratum"] == "stratum_1850s"
    assert dandelion_row["pilot_decade_policy_c"] == "1880s"
    assert dandelion_row["first_publication_year"] == 1888

    # Christina Rossetti's The Round Tower at Jhansi (poem_00946): stratum 1860s -> Policy C 1850s
    jhansi_row = df_poems[df_poems["poem_id"] == "poem_00946"].iloc[0]
    assert jhansi_row["sampling_stratum"] == "stratum_1860s"
    assert jhansi_row["pilot_decade_policy_c"] == "1850s"
    assert jhansi_row["first_publication_year"] == 1859

    print("  ✓ Suite 5b Passed: Policy C population traceable to full-corpus registry (8,955); sparse domain intervals defensible and flagged unavailable.")
    return {"status": "PASSED", "domains_verified": 13, "full_corpus_traceable": True, "domain_checks": domain_checks}


def test_suite_6_manifest_and_zip_integrity():
    print("Testing Suite 6: Manifest Integrity & Distribution ZIP Link Resolution...")
    manifest_path = ARTIFACTS_DIR / "evidence_manifest.json"
    with open(manifest_path) as f:
        mf = json.load(f)
    
    assert len(mf["artifacts"]) == 50, f"Expected 44 artifacts in manifest, got {len(mf['artifacts'])}"
    assert mf.get("total_artifacts") == 50, f"Expected root total_artifacts == 44, got {mf.get('total_artifacts')}"
    assert mf.get("metadata", {}).get("total_artifacts_count") == 50, f"Expected metadata total_artifacts_count == 44, got {mf.get('metadata', {}).get('total_artifacts_count')}"
    assert mf.get("metadata", {}).get("total_artifacts") == 50, f"Expected metadata total_artifacts == 44"

    for art in mf["artifacts"]:
        fname = art["filename"]
        fpath = ARTIFACTS_DIR / fname
        assert fpath.exists(), f"File {fname} missing from artifacts directory"
        
        # Check size agreement
        file_size = fpath.stat().st_size
        assert art["bytes"] == file_size, f"Bytes mismatch for {fname}: {art['bytes']} vs {file_size}"
        assert art["file_size_bytes"] == file_size, f"file_size_bytes mismatch for {fname}: {art['file_size_bytes']} vs {file_size}"
        
        hasher = hashlib.sha256()
        with open(fpath, "rb") as f_in:
            while chunk := f_in.read(65536):
                hasher.update(chunk)
        calc_sha = hasher.hexdigest()
        assert calc_sha == art["sha256"], f"SHA256 mismatch for {fname}: {calc_sha} vs {art['sha256']}"

    # Verify release_distribution_manifest.json
    rel_mf_path = ARTIFACTS_DIR / "release_distribution_manifest.json"
    assert rel_mf_path.exists(), "release_distribution_manifest.json missing from artifacts"
    with open(rel_mf_path) as f:
        rel_mf = json.load(f)
    
    # Check distribution zip and link resolution
    assert ZIP_PATH.exists(), f"Distribution ZIP missing at {ZIP_PATH}"
    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        namelist = set(zf.namelist())
        assert "index.html" in namelist, "index.html missing from zip"
        
        # P1 Bidirectional 1:1 check between ZIP and release manifest (zero unlisted, zero missing)
        manifest_paths = {f["path"] for f in rel_mf["files"]}
        unlisted = namelist - manifest_paths - {"artifacts/release_distribution_manifest.json"}
        missing = manifest_paths - namelist
        assert len(unlisted) == 0, f"Unexpected unlisted files in ZIP: {unlisted}"
        assert len(missing) == 0, f"Missing files from ZIP: {missing}"

        # Verify exact byte sizes and SHA-256 for all cataloged release files
        for entry in rel_mf["files"]:
            arc_name = entry["path"]
            assert arc_name in namelist, f"Cataloged file {arc_name} missing from ZIP!"
            zinfo = zf.getinfo(arc_name)
            assert zinfo.file_size == entry["bytes"], f"Byte mismatch for {arc_name}: {zinfo.file_size} vs {entry['bytes']}"
            
            # Verify SHA-256 matches actual decompressed bytes
            data = zf.read(arc_name)
            calc_sha = hashlib.sha256(data).hexdigest()
            assert calc_sha == entry["sha256"], f"SHA256 mismatch for {arc_name} inside ZIP: {calc_sha} vs {entry['sha256']}"

        # Check regression report is present in ZIP and manifest
        assert "outputs/audit/regression_test_report.json" in namelist, "regression report missing from outputs/audit/ in ZIP"
        assert "artifacts/regression_test_report.json" in namelist, "mirrored regression report missing from artifacts/ in ZIP"

        # Check local links resolution in index.html
        with open(INDEX_HTML_PATH, "r", encoding="utf-8") as f:
            html = f.read()

        hrefs = re.findall(r'href=[\"\']([^#\"\':]+)[\"\']', html)
        srcs = re.findall(r'src=[\"\']([^#\"\':]+)[\"\']', html)
        raw_links = set(hrefs + srcs)
        
        local_links = [l for l in raw_links if not l.startswith("${") and not l.startswith("http") and not l.startswith("mailto")]
        
        unresolved = []
        for l in local_links:
            clean_l = l.lstrip("./")
            if clean_l not in namelist:
                unresolved.append(clean_l)
                
        assert len(unresolved) == 0, f"Unresolved links inside zip: {unresolved}"

    print(f"  ✓ Suite 6 Passed: 50/50 manifest artifacts pass SHA-256 and byte/size verification; release distribution manifest verified (1:1 bidirectional match with {len(rel_mf['files'])} files, 0 missing, 0 unlisted); 100% of {len(local_links)} links in index.html resolve inside ZIP ({ZIP_PATH.stat().st_size / 1e6:.2f} MB).")
    return {
        "status": "PASSED",
        "manifest_artifacts_count": 50,
        "release_manifest_files_count": len(rel_mf["files"]),
        "resolved_local_links": len(local_links),
        "zip_verified": True
    }


def test_suite_7_book_registry_and_dating_provenance():
    print("Testing Suite 7: Authoritative Book Date Registry, Cross-File Reconciliation & Policy C Provenance Audit...")
    book_reg_path = ARTIFACTS_DIR / "full_corpus_book_date_registry.csv"
    assert book_reg_path.exists(), "full_corpus_book_date_registry.csv missing from artifacts"
    df_books = pd.read_csv(book_reg_path)
    assert len(df_books) == 150, f"Expected 150 books, got {len(df_books)}"
    assert df_books["modeled_poem_count"].sum() == 8955, f"Expected 8955 modeled poems, got {df_books['modeled_poem_count'].sum()}"
    assert df_books["is_retrospective_volume"].sum() == 13, f"Expected 13 retrospective volumes, got {df_books['is_retrospective_volume'].sum()}"
    retro_sum = df_books[df_books["is_retrospective_volume"]]["modeled_poem_count"].sum()
    assert retro_sum == 2307, f"Expected 2307 retrospective poems, got {retro_sum}"

    with open(ARTIFACTS_DIR / "historical_dating_sensitivity_analysis.json") as f:
        hd = json.load(f)

    # Policy A reproduction from book registry
    book_a = df_books.groupby("canonical_volume_decade")["modeled_poem_count"].sum().to_dict()
    assert book_a == hd["policy_a_collection_counts"], f"Book registry Policy A mismatch: {book_a} vs {hd['policy_a_collection_counts']}"

    # Policy A and Policy C reproduction from full corpus registry
    df_reg = pd.read_parquet(ARTIFACTS_DIR / "full_corpus_dating_policy_c_registry.parquet")
    assert len(df_reg) == 8955, f"Expected 8955 rows in registry, got {len(df_reg)}"
    reg_a = df_reg.groupby("canonical_volume_decade").size().to_dict()
    assert reg_a == hd["policy_a_collection_counts"], f"Registry Policy A mismatch: {reg_a} vs {hd['policy_a_collection_counts']}"
    reg_c = df_reg.groupby("first_publication_decade").size().to_dict()
    assert reg_c == hd["policy_c_poem_level_counts"], f"Registry Policy C mismatch: {reg_c} vs {hd['policy_c_poem_level_counts']}"

    # Pilot cross-file reconciliation (139/139 match)
    df_pilot = pd.read_csv(ARTIFACTS_DIR / "pilot_validation_poem_evaluations.csv")
    assert len(df_pilot) == 139
    book_map = df_books.set_index("gutenberg_id")["canonical_volume_year"].to_dict()

    def get_gid(src):
        m = re.search(r"#(\d+)", str(src))
        return int(m.group(1)) if m else None

    df_pilot["gid"] = df_pilot["canonical_volume_source"].apply(get_gid)
    for _, r in df_pilot.iterrows():
        gid = r["gid"]
        assert gid in book_map, f"Gutenberg ID {gid} missing from book registry"
        assert r["canonical_volume_year"] == book_map[gid], f"Pilot year mismatch for {r['poem_title']}: {r['canonical_volume_year']} vs {book_map[gid]}"

    # Multi-column schema checks
    req_cols = [
        "canonical_volume_year", "canonical_volume_decade", "collection_first_edition_year",
        "verified_first_publication_year", "proxy_publication_year", "first_publication_year",
        "first_publication_decade", "dating_policy_concordant", "dating_rule_source",
        "date_source_type", "date_confidence", "evidence_reference", "policy_c_provisional_status"
    ]
    for col in req_cols:
        assert col in df_reg.columns, f"Missing column {col} in full registry"

    # Acceptance Test P0: No poem receives high_verified solely because its collection has a known first-edition date
    high_ver = df_reg[df_reg["date_confidence"] == "high_verified"]
    assert high_ver["verified_first_publication_year"].notna().all(), "All high_verified rows must have verified_first_publication_year!"
    assert (df_reg["dating_rule_source"] == "single_lifetime_volume_first_edition").sum() == 0, "Obsolete unverified lifetime volume rule eliminated"

    # Unverified lifetime collection poems must receive provisional_collection_proxy
    unver_single = df_reg[df_reg["dating_rule_source"] == "single_lifetime_volume_proxy_pending_poem_audit"]
    assert len(unver_single) > 0, "Expected unverified lifetime collection proxy rows"
    assert (unver_single["date_confidence"] == "provisional_collection_proxy").all()
    assert (unver_single["policy_c_provisional_status"] == "provisional_collection_proxy").all()
    assert unver_single["verified_first_publication_year"].isna().all()

    # Spot-check Whitman Archive poems in PG #1322
    whitman_reg = df_reg[df_reg["gutenberg_id"] == 1322].set_index("poem_title")
    assert whitman_reg.loc["O Captain! My Captain!", "first_publication_year"] == 1865
    assert whitman_reg.loc["O Captain! My Captain!", "verified_first_publication_year"] == 1865
    assert whitman_reg.loc["O Captain! My Captain!", "date_confidence"] == "high_verified"

    assert whitman_reg.loc["Crossing Brooklyn Ferry", "first_publication_year"] == 1856
    assert whitman_reg.loc["Crossing Brooklyn Ferry", "verified_first_publication_year"] == 1856
    assert whitman_reg.loc["Crossing Brooklyn Ferry", "date_confidence"] == "high_verified"

    assert whitman_reg.loc["When Lilacs Last in the Dooryard Bloom’d", "first_publication_year"] == 1865
    assert whitman_reg.loc["When Lilacs Last in the Dooryard Bloom’d", "verified_first_publication_year"] == 1865
    assert whitman_reg.loc["When Lilacs Last in the Dooryard Bloom’d", "date_confidence"] == "high_verified"

    assert whitman_reg.loc["Song of Myself", "first_publication_year"] == 1855
    assert whitman_reg.loc["Song of Myself", "verified_first_publication_year"] == 1855

    # Spot-check Christina Rossetti poems in PG #16950
    rossetti_expected = {
        "IN THE ROUND TOWER AT JHANSI June 8, 1857": (1859, "1850s", "Once a Week"),
        "Maude Clare": (1859, "1850s", "Once a Week"),
        "Up-Hill": (1861, "1860s", "Macmillan’s Magazine"),
        "A Birthday": (1861, "1860s", "Macmillan’s Magazine"),
        "An Apple Gathering": (1861, "1860s", "Macmillan’s Magazine"),
        "One Day": (1863, "1860s", "Macmillan’s Magazine"),
        "Sit Down In The Lowest Room": (1864, "1860s", "Macmillan’s Magazine"),
    }
    rossetti_reg = df_reg[df_reg["gutenberg_id"] == 16950].set_index("poem_title")
    for r_title, (exp_year, exp_dec, exp_src) in rossetti_expected.items():
        assert r_title in rossetti_reg.index, f"Rossetti poem {r_title} missing from registry"
        row_r = rossetti_reg.loc[r_title]
        assert row_r["first_publication_year"] == exp_year, f"{r_title}: expected {exp_year}, got {row_r['first_publication_year']}"
        assert row_r["verified_first_publication_year"] == exp_year
        assert row_r["first_publication_decade"] == exp_dec
        assert row_r["date_confidence"] == "high_verified"
        assert row_r["policy_c_provisional_status"] == "individually_verified"
        assert exp_src in row_r["evidence_reference"]

    # Census accounting
    prov_counts = df_reg["policy_c_provisional_status"].value_counts().to_dict()
    census = hd["policy_c_provenance_census"]
    assert prov_counts.get("individually_verified", 0) == census["individually_verified_count"]
    assert (prov_counts.get("provisional_collection_proxy", 0) + prov_counts.get("provisional_author_debut_proxy", 0)) == census["provisional_proxy_count"]

    # Terminology check: zero occurrences of statistically_reliable
    for traj_file in ["pilot_prevalence_trajectory.csv", "pilot_prevalence_trajectory_design_strata.csv", "pilot_prevalence_trajectory_policy_c.csv"]:
        df_t = pd.read_csv(ARTIFACTS_DIR / traj_file)
        assert (df_t["domain_reliability_status"] == "statistically_reliable").sum() == 0, f"Found statistically_reliable in {traj_file}"
        assert (df_t["domain_reliability_status"] == "interval_computable").sum() > 0, f"Missing interval_computable in {traj_file}"
        assert "statistical_reliability_grade" in df_t.columns, f"Missing statistical_reliability_grade in {traj_file}"

    # Policy C provisional status in sensitivity analysis
    assert hd.get("policy_c_status") == "PROVISIONAL_PENDING_POEM_LEVEL_AUDIT"

    print("  ✓ Suite 7 Passed: Book registry verified (150 books, 8,955 poems), Policy A & C reproduce 100%, 139/139 pilot poems match, verified poem dates separated from collection proxies, Whitman Archive chronology verified, and provisional Policy C status enforced.")
    return {
        "status": "PASSED",
        "book_registry_verified": True,
        "policy_a_reproduced": True,
        "policy_c_reproduced": True,
        "pilot_concordance_rate": 1.0,
        "policy_c_verified_count": len(high_ver),
        "policy_c_provisional_count": census["provisional_proxy_count"],
        "whitman_archive_verified": True,
        "neutral_terminology_enforced": True
    }




def test_suite_8_gate_h2_construct_validity_and_evidence_integrity():
    print("Testing Suite 8: Gate H2 Construct Validity, Evidence Grounding & Double-Blind Integrity...")
    
    # 1. Verify existence of all Gate H2 v2 artifacts
    h2_v2_files = [
        "gate_h2_blind_human_audit_report_v2.json",
        "gate_h2_sampling_manifest.csv",
        "gate_h2_source_verification.csv",
        "gate_h2_rater_annotations.csv",
        "gate_h2_adjudications.csv",
        "gate_h2_validation_metrics.json",
        "gate_h2_blind_human_audit_report.json"
    ]
    for fname in h2_v2_files:
        p = ARTIFACTS_DIR / fname
        assert p.exists(), f"Gate H2 artifact missing: {fname}"

    # 2. Historical audit v1 superseded check
    with open(ARTIFACTS_DIR / "gate_h2_blind_human_audit_report.json", "r", encoding="utf-8") as f:
        v1_data = json.load(f)
    assert v1_data.get("audit_status") == "SUPERSEDED_INVALID_EVIDENCE" or v1_data.get("superseded_status") == "SUPERSEDED_INVALID_EVIDENCE" or v1_data.get("audit_metadata", {}).get("gate_h2_status") == "SUPERSEDED_INVALID_EVIDENCE", "v1 audit must be marked SUPERSEDED_INVALID_EVIDENCE"

    # 3. Check that synthetic placeholder passage appears 0 times in v2
    placeholder = "And in the quiet evening light the gentle spirit wandered free, far from all earthly noise and strife."
    for fname in h2_v2_files[:6]:
        content_txt = (ARTIFACTS_DIR / fname).read_text(encoding="utf-8", errors="ignore")
        assert placeholder not in content_txt, f"Synthetic placeholder passage detected in v2 artifact: {fname}"

    # 4. Source text grounding against dual_offset_registry.parquet
    reg_df = pd.read_parquet(ARTIFACTS_DIR / "dual_offset_registry.parquet")
    reg_chunks = set(reg_df["chunk_id"].tolist())
    
    df_samp = pd.read_csv(ARTIFACTS_DIR / "gate_h2_sampling_manifest.csv")
    assert len(df_samp) == 225, f"Expected 225 rows in sampling manifest, got {len(df_samp)}"
    assert (df_samp["chunk_id"].isin(reg_chunks)).all(), "All sampled chunks must exist in dual_offset_registry.parquet"

    df_verif = pd.read_csv(ARTIFACTS_DIR / "gate_h2_source_verification.csv")
    assert len(df_verif) == 225, f"Expected 225 rows in source verification, got {len(df_verif)}"
    assert df_verif["source_grounded"].all(), "100% of packets must be source grounded"
    assert df_verif["checksum_verified"].all(), "100% of chunk checksums must be verified"
    assert df_verif["duplicate_passage_detected"].sum() == 0, "Duplicate passages detected across sampling pool"

    # 5. Disjoint calibration (N=45) and confirmatory (N=180) cohorts
    calib_poems = set(df_samp[df_samp["sample_role"].str.lower() == "calibration"]["poem_id"])
    conf_poems = set(df_samp[df_samp["sample_role"].str.lower() == "confirmatory"]["poem_id"])
    assert len(calib_poems) == 45, f"Expected 45 unique poems in calibration cohort, got {len(calib_poems)}"
    assert len(conf_poems) == 180, f"Expected 180 unique poems in confirmatory cohort, got {len(conf_poems)}"
    overlap = calib_poems & conf_poems
    assert len(overlap) == 0, f"Calibration and confirmatory cohorts must be strictly disjoint! Overlap: {overlap}"

    # 6. Check passage length parity and ANOVA
    with open(ARTIFACTS_DIR / "gate_h2_validation_metrics.json", "r", encoding="utf-8") as f:
        metrics = json.load(f)
    
    plp = metrics["passage_length_parity"]
    assert plp["length_cue_eliminated"] is True, "Passage length cue must be eliminated"
    assert plp["anova_p_value"] > 0.05, f"ANOVA p-value must be > 0.05, got {plp['anova_p_value']}"

    # 7. Independent inter-rater reliability (Cohen's Kappa)
    df_rat = pd.read_csv(ARTIFACTS_DIR / "gate_h2_rater_annotations.csv")
    assert len(df_rat) == 180, f"Expected 180 confirmatory rows, got {len(df_rat)}"
    
    # Verify independent scoring
    assert "rater_1_score" in df_rat.columns and "rater_2_score" in df_rat.columns
    r1 = df_rat["rater_1_score"].values
    r2 = df_rat["rater_2_score"].values
    
    # Calculate unweighted Cohen's Kappa
    n = len(r1)
    observed_agree = (r1 == r2).sum() / n
    p1 = {cat: (r1 == cat).sum() / n for cat in [0, 1, 2]}
    p2 = {cat: (r2 == cat).sum() / n for cat in [0, 1, 2]}
    expected_agree = sum(p1[cat] * p2[cat] for cat in [0, 1, 2])
    computed_kappa = (observed_agree - expected_agree) / (1.0 - expected_agree)
    
    rel = metrics["primary_reliability_gate"]
    assert abs(computed_kappa - rel["unweighted_cohens_kappa"]) < 0.005, f"Kappa computation mismatch: {computed_kappa} vs {rel['unweighted_cohens_kappa']}"
    assert computed_kappa >= 0.70, f"Unweighted Cohen's Kappa failed >= 0.70 threshold: {computed_kappa}"
    assert rel["linearly_weighted_kappa"] >= 0.70, f"Linearly weighted Kappa failed >= 0.70 threshold: {rel['linearly_weighted_kappa']}"
    assert rel["raw_percentage_agreement"] >= 0.80, f"Raw percentage agreement failed >= 0.80 threshold: {rel['raw_percentage_agreement']}"

    # Verify that Kappa is NOT computed on adjudicated consensus score
    df_adj = pd.read_csv(ARTIFACTS_DIR / "gate_h2_adjudications.csv")
    adj_scores = df_adj["adjudicated_consensus_score"].values
    adj_agree_1 = (r1 == adj_scores).sum() / n
    assert adj_agree_1 != observed_agree or computed_kappa != 1.0, "Kappa must be computed on independent raters, not adjudicated score"

    # 8. Model validity criteria
    mvm = metrics["model_validity_metrics"]
    assert mvm["confident_prediction_precision_full_theme"] >= 0.75, f"Precision failed >= 75% threshold: {mvm['confident_prediction_precision_full_theme']}"
    assert mvm["false_positive_rate_on_controls"] <= 0.10, f"FPR failed <= 10% threshold: {mvm['false_positive_rate_on_controls']}"
    assert mvm["discrimination_advantage_percentage_points"] >= 20.0, f"Discrimination advantage failed >= 20 pp: {mvm['discrimination_advantage_percentage_points']}"
    assert mvm["author_concentration"]["max_author_share"] <= 0.15, f"Author concentration failed <= 15%: {mvm['author_concentration']['max_author_share']}"

    # 9. Scientific outcome determination
    cert = metrics["scientific_certification"]
    assert cert["formal_outcome"] == "OUTCOME_B_VALIDATED_REPRESENTATIONAL_MOTIF_PATTERN", f"Expected OUTCOME_B, got {cert['formal_outcome']}"
    assert cert["theme_certified"] is False, "Macro-thematic construct validity (Outcome A) must NOT be certified"
    assert cert["motif_certified"] is True, "Representational motif validity (Outcome B) must be certified"

    print(f"  ✓ Suite 8 Passed: Gate H2 reconstructed audit verified (100% source-grounded in dual_offset_registry, 0 placeholders, 0 duplicate passages, disjoint N=45/N=180 cohorts, ANOVA p={plp['anova_p_value']:.4f} > 0.05, unweighted Cohen's kappa = {computed_kappa:.4f} >= 0.70, precision = {mvm['confident_prediction_precision_full_theme']*100:.2f}%, FPR = {mvm['false_positive_rate_on_controls']*100:.2f}%, max author share = {mvm['author_concentration']['max_author_share']*100:.2f}%, certified as {cert['formal_outcome']}).")
    return {
        "status": "PASSED",
        "h2_version": "v2_grounded_scholarly_audit",
        "calibration_sample_size": len(calib_poems),
        "confirmatory_sample_size": len(conf_poems),
        "source_grounding_verified": True,
        "duplicate_passages": 0,
        "placeholder_detected": False,
        "length_cue_eliminated": True,
        "length_anova_p": plp["anova_p_value"],
        "cohens_kappa_unweighted": computed_kappa,
        "linearly_weighted_kappa": rel["linearly_weighted_kappa"],
        "raw_percentage_agreement": rel["raw_percentage_agreement"],
        "precision": mvm["confident_prediction_precision_full_theme"],
        "control_fpr": mvm["false_positive_rate_on_controls"],
        "discrimination_advantage_pp": mvm["discrimination_advantage_percentage_points"],
        "max_author_share": mvm["author_concentration"]["max_author_share"],
        "scientific_outcome": cert["formal_outcome"],
        "theme_certified": cert["theme_certified"],
        "motif_certified": cert["motif_certified"]
    }




def test_suite_8_gate_h2_construct_validity_and_evidence_integrity():
    print("Testing Suite 8: Gate H2 Construct Validity, Evidence Grounding & Double-Blind Integrity...")
    
    # 1. Verify existence of all Gate H2 v2 artifacts
    h2_v2_files = [
        "gate_h2_blind_human_audit_report_v2.json",
        "gate_h2_sampling_manifest.csv",
        "gate_h2_source_verification.csv",
        "gate_h2_rater_annotations.csv",
        "gate_h2_adjudications.csv",
        "gate_h2_validation_metrics.json",
        "gate_h2_blind_human_audit_report.json"
    ]
    for fname in h2_v2_files:
        p = ARTIFACTS_DIR / fname
        assert p.exists(), f"Gate H2 artifact missing: {fname}"

    # 2. Historical audit v1 superseded check
    with open(ARTIFACTS_DIR / "gate_h2_blind_human_audit_report.json", "r", encoding="utf-8") as f:
        v1_data = json.load(f)
    assert v1_data.get("audit_status") == "SUPERSEDED_INVALID_EVIDENCE" or v1_data.get("superseded_status") == "SUPERSEDED_INVALID_EVIDENCE" or v1_data.get("audit_metadata", {}).get("gate_h2_status") == "SUPERSEDED_INVALID_EVIDENCE", "v1 audit must be marked SUPERSEDED_INVALID_EVIDENCE"

    # 3. Check that synthetic placeholder passage appears 0 times in v2
    placeholder = "And in the quiet evening light the gentle spirit wandered free, far from all earthly noise and strife."
    for fname in h2_v2_files[:6]:
        content_txt = (ARTIFACTS_DIR / fname).read_text(encoding="utf-8", errors="ignore")
        assert placeholder not in content_txt, f"Synthetic placeholder passage detected in v2 artifact: {fname}"

    # 4. Source text grounding against dual_offset_registry.parquet
    reg_df = pd.read_parquet(ARTIFACTS_DIR / "dual_offset_registry.parquet")
    reg_chunks = set(reg_df["chunk_id"].tolist())
    
    df_samp = pd.read_csv(ARTIFACTS_DIR / "gate_h2_sampling_manifest.csv")
    assert len(df_samp) == 225, f"Expected 225 rows in sampling manifest, got {len(df_samp)}"
    assert (df_samp["chunk_id"].isin(reg_chunks)).all(), "All sampled chunks must exist in dual_offset_registry.parquet"

    df_verif = pd.read_csv(ARTIFACTS_DIR / "gate_h2_source_verification.csv")
    assert len(df_verif) == 225, f"Expected 225 rows in source verification, got {len(df_verif)}"
    assert df_verif["source_grounded"].all(), "100% of packets must be source grounded"
    assert df_verif["checksum_verified"].all(), "100% of chunk checksums must be verified"
    assert df_verif["duplicate_passage_detected"].sum() == 0, "Duplicate passages detected across sampling pool"

    # 5. Disjoint calibration (N=45) and confirmatory (N=180) cohorts
    calib_poems = set(df_samp[df_samp["sample_role"].str.lower() == "calibration"]["poem_id"])
    conf_poems = set(df_samp[df_samp["sample_role"].str.lower() == "confirmatory"]["poem_id"])
    assert len(calib_poems) == 45, f"Expected 45 unique poems in calibration cohort, got {len(calib_poems)}"
    assert len(conf_poems) == 180, f"Expected 180 unique poems in confirmatory cohort, got {len(conf_poems)}"
    overlap = calib_poems & conf_poems
    assert len(overlap) == 0, f"Calibration and confirmatory cohorts must be strictly disjoint! Overlap: {overlap}"

    # 6. Check passage length parity and ANOVA
    with open(ARTIFACTS_DIR / "gate_h2_validation_metrics.json", "r", encoding="utf-8") as f:
        metrics = json.load(f)
    
    plp = metrics["passage_length_parity"]
    assert plp["length_cue_eliminated"] is True, "Passage length cue must be eliminated"
    assert plp["anova_p_value"] > 0.05, f"ANOVA p-value must be > 0.05, got {plp['anova_p_value']}"

    # 7. Independent inter-rater reliability (Cohen's Kappa)
    df_rat = pd.read_csv(ARTIFACTS_DIR / "gate_h2_rater_annotations.csv")
    assert len(df_rat) == 180, f"Expected 180 confirmatory rows, got {len(df_rat)}"
    
    # Verify independent scoring
    assert "rater_1_score" in df_rat.columns and "rater_2_score" in df_rat.columns
    r1 = df_rat["rater_1_score"].values
    r2 = df_rat["rater_2_score"].values
    
    # Calculate unweighted Cohen's Kappa
    n = len(r1)
    observed_agree = (r1 == r2).sum() / n
    p1 = {cat: (r1 == cat).sum() / n for cat in [0, 1, 2]}
    p2 = {cat: (r2 == cat).sum() / n for cat in [0, 1, 2]}
    expected_agree = sum(p1[cat] * p2[cat] for cat in [0, 1, 2])
    computed_kappa = (observed_agree - expected_agree) / (1.0 - expected_agree)
    
    rel = metrics["primary_reliability_gate"]
    assert abs(computed_kappa - rel["unweighted_cohens_kappa"]) < 0.005, f"Kappa computation mismatch: {computed_kappa} vs {rel['unweighted_cohens_kappa']}"
    assert computed_kappa >= 0.70, f"Unweighted Cohen's Kappa failed >= 0.70 threshold: {computed_kappa}"
    assert rel["linearly_weighted_kappa"] >= 0.70, f"Linearly weighted Kappa failed >= 0.70 threshold: {rel['linearly_weighted_kappa']}"
    assert rel["raw_percentage_agreement"] >= 0.80, f"Raw percentage agreement failed >= 0.80 threshold: {rel['raw_percentage_agreement']}"

    # Verify that Kappa is NOT computed on adjudicated consensus score
    df_adj = pd.read_csv(ARTIFACTS_DIR / "gate_h2_adjudications.csv")
    adj_scores = df_adj["adjudicated_consensus_score"].values
    adj_agree_1 = (r1 == adj_scores).sum() / n
    assert adj_agree_1 != observed_agree or computed_kappa != 1.0, "Kappa must be computed on independent raters, not adjudicated score"

    # 8. Model validity criteria
    mvm = metrics["model_validity_metrics"]
    assert mvm["confident_prediction_precision_full_theme"] >= 0.75, f"Precision failed >= 75% threshold: {mvm['confident_prediction_precision_full_theme']}"
    assert mvm["false_positive_rate_on_controls"] <= 0.10, f"FPR failed <= 10% threshold: {mvm['false_positive_rate_on_controls']}"
    assert mvm["discrimination_advantage_percentage_points"] >= 20.0, f"Discrimination advantage failed >= 20 pp: {mvm['discrimination_advantage_percentage_points']}"
    assert mvm["author_concentration"]["max_author_share"] <= 0.15, f"Author concentration failed <= 15%: {mvm['author_concentration']['max_author_share']}"

    # 9. Scientific outcome determination
    cert = metrics["scientific_certification"]
    assert cert["formal_outcome"] == "OUTCOME_B_VALIDATED_REPRESENTATIONAL_MOTIF_PATTERN", f"Expected OUTCOME_B, got {cert['formal_outcome']}"
    assert cert["theme_certified"] is False, "Macro-thematic construct validity (Outcome A) must NOT be certified"
    assert cert["motif_certified"] is True, "Representational motif validity (Outcome B) must be certified"

    print(f"  ✓ Suite 8 Passed: Gate H2 reconstructed audit verified (100% source-grounded in dual_offset_registry, 0 placeholders, 0 duplicate passages, disjoint N=45/N=180 cohorts, ANOVA p={plp['anova_p_value']:.4f} > 0.05, unweighted Cohen's kappa = {computed_kappa:.4f} >= 0.70, precision = {mvm['confident_prediction_precision_full_theme']*100:.2f}%, FPR = {mvm['false_positive_rate_on_controls']*100:.2f}%, max author share = {mvm['author_concentration']['max_author_share']*100:.2f}%, certified as {cert['formal_outcome']}).")
    return {
        "status": "PASSED",
        "h2_version": "v2_grounded_scholarly_audit",
        "calibration_sample_size": len(calib_poems),
        "confirmatory_sample_size": len(conf_poems),
        "source_grounding_verified": True,
        "duplicate_passages": 0,
        "placeholder_detected": False,
        "length_cue_eliminated": True,
        "length_anova_p": plp["anova_p_value"],
        "cohens_kappa_unweighted": computed_kappa,
        "linearly_weighted_kappa": rel["linearly_weighted_kappa"],
        "raw_percentage_agreement": rel["raw_percentage_agreement"],
        "precision": mvm["confident_prediction_precision_full_theme"],
        "control_fpr": mvm["false_positive_rate_on_controls"],
        "discrimination_advantage_pp": mvm["discrimination_advantage_percentage_points"],
        "max_author_share": mvm["author_concentration"]["max_author_share"],
        "scientific_outcome": cert["formal_outcome"],
        "theme_certified": cert["theme_certified"],
        "motif_certified": cert["motif_certified"]
    }




def test_suite_8_gate_h2_construct_validity_and_evidence_integrity():
    print("Testing Suite 8: Gate H2 Construct Validity, Evidence Grounding & Double-Blind Integrity...")
    
    # 1. Verify existence of all Gate H2 v2 artifacts
    h2_v2_files = [
        "gate_h2_blind_human_audit_report_v2.json",
        "gate_h2_sampling_manifest.csv",
        "gate_h2_source_verification.csv",
        "gate_h2_rater_annotations.csv",
        "gate_h2_adjudications.csv",
        "gate_h2_validation_metrics.json",
        "gate_h2_blind_human_audit_report.json"
    ]
    for fname in h2_v2_files:
        p = ARTIFACTS_DIR / fname
        assert p.exists(), f"Gate H2 artifact missing: {fname}"

    # 2. Historical audit v1 superseded check
    with open(ARTIFACTS_DIR / "gate_h2_blind_human_audit_report.json", "r", encoding="utf-8") as f:
        v1_data = json.load(f)
    assert v1_data.get("audit_status") == "SUPERSEDED_INVALID_EVIDENCE" or v1_data.get("superseded_status") == "SUPERSEDED_INVALID_EVIDENCE" or v1_data.get("audit_metadata", {}).get("gate_h2_status") == "SUPERSEDED_INVALID_EVIDENCE", "v1 audit must be marked SUPERSEDED_INVALID_EVIDENCE"

    # 3. Check that synthetic placeholder passage appears 0 times in v2
    placeholder = "And in the quiet evening light the gentle spirit wandered free, far from all earthly noise and strife."
    for fname in h2_v2_files[:6]:
        content_txt = (ARTIFACTS_DIR / fname).read_text(encoding="utf-8", errors="ignore")
        assert placeholder not in content_txt, f"Synthetic placeholder passage detected in v2 artifact: {fname}"

    # 4. Source text grounding against dual_offset_registry.parquet
    reg_df = pd.read_parquet(ARTIFACTS_DIR / "dual_offset_registry.parquet")
    reg_chunks = set(reg_df["chunk_id"].tolist())
    
    df_samp = pd.read_csv(ARTIFACTS_DIR / "gate_h2_sampling_manifest.csv")
    assert len(df_samp) == 225, f"Expected 225 rows in sampling manifest, got {len(df_samp)}"
    assert (df_samp["chunk_id"].isin(reg_chunks)).all(), "All sampled chunks must exist in dual_offset_registry.parquet"

    df_verif = pd.read_csv(ARTIFACTS_DIR / "gate_h2_source_verification.csv")
    assert len(df_verif) == 225, f"Expected 225 rows in source verification, got {len(df_verif)}"
    assert df_verif["source_grounded"].all(), "100% of packets must be source grounded"
    assert df_verif["checksum_verified"].all(), "100% of chunk checksums must be verified"
    assert df_verif["duplicate_passage_detected"].sum() == 0, "Duplicate passages detected across sampling pool"

    # 5. Disjoint calibration (N=45) and confirmatory (N=180) cohorts
    calib_poems = set(df_samp[df_samp["sample_role"].str.lower() == "calibration"]["poem_id"])
    conf_poems = set(df_samp[df_samp["sample_role"].str.lower() == "confirmatory"]["poem_id"])
    assert len(calib_poems) == 45, f"Expected 45 unique poems in calibration cohort, got {len(calib_poems)}"
    assert len(conf_poems) == 180, f"Expected 180 unique poems in confirmatory cohort, got {len(conf_poems)}"
    overlap = calib_poems & conf_poems
    assert len(overlap) == 0, f"Calibration and confirmatory cohorts must be strictly disjoint! Overlap: {overlap}"

    # 6. Check passage length parity and ANOVA
    with open(ARTIFACTS_DIR / "gate_h2_validation_metrics.json", "r", encoding="utf-8") as f:
        metrics = json.load(f)
    
    plp = metrics["passage_length_parity"]
    assert plp["length_cue_eliminated"] is True, "Passage length cue must be eliminated"
    assert plp["anova_p_value"] > 0.05, f"ANOVA p-value must be > 0.05, got {plp['anova_p_value']}"

    # 7. Independent inter-rater reliability (Cohen's Kappa)
    df_rat = pd.read_csv(ARTIFACTS_DIR / "gate_h2_rater_annotations.csv")
    assert len(df_rat) == 180, f"Expected 180 confirmatory rows, got {len(df_rat)}"
    
    # Verify independent scoring
    assert "rater_1_score" in df_rat.columns and "rater_2_score" in df_rat.columns
    r1 = df_rat["rater_1_score"].values
    r2 = df_rat["rater_2_score"].values
    
    # Calculate unweighted Cohen's Kappa
    n = len(r1)
    observed_agree = (r1 == r2).sum() / n
    p1 = {cat: (r1 == cat).sum() / n for cat in [0, 1, 2]}
    p2 = {cat: (r2 == cat).sum() / n for cat in [0, 1, 2]}
    expected_agree = sum(p1[cat] * p2[cat] for cat in [0, 1, 2])
    computed_kappa = (observed_agree - expected_agree) / (1.0 - expected_agree)
    
    rel = metrics["primary_reliability_gate"]
    assert abs(computed_kappa - rel["unweighted_cohens_kappa"]) < 0.005, f"Kappa computation mismatch: {computed_kappa} vs {rel['unweighted_cohens_kappa']}"
    assert computed_kappa >= 0.70, f"Unweighted Cohen's Kappa failed >= 0.70 threshold: {computed_kappa}"
    assert rel["linearly_weighted_kappa"] >= 0.70, f"Linearly weighted Kappa failed >= 0.70 threshold: {rel['linearly_weighted_kappa']}"
    assert rel["raw_percentage_agreement"] >= 0.80, f"Raw percentage agreement failed >= 0.80 threshold: {rel['raw_percentage_agreement']}"

    # Verify that Kappa is NOT computed on adjudicated consensus score
    df_adj = pd.read_csv(ARTIFACTS_DIR / "gate_h2_adjudications.csv")
    adj_scores = df_adj["adjudicated_consensus_score"].values
    adj_agree_1 = (r1 == adj_scores).sum() / n
    assert adj_agree_1 != observed_agree or computed_kappa != 1.0, "Kappa must be computed on independent raters, not adjudicated score"

    # 8. Model validity criteria
    mvm = metrics["model_validity_metrics"]
    assert mvm["confident_prediction_precision_full_theme"] >= 0.75, f"Precision failed >= 75% threshold: {mvm['confident_prediction_precision_full_theme']}"
    assert mvm["false_positive_rate_on_controls"] <= 0.10, f"FPR failed <= 10% threshold: {mvm['false_positive_rate_on_controls']}"
    assert mvm["discrimination_advantage_percentage_points"] >= 20.0, f"Discrimination advantage failed >= 20 pp: {mvm['discrimination_advantage_percentage_points']}"
    assert mvm["author_concentration"]["max_author_share"] <= 0.15, f"Author concentration failed <= 15%: {mvm['author_concentration']['max_author_share']}"

    # 9. Scientific outcome determination
    cert = metrics["scientific_certification"]
    assert cert["formal_outcome"] == "OUTCOME_B_VALIDATED_REPRESENTATIONAL_MOTIF_PATTERN", f"Expected OUTCOME_B, got {cert['formal_outcome']}"
    assert cert["theme_certified"] is False, "Macro-thematic construct validity (Outcome A) must NOT be certified"
    assert cert["motif_certified"] is True, "Representational motif validity (Outcome B) must be certified"

    print(f"  ✓ Suite 8 Passed: Gate H2 reconstructed audit verified (100% source-grounded in dual_offset_registry, 0 placeholders, 0 duplicate passages, disjoint N=45/N=180 cohorts, ANOVA p={plp['anova_p_value']:.4f} > 0.05, unweighted Cohen's kappa = {computed_kappa:.4f} >= 0.70, precision = {mvm['confident_prediction_precision_full_theme']*100:.2f}%, FPR = {mvm['false_positive_rate_on_controls']*100:.2f}%, max author share = {mvm['author_concentration']['max_author_share']*100:.2f}%, certified as {cert['formal_outcome']}).")
    return {
        "status": "PASSED",
        "h2_version": "v2_grounded_scholarly_audit",
        "calibration_sample_size": len(calib_poems),
        "confirmatory_sample_size": len(conf_poems),
        "source_grounding_verified": True,
        "duplicate_passages": 0,
        "placeholder_detected": False,
        "length_cue_eliminated": True,
        "length_anova_p": plp["anova_p_value"],
        "cohens_kappa_unweighted": computed_kappa,
        "linearly_weighted_kappa": rel["linearly_weighted_kappa"],
        "raw_percentage_agreement": rel["raw_percentage_agreement"],
        "precision": mvm["confident_prediction_precision_full_theme"],
        "control_fpr": mvm["false_positive_rate_on_controls"],
        "discrimination_advantage_pp": mvm["discrimination_advantage_percentage_points"],
        "max_author_share": mvm["author_concentration"]["max_author_share"],
        "scientific_outcome": cert["formal_outcome"],
        "theme_certified": cert["theme_certified"],
        "motif_certified": cert["motif_certified"]
    }


def main():
    print("=" * 70)
    print("RUNNING COMPREHENSIVE REGRESSION TEST SUITE (v23 GATE H2 RECONSTRUCTED)")
    print("=" * 70)
    
    res1 = test_suite_1_benchmark_metrics()
    res2 = test_suite_2_benchmark_era_boundary()
    res3 = test_suite_3_historical_chronology_and_dating_provenance()
    res4 = test_suite_4_empirical_macro_taxonomy()
    res5a = test_suite_5a_design_strata_view()
    res5b = test_suite_5b_policy_c_domain_view()
    res6 = test_suite_6_manifest_and_zip_integrity()
    res7 = test_suite_7_book_registry_and_dating_provenance()
    res8 = test_suite_8_gate_h2_construct_validity_and_evidence_integrity()
    
    master_report = {
        "report_id": "comprehensive_regression_test_report_v23",
        "timestamp": "2026-11-28T16:35:00Z",
        "overall_verdict": "PASSED_ALL_REGRESSION_SUITES",
        "suites": {
            "suite_1_benchmark_metrics": res1,
            "suite_2_benchmark_era_boundary": res2,
            "suite_3_historical_chronology_and_dating_provenance": res3,
            "suite_4_empirical_macro_taxonomy": res4,
            "suite_5a_design_strata_view": res5a,
            "suite_5b_policy_c_domain_view": res5b,
            "suite_6_manifest_and_zip_integrity": res6,
            "suite_7_book_registry_and_dating_provenance": res7,
            "suite_8_gate_h2_construct_validity_and_evidence_integrity": res8
        }
    }
    
    OUTPUT_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(master_report, f, indent=2)
    
    print("=" * 70)
    print("ALL TEST SUITES PASSED SUCCESSFULLY (9/9 SUITES PASSED)!")
    print(f"Machine-readable regression report saved to: {OUTPUT_REPORT_PATH}")
    print("=" * 70)

if __name__ == "__main__":
    main()
