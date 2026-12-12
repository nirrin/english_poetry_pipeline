# Where Motifs Gather — Final Document Consolidation and Correction Plan

**Research project:** Thematic and Symbolic Transformations in English-Language Poetry, 1798–1929  
**Purpose:** Preserve the recovered complete documents, apply targeted corrections, synchronize the research design and prepare a verified submission package.  
**Status:** Implementation plan; no source documents have been amended and no new research results are asserted.

## 1. Establish the master documents

Perform a controlled document merge rather than regenerate the research documents. The complete files are the authoritative starting points; abbreviated versions are sources of amendments, not replacements. Preserve immutable originals and record their SHA-256 checksums before editing.

| Document | Master to use | Approximate baseline size |
|---|---|---:|
| Research proposal | `where_motifs_gather_final_research_proposal(1).md` | 18,352 words |
| Stylometric handbook | `stylometric_metrics_handbook.md` from `Where_Motifs_Gather_Revised_Submission(1)(1).zip` | 13,387 words |
| Supplementary Appendix B | `Where_Motifs_Gather_Supplementary_Appendix_B_Book_Register.md` from recovered ZIP | 4,188 words |
| Detailed execution plan | `Where_Motifs_Gather_Research_Execution_Plan.md` | 10,094 words |
| Candidate register | `Where_Motifs_Gather_Corpus_B_134_Candidates(1).csv` | 134 rows, 51 columns |
| Literary codebook | `Literary_Codebook_v2_draft.md` | Planned refinement checklist |
| Resolution history | `change_log_review_to_resolution_matrix.md` from recovered ZIP | 988 words before extension |

The old candidate CSV and proposal in the ZIP are historical reference material. Do not replace the latest metadata or proposal with them. Retain the newly abbreviated methods note, register guide, execution summary and resolution matrix as amendment sources, but do not treat them as complete master documents.

The proposal governs research scope and design. The handbook defines formal measures; Appendix B and CSV govern corpus construction; the codebook governs annotation definitions; the execution manual implements these decisions. The resolution matrix records traceability across them. Resolve changes in shared definitions at proposal level and propagate them consistently.

**Preservation rule:** compare section-level diffs, metric identifiers, tables, formulas, code examples, references and candidate identities. A word-count comparison alone is not sufficient. Update only affected sections and keep an explicit change log.

---

## Work package 1 — Correct the complete Stylometric Metrics Handbook

### 1.1 Objective

Correct inaccurate bibliographic references and clarify the interpretation of the two required formal measures, while retaining all other theoretical, mathematical, statistical and computational formulations. The full handbook must remain available; retaining its optional metrics does not make those metrics compulsory research tasks.

### 1.2 Bibliographic replacements

| Existing incorrect reference | Replacement |
|---|---|
| De la Rosa, Pérez and Hernández (2020), Rantanplan | Pérez Pozo et al. (2022), computational stanza classification |
| Janicki, Berez and Holton (2022) | Janicki, Kallio and Sarv (2023), string similarity in folk poetry |

Use the complete references identified in the earlier bibliographic review:

- Pérez Pozo, Álvaro, Javier de la Rosa, Salvador Ros, Elena González-Blanco, Laura Hernández, and Mirella de Sisto. 2022. “A Bridge Too Far for Artificial Intelligence? Automatic Classification of Stanzas in Spanish Poetry.” *Journal of the Association for Information Science and Technology* 73 (2): 258–267. https://doi.org/10.1002/asi.24532
- Janicki, Maciej, Kati Kallio, and Mari Sarv. 2023. “Exploring Finnic Written Oral Folk Poetry through String Similarity.” *Digital Scholarship in the Humanities* 38 (1): 180–194. https://doi.org/10.1093/llc/fqac034

### 1.3 Exact amendment locations

| Location | Amendment |
|---|---|
| Topic 1 — Theoretical Orientation | Replace incorrect author-year citations and associated claims |
| Section 1.7 — Character Bigram Parallelism Ratio | Correct scholarly justification and threshold interpretation |
| Section 1.7 — Scholarly Citation | Insert complete Janicki, Kallio and Sarv reference |
| Section 1.8 — Strophic Form Classification | Replace incorrect Rantanplan attribution |
| Section 1.8 — Scholarly Citation | Insert complete Pérez Pozo et al. reference |
| Bibliography entries 10 and 22 | Replace obsolete records, checking actual numbering |
| Other occurrences | Search the full document for obsolete citations and related claims |

Do not remove other references solely because their metrics are outside the present proposal. Flag any additional suspected bibliographic error for verification rather than automatically certifying it.

### 1.4 Refine Section 1.7 — Character Bigram Parallelism

Preserve metric identifier `struct_character_bigram_parallelism` and the mathematical definition:

$$d_{\cos}(x,y)=1-\frac{x\cdot y}{\lVert x\rVert\lVert y\rVert}.$$

Retain the development rule $d_{\cos}<0.30$, equivalent to cosine similarity greater than 0.70. Describe this as a project-specific development parameter requiring R1 validation, not an established threshold for historical English poetry. The Finnic oral-poetry study is a cross-linguistic methodological precedent, not direct validation of this implementation.

Distinguish exact repetitions, approximate parallel lines and contextual literary development. Preserve the original normalization, mathematical formulations and benchmark examples; document any actual changes to normalization or grouping as new versioned decisions.

Illustration:

> The evening bells still ring.  
> The evening bells still ring.  
> The distant bells still ring.

| Measure | Illustrative result |
|---|---|
| Motif-bearing lines | 3 |
| Distinct exact line formulations | 2 |
| Exact repeated-line groups | 1 |
| Near-parallel groups | Requires similarity calculation |
| Distinct symbolic functions | Requires literary assessment |

Specify a deterministic grouping rule in R1. Approximate similarity is not transitive: if A resembles B and B resembles C, it does not necessarily follow that A resembles C. Choose and document whether the method permits chaining or requires within-group similarity. Test threshold sensitivity, empty or very short lines, missing anchors and restricted candidate comparisons for long poems. Preserve raw motif-bearing segments, whole-poem parallelism, motif-bearing parallelism, exact repeated groups and repetition-adjusted textual recurrence as separate outputs. Do not describe line-group counts as counts of distinct literary contexts or meanings.

### 1.5 Refine Section 1.8 — Strophic Architecture

