# Where Motifs Gather — Research execution plan

## Thematic and symbolic transformations in English-language poetry, 1798–1929

**Purpose:** operational manual for executing the research proposal, from the completed computational pre-research to the final literary-historical study.

**Basis:** `where_motifs_gather_final_research_proposal.md`, especially §§4–9 and 12; the accompanying candidate register and stylometric handbook; archived `three_motif_harmonization_v3_1_1_closure.zip`, its upstream v3/v3.1 runs, and `motif_expansion_feasibility_review.zip`. The latest discussion of formal measures is incorporated below: stanzaic architecture is a principal structural control; mean line length is supplementary; refrain-sensitive recurrence is a principal H2 diagnostic, not a substitute for contextual interpretation.

This document operationalizes the proposal rather than introducing new hypotheses. File names, suggested task subdivisions, sample allocations and engineering examples below are proposed implementation choices unless explicitly identified as established proposal requirements. Freeze such choices before evaluation. No additional model inference, corpus admission, human annotation or historical verification has been performed in preparing this plan.

## 1. Research contract and starting point

### 1.1 Research questions and evidence

| Question | Hypothesis | Required result | Stage |
|---|---|---|---|
| RQ1: contextual identification | Foundation | Independently assessed motif presence, subtype and evidence; uncertainty retained | R1, R3 |
| RQ2: coverage of dominant topics | H1 | Weighted omission among supported positives, separately for primary facets and hard assignments | R3 |
| RQ3: textual distribution | H2 | Raw and repetition-sensitive recurrence; association with computational detection after structural controls | R2, R3 |
| RQ4: thematic relationships | H3 | Independent themes, supported links and functions, contrasted with mere co-presence | R4 |
| RQ5: historical transformation | H4 | Four-period descriptive trajectories and literary interpretation; at most two conditional prespecified contrasts | R5–R6 |
| RQ6: method complementarity | H5 | Matched-budget independent lexical, semantic and existing model comparisons | R3 |

RQ5 is the principal scholarly question. H4 is non-directional. A finding of continuity, coexistence, sparse evidence or author-specific variation is a legitimate result. The three families remain bells/chimes, flowers/gardens and birds/birdsong. Calendar periods: 1798–1839, 1840–1869, 1870–1899 and 1900–1929. The unit of sampling and principal literary coding is a poem–family pair; the unit of evidence is a span of canonical text; the unit of corpus construction is a retained text record. These are not interchangeable.

### 1.2 Established baseline (do not rerun merely to prepare research)

| Item | Frozen result |
|---|---|
| Core A | 12,123 poem records, 166 source volumes, 89 author labels |
| Lexical candidate pairs | 8,009 across 5,581 poems: bells 989, flowers 3,747, birds 3,273 |
| Independent segmentation | 103,830 exact-offset analysis blocks |
| D-ETM | 9,543 profiles; 2,580 missing, never zero-imputed |
| Uniform feasibility | 120 pairs, 79 present, 16 absent, 25 unresolved; 95 usable, 30 retained function proposals across 27 cases |
| Family usability | Bells 30/40, flowers 32/40, birds 33/40 |
| Function-proposal cases among positives | Bells 9/22; flowers 4/28; birds 14/29 |
| Supplemental adaptive repair | Same 120 cases, 82 present, 16 absent, 22 unresolved; 98 usable, 31 proposals; never an independent sample |
| Human development review | Prepared 48 cases; independent readings not yet completed |
| Historical source audit | Bounded 24 cases, not corpus-wide verified dating |
| Corpus B | 134 candidates, all pending; original discovery 56/78, proposed operational 57/77 subject to R2 confirmation |

The model's function proposals are not researcher-supported prevalence estimates. The 120-case enriched panel is not a random sample of the corpus. Preserve the uniform and adaptive outputs separately. Treat the earlier 8,955-poem/150-volume snapshot as historical pipeline provenance, not the present corpus.

### 1.3 Constraints and priorities

- Original English only for the main historical population; translations/adaptations and unresolved eligibility separately recorded. A collection date is not a verified poem or composition date.
- No new topic model training, exhaustive Gutenberg inventory, exhaustive candidate annotation, additional motif families, mandatory dependency parsing or acoustic dictionary pipeline.
- No corpus admission or replacement based on lexical hits, motif scores or anticipated functions.
- Human assessment, model output, automated admissibility and adjudication must remain different layers.
- All stages share one evaluation sample rather than creating independent annotation campaigns.

## 2. Work breakdown, dependencies and budget

| Stage | Weeks | Primary-researcher hours | Exit deliverable |
|---|---|---:|---|
| R1 — Literary validation | 1–5 | 40–60 | Locked development results, model and codebook decision, timing, candidate protocol |
| R2 — Corpus construction | 2–10 | 75–110 | Frozen A/B analysis frames, retrieval and formal features, sampling and precision plan |
| R3 — Distribution and retrieval | 10–15 | 55–85 | Held-out authorization, audit, H1/H2/H5 results |
| R4 — Themes and functions | 13–21 | 130–215 | Completed shared annotation table, H3 analyses, close-reading dossiers |
| R5 — Historical comparison | 19–25 | 65–95 | Tiered dating, H4 trajectories and conditional contrasts |
| R6 — Synthesis | 24–30 | 65–90 | Thesis, evidence register, reproducibility package |
| **Total** | **30 weeks** | **430–655** | **Approximately 14–22 active hours/week** |

Independent second reader: additional 5–8 hours plus brief coordination. Unattended GPU and batch processing are logged separately. Durations are indicative, not promises. R1 and motif-neutral R2 can overlap; final sampling cannot begin before R1 candidate protocol and R2 frame are frozen. R3 reference checks authorize (or restrict) assisted R4 work. R5 source checks can overlap late annotation without revealing historical metadata to blind readers. Do not open the historical evaluation labels before contrast and allocation lock.

### 2.1 Suggested internal allocation (hours, adjustable within stage totals)

| Stage | Task | Lower | Upper |
|---|---|---:|---:|
| R1 | First and delayed readings | 19 | 32 |
| R1 | Bounded preprocessing provenance audit | 4 | 6 |
| R1 | Packet/setup, comparisons, title/codebook tests, timing and decision | 17 | 22 |
| R2 | Candidate screening and replacement | 19 | 37 |
| R2 | Extraction, quality checks, reconciliation | 30 | 38 |
| R2 | Formal/retrieval processing and sampling preparation | 26 | 35 |
| R3 | Reference/audit and shared assessments | 35 | 55 |
| R3 | Retrieval/formal analysis and reports | 20 | 30 |
| R4 | Remaining shared assessments | 85 | 145 |
| R4 | Themes/functions analysis, coding and dossiers | 45 | 70 |
| R5 | Historical source checks including Tier 1 audit | 25 | 40 |
| R5 | Estimates, sensitivity and literary comparison | 40 | 55 |
| R6 | Writing, literature, synthesis and reproducibility | 65 | 90 |

This is one feasible subdivision of the proposal's envelope, not measured effort. Reallocate explicitly, never double count a reviewed pair. R3–R4 retain 65–100 hours for analysis (185–300 total less 120–200 assessment). At 12–20 min/pair, 500 pairs take 100–167 h and 600 take 120–200 h. The working target of 500–600 is not a compulsory minimum. Use mutually exclusive assessment categories: held-out references, initial/follow-up missed-by-all audits (unassisted), paired periodic audits, ordinary assisted, ordinary unassisted. Reconcile overlap by pair ID and measure the full procedure (including reveal, comparison, recording and adjudication) once. Compute hours = sum(count × measured minutes)/60 + non-overlapping additional adjudication/coordination hours. R1 measures unassisted, assisted, held-out-style reference and complete paired-audit timing on bounded development cases after independent locks; log actual distributions and overhead. Keep R3–R4 assessment allowance 120–200 hours within 185–300, retaining 65–100 analysis hours. Illustrative only: 600 pairs, 48 reference and 90 initial missed-pool cases at 16 min, 47 paired audits (ceil(0.10 × 462)) at 24 min and 415 ordinary assisted cases at 8 min = 110.93 hours before extra overhead; if 900 pairs and 180 missed-pool cases, 48 references + 180 missed at 16 min, 68 audits at 24 min, 604 assisted at 8 min = 168.53 hours. Freeze feasible allocation branches; extra checks displace unreviewed cases if required. 500–600 is a working target; 900 only if ordinary assisted timing approximately 6–10 min AND full measured workload fits. Reduce sample/optional work rather than weaken evidence or analysis reserve.

### 2.2 Working calendar

| Milestone | Indicative deadline |
|---|---|
| Source manifests, reader recruitment, masked packet and initial tests | Week 1 |
| Primary first-round lock; comparator inference and first Corpus B batches | Weeks 2–3 |
| 14-day minimum repeat interval observed; comparison, title ablation, R1 decisions | Weeks 4–5 |
| Remaining priority screening, targeted replacements, structural QA and freeze | Weeks 6–9 |
| Frame, sample branches, precision forecast and contrast lock | Week 10 |
| Initial missed-by-all audit, branch selection, held-out reference authorization | Weeks 10–12 |
| H1/H2/H5 analysis and shared annotation | Weeks 12–15 |
| Complete R4 shared assessment and literary dossiers | Weeks 13–21 |
| Tiered dating and H4 estimates | Weeks 19–25 |
| Final chapters, quality checks, release | Weeks 24–30 |

If delays occur: drop optional larger-model work and Appendix C diagnostics first; defer reserve books; forego additional audit waves; reduce formal contrasts to one or zero. Preserve the three families, four period bins, evidence standards, initial audit and principal descriptive/close-reading contribution.

## 3. Stage R0 — Initialize the research workspace (within R1/R2 budgets)

### 3.1 Inputs and archive verification

