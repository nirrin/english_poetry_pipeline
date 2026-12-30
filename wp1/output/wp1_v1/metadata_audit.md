# WP1 Metadata Audit & Gate G1 Freeze Report (`wp1_v1`)

- **Gate G1 Verdict:** **PASS** (23/23 automated checks passed, 0 errors, 3 documented warnings)
- **Freeze Timestamp (UTC):** `2026-12-30T13:25:04.475177+00:00`
- **Protocol Version:** `WP1_Execution_Plan_2026-12-30`
- **Primary Chronology Scenario:** `C2_creation_extended` *(explicit user protocol decision, 2026-12-30; `C1_creation_working` and all 7 scenarios retained side-by-side)*

## 1. Frozen Protocol Decisions (2026-12-30)

1. **Active corpus lineage:** Built on the cleaned + 111-book expanded 30 Dec 2026 corpora (`12,056` Corpus A + `12,019` Corpus B = `24,075` active source records across `411` books and `300` author entities), while retaining the immutable 28 Dec 2026 release (`22,106` rows) as the `L0`/`L1` and 20-column date provenance baseline. **100%** of all `896` Dec 28 removals are reconciled in `corpus_exclusions.csv`.
2. **Canonical deduplication (WP1.4):** Exact + MinHash/LSH (`128` perms, 3-word shingles) + same-author title/containment audit across all `24,075` active records confirmed **0 cross-corpus A↔B duplicates** and collapsed `133` within-corpus duplicate/variant records into **`23,942` unique canonical works**.
3. **Primary chronology (`C2_creation_extended`):** Per explicit user decision, `C2_creation_extended` supplies the convenience `analysis_*` fields on `corpus_index.parquet` (`23,942` / `23,942` eligible in-window works), while strict `C1_creation_working` (`21,531` eligible) and all 5 additional scenarios (`C3`, `P1_pub_working`, `P2_pub_verified`, `L1`, `L0`) are stored in `date_assignments.parquet` and analyzed in `date_sensitivity_report.md`.
4. **Norton 5th edition register (WP1.6):** Poet-level `Norton/poets_poem_counts.csv` (`336` poets, `1690` poems, exact anthology median = `3.0`) accepted as authoritative for G1 PASS; poet-level granularity (with exact 5th-ed. page locators) is documented transparently here rather than claiming a poem-title item register.
5. **Joint authorship policy (WP1.3 / WP1.6 / WP1.7):** All `9` co-authored entities are tagged `authorship_status='joint'`. Mixed-sex co-authorship (`Charles Lamb and Mary Lamb`, 38 works) is coded `gender_group='mixed_joint'` and reported separately from binary woman/man contrasts. Component authors of Corpus A joint volumes (`William Wordsworth`, `Samuel Taylor Coleridge`, `Bliss Carman`, `Richard Hovey`, `Charlotte/Emily/Anne Brontë`) propagate `author_exposed_in_a=True`, routing Coleridge's Corpus B works into **B1** rather than **B2**.

## 2. Canonical Population & Partition Summary

| Partition | Canonical Works | Authors | Exposure / Role |
|---|---:|---:|---|
| `A` | 11,983 | 89 | Discovery corpus & prior topic profiles (`prior_motif_development_exposure=True`) |
| `B1` | 1,224 | 3 | Corpus B-only works by authors exposed in A (`Thomas Moore`, `William Wordsworth`, `Samuel Taylor Coleridge`) |
| `B2` | 10,735 | 210 | Corpus B-only works by authors **never exposed in A** (author-held-out transfer test) |
| **Combined (A + B1 + B2)** | **23,942** | **300** | Deduplicated analytical population |

## 3. Author Concentration by Period (Combined, Primary `C2_creation_extended`)

