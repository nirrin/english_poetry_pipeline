# Additional motif feasibility study: results

## Scope and status

This is a development and selection study, not a confirmatory historical analysis. The canonical corpus contains 12,123 poem IDs, 89 author labels, and operational years 1798–1929. Source ID sets matched across canonical texts, the frozen model export and date register. The 103,830 exact-offset segments had zero text mismatches, overlaps, or non-whitespace gaps; 1,731 poems use line-four fallback segmentation. Period bins are 1798–1839, 1840–1869, 1870–1899, and 1900–1929. They are operational-date groups, not verified first-publication periods.

Lexicon v1.0 was frozen before pilot selection. The expanded screen produced 73,793 exact lexical hit spans. All spans match their canonical text slices. The new bell and flower candidate poem IDs and all hit spans exactly match the archived sets (Jaccard 1.0; no IDs or spans added or removed). The original 18 synthetic checks passed. No model was retrained.

## Seven-family comparison

Candidate counts, author concentration, recurrence, model overlap, matched-budget selections and the contextual-pilot status are reported below. A and B affinity overlaps are descriptive intersections, not precision/recall or literary validity. “Direct” means a more specific lexical candidate tier; it is not a positive motif judgment.

| Family | Status | Candidates by period | Direct candidates (share) | Ambiguous-only candidates (share) | Max leading-author share | Recurrence: all / restricted / direct-only | Lexical overlap: primary / hard / weighted .65 / max .65 | Matched K: weighted / max / adjusted | Pilot |
|---|---|---|---|---|---:|---|---|---|---|
| bells | reference | 264/245/253/227 | 197/218/231/209 (74.6%/89.0%/91.3%/92.1%) | 67/27/22/18 (25.4%/11.0%/8.7%/7.9%) | 48.1% | 249/989 (25.2%) / 236/849 (27.8%) / 115/669 (17.2%) | 60/989 (6.1%) / 44/989 (4.4%) / 9/989 (0.9%) / 170/989 (17.2%) | K=31: 9/29/28 | not run for reference family |
| flowers | reference | 829/835/916/1167 | 655/614/662/857 (79.0%/73.5%/72.3%/73.4%) | 174/221/254/310 (21.0%/26.5%/27.7%/26.6%) | 48.3% | 1606/3747 (42.9%) / 1420/2765 (51.4%) / 376/1451 (25.9%) | 466/3747 (12.4%) / 626/3747 (16.7%) / 294/3747 (7.8%) / 1335/3747 (35.6%) | K=464: 294/405/367 | not run for reference family |
| birds | candidate | 703/704/840/1026 | 507/526/589/672 (72.1%/74.7%/70.1%/65.5%) | 196/178/251/354 (27.9%/25.3%/29.9%/34.5%) | 43.7% | 1203/3273 (36.8%) / 1031/2271 (45.4%) / 244/1169 (20.9%) | 186/3273 (5.7%) / 215/3273 (6.6%) / 78/3273 (2.4%) / 638/3273 (19.5%) | K=91: 78/91/88 | LLM present 19/20 schema-valid; humans 0 |
| ghosts | candidate | 907/653/740/1029 | 154/216/206/288 (17.0%/33.1%/27.8%/28.0%) | 753/437/534/741 (83.0%/66.9%/72.2%/72.0%) | 49.5% | 1274/3329 (38.3%) / 493/863 (57.1%) / 52/357 (14.6%) | 73/3329 (2.2%) / 56/3329 (1.7%) / 18/3329 (0.5%) / 314/3329 (9.4%) | K=35: 18/29/10 | LLM present 16/19 schema-valid; humans 0 |
| rivers | candidate | 903/700/794/1152 | 293/287/299/385 (32.4%/41.0%/37.7%/33.4%) | 610/413/495/767 (67.6%/59.0%/62.3%/66.6%) | 46.2% | 1387/3549 (39.1%) / 747/1259 (59.3%) / 90/505 (17.8%) | 101/3549 (2.8%) / 120/3549 (3.4%) / 95/3549 (2.7%) / 676/3549 (19.0%) | K=147: 95/136/109 | LLM present 19/20 schema-valid; humans 0 |
| maritime | candidate | 863/844/996/1170 | 548/638/725/795 (63.5%/75.6%/72.8%/67.9%) | 315/206/271/375 (36.5%/24.4%/27.2%/32.1%) | 45.5% | 1745/3873 (45.1%) / 1492/2682 (55.6%) / 207/1055 (19.6%) | 421/3873 (10.9%) / 479/3873 (12.4%) / 55/3873 (1.4%) / 561/3873 (14.5%) | K=56: 55/56/56 | LLM present 16/19 schema-valid; humans 0 |
| celestial | candidate | 839/788/867/1245 | 360/305/372/578 (42.9%/38.7%/42.9%/46.4%) | 479/483/495/667 (57.1%/61.3%/57.1%/53.6%) | 43.0% | 1415/3739 (37.8%) / 885/1607 (55.1%) / 138/680 (20.3%) | 226/3739 (6.0%) / 152/3739 (4.1%) / 92/3739 (2.5%) / 772/3739 (20.6%) | K=124: 92/118/96 | LLM present 20/20 schema-valid; humans 0 |

