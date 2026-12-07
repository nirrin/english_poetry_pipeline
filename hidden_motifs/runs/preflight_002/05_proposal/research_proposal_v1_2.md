# Where Motifs Gather: Bells, Flowers, and Their Thematic Functions in English Poetry, 1798–1929

**Proposal version:** 1.2, final pre-research draft  
**Status:** Ready for academic review; human-validation gate remains open.  
**Primary cases:** bells/chimes and flowers/gardens. Seasons are a separate exploratory family.

## Abstract

This project asks: **How do recurring poetic motifs shift their thematic associations and symbolic functions across 1798–1929, beyond what dominant-topic classifications reveal?** It studies bells and botanical imagery as concrete motif families whose textual presence, extent, and literary function must be distinguished. The design combines independently specified lexical retrieval, exact textual evidence, segment-level localization, existing Two-Tier and HDBSCAN-derived affinity outputs, and D-ETM topic distributions where available. Candidate strings and model scores are not treated as confirmed motifs or calibrated probabilities.

The 12,123-poem corpus yields 989 bell, 3,747 flowers/gardens, and 4,440 seasonal lexical candidate poems. Across the exact-offset analysis segmentation, multi-segment recurrence is 25.2% for bells, 42.9% for flowers/gardens, and 41.5% for seasons. This descriptive result motivates testing extent as an explanatory variable; it does not establish why models detect or miss motifs. A score-blind LLM feasibility sample contains 160 complete poems. Its original audit found 158 schema-valid annotations, 108/147 traceable quotations, 34 nonmatching quotations, five ambiguous quotations, and 11 positive cases without traceable evidence. A bounded repair pass produced a separate 160-case file with 158 schema-valid cases and 97 traceable current evidence spans; two invalid cases remain excluded, and unsupported positives remain quarantined. These are model-development results, not independent validation. The prepared 24-case human review has no completed responses, so the proposal makes no human-agreement or literary-reliability claim.

Historical interpretation will rely on sourced first-publication dates for the selected text/version, with composition dates recorded separately. The contribution is a corpus-specific, span-grounded investigation of how motif extent and motif–theme/function relationships may change, together with a transparent assessment of what topic-model signals can and cannot establish.

## 1. Motivation and research problem

A motif may be present but incidental, recur across a poem without carrying one stable theme, or acquire different functions in different passages and periods. Whole-poem topic labels and high semantic affinity can point to related subject matter, but they cannot by themselves show that a particular image carries a symbolic function. Conversely, an image may be textually central while remaining below a model’s dominant-topic threshold. The project therefore separates three questions: whether a motif occurs, where and how extensively it occurs, and whether the surrounding text supports a thematic or symbolic relationship.

Bells and flowers/gardens make a bounded comparison between acoustic and botanical imagery. Mourning, worship, memory, love, time, transience, and celebration are possible interpretive categories to investigate, not predetermined results. Seasonal imagery, especially spring, is kept separate because its vocabulary, senses, and historical uses differ from botanical imagery.

## 2. Research questions

1. How often do bell and flower/garden lexical candidates constitute meaningful motif occurrences rather than incidental or ambiguous word matches?
2. How do presence, expression, extent, and significance differ between the two motif families?
3. Do localized and recurring motif occurrences differ in retrieval by dominant-topic assignments, centroid affinities, or D-ETM context after accounting for length, segment count, author, lexical ambiguity, and form?
4. Which themes and symbolic functions are supported by exact textual evidence, and how often is the relationship direct, contextual, incidental, absent, or uncertain?
5. Among independently verified motif-positive poems, do thematic associations or symbolic functions change across sourced historical periods beyond changes in motif/theme prevalence and author composition?

## 3. Conceptual distinctions