Preserve metric identifier `strophic_architecture` and its full technical documentation. Introduce the project-specific hierarchy:

| Measure | Research role |
|---|---|
| Total words, lines and segments | Essential size/opportunity controls |
| Original stanza count | Principal structural control |
| Stanza-length sequence | Principal structural control |
| Stanza regularity | Supporting control |
| Mean line length | Supplementary |
| Line-length variation | Optional diagnostic |

Use original stanza boundaries rather than artificial four-line fallback segmentation. Flag reconstructed or uncertain layout. Distinguish short undivided lyrics from long continuous verse. Stanzaic architecture does not automatically establish genre. The Spanish stanza-classification study motivates the approach but does not directly validate English-poetry measures.

Check redundancy in model specifications. In particular, mean line length equals total words divided by total lines. These quantities should not automatically be entered together as independent predictors. Evaluate their mathematical dependence, collinearity and relevance to each hypothesis.

### 1.6 Acceptance criteria

- [ ] All original metric identifiers, formulas, methodological sections, code examples and unrelated benchmarks remain.
- [ ] Both erroneous references are replaced throughout the active handbook, with full article titles, authors, years and DOIs.
- [ ] Cross-linguistic limitations and developmental threshold status are explicit.
- [ ] Formal repetition is distinguished from literary meaning.
- [ ] The two required measure families agree with proposal §7.3 and the execution manual.
- [ ] Optional metrics remain documented but outside compulsory research scope.

**Output:** full updated `stylometric_metrics_handbook.md`. The short focused note may be kept separately as `Required_Formal_Controls.md`.

---

## Work package 2 — Update the complete Supplementary Appendix B

### 2.1 Objective

Preserve all 134 individual candidate entries, source links, literary associations and admission notes. Use the latest validated CSV as the authoritative candidate metadata register. The Markdown appendix provides a readable account of the same register and its admission and stopping rules.

### 2.2 Update B.1 — Scope and selection status

Retain the purposive, diversity-targeted design, approximate 300-volume ceiling, motif-neutral selection, pending admission status and historical 56/78 discovery-wave allocation. Add current date-screening results (recounted from the supplied CSV for this export):

| Original wave | Date-ready; other checks pending | Temporal hold | Total |
|---|---:|---:|---:|
| Wave 1 — Early | 23 | 33 | 56 |
| Wave 2 — Reserve | 59 | 19 | 78 |
| **Total** | **82** | **52** | **134** |

Date-ready does not mean admitted. All candidates remain subject to original-language, source contents, quality, overlap and attribution checks. Prior catalogue/text-record location counts (116 located, 18 requiring individual checks) should be labeled by snapshot and not confused with temporal status. Reconcile the current meaning of those counts rather than claiming all bibliographic verification is complete.

### 2.3 Update B.2 — Full candidate register

Keep all 134 individual rows. Generate the readable Markdown tables from the latest CSV where practical, preserving original notes and detailed evidence in the CSV.

| Display column | Meaning |
|---|---|
| Candidate ID | Stable identifier |
| Author | Recorded attribution |
| Poetry collection | Recorded title |
| Gutenberg ID and link | Source identifier |
| Original provisional period | Discovery allocation |
| Updated date information | Latest supported bibliographic information, qualified |
| Updated operational period | Only where supported |
| Literary association | Validated or qualified metadata |
| Temporal screening status | Date-ready or specific hold |
| Admission note | Existing and new eligibility requirements |

Retain all 51 existing CSV fields, including source evidence, prior metadata and confidence information. Do not reduce the appendix to a link alone.

### 2.4 Reconcile changed provisional periods

The four date-ready records below have differing original and current `analysis_period` fields:

| ID | Author and work | Original | Updated | Proposed action |
|---|---|---|---|---|
| B017 | John Castillo — *Awd Isaac, The Steeple Chase, and Other Poems* | 1798–1839 | 1840–1869 | Reorder within early wave, subject to contents verification |
| B057 | Edward Edwin Foot — *Original Poems of Edward Edwin Foot* | 1870–1899 | 1840–1869 | Promote to early screening priority |
| B088 | Edith Matilda Thomas — *Children of Christmas, and Others* | 1870–1899 | 1900–1929 | Update reserve-period assignment |
| B133 | Alan Sullivan — *The White Canoe, and Other Verse* | 1900–1929 | 1870–1899 | Update reserve-period assignment |

Do not overwrite historical `priority_wave` or `provisional_period`. Proposed additional fields:

```text
operational_screening_wave
operational_screening_period
queue_revision_status
queue_revision_reason
queue_revision_evidence
screening_order
```

If all four proposed screening changes are accepted, the illustrative operational queue becomes:

| Period | Original | Proposed operational |
|---|---:|---:|
| 1798–1839 | 25 | 24 |
| 1840–1869 | 31 | 33 |
| 1870–1899 | 49 | 48 |
| 1900–1929 | 29 | 29 |
| **Total** | **134** | **134** |

This gives 57 early-priority and 77 reserve candidates. These are proposed screening allocations, not final eligible book or poem counts. Retrospective collections may contain eligible earlier poems; do not mechanically reassign them by edition year. Freeze the operational order and reasons before motif outcomes are used.

### 2.5 Resolve temporal holds within R2

| Outstanding task | Candidates | Proposed response |
|---|---:|---|
| Map poems to original volumes | 28 | Identify eligible constituent works and plausible operational dates; retain provenance |
| Compare historical editions | 17 | Distinguish edition, collection, poem and version dates; document differences |
| Check original volume contents | 1 | Inspect source contents |
| Check reused pre-1798 material | 1 | Separate ineligible earlier material |
| Verify catalogue date | 1 | Confirm against bibliographic evidence |
| Review unpublished-work eligibility | 1 | Apply documented publication and composition criteria |
| Review privately printed work | 1 | Document status and apply same eligibility rules |
| Review standalone-poem eligibility | 1 | Identify containing collection or justify substantial eligible work |
| Review verse-novel eligibility | 1 | Assess scope and separable eligible verse |
| **Total** | **52** | |

Prioritize the 33 early-wave holds before unnecessary later-period expansion. Construction-stage screening establishes defensible eligible subsets and operational dates; it does not require exhaustive historical poem-level dating. Detailed verification of sampled evaluation cases belongs in R5. A hold may remain unresolved or lead to rejection under the resource cap; it is not automatically an error.

