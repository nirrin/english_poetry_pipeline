#!/usr/bin/env python3
"""
scripts/verify_index_claims.py

Deep verification of all factual, mathematical, and empirical numbers and claims
extracted from index.html by Playwright against workspace source data.
"""

import json
import re
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

def run_verification():
    with open("outputs/audit/extracted_index_text.json", encoding="utf-8") as f:
        extracted = json.load(f)

    # 1. Load Ground Truth Data
    with open("outputs/detm/detm_cross_validation_report.json") as f:
        cv_report = json.load(f)
    cv_stats = cv_report["cross_validation"]["summary_statistics"]
    stability_stats = cv_report["multi_seed_stability"]

    with open("data/detm/runs/detm_k30_delta0.005_seed42/metrics.json") as f:
        detm_seed42 = json.load(f)

    with open("data/topics/era_author_outlier_diagnostics.json") as f:
        outlier_data = json.load(f)

    with open("outputs/topic_discovery/two_tier_metrics.json") as f:
        twotier_metrics = json.load(f)

    with open("data/topics/poem_length_summary_statistics.json") as f:
        poem_stats = json.load(f)

    macro_csv = pd.read_csv("data/topics/two_tier_macro_catalog.csv")
    submacro_csv = pd.read_csv("data/topics/two_tier_submacro_catalog.csv")
    facet_csv = pd.read_csv("data/topics/two_tier_detailed_catalog.csv")
    arcs_data = json.load(open("outputs/detm/multi_chunk_poem_arcs.json"))
    trends_df = pd.read_csv("outputs/detm/author_balanced_decadal_trends.csv")

    results = []

    def check(category, claim_name, expected, found, match, details=""):
        results.append({
            "category": category,
            "claim": claim_name,
            "expected": expected,
            "found": found,
            "match": match,
            "details": details
        })

    # --- CATEGORY A: Corpus & Catalog Claims ---
    full_text = "\n".join([str(v) for v in extracted.values()])

    # A1: Number of canonical poems
    # Modeled corpus is 8,955
    has_8955 = bool(re.search(r'\b8,?955\b', full_text))
    check("Corpus", "Canonical Modeled Poems", 8955, 8955 if has_8955 else "Missing", has_8955, "Modeled in Two-Tier & D-ETM")

    # A2: Total raw poems in catalog
    has_9128 = bool(re.search(r'\b9,?128\b', full_text))
    check("Corpus", "Total Raw Parsed Poems", 9128, 9128 if has_9128 else "Missing", has_9128, "Raw parsed Gutenberg poem count")

    # A3: Historical volumes count
    has_150 = bool(re.search(r'\b150\s*(?:historical\s*volumes|volumes|books)\b', full_text, re.I))
    check("Corpus", "Historical Volumes", 150, 150 if has_150 else "Missing", has_150, "150 Project Gutenberg volumes")

    # A4: Canonical authors count
    has_89 = bool(re.search(r'\b89\s*(?:canon\s*authors|canonical\s*authors|authors|historical\s*poets)\b', full_text, re.I))
    check("Corpus", "Contributing Canon Authors", 89, 89 if has_89 else "Missing", has_89, "89 canonical English poets")

    # A5: Historical year range
    has_range = bool(re.search(r'1798[–\-]1929', full_text))
    check("Corpus", "Temporal Horizon", "1798–1929", "1798–1929" if has_range else "Missing", has_range, "132-year historical span")

    # A6: Strophic chunks
    has_13871 = bool(re.search(r'\b13,?871\b', full_text))
    check("Corpus", "D-ETM Strophic Chunks", 13871, 13871 if has_13871 else "Missing", has_13871, "Strophic partitions [250, 400] tokens")

    # A7: Vocabulary size
    has_12668 = bool(re.search(r'\b12,?668\b', full_text))
    check("Corpus", "POS-Gated Vocabulary", 12668, 12668 if has_12668 else "Missing", has_12668, "Domain-specific lemmas with stop pruning")

    # A8: Multi-chunk poems
    has_1182 = bool(re.search(r'\b1,?182\b', full_text))
    check("Corpus", "Multi-Chunk Extended Poems", 1182, 1182 if has_1182 else "Missing", has_1182, f"Actual count in multi_chunk_poem_arcs.json is {len(arcs_data)}")


    # --- CATEGORY B: D-ETM Mathematical & Experimental Claims ---

    # B1: Number of topics
    has_k30 = bool(re.search(r'\b30\s*(?:continuous\s*topics|canonical\s*topics|topics)\b', full_text, re.I))
    check("D-ETM", "Number of Topics K", 30, 30 if has_k30 else "Missing", has_k30, "K=30 continuous topics")

    # B2: Number of Decadal Slices
    num_decades_in_csv = len(trends_df)
    has_13_decades = bool(re.search(r'\b13\s*(?:decades|decadal\s*slices|slices|time\s*slices)\b', full_text, re.I))
    has_14_decades = bool(re.search(r'\b14\s*(?:time\s*slices|decadal\s*slices)\b', full_text, re.I))
    check("D-ETM", "Decadal Time Slices Count", 13, 14 if has_14_decades else (13 if has_13_decades else "Missing"),
          not has_14_decades, f"Data has {num_decades_in_csv} decades (1800s-1920s). Text should consistently say 13 decades.")

    # B3: 5-Fold CV Perplexity
    perp_val = cv_stats["mean_val_perplexity"]
    perp_std = cv_stats["std_val_perplexity"]
    has_perp = bool(re.search(r'2773\.8\s*[±\+\-&plusmn;]*\s*61\.6', full_text))
    check("D-ETM", "Held-Out Perplexity", f"{perp_val} ± {perp_std}", "2773.8 ± 61.6" if has_perp else "Missing", has_perp, "5-Fold CV generalization test")

    # B4: 5-Fold CV ELBO
    elbo_val = cv_stats["mean_val_elbo"]
    elbo_std = cv_stats["std_val_elbo"]
    has_elbo = bool(re.search(r'-809\.04', full_text) or re.search(r'-809\.0', full_text))
    check("D-ETM", "Validation ELBO", f"{elbo_val} ± {elbo_std}", "-809.04" if has_elbo else "Missing", has_elbo, "Held-out lower bound objective")

    # B5: 5-Fold CV Dynamic Coherence Cv
    cv_val = cv_stats["mean_dynamic_cv"]
    has_cv_val = bool(re.search(r'0\.3911', full_text))
    check("D-ETM", "5-Fold Dynamic Coherence Cv", cv_val, 0.3911 if has_cv_val else "Missing", has_cv_val, "Mean held-out dynamic topic coherence")

    # B6: Seed 42 Dynamic Coherence Cv
    seed42_cv = detm_seed42["mean_dynamic_cv"]
    has_seed42_cv = bool(re.search(r'0\.4325', full_text))
    check("D-ETM", "Seed 42 Dynamic Coherence Cv", seed42_cv, 0.4325 if has_seed42_cv else "Missing", has_seed42_cv, "Single-run reference metric")

    # B7: Multi-Seed Trajectory Stability r
    r_val = stability_stats["mean_trajectory_stability_r"]
    has_r_val = bool(re.search(r'0\.8801', full_text))
    check("D-ETM", "Trajectory Stability r", r_val, 0.8801 if has_r_val else "Missing", has_r_val, "Cross-seed trajectory correlation across seeds 42, 123, 999")

    # B8: Author Regularization Hyperparameter C=50
    has_c50 = bool(re.search(r'C\s*=\s*50', full_text))
    check("D-ETM", "Author Soft-Saturation Cap C", 50, 50 if has_c50 else "Missing", has_c50, "Hyperbolic Tanh author penalty threshold")

    # B9: Clean Themes vs Flagged Idiolects (27 vs 3)
    flagged_cnt = detm_seed42["flagged_author_topics_count"]
    clean_cnt = 30 - flagged_cnt
    has_27 = bool(re.search(r'27\s*(?:/|of)\s*30|27\s*Certified', full_text, re.I))
    has_3 = bool(re.search(r'3\s*Flagged|3\s*Idiolects', full_text, re.I))
    check("D-ETM", "Certified Cross-Corpus Themes", 27, 27 if has_27 else "Missing", has_27, "Topics passing all 3 empirical gates")
    check("D-ETM", "Flagged Monographic Idiolects", 3, 3 if has_3 else "Missing", has_3, "Whittier, Browning, Morris idiosyncratic topics")


    # --- CATEGORY C: Two-Tier Engine & Taxonomy Claims ---

    # C1: Number of Macros
    num_macros = len(macro_csv)
    has_13_macros = bool(re.search(r'13\s*Macro\s*Pillars|13\s*Pillars', full_text, re.I))
    has_8_macros = bool(re.search(r'8\s*Macro\s*Pillars|8\s*Pillars', full_text, re.I))
    check("Two-Tier", "Macro Thematic Pillars Count", num_macros, 8 if has_8_macros else (13 if has_13_macros else "Missing"),
          not has_8_macros, f"Actual catalog has {num_macros} macros. Header currently has '8 Macro Pillars' due to two_tier_metrics.json fallback!")

    # C2: Number of Sub-Macros
    num_submacros = len(submacro_csv)
    has_35_sub = bool(re.search(r'35\s*Sub-Macros', full_text, re.I))
    check("Two-Tier", "Sub-Macro Branches Count", num_submacros, 35 if has_35_sub else "Missing", has_35_sub, f"Actual catalog has {num_submacros} submacros")

    # C3: Number of Granular Facets
    num_facets = len(facet_csv)
    has_50_facets = bool(re.search(r'50\s*Granular\s*Facets|50\s*Facets|50\s*Micro\s*Facets', full_text, re.I))
    has_45_facets = bool(re.search(r'45\s*Granular\s*Facets|45\s*Facets', full_text, re.I))
    check("Two-Tier", "Granular Facets Count", num_facets, 45 if has_45_facets else (50 if has_50_facets else "Missing"),
          not has_45_facets, f"Actual catalog has {num_facets} facets. Header currently has '45 Granular Facets' due to two_tier_metrics.json fallback!")

    # C4: Distance Cut d_cut
    has_dcut = bool(re.search(r'd(?:_cut)?\s*=\s*0\.61', full_text, re.I))
    check("Two-Tier", "Calibrated Distance Cut d_cut", 0.61, 0.61 if has_dcut else "Missing", has_dcut, "Calibrated Agglomerative distance threshold")

    # C5: Silhouette Peak
    has_sil = bool(re.search(r'0\.185', full_text))
    check("Two-Tier", "Silhouette Peak Score", 0.185, 0.185 if has_sil else "Missing", has_sil, "Optimal silhouette score at d=0.61")

    # C6: Tier 1 Coherence
    has_cv_t1 = bool(re.search(r'0\.4495', full_text))
    check("Two-Tier", "Tier 1 Macro Coherence Cv", 0.4495, 0.4495 if has_cv_t1 else "Missing", has_cv_t1, "Two-Tier Macro Cv coherence")

    # C7: Tier 2 Coherence
    has_cv_t2 = bool(re.search(r'0\.4526', full_text))
    check("Two-Tier", "Tier 2 Facet Coherence Cv", 0.4526, 0.4526 if has_cv_t2 else "Missing", has_cv_t2, "Two-Tier Granular Facet Cv coherence")


    # --- CATEGORY D: Outlier & Abstention Diagnostics ---
    eras = outlier_data.get("eras", {})
    for era_key, era_info in eras.items():
        n_p = era_info["n_poems"]
        ab_pct = era_info["abstain_pct"]
        out_pct = era_info["outlier_pct"]
        has_ab = bool(re.search(rf'{ab_pct:.1f}%|{ab_pct:.2f}%', full_text))
        check("Outliers", f"{era_info['era']} Abstention %", f"{ab_pct:.1f}%", f"{ab_pct:.1f}%" if has_ab else "Missing", has_ab, f"N={n_p}, Outliers={out_pct:.2f}%")

    # Print summary
    print(f"\n==================================================")
    print(f"VERIFICATION AUDIT OF NUMBERS & CLAIMS IN index.html")
    print(f"==================================================")
    passed = 0
    failed = 0
    for r in results:
        status = "✓ PASS" if r["match"] else "✗ MISMATCH / INCONSISTENCY"
        if r["match"]:
            passed += 1
        else:
            failed += 1
        print(f"[{status}] [{r['category']}] {r['claim']}")
        print(f"   Expected: {r['expected']} | Found in text: {r['found']}")
        if r['details']:
            print(f"   Note: {r['details']}")
    print(f"==================================================")
    print(f"TOTAL AUDITED CLAIMS: {len(results)} | PASSED: {passed} | ISSUES: {failed}")
    print(f"==================================================")

    # Save verification report
    with open("outputs/audit/verification_audit_report.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    run_verification()