The original frozen bell/flower recurrence baselines were reproduced exactly: bells 249/989 (25.18%) and flowers 1,606/3,747 (42.86%) across candidate poems; among multi-segment candidates with a direct-tier hit, bells 236/849 (27.80%) and flowers 1,420/2,765 (51.36%). The stricter direct-hit-only recurrence rates are separately reported in `localization_summary.csv`; direct-positive candidates can still include ambiguous spans.

The previous seasonal candidate count of 4,440 remains a separate optional reference and was not rescanned under this expansion lexicon. Candidate families can overlap.

## Findings and interpretation

All five added families meet the plan’s pragmatic period-count and author-breadth flags. Their candidate sets vary substantially in ambiguity. Birds and maritime have the highest direct-tier proportions (about 70% each); ghosts has the lowest (26.0%). Candidate recurrence is highest for maritime (45.1%) and lowest for birds (36.8%); extent is not literary importance. Author labels are operational and may combine persons or collection-level attribution.

At equal top-K budget, maximum-affinity and background-adjusted rankings select different lexical candidate intersections from weighted-mean rankings. This is ranking sensitivity, not evidence that any ranking is more accurate. Raw affinity scores are not probabilities. D-ETM availability is incomplete and is summarized by candidate family without zero imputation.

The 100-case context pilot used local Llama 3 8B because the plan’s preferred Qwen2.5 14B model was absent. The model outputs are candidate interpretations only. Quote traceability verifies wording, not motif relevance or function support. The 20-case blind human review packet is ready; human labels are not yet available. No by-stratum prediction comparison, human agreement, motif accuracy, or independently supported function count is claimed. The key remains separate until labels are locked.

## Selection

The provisional recommendation is to add **birds** as one bounded comparative case, conditional on the 20-case human review. Keep **ghosts** as an optional narrower alternative. Defer rivers and maritime, and split the celestial family before reconsidering it. The full rationale and conditions are in `06_selection/motif_selection_decision.md`. If human review does not support the bird boundary, retain the original bells-and-flowers scope.

## Important limitations

- Counts represent lexical retrieval under one frozen v1.0 lexicon; they are not motif prevalence.
- The lexical sample is tied to the current canonical text and segmentation. Family-specific terms remain polysemous.
- Operational years do not establish first publication of a particular text version. No full-corpus dating or historical significance tests were performed.
- Llama predictions are not independent human judgments. One 6,045-word case exceeded the predeclared 5,600-word pilot cap; any run errors are listed in the pilot artifacts.
- Model overlap is not accuracy. No semantic retriever, model retraining, full annotation, or proposal rewrite was performed.
- The blind allocation key and case-ID crosswalk are excluded from the review ZIP because human labels are not locked; they remain separate in the workspace.

## Reproducibility

See `00_baseline/input_manifest.json` for input SHA-256 values and M0 checks, `01_lexicon` for both lexicon versions/tests, and `scripts` for the executed scan, summary, sample, and pilot workflows. `manifest.json` hashes every file in the review package except itself.