### 2.6 Authoritative date fields and provenance

| Existing field | Use |
|---|---|
| `date_hint_original` | Historical discovery metadata |
| `date_hint` | Updated descriptive date information |
| `collection_year_supported` | Supported collection date, not necessarily poem date |
| `source_edition_year` | Digitized edition date |
| `analysis_year` | Provisional operational assignment where supported |
| `analysis_period` | Provisional operational period |
| `First Publication Date` | Bibliographic assertion requiring evidence checks |
| `Resolved Year (best available)` | Mixed-purpose numerical metadata, not an automatic analytical date |
| `Year Meaning` | Meaning of the recorded numeric year |
| `Year Confidence` | Evidence confidence |
| `temporal_screening_status` | Readiness or hold status |

For B048, Eliza Paul Gurney's *Heart Utterances at Various Periods of a Chequered Life*, the 1882 value is recorded as `posthumous_lower_bound_placeholder`. Preserve it for provenance but do not use it as verified first publication or automatic period assignment. Apply the same treatment to all approximate, edition-only and placeholder values. Record composition, first poem publication, first publication of analyzed text version, collection and edition dates separately. Preserve unresolved eligibility flags.

### 2.7 Diversity stopping gate

| Criterion | Operational target |
|---|---|
| Inverse Simpson effective author count | At least 8 in each early period |
| Largest all-poem author share | At most 30% in each early period |
| Additional identified authors associated outside Britain/Ireland | At least 3 per early period; US separately reported, broader colonial/settler traditions prioritized where eligible |
| Screening batch size | 10–15 volumes |
| Combined source-volume ceiling | Approximately 300 |
| R2 active researcher hours | 75–110 |

$$N_{\mathrm{eff}}=\frac{1}{\sum_a p_a^2}.$$

Calculate the gate after preliminary eligibility checks, attribution reconciliation and cross-corpus deduplication on all retained poem records with defensible operational dates. Never use motif-positive subsets or model scores to guide corpus construction. Use targeted metadata-only replacements for early gaps before reserve screening. Record unmet targets and reasons for stopping. Author gender is a documented descriptive attribute, not another numerical gate; add `author_gender`, `gender_evidence_url` and `gender_validation_status` during R2, preserving unknown or collective attribution.

### 2.8 Acceptance criteria

- [ ] All 134 identities, authors, titles and Gutenberg identifiers retained.
- [ ] All original 51 columns and evidence preserved; new fields appended or versioned.
- [ ] Full Markdown register agrees with CSV.
- [ ] Date-ready/hold totals (82/52) reconcile; original wave totals (56/78) preserved.
- [ ] Proposed operational queue changes supported and logged separately.
- [ ] Placeholder years not treated as authenticated dates.
- [ ] Admission remains pending unless actual eligibility and content checks have been completed.
- [ ] Diversity, batch and stopping rules agree with proposal §5.1.

**Outputs:** full `Where_Motifs_Gather_Supplementary_Appendix_B_Book_Register.md` and extended versioned `Where_Motifs_Gather_Corpus_B_134_Candidates.csv`.

---

## Work package 3 — Integrate safeguards into the detailed Research Execution Plan

### 3.1 Objective and resource envelope

Extend the complete 10,094-word manual. Preserve all R0–R6 stages, implementation instructions, schemas, Python examples, stage dependencies, gates and quality-assurance tests. The abbreviated plan is a synchronization note, not a replacement.

| Stage | Active primary researcher hours |
|---|---:|
| R1 — Literary validation | 40–60 |
| R2 — Corpus expansion | 75–110 |
| R3 — Distribution and detectability | 55–85 |
| R4 — Themes and symbolic functions | 130–215 |
| R5 — Historical analysis | 65–95 |
| R6 — Literary synthesis | 65–90 |
| **Total** | **430–655** |

Maintain approximately 30 weeks. R0 initialization is accommodated within existing allocations. Separate external reader commitment (5–8 hours plus coordination). R3–R4 combined 185–300 hours preserves 65–100 hours for coding, analysis, close-reading dossiers and reporting, leaving 120–200 hours for assessment. Do not add a separate assessment campaign. Measure held-out, ordinary assisted, unassisted and full blind-audit timing; include adjudication overhead.

### 3.2 R0 — Initialization and archive provenance

| Task | Evidence |
|---|---|
| Verify master files | SHA-256 and version manifest |
| Recover feasibility archives | Uniform 120-case results, adaptive repair separate, admission policy |
| Reconcile frozen codebooks | Run-to-codebook mapping |
| Recover masked 48-case panel | Exact case IDs, source text versions, private mapping where authorized |
| Recover title-blind inputs | Baseline prompt, text and coverage configuration |
| Verify frozen representations | Version and coverage manifest |
| Reconcile latest candidate CSV | Schema, identity and evidence tests |

Record exact codebook provenance rather than assuming historical human and model protocols were identical. Suggested schema:

```text
run_id
sample_id
codebook_path
codebook_sha256
addendum_sha256
prompt_version
annotation_schema_version
admission_policy_version
model_checkpoint
```

Preserve original codebooks and source hashes. Document unavailable archival artifacts and recover them before claiming reproducibility. Do not rerun the entire feasibility experiment merely to regenerate documentation.

### 3.3 R1 — Independent validation, diagnostics and freeze

1. Secure second reader and regenerate masked packets without changing case membership. Neutral training examples remain outside the 48 cases.
2. Lock independent primary 48-case judgments and 24-case independent second-reader overlap. Delayed reassessment at least 14 days after the first lock, subject to priority of independent overlap.
3. Complete the four-model title-blind comparison: Qwen2.5 14B baseline, Gemma 3 12B, Phi-4 14B and Mistral NeMo 12B (144 new case assessments). Use equivalent texts, windows, codebook and admission rules. Preserve uniform baseline and adaptive repair separately.
4. Select provisional primary model using evidence quality, contextual agreement, uncertainty and measured cost, not majority vote or yield.
5. Complete the controlled 16-case floral title-inclusion experiment under unchanged codebook, prompt rules and checkpoint. Record unchanged, improved, deteriorated and unresolved results; body offsets remain stable. If codebook changes before the ablation, rerun both title conditions on the same version.
6. Diagnose disagreements and historical projection; only now refine the codebook. Preserve original labels and alternatives. Test revisions on development examples from all three families. Optional larger-model work remains capped and first to be dropped.
7. Time independent, assisted and full paired-audit assessments on development material after lock. Estimate joint historical eligibility, supported-positive and function-assessability yields.
8. Freeze candidate protocol, dimension-specific authorization criteria, allocation branches, historical contrast plan, workload and precision forecast before evaluation labels. Held-out R3 assessment determines authorization; R1 is development, not independent validation of the final protocol.

