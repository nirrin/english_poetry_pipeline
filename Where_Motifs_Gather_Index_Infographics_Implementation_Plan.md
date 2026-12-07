# Where Motifs Gather — infographic and dashboard implementation plan

**Target:** the existing English Poetry Topic Discovery — Unified Research Hub (`index.html`; reviewed upload `index(1)(1).html`).  
**Research:** Thematic and Symbolic Transformations in English-Language Poetry, 1798–1929.  
**Scope:** add a dedicated research tab containing the 14 proposed infographics, with existing evidence presented first and research-phase visualizations clearly distinguished. No new LLM calls, model training or corpus expansion are required for the initial release.

## 1. Purpose and scientific framing

The current dashboard has four main tabs: Methodology & Process, Visual Analytics Gallery (17 visualizations), LLM-Assisted Scholarly Interpretation & Validation, and Poetry Books Catalog (166 volumes). The new tab should not reproduce these topic-modeling visualizations. Its purpose is to explain and substantiate the separate literary research proposal: **recurring poetic motifs can be significant in context without constituting the dominant subject of a poem.**

The three focal motif families are Bells & Chimes, Flowers & Gardens, and Birds & Birdsong. The four operational periods are 1798–1839, 1840–1869, 1870–1899 and 1900–1929. The principal question is how motifs' thematic associations and symbolic functions change across those periods. The computational evidence motivates that investigation; it does not yet establish historical symbolic transformation.

| Hypothesis | Infographics supporting it |
|---|---|
| H1 — Hidden motifs | 2, 6: overlap and localized imagery |
| H2 — Textual distribution and detectability | 3, 6: extent, recurrence and pooling |
| H3 — Motif–theme relationships | 8, 10, 11, 13: context and evidence |
| H4 — Historical symbolic transformation (principal literary objective) | 4, 5, 10, 12, 13: historical trajectories, controls, diagnostic and future interpretation |
| H5 — Method complementarity | 2, 6, 7: overlapping and unique selections at comparable budgets |

Use the final harmonized 120-case uniform analysis as the principal feasibility result. Report the adaptive five-case repairs only as a separate secondary layer on the same sample. The 48-case masked reader review is prepared, not completed; no human–model accuracy statistics are available. Do not identify or reveal individual masked cases, their judgments, membership in the review packet, or the private crosswalk before both reader rounds are locked. In a public HTML file, hiding data behind a button is not protection: exclude restricted data from the HTML and its embedded JSON entirely.

## 2. Design and navigation

Add a fifth main tab titled **Where Motifs Gather — Motifs & Symbolic Functions**. Keep the existing main tabs and the gallery's 17-visualization count unchanged; the new tab is a separate research view. Use five subsections, preferably scroll anchors or locally scoped sub-tabs:

| Section | Content |
|---|---|
| Research Overview | 1. Research overview; 8. Motif, theme and function framework |
| Hidden Motifs & Retrieval | 2. Topic-model overlap; 3. Recurrence; 6. Pooling demonstration; 7. Matched-budget comparison |
| Historical Patterns | 4. Lexical trajectories; 5. Author controls; 12. Historical symbolic functions (research phase) |
| Comparative Feasibility | 9. Common panel; 10. Floral diagnostic |
| Literary Evidence & Work Plan | 11. Motif–theme explorer; 13. Close-reading explorer; 14. Research phases |

### 2.1 Appearance

Match the existing dark visual system: reuse `--bg-base`, `--bg-surface`, `--bg-card`, `--bg-elevated`, `--border-subtle`, `--text-main`, `--text-muted`, `--radius-md` and `--font-sans`. Keep headings readable and use responsive cards. Use distinct family colors consistently, not to indicate success or error:

| Family | Color | Suggested icon |
|---|---|---|
| Bells & Chimes | `#D4A64B` antique gold | bell |
| Flowers & Gardens | `#D477A0` muted rose | flower |
| Birds & Birdsong | `#54A6CF` sky blue | bird |

For dispositions, use a separate palette: Present `#10B981`, Absent `#64748B`, Unresolved `#C5C7CC`. Give each bar segment a readable label or a tooltip; never rely on color alone. Do not use red for uncertainty. Use neutral styles for missing or inapplicable data. Keep figures legible on a 360px viewport; wrap legends and allow tables to scroll locally. Provide a data-table alternative and source caption for each measured chart. Controls must be keyboard-accessible with labels and focus styles.

### 2.2 Actual integration points in the current HTML

The existing main navigation uses `#mainTabNav .tab-btn`, and `switchMainTab(tabKey, btnElement)` activates `.main-viewport > .view-pane` by ID `pane-` plus the tab key. The existing tabs are `process`, `gallery`, `eval`, and `books`. Therefore the new tab can use key `motifs` and pane ID `pane-motifs` without rewriting the tab switch logic. The existing embedded apps use lazy-loaded iframes; a native panel is preferable here for smaller aggregate datasets. Do not add an external library dependency just for these charts. Use HTML/CSS and SVG, or the project's existing renderer if appropriate.

Insert the button inside `#mainTabNav` after the existing scholarly evaluation tab or the catalog tab:

```html
<button class="tab-btn" onclick="switchMainTab('motifs', this)">
  <span aria-hidden="true">🔔</span> Where Motifs Gather
  <span class="badge">Motifs &amp; Symbolic Functions</span>
</button>
```

Add the pane as a direct child of `.main-viewport`, alongside `pane-process`, `pane-gallery`, `pane-eval` and `pane-books`. Do not nest it within an existing pane. The markup below is a scaffold: implement the chart sections in Sections 4–8 of this specification.

