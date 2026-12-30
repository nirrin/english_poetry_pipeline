# G0 Validation Report — Protocol `1.0` (2026-12-30)

## Decision: **CONDITIONAL PASS**

- **Validated (UTC):** `2026-12-30T14:22:42.177196+00:00`
- **Automated checks:** `8/8` passed (`0` failed)
- **Reconciled WP1 corpus release:** `wp1_v1` (commit `59e249c`, Gate G1 = `PASS`, `23,942` canonical works)
- **Authorized downstream progression:** **WP1 (complete, G1 PASS)**, **WP2 (codebook & 96-poem Corpus A masked audit)**, and **WP3 (historical avian lexicon)** are fully authorized to proceed under frozen `v1.0` rules.

## Required Checks and Evidence

| Check | Status | Evidence |
|---|---|---|
| `core_deliverables_present` | **PASS** | All 10 pre-gate protocol files present |
| `proposal_consistency_and_amendment` | **PASS** | Verbatim Hebrew controlling question + English working rendering + explicit chronology amendment verified |
| `wp1_v1_config_alignment` | **PASS** | Periods (1798-1929), primary chronology (C2_creation_extended), sparse thresholds (5/20), and WP1 G1=PASS aligned |
| `conceptual_definitions_and_frames` | **PASS** | 6 objects of analysis, 9 independent dimensions, 4 non-exclusive frames (F1-F4), and separate RQ5 lexical axis defined |
| `rq_matrix_and_expected_outputs` | **PASS** | 16 unique sub-analyses across RQ1-RQ5 and 22 mapped thesis outputs/tables/figures |
| `historical_lexical_and_topic_rules` | **PASS** | Sense-level <=1929 evidence rules, Macro 11 RQ1c topic anchor, no B topic rerun, and zero B discovery exposure verified |
| `bibliography_and_reading_notes_integrity` | **PASS** | 21 verified BibTeX entries == 21 structured reading notes (15 directly read from local archive, 6 honestly marked pending_library_access); all inline citations valid |
| `decision_deviation_risk_registers` | **PASS** | 16 decisions, 2 logged pre-outcome deviations, 12 tracked risks |

## Open Items and Restrictions (Conditional Closure Tasks)

- **Supervisor confirmation of chronology amendment (`D01` / `DEV-001`):** Composition-oriented chronology (`C2_creation_extended` primary with mandatory `C1`/`P1` sensitivity reporting) is reconciled with `wp1_v1` and currently marked `pending_supervisor_confirmation`. Do not represent the revised proposal as supervisor-approved until confirmed.
- **Remaining library-access readings (6 sources):** Core theoretical/methodological readings (`15` local archival sources incl. Curtius, Tomashevsky, Karlin, Dawson, Moretti, Jockers, Underwood, Bode, Piper, Navarro-Colorado, Bamman et al., Karjus, GOLEM, Picker, Denisoff ed.) are complete. Retrieve and read `mackenney2022birdsong`, `jackson1999lyrical`, `culler2015theory`, `ramazani1994mourning`, `cowie1998phraseology`, and `feldman1997british` via university library before WP6/WP7 chapter drafting.

## Approved / Frozen Protocol Decisions

