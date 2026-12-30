# WP0 — Master Research Protocol (`protocol v1.0`)

**Project (Hebrew):** מוטיב הציפור וקולה בשירה בשפה האנגלית: ייצוגים פואטיים, משמעויות תרבותיות ותמורות היסטוריות (1798–1929)  
**Project (English):** The bird motif and birdsong in English-language poetry: Poetic representations, cultural meanings, and historical transformations (1798–1929)  
**Protocol Version:** `v1.0` (2026-12-30)  
**Reconciled Corpus Release:** `wp1_v1` (commit `59e249c`, Gate G1 = PASS, frozen strictly prior to motif-outcome inspection)  
**Companion Specifications:** [analytical_definitions.md](analytical_definitions.md), [research_question_matrix.csv](research_question_matrix.csv), [expected_outputs.csv](expected_outputs.csv), [protocol_config.yaml](protocol_config.yaml), [literature_notes.md](literature_notes.md), [bibliography.bib](bibliography.bib), [research_decisions.csv](research_decisions.csv), [protocol_deviations.csv](protocol_deviations.csv), [risk_register.csv](risk_register.csv).

---

## 1. Controlling Research Question & Literary-Historical Scope (WP0.1)

### 1.1 Controlling Research Question

**Verbatim Hebrew (from `instructions/הצעת_מחקר_מוטיב_הציפור_וקולה.docx`, §3):**

> אילו תפקידים פואטיים ממלאים ייצוגי הציפור וקולה בשירה בשפה האנגלית מן הרומנטיקה לראשית המודרניזם (‎1798–1929‎), כיצד משתנים תפקידים אלה לאורך התקופה ובהתאם למגדר היוצרים ולמעמדם בקאנון הספרותי, ומה הם מלמדים על הזיקה בין השירה לבין מוסכמות לשוניות ותרבותיות הקשורות בציפור?

**English working version:**

> What poetic functions do representations of birds and their voices perform in English-language poetry from Romanticism to the beginnings of modernism (1798–1929), how do those functions vary across the period and according to authors' gender and representation in the literary canon, and what do they reveal about the relationship between poetic representation and bird-related linguistic and cultural conventions?

**Governing epistemological commitment:** The literary question is primary. Computational methods locate, measure, and stratify patterns that invite literary interpretation; they do not adjudicate poetic meaning on their own (`moretti2000conjectures`, `jockers2013macroanalysis`, `bode2020bias`, `bamman2024llm`). The study operates on three complementary planes: the **poetic** (function and centrality inside the poem), the **literary-historical** (continuity, branching, and transformation of representational conventions and topoi), and the **linguistic-cultural** (relationship to historically documented English idioms, proverbs, metaphors, and shared imagery).

### 1.2 Scope & Non-Negotiable Constraints

| Dimension | Frozen Protocol Policy | Reconciled `wp1_v1` Implementation |
|---|---|---|
| **Language** | Poems originally written in English; exclude translations from other languages under the proposed scope and maintain an explicit exclusion log. | `59` MacCarthy *Ferdiah* translation fragments excluded; `2` embedded collected-volume adaptations flagged transparently in `metadata_audit.md` without ad-hoc post-freeze filtering. |
| **Time window** | `1798–1929` inclusive, evaluated across explicit chronological scenarios. | `23,942 / 23,942` canonical works eligible in-window under primary `C2_creation_extended`; `21,531` under strict `C1_creation_working`; `23,198` under `P1_pub_working` (`744` post-1929 posthumous OOW). |
| **Source archive** | Digitized English-language poetry corpus largely from Project Gutenberg (plus 38 curated Corpus A editions); **not** a random or exhaustive sample of all 1798–1929 published or written verse (`bode2020bias`). | `411` source volumes (`166` A + `245` B), `300` canonical author entities, `24,075` active source records reconciled against the `22,106`-row Dec 28 baseline. |
| **Analytical unit** | Unique **canonical poem** with one selected, documented text version for primary analyses; all source records, exclusions, and textual variants preserved separately. | `23,942` unique canonical works (`133` within-corpus duplicates/variants collapsed; `0` cross-corpus A↔B duplicates); original line/stanza breaks preserved verbatim. |
| **Corpus A** | Discovery corpus, validation development (`20` dev + `96` audit poems), and comparison against frozen existing topic profiles. | Partition `A = 11,983` canonical works (`89` authors). |
| **Corpus B** | Deduplicated extension and transfer evaluation corpus; never used to discover expressions or tune classification rules after freeze. | Disjoint transfer partitions: **`B1 = 1,224`** works by `3` authors exposed in A (Thomas Moore, William Wordsworth, Samuel Taylor Coleridge via *Lyrical Ballads*); **`B2 = 10,735`** works by `210` authors never exposed in A (`prior_motif_development_exposure = False`). |
| **Topic modeling** | Reuse frozen Corpus A topic profiles (`two_tier_assignments_all.parquet` + `detm_k30_delta0.005_seed42`). No new topic model on Corpus B; topics are comparison variables (`navarrocolorado2018poetic`), never motif ground truth. | Primary avian topic frozen pre-outcome as **Macro 11 (`Birds, Nests & Avian Life`, n = 655 non-abstained)**; secondary sensitivity: Macro 6 (`Song, Music & Lament`) and Facet 6 (`Birds & Avian Song`). `4` substantively edited A poems marked `text_mismatch_invalidated`. |
| **Geography & tradition** | Document regional literary/linguistic associations separately, preserving multiple associations and unknowns; do not collapse British, Irish, US, Canadian, and Australian traditions. | `author_metadata.csv` preserves `geographic_association` and operational `literary_tradition` (`British`, `US`, `Canadian`, `Irish`, `Australian`, `Multiple`, `Other Anglophone`). |
| **Canon & gender** | Author-level documented biography for gender (never inferred from names or speakers); external Norton 5th ed. poem count (`>=3` vs `0–2`, with `>=2` and `>=4` sensitivities). | `300` authors (`225` man, `74` woman, `1` `mixed_joint` [*Charles Lamb and Mary Lamb*]; `9` joint entities tagged `authorship_status='joint'`). Poet-level `Norton/poets_poem_counts.csv` (`336` poets, verified median = `3.0`). |
| **Cultural claims** | Examine documented relation between poetry and historical linguistic/cultural conventions; **no** claim that poetry caused modern idioms or establishes an unbroken post-1929 trajectory. | Sense-level independent attestation required (WP3); modern idioms (*night owl*, *morning lark*) treated strictly as candidates. |