Use the latest complete submission as the specification. Keep the prior pre-research archives read-only. Inspect actual schemas rather than assuming proposed new field names match old exports. The closure archive contains `02_offline/annotations_dimensionwise.jsonl`, `02_offline/offline_summary.json`, `02_offline/evidence_registry_v31.jsonl`, `01_protocol/admission_policy_v311.md`, `07_readiness/closure_summary.json` and closure validation scripts under its run root. Retrieve the original prompts and codebook/addendum from upstream v3 and v3.1 archives; the closure is an offline normalization artifact and does not replace the original prompt record. The motif-expansion archive contains the lexical rules, `02_retrieval/poem_family_signals.csv`, `03_localization/hit_segment_mapping.parquet`, period/author summaries and model comparisons. Use the original frozen corpus and model exports in the project repository for full text, lineation, embeddings and profiles. Recover the actual masked panel and private key from the pre-research workspace; do not generate a new random 48-case panel because the exact membership is part of the benchmark.

1. Verify archive SHA-256 manifests and record source hashes, file sizes, and code revisions. Do not overwrite old runs. Recover the 120-case uniform records and 48-case selection key. Confirm 119 distinct poems in the 120-pair panel and preserve shared poem relationships.
2. Reconcile Core A counts, period counts (1,650/2,806/3,413/4,254), candidate totals and D-ETM coverage to the archived tables. Preserve exact text version identifiers. If an analytical view excludes records, record exclusions instead of editing baseline counts.
3. Lock the latest proposal, candidate CSV, handbook and codebook versions; record Python/dependency versions, model digests, operating environment and seeds. Record rights/ethics requirements and second-reader consent arrangements.
4. Confirm access to the remote GPU and all model files; run only exposed/synthetic fixture tests before evaluation. Previously completed v3.1.1 computational closure is retained. Check that current production drivers use its coverage and admission contracts; do not presume that archived smoke scripts are a production-ready final pipeline. Fix only necessary integration defects and record them separately from literary judgments.

Record run-to-protocol provenance: run_id, sample_id, codebook path/hash, addendum hash, prompt and schema versions, admission-policy version/hash, checkpoint and original text hash. Reconcile actual run manifests before asserting that human and model codebooks match; do not rewrite historical codebooks.

### 3.2 Proposed directory structure

```text
research/
  00_protocol/           # proposal, codebook, freeze manifest, criteria, hypotheses
  01_source_manifest/    # immutable input references and hashes
  R1_development/
    packets_public/      # masked texts/forms only
    keys_private/        # restricted mapping, never shipped to models/readers
    human_locked/        # original and repeat, second reader separately
    models_raw/          # immutable request/response bytes, settings and timings
    comparisons/        # only after independent locks
    decisions/
  R2_corpus/
    raw_books/ parsed/ qc/ registry/ formal/ retrieval/
  R3_evaluation/
    design/ audit_initial/ audit_followup/ reference_locked/ results/
  R4_interpretation/
    raw/ adjudicated/ evidence/ dossiers/
  R5_history/
    dates/ estimates/ sensitivity/
  R6_release/
  scripts/ tests/
```

Use relative paths; keep confidential reader mappings outside public exports. A configuration manifest should specify source hashes, rules, versions, allowed retries, seed(s), model digests, allocation branches and decision date. New runs write atomically, with immutable attempt identifiers and resumable manifests; reruns cannot silently select the most favorable response.

### 3.3 Data contract (logical schemas; implement adapters to actual inputs)

| Table | Primary key | Essential fields |
|---|---|---|
| `sources` | source_id | Gutenberg/other ID, author attribution, title, catalog URL, edition, first collection date, language evidence, screening decision and rationale |
| `authors` | author_id | documented gender, gender evidence URL/note, validation status, attribution type, region evidence; unknown/collective preserved |
| `poems` | poem_id + version_id | source ID(s), author ID(s), A/B membership, title kind, canonical text, hash, operational year/period, preliminary eligibility and flags, layout quality |
| `lines` | poem/version + line_id | original line index, stanza index, start/end offsets, original text, normalization version |
| `segments` | poem/version + segment_id | body offsets, segmentation type, text, line anchors, fallback flag |
| `retrieval` | poem/version + family | direct/ambiguous hits, method flags, scores, coverage and ranking, availability, exclusive stratum |
| `sample` | pair_id | poem/version, family, sampling phase, stratum, N and n, inclusion probability, selection seed, reference designation, split, branch ID |
| `judgments` | pair_id + assessor_id + round + protocol_id | presence, expression, subtype, extent, significance, theme(s), status per dimension, coverage, lock time, review minutes |
| `claims` | claim_id | pair, assessor, claim type, category, evidence IDs, relevance, competing reading, disposition |
| `evidence` | evidence_id | poem/version, anchor type, offsets, verbatim quote, normalization/verification status |
| `dating` | poem/version | original language, composition, first poem publication, first analyzed version publication, collection/edition dates, intervals, sources, tier, historical eligibility and period |
| `analysis_pairs` | pair_id | adjudicated judgments and weights, date/coverage flags, formal features, corpus and author/region identifiers |

Additional logical fields: `retrieval` stores model_id, representation-specific status and score availability; `sample` stores audit designation, batch and assistance mode; `judgments` stores title evidence category and principal body presence. A linked `blind_audits` table keyed by audit_id retains pair_id, family, dimension, batch, protocol, blind lock/evidence/judgment, model proposal, post-exposure judgment/evidence, change type/rationale, unsupported-shift flag, uncertainty change, comparison and recording minutes, total minutes, disposition. `dating` records date meaning, confidence and placeholder flags.

Arrays of themes and functions should have separate link/claim tables rather than duplicating sample rows during joins. Missing values are explicit, not zero. All keys and foreign keys checked. Body offsets are end-exclusive Unicode character positions in the frozen canonical body. Store title evidence separately with title offsets; never pretend a title span is a body quote. A valid title may contribute to literary interpretation under the final codebook, not to invented body occurrences.

## 4. R1 — Validate the interpretive procedure

**Objective:** decide which model-assisted dimensions can be used, and under what evidentiary conditions. This is development, not historical inference.

### R1.0 Bounded frozen-model provenance audit

Within R1 allocate 4–6 active hours (not additional): inspect actual archived Two-Tier normalization, embedding/tokenization and aggregation, HDBSCAN input/assignment/outliers, centroid construction and score semantics, D-ETM tokenizer, vocabulary, stopwords, stemming/lemmatization and missing-profile mechanisms. Inspect target facets F56, F04/F46/F53 and F06 with representative and contradictory development examples and original versus processed text. Record configuration, hashes, missing evidence and limitations in `frozen_model_provenance_audit.md`. No retraining. Keep audit outputs hidden from independent readers until lock.

### R1.1 Secure the independent reader and regenerate packets

- Seek a second reader familiar with literary analysis who agrees to 24 independently coded pairs (5–8 h). Record consent and actual time. If unavailable, declare single-reader exploratory fallback, not independent inter-rater validation. Prioritize overlap over the delayed repeat if necessary.
- Recover the exact 48 prepared cases: 16/family, one per family × four periods × four original retrieval strata (direct, ambiguous-only, model-only, neither). Keep all membership fixed. For the second reader select 24 in advance (8/family; 2 per family–period; balance original strata across periods). No selection based on model agreement or perceived difficulty.
- Regenerate title-inclusive packets for each reader: full body and genuine title if available, target family, neutral case ID, codebook and neutral training examples outside the panel. Hide author, collection, date, model outputs, strata, formal scores and previous judgments. Log recognized poems. Untitled texts stay untitled. Do not expose private keys or title-blind model outputs in reader materials.
- Use independent randomized order per reader and round; link with private keys only. Include all fields, evidence anchors, uncertainties and alternatives. Hash packet and answer template versions. Pilot the form on external fixtures, not on the 48.

### R1.2 Independent human assessment

For each pair:

1. Read complete text and title. Identify whether the target family is present, absent or uncertain, with context and evidence. Resolve literal/figurative/implicit distinctions where defensible.
2. Record subtype, extent/distribution and significance independently; a localized motif can be central. Bell/avian acoustic status distinguishes represented, imagined or recalled sound, silence, non-acoustic and unresolved/unspecified status. Floral acoustic status is not applicable.
3. Identify themes independently of motif scores. Record actual relationships separately from co-presence; a theme may exist without a focal motif.
4. Propose functions only with claim-specific support, including plausible alternatives. Do not infer symbolism from a word alone or require personification. Distinguish a completed no-supported-function assessment from unassessed/unresolved. Absent motif implies focal functions not assessed/inapplicable, not a zero-valued function observation.
5. Save exact quotes or annotated spans and full-text coverage notes; record elapsed active review time. Log ambiguity and recognition.

Lock the first 48 judgments and second-reader 24 independently before seeing model results or discussing disagreements. Repeat the primary 48 in a new random order at least 14 days after the actual first-round lock (not the intended date); no access to earlier answers. If repeat omitted, report reason. Adjudication after independent locks preserves every original response, alternate reading and unresolved difference; adjudicated label is not manufactured unanimous truth.

### R1.3 Four-model title-blind benchmark

| Checkpoint | New assessments | Condition |
|---|---:|---|
| Qwen2.5 14B | 0 | Reuse corresponding 48 uniform archived outputs from the 120 |
| Gemma 3 12B | 48 | Title-blind matched texts |
| Phi-4 14B | 48 | Title-blind matched texts |
| Mistral NeMo 12B | 48 | Title-blind matched texts |
| Total comparator assessments | **144** | 192 paired model–case observations including baseline |

Use each actual instruction-tuned checkpoint/quantization/digest; Qwen baseline is Q4_K_M. Match substantive prompts, original codebook/addendum, schema, two-stage procedure, canonical body and coverage. Record model-specific tokenizer/context limits; do not sacrifice full coverage to force a uniform token count. If equivalent coverage fails, keep all 48 in usability denominator and report comparable-coverage subsets separately. Preserve baseline original and normalized records separately; apply consistent dimension-wise admission to comparator outputs. Do not merge the five adaptive repairs into Qwen's uniform comparison. Log all raw bytes before parsing, attempt lineage, runtime, tokens, coverage, evidence matches, inference config and errors. Use bounded infrastructure retries for transport errors only; no selective retries for disagreeable literary answers. Do not leak reader keys or labels into model requests. Parallelize human review and model execution only while outputs remain isolated.

### R1.4 Compare and select a provisional model