| ID | Topic | Approval Status | Summary |
|---|---|---|---|
| `D01` | `chronology_policy` | `pending_supervisor_confirmation` | Adopt composition-oriented chronology amendment with C2_creation_extended as primary analysis chronology and mandatory side-by-side reportin... |
| `D02` | `periodization` | `approved` | Freeze four inclusive analytical comparison bins: P1 (1798-1839), P2 (1840-1869), P3 (1870-1899), P4 (1900-1929) |
| `D03` | `canonical_unit` | `approved` | Main analytical unit is one unique canonical poem (23,942 works in wp1_v1) with one verified representative text preserving verbatim line/st... |
| `D04` | `original_english_scope` | `approved` | Restrict eligible corpus to original English-language poetry; exclude standalone translations/fragments (59 MacCarthy Ferdiah records) and d... |
| `D05` | `corpus_ab_partitions` | `approved` | Use cleaned + 111-book expanded wp1_v1 baseline (A=11,983; B1=1,224; B2=10,735); propagate Corpus A exposure through joint-author components... |
| `D06` | `norton_canon_measure` | `approved` | Accept poet-level Norton/poets_poem_counts.csv (Norton 5th ed., 336 poets, exact book_page locators, verified median=3.0) as authoritative c... |
| `D07` | `joint_author_policy` | `approved` | Tag 9 co-authored entities as authorship_status='joint'; code mixed-sex co-authors (Charles & Mary Lamb) as gender_group='mixed_joint' (sepa... |
| `D08` | `rq1c_topic_anchor` | `approved` | Freeze Corpus A Two-Tier BERTopic Macro 11 ('Birds, Nests & Avian Life', n=655 non-abstained) as primary avian-associated topic for RQ1c pri... |
| `D09` | `conceptual_boundaries` | `approved` | Strictly distinguish avian reference, motif, historically grounded topos (Curtius), literary theme (Tomashevsky), computational topic (Navar... |
| `D10` | `dimension_independence` | `approved` | Score 9 annotation dimensions independently (presence, representation, lyric centrality rubric, role, frame, vocal mode, structural position... |
| `D11` | `four_frames_and_rq5_axis` | `approved` | Freeze four non-exclusive interpretive frames (F1 poetic voice/metapoetics, F2 freedom/confinement, F3 mourning/memory/transience, F4 living... |
| `D12` | `historical_lexical_evidence` | `approved` | Require independent sense-level historical attestation (<=1929) for documented conventions; separate form from sense, located attestation fr... |
| `D13` | `denominators_and_missingness` | `approved` | Report eligible, assessed, coverage, observed rate, and lower/upper missingness bounds separately; never coerce unassessed, technical_failur... |
| `D14` | `author_dominance_and_sparse_cells` | `approved` | Report poem-weighted and within-group equal-author-weighted rates; pre-flag dominant authors at >=10% period share (Moore P1, Dickinson P2, ... |
| `D15` | `literature_review_integrity` | `approved` | Record full page-cited notes for all 15 locally archived sources read directly from instructions/Motifs-20261230T141243Z-1-001.zip; explicit... |
| `D16` | `validation_and_close_reading_separation` | `approved` | Enforce strict separation between WP2 development (20 A poems), WP2 frozen audit (96 A poems + 12-16 delayed reread >=14d), WP4 post-WP3/B t... |

## Timing and Handoff to Downstream Work Packages

| Work Package | Status / Handoff Contract from WP0 `v1.0` |
|---|---|
| **WP1** | **Already complete (`wp1_v1`, G1 PASS, commit `59e249c`).** Reconciled 100% with `protocol_config.yaml` without motif-outcome exposure (`DEV-002`). |
| **WP2** | Receives `analytical_definitions.md` (9 independent dimensions, F1–F4, 4-tier title rule, lyric centrality rubric), `Literary_Codebook_v2_draft.md` checklist, and audit design (`20` dev + `96` frozen Corpus A audit + `12–16` delayed reread `>=14d` + 4 local LLMs). |
| **WP3** | Receives strict external-vs-A stream separation, sense-level `<=1929` attestation rules, supervisor candidates (`night owl`, `morning lark`), and zero Corpus B discovery exposure rule. |
| **WP4** | Receives coverage-aware data contract, span-deduplication rule, `16–24` post-WP3 A audit + `16–24` B transfer audit, and prohibition on coercing missing/failed rows to negative. |
| **WP5** | Receives 16-row `research_question_matrix.csv`, `expected_outputs.csv`, estimators, `C2`/`C1`/`P1` sensitivity battery, pre-outcome dominance flags (`Moore P1`, `Dickinson P2`), Macro 11 RQ1c anchor, and sparse-cell (`<5` authors / `<20` poems) screening rule. |
| **WP6** | Receives `40–48` purposive post-WP5 close-reading design (`10–12/period`, author cap `<=2`), two-pass blind→contextual protocol, and closure requirement for remaining library readings. |
| **WP7** | Receives unified Hebrew/English thesis outline mapping (`Ch. 1–5`, `App. A–F`), verified `bibliography.bib`, `literature_notes.md`, and `protocol_deviations.csv`. |