- **Lexical candidate:** A versioned lexicon finds a word or phrase in the canonical poem body. It is a retrieval event, not a literary judgment.
- **Motif presence:** The complete poem supports the defined bell or botanical image, literally or figuratively. A word-form false positive does not count.
- **Extent:** `Localized` means evidence concentrated in one passage; `Recurring` means separate passages support recurrence; `Pervasive` means sustained presence across much of the poem. Multiple words in one passage do not establish recurrence. A segment fraction of one in a one-segment poem is not literary evidence of pervasiveness.
- **Theme:** A broader concern independently identified from the poem, not inferred from the candidate word or model topic.
- **Symbolic function:** A context-supported role played by the motif, such as marking mourning, time, worship, memory, or transience. These labels remain open and may be multiple or uncertain.
- **Motif–theme relationship:** `Direct`, `Contextual`, `Incidental`, `None`, or `Uncertain`. Theme co-presence alone does not establish a link.
- **Model signal:** A category or score from an existing model. Two-Tier primary assignments, HDBSCAN-derived centroid cosine affinities, and D-ETM posteriors have different meanings, populations, and scales; they are not interchangeable probabilities.

## 4. Corpus and evidence base

The working corpus has 12,123 canonical poems, 89 author labels, and operational dates from 1798–1929. The texts derive from a Gutenberg-based collection; author labels may represent coauthors or collection-level attribution, and corpus inclusion does not imply representativeness of all English-language poetry. Duplicate handling, text version, and inclusion rules will be documented from the canonical manifest before inferential analysis.

Current independent lexical candidate totals are 989 bells, 3,747 flowers/gardens, and 4,440 seasons. The analysis segmentation contains 103,830 non-overlapping, exact-offset blocks. It is distinct from the 91,235 upstream modeling chunks; source offsets are unavailable for 13,751 model chunks. Localization results therefore use analysis segments, and claims about the original model segment’s local evidence will be limited to chunks whose source mapping is verified.

The current D-ETM export contains 9,543 poem profiles, leaving 2,580 canonical poems without a profile. D-ETM is a complementary broad thematic lens on the matched subset, not a complete-corpus concrete-motif detector. Missing profiles remain missing and are not filled with zero probabilities. Affinity columns are HDBSCAN-derived final-facet centroid cosine scores, not posterior probabilities. No cross-model probability normalization is proposed.

## 5. Preliminary feasibility findings

| Measure | Bells | Flowers/gardens | Seasonal (exploratory) |
|---|---:|---:|---:|
| Lexical candidate poems | 989 | 3,747 | 4,440 |
| Multi-segment recurrence | 25.2% (249) | 42.9% (1,606) | 41.5% (1,843) |
| Single-passage candidates | 74.8% (740) | 57.1% (2,141) | 58.5% (2,597) |
| Median segment coverage | 0.125 | 0.250 | 0.250 |
| Median lexical occurrences per 100 words | 0.317 | 0.743 | 0.699 |

The recurrence ordering remains in length and segment-count strata, but long poems have more opportunity for recurrence and some records are exceptionally long. The family pools also differ in lexicon breadth and facet count. These candidate-level patterns support a controlled test of extent; they do not show a causal localization effect or establish that the candidates are motifs.

The score columns are highly redundant (mean off-diagonal poem-affinity correlation 0.6966). At matched per-facet coverage, F53×F42 joint selections vary from 216 raw to 48 background-subtracted, 6 within-poem z-score, 216 percentile, and 25 residual; F46×F45 gives 212, 37, 6, 212, and 13. These are ranking-sensitivity results, not accuracy comparisons. The predeclared 12-pair author sensitivity analysis is in the accompanying readiness artifacts. No centroid-vector artifact was available for a separate geometric audit.

## 6. Literature and contribution

Prior work already treats poetic motifs and themes computationally, tracks diachronic tropes, studies segmentation effects, and applies language models to poetry themes. Navarro-Colorado’s work directly distinguishes motifs and themes in poetic topic modeling. Haider and Eger show that computational study of changing poetic tropes is not new in itself. GOLEM demonstrates the need to distinguish motif-bearing uses from referential, eponymic, or unrelated string matches and reports nontrivial human annotation challenges. Fujita makes segmentation scale a substantive analysis choice. Choi and Ichien et al. are relevant adjacent work on automated poetry themes and LLM-supported literary interpretation. The evidence matrix records review depth and limits; some sources were examined at abstract/metadata level rather than in full text. The review is focused, not systematic, and cannot establish priority.