| analysis_period   |   n_poems |   n_authors | top_author        |   largest_author_share |      hhi |   effective_authors |   shannon_exp_h |   dickinson_share_pct |   hemans_share_pct |   moore_share_pct |
|:------------------|----------:|------------:|:------------------|-----------------------:|---------:|--------------------:|----------------:|----------------------:|-------------------:|------------------:|
| P1                |      4402 |          83 | Thomas Moore      |                 0.1733 | 0.073508 |               13.6  |           26.57 |                  0    |               15.4 |             17.33 |
| P2                |      7177 |         112 | Emily Dickinson   |                 0.1778 | 0.044793 |               22.33 |           49.24 |                 17.78 |                0   |              2.13 |
| P3                |      6731 |          90 | Emily Dickinson   |                 0.074  | 0.021797 |               45.88 |           61.74 |                  7.4  |                0   |              0    |
| P4                |      5632 |          70 | Edgar Lee Masters |                 0.0925 | 0.032517 |               30.75 |           45.65 |                  0    |                0   |              0    |

## 4. Period × Gender × Norton Matrix (Combined, Primary `C2_creation_extended`)

Sparse-cell screening rule frozen before WP5: `< 5` contributing authors OR `< 20` eligible poems.

| analysis_period   | gender_group   | canon_group_3   |   n_poems |   n_authors | sparse_cell_flag   | sparse_reason   |
|:------------------|:---------------|:----------------|----------:|------------:|:-------------------|:----------------|
| P1                | man            | higher          |       869 |          11 | False              | nan             |
| P1                | man            | lower           |      2521 |          55 | False              | nan             |
| P1                | mixed_joint    | lower           |        38 |           1 | True               | lt_5_authors    |
| P1                | woman          | higher          |       678 |           1 | True               | lt_5_authors    |
| P1                | woman          | lower           |       296 |          15 | False              | nan             |
| P2                | man            | higher          |      1210 |          15 | False              | nan             |
| P2                | man            | lower           |      3364 |          73 | False              | nan             |
| P2                | woman          | higher          |      1543 |           4 | True               | lt_5_authors    |
| P2                | woman          | lower           |      1060 |          20 | False              | nan             |
| P3                | man            | higher          |      1368 |          17 | False              | nan             |
| P3                | man            | lower           |      3090 |          50 | False              | nan             |
| P3                | woman          | higher          |       624 |           2 | True               | lt_5_authors    |
| P3                | woman          | lower           |      1649 |          21 | False              | nan             |
| P4                | man            | higher          |      2023 |          17 | False              | nan             |
| P4                | man            | lower           |      2195 |          32 | False              | nan             |
| P4                | woman          | higher          |       272 |           4 | True               | lt_5_authors    |
| P4                | woman          | lower           |      1142 |          17 | False              | nan             |

## 5. WP6 Close-Reading Sample Feasibility (40–48 Poems, Max 2 per Author)

| Period | Balanced 3/cell Attainable (Woman/Man × Higher/Lower) | Target | Sparse Strata Note |
|---|---:|---|---|
| `P1` | 11 / 12 | 10–12 | woman_higher |
| `P2` | 12 / 12 | 10–12 | woman_higher |
| `P3` | 12 / 12 | 10–12 | woman_higher |
| `P4` | 12 / 12 | 10–12 | woman_higher |

## 6. Targeted 32-Poem Source Audit (WP1.2 §5.3)