### 1.3 Chronology Amendment (Reconciling the Saved Proposal & WP1)

**Amendment statement:** The original Hebrew seminar proposal (§5) prioritized earliest known publication dates. Because the controlling literary-historical question investigates changing **poetic practices** across Romanticism, Victorianism, and early modernism (where posthumous printing—most prominently Emily Dickinson and Gerard Manley Hopkins—would displace nineteenth-century composition into the twentieth century), this protocol amends the dating hierarchy to a **composition-oriented chronology**, while retaining publication-oriented chronology as a mandatory complementary analysis.

> **Protocol amendment text:** Because the main historical aim is to examine changes in poetic representation, a documented composition date or period is preferred. Where unavailable, we use explicitly identified lifetime publication or collection-based proxies, and clearly flagged provisional working dates, rather than claim to know the exact year of composition. Publication-oriented analyses (`P1_pub_working`, `P2_pub_verified`) are retained as a complementary reception perspective. Posthumous publication dates and author death-year bounds are recorded separately in `date_evidence.csv` and `date_provenance.csv` and never overwrite actual publication events.

**Primary scenario selection (`DEV-001`, 2026-12-30):** Following WP1 coverage diagnostics—where strict `C1_creation_working` excludes `2,411` works (`10.1%` of the corpus) that possess only posthumous/death-capped or provisional proxies—an explicit researcher protocol decision promoted **`C2_creation_extended`** (`23,942 / 23,942` eligible works, with every proxy explicitly flagged in `date_basis` and `date_confidence`) to primary convenience chronology on `corpus_index.parquet`, while requiring **mandatory side-by-side reporting** of strict `C1_creation_working` (`21,531` works), `C3_composition_only` (`2,903` works), `P1_pub_working` (`23,198` in-window + `744` OOW), `P2_pub_verified` (`1,827` in-window + `744` OOW), `L1_audited_baseline`, and `L0_legacy_baseline` in WP5. *Supervisor confirmation status: `pending_supervisor_confirmation` (tracked in `research_decisions.csv` D01 and `g0_validation_report.md`).*

### 1.4 Four Frozen Comparison Periods

| Period ID | Inclusive Years | Broad Literary-Historical Context | Combined `C2` Eligible (`wp1_v1`) |
|---|---|---|---:|
| **P1** | `1798–1839` | Romanticism and its early legacies | `4,402` works (`83` authors, $N_{\text{eff}} = 13.60$) |
| **P2** | `1840–1869` | Mid-nineteenth-century and Victorian poetry | `7,177` works (`112` authors, $N_{\text{eff}} = 22.33$) |
| **P3** | `1870–1899` | Late nineteenth century, aestheticism, late Victorian poetry | `6,731` works (`90` authors, $N_{\text{eff}} = 45.88$) |
| **P4** | `1900–1929` | Early twentieth century and emerging modernism | `5,632` works (`70` authors, $N_{\text{eff}} = 30.75$) |

