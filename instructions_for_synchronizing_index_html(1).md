# Instructions for Synchronizing `index.html` with the Finalized Proposal

**Target File:** `index.html` (primarily `#pane-motifs` and its embedded `#wmg-data` JSON block)  
**Reference Package:** `Where_Motifs_Gather_Revised_Submission.zip` (`Where_Motifs_Gather_Research_Proposal.md`, Appendix B, and `change_log_review_to_resolution_matrix.md`)

**Core Rule:** Do **not** alter any frozen Core A empirical aggregates (`12,123` poems, `166` volumes, `89` authors, `8,009` lexical assignments, `5,581` distinct poems, or the `120`-case uniform Qwen2.5 14B panel vs. `5`-case bounded repair). Do **not** expose any masked R1 development poem identities or labels.

---

## Step 1: Update the Embedded `#wmg-data` JSON (`wmg-aggregates-v3`)

Locate the `<script id="wmg-data" type="application/json">` block in `index.html` and update the planning and corpus-extension fields to match the finalized proposal.

### 1.1. `extension_design` (Corpus B)
Replace any fixed 300-volume completion target with the wave-based, diversity-gated design:

```json
"extension_design": {
  "status": "pending_admission",
  "admitted_volumes": 0,
  "candidate_total": 134,
  "priority_waves": {
    "wave_1_early": {
      "total": 56,
      "1798_1839": 25,
      "1840_1869": 31
    },
    "wave_2_reserve": {
      "total": 78,
      "1870_1899": 49,
      "1900_1929": 29
    }
  },
  "volume_ceiling": 300,
  "stopping_rule": "motif_neutral_all_poem_diversity_gate",
  "diversity_targets_early_periods": {
    "population": "combined_core_a_plus_admitted_corpus_b_operational_unique_poems",
    "min_all_poem_neff": 8.0,
    "max_single_author_share": 0.30,
    "min_additional_non_british_irish_authors_per_period": 3
  }
}
```

### 1.2. `revised_plan` (R1–R6 Work Plan & Sampling)
Update the sampling, audit, validation, and H4 hierarchy fields:

```json
"revised_plan": {
  "total_active_hours": "430–655",
  "indicative_weeks": 30,
  "second_reader_gate_label": "Gate for independently validated literary assessment",
  "second_reader_hours": "5–8",
  "second_reader_overlap_cases": 24,
  "r1_title_ablation": {
    "cases": 16,
    "family": "flowers_and_gardens",
    "codebook_rule": "identical_original_codebook_across_title_blind_and_title_inclusive"
  },
  "missed_by_all_audit": {
    "design": "staged",
    "initial_per_family": 30,
    "initial_total": 90,
    "initial_zero_positive_upper_bound_95": 0.095,
    "expansion_trigger": ">=1 confirmed positive OR >=3/30 (10%) unresolved",
    "conditional_max_per_family": 60,
    "conditional_max_total": 180
  },
  "annotation_budget": {
    "working_target_total": "500–600",
    "working_retrieved_pairs": "410–510",
    "illustrative_positives_per_cell_at_65pct": "22–28",
    "conditional_ceiling_total": 900,
    "conditional_ceiling_retrieved": 720,
    "conditional_ceiling_positives_per_cell_at_65pct": 39.0
  },
  "r3_production_authorization": "Initial held-out R3 reference check (up to 48 pairs within budget) evaluated on agreement and evidence validity before large-scale assisted interpretation",
  "h4_analysis_hierarchy": {
    "primary": "Four-period weighted descriptive trajectories by family + contextually grounded close readings",
    "secondary": "At most two prespecified binary contrasts (Holm-adjusted)",
    "stretch": "Full family x period logistic regression (conditional on 900-pair ceiling and modeling gates)"
  }
}
```

---

## Step 2: Update Visible UI Copy in `#pane-motifs`

Search `#pane-motifs` for rendered HTML text or JavaScript template strings that still reflect the earlier draft, and update them as follows:

1. **Corpus B / Extension Cards:**
   * Replace any wording like *"target ~300 source volumes"* or *"screen all 134 candidates"* with:  
     *"Diversity-gated extension: 56 Wave 1 early candidates (1798–1869) screened first; 78 Wave 2 reserve candidates (1870–1929) consulted only for documented gaps; ~300 combined volumes as an upper ceiling."*
   * Note that the stopping gate uses **all-poem** inverse Simpson concentration ($N_{\text{eff}} \ge 8$, largest share $\le 30\%$) on the combined Core A + admitted Corpus B population to preserve motif neutrality.
2. **Work Plan / R1–R6 Timeline Cards:**
   * **R1:** Add *"Fixed 16-case floral title-inclusion ablation"* and *"Floral codebook diagnostic."* Replace any mention of *"R1 launch gate"* with *"Gate for independently validated literary assessment."*
   * **R2:** Specify *"Wave 1 (56 early) first under motif-neutral diversity gate; Wave 2 (78) in reserve."*
   * **R3:** Change *"180 missed-by-all controls"* to *"90 initial missed-by-all controls (30/family; staged expansion up to 180 if triggered)"* and note the *"initial held-out R3 reference check"* before large-scale assisted interpretation.
   * **R4:** Note *"500–600 total pairs (410–510 retrieved; 90 initial audit); 900 conditional ceiling."*
   * **R5:** Foreground *"Four-period weighted descriptive trajectories + up to two prespecified binary contrasts + close readings (regression as conditional stretch only)."*
3. **Historical Patterns Section:**
   * Ensure the H4 caption/note states that weighted descriptive trajectories and close readings are the primary historical deliverable, and that confirmed initial-stage missed-by-all positives enter population estimates via initial-stage sampling weights.

---

## Step 3: Verify Snapshot Provenance Badges on Older Hub Tabs

In the broader `index.html` Unified Research Hub (outside `#pane-motifs`), do **not** rebuild or alter older Methodology or D-ETM charts. Instead, verify that their section headers or status banners clearly display the provenance distinctions documented in **Appendix A** of the proposal:

* **Earlier Gutenberg-only snapshot:** `8,955` retained poems across `150` volumes (historical reference only; do not mix with Core A).
* **Frozen Core A (`wmg-aggregates-v3`):** `12,123` poems, `166` volumes, `89` author labels, `8,009` lexical candidates.
* **D-ETM coverage:** `9,543` of `12,123` poems profiled (`2,580` missing; never imputed as zero; common-profile subsets only).

---

## Step 4: Post-Edit Verification Checklist

Run these quick checks after saving `index.html`:

- [ ] **JSON Validity:** Confirm `<script id="wmg-data">` parses cleanly in the browser console (`JSON.parse(document.getElementById('wmg-data').textContent)`) with no trailing commas or syntax errors.
- [ ] **Stale-String Search:** Search `index.html` (case-insensitive) and confirm **zero** outdated occurrences remain for:
  - `R1 launch gate`
  - `mandatory 180` or `180 missed-by-all` (without "conditional max" / "up to 180")
  - `toward 300` or `target 300` (without "ceiling")
  - `24–39` (should be `22–28` for the ordinary 500–600 target, `39` only for the 900 ceiling)
- [ ] **Frozen Data Integrity:** Verify Core A hero stats (`12,123`, `166`, `89`, `8,009`, `5,581`) and the uniform 120-case Qwen2.5 panel (`95` usable, `79` present, `16` absent, `25` unresolved, `30` proposals) render identically to before.
- [ ] **Masking Safety:** Confirm no individual R1 development poem IDs, titles, or labels were added to `#wmg-data`.