Produce full 3×3 presence tables (Present/Absent/Uncertain) and explicit technical/unsupported dispositions; report unresolved-inclusive coverage and resolved-only agreement separately. Record reader–reader, primary test/retest, model–reader and model–model comparisons separately. On paired applicable subsets report subtype, significance, extent, acoustic status; use function and theme label crosswalks frozen for comparison, claim-level evidence relevance and substantive equivalence, not only string match. Empty–empty function sets are reported separately from agreement on actual functions. Show denominators by family, counts, uncertainty and familiar-poem sensitivity. Chance-corrected agreement where meaningful; small sample is a diagnostic, not a general accuracy benchmark.

Development usability target: at least 41/48 overall and 12/16 within each family. A usable judgment is admitted presence or absence, not confident output. Every admitted positive needs verified relevant evidence; every absence needs complete adequate coverage. Investigate every substantive disagreement; a quotation match alone is not contextual validity. Choose primary model using evidence quality, independent reader agreement, uncertainty, coverage and cost. Do not select by highest positive or function yield or by majority vote. Record ranking and reasons in `r1_model_decision.md`. If no model qualifies, use retrieval and researcher-led work. Agreement threshold(s) for final held-out approval by dimension must be recorded from R1 before held-out labels are seen; do not invent a universally validated kappa threshold.

### R1.5 Controlled floral title experiment

After independent locks and provisional checkpoint selection, run the same model with titles on all 16 floral cases. Compare with its matching title-blind outputs. Hold codebook, instructions, body, windows, evidence policy, configuration fixed; title availability alone varies. Log authorial versus editorial title status and no-title cases, and verify added tokens do not truncate body coverage. Report both intention-to-compare all 16 and actual authorial-title-present subset; no-title cases cannot measure a title effect. Track improvements, deterioration, unchanged, uncertainty and unsupported claims. Record evidence anchored in title separately from body. If the codebook or another substantive variable must change first, rerun both title conditions with the same revision; no cross-version attribution to title. Do not use this 16-case experiment to authorize all families. Optional larger/reasoning checkpoint only if unresolved shared limitations remain; cap at 16 floral pairs, exploratory, omitted first if resources limited.

### R1.6 Floral diagnosis, formal checks and freeze

Audit the floral 4/28 function-proposal anomaly without assuming low yield is an error. Review all 16 floral development cases alongside bell/bird cases: genuinely incidental, ephemerality, seasonal mourning/renewal, enclosure, metonymic association, contextual insufficiency, model-specific/shared omission, restrictive codebook or defensible ambiguity. For each case retain independent labels, relevant evidence, title effect, diagnostic category, adjudication and alternatives. Revise the codebook only after title test. Apply general rules consistently across families; record explicit shared function categories, family-specific categories and comparison crosswalks. No forced equal yield. Preserve old responses.

Integrate C1–C6 from the draft after both independent locks and paired floral title experiment: C1 distinguish theme, symbolic function, mechanism; C2 title-only/title-supported policy; C3 positive/negative/ambiguous boundary examples; C4 disagreement-source codes (definitions, evidence, model limitations, genuine ambiguity; allow multiple causes); C5 historical projection; C6 regression checks on development cases across all three families, with unchanged controls. Preserve previous codebook and label versions. During refinement and production adjudication distinguish textually/historically supported claims, explicitly framed modern critical readings with textual justification, and unsupported historical projection. Contemporary analytical frameworks are legitimate; claims about historical meanings, conventions or intentions require textual evidence and historical scholarship when materially dependent on context. Record evidence, possible projection, framing, alternative and disposition; reject or leave unresolved unsupported claims, not modern criticism as such.

Randomly designate 10% (round up; optionally 15% under prespecified criteria and available hours) of otherwise assisted production pairs before model-output exposure, distributed across production batches and families. Read independently, record and lock presence, significance, themes, functions, evidence and uncertainty; reveal the same frozen model proposal; record post-exposure judgments, changes, rationale and new evidence. Distinguish supported revisions, unsupported shifts toward the model, unchanged and unresolved judgments. Preserve both versions. Count each pair once; held-out references and initial missed-by-all audits remain independent, and are not automatically counted as ongoing paired audits. Report by family/dimension the agreement, unsupported-shift rate (unsupported shifts / comparable audited judgments), unsupported-positive rate and uncertainty changes with denominators. R1 calibrates tolerances, minimum audit counts, aggregation window and action rules from locked reader consistency and paired development checks before evaluation. If evidence is too sparse to calibrate, restrict assistance rather than invent thresholds. Suspend affected family/dimension on material deterioration, quarantine and blindly reassess affected batches, revert to researcher-led review and require fresh held-out validation or fallback before resumption. This monitors anchoring susceptibility, not a causal estimate of model-induced bias.

Record `r1_anchoring_criteria.md` and task-specific timing ledger (unassisted, assisted, reference-style and full paired audits); criteria include denominator, minimum comparable observations, drop from reader consistency, unsupported-shift/positive rates and suspension action. If no repeat baseline, document limitation and conservative restriction. Do not use held-out evaluation cases for calibration.

Check stanza/line preservation and repeated-line identification on a small development/exposed fixture set (see §5.4). After independent locks, time model-assisted verification on bounded development cases including reading, evidence review, disagreements and data entry. Record per-family and complexity timing distributions and actual total effort. Estimate directly observed joint eligibility/assessability yield with uncertainty; use scenarios, not independent multiplication of uncertain rates. Finalize candidate protocol, R3 readiness criteria, primary versus supplementary model roles, function categories and unresolved rules. Any subsequent substantive change requires a new version and fresh held-out check or fallback.

**R1 outputs:** locked packets and answers, consent/status record, raw comparator responses, matched tables, title paired results, floral diagnostic, codebook revision diff, workload and yield forecast, `candidate_protocol_manifest.json`, `r3_readiness_criteria.md`, `r1_completion.md`. Gate: development conditions satisfied or explicit reduced model scope; not yet authority for large-scale assisted interpretation. Preserve independent human records for later analysis.

## 5. R2 — Build and freeze the corpus and retrieval frame

**Objective:** broaden literary coverage, especially early periods, without selecting by motif outcomes. R2 may overlap R1; model comparison outputs do not determine book inclusion.

### R2.1 Prepare the priority queues

Read `Where_Motifs_Gather_Corpus_B_134_Candidates.csv` (60 columns: original 51 plus nine proposed screening/gender fields, including `operational_screening_wave`, `operational_screening_period`, `queue_revision_status` and `screening_order`). The companion register is the discovery shortlist, not an admitted list.

| Original discovery period | A source volumes | Original B candidates | Discovery wave |
|---|---:|---:|---|
| 1798–1839 | 17 | 25 | 1 |
| 1840–1869 | 22 | 31 | 1 |
| 1870–1899 | 42 | 49 | 2 reserve |
| 1900–1929 | 85 | 29 | 2 reserve |

Reconcile author identities and regional associations from bibliographic metadata. Fix order within period: prioritize previously unrepresented authors and documented regional deficits, stable candidate IDs for ties. Screen batches of 10–15 volumes. Catalog/edition confirmation, original English verse, preliminary in-period composition or admissible proxy, usable text quality and nonredundant content are admission criteria. 116 catalog/text records were located in preliminary discovery; 18 require checks. None has yet passed the actual admission process. Do not count anthology duplicates or standalone repeats as new eligible collections. Record excluded translations, adaptations, prose and uncertain items. Targeted searches replace rejected early books or fill documented gaps; no exhaustive catalog inventory. Reserve wave only if justified by metadata gaps and budget.

The original discovery allocation remains 56 early / 78 reserve (25/31/49/29). The expanded 51-column metadata snapshot contains 82 date-ready candidates (23 early, 59 reserve) and 52 temporal holds (33 early, 19 reserve); all 134 remain pending admission. Four date-ready records suggest provisional screening changes: B017 1798–1839 → 1840–1869; B057 1870–1899 → 1840–1869; B088 1870–1899 → 1900–1929; B133 1900–1929 → 1870–1899. The proposed operational queue is 24/33/48/29 (57 early / 77 reserve), subject to R2 contents confirmation and metadata-only ordering before motif outcomes. Preserve original allocation, all date evidence and pending holds; do not interpret screening priority as a poem date. `screening_order` remains unset until author/region reconciliation.

Use `analysis_year`/`analysis_period` only for defensible construction-stage assignments, checking `temporal_screening_status`, `date_precision`, `Year Meaning`, `Year Confidence` and evidence. `collection_year_supported`, `source_edition_year`, and `First Publication Date` describe distinct bibliographic assertions. `Resolved Year (best available)` is mixed-purpose metadata, not an analytical date: never assign a historical year from a placeholder, lower bound, candidate year or edition date alone (e.g., B048). Hold retrospective sources until an eligible subset is defensible; detailed poem/version verification remains sampled R5 work.

### R2.2 Extract, clean, reconcile

1. Save source bytes with catalog record, acquisition URL/time, edition evidence and hash. Prefer source formats preserving lineation. Inspect title pages, contents, headings, notes and verse boundaries.
2. Apply existing extraction/cleanup modules; separate authorial verse from editorial prose, OCR fragments, indices and duplicate table-of-contents entries. Preserve spelling, punctuation, lineation, stanza breaks and original title in canonical text. Normalized search representations must not overwrite canonical text.
3. Check all new source-level extraction summaries and representative poem boundaries, headings, verse/prose mixtures, very short/long pieces and uncertain layout. Record rejects and fixes; rerun affected sources deterministically.
4. Deduplicate within B and against A using canonical exact hash and existing near-duplicate procedures; manually inspect threshold-borderline and revision cases. Distinguish redundant copies from materially distinct versions. Reconcile author IDs, coauthors and source attribution; maintain source-to-poem mapping. Preserve Core A frozen snapshot, build a reconciled analytical view rather than delete archived records.
5. Assign preliminary operational periods consistently, separately flag unresolved dates/language. Final historical dating is sample-level R5, not corpus-wide manual work. Mark uncertain lineation and missing model profiles explicitly. Record construction eligibility separately from historical eligibility.