- **Sampling seed:** `20261230` (`20` targeted high-risk across short/long/repaired/expansion/hygiene-modified strata + `12` random controls stratified across A/B × P1–P4; `31` distinct books).
- **Result:** `32 / 32` sampled poems confirmed as authentic verse with intact boundaries against raw local PG texts (curated JSON/EPUB entries in Corpus A verified for text integrity).
- **Transparent observation:** Two sampled items inside collected volumes (`json_900030_0372` Longfellow *Frithiof's Saga* excerpt; `proposal_pg61742_002830_002942` Lady Wilde *From the Irish*) are poetic translations/adaptations embedded inside original-English collected works; documented as a residual corpus limitation rather than ad-hoc post-freeze filtering.

## 7. Prior Topic & Structural Coverage (WP1.8)

- **Two-Tier BERTopic (Corpus A):** `7,741` valid assigned, `4,238` valid abstained/outlier, `4` text-mismatch invalidated (repaired/trimmed texts not silently assigned old topic scores).
- **DETM (`detm_k30_delta0.005_seed42`, Corpus A):** `9,428` canonical A works linked with original model-fit `time_slice` preserved.
- **Structural metrics (`wp1_v1_structural_2026-12-30`):** 100% coverage (`23,942` works) for `word_count`, `line_count`, `stanza_count`, `strophic_architecture`, `mean_line_length_words/chars`, `exact_line_repetition_ratio`, `stanza_refrain_flag`, and `anaphora_parallelism_ratio`.

## 8. Documented Warnings & Limitations

- date_provenance has 3 conflict_flag=True rows (documented for scholarly transparency; never silently altered).
- 4 Corpus B authors have genuinely undocumented vital dates (kept as null per WP1.3).
- 5 Period x Gender x Norton cells in Combined C2 fall below sparse threshold (<5 authors or <20 poems) and are flagged.

## 9. Gate G1 Automated Checklist

| Check | Status | Detail |
|---|---|---|
| `input_provenance_hashes` | **PASS** | 38 inputs hashed with SHA-256 |
| `required_deliverables_present` | **PASS** | All 17 pre-validation deliverables present |
| `source_ids_unique_in_crosswalk` | **PASS** | 24,972 unique (corpus, poem_id) rows |
| `dec28_100pct_reconciled` | **PASS** | 22,106/22,106 Dec 28 source records accounted for |
| `active_100pct_reconciled` | **PASS** | 24,075/24,075 active source records accounted for |
| `deletion_manifest_44_reconciled` | **PASS** | 44-ID manifest: total=44, A=10, B=34 |
| `maccarthy_ferdiah_59_reconciled` | **PASS** | MacCarthy Ferdiah exclusion rows=59 |
| `targeted_source_audit_complete` | **PASS** | 32 sampled poems audited ({'retain': 32}) |
| `canonical_ids_unique` | **PASS** | 23,942 unique canonical works |
| `text_nonempty_and_hashed` | **PASS** | All canonical texts nonempty with 64-char SHA-256 |
| `one_representative_per_canonical_work` | **PASS** | 23,942 representatives == 23,942 canonical works |
| `zero_cross_corpus_ab_leakage` | **PASS** | Cross-corpus A&B works=0; B1/B2 rows with A source=0 |
| `authors_100pct_resolved` | **PASS** | All 23,942 works resolve to 300 author entities |
| `gender_valid_categories` | **PASS** | Observed gender_group values: ['man', 'mixed_joint', 'woman'] |
| `norton_thresholds_consistent` | **PASS** | Norton 5th ed. median=3.0 (336 poets); canon_group_{2,3,4} strictly consistent |
| `date_assignments_unique_pairs` | **PASS** | 167,594 unique (canonical_poem_id, scenario_id) rows across 7 scenarios |
| `date_assignments_fk_valid` | **PASS** | 100% foreign-key match to corpus_index |
| `pub_verified_no_proxies_or_composition` | **PASS** | P2_pub_verified strictly excludes composition, death caps, and author-work proxies |
| `pub_working_no_death_caps_or_composition` | **PASS** | P1_pub_working strictly excludes composition and death caps |
| `period_boundaries_inclusive_exact` | **PASS** | C2 eligible=23,942/23,942; all 4 period bins strictly within inclusive bounds |
| `partitions_disjoint_and_b2_unexposed` | **PASS** | Partitions={'A': 11983, 'B2': 10735, 'B1': 1224}; B2 authors 0% exposed in A |
| `corpus_a_topic_reconciled` | **PASS** | Corpus A topic status={'valid_assigned': 7741, 'valid_abstained_or_outlier': 4238, 'text_mismatch_invalidated': 4} |
| `structural_metrics_complete` | **PASS** | 100% of canonical works have non-null positive word/line/stanza counts |
