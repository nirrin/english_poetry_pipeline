# Where Motifs Gather: Bells, Flowers, and Their Thematic Functions in English Poetry, 1798–1929

## Abstract

How do recurring poetic motifs shift their thematic associations and symbolic functions across 1798–1929, beyond what dominant-topic classifications reveal? This project investigates bells and flowers/gardens in a Project Gutenberg-based collection of 12,123 English-language poem records. It asks whether these images are present in context, how extensively they occur, which themes they support, and what functions they perform. Lexical matches and model outputs will be treated as candidate-generating evidence, not as literary judgments. The study will connect exact, source-verified passages to blinded contextual review, independent human validation, matched comparisons with existing topic assignments and affinities, and close readings of representative and disconfirming cases.

Preliminary retrieval identified 989 bell, 3,747 flowers/gardens, and 4,440 seasonal candidate poems; these are overlapping lexical candidate sets, not validated motif positives. Multi-segment recurrence among candidates was 25.2%, 42.9%, and 41.5%, respectively. Existing annotation and quote audits establish technical feasibility but provide no independent human validation. The first research phase will therefore complete a 24-case blind review and assess construct usability before any performance or confirmatory claim. Historical analysis will use sourced first-publication dates for the relevant text version, with composition and collection dates kept separate. The central hypothesis—that symbolic-function distributions change over time conditional on motif presence—will be tested only if independent interpretation, date coverage, and period comparability are adequate. Otherwise, the study will narrow to supported passages and explicitly exploratory contextual analysis. Its contribution is a span-grounded account of motif presence, extent, theme relations, and function, integrating distant reading with close reading while making uncertainty and alternative interpretations visible.

## 1. Research problem and significance

A motif can be present in a poem without being central to it; repeated imagery can perform different functions in different passages; and a model may assign a poem to a dominant topic without identifying the image that matters to a literary interpretation. Conversely, a motif may shape a poem while remaining outside its dominant classification. Whole-poem categories and semantic similarity are useful for organizing large collections, but neither alone establishes that an image occurs in a meaningful sense or that it performs a particular symbolic role.

This project studies bells/chimes and flowers/gardens as a bounded comparison between acoustic and botanical or spatial imagery. It asks how motif evidence relates to poem-level themes and how those relationships may vary historically. Mourning, worship, memory, love, time, transience, and celebration are possible readings to investigate, not labels assumed in advance. Flowers and gardens will remain one broad retrieval family for continuity with existing counts, while the research annotation will distinguish botanical-flower imagery from garden-as-setting where the evidence permits. Seasonal imagery will remain a separate optional exploratory family.

The project combines distant reading—the systematic comparison of patterns across many texts—with close reading of exact passages (Moretti 2000; Jockers 2013). Computational signals will help organize candidate cases and comparisons; contextual evidence and independent interpretation will determine what can be said about motif presence and function. This distinction matters because quote traceability, motif relevance, theme co-presence, and symbolic interpretation are separate claims.

## 2. Research questions and hypotheses

The central question is: **How do recurring poetic motifs shift their thematic associations and symbolic functions across 1798–1929, beyond what dominant-topic classifications reveal?**

The study addresses five linked questions:

1. Among lexical and semantic candidates, how often does contextual review support a meaningful bell or flower/garden motif rather than an incidental, ambiguous, or false match?
2. How do presence and extent differ between the two families, and how are these measures associated with dominant-topic detection?
3. Which themes are independently identifiable, and when does the poem provide evidence that a motif is directly or contextually related to a theme rather than merely co-present with it?
4. Among independently supported motif-positive cases, do the distributions of context-supported symbolic functions change across adequately sourced historical periods?
5. At matched review cost or candidate coverage, do independent retrieval streams add useful cases beyond any single stream?

The hypotheses are prospective and have not been confirmed by existing outputs:

- **H1 — Hidden motifs:** A measurable share of independently verified motif-positive poems will lack the corresponding dominant-topic assignment. Two-Tier primary assignments, hard HDBSCAN assignments, and affinity-based selections will be reported separately.
- **H2 — Localization:** Verified extent will differ between bells and flowers/gardens, and extent will be associated with model detection after adjustment for length, segment count, form where known, author, ambiguity, and other prespecified covariates. The direction is open.
- **H3 — Thematic relationships:** Some independently supported motif–theme links will be distinguishable from simple co-presence and general semantic affinity. A model score alone will not establish a link.
- **H4 — Symbolic transformation (primary literary hypothesis):** The distribution of context-supported symbolic functions, conditional on motif presence, will vary across time after accounting for author composition and relevant covariates. The hypothesis is non-directional unless a specific direction is justified and registered before confirmatory analysis.
- **H5 — Retrieval complementarity:** A combination of independently defined retrieval streams will yield additional independently supported candidates at a fixed review budget or coverage, evaluated on held-out authors.

These hypotheses concern three distinct estimands: motif prevalence by period; theme presence or motif–theme relation conditional on motif presence; and symbolic-function support conditional on motif presence. Theme and function labels may be multi-valued, so their marginal rates need not sum to one. Occurrence-level rates will not be mixed with poem-family rates.

## 3. Conceptual framework

The analysis follows an evidence chain:

**candidate string or model signal → verified passage → poem–family presence and extent → independently identified theme → context-supported function or relationship → eligible historical comparison.**

A lexical candidate is a versioned word or phrase match and may be false or ambiguous. A motif occurrence is a contextually admissible reference tied to an exact canonical-text span. Motif presence is assessed once per poem and family. Extent combines numeric measures—such as segment coverage and recurrence across separate segments—with a distinct interpretive label: localized, recurring, or pervasive. Multiple words within one passage do not establish recurrence, and a single-segment poem cannot be called pervasive from a mechanically complete segment fraction alone.

A theme is a broader concern identified independently of the candidate terms and model outputs. A symbolic function is a context-supported role performed by an occurrence, potentially with more than one plausible interpretation. A motif–theme relationship may be direct, contextual, incidental, none, or uncertain; co-presence by itself is not a relationship. Alternative readings and uncertainty will be retained rather than forced into a single interpretation.

## 4. Corpus and preliminary evidence

The working collection contains 12,123 canonical poem records and 89 author labels, with operational dates spanning 1798–1929. It is English-language and Project Gutenberg-based, with additional imported author collections; this does not imply England-only authorship or representativeness of all English-language poetry. The exact inclusion, edition, version, and deduplication rules for this particular collection have not yet been consolidated. They will be reconstructed from the canonical manifest before the research population is frozen. Existing records and counts from other corpus builds will not be substituted.

Independent lexical retrieval identified 989 bell, 3,747 flowers/gardens, and 4,440 seasonal poem-family candidates. These families can overlap. Among all lexical candidates, multi-segment recurrence in the separate exact-offset analysis segmentation was 25.2% for bells, 42.9% for flowers/gardens, and 41.5% for seasons. Among multi-segment candidates with at least one direct-tier match, recurrence was 236/849 (27.8%), 1,420/2,765 (51.36%), and 1,134/2,073 (54.7%). Direct-tier restriction does not remove every ambiguous occurrence. These are descriptive lexical-candidate statistics, not validated motif rates or causal evidence about model performance.

The analysis segmentation contains 103,830 exact-offset blocks and differs from the upstream 91,235 modeling chunks. Of those model chunks, 77,484 map exactly and 13,751 do not. Full-corpus localization will use the analysis segmentation; local comparisons to model chunks will be restricted to verified mappings or a transparently validated reconstruction.

Existing HDBSCAN-derived centroid cosine affinities are similarities, not calibrated probabilities. Weighted-mean affinity at the existing 0.65 threshold overlaps 9/989 bell and 294/3,747 flower/garden candidates; maximum-affinity overlap is 170/989 and 1,335/3,747. These are set intersections with different coverage, not precision, recall, or evidence that one pooling rule is superior. The mean pairwise correlation across 59 raw poem-affinity columns is 0.6966. At matched marginal counts, the F53×F42 joint selection contains 216 cases under raw affinity, 48 under background-subtracted affinity, and 25 under residual affinity. This indicates ranking sensitivity, not an accuracy comparison.

