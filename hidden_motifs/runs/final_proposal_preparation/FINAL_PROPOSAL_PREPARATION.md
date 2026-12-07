# Final proposal preparation dossier

**Status:** Proposal-writing materials prepared; a polished full proposal remains the next document. No new model run, annotation, threshold selection, historical test, or corpus expansion was performed. Archived preflight 001–003 artifacts remain immutable.

## Decision summary

Retain the central question, bells/chimes and flowers/gardens as principal cases, seasons as optional, 1798–1929 as an operational window, and H4 (historical function conditional on motif presence) as the central literary objective. Keep Path B: the existing 24-case human review is uncompleted and becomes the first research-phase task. The current proposal can be written now as a feasible exploratory design, but confirmatory function/history claims remain conditional on independent review and adequate first-publication/version dates.

The existing candidate and model outputs establish a computationally feasible comparison, not literary validity. Lexical candidates, source-verified spans, model predictions, contextual motif judgments and symbolic functions are separate evidence levels. A lower localization or model-superiority result does not remove the study’s H4 contribution.

## Corrected preliminary observations

The canonical working collection has 12,123 poem records and 89 author labels. It is English-language and Project Gutenberg-based, with separately imported author collections. The exact selection, edition, version and deduplication rules for this 12,123-record input are not consolidated in the available manifests; reconstruct these in R2 rather than importing another repository corpus’s dedup counts. “English-language” does not imply England-only authorship.

Lexical candidate poem-family counts are 989 bells, 3,747 flowers/gardens and 4,440 seasons. Families overlap; these are not confirmed motif positives. Multi-segment recurrence among all candidates is 25.2%, 42.9% and 41.5%, respectively. Among direct-tier candidates with more than one analysis segment, recurrence is 236/849 (27.8%), 1,420/2,765 (51.36%) and 1,134/2,073 (54.7%). The direct tier does not eliminate all ambiguous senses.

Existing weighted-mean affinity overlaps at the 0.65 threshold are 9/989 bells and 294/3,747 flowers/gardens. Maximum-affinity overlaps are 170/989 and 1,335/3,747. These are set intersections, not precision/recall, and max pooling has different coverage. The mean pairwise correlation across 59 raw poem-affinity columns is 0.6966. The F53×F42 matched-count joint set is 216 raw, 48 background-subtracted and 25 residual; this is ranking sensitivity, not an accuracy comparison.

D-ETM has 9,543/12,123 poem profiles (78.7%) and 2,580 missing; do not zero-impute, and report missingness by analysis population. Localization uses a separate 103,830-block exact-offset segmentation, not 91,235 upstream model chunks; 77,484 model chunks map exactly and 13,751 do not.

The active annotation set has 160 stratified development cases, 160 distinct poem IDs and text hashes, 158 schema-valid model labels (62 Present, 95 Absent, one Uncertain, two INVALID). Of 62 model-positive cases, 52 have at least one traceable quote and 10 remain unsupported/quarantined. The active repaired evidence contains 97/97 traceable retained quotation spans. None of this is human validation.

Stage A recovery reconciliation: 45/48 candidate quotes are locatable (14 originally exact and 31 whitespace-only recovered), spanning 19 poem-family cases. The 31 recovered quotes affect 14 cases; those 14 contain 34 located quotes. Three candidates are unresolved. Stage B was not updated; recovered quotes were not added to the 97 active spans. The 24-case independent review remains 0/24. The date audit has unknown confidence for 24/33 unique audited poems; it is not an accuracy sample.

Full claim-by-claim status, denominators and source paths are in `proposal_evidence_register.csv`; correction rationale is in `proposal_corrections.md`.

## Scope, constructs and test design

The main literary objective is context-supported symbolic-function variation conditional on motif presence. Supporting questions cover hidden motifs, extent/localization, independently supported motif–theme relationships, and retrieval complementarity. Define flower imagery and garden settings as subtypes prospectively while retaining the broad existing retrieval family/counts. Maintain separate occurrence, passage, poem-family and historical-population units. A quote is evidence provenance, not interpretation.

The H1–H5 matrix specifies populations, units, outcomes, controls, methods, validation dependencies and null interpretations. Methodology proceeds from frozen lexical/semantic streams to evidence spans, deterministic checks, blinded contextual judgment, independent validation, matched model comparison, eligible historical estimation and close reading of representative and disconfirming cases. No model signal is ground truth.

## Literary rationale and contribution

Bells can be approached as sound and time-bearing images; flowers/gardens as botanical/spatial imagery with historically variable meanings. English-focused sources include Tomalin on bells and temporal regimes, Kimber on bell sounds in performed poetry, Seaton on English/American flower-book histories, and Maxwell on Victorian floral poetics. Their review-depth limits are explicit in the literature evidence matrix. Boutin (French poetry) and Parton (German Lieder) are comparative precedents, not target-corpus evidence. Moretti’s distant reading and Jockers’s macroanalysis are paired with contextual close reading rather than used to reduce interpretation to clustering.

The gap is bounded: the literature already covers poetic topic-model themes/motifs, trope change, motif-use annotation, segmentation effects, poem-level thematic classification and LLM interpretation. The proposed contribution is a corpus-specific, exact-span account of bell and flower/garden presence, extent, theme links and context-supported functions over time, compared with existing signals and qualified through close reading. No methodological priority claim is made.

## Historical/statistical readiness

Primary confirmatory date is sourced first publication of the relevant text version; composition, collection and operational dates remain separate. Use the five existing bins only as provisional categories; confirm them before inference using scholarship and data support, not significance. Estimate (1) motif prevalence by period, (2) theme given motif with base-rate comparisons, and (3) function given motif among independently supported positives. Keep occurrence and poem-family estimands separate, allow multi-label rates above one in sum, report uncertain/missing labels, use author-clustered uncertainty and common-support checks, and apply sampling weights where needed.

If validation fails, narrow to supported passages or qualitative interpretation. If dates fail, retain contextual work and limit historical results to clearly labeled operational/proxy exploration or a better-documented subset. Do not promise full-span confirmation regardless of evidence.

## Phases and writing defaults

Research phases R1–R6 cover validation, population/provenance freeze, localization/model comparison, function evidence, historical analysis and literary synthesis. Reviewer access/cost, institutional length/language/style, deadline and ethics process are currently unknown. Measure effort in the R1 pilot and scale annotation/date work from observed rates; no fixed schedule or sample size is invented. See `research_work_plan_and_deliverables.md` and `PROPOSAL_WRITING_BRIEF.md`.

## Readiness

All proposal-preparation deliverables are present: corrected evidence register, scope, framework, construct definitions, hypothesis matrix, design-only methodology, validation policy, historical/statistical plan, literature synthesis, bibliography/matrix, phases/resources and writing brief. The research remains exploratory until independent validation and sourced-date feasibility are demonstrated. The next task is to draft the concise, self-contained academic proposal using these materials and any institutional template.