#### Bounded preprocessing provenance audit

Allow 4–6 active hours within R1, without retraining. It may proceed in parallel without disclosing model outputs to independent readers.

| Representation | Audit |
|---|---|
| Two-Tier | Normalization, embedding inputs, aggregation, facet definitions |
| HDBSCAN | Input representation, assignment, outlier handling |
| Centroid affinities | Centroid construction, normalization and score calculation |
| D-ETM | Vocabulary, tokenization, temporal representation and profile availability |
| Target mapping | F56, F04/F46/F53, F06; inspect representative and contradictory poems |

Document what the frozen models represent, their actual preprocessing and limitations. LDA preprocessing findings do not automatically transfer to embedding models or D-ETM. H1 concerns omission under the specified facet mapping, not a general inability to represent poetic meaning. Produce `frozen_model_provenance_audit.md` with manifest, examples, facet inspection and limitations.

#### Codebook refinement

| ID | Planned activity after review locks and title ablation |
|---|---|
| C1 | Separate theme, symbolic function and interpretive mechanism |
| C2 | Operationalize explicit body, title-supported body, title-only and editorial-heading distinctions |
| C3 | Positive, negative and ambiguous boundary examples |
| C4 | Diagnose codebook ambiguity, insufficient evidence, model limitations and genuine literary ambiguity; allow multiple causes |
| C5 | Historical semantic projection diagnostic |
| C6 | Cross-family development regression testing |

Use a diagnostic ledger with case, dimension, original reader/model judgments, title effect, evidence IDs, disagreement causes, proposed rule, alternative readings, adjudication, version and resolution. Historical projection fields should distinguish textual support, historically contextualized claims and unresolved support; flag possible/material projection and relevant evidence. Contemporary critical perspectives are admissible when properly framed; reject unsupported claims about historical meanings or intentions. No need to finalize a new taxonomy before R1 evidence. Do not tune function yield to equality across families. Freeze definitions before held-out evaluation; changes prompted by reference outcomes require fresh held-out checks or researcher-led fallback.

### 3.4 R2 — Corpus construction and model coverage

Use the latest 51-column register plus new versioned operational queue fields. Extend data contracts for date provenance, temporal holds, author-gender evidence, technical model coverage and historical versus current metadata. Keep original extraction, lineation, deduplication, author reconciliation, diversity and freeze procedures and their code examples. Adapt input schemas instead of replacing implementation details with pseudocode. Distinguish construction eligibility from historical analytical eligibility. Preserve corpus A/B membership and explicit missing technical outputs. Record actual compatible out-of-sample inference; no new model training.

### 3.5 R3–R4 — Held-out authorization and paired blind audits

The initial held-out reference subset (up to 48 pairs) is drawn within the same evaluation budget, with known inclusion probabilities and author separation where feasible. Freeze the final candidate procedure before assessment. Lock primary literary judgments before model exposure. Apply usability targets (85% overall, 75% per family, counts rounded upward) AND prespecified dimension-specific agreement/evidence criteria. Authorize only supported dimensions. No usability-only authorization, no simulated independent readers, no claim of inter-rater validation without independent reader data. Fresh held-out checks after substantive changes must fit the same budget, otherwise revert to researcher-led coding.

For authorized assisted production, randomly designate 10% of eligible assisted production cases for continuing blind audits, stratified across family, period and production batches where feasible. Expansion toward 15% only under prespecified conditions and available resources. Define the denominator before sampling (the assisted-production cohort including its blind-audit subset, not just the ordinary cases). Initial reference and ongoing audits have different purposes; overlapping work is counted once and does not replace continued production audits.

**Paired procedure:**

1. Randomly designate audit cases before model-output exposure.
2. Independently assess the complete poem, record judgments, evidence and uncertainty.
3. Lock original judgment and timestamp.
4. Reveal the model proposal.
5. Record changes and whether newly noticed evidence justifies them or they represent unsupported movement toward the model. Preserve unchanged and uncertain outcomes.
6. Refer material disputes to an independent reader where resources permit; apply prespecified deterioration and suspension criteria.

Suggested audit-table fields (or equivalent linked judgment/claim records):

```text
audit_id
pair_id
motif_family
operational_period
production_batch
protocol_version
blind_presence
blind_significance
blind_functions
blind_evidence_ids
blind_lock_timestamp
model_presence
model_significance
model_functions
post_exposure_presence
post_exposure_significance
post_exposure_functions
post_exposure_evidence_ids
change_type
change_rationale
new_evidence_present
unsupported_shift
adjudication_status
blind_reading_minutes
comparison_minutes
recording_minutes
total_assessment_minutes
```

| Diagnostic | Meaning |
|---|---|
| Judgment change rate | Frequency of changes after exposure |
| Evidence-supported improvement rate | Revisions justified by additional evidence |
| Unsupported shift rate | Changes toward model without adequate support |
| Uncertainty change rate | Increase or suppression of uncertainty |

$$r_{\mathrm{unsupported}}=\frac{N_{\mathrm{unsupported\ shifts}}}{N_{\mathrm{comparable\ audited\ judgments}}}.$$

Report numerators, denominators and unresolved outcomes by dimension/family and batch where feasible. Calibrate acceptable tolerances using R1, before evaluation. Material deterioration triggers suspension for affected dimensions/families, review of affected batches and blind researcher-led coding until revalidated. This diagnoses anchoring susceptibility; it is not definitive causal identification. Retain immutable pre-exposure judgments. Keep additional comparison and recording time in workload estimates.

### 3.6 Model-specific selection versus coverage