These are analytical comparison bins, not rigid movement boundaries. Unequal bin widths (42, 30, 30, 30 years) and archival composition mean raw counts are never interpreted without denominators and author-equal weights.

---

## 2. Analytical Logic, Estimators & Controls (WP0.4)

### 2.1 Planned Descriptive/Comparative vs. Exploratory Analyses
All 16 sub-analyses in [research_question_matrix.csv](research_question_matrix.csv) (`RQ1a–RQ5d`) are **pre-specified descriptive and comparative analyses** on a digitized literary corpus—not classical random-sample confirmatory hypothesis tests (`bode2020bias`, `underwood2019distant`). Any additional post-hoc analyses discovered after viewing motif outputs must be logged in `protocol_deviations.csv` and explicitly labeled *exploratory*.

**Competing historical working hypotheses (no predetermined narrative):**
- **RQ2 (F1–F4):** Romantic-associated singer/inspiration configurations (F1) may decline, acquire irony/skepticism (`karlin2013figure`), or persist alongside expanding attention to embodied avian vulnerability (F4, `dawson2022poeticbirds`)—or show stability / no directional trend.
- **RQ3 (Structure):** Greater line/stanza dispersion (`piper2018enumerations`) may track higher interpretive centrality, or may primarily reflect poem length, refrain architecture, and strophic repetition.
- **RQ4 (Gender & Canon):** Group differences are evaluated descriptively with author-equal weights and dominant-author exclusions, never assuming gender or anthology status acts as a simple causal determinant.
- **RQ5 (Conventions):** Historically attested idioms/proverbs may prove rare in verse; low yield is a legitimate finding analyzed via qualitative literary-cultural dossiers rather than forced statistics.

### 2.2 Nested Units & Standard Estimators
Nested units: **(1) Canonical poem** (`canonical_poem_id`), **(2) Unique occurrence span** (deduplicated text offsets mapped to lines/stanzas), **(3) Expression sense** (`sense_id`, distinct from surface form), grouped by **(4) Author** (`author_id`) and **(5) Source volume** (`source_book_id`).

Mandatory formulas reported alongside raw numerators, denominators, and missing/unresolved counts:

```text
coverage                = clearly_assessed / eligible
observed_positive_rate  = positives / (positives + negatives)
positive_lower_bound    = positives / eligible
positive_upper_bound    = (positives + unresolved_or_unassessed_eligible) / eligible
frame_rate_conditional  = admitted_frame_positives / motif_positive_evaluable_for_frame
frame_rate_all          = confirmed_frame_positives / poems_with_evaluable_frame_status
equal_author_rate       = mean(per_author_rate within the same period/partition/group)
context_checked_density = validated_unique_expression_spans / eligible_covered_words * 10_000
```

*Missingness rule:* A non-flagged scanner result is **not** equivalent to confirmed absence; the no-hit stratum is audited in WP2. `technical_failure` and `not_assessed` are never collapsed into `absent`. Lower/upper bounds quantify missing-status uncertainty assuming clear assessments are accurate; they do not substitute for WP2 classification-error estimates.

