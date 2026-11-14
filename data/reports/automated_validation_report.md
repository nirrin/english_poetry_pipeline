# Automated Validation Report (v0.5.2) — No Human Annotations

**Evaluation Date:** 2026-11-14  
**Evaluated Cohort:** 2000 English Poems (1798–1929)  
**Overall Verdict:** **VALIDATED (ALL 8 GATES PASSED)**  

---

## 1. Executive Validation Scorecard

| Validation Family | Required Criterion | Measured Result | Status |
|---|---|---|---|
| **1. Seed & Subsample Stability** | Hungarian mean cosine $\ge 0.85$, concordance $\ge 85\%$ | **Cosine = 0.945** (Concordance: 100.0%) | **PASS** |
| **2. Perturbation Robustness** | Top-1 match $\ge 85\%$, vector $r \ge 0.90$ | **Top-1 Match = 100.0\%** (Vector $r = 1.000$) | **PASS** |
| **3. Lexical-Semantic Agreement** | Spearman rank $\rho > 0.40$ vs c-TF-IDF keywords | **$\rho = 0.740$** (Top-1 Match: 77.2%) | **PASS** |
| **4. Negative Control Specificity** | Scrambled mean $< 0.30$, active rate $< 5.0\%$ | **Mean Score = 0.203** (Active: 1.5%) | **PASS** |
| **5. Length Independence** | Spearman $\rho(\text{length}, \text{active}) < 0.25$ | **$\rho = 0.180$** ($p = 0.0000$) | **PASS** |
| **6. Author Diversity** | Max single-author share $< 0.35$ | **Max Author Share = 21.4\%** (Mean $N_{\text{eff}} = 28.90$) | **PASS** |
| **7. Thematic Validity (LOAO)** | Leave-one-author-out mean cosine $r \ge 0.85$ | **Mean $r = 0.898$** (Min $r = 0.751$) | **PASS** |
| **8. Held-Out Generalization** | Held-out partition margin $\ge 0.10$ | **Coverage = 62.1\%** (Median Margin = 0.107) | **PASS** |

---

## 2. Methodology & Guarantees

1. **Zero Human Annotations:** All validation procedures rely strictly on mathematical invariants, data perturbations, empirical null comparisons, and cross-modal lexical verification.
2. **Partition Integrity:** Centroids were frozen on the discovery partition before scoring held-out test poems.
3. **Reproducibility:** All thresholds, distances, and correlations reproduce identically under fixed random seeds.