| Representation | Technical/selection states |
|---|---|
| Two-Tier primary facet | Target assigned; other assigned; abstained; missing compatible result |
| HDBSCAN hard assignment | Target cluster; other cluster; unassigned; missing |
| Continuous affinities | Selected at frozen threshold/budget; not selected; missing score |
| D-ETM | Profile available; unavailable; motif detection only if defined mapping supports it |

R2 records technical availability and selection. R3 joins those outputs to researcher-supported motif judgments to determine literary omission. An alternative assignment is not proof of omitted motif without supported presence. Distinguish conditional performance among covered cases, abstention and missing coverage; state denominator for any end-to-end detection measure. Do not treat missing scores as zero. Compare methods at matched coverage or review cost on compatible samples.

### 3.7 R5 — Residual-omission sampling uncertainty

Retain initial fixed simple random sample of 30 missed-by-all pairs per family (90 total). Follow-up up to 30 additional per family (180 maximum) is conditional on the original rule (at least one supported positive or three unresolved of 30, or separately prespecified precision priority within resources). Initial audit probabilities remain unchanged. Do not pool outcome-triggered expansion using naive fixed-size intervals. Finalize any branch before drawing retrieved cases; preserve conditional inclusion probabilities and original historical strata.

For a fixed audit with zero positives and all judgments resolved, a one-sided 95% binomial upper limit is:

$$p_U^{\mathrm{upper}}=1-0.05^{1/n_U}.$$

| Fixed sample per family | Upper residual prevalence if zero positives |
|---:|---:|
| 30 | 9.50% |
| 60 | 4.87% |

The second row is not automatically valid after adaptive stopping. The residual bound applies to the missed pool, not the whole corpus or overall false-negative rate. Use exact finite-population hypergeometric limits where appropriate. Handle unresolved judgments conservatively rather than treating them as negatives. Do not rely on a naive bootstrap of all-negative audit cases to quantify residual omission.

Illustrative Python implementation for the zero-positive special case:

```python
from scipy.stats import hypergeom


def zero_positive_upper_count(
    population_size: int,
    sample_size: int,
    alpha: float = 0.05,
) -> int:
    """One-sided upper count limit: fixed SRS without replacement,
    zero observed positives and all assessments resolved."""
    N, n = population_size, sample_size
    if not 0 < n <= N:
        raise ValueError("Invalid population or sample size")
    if not 0 < alpha < 1:
        raise ValueError("Alpha must be between zero and one")
    low, high = 0, N - n
    while low < high:
        mid = (low + high + 1) // 2
        if hypergeom.cdf(0, N, mid, n) >= alpha:
            low = mid
        else:
            high = mid - 1
    return low
```

This example must be tested in the execution environment; it is not a complete inference pipeline. Generalize for nonzero positives and unresolved status using appropriate fixed-design bounds.

For estimated retrieved positives $R$, estimated retrieved function-positive total $A$ and upper bound $U$ on missed positives, an illustrative omission-only sensitivity range is:

$$\left[\frac{A}{R+U},\frac{A+U}{R+U}\right].$$

Assume $R>0$, $0\le A\le R$ and that unobserved motif-positive pairs could all lack or support the function. For example, with 8,000 missed pairs, a 30-case fixed zero-positive audit, 2,000 estimated retrieved positives and 20% retrieved-only function prevalence, the binomial approximation gives about 760 potential missed positives and an omission-only range of approximately 14.5–42.0%. With a genuinely fixed 60-case zero-positive audit, the analogous upper count is about 390, giving approximately 16.7–33.1%. These are hypothetical sensitivity ranges, not complete 95% confidence intervals.

The main historical estimator combines initial audit and retrieved probability samples, retaining known weights:

$$\widehat P(F_k=1\mid M=1,t)=\frac{\sum_{i\in S_t}w_iM_iF_{ik}}{\sum_{i\in S_t}w_iM_i},\qquad w_i=1/\pi_i.$$

All confirmed missed-by-all positives from the initial stage receive the same contextual/function/date assessment. Follow-up remains supplementary unless a valid sequential design was specified. Account for retrieved-stratum sampling uncertainty, author/poem dependence, adaptive allocation stages, unresolved presence/functions, historical eligibility and date precision. Family-level audit limits must not be interpreted as four independent period-level estimates. Use conservative admissible historical allocations of missed positives, or explicitly restricted retrieved-population estimates alongside omission diagnostics if full-frame inference is uninformative. Keep principal historical labels researcher-adjudicated. Machine-only projections/error propagation optional only.

### 3.8 Assessment workload model

Replace single-rate forecasts with disjoint workload categories:

$$H_{\mathrm{assessment}}=\frac{n_rt_r+n_bt_b+n_at_a+n_ut_u}{60}+H_{\mathrm{extra}}.$$

| Symbol | Meaning |
|---|---|
| $n_r,t_r$ | Held-out reference count and minutes per case |
| $n_b,t_b$ | Full paired blind-audit count and minutes per case |
| $n_a,t_a$ | Ordinary assisted count and minutes per case |
| $n_u,t_u$ | Ordinary unassisted count and minutes per case |
| $H_{\mathrm{extra}}$ | Additional adjudication/assessment overhead |

Count each pair once. If a reference case also undergoes post-exposure comparison, use a combined timing record. Preserve the initial audit within the shared sample. The following static scenarios replace the interactive planner in the chat, assuming 48 reference and 90 initial audit cases are disjoint, reference and unassisted audit times 16 min, full blind audit 24 min, ordinary assisted 8 min, and audit percentage computed on the remaining assisted-production cohort including its audit subset.

| Total pairs | Blind audit rate | Reference | Initial audit | Paired blind | Ordinary assisted | Assessment hours before overhead |
|---:|---:|---:|---:|---:|---:|---:|
| 500 | 10% | 48 | 90 | 37 | 325 | 94.9 |
| 500 | 15% | 48 | 90 | 55 | 307 | 99.7 |
| 600 | 10% | 48 | 90 | 47 | 415 | 110.9 |
| 600 | 15% | 48 | 90 | 70 | 392 | 117.1 |
| 900 | 10% | 48 | 90 | 77 | 685 | 158.9 |
| 900 | 15% | 48 | 90 | 115 | 647 | 169.1 |