### 2.3 Author Concentration, Sparse Cells & Sensitivity Priority
1. **Poem-weighted vs. equal-author-weighted:** Every RQ2/RQ4 comparison reports both poem-weighted rates and within-group equal-author averages (computing each author's rate within that exact period/partition/group, never global weights).
2. **Pre-outcome dominant-author screen (`>=10%` of period eligible poems):** Frozen on `wp1_v1` metadata prior to motif outcomes, this automatically designates **Thomas Moore** (`P1`: 17.3%) and **Emily Dickinson** (`P2`: 17.8%) for mandatory individual and joint leave-one-out sensitivity checks (plus **Felicia Hemans** and top P3/P4 authors reported for continuity).
3. **Sparse-cell screening rule (frozen pre-outcome):** Any comparison cell with **`< 5` contributing authors OR `< 20` eligible covered poems** is flagged sparse and interpreted descriptively rather than relied on for formal group contrasts. In `wp1_v1` Combined C2, this transparently flags `woman × higher` across P1–P4 (`1, 4, 2, 4` authors respectively) and `mixed_joint × lower` in P1 (`1` author).
4. **Essential sensitivity battery (WP5):**
   - `C2_creation_extended` (primary) vs. `C1_creation_working` (strict) vs. `P1_pub_working` (and `C3`/`P2` where coverage supports)
   - Poem-weighted vs. equal-author-weighted + dominant-author removal (Moore, Dickinson, Hemans)
   - Partition transfer: `A` vs. `B1` vs. `B2` (and pooled `B`)
   - Norton cut-offs: `>=3` (primary) vs. `>=2` and `>=4`, plus continuous count summaries
   - Length, stanza architecture, and refrain-deduplication controls (RQ3)
   - Dimension-level WP2 admission status and WP3 historical attestation status

---

## 3. Downstream Validation, Lexicon & Close-Reading Contracts (WP0.6)

### 3.1 WP2 — Codebook Refinement, Masked Audit & Model Validation
- **Development set:** `20` Corpus A poems (~5 per period, varied illustrative cases) for refining codebook definitions and Reader Workbench workflow (never counted as independent validation).
- **Frozen audit set:** `96` distinct Corpus A poems (`24` per period: provisionally `16` clear scanner candidates, `4` ambiguous/weak candidates, `4` no-hit poems; seeded random draw `17981929`, recording stratum sizes and exact inclusion probabilities).
- **Human review protocol:** Initial blind review hides author, date, corpus, title (body-only pass), topic labels, and model outputs; titles restored in a separately logged title-aware pass (enforcing the 4-tier title-evidence rule).
- **Delayed self-reread:** `12–16` audit poems re-evaluated after `>=14` days blinded to first decisions (explicitly reported as intra-rater stability, never inter-annotator agreement).
- **LLM assistant evaluation:** Comparable runs on frozen prompts across local open models (`Qwen2.5 14B Q4_K_M`, `Gemma 3 12B`, `Phi-4 14B`, `Mistral NeMo 12B`, subject to WP2 capability check) with explicit abstention and verbatim evidence spans (`bamman2024llm`, `karjus2024maqd`). Model agreement aids error analysis and never replaces human judgment.
- **Provisional WP2 admission targets (finalized at G2):** exact character offsets and 100% run accounting; `~90%` scanner lexical precision; `~85%` presence precision/recall; `~80%` literary-tag precision where support `>=15` reviewed positives. Any dimension failing G2 is restricted to human-reviewed / qualitative analysis.
- **Post-WP3 & Corpus B audits (WP4):** Separate `16–24` poem Corpus A audit for newly expanded lexicon hits before transfer freeze, plus `16–24` poem Corpus B transfer audit.

### 3.2 WP3 — Historical Avian-Expression Lexicon Boundaries
- **Two strictly separated streams:** (1) **External stream** (OED, Historical Thesaurus of English, Mapping Metaphor, Oxford Dictionary of Idioms 4th ed., historical proverb/slang dictionaries, plus model-proposed candidates—frozen before corpus-driven discovery); (2) **Corpus A–derived stream** (recurrent phrases/similes/associations discovered strictly in Corpus A).
- **Zero Corpus B discovery leakage:** Corpus B is never inspected during lexicon discovery, prompt tuning, or rule calibration; frozen rules transfer to B1/B2 for evaluation only.
- **Sense-level validation:** Every retained expression records exact sense ID, earliest located independent attestation, geographic/register qualification, and historical fit status (`attested_by_1929`, `provisional`, `post_1929_only`, `unresolved`).

### 3.3 WP6 — Purposive Close-Reading Design (Scheduled After WP5)
- **Target sample:** `40–48` unique canonical poems (`10–12` per period, aiming for ~`2–3` per period × gender × Norton stratum where feasible, author cap `<=2` poems per author). Sparse `woman × higher` strata documented transparently via `wp1/work/wp6_sample_feasibility.json` rather than fabricating balance.
- **Selection criteria (frozen pre-outcome):** Purposively selected *after* WP5 to include typical pattern instances, central literal depictions, significant motifs outside Macro 11, all four frames (F1–F4), vocal variation, historically attested conventions vs. distinctive/defamiliarized uses, and counterexamples/ambiguous cases. Never used to estimate corpus prevalence.
- **Two-pass reading:** Pass 1 records text-grounded reading blind to model labels; Pass 2 restores title, author, chronology, edition verification, historical lexical evidence, and competing critical readings, preserving both passes and documenting revisions.

---

## 4. Thesis Chapter Mapping & WP Handoff

| Research Question | Thesis Quantitative Section | Thesis Close-Reading / Discussion Destination | Primary Admission Gate |
|---|---|---|---|
| **RQ1** (Presence, centrality & A topics) | `3.1` | `4.1`, `5.4` | G1, G2, G4 |
| **RQ2** (Continuity & historical transformation, F1–F4) | `3.3` | `4.2–4.5`, `5.1` | G1, G2, G4 |
| **RQ3** (Motif dispersion & poetic structure) | `3.2` | `4.1–4.7`, `5.4` | G1, G2, G4 |
| **RQ4** (Gender, Norton canon & B1/B2 transfer) | `3.5–3.6` | Ch. 4 comparative readings, `5.2` | G1, G2, G4 |
| **RQ5** (Linguistic-cultural conventions & reshaping) | `3.4` | `4.6–4.7`, `5.3` | G1, G2, G3, G4 |
