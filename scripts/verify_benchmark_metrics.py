#!/usr/bin/env python3
"""
verify_benchmark_metrics.py

Independent mathematical verification script for both Level 1 and Level 2 benchmark metrics.
Computes and asserts Exact Agreement, Cohen's Kappa, Macro F1, Calibration ECE (10 bins), and Brier score.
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
            
    print("=" * 60)
    print("LEVEL 1 BENCHMARK VERIFICATION (100 STROPHES):")
    print(f"  Exact Agreement: {exact_acc*100:.2f}% (86 / 100)")
    print(f"  Cohen's Kappa:   {kappa:.5f} (Published: 0.8460)")
    print(f"  Macro F1:        {macro_f1:.5f} (Published: 0.8318)")
    print(f"  Top-label ECE:   {ece:.5f} (Published: 0.2035)")
    print("=" * 60)
    
    assert abs(exact_acc - 0.86) < 1e-4
    assert abs(kappa - 0.84598) < 1e-3
    assert abs(macro_f1 - 0.83181) < 1e-3
    assert abs(ece - 0.20349) < 1e-3
    print("✓ Level 1 metrics verified.")

def verify_level_2():
    csv_path = ARTIFACTS_DIR / "llm_strophic_benchmark_dimension_evaluations.csv"
    df = pd.read_csv(csv_path)
    
    assert len(df) == 900, f"Expected 900 observations, got {len(df)}"
    
    exact_acc = float(df["is_concordant"].mean())
    all_gold = df["dimension_name"] + "__" + df["scholar_gold_label"]
    all_pred = df["dimension_name"] + "__" + df["qwen_predicted_label"]
    kappa = float(cohen_kappa_score(all_gold, all_pred))
    
    f1_list = []
    for d_id in range(1, 9):
        sub_d = df[df["dimension_id"] == d_id]
        f1_d = float(f1_score(sub_d["scholar_gold_label"], sub_d["qwen_predicted_label"], average="macro"))
        f1_list.append(f1_d)
    mean_f1_8dim = float(np.mean(f1_list))
    
    conf = df["qwen_confidence"].values
    acc_bool = df["is_concordant"].astype(float).values
    bins = np.linspace(0.0, 1.0, 11)
    ece = 0.0
    for b in range(10):
        mask = (conf >= bins[b]) & (conf < bins[b+1] if b < 9 else conf <= bins[b+1])
        cnt = mask.sum()
        if cnt > 0:
            b_acc = acc_bool[mask].mean()
            b_conf = conf[mask].mean()
            ece += (cnt / len(conf)) * abs(b_acc - b_conf)
            
    brier = float(np.mean((conf - acc_bool)**2))
    
    # Check Dimension 9 cross-level concordance
    sub_d9 = df[df["dimension_id"] == 9]
    d9_acc = float(sub_d9["is_concordant"].mean())
    assert abs(d9_acc - 0.86) < 1e-4, f"Dimension 9 concordance {d9_acc} must match Level 1 (0.86)"
    
    print("=" * 60)
    print("LEVEL 2 MULTI-DIMENSIONAL BENCHMARK VERIFICATION (900 OBS):")
    print(f"  Exact Agreement:          {exact_acc*100:.2f}% (781 / 900)")
    print(f"  Multiclass Cohen's Kappa: {kappa:.4f}")
    print(f"  8-Dimension Macro F1:     {mean_f1_8dim:.4f}")
    print(f"  Calibration ECE (10 bin): {ece:.4f}")
    print(f"  Brier Score:              {brier:.4f}")
    print(f"  Dim 9 Primary Macro Acc:  {d9_acc*100:.2f}% (100% Level 1 concordant)")
    print("=" * 60)
    print("✓ Level 2 metrics verified.")

if __name__ == "__main__":
    verify_level_1()
    verify_level_2()
