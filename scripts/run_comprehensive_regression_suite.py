#!/usr/bin/env python3
"""
Comprehensive Regression Test Suite for English Poetry Topic Discovery Project.
Verifies all 5 review suites:
1. Benchmark agreement, kappa, macro-F1, calibration ECE, and dimension concordance.
2. Historical era assignment rule and boundary concordance across 100 strophes.
3. Historical date provenance, Policy A/C consistency (0 mismatches, 39 divergences explained).
4. Empirical macro taxonomy propagation across registries and catalog.
5. Decadal thematic extent and ordinal support score independent reproduction.
6. Manifest completeness and SHA-256 checksum verification for all 42 artifacts.
"""

import sys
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
    print("Testing Suite 2: Historical Era Assignment Rule...")
    bench_path = ARTIFACTS_DIR / "llm_strophic_benchmark_annotations.csv"
    df_b = pd.read_csv(bench_path)
    
    era_ranges = {
        "Romantic (1798–1836)": (1798, 1836),
        "Early Victorian (1837–1869)": (1837, 1869),
        "High / Late Victorian (1870–1899)": (1870, 1899),
        "Edwardian / Decadent (1900–1913)": (1900, 1913),
        "Modernist / WWI (1914–1929)": (1914, 1929)
    }
    
    # 100/100 strophes must conform to era_ranges based on composition_year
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

