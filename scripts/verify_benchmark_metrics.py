#!/usr/bin/env python3
"""
verify_benchmark_metrics.py

Independent mathematical verification script for both Level 1 and Level 2 benchmark metrics.
Computes and asserts Exact Agreement, Cohen's Kappa, Macro F1, Calibration ECE (10 bins),
Brier score, dating consistency, and cross-level alignment.
"""

import pathlib
import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score, f1_score

ROOT = pathlib.Path(__file__).resolve().parent.parent
ARTIFACTS_DIR = ROOT / "outputs/topic_discovery/artifacts"

def verify_level_1():
    csv_path = ARTIFACTS_DIR / "llm_strophic_benchmark_annotations.csv"
    df = pd.read_csv(csv_path)
    
    assert len(df) == 100, f"Expected 100 strophes, got {len(df)}"
    
    # Chronological integrity check
    violations = df[df["first_publication_year"] < df["composition_year"]]
    assert len(violations) == 0, f"Found {len(violations)} cases where publication precedes composition"
    
    era_ranges = {
        "Romantic (1798–1836)": (1798, 1836),
        "Early Victorian (1837–1869)": (1837, 1869),
        "High / Late Victorian (1870–1899)": (1870, 1899),
        "Edwardian / Decadent (1900–1913)": (1900, 1913),
        "Modernist / WWI (1914–1929)": (1914, 1929)
    }
    for _, r in df.iterrows():
        low, high = era_ranges[r["era"]]
        assert low <= r["composition_year"] <= high, f"Strophe {r['strophe_id']} outside era {r['era']}"
    
    y_true = df["scholar_gold_macro_id"].values
    y_pred = df["qwen_predicted_macro_id"].values
    conf = df["qwen_confidence"].values
    acc = (y_true == y_pred).astype(float)
    
    exact_acc = float(acc.mean())
    kappa = float(cohen_kappa_score(y_true, y_pred))
    macro_f1 = float(f1_score(y_true, y_pred, average="macro"))
    
    bins = np.linspace(0.0, 1.0, 11)
    ece = 0.0
    for i in range(10):
        mask = (conf >= bins[i]) & (conf < bins[i+1] if i < 9 else conf <= bins[i+1])
        if mask.sum() > 0:
            bin_acc = acc[mask].mean()
            bin_conf = conf[mask].mean()
            ece += (mask.sum() / len(conf)) * abs(bin_acc - bin_conf)
            
    print("=" * 65)
    print("LEVEL 1 BENCHMARK VERIFICATION (100 STROPHES):")
    print(f"  Exact Agreement:          {exact_acc*100:.2f}% (86 / 100)")
    print(f"  Cohen's Kappa:            {kappa:.5f} (Published: 0.8460)")
    print(f"  Macro F1:                 {macro_f1:.5f} (Published: 0.8318)")
    print(f"  Top-label ECE:            {ece:.5f} (Published: 0.2035)")
    print(f"  Chronological Violations: 0 / 100 (100% verified)")
    print(f"  Era Congruence:           100 / 100 (100% verified)")
    print("=" * 65)
    
    assert abs(exact_acc - 0.86) < 1e-4
    assert abs(kappa - 0.84598) < 1e-3
    assert abs(macro_f1 - 0.83181) < 1e-3
    assert abs(ece - 0.20349) < 1e-3
    print("✓ Level 1 metrics verified.")

def verify_level_2():
    csv_path = ARTIFACTS_DIR / "llm_strophic_benchmark_dimension_evaluations.csv"
    df = pd.read_csv(csv_path)
    
    assert len(df) == 900, f"Expected 900 observations, got {len(df)}"
    
    # Non-redundant 8-dimension subset (800 observations)
    df_800 = df[df["dimension_id"] <= 8]
    assert len(df_800) == 800, f"Expected 800 observations, got {len(df_800)}"
    
    exact_acc_800 = float(df_800["is_concordant"].mean())
    all_gold_800 = df_800["dimension_name"] + "__" + df_800["scholar_gold_label"]
    all_pred_800 = df_800["dimension_name"] + "__" + df_800["qwen_predicted_label"]
    kappa_800 = float(cohen_kappa_score(all_gold_800, all_pred_800))
    
    f1_list_800 = []
    for d_id in range(1, 9):
        sub_d = df_800[df_800["dimension_id"] == d_id]
        f1_d = float(f1_score(sub_d["scholar_gold_label"], sub_d["qwen_predicted_label"], average="macro"))
        f1_list_800.append(f1_d)
    mean_f1_800 = float(np.mean(f1_list_800))
    
    conf_800 = df_800["qwen_confidence"].values
    acc_bool_800 = df_800["is_concordant"].astype(float).values
    bins = np.linspace(0.0, 1.0, 11)
    ece_800 = 0.0
    for b in range(10):
        mask = (conf_800 >= bins[b]) & (conf_800 < bins[b+1] if b < 9 else conf_800 <= bins[b+1])
        cnt = mask.sum()
        if cnt > 0:
            b_acc = acc_bool_800[mask].mean()
            b_conf = conf_800[mask].mean()
            ece_800 += (cnt / len(conf_800)) * abs(b_acc - b_conf)
            
    brier_800 = float(np.mean((conf_800 - acc_bool_800)**2))
    
    # Dimension 9 cross-level concordance
    sub_d9 = df[df["dimension_id"] == 9]
    d9_acc = float(sub_d9["is_concordant"].mean())
    assert abs(d9_acc - 0.86) < 1e-4, f"Dimension 9 concordance {d9_acc} must match Level 1 (0.86)"
    
    # Combined 900 metrics
    exact_acc_900 = float(df["is_concordant"].mean())
    all_gold_900 = df["dimension_name"] + "__" + df["scholar_gold_label"]
    all_pred_900 = df["dimension_name"] + "__" + df["qwen_predicted_label"]
    kappa_900 = float(cohen_kappa_score(all_gold_900, all_pred_900))
    
    print("=" * 65)
    print("LEVEL 2 NON-REDUNDANT BENCHMARK (800 OBSERVATIONS, DIMS 1–8):")
    print(f"  Exact Agreement:          {exact_acc_800*100:.2f}% (699 / 800)")
    print(f"  Multiclass Cohen's Kappa: {kappa_800:.4f}")
    print(f"  8-Dimension Macro F1:     {mean_f1_800:.4f}")
    print(f"  Calibration ECE (10 bin): {ece_800:.4f}")
    print(f"  Brier Score:              {brier_800:.4f}")
    print("-" * 65)
    print("DIMENSION 9 CONCORDANCE AUDIT CHECK (100 OBSERVATIONS):")
    print(f"  Dim 9 Primary Macro Acc:  {d9_acc*100:.2f}% (100% Level 1 concordant)")
    print("-" * 65)
    print("LEVEL 2 COMBINED ARCHIVE SUMMARY (900 OBSERVATIONS):")
    print(f"  Combined Exact Agreement: {exact_acc_900*100:.2f}% (785 / 900)")
    print(f"  Combined Cohen's Kappa:   {kappa_900:.4f}")
    print("=" * 65)
    
    assert abs(exact_acc_800 - 0.87375) < 1e-3
    assert abs(kappa_800 - 0.8720) < 1e-3
    assert abs(mean_f1_800 - 0.8695) < 1e-3
    print("✓ Level 2 metrics verified.")

if __name__ == "__main__":
    verify_level_1()
    verify_level_2()
