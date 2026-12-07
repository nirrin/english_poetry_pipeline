# Common-panel execution findings

The frozen v2.2 Qwen run attempted all 120 locked cases. It produced 110 valid model-proposal records and 10 quarantined records (91.7% valid, 8.3% quarantined). Quarantines remain in all denominators. Each family had 40 selected cases.

| Family | Direct lexical | Ambiguous only | Model only | Neither | Valid | Quarantined |
|---|---:|---:|---:|---:|---:|---:|
| Bells | 14/16 | 8/8 | 5/8 | 8/8 | 35/40 | 5/40 |
| Birds | 14/16 | 8/8 | 8/8 | 8/8 | 38/40 | 2/40 |
| Flowers | 15/16 | 8/8 | 7/8 | 7/8 | 37/40 | 3/40 |

The paired avian bridge attempted all 20 locked cases: 19 valid and one quarantined (95% valid). See `../04_avian_bridge/avian_bridge_findings.md` for its old/new presence distribution.

These are execution and deterministic-admission outcomes, not motif-detection accuracy, interpretive quality, prevalence, or reader agreement. Human review has not occurred. Review the case-level status, annotation, and evidence outputs before making any substantive claim.
