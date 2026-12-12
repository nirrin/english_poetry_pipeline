# Stylometric Metrics Handbook

**Companion methods note for _Where Motifs Gather_**
**Scope:** required structural controls in Proposal §7.3, with focused technical definitions for stanza classification and refrain-sensitive character bigram parallelism. This file records the operational methods needed by the proposal; its thresholds are development settings pending R1 validation.

## Topic 1. Theoretical orientation

The formal measures connect poetic organization with contextual literary interpretation. Stanza structure and line length provide controls for comparisons across poems. Repetition measures describe textual recurrence while preserving the possibility that a repeated refrain changes or deepens meaning. The methodological precedents include **Pérez Pozo et al. (2022)** for stanza classification and **Janicki, Kallio, & Sarv (2023)** for repeated textual structures.

## 1.7 Character Bigram Parallelism Ratio

**Purpose.** Identify exact or near-parallel lines and refrain-like repetition within a poem, separately for whole-poem lines and motif-bearing lines. Use this measure to describe formal recurrence and to test whether motif occurrences are concentrated in repeated language.

**Operational procedure.** Normalize line text consistently (Unicode normalization, case folding, and whitespace normalization; preserve a copy of the original line). Represent each line by its character bigrams and compare eligible line pairs with cosine similarity. For the proposal's development rule, group a pair as near-parallel when cosine distance (d_{cos}<0.30); exact repetitions are grouped independently. Report the number and proportion of motif-bearing lines in repeated groups, the corresponding whole-poem measure, pair coverage, and sensitivity to the threshold. Avoid unbounded all-pairs comparisons in very long poems; any indexing or candidate-pair restriction must be reported.

The Finnic written oral folk-poetry study is a **cross-linguistic methodological precedent** adapted to English verse, not direct empirical validation. The threshold (d_{cos}<0.30) is a **development parameter requiring validation** in R1. Formal repetition must be distinguished from repeated or developing literary meaning: grouping lines describes textual form and does not establish that their symbolic functions are identical.

**Scholarly citation.** Janicki, M., Kallio, K., & Sarv, M. (2023). Digital Scholarship in the Humanities, 38(1), 180–194. https://doi.org/10.1093/llc/fqac034

## 1.8 Strophic Form Classification

**Purpose.** Record stanzaic architecture as a formal control and support sensitivity analysis. Preserve source lineation and stanza breaks. Record stanza-length sequence, stanza count, mean line length, line count, and whether the poem is stanzaic, irregular, or undivided. Flag uncertain or reconstructed layout. Four-line segmentation is a fallback analytical aid only and must not be presented as original stanza structure.

Pérez Pozo et al.'s Spanish stanza classification is a **cross-linguistic methodological precedent** adapted to English verse, rather than direct validation for this corpus. Classification labels are descriptive and do not automatically establish genre or poetic form. R1 checks layout and classification decisions against the reviewed sample.

**Scholarly citation.** Pérez Pozo, Á., de la Rosa, J., Ros, S., González-Blanco, E., Hernández, L., & De Sisto, M. (2022). Journal of the Association for Information Science and Technology, 73(2), 258–267. https://doi.org/10.1002/asi.24532

## Required reporting

Report raw motif-bearing segments, exact repetitions, near-parallel groups, whole-poem parallelism, motif-bearing parallelism, and repetition-adjusted textual recurrence as distinct quantities. Include denominator, missing line-anchor rate, stanza-layout confidence, and threshold sensitivity. Do not equate recurrence with distinct meaning or treat absent model coverage as zero.

## Focused bibliography

1. Pérez Pozo, Á., de la Rosa, J., Ros, S., González-Blanco, E., Hernández, L., & De Sisto, M. (2022). Journal of the Association for Information Science and Technology, 73(2), 258–267. https://doi.org/10.1002/asi.24532
2. Janicki, M., Kallio, K., & Sarv, M. (2023). Digital Scholarship in the Humanities, 38(1), 180–194. https://doi.org/10.1093/llc/fqac034

This focused companion note does not recreate the unavailable prior full handbook or its unrelated bibliography entries. The two cited entries above are the complete bibliography for the measures covered here.