6. Add documented author gender, evidence URL/note, validation status and attribution type to the author table. Preserve unknown, anonymous and collective attribution; do not infer from names or use gender as admission gate. Retain source evidence and resolve conflicts at author identity level.

**Required files:** source screening log, replacement log, canonical poem registry, provenance table, duplicate/version ledger, layout audit and admission manifest. Accepted volume contributes eligible distinct content; keep actual count and poem count, not projected totals.

### R2.3 Diversity gate after each batch

Compute all-poem inverse Simpson effective authors and largest share for combined reconciled A + admitted B, separately per early operational period. No motif data used. Aim for effective authors ≥8, largest share ≤30%, ≥3 additional identified authors per early period outside Britain/Ireland with eligible distinct poems and documented literary associations; count US separately within outside group, prioritize broader traditions where feasible. Record unknown/multiple regional associations rather than invent them. Verify target definitions before opening motif results. Baseline effective authors 4.40 and 4.06, largest shares Hemans 41.1% and Dickinson 45.5%; recompute on reconciled operational population. Use primary reconciled author labels consistently (collaborative labels explicitly tracked); report alternative attribution sensitivity if material. Targets are planning thresholds, not proof of representativeness.

```python
# Illustrative metadata-only diagnostic; one row per eligible unique poem.
def author_diversity(frame):
    counts = frame.groupby('author_id', dropna=False).size()
    if counts.empty:
        return {'poems': 0, 'n_eff': None, 'largest_share': None}
    p = counts / counts.sum()
    return {'poems': int(counts.sum()), 'n_eff': float(1 / (p*p).sum()),
            'largest_share': float(p.max())}
```

Run on deduplicated construction-eligible rows with defensible period and reconciled identity; unknown identity/period cases reported separately, not treated as new authors. Prioritize remaining deficient period after one meets targets. Stop when targets met, eligible candidate supply exhausted or R2 time cap reached. Approximately 300 combined volumes is a ceiling, not requirement. Record unmet targets and fall back to author-balanced/leading-author sensitivity. Freeze admitted source list, reconciled poems and sampling coverage before looking at B motif counts. No book-selection probabilities: A/B are purposive collections, not random Gutenberg samples.

### R2.4 Formal feature implementation — bounded, useful to H2

Keep two mandatory feature families. Their contribution is structural and contextual, not automatic literary classification.

**A. Strophic architecture (principal structural control)**

- Preserve stanza-length sequence from genuine original blank-line boundaries (e.g., [4,4,4,2]), total lines/words, stanza count, mean stanza length, regularity/variable/undivided, layout confidence. Separate undivided short lyric and long continuous verse using a development-defined length rule. Named architecture is not genre or evidence of meter. Distinguish original stanzas from fallback four-line analysis blocks.
- Mean words/line is supplementary; do not automatically include word count, line count and their ratio together as regression predictors. Compute line-length variance only if useful and cheap; no new metrical pipeline. Record segment count and segment word/line length separately. For reconstructed/uncertain layout, mark formal features missing or flag sensitivity; do not silently treat reconstructed layout as original.
- Output `poem_form_features.parquet`, `segment_features.parquet`, with canonical offsets and provenance. Calculate all-poem feature distributions for corpus/period context; use for H2 controls and bounded H4 sensitivity.

**B. Refrain and line parallelism (principal H2 diagnostic)**

- Use the exact body lines and canonical line IDs. Preserve original text. Create a conservative search-normalized line representation (Unicode normalization, casefold, whitespace collapse; punctuation handling versioned). Never merge negation or truncate differing words. Record original/normalized matches separately. Ignore blank lines; do not turn zero-length features into false matches. Do not silently replace short lines with arbitrary neighbors.
- Baseline: exact repeated normalized lines, including nonadjacent lines and repetitions within same stanza. A repeated line is not necessarily a refrain: retain position and group membership, check recurring positional pattern separately.
- Approximate diagnostic: character-bigram cosine distance <0.30 (handbook development setting); compute within poem, exclude self matches. Use sparse counts, explicit threshold, stable ordering. For long texts use indexed/blockwise comparisons, record missed candidate risk/coverage; no mandatory dense all-corpus similarity matrix. Evaluate 0.20/0.30/0.40 as suggested development sensitivity, then freeze primary setting. Mark uncertain near matches. Prefer complete-link or representative-checked grouping (avoid transitive chaining of dissimilar lines). Retain pair edges and chosen group rule. Exact-only result is always available.
- Join verified motif evidence to line anchors (cross-line spans may map to multiple lines; count unique lines and separate occurrences). Calculate motif-bearing parallelism with denominator all distinct anchored motif-bearing lines; unknown anchor coverage flagged, no evidence = missing rather than 0. Lexical candidates yield preliminary lexical features; researcher-verified occurrences yield reference features. Do not silently substitute lexical hits for verified motifs. Title-only evidence has no body-line denominator; record separately.
- Distinguish raw multi-segment recurrence, repeated-line-associated recurrence and repetition-adjusted line-group diversity. The latter is a measure of repetition-adjusted textual recurrence, not proof of distinct meanings. An identical refrain can acquire different contextual meaning in successive stanzas. Human assessment determines whether a repeated group has different supported functions. Preserve raw recurrence and all source lines; no deduplication of repeated lines within poems.

Recommended outputs: `line_parallel_edges.parquet`, `line_repetition_groups.parquet`, `pair_distribution_features.parquet` with counts of hits, anchored lines, occupied segments, repeated motif-bearing lines, unique exact/near groups, fallback flags and coverage. Whole-poem parallelism = lines with a different matched line / eligible lines. Motif parallelism = motif-bearing lines with another matched motif-bearing line / anchored motif-bearing lines. Segment coverage = distinct occupied segments / total eligible segments. Report single-segment versus multisegment populations; raw occurrence counts and density per 100 words. Repetition-adjusted diversity may also be expressed as number of unique motif-bearing line groups, preserving distinction from number of occupied segments. Do not compare the two counts as if same unit.

```python
# Minimal exact-repeat baseline; illustrative adapter, no production API assumed.
from collections import Counter
import unicodedata

def normalize_line(s):
    return ' '.join(unicodedata.normalize('NFC', s).casefold().split())

def exact_repeat_features(lines, motif_line_indices):
    keys = {i: normalize_line(s) for i, s in enumerate(lines) if s.strip()}
    all_counts = Counter(keys.values())
    anchored = set(motif_line_indices) & keys.keys()
    motif_counts = Counter(keys[i] for i in anchored)
    return {
        'whole_poem_parallelism': (sum(n for n in all_counts.values() if n > 1)
                                  / len(keys) if keys else None),
        'motif_parallelism': (sum(n for n in motif_counts.values() if n > 1)
                             / len(anchored) if anchored else None),
        'unique_motif_line_groups': len(motif_counts) if anchored else None,
        'anchored_motif_lines': len(anchored),
    }
```

The illustrative code is not a final refrain classifier: it preserves punctuation, uses exact normalized lines, and assumes validated line indices; the production adapter must flag invalid anchors and coverage. Near-parallelism implementation can use `CountVectorizer(analyzer='char', ngram_range=(2,2))` and normalized sparse cosine, with a frozen analyzer/normalization; implement explicit handling of empty vectors and long poems. Do not use modern semantic embeddings to define repeated meaning by default.

**Formal QA tests (development fixtures, not held-out cases):** 4 quatrains vs 8 couplets of same line count; genuine undivided poem vs fallback segmentation; exact refrain with motif in 4 stanzas; varied refrain; lexical-similar but negated line; semantically different lines with shared characters; single stanza; single line; empty/uncertain layout; cross-line evidence; title-only occurrence; same line repeated with changing surrounding context; long poem whose indexed search is checked against exact subset. Check deterministic grouping, no self matches, correct denominators and missingness. Freeze definitions; optional dependency-based, concreteness, rhyme and phonetic features remain deferred.

### R2.5 Retrieval and model alignment

After corpus freeze, apply versioned lexical direct/ambiguous rules with boundary-aware variant handling and exact offsets. Use the archived motif lexicon as starting point; freeze revisions on development material only. Avoid using expected functions such as mourning as required retrieval terms. Build independent semantic retrieval using motif descriptions and verified development examples, not existing target facets; document embedding checkpoint, prompts/examples, normalization, pooling and thresholds. Keep author/near-duplicate separation for examples used in evaluation. Distinct method flags: lexical direct/ambiguous, independent semantic, primary facet, HDBSCAN hard, continuous affinity variants; D-ETM contextual only on common profiles. Retain original labels/unassigned and missing states separately.

Score A/B with equivalent frozen embeddings/centroids where feasible. Primary/hard/D-ETM assignments only when compatible out-of-sample inference exists, otherwise report unavailable and restrict comparisons. Raw centroid affinities are clipped cosine similarities, not motif probabilities. Compare weighted mean, maximum and background-adjusted affinity at prespecified matched budgets; account for poem length and segment count. Use stable tie-breaking by poem ID. Freeze all retrieval selections before audit; any new retrieval rule derived from evaluation is exploratory with fresh validation required. Define missed-by-all as not selected by any available prespecified retrieval method; preserve unavailability flags, and report coverage-stratified sensitivity. Do not impute a missing profile as a negative score.

Technical availability and computational selection precede literary omission. For discrete assignments use target assigned, other assigned, abstained/unassigned, missing compatible output; for continuous affinities use selected, not selected, missing score at the locked threshold/budget; for D-ETM use profile available/unavailable, with motif-specific detection only if a mapping is validated. R2 logs these statuses by method and corpus. R3 joins supported presence labels: among comparable covered motif positives distinguish detected, omitted by alternative assignment, and abstained; report missing coverage separately, never as omission or zero. State denominator and optionally report end-to-end non-detection including abstention. D-ETM remains contextual on common-profile subsets.

**R2 outputs:** frozen analytical A/B registry, screening and stop decision, all-poem diversity table, two formal feature families, frozen retrieval results and method availability, historical sampling frame, precision forecast. Gate: construction eligibility/deduplication/author/offset checks pass; documented target shortfall is acceptable. No false declaration of verified historical population.