```html
<div id="pane-motifs" class="view-pane">
  <div class="wmg-root">
    <header class="wmg-intro">
      <h2>Where Motifs Gather</h2>
      <p>Thematic and Symbolic Transformations in English-Language Poetry, 1798–1929</p>
      <p>Computational feasibility and the proposed literary-historical investigation.</p>
    </header>
    <nav class="wmg-nav" aria-label="Motif research sections">
      <a href="#wmg-overview">Research Overview</a>
      <a href="#wmg-retrieval">Hidden Motifs &amp; Retrieval</a>
      <a href="#wmg-history">Historical Patterns</a>
      <a href="#wmg-feasibility">Comparative Feasibility</a>
      <a href="#wmg-evidence">Literary Evidence &amp; Work Plan</a>
    </nav>
    <section id="wmg-overview"><h3>Research Overview</h3></section>
    <section id="wmg-retrieval"><h3>Hidden Motifs &amp; Retrieval</h3></section>
    <section id="wmg-history"><h3>Historical Patterns</h3></section>
    <section id="wmg-feasibility"><h3>Comparative Feasibility</h3></section>
    <section id="wmg-evidence"><h3>Literary Evidence &amp; Work Plan</h3></section>
  </div>
</div>
```

Scoped CSS starting point (append to the existing stylesheet):

```css
#pane-motifs .wmg-root {
  --wmg-bells: #D4A64B; --wmg-flowers: #D477A0; --wmg-birds: #54A6CF;
  max-width: 1480px; width: 100%; margin: 0 auto;
  padding: clamp(12px, 2vw, 28px); color: var(--text-main);
  overflow-wrap: anywhere;
}
#pane-motifs { overflow-y: auto; }
#pane-motifs .wmg-nav { display: flex; flex-wrap: wrap; gap: 8px; margin: 16px 0; }
#pane-motifs .wmg-nav a {
  padding: 8px 12px; border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm); color: var(--text-accent);
  text-decoration: none;
}
#pane-motifs section { margin: 24px 0; scroll-margin-top: 16px; }
#pane-motifs .wmg-grid { display: grid; gap: 16px;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 290px), 1fr)); }
#pane-motifs .wmg-card { background: var(--bg-card); padding: 16px;
  border: 1px solid var(--border-subtle); border-radius: var(--radius-md); }
#pane-motifs .wmg-caption { font-size: .85rem; color: var(--text-muted); line-height: 1.5; }
#pane-motifs .wmg-track { width: 100%; min-height: 16px;
  background: var(--bg-elevated); border-radius: 5px; overflow: hidden; }
#pane-motifs .wmg-fill { display: block; height: 16px; }
#pane-motifs .wmg-table-wrap { overflow-x: auto; }
#pane-motifs :focus-visible { outline: 2px solid var(--border-focus); outline-offset: 3px; }
@media print {
  #pane-motifs .wmg-nav, #pane-motifs .wmg-controls { display: none; }
  #pane-motifs .wmg-card { break-inside: avoid; }
}
```

Initialize the motif charts on first activation, using a namespaced function such as `window.WMG.init()`. At the end of the existing `switchMainTab()` function, add an optional `if (tabKey === 'motifs') window.WMG?.init();` call. Use an initialization flag and resize handling for charts measured while the pane was hidden. Do not change existing routing for `detm`, `hierarchy`, `temporal`, `landscape` or `sunburst`. Verify keyboard access, tab switching and the existing gallery and book catalog after the change.

## 3. Source data and evidence contract

Use the two authoritative archives, rather than copying statistics from older screenshots or HTML visualizations. For motif retrieval and localization use `motif_expansion_feasibility_review.zip` (root `motif_expansion_feasibility/`). For common-panel feasibility use `three_motif_harmonization_v3_1_1_closure.zip` (root `hidden_motifs/runs/three_motif_harmonization_v3_1_1/`). Paths below are relative to those archive roots. The current HTML already contains data from different model views and historical snapshots; never silently merge an older 8,955-poem snapshot or differently defined periods into these calculations.

| Data | Source path |
|---|---|
| Corpus period denominators | `00_baseline/period_population.csv` |
| Candidate period and decade counts | `02_retrieval/family_period_summary.csv`, `family_decade_summary.csv` |
| Leading-author and sensitivity statistics | `02_retrieval/family_author_sensitivity.csv` |
| Family overlap | `02_retrieval/family_overlap.csv` |
| Recurrence and coverage | `03_localization/localization_summary.csv`, `localization_sensitivity.csv`, `poem_family_localization.csv` |
| Primary/hard/affinity set intersections | `04_model_comparison/model_overlap_summary.csv` |
| Equal-budget retrieval | `04_model_comparison/matched_budget_comparison.csv`, `matched_budget_set_overlap.csv` |
| Final uniform panel | Closure `02_offline/case_dispositions.csv` |
| Supplementary adaptive panel | Closure `04_comparison/final_case_dispositions.csv` |
| Comparison totals | Closure `04_comparison/comparative_feasibility_table.csv`, `07_readiness/closure_summary.json` |
| Masked review status | Closure `05_literary_review/review_status.json` |
| Historical readiness | Closure `06_historical/historical_readiness.md`, `detm_common_panel_coverage.csv` |

Prepare a compact, public-safe embedded JSON dataset at build time. Keep source file names in chart captions, archive/checksum and schema information in a provenance object, and source data out of the UI unless useful. Calculate percentages from raw numerators and denominators and round at presentation time. Do not expose case IDs, poem–case mappings, private review forms, per-case predictions, or candidate-ID lists from the matched-budget file. For filtered subsets, recompute the denominator from the relevant eligible population or disable the unsupported filter. No `0` for missing data. The public tab can use aggregate family counts only for the harmonized experiment; suppress fine-grained cell outcomes until the masked review is complete, even though the sampling allocation itself is public.

**Evidence labels:** Lexical candidate (unvalidated); Model association (not a literary theme/function); Feasibility model proposal (technical admission only); Conceptual illustration (not measured); Researcher-supported (only after actual assessment); Research-phase data pending.

## 4. Research Overview

### Infographic 01 — Three motif families, one comparative study

**Priority 2 · Available · Proposal introduction, scope and contribution.**