The project will not claim novelty for motif detection, trope diachrony, topic modeling of poetry, or LLM interpretation generally. Its provisional contribution is a corpus-specific combination of independently retrieved concrete imagery, exact-span localization, explicit separation of presence/extent/function, comparison with existing model signals, and a human-checked account of model limits. A focused reference list and evidence matrix accompany this proposal.

## 7. Hypotheses and estimands

These are future research hypotheses; no pre-research output confirms them.

- **H1 — Hidden motifs:** Among independently verified motif-positive poems, estimate the share not captured by dominant-topic classification. Report hard HDBSCAN, Two-Tier primary assignments, and affinity thresholds separately.
- **H2 — Localization:** Bells and flowers differ in verified extent after controls for poem length, segment count, form, author, and ambiguity; direction remains open. Separately test whether extent predicts model retrieval on comparable populations.
- **H3 — Thematic association:** Some verified motif–theme links remain associated after controls for general semantic affinity; mere co-presence is not a link.
- **H4 — Symbolic transformation (primary literary hypothesis):** The distribution of context-supported symbolic functions conditional on motif presence changes over time, after accounting for author composition and relevant covariates.
- **H5 — Method complementarity:** Combined independent retrieval streams improve held-out retrieval or interpretation over any one stream at a matched review budget or candidate coverage. Evaluate retrieval and interpretive reliability separately.

Three outcomes remain distinct:

1. **Prevalence:** `P(motif present | period)` in a dated comparison population.
2. **Thematic association:** `P(theme present | motif present, period)`, allowing multiple themes and separating direct/contextual links from co-presence.
3. **Symbolic function:** `P(function supported | motif present, period)`, with uncertain and unknown outcomes reported separately; multi-label function rates need not sum to one.

For later historical analysis, use sourced first-publication year as the primary observable date, keep composition year separate, and preserve version uncertainty. Consider author-balanced estimates and author-clustered uncertainty. A future logistic model can estimate a function outcome among verified motif-positive cases; a motif-by-time interaction can compare theme associations with non-motif poems. These analyses require adequate sourced coverage and belong to the research phase, not this feasibility report.

## 8. Research design

### 8.1 Independent retrieval and evidence

Freeze lexicon versions, direct/ambiguous tiers, case definitions, poem IDs, text hashes, segmentation version, and date source. Store occurrence spans and one poem-family case separately so repeated hits do not inflate prevalence. Keep candidate terms and false-positive senses visible. Do not seed motif retrieval with hypothesized symbolic vocabulary.

### 8.2 Contextual annotation and validation

The archived 160-case LLM sample is a stratified development set, not a probability sample. The repair process preserved original predictions, checked quotes against exact analysis segments, and separated structural validity, traceability, and provisional model interpretation. Final model evidence is fully traceable, but traceability is not proof of motif relevance. Two schema-invalid cases are excluded. Long-prompt cases and unsupported positives are explicitly quarantined.

Before any independent literary claim, a reader will annotate the existing 24-case blind sample using the frozen codebook and clarification addendum. The hidden stratum key and model outputs remain concealed until labels are saved and hashed. A second reader should independently annotate a predeclared subset of 8–12 cases balanced by family. Report presence agreement, coverage, confusion counts, uncertain/invalid cases, and dimension-specific disagreements; do not set a universal kappa pass threshold. The 24-case sample is too enriched and small to estimate corpus precision/recall. If presence is usable but symbolic-function agreement is weak, use automation only to retrieve and select evidence and retain human interpretation of function. If presence is unreliable, narrow to independently verified passages.

### 8.3 Model comparison

Compare independent evidence with Two-Tier primary category, hard HDBSCAN assignment, HDBSCAN-derived centroid cosine affinity, and D-ETM posterior context only on available common populations. Keep raw and adjusted cosine representations in parallel, predeclare contrasts, and avoid choosing transformations based on agreement with model-derived labels. For held-out validation, freeze transforms on development authors and test on held-out authors. D-ETM missingness, distinct scales, and model-specific coverage must be reported.