## 6. R2→R3 — Lock the evaluation design before labels

### 6.1 Construct the frame

Create one row per unique poem/version × family for construction-eligible analytical records. Store operational period, corpus, author, region, retrieval flags and available methods. Keep the population to which sampling inference will apply explicit. Previously examined material is development; enumerate excluded pairs/poems and authors with reason. Author separation for held-out protocol evaluation where feasible does not require excluding all other authors from the population-estimation frame. Group near-duplicate versions/shared poem partitions. Any zero inclusion probability restricts the target population; do not claim full-frame estimates for omitted groups.

Define mutually exclusive retrieved strata from fixed method flags. Example implementation: direct lexical (subdivide with/without additional selection where feasible), ambiguous-only lexical (subdivide overlap if supported), nonlexical selected by semantic/model (record overlap), missed by all. The exact crosswalk and flag combinations must be documented before draw. Retain each original method flag for method comparisons. Allocate retrieved cases by family, operational period, corpus and author concentration class; sparse subdivisions may be merged with a documented metadata-only rule while retaining all target populations and nonzero sampling chances. Use fixed counts and SRS without replacement within strata or a documented probability design. No convenience selection of model-positive or narratively interesting cases for population inference. Literary dossier selection may be purposive and separately labeled.

### 6.2 Budget and precision forecast

Use measured R1 timing, joint-yield scenarios, source confidence, authors and frame sizes. As an illustration, 600 total − 90 initial audit = 510 retrieved; balanced average 42.5 retrieved per family–period cell. At 65% joint eligibility yield, approximately 27.6 assessable positives/cell, not 50. 500 total gives 410 retrieved and 22.2/cell. At 900 with 180 audits, 720 retrieved and 39/cell. These are planning scenarios, not empirical yields. R1 enriched panel cannot estimate unbiased corpus prevalence; simulate optimistic/central/pessimistic positive and assessability yields, author concentration and weights. Report plausible interval widths, expected event counts and uncertainty. In R1 and after R2, refine estimates from locked development material/metadata, not evaluation labels.

Use mutually exclusive assessment categories: held-out references, initial/follow-up missed-by-all audits (unassisted), paired periodic audits, ordinary assisted, ordinary unassisted. Reconcile overlap by pair ID and measure the full procedure (including reveal, comparison, recording and adjudication) once. Compute hours = sum(count × measured minutes)/60 + non-overlapping additional adjudication/coordination hours. R1 measures unassisted, assisted, held-out-style reference and complete paired-audit timing on bounded development cases after independent locks; log actual distributions and overhead. Keep R3–R4 assessment allowance 120–200 hours within 185–300, retaining 65–100 analysis hours. Illustrative only: 600 pairs, 48 reference and 90 initial missed-pool cases at 16 min, 47 paired audits (ceil(0.10 × 462)) at 24 min and 415 ordinary assisted cases at 8 min = 110.93 hours before extra overhead; if 900 pairs and 180 missed-pool cases, 48 references + 180 missed at 16 min, 68 audits at 24 min, 604 assisted at 8 min = 168.53 hours. Freeze feasible allocation branches; extra checks displace unreviewed cases if required. 500–600 is a working target; 900 only if ordinary assisted timing approximately 6–10 min AND full measured workload fits. Reduce sample/optional work rather than weaken evidence or analysis reserve.

Before initial audit labels: lock at most two H4 contrasts in total, function, family, early/late or other boundaries, target population, effect (risk difference), missingness, minimum useful precision and multiplicity (Holm for two tests). No requirement to select two; zero acceptable. Lock H1 meaningful omission threshold, H2 primary outcome/controls, H5 matched budgets, category equivalence rules and R3 readiness criteria. Pre-register sample allocation branches for 90/120/150/180 audit totals, conditional on trigger and hours. Freeze which planned not-yet-drawn retrieved slots are displaced, maintaining all supported cells and inclusion probabilities. If requested allocation impossible, document merge/restriction before drawing.

### 6.3 Draw initial audit then determine allocation branch

For each family draw 30 simple random pairs without replacement from the combined eligible missed pool (or census if <30); N from frozen frame; pi=min(30,N)/N. Record random seed and stable sort. Sample includes poems without D-ETM profiles, subject to actual selection definition. Audit family-level residual prevalence; not 30 per period. Annotate all selected pairs independently; any positive gets the same contextual/function/theme and date checks as retrieved cases. Count unresolved explicitly. Trigger investigation if ≥1 supported positive or ≥3 unresolved in initial 30. If resources allow, draw up to 30 additional non-overlapping cases for triggered family; otherwise record reason. Optional precision-only expansion must be declared before outcomes. Smaller census no further sampling. Keep initial and follow-up samples separate; follow-up not part of primary inference absent prespecified sequential estimator.

Finalize the corresponding predeclared retrieved allocation before drawing it. Example branch for 600 pairs: 90/120/150/180 audit leaves 510/480/450/420 retrieved. Use conditional inclusion probabilities for the retrieved stratum under realized branch. Do not drop already reviewed cases. Primary reference subset up to 48 is drawn within these existing probability samples, ideally 16/family across periods/retrieval strata. If drawing reference subset separately, calculate its overall inclusion probabilities and later remainder draw probabilities as part of a prespecified two-phase/partitioned design; easiest implementation is to draw full retrieved sample with known pi and designate a randomized balanced reference subset within it before inspecting labels. It contributes once with original evaluation weight to population analysis. If available missed cases enter reference, also retain their initial audit pi and full labels. Record any infeasible reference cell and author exclusions. No extra quota of 48 is added to total.

```python
# Example: stable SRS within a frozen stratum, not a full allocation engine.
import numpy as np

def sample_stratum(rows, n, seed):
    rows = rows.sort_values('pair_id').reset_index(drop=True)
    N = len(rows)
    if not 0 <= n <= N or (N and n == 0):
        raise ValueError('Invalid/uncovered target stratum; revise design first')
    if N == 0:
        return rows.assign(inclusion_probability=[])
    rng = np.random.default_rng(seed)
    chosen = rows.iloc[np.sort(rng.choice(N, size=n, replace=False))].copy()
    chosen['frame_N'], chosen['sample_n'] = N, n
    chosen['inclusion_probability'] = n / N
    chosen['weight'] = N / n
    return chosen
```

Use independently derived, recorded seeds for distinct strata; test reproducibility and sample uniqueness. `annotation_allocation.csv` contains stratum counts and branches, selected pairs, probabilities, frame hash and seed. Document variance treatment of the initial audit and conditionally drawn retrieved strata; use design-aware replicate or two-stage inference respecting adaptive allocation. For practical primary reporting, use initial-audit and retrieved stratum components, disclose conditional branch and uncertainty; if suitable variance method is unavailable, report descriptive estimates with sensitivity rather than misleading narrow intervals. Never pool outcome-triggered follow-up as fixed-n.

## 7. R3 — Held-out readiness, distribution and detectability

### R3.1 Authorize the frozen candidate workflow

First complete the up-to-48 reference subset (within budget) using title-inclusive independent researcher judgments locked before model outputs. Cases previously examined/near duplicates not allowed; author separation where feasible, record violations. Run final frozen checkpoint/codebook/configuration with coverage and exact evidence. Include bells/birds title-sensitive assessment; a small prespecified paired title-blind subset may test title effect without an extra human campaign. Assess the final configuration, not only original title-blind baseline. Overall usability ≥85% and each family ≥75% (round up actual denominators); report actual n and unresolved/technical failures. Apply prelocked R1 agreement and contextual support criteria by dimension, full negative coverage, positive support, unsupported functions/links; usability alone never authorizes. If second reader not available for reference, no held-out inter-rater claim. Authorize assistance only for dimensions supported; researcher remains final assessor. If fail, restrict model to evidence triage or researcher-led; substantive change after reference requires fresh held-out subset from remaining budget and revised cases become development for validation claims. Maintain distinction between independent reference labels and population estimates; if evaluation labels used for tuning, report their role and exclusions, never silently treat them as independent model-test data.

### R3.2 Shared annotation process

For every sampled pair apply common form described R1, with identical researcher evidence standard. Reference and initial audit independent; later assisted cases show authorized evidence suggestions only after initial reading/theme assessment. Hide date, period, retrieval ranking and function hypotheses while literary coding where feasible. Record assistance mode by dimension, disagreements and actual time; model proposals never automatically become researcher labels. For each raw response, verify against canonical text and store attempt/coverage, original model label, admission and final human judgment separately. Long poems require explicit coverage across windows; no local negative proves whole-poem absence. Stage A selects evidence; Stage B proposes claim-specific interpretation using verified IDs; do not allow hallucinated IDs or contradictory status. Valid presence can coexist with unresolved functions. Verify full coverage and contextual inspection for no supported function, not just zero proposed claims.

| Title-evidence category | Principal body-based analysis |
|---|---|
| Explicit body motif | Eligible when contextually supported |
| Implicit body motif clarified by genuine title | Eligible with body evidence |
| Motif only in authorial title | Flag separately; supplementary analysis |
| Motif only in editorial heading | Not automatically eligible |

Keep title/body offsets separate; record title kind, evidence status and principal presence. Apply the policy consistently to retrieval evaluation and annotation; title-only cases are not body positives. Do not retroactively change frozen feasibility labels.

Randomly designate 10% (round up; optionally 15% under prespecified criteria and available hours) of otherwise assisted production pairs before model-output exposure, distributed across production batches and families. Read independently, record and lock presence, significance, themes, functions, evidence and uncertainty; reveal the same frozen model proposal; record post-exposure judgments, changes, rationale and new evidence. Distinguish supported revisions, unsupported shifts toward the model, unchanged and unresolved judgments. Preserve both versions. Count each pair once; held-out references and initial missed-by-all audits remain independent, and are not automatically counted as ongoing paired audits. Report by family/dimension the agreement, unsupported-shift rate (unsupported shifts / comparable audited judgments), unsupported-positive rate and uncertainty changes with denominators. R1 calibrates tolerances, minimum audit counts, aggregation window and action rules from locked reader consistency and paired development checks before evaluation. If evidence is too sparse to calibrate, restrict assistance rather than invent thresholds. Suspend affected family/dimension on material deterioration, quarantine and blindly reassess affected batches, revert to researcher-led review and require fresh held-out validation or fallback before resumption. This monitors anchoring susceptibility, not a causal estimate of model-induced bias.