Create three family cards with motif icon, candidate count, direct candidate count and a short literary motivation. These literary associations are examples to investigate, not computed findings.

| Family | Lexical candidates | Direct candidates | Ambiguous-only candidates | Possible literary contexts |
|---|---:|---:|---:|---|
| Bells & Chimes | 989 | 855 | 134 | Time, ritual, remembrance, mourning |
| Flowers & Gardens | 3,747 | 2,788 | 959 | Beauty, mortality, renewal, transience |
| Birds & Birdsong | 3,273 | 2,294 | 979 | Voice, freedom, inspiration, silence |

Additional metric strip: 12,123 working poem records; 89 author labels (not necessarily distinct people); 166 catalog volumes as shown by the current dashboard; 1798–1929 (132 inclusive calendar years); 8,009 candidate poem–family pairs, representing 5,581 distinct candidate poems. The three families overlap, so do not add their counts and label the sum unique poems. Distinguish the catalog's volume count from the historically eligible research corpus. No new corpus certification is implied.

Optional family selector updates family-specific charts where matching source data exist. Do not apply a misleading global filter to unrelated aggregate panels. A small overlap diagram or pairwise table can show the lexical intersections: bells–flowers 595, bells–birds 539, flowers–birds 1,707; these intersections include any three-way overlap.

**Caption:** “The counts refer to lexical candidates in the working corpus, not contextually confirmed motifs or historical prevalence.”

### Infographic 08 — Motif, theme and symbolic function

**Priority 2 · Conceptual · H3/H4.**

Use a branching flow diagram with selector for each motif: a textual image branches into possible thematic contexts, then alternative symbolic functions. Include an incidental-use endpoint and an unresolved interpretation endpoint. Do not make a fixed taxonomy or suggest that every image must have a symbolic function.

| Motif | Possible thematic contexts | Possible symbolic functions |
|---|---|---|
| Ringing bell | Mourning; religion; time | Commemorating the dead; calling to worship; marking transience |
| Flower or garden | Love; nature; death; beauty | Renewal; fragility; transience |
| Bird or birdsong | Freedom; poetry; grief; nature | Inspiration; transcendence; estrangement |

A single poem may support multiple functions, none, or uncertainty. The themes must be assessed independently of the motif, and any motif–theme link must have contextual evidence. Mark all edges as illustrative. An optional “View codebook” disclosure may summarize the shared criteria for presence, extent, significance, links and function.

## 5. Hidden Motifs & Retrieval

### Infographic 02 — The hidden-motif problem

**Priority 1 · Available · H1/H5.**

Use horizontal grouped bars or three small multiples. Display the fraction of all lexical candidates selected by each mapped model representation. Default to percentage, with a count toggle. Use the actual `model_overlap_summary.csv` intersection values, not the total number selected by the model.

| Method | Bells (N=989) | Flowers (N=3,747) | Birds (N=3,273) |
|---|---:|---:|---:|
| Two-Tier primary | 60 (6.1%) | 466 (12.4%) | 186 (5.7%) |
| Hard clustering | 44 (4.4%) | 626 (16.7%) | 215 (6.6%) |
| Weighted-mean affinity ≥0.65 | 9 (0.9%) | 294 (7.8%) | 78 (2.4%) |
| Maximum affinity ≥0.65 | 170 (17.2%) | 1,335 (35.6%) | 638 (19.5%) |

Tooltip: family, method, lexical denominator, intersection, total selected by model, lexical-only, model-only, neither and Jaccard where available. The total selected counts in method order are bells 82/50/31/283; flowers 530/785/464/1,820; birds 189/224/91/703. The threshold is exploratory and the selection budgets differ. The family facet mapping is a model-based representation, not a definitive motif label.

**Caption:** “Overlap with independent lexical retrieval. These fractions are not recall, because lexical candidates can be ambiguous and model-only selections may contain implicit imagery.” Link to infographic 07 for equal-budget comparisons.

### Infographic 03 — Localized versus recurring motifs

**Priority 1 · Available · H2.**

Create horizontal 100%-stacked bars for one hit-bearing analysis segment versus two or more distinct hit-bearing segments. The first category is not the number of single-segment poems; it describes the distribution of candidate hits. Show separate median coverage dots and a schematic strip of ten segments illustrating localized, recurring and pervasive imagery. The strip is conceptual, not actual poem text.

| Family | All candidates | Multi-segment recurrence | One hit-bearing segment | Median coverage |
|---|---:|---:|---:|---:|
| Bells | 989 | 249 (25.2%) | 740 (74.8%) | 12.5% |
| Flowers | 3,747 | 1,606 (42.9%) | 2,141 (57.1%) | 25.0% |
| Birds | 3,273 | 1,203 (36.8%) | 2,070 (63.2%) | 20.0% |

Add a distinct direct-hit-only recurrence view among candidates with at least one direct hit and at least two analysis segments in the poem:

| Family | Eligible multi-segment direct candidates | Direct hits in ≥2 distinct segments |
|---|---:|---:|
| Bells | 849 | 200 (23.6%) |
| Flowers | 2,765 | 1,022 (37.0%) |
| Birds | 2,271 | 682 (30.0%) |

Do not confuse the `direct_positive_multisegment` subset with `direct_hit_only_multisegment` (which excludes candidates with ambiguous hits as well). The first row of the all-candidate chart uses `subset=all` and `raw_distinct_segment_recurrence_n`; the second view uses `subset=direct_positive_multisegment` and `direct_only_recurrence_n`. For author/length/fallback sensitivity, use `localization_sensitivity.csv` with explicit subset labels. Exact poem-level filters need `poem_family_localization.csv`, applied at build time or with a safe aggregate export. Exclude row-level IDs from the public JSON.

**Caption:** “Lexical recurrence across non-overlapping exact-offset analysis blocks is distinct from literary significance; a single occurrence may be central to a poem.”

### Infographic 06 — Why dominant-topic models may miss localized imagery