### 8.4 Historical and author controls

The date audit covered 40 poem-family rows and 33 unique poems; confidence was high for six, medium for two, partial for one, and unknown for 24. The full operational date register has no individual composition-year or first-publication-year fields. Two version histories may cross a broad-period boundary. Thus the current bins are exploratory proxies, not verified publication chronology. Source dates for both motif-positive and comparison populations before historical prevalence or conditional-association claims. Preserve year intervals and version flags; do not substitute a later collection year for first publication.

Early-period leading-author shares approach one half in several lexical candidate families. Author composition, length, form, segment count, lexical ambiguity, and date uncertainty are substantive controls. The two principal motif families are compared separately; seasonal imagery remains exploratory. Use matched or stratified comparisons where common support permits and report exclusions and denominators.

## 9. Limitations and scope

- No human annotations have yet been completed; model outputs are provisional and no agreement statistic is available.
- The clarified addendum differs from the original model instructions; the repair is not a held-out evaluation.
- Exact quote location does not establish motif relevance, thematic relation, or historical symbolism.
- Dates are incompletely sourced, author counts are uneven, and historical text versions may be composite.
- Lexicon breadth, short lyrics, long narratives, and segment definitions affect recurrence.
- Topic-model affinities can reflect broad semantic similarity and are not probabilities.
- 13,751 model chunks lack exact source offsets; only the separate analysis segmentation currently supports full-corpus locality.
- The focused literature scan does not establish priority.

No HDBSCAN/BERTopic/D-ETM retraining, corpus expansion, full annotation, final threshold tuning, comprehensive dating, formal historical significance testing, or motif–theme network construction is in scope before the research phase.

## 10. Research-phase sequence and deliverables

1. Complete and lock the 24-case blind review; add an independent second reader on the predetermined subset if possible.
2. Review presence, extent, function, and evidence disagreements; decide whether to limit claims to evidence selection or independently verified passages.
3. Source first-publication dates and exact versions for the subset planned for historical estimates.
4. Pre-register primary motif contrasts, outcomes, controls, period bins, missingness handling, author-held-out split, and multiple-testing plan.
5. Run the larger annotation and held-out retrieval study only after the pilot’s construct and evidence rules are stable.
6. Conduct historical analysis and close reading after data eligibility is frozen.

The work is a proposal, not a claim that historical hypotheses have been proven. Poor pilot agreement would narrow the method rather than trigger indefinite model repair.

## Selected references

- Navarro-Colorado, Borja. “On Poetic Topic Modeling: Extracting Themes and Motifs From a Corpus of Spanish Poetry.” *Frontiers in Digital Humanities*, 2018. https://doi.org/10.3389/fdigh.2018.00015
- Haider, Thomas, and Steffen Eger. “Semantic Change and Emerging Tropes in a Large Corpus of New High German Poetry.” 2019. https://aclanthology.org/W19-4727/
- Yarlott, W. Victor, et al. “GOLEM: GOld Standard for Learning and Evaluation of Motifs.” LREC-COLING, 2024, 7801–7813. https://aclanthology.org/2024.lrec-main.689/
- Fujita, Yuki. “On Segment Size in Poetry Analysis Using the Latent Dirichlet Allocation Method.” *Japanese Journal of Digital Humanities*, 2022. https://doi.org/10.24576/jadh.3.1_3
- Choi, “Computational Thematic Analysis of Poetry via Bimodal Large Language Models.” ASIS&T, 2023. https://doi.org/10.1002/pra2.812
- Ichien, et al. LLM literary metaphor interpretation study. *Metaphor and Symbol*, 2024. https://doi.org/10.1080/10926488.2024.2380348
- Jockers, Matthew, and David Mimno. “Significant Themes in 19th-Century Literature.” *Poetics*, 2013. https://doi.org/10.1016/j.poetic.2013.08.005

See `../05_literature/literature_evidence_matrix.csv`, `../05_literature/literature_matrix.csv`, and `../05_literature/bibliography.md` for review scope, source limits, and additional references.