Recommended annotation batches of 25–50 (operational choice) with QA after each: confirm unique pairs, evidence offsets, missingness/uncertainty, codebook version, timing, no metadata leakage, unreviewed count. If systematic defects found, quarantine affected dimensions, correct uniformly and record version/reassessment; no silent post hoc reclassification. If time exceeds budget, narrow further using prespecified probability subset or declare narrowed frame/known inclusion probabilities; do not truncate by desirable outcome. Share R3/R4 table and R5 date work, not redundant coding.

### R3.3 H1 — hidden motifs

Use reference/adjudicated supported positives. For each family and method, estimate weighted fraction missing corresponding primary facet, hard assignment and other prespecified signal, on actual comparable coverage; report unassigned outliers, abstention and missing profiles separately. Show raw denominators, weighted totals, unresolved bounds, author sensitivity, population scope and confidence limitations. Do not treat model assignment as literary truth or lexical candidate overlap as recall. Compare actual missed passages and literary significance through case dossiers. If model coverage incomplete, give restricted comparable-set estimates plus missingness. Output `h1_omission_by_family.csv`, representative missed-case evidence and confidence/coverage notes.

### R3.4 H2 — textual distribution, repetition and detectability

Separate two questions: (a) how motif families differ in distribution; (b) how distribution relates to detectability. On confirmed positive pairs report raw occurrences, density, occupied segments, coverage, exact-repeat groups, motif/whole-poem parallelism and repetition-adjusted textual recurrence diagnostic with contextual checks. On all lexical candidates separately report pre-research-style proxy summaries. Compare recurrence by family on multi-segment eligible cases with direct-only/fallback/short-long sensitivity; retain single-segment cases separately. Use stratified weights and author dependence for evaluated pairs. Assess whether floral > avian > bell recurrence survives length, segmentation and refrain sensitivity; do not impose ordering.

For each chosen detection signal, define detectability outcome before evaluation; compare raw distribution and repetition-sensitive indicators. Proposed nested specifications: (1) motif distribution + family; (2) add poem word length, segment count and author dependence; (3) add selected stanzaic architecture and repetition variables where supported. Use mean line length only if useful, not redundant with word and line counts; avoid overfitting. Distinguish raw recurrence, repeated-line component, unique group counts and literary context; never assert identical lines have identical functions. Compare marginal effects/estimates and intervals rather than coefficients across incompatible models. If samples/author overlap too sparse, use weighted descriptive bins and matched descriptive comparisons rather than forced regression. Missing layout/anchors are not zeros. Whole-poem parallelism is contextual baseline; motif-bearing parallelism indicates participation in formal repetition; contextual group interpretation remains manual. Formal adjustment is association/sensitivity, not causal proof. Output `h2_distribution.csv`, `h2_refrain_sensitivity.csv`, `h2_detection_models_or_descriptive.csv` and illustrated cases of repetition with changed meaning.

### R3.5 H5 — complementary retrieval

Compare each method and union at prelocked equal selected-poem budget or measured review cost. Record method selection sets, ties, overlap, supported precision/recall/omission with weighted reference estimates, additional supported passages, cost and availability. Use matched common-profile subset for D-ETM comparisons, never missing=0. Report full union coverage and residual prevalence in missed pool. For zero positives/all resolved initial n=30 per family, one-sided 95% binomial upper bound 1−.05^(1/30)=9.50%; exact finite-population limit as appropriate. If unresolved, compute lower/upper observed counts and conservative intervals; do not give zero-positive bound as if all resolved. 60 fixed n would give 4.87% only under appropriate fixed design, not after outcome-triggered stopping. Residual prevalence in unselected pool is not overall false-negative rate; estimate missed totals with weights and combine retrieved totals to assess recall with uncertainty. For H5 use only locked methods; new rules prompted by errors are future development.

For the initial fixed family-level SRS without replacement use exact hypergeometric confidence limits on missed positives (conservatively count unresolved as positive for an upper bound and negative for a lower bound). At zero positives and all resolved, binomial upper approximation 1−0.05^(1/30)=9.50%; a zero-only bootstrap is inadequate. For retrieved estimated positives R and function-positive total A, an upper missed-positive count U implies omission-only sensitivity [A/(R+U), (A+U)/(R+U)] when R>0 and 0≤A≤R. Prevalence bounds use missed counts divided by the actual frame size; recall of the retrieval union uses R/(R+U) to 1 if no lower missed bound. For nonzero audit positives use the design-weighted estimate and lower/upper missed-count limits, not the zero formula. Incorporate retrieved-stratum sampling uncertainty using design-aware intervals and conservative joint confidence sets (e.g., allocate alpha across components for simultaneous coverage); unresolved presence/function and date eligibility require separate or joint worst/best-case scenarios. These omission-only limits are not complete confidence intervals. Pooled family bounds do not provide four independent period bounds: constrain period-specific missed totals jointly by the family limit and period pool capacities, including uncertain dates, or explicitly restrict historical estimates to retrieved eligible cases and report the omission diagnostic. Do not pool adaptive follow-up naively.

**R3 outputs:** sampling register, initial/follow-up audit reports, `r3_authorization.md` by dimension, H1/H2/H5 tables/figures, verified shared evidence, code/feature QC report. Gate: either authorized bounded assistance or declared researcher-led fallback; no requirement for strong or positive results. All tables state population, numerator/denominator, coverage, weights and uncertainty.

## 8. R4 — Themes, supported functions and close reading

**Objective:** answer RQ4/H3 and build the evidence for H4 without creating another annotation campaign. Continue the same probability sample, preserve audit/reference pair IDs and weights. R4 begins only under R3 authorization/fallback.

1. Complete remaining pairs with full poem and title, the frozen codebook and appropriate model assistance. Track total assessment count, active time, unresolved statuses and historical source needs. Keep theme coding independent of retrieval scores and, where feasible, assess general themes before focal interpretation. Theme assessments for motif-negative cases are essential for thematic specificity.
2. Distinguish actual links from mere co-presence: direct, contextual, incidental, absent, uncertain under frozen definitions. Link each claim to evidence and reasoning; alternative interpretations retained. Do not assume all themes in positive poems are motif functions. Distinguish subtype, expression, significance and extent. Keep multiple functions, cross-family comparable categories and family-specific meanings; no forced exclusive categories or percentages summing to 100%.
3. Function assessment categories distinguish supported event, adequately assessed no event, unresolved and inapplicable. For a particular function, a different retained function is not evidence that this function is absent unless the function dimension was adequately assessed. Uncertain presence cannot support final focal functions. Absent motif is outside conditional function denominator. Separate incomplete coverage/unsupported quote from genuine defensible ambiguity.
4. Review evidence using exact anchors; every admitted source-backed claim must link to a valid passage and contextual justification. Reject fabricated text, keep proposal ledger. Adjudication never overwrites raw reader/model decisions. Audit cross-family consistency and inspect floral conventionalized functions without boosting yield. Any category revision applies to all affected cases or is exploratory under separate version; no mid-study tuning to historical pattern.
5. Construct tables of themes among positive and negative pairs, thematic specificity, supported links and functions by family; use proper weights and common comparable populations, uncertainty and missingness. Compare with computational co-presence only as secondary diagnostic. Poem-level dependence arises when more than one motif family occurs in one poem; don't count those rows as independent authors or observations for inference.

### 8.1 Close-reading dossiers

After annotation locks, use optional literature-informed prompts in dossiers, not required codes or reader-packet cues:

| Perspective / scholarship | Prompt |
|---|---|
| Soundscapes (Picker; Grande and Raz; Boutin) | Ritual, communal time, warning, memory or disruption? |
| Floral conventions (Seaton; Maxwell) | Conventional emblem, poetic self-representation or contextual image? |
| Decadent/material ecology (Denisoff; Dawson) | Decay, ecological entanglement, animal materiality or fragility? |
| Women's nature poetry (Moine) | Historically situated gender conventions or social identity? |
| Metapoetic voice (Karlin; Maxwell) | Song, silence, vocation or limits of representation? |
| Transnational poetics (Rudy; Gibson; Ramazani) | Regional ecology, colonial histories and local conventions? |

Record relevant scholarship and evidence, alternative reading and historical framing only where applicable; do not force predicted historical change.

Suggested initial dossier plan: 12 family–period cells; aim for 1 representative supported case per available cell, then 4–8 cross-family/contradictory examples if budget permits. These are suggested purposeful selection counts, not statistical samples or compulsory quotas; absence of assessable case is itself documented. Avoid overrepresenting leading authors. Include same motif different functions, same function different motifs, negative/inconclusive findings, hidden motif despite dominant topic, repeated image with altered context, conventionalized floral case and regional examples where evidence supports them. Select after relevant labels lock; record selection rationale, not only convenient illustrations. No automatic inference from title, terminal rhyme or repeated line.

Dossier template:

```markdown
# Case identifier / family
- Poem, author, source edition and text-version ID:
- Date evidence, operational versus historical period, confidence:
- Complete poem reference and verified excerpts (offsets):
- Motif presence, subtype, expression, significance and distribution:
- Stanza and repetition context; raw vs grouped line measures:
- Independent themes and actual motif–theme relationship:
- Supported symbolic function(s) and textual argument:
- Alternative reading / ambiguity / incidental interpretation:
- Relevant literary tradition, genre/form and historical context:
- Computational retrieval and omission (revealed after judgment lock):
- Relation to H3/H4 and limitations; reason selected:
```

Use scholarly literature to interpret evidence, not to fill unsupported functions. Account for local ecological referents and colonial/national contexts. Record rights and citations for excerpts. Dossiers substantiate mechanisms and exceptions; they do not estimate population rates.