The D-ETM export contains profiles for 9,543/12,123 poems (78.7%); 2,580 profiles are missing. D-ETM will be used as complementary time-sensitive thematic context on matched subsets, never as a concrete motif detector or with missing profiles imputed as zero. A stratified development annotation set contains 160 distinct poem IDs and text hashes. In its active model-assisted labels, 158 cases are schema-valid (62 Present, 95 Absent, one Uncertain; two invalid); 52 of 62 model-positive cases have at least one traceable quotation and ten remain unsupported or quarantined. A repaired evidence file contains 97 traceable retained spans. These are model outputs and provenance checks, not human judgments.

A separate audit located 45 of 48 Stage A candidate quotations across 19 poem–family cases: 14 were originally exact and 31 were recovered through whitespace-only normalization; three remain unresolved. The 31 recoveries affect 14 cases, which together contain 34 located quotations. This audit did not update Stage B interpretations or the active 97-span evidence set. The existing 24-case blind human review is uncompleted (0/24). A targeted date audit found unknown confidence for 24 of 33 unique poems; it is not a date-accuracy estimate. Full claim provenance and corrections are maintained in the accompanying evidence register.

## 5. Literature and contribution

Computational work has already examined poetic topics and motifs, diachronic tropes, poem segmentation, automated thematic analysis, and language-model interpretation. Navarro-Colorado (2018) explicitly addresses themes and motifs in poetic topic modeling. Haider and Eger (2019) study semantic change and emerging tropes in German poetry, while the GOLEM resource addresses annotation and evaluation of motifs (Yarlott et al. 2024). Fujita (2022) makes segment size an explicit methodological concern. These works establish that motif detection, computational diachrony, and poetry topic modeling are not novel in themselves.

The focused review also identifies relevant, but geographically or generically adjacent, discussions of bell and floral imagery. Boutin’s study of bells concerns nineteenth-century French poetry, and Parton’s study concerns flowers in Clara Schumann’s German Lieder; they are comparative precedents, not evidence about the English-language target corpus. The review is focused rather than systematic, and some sources were examined at abstract or metadata level. No priority claim is made.

The proposed contribution is narrower: a corpus-specific, exact-span account of bell and flower/garden presence, extent, theme relations, and context-supported functions over time, evaluated alongside existing model signals and interpreted through close reading. It will document how candidate retrieval and model scores relate to independently reviewed passages while preserving uncertainty, disagreement, and counterexamples. If validation or dating proves inadequate, the contribution will be correspondingly narrowed to supported passages and exploratory analysis.

## 6. Methodology

### 6.1 Freeze the population and retrieval design

Before sampling or inference, reconstruct corpus eligibility, source and version provenance, and deduplication rules for the 12,123 records. Freeze canonical poem IDs, text hashes, lexicon versions, direct and ambiguous tiers, family definitions, segmentation, and date fields. Preserve occurrence-level spans and separate them from poem-by-family cases. Keep botanical flowers and garden settings as proposed annotation subtypes, while retaining the existing broad retrieval family and counts.

Candidate generation will combine independently specified lexical retrieval with a future semantic retrieval stream. Model assignments and affinities will be retained as comparison signals, not used to define the reference labels. Candidate overlaps will be preserved. To estimate missed cases, the later reference set will include probability-sampled poems missed by all candidate streams, with known inclusion probabilities. Authors will be separated between development and evaluation where feasible to reduce author leakage. The existing 160-case stratified model-development set and 24-case blind packet are not held-out accuracy samples.

### 6.2 Establish evidence and contextual judgments

The evidence workflow has two stages. Stage A identifies candidate spans and evidence IDs. Deterministic checks will verify schema, quote membership, exact offsets, source hashes, segment identity, and canonical text slices. Whitespace-only recovery is permitted only by re-extracting a unique canonical substring; unresolved cases remain quarantined. Long poems will use a documented evidence-selection and context strategy, and annotation failures will remain missing rather than be labeled Absent.

Stage B evaluates the complete poem and verified passages without model scores, topic assignments, dates, retrieval stratum, or the expected hypothesis. It records motif presence, extent, themes, function, relationship type, supporting and counterevidence spans, alternatives, and uncertainty separately. A quote verifies provenance only; it does not establish relevance or interpretation. Original and repaired predictions will remain distinguishable.

### 6.3 Validate before making performance claims