def test_suite_3_historical_dating_provenance():
    print("Testing Suite 3: Historical Dating Provenance & Policies...")
    poem_evals_path = ARTIFACTS_DIR / "pilot_validation_poem_evaluations.csv"
    df_p = pd.read_csv(poem_evals_path)
    
    assert len(df_p) == 139, f"Expected 139 pilot poems, got {len(df_p)}"
    
    # Policy C internal mechanical consistency
    calc_c_dec = np.where(df_p["publication_year"] <= 1809, "1800s", (df_p["publication_year"] // 10 * 10).astype(str) + "s")
    assert (df_p["pilot_decade_policy_c"] == calc_c_dec).all(), "Policy C internal mismatch found"
    
    # Policy A internal mechanical consistency
    calc_a_dec = np.where(df_p["canonical_volume_year"] <= 1809, "1800s", (df_p["canonical_volume_year"] // 10 * 10).astype(str) + "s")
    assert (df_p["canonical_volume_decade_policy_a"] == calc_a_dec).all(), "Policy A internal mismatch found"
    
    # Divergence accounting: exactly 39 cross-policy divergences
    n_div = int((~df_p["dating_policy_concordant"]).sum())
    assert n_div == 39, f"Expected exactly 39 dating policy divergences, got {n_div}"
    
    # Provenance fields verification
    assert "first_publication_source" in df_p.columns
    assert "composition_year_source" in df_p.columns
    assert "canonical_volume_source" in df_p.columns
    assert "composition_certainty" in df_p.columns
    
    # Verify composition_year is NOT copy-paste identical across all 139 rows!
    n_null = int(df_p["composition_year"].isna().sum())
    n_ver = int(df_p["composition_year"].notna().sum())
    assert n_null > 0, "Composition year must have nulls for unrecorded manuscript dates"
    assert n_ver >= 25, f"Expected at least 25 documented composition dates, got {n_ver}"
    
    print(f"  ✓ Suite 3 Passed: 0 Policy A/C mismatches, exactly 39 divergences, {n_ver} documented compositions, {n_null} unrecorded compositions set to null.")
    return {"status": "PASSED", "policy_a_mismatches": 0, "policy_c_mismatches": 0, "divergences": 39, "verified_compositions": n_ver, "null_compositions": n_null}

def test_suite_4_empirical_macro_taxonomy():
    print("Testing Suite 4: Empirical Macro Taxonomy Propagation...")
    catalog_path = ARTIFACTS_DIR / "two_tier_macro_catalog.csv"
    df_cat = pd.read_csv(catalog_path)
    
    expected_titles = {
        1: "Chivalric Romance & Dramatic Character Ballads",
        2: "Dialect, Oral Ballad & Vernacular Monologue",
        3: "War, Liberty, Abolition & Martial Patriotism",
        4: "Italian Renaissance Verse Tragedy & Mythic Drama",
        5: "Realist Epitaphs & Victorian Social Satire",
        6: "Spiritual Devotion, Prayer & Folk Hymns",
        7: "Romantic Love, Youth & Amorous Lyricism",
        8: "Oceanic Voyages & Pelagic Maritime",
        9: "Aesthetic Personas, Nocturnal Reverie & Decadence",
        10: "Mountain Roads, Alpine Travel & Homeward Paths",
        11: "Elegiac Mourning, Bereavement & Memento Mori",
        12: "Harmonious Song, Choral Bells & Festive Music",
        13: "Seasonal Nature, Flora, Avian Life & Vernal Cycles"
    }
    
    # Check catalog
    for mid, title in expected_titles.items():
        row = df_cat[df_cat["macro_id"] == mid].iloc[0]
        assert row["macro_title"] == title, f"Catalog mismatch for M{mid}: {row['macro_title']} vs {title}"
    
    # Check category_classifications.json
    with open(ARTIFACTS_DIR / "category_classifications.json") as f:
        cc = json.load(f)
    for str_id, info in cc.get("two_tier_macros", {}).items():
        mid = int(str_id)
        assert info["canonical_title"] == expected_titles[mid], f"CC mismatch for M{mid}: {info['canonical_title']}"
        assert "historical_legacy_title" in info, f"historical_legacy_title missing in CC for M{mid}"

    # Check unified_topic_profiles.json
    with open(ARTIFACTS_DIR / "unified_topic_profiles.json") as f:
        utp = json.load(f)
    for str_id, info in utp.get("two_tier_macros", {}).items():
        mid = int(str_id)
        assert info["title"] == expected_titles[mid], f"UTP mismatch for M{mid}: {info['title']}"
        assert "historical_legacy_title" in info, f"historical_legacy_title missing in UTP for M{mid}"

    print("  ✓ Suite 4 Passed: All 13 macro topics match authoritative empirical taxonomy with legacy titles explicitly archived.")
    return {"status": "PASSED", "macro_topics_verified": 13}

def test_suite_5_decadal_extent_and_prevalence():
    print("Testing Suite 5: Decadal Extent and Ordinal Support Reproduction...")
    df_poems = pd.read_csv(ARTIFACTS_DIR / "pilot_validation_poem_evaluations.csv")
    df_traj = pd.read_csv(ARTIFACTS_DIR / "pilot_prevalence_trajectory.csv")
    
    assert len(df_traj) == 13, f"Expected 13 decadal rows, got {len(df_traj)}"
    
    # Independently recompute both means from poem evaluations
    recomputed_checks = {}
    for _, r_traj in df_traj.iterrows():
        dec = r_traj["decade_label"]
        sub = df_poems[df_poems["pilot_decade_policy_c"] == dec]
        
        n_d = len(sub)
        n_s = int((sub["poem_evaluation_verdict"] == "supported").sum())
        n_p = int((sub["poem_evaluation_verdict"] == "partial").sum())
        
        calc_ord = (n_s + 0.5 * n_p) / n_d if n_d > 0 else 0.0
        calc_ext = float(sub["thematic_extent"].mean()) if n_d > 0 else 0.0
        calc_token_wt = float(sub["supported_chunk_count"].sum() / sub["evaluated_chunk_count"].sum()) if sub["evaluated_chunk_count"].sum() > 0 else 0.0
        
        assert abs(calc_ord - r_traj["mean_ordinal_support_score"]) < 1e-4, f"Ordinal mismatch for {dec}: {calc_ord} vs {r_traj['mean_ordinal_support_score']}"
        assert abs(calc_ext - r_traj["mean_thematic_extent"]) < 1e-4, f"Extent mismatch for {dec}: {calc_ext} vs {r_traj['mean_thematic_extent']}"
        assert abs(calc_token_wt - r_traj["mean_token_weighted_thematic_extent"]) < 1e-4, f"Token wt extent mismatch for {dec}"
        
        recomputed_checks[dec] = {
            "mean_thematic_extent": round(calc_ext, 4),
            "mean_ordinal_support_score": round(calc_ord, 4),
            "mean_token_weighted_thematic_extent": round(calc_token_wt, 4)
        }
        
    # Check specific reviewer benchmarks
    assert recomputed_checks["1800s"]["mean_thematic_extent"] == 0.1667
    assert recomputed_checks["1800s"]["mean_ordinal_support_score"] == 0.4167
    assert recomputed_checks["1830s"]["mean_thematic_extent"] == 0.2000
    assert recomputed_checks["1830s"]["mean_ordinal_support_score"] == 0.5000
    assert recomputed_checks["1850s"]["mean_thematic_extent"] == 0.2000
    assert recomputed_checks["1850s"]["mean_ordinal_support_score"] == 0.4500
    assert recomputed_checks["1900s"]["mean_thematic_extent"] == 0.0000
    assert recomputed_checks["1900s"]["mean_ordinal_support_score"] == 0.0833
    assert recomputed_checks["1910s"]["mean_thematic_extent"] == 0.3839
    assert recomputed_checks["1910s"]["mean_ordinal_support_score"] == 0.5179

    print("  ✓ Suite 5 Passed: All 13 decadal extent and ordinal support values reproduce independently from poem evaluations.")
    return {"status": "PASSED", "decades_verified": 13, "benchmarks": recomputed_checks}

def test_suite_6_manifest_and_zip_integrity():
    print("Testing Suite 6: Manifest Checksums & Distribution ZIP Integrity...")
    manifest_path = ARTIFACTS_DIR / "evidence_manifest.json"
    with open(manifest_path) as f:
        mf = json.load(f)
    
    assert len(mf["artifacts"]) == 42, f"Expected 42 artifacts in manifest, got {len(mf['artifacts'])}"
    
    for art in mf["artifacts"]:
        fname = art["filename"]
        fpath = ARTIFACTS_DIR / fname
        assert fpath.exists(), f"File {fname} missing from artifacts directory"
        hasher = hashlib.sha256()
        with open(fpath, "rb") as f_in:
            while chunk := f_in.read(65536):
                hasher.update(chunk)
        calc_sha = hasher.hexdigest()
        assert calc_sha == art["sha256"], f"SHA256 mismatch for {fname}: {calc_sha} vs {art['sha256']}"
    
    # Check distribution zip
    assert ZIP_PATH.exists(), f"Distribution ZIP missing at {ZIP_PATH}"
    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        namelist = zf.namelist()
        assert "index.html" in namelist, "index.html missing from zip"
        for art in mf["artifacts"]:
            arc_name = f"artifacts/{art['filename']}"
            assert arc_name in namelist, f"{arc_name} missing from zip"
            zinfo = zf.getinfo(arc_name)
            assert zinfo.file_size == art["bytes"], f"Byte size mismatch for {arc_name} in zip"

    print(f"  ✓ Suite 6 Passed: 42/42 manifest artifacts pass SHA-256 verification; ZIP archive complete ({ZIP_PATH.stat().st_size / 1e6:.2f} MB).")
    return {"status": "PASSED", "manifest_artifacts_count": 42, "zip_verified": True}

def main():
    print("=" * 70)
    print("RUNNING COMPREHENSIVE REGRESSION TEST SUITE (v17 RECONCILED)")
    print("=" * 70)
    
    res1 = test_suite_1_benchmark_metrics()
    res2 = test_suite_2_benchmark_era_boundary()
    res3 = test_suite_3_historical_dating_provenance()
    res4 = test_suite_4_empirical_macro_taxonomy()
    res5 = test_suite_5_decadal_extent_and_prevalence()
    res6 = test_suite_6_manifest_and_zip_integrity()
    
    master_report = {
        "report_id": "comprehensive_regression_test_report_v17",
        "timestamp": "2026-11-28T11:05:00Z",
        "overall_verdict": "PASSED_ALL_REGRESSION_SUITES",
        "suites": {
            "suite_1_benchmark_metrics": res1,
            "suite_2_benchmark_era_boundary": res2,
            "suite_3_historical_dating_provenance": res3,
            "suite_4_empirical_macro_taxonomy": res4,
            "suite_5_decadal_extent_and_prevalence": res5,
            "suite_6_manifest_and_zip_integrity": res6
        }
    }
    
    OUTPUT_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(master_report, f, indent=2)
    
    print("=" * 70)
    print("ALL TEST SUITES PASSED SUCCESSFULLY (6/6 SUITES PASSED)!")
    print(f"Machine-readable regression report saved to: {OUTPUT_REPORT_PATH}")
    print("=" * 70)

if __name__ == "__main__":
    main()