**R4 outputs:** final shared adjudicated table, evidence and claim ledgers, function vocabulary/crosswalk, theme association and specificity tables, function/assessability summary, case dossiers, review timing and completion log. Gate: all primary pairs accounted for (completed or explicit unresolved/technical/nonresponse); every supported claim anchored; no undocumented category changes; budget respected. Unresolved is legitimate, not a failure to force labels.

## 9. R5 — Historical eligibility, estimates and robustness

### R5.1 Two-tier dating

Apply identical rules to positive, negative, retrieved and initial-audit cases; historical comparison populations only. Maintain separate composition, first poem publication, first publication of analyzed version, original collection and edition dates; operational year is preliminary. Primary historical assignment uses sourced first publication of analyzed version or defensible within-period proxy/interval. Original English and in-period composition eligibility separately documented. No translation/adaptation in main population.

- Tier 1: original non-retrospective single-author collections, reconcile first-edition catalog/title page and contents, check earlier publication and revisions; allow period proxy only if no known plausible cross-period conflict. Flag proxy, never claim verified individual first publication.
- Tier 2: retrospective/collected editions, known revisions, conflicts, unclear original language/composition, within five years of boundaries or plausible crossing; seek poem-level bibliographic evidence, version/variant and date intervals. Cite record and evidence, reason for period. Exclude unresolved crossing/version/language from principal historical estimates, report uncertainty.
- Audit prespecified stratified 10% Tier 1, minimum 20 where available across periods/corpora (cap at population size); escalate affected source class on material discrepancies. Use shared-source verification where possible. Provisional R5 manual date cap 40h including audit, about 120 checks at 20 min if that were the only task; actual capacity lower with audit and difficult cases. Track active minutes. Reduce comparison scope and document incomplete eligibility, rather than assign unsupported dates. Reassign operational to historical period explicitly; sample weights still based on original design strata. Record exclusions and reasons.

Output `historical_date_register.parquet`, `date_evidence.md`, `tier1_audit.csv`, eligibility/period migration matrix and source confidence counts. Keep Core A and prior feasibility figures unchanged.

Use `analysis_year`/`analysis_period` only for defensible construction-stage assignments, checking `temporal_screening_status`, `date_precision`, `Year Meaning`, `Year Confidence` and evidence. `collection_year_supported`, `source_edition_year`, and `First Publication Date` describe distinct bibliographic assertions. `Resolved Year (best available)` is mixed-purpose metadata, not an analytical date: never assign a historical year from a placeholder, lower bound, candidate year or edition date alone (e.g., B048). Hold retrospective sources until an eligible subset is defensible; detailed poem/version verification remains sampled R5 work.

### R5.2 Estimands and primary descriptive analysis

Use researcher-adjudicated labels exclusively for principal estimates. Machine-only projections and misclassification-error propagation are optional supplementary analyses, with uncertainty in error estimates and subgroup variation explicitly addressed. For the initial fixed family-level SRS without replacement use exact hypergeometric confidence limits on missed positives (conservatively count unresolved as positive for an upper bound and negative for a lower bound). At zero positives and all resolved, binomial upper approximation 1−0.05^(1/30)=9.50%; a zero-only bootstrap is inadequate. For retrieved estimated positives R and function-positive total A, an upper missed-positive count U implies omission-only sensitivity [A/(R+U), (A+U)/(R+U)] when R>0 and 0≤A≤R. Prevalence bounds use missed counts divided by the actual frame size; recall of the retrieval union uses R/(R+U) to 1 if no lower missed bound. For nonzero audit positives use the design-weighted estimate and lower/upper missed-count limits, not the zero formula. Incorporate retrieved-stratum sampling uncertainty using design-aware intervals and conservative joint confidence sets (e.g., allocate alpha across components for simultaneous coverage); unresolved presence/function and date eligibility require separate or joint worst/best-case scenarios. These omission-only limits are not complete confidence intervals. Pooled family bounds do not provide four independent period bounds: constrain period-specific missed totals jointly by the family limit and period pool capacities, including uncertain dates, or explicitly restrict historical estimates to retrieved eligible cases and report the omission diagnostic. Do not pool adaptive follow-up naively.

For each family, corpus and four historical periods distinguish:

| Quantity | Meaning |
|---|---|
| P(M=1 | t) | Motif prevalence |
| P(T=1 | M=1,t) | Thematic association |
| P(T=1 | M=1,t) − P(T=1 | M=0,t) | Thematic specificity |
| P(F_k=1 | M=1,t) | Supported function prevalence (principal H4) |

Use eligible realized frame, including supported positives from the initial missed audit. Let w=1/pi. Estimate totals with sampling weights and ratios of totals; primary function estimator is sum(w M F_k)/sum(w M) for complete data. Outcome-triggered audit follow-up excluded from primary estimates unless valid prespecified sequential design. Report complete-assessment ratios and unresolved weighted mass, best/worst-case bounds for unknown function among known positives; joint presence and dating sensitivity separately. If whole-frame estimate unstable or audit positive cannot be assessed, state retrieved-only target and residual omission uncertainty, never silently call it full prevalence. A zero sample audit count is not zero population positives. Dates may change operational strata; retain original inclusion weights.

```python
# Illustrative complete-assessment ratio and function-only bounds.
# Input: historically eligible known motif-positive primary sample;
# one row/pair; function_status in {'supported','assessed_no','unresolved'}.
def function_summary(df):
    known = df.function_status.isin(['supported', 'assessed_no'])
    yes = df.function_status.eq('supported')
    unk = df.function_status.eq('unresolved')
    assert (known | unk).all()   # resolve inapplicable/other cases upstream
    w = df.weight
    assert w.notna().all() and (w > 0).all()
    total, assessed = w.sum(), w[known].sum()
    positive, unknown = w[yes].sum(), w[unk].sum()
    return {'n': len(df), 'assessed_n': int(known.sum()),
            'event_n': int(yes.sum()), 'complete_case': positive / assessed if assessed else None,
            'lower': positive / total if total else None,
            'upper': (positive + unknown) / total if total else None,
            'n_eff_weights': total**2 / (w*w).sum() if total else None}
```

This example does not handle uncertain presence, inapplicable categories, dating uncertainty or survey variance; handle each explicitly before using it. Function-specific applicability defines denominator and scope; report inapplicable mass and do not exclude unassessed as inapplicable. Produce all four-period trajectories for each comparable function/family, even when sparse; mark insufficient estimates, counts and intervals rather than extrapolate. Report observed/weighted counts, author count, effective n=(sum w)^2/sum w^2, missingness and actual assessability. Weight dispersion n_eff is not author-cluster effective n. Use design-aware uncertainty (strata, initial audit, conditional retrieved draws, author and shared poem dependence); do not use ordinary independent-row bootstrap. If feasible implement replicate weights/design resampling preserving sampling strata and clusters, with simulation checks of small samples and cross-stratum authors. If dependence/complex design cannot be adequately represented, report descriptive estimates and clearly bounded uncertainty rather than unsupported confirmatory p-values.

**Implementation aid:** `planning_checks.py` supplies tested exact marginal finite-SRS count limits, omission-only sensitivity and workload arithmetic. The tests use synthetic counts; design-aware retrieved variance, simultaneous intervals, period allocation and final analysis joins still require implementation and validation. Use alpha allocation before combining marginal bounds.

### R5.3 Sensitivity plan

Bound author-gender sensitivity to documented composition by period, poem/author-weighted comparisons, function distributions in adequately covered groups, and selected close readings; preserve unknown/collective categories, distinguish author from speaker/audience and do not add gender interactions or hypotheses. Finer decade/continuous-year or wartime sensitivity requires verified poem-level date precision (not period-only proxies), adequate event counts and author coverage; otherwise retain four-period descriptions.

Required comparisons: A and B separately, combined eligible target, previously unseen B authors where adequate; raw weighted and equal-author-weighted (compute author-level weighted rates then average eligible authors), leading-author exclusion, leave-one-author-out, verified dates only vs flagged proxies, layout/length/form and subtype controls, missing profile strata, unresolved bounds. Report region-by-period composition and British/Irish subset; other adequately represented traditions analyzed separately. Do not force one British chronology onto colonial/settler/US poetry. Multiple/unknown regions explicit; rare strata descriptive. Adjacent pooled early/late contrasts do not erase four-bin trajectories. Additional decade/continuous or wartime subdivisions only under the precision, events and author-coverage conditions above; exploratory/sensitivity. Within-author comparison only where adequate spanning works; author and period inseparability limits independent period interpretation. Form may be part of historical change, so present unadjusted and form-sensitive comparisons rather than treating it solely as nuisance.

### R5.4 Prespecified contrasts and regression gates

At most two contrasts total locked before evaluation (or none), using shared eligible function meanings, primary risk difference, author/poem dependence and weights; Holm adjustment if two formal tests. Check realized precision, author/event support and missingness before confirmatory claims; if fail, report interval/descriptive result, not alternative significance search. Example early vs late within one family for one validated function is only a template; do not choose actual contrast based on evaluation outcomes.

Full family × period adjusted logistic regression is a stretch analysis only under demonstrated 900-pair ceiling and proposal gates: ≥50 assessable dated positives per included cell, ≥10 events and ≥10 non-events for function, ≥10 authors per cell, ≥30 overall independent author clusters; sufficient weighted effective n, parameter/event support (aim ≥15 events and non-events per effective parameter), overlap, no separation, simulated precision. These are minimum screens, not power guarantees. Narrow adjusted models require independent support. A 65% joint yield at 900 with 180 audit cases gives only 39/cell; full interaction is unlikely. Do not add predictors simply because calculated. Use the proposal's planning power table (hypothetical 14.3% baseline, 241/116/70 independent positives per group for 10/15/20-point changes; illustrative design effect 1.5 gives 362/174/105); this is not measured prevalence or clustered-interaction power. Document what was not fitted and why.

**R5 outputs:** date register, migration/eligibility audit, four historical estimands, function trajectories, prespecified contrast report, sensitivity tables, uncertainty/missingness report and `h4_model_gate.md`. Gate: every primary result has clearly defined population and evidence/eligibility; descriptive results remain valid when regression omitted. No causal period claim.

## 10. R6 — Synthesize and release the research

### R6.1 Literary argument