**Priority 2 · Conceptual interactive demonstration · H1/H2/H5.**

Show eight equal-length segments with illustrative affinity scores `[.23,.18,.21,.90,.16,.19,.24,.15]`. Use an adjustable local peak slider (0.30–1.00) and exploratory threshold slider (0.20–0.95, default 0.65). Display the mean and maximum, threshold line and whether either pooled score reaches the chosen cutoff. With default values, mean is 0.2825 (display 0.283), max 0.90. Neither is a probability; a directly embedded whole poem is also a separate representation.

```js
const scores = [0.23, 0.18, 0.21, peak, 0.16, 0.19, 0.24, 0.15];
const mean = scores.reduce((a, b) => a + b, 0) / scores.length;
const max = Math.max(...scores);
const meanSelected = mean >= threshold;
const maxSelected = max >= threshold;
```

Use an SVG bar chart with horizontal threshold line. Label this as an illustrative experiment. An actual poem view can later link to the existing poem profile/narrative arc explorer, but only if the displayed segment scores are mapped to exact canonical source passages. Do not reuse approximate model segments as if their source offsets were verified, and do not reveal masked cases.

### Infographic 07 — Matched-budget retrieval comparison

**Priority 2 · Available · H5.**

Use grouped bars, initially at K=250 selected poems per method per family. Provide a budget selector for fixed 100, 250, 500 and family-specific weighted-mean threshold selection size. The latter is comparable within family, not across families. Read `budget_type`, `K`, `selected`, `lexical_intersection`, `fraction_lexical_candidates_selected`, `selected_lexical_fraction` and tie-break rule from `matched_budget_comparison.csv`. Reproduce the stable poem-ID tie-breaking when deriving any further budgets. Do not invent intermediate budgets or re-rank from rounded dashboard values.

| Method at K=250 | Bells | Flowers | Birds |
|---|---:|---:|---:|
| Weighted mean | 51 | 171 | 192 |
| Maximum | 154 | 228 | 239 |
| Background adjusted | 95 | 219 | 225 |

At equal selection budgets the bell family has the largest absolute difference between weighted-mean and maximum lexical overlaps (103). This is consistent with a localization explanation but not proof of accuracy or causation. Add toggles for intersection count, proportion of lexical candidates selected, and proportion of selected poems also lexical candidates. The last is not precision. Use `matched_budget_set_overlap.csv` for method-to-method overlap and unique lexical candidates, excluding the raw candidate-ID fields. Research-phase independently judged precision/recall must be disabled until reference assessments exist.

## 6. Historical Patterns

### Infographic 04 — Candidate trajectories across the four periods

**Priority 1 · Available · H4 motivation.**

Create a line chart with three family series or small multiples and the exact four operational period labels. Default to the candidate count divided by the period's corpus count. A count toggle prevents confusion about period population size; a direct-candidate toggle uses `direct_candidates`, not the overall direct totals repeated across bins. Offer decade view from the decade CSV (1790s and 1920s represent partial/end-point decades as applicable; show actual coverage). Retain the operational-bin label on every display.

| Period | Corpus records | Bells | Flowers | Birds |
|---|---:|---:|---:|---:|
| 1798–1839 | 1,650 | 264 (16.0%) | 829 (50.2%) | 703 (42.6%) |
| 1840–1869 | 2,806 | 245 (8.7%) | 835 (29.8%) | 704 (25.1%) |
| 1870–1899 | 3,413 | 253 (7.4%) | 916 (26.8%) | 840 (24.6%) |
| 1900–1929 | 4,254 | 227 (5.3%) | 1,167 (27.4%) | 1,026 (24.1%) |

The bell candidate rate declines; flowers have a small later increase after a decline; avian rates fall early and then are comparatively stable. These are descriptive patterns in the working corpus, not proof of historical decline or change of meaning. Period lengths differ, so connect categorical bins rather than imply regularly spaced annual measurements. Avoid confidence intervals for these raw corpus-descriptive rates unless an appropriate uncertainty model is developed. If adding historical verified-sample data later, show it as a separate analysis with date eligibility, sampling weights and denominators.

### Infographic 05 — Author dominance and historical robustness

**Priority 2 · Available · Historical controls.**

Use the same period axis and family colors as infographic 04. Display one of three estimands: poem-weighted rate (`candidate_rate`), mean within-author-label candidate rate (`author_balanced_candidate_rate`), and rate excluding the leading candidate author for each family-period (`leave_leader_out_rate` or `candidate_rate_without_leader`). Label the excluded author in tooltips. These modes are alternative descriptive summaries, not increasingly correct estimates of a population.

| Mode | Family | 1798–1839 | 1840–1869 | 1870–1899 | 1900–1929 |
|---|---|---:|---:|---:|---:|
| Author balanced | Bells | 33.7% | 19.2% | 18.2% | 8.5% |
| Author balanced | Flowers | 58.0% | 49.4% | 38.5% | 32.1% |
| Author balanced | Birds | 56.0% | 40.0% | 34.9% | 25.8% |
| Leave leader out | Bells | 14.1% | 7.6% | 6.6% | 5.1% |
| Leave leader out | Flowers | 44.1% | 42.6% | 24.6% | 26.3% |
| Leave leader out | Birds | 40.7% | 34.6% | 23.4% | 23.3% |

Add a concentration bar beneath the trend: Felicia Hemans accounts for 127/264 bell candidates (48.1%), 400/829 floral candidates (48.3%), and 307/703 avian candidates (43.7%) in the first period. Use `leading_author_share`, optionally HHI and effective authors, with definitions. The high shares concern candidates, not all poems. Some leader-excluded rates rise because the excluded author has a lower within-author candidate rate than the remaining corpus. Preserve this rather than imposing a monotone pattern.

**Caption:** “Author controls demonstrate sensitivity to the composition of the working corpus. Historical eligibility, dated versions and original-English status require subsequent verification.”