These are illustrative assumptions, not observed rates. Historical dating and additional adjudication excluded; conditional audit expansion also excluded. Recompute using actual measured timings, overlap, authorized dimensions, allocation branches and overhead. The 900-pair ceiling additionally requires the demonstrated 6–10 minute ordinary assisted rate, held-out authorization, acceptable continuing audit results and preservation of the analysis reserve. Begin with 500–600 or reduce if necessary. De-scope optional larger-model and Appendix C work first, reserve-wave expansion next, conditional missed-pool audit expansion next, and formal contrasts from two to one or zero as needed; preserve three families, four periods and close-reading/descriptive goals.

Example timing function:

```python
from math import ceil


def forecast_assessment_hours(total, reference, initial_audit, audit_fraction,
                              ref_min, unassisted_min, paired_min, assisted_min,
                              extra_hours=0):
    production = total - reference - initial_audit
    if min(reference, initial_audit, production, extra_hours) < 0:
        raise ValueError("Invalid disjoint allocation")
    if not 0 <= audit_fraction <= 1:
        raise ValueError("Invalid audit fraction")
    paired = ceil(production * audit_fraction)
    assisted = production - paired
    hours = (reference * ref_min + initial_audit * unassisted_min
             + paired * paired_min + assisted * assisted_min) / 60 + extra_hours
    return {"reference": reference, "initial_audit": initial_audit,
            "paired": paired, "assisted": assisted, "hours": hours}
```

### 3.9 Preserve and extend QA gates G0–G8

| Gate | Additional checks (retain existing criteria) |
|---|---|
| G0 — Inputs | Correct masters, codebook/prompt/admission hashes, metadata schemas |
| G1 — Development | Independent locks, floral title ablation before codebook refinement |
| G2 — Corpus freeze | Operational queue, date holds, eligibility and motif-neutral diversity reconciliation |
| G3 — Design lock | Frozen sampling branches, audit design, workload and contrast/precision plans |
| G4 — Authorization | Held-out dimension-specific evidence and agreement |
| G5 — Annotation integrity | Immutable blind locks, post-exposure changes, historical projection checks |
| G6 — Historical eligibility | Placeholder years excluded; dates and versions supported |
| G7 — Inference | Residual-omission uncertainty, weights and conditional modeling gates |
| G8 — Release | Complete documentation, tested artifacts and review traceability |

**Output:** full revised `Research_Execution_Plan.md`, preserving the original detailed R0–R6 manual, examples, schemas, checks and deliverables.

---

## Work package 4 — Apply remaining proposal corrections

### 4.1 Master and scope

Use the latest 18,352-word proposal only. Most earlier corrections are already present; do not restore outdated paragraphs wholesale. Update the following sections and associated abstract, stage table and appendix cross-references only where necessary.

| Section | Required amendment |
|---|---|
| 5.1 | Date-screening totals, original versus operational queue |
| 5.2 | Bounded frozen-model audit and representation-specific coverage |
| 7.1 | Missed-pool uncertainty and restricted estimands |
| 7.2 | Full paired blind-audit procedure; qualified historical projection |
| 7.3 | Preserve formal hierarchy, repetition-adjusted terminology, predictor redundancy safeguard |
| 7.4 | Separate technical coverage, selection and contextual omission |
| 8.2–8.3 | Preserve title ablation before post-lock codebook refinement, dimension-specific held-out authorization |
| 9.1 | Date precision, exclude placeholders from historical assignment |
| 9.2–9.4 | Residual-omission bounds, researcher-adjudicated labels, conditional continuous-year/decade modeling and at most two contrasts |
| 12 | Complete assessment workload accounting |
| Appendix A | Snapshot provenance consistency |
| Appendix B | Complete updated register and CSV synchronization |

### 4.2 Proposed replacement language

#### §7.2 — Historical semantic projection

During codebook refinement and production adjudication, proposed symbolic interpretations will be examined for unsupported historical semantic projection. Contemporary critical concepts are not excluded as analytical frameworks; however, interpretations must distinguish present-day critical perspectives from claims about historically situated meanings, conventions or authorial intentions. Such claims require appropriate textual grounding and, where materially dependent on historical context, supporting scholarship. Unsupported projections will be recorded as rejected or unresolved interpretations rather than accepted as established symbolic functions. The same evidentiary standard applies to all three motif families.

#### §7.2 — Periodic blind audits

During authorized model-assisted production assessment, a randomly designated subset comprising 10% of assisted production cases will undergo independent literary assessment before model outputs are revealed. The initial judgment and supporting evidence will be locked, after which the researcher will examine the model's proposed interpretation and record any revisions. Changes will be distinguished according to whether they are supported by additional textual evidence or represent unsupported movement toward the model's suggestions. The audit may be expanded toward 15% under prespecified deterioration criteria and within the available resource allocation. Material deterioration will trigger suspension of assisted interpretation for the affected dimensions or families, review of the relevant production batches, and reversion to researcher-led assessment pending revalidation. The procedure provides a bounded diagnostic of anchoring susceptibility rather than definitive causal identification of model-induced bias.

#### §7.4 — Model coverage and omission

Technical model coverage, computational selection and contextual motif omission will be distinguished. Discrete topic or cluster assignments will distinguish target assignment, alternative assignment, abstention or unassigned status, and missing compatible outputs. Continuous affinity comparisons will distinguish selection at a prespecified threshold or budget, non-selection, and missing scores. D-ETM comparisons will report profile availability and operate on compatible common-profile populations unless a separate motif-specific mapping has been validated. Literary omission will be assessed only against contextually supported motif-positive cases. Missing technical coverage will not be interpreted as evidence of literary omission.

#### §9.2 — Missed-by-all uncertainty

Population estimates will account for both retrieved-stratum sampling uncertainty and uncertainty concerning residual motif prevalence in the missed-by-all population. The initial fixed-stage probability audit will provide design-based estimates and conservative finite-population limits where appropriate, including when no supported positives are observed. Sensitivity analyses will examine the possible contribution of unobserved motif-positive cases to motif prevalence, retrieval recall and symbolic-function prevalence under alternative admissible allocations of presence and function status. Family-level audit limits will not be interpreted as independently precise period-specific estimates. Where historical allocation or residual-omission uncertainty prevents informative full-frame inference, explicitly restricted retrieved-population estimates will be reported alongside the omission diagnostic.

#### §12 — Assessment resource accounting