The first research task is to complete the existing 24-case blind review under the frozen codebook and lock the labels before joining the hidden key or model outputs. A second reader will review a preselected overlap if feasible. The pilot will assess construct usability, disagreement, reviewer time, and resource requirements; it will not estimate corpus-wide accuracy. Before larger claims, a larger author-held-out reference set will be designed using pilot uncertainty and resources, with known inclusion probabilities and missed-by-all controls. Analysis-specific acceptance rules will be agreed before inspecting confirmatory outcomes.

Three validation dimensions will be reported separately: deterministic text traceability; motif presence and extent; and theme/function/link interpretation. Agreement is not a single measure of “literary accuracy.” Model–model consistency is not independent literary validation. If presence is usable but function judgments are not, computational tools may support candidate retrieval while function analysis remains human-supported and qualitative. If no independent reviewer is available, the study will remain exploratory and will make no accuracy or confirmatory H4 claim.

### 6.4 Compare localization and model signals

Localization will use the 103,830 exact-offset analysis blocks. It will report occurrence density, segments containing an occurrence, numeric coverage, recurrence across separate segments, and contextual extent labels. Single-segment poems will be reported separately. Comparisons will account for word count, segment count, form or genre where reliable, author, lexical ambiguity, lexicon breadth, family, and retrieval stratum. An association between extent and model detection will not be described causally.

The Two-Tier primary assignment and hard HDBSCAN assignment will be treated as distinct dominant categories or stages. Centroid cosine affinities will be analyzed as continuous similarities, with raw, maximum/mean pooling, and background-adjusted alternatives kept separate. Transforms will be learned on development authors and evaluated on held-out authors; comparisons will use matched coverage and review cost. D-ETM will be compared only on common poems, with missingness described by author, period, and family. Its topic labels will not be presumed stable through time, and absent profiles will not be zero-filled.

### 6.5 Close reading

Corpus patterns will guide selection of representative passages, apparent transitions, ambiguous or non-motif controls, and counterexamples. Close readings will consider surrounding context and retain multiple plausible interpretations where warranted. The quantitative analysis will help identify contrasts; close reading will qualify, complicate, or reject their interpretation rather than merely illustrate a predetermined label.

## 7. Historical and statistical analysis

For confirmatory historical comparisons, the primary date will be the sourced first publication of the relevant poem version. Composition year, collection publication, and operational corpus year will be recorded separately. Each date will include source, confidence, version, and uncertainty interval. The current bins—1798–1836, 1837–1880, 1881–1900, 1901–1913, and 1914–1929—are provisional and will be confirmed or revised before inference using historical rationale and eligible-case coverage, not observed significance. Decade-level estimates will be used only where counts support them.

Three outcomes will be distinguished: (1) motif prevalence by period among eligible dated poems; (2) theme presence and direct/contextual motif–theme relation conditional on motif presence, shown alongside theme base rates and non-motif comparisons; and (3) support for each symbolic function conditional on independently supported motif presence. Occurrence and poem-family estimands will remain separate. Multi-label rates may exceed 100% in sum, and uncertain or missing judgments will be shown explicitly.

Counts, denominators, exclusions, missingness, and descriptive rates will precede model estimates. Analyses will report poem-weighted and equal-author summaries as distinct estimands, use author-clustered uncertainty or author-level bootstrap, and examine leading-author exclusion and leave-one-author-out sensitivity. Controls will include length, form where known, family, retrieval and sampling strata, author composition, and date/version uncertainty. Stratified reference data will use sampling weights. Common support across periods will be checked, and multiplicity will be controlled within a prespecified family of function contrasts.

If sample support permits, H4 may use a binary or suitable multilabel model for function among verified motif-positive cases, with period and relevant covariates and author effects. Sparse outcomes will be reported descriptively or combined only under categories frozen before confirmatory analysis. Date-interval and missingness sensitivity analyses will be included. If dates or validation are inadequate, historical comparisons will be limited to an explicitly labeled proxy-date exploration, a better-documented subset, or omitted; contextual findings can still be reported.

## 8. Work plan and feasibility

The work is organized into six research phases:

1. **R1—Validation pilot:** complete and lock the 24-case blind review; document usability, disagreements, reviewer time and feasibility; conduct a second-reader overlap if feasible.
2. **R2—Population and provenance:** reconstruct corpus eligibility and version/deduplication rules; freeze lexical definitions; create occurrence and poem-family datasets and botanical/garden distinctions.
3. **R3—Localization and model comparison:** conduct matched-coverage H1/H2/H5 analyses, author-held-out evaluation, and verified local mapping; report D-ETM missingness.
4. **R4—Theme and function evidence:** build evidence-coded motif–theme/function cases and a close-reading dossier with alternatives and counterexamples.
5. **R5—Historical analysis:** source relevant-version first-publication dates, freeze eligible populations and period bins, and test H4 only if review and common support are adequate.
6. **R6—Literary synthesis:** integrate quantitative patterns and readings in a reproducible evidence package, retaining uncertainty and disagreement.

Reviewer availability, compensation, institutional ethics requirements, submission deadline, required language, and proposal length are not yet known. No fixed sample size, cost, or schedule is therefore claimed. R1 will measure review time and recruitment/access requirements so that later annotation and dating work can be scaled to actual resources. Corpus quotation and text reuse will follow source and institutional rules; reviewer confidentiality, consent, and ethics review will be documented as required by the institution.

## 9. Limitations, decision rules, and expected contribution

Current annotations are model-assisted and unvalidated by humans; exact quotation recovery does not establish motif relevance or function. The 12,123-record corpus has incomplete consolidated provenance rules, author counts are uneven, and operational dates are not equivalent to sourced first publication. Lexicon breadth, polysemy, segmentation, text length, changing author composition, and version differences may affect results. Affinity scores are not probabilities, D-ETM coverage is incomplete, and 13,751 upstream chunks lack exact source offsets. These constraints shape the claims rather than being treated as technical details outside interpretation.

The project will preserve its central literary objective while narrowing claims if evidence requires it. If motif presence is reliably reviewed but symbolic-function agreement is weak, it will focus on candidate retrieval, supported passages, and human-led interpretation. If dates are inadequate, it will retain contextual analysis and avoid confirmatory historical claims. If the flower/garden boundary proves unreliable, it will report only the established broad family. If retrieval streams add no held-out yield, the design will be simplified without affecting H4. A null historical difference is a substantive result.

The expected contribution is a transparent, historically bounded account of how bells and flowers/gardens appear, recur, connect to themes, and may perform different functions in English-language poetry. It will show what corpus-scale signals contribute and where contextual reading is necessary. The strength of any historical conclusion will depend on independent interpretation and reliable, version-specific dates.

## References

Boutin, Aimée. 2002. “‘Ring out the Old, Ring in the New’: The Symbolism of Bells in Nineteenth-Century French Poetry.” *Nineteenth-Century French Studies* 30 (3–4): 266–280.

Fujita, Iku. 2022. “On Segment Size in Poetry Analysis Using the Latent Dirichlet Allocation Method.” *Japanese Journal of Digital Humanities* 3 (1).

Haider, Thomas, and Steffen Eger. 2019. “Semantic Change and Emerging Tropes in a Large Corpus of New High German Poetry.” In *Proceedings of the 1st International Workshop on Computational Approaches to Historical Language Change*, 216–222. Association for Computational Linguistics.

Jockers, Matthew L. 2013. *Macroanalysis: Digital Methods and Literary History*. Urbana: University of Illinois Press.

Moretti, Franco. 2000. “Conjectures on World Literature.” *New Left Review* 1: 54–68.

Navarro-Colorado, Borja. 2018. “On Poetic Topic Modeling: Extracting Themes and Motifs From a Corpus of Spanish Poetry.” *Frontiers in Digital Humanities* 5.

Parton, Christopher. 2024. “Speech and Silence: Encountering Flowers in the Lieder of Clara Schumann.” *Nineteenth-Century Music Review* 21: 44–75.

Yarlott, W. Victor H., Anurag Acharya, Diego Castro Estrada, Diana Gomez, and Mark A. Finlayson. 2024. “GOLEM: GOld Standard for Learning and Evaluation of Motifs.” In *Proceedings of LREC-COLING 2024*, 7801–7813.

Additional source metadata and review-depth notes appear in `bibliography_final.md` and `literature_evidence_matrix.csv` in the accompanying preparation dossier. Citation style is a working Chicago author–date default pending institutional instructions.