Write around RQ5, not the order in which software was run. Explain how evidence separates motif frequency, distribution, thematic association and symbolic role. Integrate three families: human-made sound, living nature and poetic voice. Connect recurrence with form and meaning, including cases where identical refrains acquire different functions. Discuss continuity, transformation, exceptions and insufficient evidence; distinguish changing corpus composition from changing literary conventions. Compare regional/ecological contexts and textual versions with scholarship. Do not interpret decreases in motif frequency as decreases in conditional function without evidence. Use distant reading to identify patterns, close reading to interpret particular cases; do not assert universal trajectory beyond realized corpus.

### R6.2 Proposed thesis structure

1. Literary question, theoretical framework and scholarship (including motif/topos distinction, sound studies, floral and avian poetics, global Anglophone contexts).
2. Corpus, provenance, methodological separation and validation (brief pre-research summary; appendices for technical details).
3. Hidden motifs and retrieval complementarity (H1/H5), textual distribution and refrain/form (H2).
4. Thematic relationships and supported functions (H3).
5. Comparative historical interpretation (H4), robust patterns, exceptions, uncertainty and close readings.
6. Discussion, limitations, contribution and future work.

Verify cited literature against consulted texts as appropriate; bibliographic metadata alone is not proof of theoretical interpretation. Cite primary poem editions and dates with evidence; document rights. Avoid internal repair vocabulary in academic prose; archive technical details separately.

### R6.3 Deliverables and dashboard

| Output | Contents |
|---|---|
| Thesis manuscript | RQ/H mapping, findings, evidence and limitations |
| Supplement | Methods, codebook, sample design, thresholds, dates, decision gates and reproducibility |
| Dataset release | Eligible records/IDs, permitted text/evidence, weights, final status, provenance and anonymized reader outputs consistent with consent |
| Figures | Counts/coverage, localization and repetition sensitivity, matched budgets, thematic specificity, function trajectories, author/region sensitivity; label uncertainty and populations |
| Reproducibility | Configs, source/derived manifest, environment, scripts, tests, run instructions, data dictionary |
| Dashboard | Synchronize latest motif tab with correct snapshots and realized R1–R6 status; preserve pre-research labels |

The existing dashboard synchronization note remains pending until the actual current `index.html` is available. Do not replace the newer motif dashboard with an old HTML snapshot. Do not publish masked packets/keys or private reader materials before locks or without consent. Distinguish completed, planned and unavailable data. Visualizations with sparse denominators or missing data must show uncertainty/missingness, not colored zeros. Publish actual realized Corpus B, not 134 as admitted.

## 11. Quality assurance, decision gates and daily work tracking

| Gate | Evidence required | Failure response |
|---|---|---|
| G0 inputs | Hashes, schema/key/offset checks, baseline counts | Recover exact sources; do not reconstruct from summaries |
| G1 independent development | Locked 48, reader overlap status, model comparison, title experiment, codebook/timing decision | Single-reader exploratory, restricted model role or smaller sample |
| G2 corpus freeze | Reconciled eligibility, duplicate ledger, metadata-only batch order/stop, coverage | Accept documented diversity shortfall; exclude unresolved construction records |
| G3 design lock | Frame counts, inclusion probabilities, branch rules, contrasts and precision forecast | Restrict estimand or revise design before labels |
| G4 final workflow | R3 held-out usability, evidence and reader agreement by dimension | Restrict assistance or researcher-led; fresh reference only within budget |
| G5 annotation integrity | Shared table complete accounting, evidence validity and explicit uncertainty | Quarantine affected dimensions, consistent versioned correction |
| G6 historical eligibility | Tiered dating, migration and unresolved exclusions, valid weights | Narrow target; descriptive/verified-only sensitivity |
| G7 inference | Realized counts, author clusters, precision and model gates | No unstable regression; report descriptive or inconclusive results |
| G8 release | Reproducible tables, citations, source and privacy checks | Correct documentation; no unsupported claims |

Supplement existing G0–G8 gates: G0 source hashes and run/codebook mapping; G1 paired title experiment before codebook revision and R1 timing/tolerance lock; G2 preserved candidate identities, operational queue and placeholder safeguards; G3 probability allocation branches, audit design and full workload frozen; G4 independent dimension-level authorization; G5 immutable pre-exposure locks, paired change records and suspension/revalidation; G6 historical eligibility and precise-date flags; G7 missed-pool uncertainty, restricted target labels and researcher adjudication; G8 preservation, bibliography and traceability checks. These are specified checks, not evidence that research gates passed.

### 11.1 Required automated checks

- Unique canonical IDs; referential integrity; exact text hashes; no overlap of held-out/development near duplicates; shared poems tracked. All 134 shortlist IDs retained in candidate log even if rejected; no false admitted status.
- Raw baseline numbers and uniform/adaptive separation reproduced; no missing profile converted to zero; title-body spans distinguishable; each body quote equals canonical slice. Invalid evidence IDs rejected; whole-text coverage verified for negative; uncertain/unassessed not recoded as absent; absent motif no focal function; floral acoustic inapplicable; no-supported-function only when sufficiently assessed.
- Formal features: stanza vs fallback distinction; repeated lines retained; no self comparisons; duplicate line IDs invalid; missing anchors and denominator 0 explicit; deterministic grouping; word/line ratio consistency; test long poems and near-line variants.
- Sampling: frame hash, unique pair IDs, valid pi in (0,1], known N,n; same seed same draw; reference counted once; audit follow-up flagged and excluded primary; branch frozen before retrieved draw; exclusions declared, no zero-probability targets. Check weighting on toy strata and multiple functions; avoid row multiplication; date changes do not change design pi.
- Historical: no unverified cross-period admission; original-language flags; Tier 1 audit achieved or deviation; unresolved dates separately reported; author/corpus/region counts reconcile; no claim of unqualified full-frame prevalence from complete-case only.
- Report: every table caption names unit, population, status, denominator, coverage and method version; every number reconciles source output; every claim traceable to evidence; no hidden retroactive codebook change. Regression prohibited unless gate record supports.

Add automated checks for old CSV cell identity, 134 unique IDs, historical wave counts 56/78, provisional queue counts 57/77, all admission statuses pending until assessed, one workload record per pair, immutable audit locks and timestamp order, valid model-specific statuses, no placeholder historical dates, no title-only body positives, and bounds edge cases (census, zero positives, unresolved, nonzero positives, adaptive follow-up kept separate).

### 11.2 Weekly progress report template

```markdown
# Week ___
- Active primary-researcher hours (by stage); second-reader and GPU separately:
- Completed tasks and output paths/hashes:
- Input/decision changes since last week (reason and approval):
- Corpus screening: candidates processed/admitted/rejected/pending, all-poem diversity, hours:
- Assessments: initial audit / follow-up / reference / retrieved, unique total, unresolved, time distribution:
- Validation gates: pass / restricted / pending, evidence and decision:
- Remaining annotation capacity and analysis reserve:
- Date checks and remaining budget:
- Risks/blockers and approved de-scoping:
- Next work package and its dependencies:
```

Do not optimize literary outcomes in the tracker. Monitor rates for quality and workload only; if sampling allocation is locked, changes must obey its declared rules. Freeze decisions as dated records, preserve raw and derived artifacts separately.

## 12. Immediate action checklist (start here)

- [ ] Verify and freeze latest proposal and all actual pre-research archive inputs; recover exact 48-case panel and reader keys.
- [ ] Check production integration of v3.1.1 coverage/admission finalizer on exposed fixtures; no new full 120-case rerun.
- [ ] Recruit second reader for 24-case overlap or declare exploratory fallback.
- [ ] Regenerate title-inclusive human packets, keep model benchmark title-blind, train on external neutral examples.
- [ ] Begin first independent 48-case human review; lock without model outputs; schedule repeat from actual lock date.
- [ ] Run 144 matched comparator assessments independently (Gemma, Phi-4, Mistral NeMo); reuse uniform Qwen subset.
- [ ] Start metadata-only reconciled early Corpus B screening in parallel, with recorded candidate order and hour cap.
- [ ] Lock independent judgments, compare, select provisional model, run 16 floral title pairs (new title-inclusive condition only if matching baseline), diagnose floral codebook, finalize formal feature rules.
- [ ] Measure assisted review time and jointly forecast annotation/dating yield; freeze candidate protocol and held-out authorization criteria.
- [ ] Complete R2 extraction, duplicate/author/language/date screening, diversity stop, two formal families and retrieval freeze.
- [ ] Lock population/strata/weights, audit branches, reference design and at most two historical contrasts before evaluation labels.
- [ ] Draw initial 30-per-family missed-by-all audit; select permitted allocation branch, then retrieved probability sample and reference designation.
- [ ] Complete R3 held-out assessment, authorize dimension-specific assistance or researcher-led fallback.
- [ ] Execute shared R3–R4 assessment, H1/H2/H5 and H3; preserve analysis reserve; close-reading dossiers.
- [ ] Verify sampled dates, compute historical H4 descriptive trajectories and sensitivity; run contrasts/models only if prespecified conditions pass.
- [ ] Write and validate final thesis, archive artifacts, synchronize actual latest dashboard when available.

## 13. Open decisions and limitations before execution

The final proposal specifies the research logic and minimum gates but not every operational choice. Confirm R1 reader availability, exact available model checkpoint/quantization and full-text coverage, final shared codebook categories, author-held-out reference availability, practical reader-agreement criteria, exact sampling allocation, contrast/precision thresholds and measured review speeds. The plan suggests a metadata-only batch order, formal diagnostic implementation, example allocations and dossier count; these must be registered/frozen before relevant data are opened. No new external studies are asserted here. The Python snippets are illustrative interfaces, not a tested production pipeline. Confirm repository schemas, run unit and integration tests and use archived implementations where possible. Current latest motif-dashboard HTML was not supplied for modification; update it once available. The proposal and baseline archives remain unchanged.

**Definition of success:** a reproducible, contextually supported comparative literary history of the three motifs, with transparent uncertainty, justified populations and defensible interpretations. Successful full regression, equal symbolic-function yields, a 300-volume corpus or the 900-pair ceiling are not requirements for completing the research.