The assessment workload forecast will distinguish ordinary assisted assessments, unassisted assessments, held-out reference assessments, and periodic blind audits requiring independent assessment followed by model comparison and documentation of judgment changes. Assessment categories will be reconciled at the poem–motif-pair level to prevent duplicate counting. The complete workload will be estimated using measured R1 task-specific timings, with additional adjudication and review overhead recorded separately. The working target of 500–600 evaluated pairs and conditional maximum of 900 remain subordinate to independent validation, evidence quality, the available assessment allocation and preservation of the existing analysis and writing reserve. Sample size or optional activities will be reduced if the complete workload cannot be accommodated within the research resource envelope.

### 4.3 Protected research architecture and empirical results

| Frozen quantity | Value |
|---|---:|
| Core A poems | 12,123 |
| Core A source volumes | 166 |
| Author labels | 89 |
| Bell lexical candidates | 989 |
| Floral lexical candidates | 3,747 |
| Avian lexical candidates | 3,273 |
| Harmonized feasibility pairs | 120 |
| Uniform usable presence judgments | 95 |
| Uniform symbolic-function proposals | 30 |
| Supplementary repaired usable judgments | 98 |
| Supplementary repaired function proposals | 31 |
| Existing D-ETM profiles | 9,543 |

Preserve Section 6 without numerical changes absent documented new evidence. Uniform and adaptive repair results remain separate; lexical candidates are not validated motif prevalence, and model proposals are not researcher-supported functions. Preserve central question, six RQs, H1–H5, three families, four operational periods, staged sampling, bounded H4 analysis hierarchy and all literature improvements. No new hypotheses or obligatory workstreams.

**Output:** complete corrected `Where_Motifs_Gather_Research_Proposal.md`.

---

## Work package 5 — Rebuild Review-to-Resolution Matrix

### 5.1 Objective

Preserve the earlier change log and recover the exact original 27 correction identifiers. The abbreviated matrix reused identifiers for unrelated changes; do not carry that remapping into the authoritative record. Record requested change, target file/section, implementation evidence, verification and remaining research dependencies.

### 5.2 Original review identifiers

| ID | Original requirement | Verification target |
|---|---|---|
| B1 | Replace incorrect stanza-classification citation | Proposal and handbook |
| B2 | Replace incorrect Janicki citation | Proposal and handbook |
| B3 | Correct both references throughout full handbook | Full-document search and diff |
| B4 | Verify or remove unsupported Beaufoy and Kjær agreement percentages | Proposal §3.3 |
| B5 | Clarify cross-linguistic methodological adaptation | Proposal and handbook |
| M1 | Bounded preprocessing provenance audit | Proposal and R1 manual |
| M2 | Separate motif identification from symbolic-function coding | Contextual workflow |
| M3 | Historical semantic projection check | Proposal, codebook, manual |
| M4 | Periodic blind audits | Paired procedure |
| M5 | Author-gender descriptive sensitivity | Proposal, Appendix B, R2/R5 |
| M6 | Researcher-adjudicated principal historical estimates | Statistical methodology |
| S1 | Propagate missed-by-all sampling uncertainty | Formulas and implementation tests |
| S2 | Distinguish omission, abstention and missing coverage | Model-specific states |
| S3 | Establish title-only motif policy | Codebook and retrieval |
| S4 | Conditional continuous-year analysis | Date precision and modeling gates |
| S5 | Separate assessment workloads | Timing model |
| S6 | Prespecify anchoring deterioration and suspension | R1 and R3–R4 gates |
| F1 | Clarify formal-control priorities | Proposal §7.3, handbook |
| F2 | Repetition-adjusted textual recurrence terminology | Cross-document search |
| F3 | Distinguish repetition from literary meaning | Handbook, codebook |
| F4 | Check predictor redundancy | Statistical specification and tests |
| C1 | Separate themes, functions and mechanisms | Planned definitions |
| C2 | Define title-evidence categories | Decision rules |
| C3 | Develop boundary examples | Future R1 examples |
| C4 | Diagnose disagreement sources | Ledger schema |
| C5 | Historical projection diagnostic | Planned annotation fields |
| C6 | Cross-family development testing | Future R1 results |

### 5.3 Additional cross-document identifiers (proposed)

| ID | Requirement |
|---|---|
| D1 | Restore complete handbook |
| D2 | Restore complete execution manual |
| D3 | Restore and synchronize complete Appendix B |
| D4 | Reconcile original and updated screening queues |
| D5 | Authoritative date fields and placeholder treatment |
| D6 | Reconcile frozen codebook and admission-policy versions |
| D7 | Correct resolution-matrix traceability |
| D8 | Verify dashboard synchronization |
| D9 | Verify preservation of unrelated research content |

### 5.4 Independent status dimensions

Use separate `specification_status`, `implementation_status`, `verification_status` and `empirical_validation_status` columns. Do not confuse an implemented document amendment with tested software or completed research. Preserve links to exact file sections and commit/version evidence. Record dependencies and owner/stage. For example, M4 may be fully specified after amendment, but implementation and verification are pending and empirical validation awaits R1/R3; completion evidence includes audit schema, locked judgments and change records. C1–C6 specification can be complete before R1 while the actual refinement remains pending. Do not assert dashboard synchronization without inspecting the current authoritative dashboard.

**Output:** complete `Review_to_Resolution_Matrix.md` with original review history, the 27 original IDs and additional D1–D9 requirements.

---

## 6. Final cross-document validation

### 6.1 Preservation checks

| Document | Protected content |
|---|---|
| Handbook | Original metric identifiers, headings, formulas, examples, unrelated bibliography |
| Proposal | Empirical tables, RQs, hypotheses, budgets and appendices |
| Execution manual | R0–R6, data contracts, examples, gates and deliverables |
| Appendix B | Individual candidate rows and notes |
| CSV | All identities, evidence fields and historical metadata |
| Resolution matrix | Original IDs and revision history |

Archive source hashes; perform section-level diffs and record every intentional removal or replacement. Verify Markdown formatting, code fences, equations, section references and relative links. Confirm that the final package contains complete files, not the abbreviated amendment notes masquerading as full documents.

### 6.2 Automated CSV validation example

Use verified filenames and actual schema. Compare the latest 51-column source with the updated register as well as comparing identities against the original ZIP register. The example checks basic invariants; extend it to all protected fields, operational queue revisions, period/wave consistency and evidence requirements.