### Infographic 12 — Historical transformation of symbolic functions

**Priority 3 · Research-phase data required · H4.**

Reserve a chart section for the principal literary outcome: family × supported symbolic function × historical period. Initially show a conceptual research framework and an explicit “Awaiting researcher-supported, historically eligible observations” message. Do not populate a measured history using 30 model proposals, lexical trend rates or topic affinities. Do not pre-assign a directional transition to Romantic/Victorian versus early twentieth-century periods. If examples are useful, list possible functions without claiming they belong to a particular epoch (bells: ritual, commemoration, irony; flowers: renewal, fragility, transience; birds: poetic voice, silence, estrangement).

Future view: a faceted heatmap with family panels, supported function rows, four period columns; count, weighted proportion and uncertainty controls, and a table with the relevant eligible denominator. Allow multiple functions per poem; sum of function proportions may exceed 100%. Separate assessed-no-function from unresolved or not-assessed. Historical analyses require locked reader-supported function categories, original-English eligibility, adjudicated publication/text-version dates for sampled comparison populations, adequate support and justified sampling weights. Show continuity and counterexamples, not only change. Suppress cells with inadequate support according to the research protocol.

## 7. Comparative Feasibility

### Infographic 09 — Harmonized 120-case feasibility study

**Priority 1 · Available · Methodological feasibility.**

First display the design matrix: 3 motif families × 4 operational periods, 10 cases per cell (40 per family, 120 poem–family pairs in all; 119 distinct poems). Each cell has four direct-lexical cases, two ambiguous-only, two model-only and two neither-method cases. Make the strata legend consistent across all families, using four distinct neutral/accent swatches and labels (do not change colors according to family). Explain that “neither” is a retrieval stratum, not a true-negative class. One common Qwen2.5 14B model, codebook and evidence-verification procedure. The design matrix shows planned allocation, not individual dispositions.

Below it show uniform technical presence-disposition bars (each family N=40):

| Family | Present | Absent | Unresolved | Usable (Present + Absent) | Function proposals | Cases with ≥1 proposal |
|---|---:|---:|---:|---:|---:|---:|
| Bells | 22 | 8 | 10 | 30 (75.0%) | 10 | 9 |
| Flowers | 28 | 4 | 8 | 32 (80.0%) | 4 | 4 |
| Birds | 29 | 4 | 7 | 33 (82.5%) | 16 | 14 |
| Total | 79 | 16 | 25 | 95 (79.2%) | 30 | 27 |

Summary metrics: 76 fully admitted, 19 partially admitted, 25 unresolved presence; 68 complete function assessments among 79 admitted positives, including 42 completed assessments with no supported function. A retained local function may exist in a partially assessed case. 51/51 eligible admitted positive bell/bird cases have an admitted acoustic status; not necessarily sound. Flowers and admitted absences are acoustically inapplicable.

Use an optional collapsed “Supplementary targeted reassessment” details element: five cases reassessed; three additional admitted positives, one additional function proposal. The adaptive layer has 82 Present, 16 Absent, 22 unresolved, 98 usable, 31 functions across 28 cases, 76 fully admitted, 22 partially admitted, 68 complete function assessments and 42 completed no-function assessments. Acoustic usability is 51/54 eligible positives. Label this as a second processing layer of the *same sample*, not a second experiment with independent cases. No charts of software version history are needed.

**Caption:** “A deliberately stratified development sample. Technical usability is neither independently validated literary accuracy nor population prevalence. The masked literary review remains pending.”

### Infographic 10 — The floral symbolism diagnostic

**Priority 1 · Available · H3/H4; R1 diagnostic.**

Display percentage of admitted positives with at least one retained symbolic-function proposal. The numerator is **cases**, not number of proposals. Use a shared 0–100% axis and numerator/denominator labels.

| Family | Positive cases | Cases with ≥1 proposal | Rate | Proposals |
|---|---:|---:|---:|---:|
| Bells | 22 | 9 | 40.9% | 10 |
| Flowers | 28 | 4 | 14.3% | 4 |
| Birds | 29 | 14 | 48.3% | 16 |

Also show assessment outcomes among admitted positives using mutually exclusive case categories: ≥1 retained proposal; complete assessment with no supported function; unresolved/not-assessed without a proposal. For the uniform panel these are bells 9/11/2, flowers 4/19/5, birds 14/12/3. Derive directly from the closure case dispositions and do not infer “no symbolic function” from all cases without a retained proposal. Where useful, distinguish the complete versus partial assessments within the proposal category. This prevents the main comparison from obscuring missingness.

Below the chart show three competing explanations: genuinely descriptive/incidental floral usage; interpretive difficulty or inadequate contextual evidence; overly restrictive model or codebook criteria. Connect these to **R1 — targeted floral diagnostic**, which uses the 16 floral cases within the balanced 48-case masked review. Include the possible limitation to H4 precision and the plan to adjust later sampling or narrow comparisons without changing evidentiary standards. Do not try to equalize function frequencies. No literary conclusion follows from the current rates.

## 8. Literary Evidence & Work Plan

### Infographic 11 — Motif–theme relationship explorer

**Priority 3 · Partial data · H3.**

Design a bipartite network or matrix with the three family nodes on the left and model-derived facet/topic categories on the right. Begin with an explicitly schematic network, or use existing aggregate co-selection data only when the exact family mapping and comparison denominators are established. Example conceptual theme labels: mortality, faith, love, war and memory, nature, poetic voice. Use equal-width dashed edges for hypothetical examples; never assign arbitrary measured widths. No automatically inferred motif–theme literary link from topic-model co-selection alone.