```python
import pandas as pd

old = pd.read_csv("archive/Where_Motifs_Gather_Corpus_B_134_Candidates_original.csv",
                  dtype=str, keep_default_na=False)
latest = pd.read_csv("archive/Where_Motifs_Gather_Corpus_B_134_Candidates(1).csv",
                     dtype=str, keep_default_na=False)
new = pd.read_csv("Where_Motifs_Gather_Corpus_B_134_Candidates.csv",
                  dtype=str, keep_default_na=False)

assert len(new) == 134
assert new["candidate_id"].is_unique
assert new["gutenberg_id"].is_unique
assert set(old["candidate_id"]) == set(new["candidate_id"])
identity = ["candidate_id", "author", "title", "gutenberg_id"]

def ordered(df, cols):
    return df[cols].sort_values("candidate_id").reset_index(drop=True)

pd.testing.assert_frame_equal(ordered(old, identity), ordered(new, identity))
assert set(latest.columns).issubset(new.columns)
assert new["priority_wave"].value_counts().to_dict() == {
    "Wave 2 (Reserve)": 78, "Wave 1 (Early)": 56,
}
assert new["admission_status"].eq("Pending").all()
assert new["screening_disposition"].eq("Pending").all()
# Until actual R2 screening changes the source snapshot:
assert new["temporal_screening_status"].eq(
    "date_ready_other_admission_checks_pending").sum() == 82
print(pd.crosstab(new["priority_wave"], new["temporal_screening_status"]))
# Compare prior metadata/evidence columns, recording every authorized edit.
```

Do not run assertions for the pre-admission snapshot against a legitimately later admission snapshot without version-specific expectations. Never infer missing evidence from a populated numerical year. Verify any new operational order with the recorded metadata-only reasons and ensure 134 unique IDs remain.

### 6.3 Bibliographic validation

Search active proposal and full handbook for superseded De la Rosa and Janicki references. Verify replacements, full article titles, author lists, years and DOI links. Retain superseded entries only in historical logs where they document the correction. Confirm unsupported exact agreement percentages have not been reintroduced. The earlier review verified selected references, not every claim or publication in the bibliography.

### 6.4 Shared numerical design invariants

| Parameter | Agreed design |
|---|---|
| Initial candidate register | 134 books |
| Original priority waves | 56/78 |
| Operational queue | Documented metadata reconciliation before freeze |
| Effective author target | At least 8 per early period |
| Largest author share target | At most 30% |
| Additional outside Britain/Ireland authors | At least 3 per early period |
| Initial missed-by-all audit | 90 pairs (30/family) |
| Conditional maximum audit | 180 pairs |
| Development panel | 48 pairs |
| Independent reader overlap | 24 pairs |
| Floral title experiment | 16 pairs |
| Held-out reference | Up to 48 pairs within evaluation budget |
| Working evaluation sample | 500–600 pairs |
| Conditional ceiling | 900 pairs |
| Periodic blind audit | 10%, conditionally up to 15% |
| Principal historical contrasts | At most 2 in total |
| Research duration | Approximately 30 weeks |
| Primary researcher workload | 430–655 hours |

Preserve four-period descriptive H4 trajectories and close readings as principal outputs; continuous-year/decade sensitivity requires verified poem-level dates, sufficient authors and events. No exact annual use of period-only proxies. Full interaction regression remains conditional on strict gates and the demonstrated ceiling; do not enlarge the project to obtain a regression.

## 7. Recommended execution order

- [ ] Freeze and archive all complete masters; generate SHA-256 manifest.
- [ ] Correct full stylometric handbook, preserving all unrelated material.
- [ ] Reconcile latest Corpus B CSV, preserving original metadata and defining operational queue.
- [ ] Update complete Appendix B from authoritative register.
- [ ] Apply targeted proposal changes and finalize shared definitions.
- [ ] Extend complete execution manual, data contracts, implementation examples and QA gates.
- [ ] Update planned codebook refinement checklist; require both review locks and controlled title experiment before substantive refinement.
- [ ] Rebuild resolution matrix using original 27 IDs and D1–D9.
- [ ] Perform independent preservation, citation, schema, numerical and cross-document checks.
- [ ] Freeze consolidated submission package and record outstanding R0/R1 empirical tasks.

## 8. Final deliverable package

```text
Where_Motifs_Gather_Final_Submission/
  Where_Motifs_Gather_Research_Proposal.md
  stylometric_metrics_handbook.md
  Where_Motifs_Gather_Supplementary_Appendix_B_Book_Register.md
  Where_Motifs_Gather_Corpus_B_134_Candidates.csv
  Research_Execution_Plan.md
  Literary_Codebook_v2_draft.md
  Review_to_Resolution_Matrix.md
  Change_Log.md
  Validation_Report.md
  manifest.sha256
  archive/
    [immutable original masters and earlier revision history]
```

Synchronize `index.html` separately once the authoritative current version is available. Preserve snapshot distinctions (8,955-poem earlier corpus, 12,123-poem Core A, 9,543 D-ETM profiles, uniform versus adaptive feasibility results and pending Corpus B). Do not claim dashboard updates or empirical checks have been completed without evidence.

## 9. Complete now versus during research

| Complete during document consolidation | Complete during actual research |
|---|---|
| Correct references | Measure model performance |
| Restore complete documents | Validate character-bigram thresholds and grouping |
| Reconcile screening metadata and queue | Admit or reject Corpus B sources |
| Define paired blind audits and workload formulas | Measure anchoring susceptibility and timing |
| Specify codebook refinement and version provenance | Conduct independent reviews, refine and validate codebook |
| Define statistical bounds and historical eligibility rules | Calculate actual historical estimates |
| Rebuild resolution matrix and document tests | Implement and validate research pipeline |

The objective is to freeze a coherent and executable research design, not to perform the entire research during proposal preparation. Do not reopen resolved design decisions without new evidence. Preserve the overall resource cap and apply existing de-scoping priorities if the measured workload exceeds it.

**Export note:** This document converts the preceding consolidation plan into standalone Markdown, replacing interactive displays with static examples and checklists. Candidate field names, date statuses and changed period assignments were inspected in the supplied CSV during export. Queue changes, proposed schemas, replacement passages and example code are recommendations, not applied changes or completed research validation. No source document was modified.