Future controls: motif; period; Two-Tier macro/facet or D-ETM topic; conditional association, joint count or lift; weighted mean/maximum/background-adjusted affinity; author weighting. Distinguish D-ETM posterior topic probabilities from independent centroid cosine affinities; the latter do not sum to one. D-ETM profiles exist for 9,543/12,123 corpus records and 112/120 common-panel cases, so use matched eligible denominators and leave missing profiles missing. When validated evidence is available, add a separate researcher-supported relationship layer, using the same theme/function crosswalk frozen after R1. An edge click can show associated texts and author/period distribution only for unrestricted, source-verified examples. Do not join by title alone; use stable poem IDs privately.

### Infographic 13 — Close-reading and evidence explorer

**Priority 3 · Partial data · Close reading; H3/H4.**

Create a two-pane poem view integrated with the existing poem-profile explorer. Left: canonical poem text with verified passages highlighted, selectable context/segments. Right: motif family, expression/subtype, extent and significance, acoustic status where applicable, theme, motif–theme link, proposed function, rationale, alternative reading, uncertainty, source/version and date status. Permit independent text evidence for each interpretation and multiple functions. Preserve distinctions between traceable quotes and literary support. Provide a separate label for model proposal versus researcher-supported reading. Offer representative exposed examples (e.g. Sassoon's *Joy-Bells* if its exact source/version is verified), and other examples from the proposal only after checking actual wording and source availability. No schematic highlights represented as real evidence. Before review locks, do not publish individual cases or candidate-level joins from the masked panel. The initial implementation can be a non-data-bearing interface mockup with a clear pending label.

### Infographic 14 — Research phases and evidence status

**Priority 2 · Available · Work plan.**

Use a vertical or horizontal six-stage timeline, with an initial completed “Computational feasibility” marker. The timeline is a dependency/work plan, not a calendar forecast. Label all six research phases as planned unless actual completion evidence exists.

| Phase | Main activity | Deliverable |
|---|---|---|
| Completed pre-research | Corpus, retrieval, topic models, harmonized feasibility and evidence verification | Reproducible common computational foundation |
| R1 | Literary review and floral diagnostic | 48 masked cases, 16/family; one per period × stratum; delayed reassessment at least 14 days after the actual first-round lock |
| R2 | Corpus provenance and retrieval | Original-English eligibility, source/version dates for sampled populations, independent passage retrieval and reference sampling |
| R3 | Textual distribution and model comparison | H1, H2, H5 with appropriate reference evidence |
| R4 | Researcher-led thematic and symbolic interpretation | H3; supported links/functions and contextual readings |
| R5 | Historical transformation | H4; verified comparison populations and controlled historical analyses |
| R6 | Literary-historical synthesis | Integrated interpretation, reproducible data and final writing |

Add a small reader-review design matrix (3 families × 4 periods × 4 retrieval strata, one case per cell) if desired. Show “48-case masked review prepared; agreement not yet measured,” not a fabricated progress or accuracy value. First and second assessments are not independent readers. Keep historical verification scoped to sampled evaluation and comparison populations rather than all 12,123 records. The 24-case historical feasibility audit is not full historical validation.

## 9. Build-time extraction and compact JSON

The following Python example can be run with only the standard library from the directory containing the two source archives. It extracts aggregate rows, verifies core counts, and generates a compact HTML `<script type="application/json">` block ready to insert into the main document. This intentionally exports only public-safe aggregate data and not private masked cases. Do not insert the full source CSVs or ZIP contents into the HTML. If the source archive changes, fail the assertions and reconcile the figures before updating the dashboard. Preserve source checksums in the embedded metadata.

```python
import csv, hashlib, io, json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

F = ('bells', 'flowers', 'birds')
P = ('1798–1839', '1840–1869', '1870–1899', '1900–1929')
expansion = Path('motif_expansion_feasibility_review.zip')
closure = Path('three_motif_harmonization_v3_1_1_closure.zip')

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def csv_rows(z, suffix):
    # Paths are resolved by a unique full suffix, not an ambiguous basename.
    matches = [n for n in z.namelist() if n.endswith('/' + suffix)]
    assert len(matches) == 1, (suffix, matches)
    return list(csv.DictReader(io.StringIO(z.read(matches[0]).decode('utf-8-sig'))))

def select(rows, fields, family=True):
    # Export only a named allowlist of aggregate fields.
    return [{k: r[k] for k in fields} for r in rows
            if not family or r['family'] in F]

def aggregate_panel(rows):
    assert len(rows) == 120 and len({r['case_id'] for r in rows}) == 120
    out = []
    for family in F:
        g = [r for r in rows if r['family'] == family]
        assert len(g) == 40
        positive = [r for r in g if r['presence_disposition'] == 'admitted'
                    and r['presence_value'] == 'Present']
        absent = sum(r['presence_disposition'] == 'admitted'
                     and r['presence_value'] == 'Absent' for r in g)
        proposals = [r for r in positive if int(r['active_function_claims']) > 0]
        none = sum(r['function_assessment'] == 'None_supported'
                   and r['function_disposition'] == 'complete' for r in positive)
        out.append(dict(family=family, selected=len(g), present=len(positive),
                        absent=absent, unresolved=len(g)-len(positive)-absent,
                        usable=len(positive)+absent,
                        function_proposals=sum(int(r['active_function_claims']) for r in g),
                        cases_with_proposal=len(proposals), none_complete=none,
                        no_proposal_unresolved=len(positive)-len(proposals)-none,
                        complete_function_assessments=sum(r['function_disposition']=='complete' for r in positive),
                        acoustic_applicable=len(positive) if family!='flowers' else 0,
                        acoustic_admitted=sum(r['acoustic_disposition']=='admitted' for r in positive)
                            if family!='flowers' else 0,
                        fully_admitted=sum(r['case_disposition']=='fully_admitted' for r in g),
                        partially_admitted=sum(r['case_disposition']=='partially_admitted' for r in g)))
    return out

with ZipFile(expansion) as e, ZipFile(closure) as c:
    periods = select(csv_rows(e, '02_retrieval/family_period_summary.csv'), (
        'family','period','poems','candidates','direct_candidates','ambiguous_only_candidates',
        'candidate_rate','author_labels_all','candidate_author_labels','leading_author',
        'leading_author_count','leading_author_share','author_hhi','effective_authors',
        'author_balanced_candidate_rate','leave_leader_out_rate'))
    decades = select(csv_rows(e, '02_retrieval/family_decade_summary.csv'), (
        'family','decade','poems','candidates','direct_candidates','ambiguous_only_candidates'))
    localization = select(csv_rows(e, '03_localization/localization_summary.csv'), (
        'family','subset','candidate_n','raw_distinct_segment_recurrence_n',
        'direct_only_recurrence_n','multi_segment_n','single_segment_n','candidate_median_coverage'))
    sensitivity = select(csv_rows(e, '03_localization/localization_sensitivity.csv'), (
        'family','sensitivity','candidate_n','recurrence_n','recurrence_rate',
        'mean_coverage','median_coverage','leading_author','recurrence_rate_without_leader'))
    overlap = select(csv_rows(e, '04_model_comparison/model_overlap_summary.csv'), (
        'family','method','eligible_n','lexical_candidates','model_selected','intersection',
        'lexical_overlap_fraction','model_overlap_fraction','jaccard','lexical_only','model_only','missed_by_both'))
    budgets = select(csv_rows(e, '04_model_comparison/matched_budget_comparison.csv'), (
        'family','budget_type','K','method','lexical_candidates','selected','lexical_intersection',
        'fraction_lexical_candidates_selected','selected_lexical_fraction','tie_break'))
    budget_pairs = select(csv_rows(e, '04_model_comparison/matched_budget_set_overlap.csv'), (
        'family','budget_type','K','method_a','method_b','selection_intersection','selection_union',
        'selection_jaccard','a_only_candidates','b_only_candidates','shared_candidates'))
    pairs = [r for r in csv_rows(e, '02_retrieval/family_overlap.csv')
             if r['family_a'] in F and r['family_b'] in F]
    period_population = csv_rows(e, '00_baseline/period_population.csv')
    uniform = aggregate_panel(csv_rows(c, '02_offline/case_dispositions.csv'))
    adaptive = aggregate_panel(csv_rows(c, '04_comparison/final_case_dispositions.csv'))

assert len(periods) == 12 and {r['period'] for r in periods} == set(P)
assert sum(int(r['poems']) for r in period_population) == 12123
assert [sum(int(r['candidates']) for r in periods if r['family']==f) for f in F] == [989,3747,3273]
assert [sum(int(r['direct_candidates']) for r in periods if r['family']==f) for f in F] == [855,2788,2294]
assert [r['present'] for r in uniform] == [22,28,29]
assert [r['absent'] for r in uniform] == [8,4,4]
assert [r['cases_with_proposal'] for r in uniform] == [9,4,14]
assert sum(r['usable'] for r in uniform) == 95
assert sum(r['function_proposals'] for r in uniform) == 30
assert sum(r['none_complete'] for r in uniform) == 42
assert sum(r['complete_function_assessments'] for r in uniform) == 68
assert sum(r['usable'] for r in adaptive) == 98
assert sum(r['function_proposals'] for r in adaptive) == 31

data = dict(schema='wmg-aggregates-v1',
            sources={expansion.name:sha256(expansion),closure.name:sha256(closure)},
            family_order=F, period_order=P, period_population=period_population,
            periods=periods, decades=decades, localization=localization,
            sensitivity=sensitivity, overlap=overlap, budgets=budgets,
            budget_pairs=budget_pairs, family_overlap=pairs,
            uniform=uniform, adaptive=adaptive)
# Escape HTML-sensitive characters in the JSON to prevent script-end injection.
payload = json.dumps(data, ensure_ascii=False, separators=(',',':'))
payload = payload.replace('&','\\u0026').replace('<','\\u003c').replace('>','\\u003e')
Path('wmg_data_snippet.html').write_text(
    '<script type="application/json" id="wmg-data">'+payload+'</script>\n', encoding='utf-8')
```

All numeric CSV fields in this example remain strings; use explicit `Number()` conversion after testing that the input is not blank/null (do not accidentally convert a missing value to zero). Aggregate panel fields are numbers. Insert the generated script once before the dashboard's motif initialization script. No remote fetch is required, so the resulting self-contained HTML can work from `file://`. The example does not export the masked 48 case identities or any poem-level case records. If an actual poem browser is added later, perform a separate public-safe eligibility check.

### Example chart renderer for immediate use

The following reusable HTML/CSS bar function demonstrates how to render two of the priority-one charts (02 and 10) from the embedded dataset. Create a `<div id="wmg-overlap" class="wmg-card"></div>` inside `#wmg-retrieval`, and `<div id="wmg-floral" class="wmg-card"></div>` inside `#wmg-feasibility`. The remaining cards use the same data and design contracts described above; this example is not a full implementation of all 14 charts.

```html
<script>
window.WMG = (() => {
  let initialized = false;
  const labels = {bells:'Bells & Chimes',flowers:'Flowers & Gardens',birds:'Birds & Birdsong'};
  const colors = {bells:'#D4A64B',flowers:'#D477A0',birds:'#54A6CF'};
  const methods = {primary:'Two-Tier primary',hard:'Hard clustering',
    weighted_mean_065:'Weighted-mean affinity ≥ 0.65',maximum_065:'Maximum affinity ≥ 0.65'};
  const text = (tag, value, cls) => {
    const el = document.createElement(tag); el.textContent = value;
    if (cls) el.className = cls; return el;
  };
  function bar(parent, name, numerator, denominator, color, mode='percent') {
    const row = document.createElement('div'); row.style.margin = '10px 0 14px';
    const valid = Number.isFinite(numerator) && Number.isFinite(denominator) && denominator > 0;
    const pct = valid ? 100*numerator/denominator : null;
    const label = valid ? `${name} — ${numerator.toLocaleString()}/${denominator.toLocaleString()}`+
      (mode==='percent' ? ` (${pct.toFixed(1)}%)` : '') : `${name} — unavailable`;
    row.append(text('p', label));
    const track = document.createElement('div'); track.className='wmg-track';
    track.setAttribute('role','img'); track.setAttribute('aria-label',label);
    if (valid) {
      const fill=document.createElement('span'); fill.className='wmg-fill';
      fill.style.width=`${pct}%`; fill.style.background=color; track.append(fill);
    }
    row.append(track); parent.append(row);
  }
  function init() {
    if (initialized) return;
    const node = document.getElementById('wmg-data');
    if (!node) throw new Error('Missing embedded Where Motifs Gather dataset');
    const data = JSON.parse(node.textContent);
    if (data.schema !== 'wmg-aggregates-v1') throw new Error('Unsupported motif data schema');
    const overlap=document.getElementById('wmg-overlap');
    const floral=document.getElementById('wmg-floral');
    if (!overlap || !floral) throw new Error('Missing motif chart containers');
    overlap.replaceChildren(text('h4','Lexical candidate overlap with topic-model selections'));
    const mode = document.createElement('select'); mode.setAttribute('aria-label','Overlap label mode');
    for (const [v,l] of [['percent','Counts and percentages'],['count','Counts']]) {
      const opt=text('option',l);opt.value=v;mode.append(opt);
    }
    overlap.append(mode);
    const bars=document.createElement('div'); overlap.append(bars);
    function renderOverlap() {
      bars.replaceChildren();
      for (const f of data.family_order) {
        bars.append(text('h5',labels[f]));
        for (const [key,label] of Object.entries(methods)) {
          const r=data.overlap.find(x=>x.family===f&&x.method===key);
          if (r) bar(bars,label,Number(r.intersection),Number(r.lexical_candidates),colors[f],mode.value);
        }
      }
    }
    mode.addEventListener('change',renderOverlap); renderOverlap();
    overlap.append(text('p','Source: model_overlap_summary.csv. Set overlap, not validated recall. Bars retain a percentage scale in both label modes.','wmg-caption'));
    floral.replaceChildren(text('h4','Admitted positives with at least one function proposal'));
    for (const r of data.uniform) bar(floral,labels[r.family],r.cases_with_proposal,r.present,colors[r.family]);
    floral.append(text('p','Source: harmonized uniform case dispositions. Proposals are not independently validated literary functions; R1 will investigate the lower floral yield.','wmg-caption'));
    initialized=true;
  }
  return {init};
})();
</script>
```

The above chart renderer uses text nodes rather than injecting untrusted HTML. For the remaining charts, use native SVG or project-consistent chart rendering with accessible labels, tooltips and fallback tables. Keep all new IDs/classes and script variables prefixed with `wmg-`/`WMG` to avoid collisions.

## 10. Implementation priorities and acceptance checks

| Priority | Infographics | Gate |
|---|---|---|
| 1 — Initial release | 02 Hidden motifs; 03 Recurrence; 04 Historical trajectories; 09 Common feasibility; 10 Floral diagnostic | Verified source aggregates, captions, denominators and working controls |
| 2 — Complete explanatory tab | 01 Overview; 05 Author controls; 06 Pooling demo; 07 Equal-budget retrieval; 08 Conceptual framework; 14 Work plan | Source and conceptual labels consistent; no new inference |
| 3 — Research explorer | 11 Motif–theme explorer; 13 Evidence explorer; 12 Historical functions | Safe conceptual placeholder first; measured functions only after research validation |

Eleven graphics can be built now from available aggregate data or openly labeled conceptual examples. The last three require additional research data and/or safe source mapping for their full empirical implementation. Add the five first-priority charts initially, then complete the remaining explanatory visualizations. Do not retrain topic models or re-run the harmonized panel to populate them.

### Validation checklist

- [ ] Existing four main tabs, gallery and book catalog still work; new main pane opens correctly; no duplicate IDs or JavaScript errors.
- [ ] Core source archives and selected tables are versioned and checksummed; 12,123 corpus denominator, 989/3,747/3,273 lexical counts, 120 panel cases, 95 uniform and 98 adaptive usable judgments, 30/31 function proposals reproduce exactly.
- [ ] Four periods match the research proposal, not older era boundaries; historical dates clearly operational; all historical rates use correct denominators.
- [ ] Recurrence labels distinguish hit-bearing segments from poem segmentation counts; direct subset denominator correct.
- [ ] Equal-budget display derives from the correct method and K; missing data not zero; thresholds and affinities not described as probabilities.
- [ ] Uniform and adaptive comparisons separated; completed assessment with no function differs from unresolved and not assessed; proposal counts differ from case counts.
- [ ] All chart filters operate only on supported populations. Display numerator, denominator, source and evidence status; no false precision/recall or implied historical causal result.
- [ ] No private masked case IDs, packet membership, individual predictions, source crosswalk or answer keys embedded in HTML, JSON or linked public assets. Inspect the serialized output, not just the visible UI.
- [ ] Conceptual diagrams labeled illustrative; future H4 plots unpopulated until supported dated evidence exists. No arbitrary edge weights or invented text/quotes.
- [ ] Responsive view, accessible labels, keyboard controls, readable legend, printable/exportable chart and data-table fallback; check in the same browser and offline mode as the existing self-contained dashboard.

## 11. Implementation status and limitations

This specification follows the preceding 14-infographic recommendation and the actual reviewed HTML structure. The numeric tables were cross-checked against the supplied motif-expansion CSVs and final closure summaries/case dispositions. Chart semantics, code snippets, the priority order and the new tab structure are proposed implementation choices. The existing HTML itself is unchanged. The full new chart suite has not been implemented or browser-tested; the snippets are integration examples. No new inference, human literary assessment or historical date verification was performed. The public-facing dashboard should communicate the research motivation and established computational feasibility, and present the literary and historical investigation as the next stage rather than a completed result.
