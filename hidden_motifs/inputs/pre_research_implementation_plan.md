# Hidden Motifs and Thematic Multiplicity in English-Language Poetry, 1798–1929
## Pre-research implementation plan — preparation for research proposal v1.2

**Purpose:** Complete a bounded feasibility and data-quality phase before revising the research proposal and commencing the literary investigation. This is an implementation specification, not a replacement for the research proposal.

**Research question to retain:** How do recurring poetic motifs shift their thematic associations and symbolic functions across 1798–1929, beyond what dominant-topic classifications reveal?

**Inputs:** `hdbscan_soft_membership_results(1).csv`, `hdbscan_soft_membership_results(1).md`, `index(20261202-115815).html`, `hidden_motifs_research_plan_v1_1.md`. Also retain the previous native-membership export for provenance only. The companion `pre_research_audit.py` is a non-destructive starter implementation for the supplied CSV and HTML and optional full-text/segment exports. It does not train models or automatically validate literary meaning.

## 0. Objectives, scope and execution order

The research is not another topic-model optimization exercise. The corrected centroid-affinity data are a useful exploratory instrument. The preliminary phase must establish whether the two proposed case studies are feasible, whether the scores offer evidence beyond generic semantic similarity, and which data are needed for independent motif and symbolic-function analysis.

| Work package | Objective | Output | Dependency |
|---|---|---|---|
| WP0 | Freeze inputs and configure reproducible run | Manifest, checksums, environment | None |
| WP1 | Reconcile exports, terminology and identifiers | Validated baseline, issue register | WP0 |
| WP2 | Characterize common-affinity and centroid redundancy | Specificity diagnostics, candidate comparisons | WP1 baseline |
| WP3 | Verify independent motif retrieval feasibility | Candidate spans, overlap tables, small review sample | Canonical texts + WP1 |
| WP4 | Confirm segment-level evidence and date provenance | Segment data contract, reconstruction test, availability report | WP1; upstream artifacts |
| WP5 | Focused literature review and research-gap decision | Evidence matrix, bibliography, revised question if needed | Parallel |
| WP6 | Make readiness decision and prepare v1.2 | Decision memo, frozen pilot inputs, proposal change list | WP1–WP5 |

**Do not do yet:** Full contextual classifier training, final threshold tuning, full human annotation, formal historical significance tests, corpus expansion, HDBSCAN/BERTopic retraining, D-ETM retraining, or final literary claims. Negative results are acceptable. Stop after the feasibility gates, not after finding a positive literary result.

## 1. WP0 — Reproducible workspace

### 1.1 Create an isolated run directory

```text
hidden_motifs/
  inputs/                         # immutable originals or read-only references
  config/                         # thresholds, lexicon, date bins, schema mapping
  scripts/pre_research_audit.py
  runs/preflight_001/
    01_baseline/
    02_specificity/
    03_retrieval/
    04_segment_provenance/
    05_literature/
    06_readiness/
  tests/
```

Copy the companion script into `scripts/`, or run it directly. Use Python 3.10+ with NumPy, pandas and SciPy. PyArrow is necessary only for Parquet inputs. Record actual library versions and git commit; use a locked environment for subsequent reruns.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install numpy pandas scipy pyarrow
python -m pip freeze > requirements.lock.txt
python scripts/pre_research_audit.py \
  --csv 'inputs/hdbscan_soft_membership_results(1).csv' \
  --html 'inputs/index(20261202-115815).html' \
  --out runs/preflight_001/diagnostics
```

The script writes all CSV-only baseline and specificity diagnostics into the specified directory. Copy or reference these from the corresponding WP directories; do not duplicate conflicting authoritative tables. Use a new output directory for every distinct experiment. Save stdout and any failure logs. The script uses the actual 274-column schema, not invented alternative column names.

### 1.2 Freeze conventions

- Population: 12,123 canonical poems, 89 author labels, dates 1798–1929; verify the metadata again if the input changes. Author labels may be collection/coauthor labels, not necessarily individual persons.
- Non-outlier: `soft_hdbscan_hard_facet_id >= 0` (10,338 rows).
- Facet IDs: integers 0–58 in assignment columns; `F00`–`F58` in affinity column names; `-1` denotes unassigned/noise, never a centroid index.
- Exploratory weighted-mean multi-facet threshold 0.65; abstention threshold 0.55 applied to the highest weighted-mean affinity; ambiguity margin 0.05 applied to top-one minus top-two. These are baseline settings, not validated literary cutoffs.
- Preserve raw, unweighted mean and maximum aggregations separately. Do not normalize them into probabilities.
- Use the following **exploratory** period boundaries consistently: 1798–1836, 1837–1880, 1881–1900, 1901–1913, 1914–1929 (inclusive); also report decades. These bins are operational choices, not immutable literary periods.
- All checks must join by `poem_id`, never row order, title alone or author/title fuzzy matching. Retain full precision for inference; dashboard rounding is presentation only.

**Gate WP0:** Input checksums and run metadata are saved; configuration and original inputs are frozen. Never overwrite the original exports.

## 2. WP1 — Data reconciliation and baseline freeze

### 2.1 Verify the complete CSV and all assignment stages

Run the starter script. It detects the 59 columns for each of the three methods by stable facet ID, checks score ranges, verifies unique IDs and valid assignment ranges, tests maximum pooling bounds, checks D-ETM completeness and writes the baseline tables. Example minimal reproduction:

```python
import numpy as np
import pandas as pd

df = pd.read_csv('inputs/hdbscan_soft_membership_results(1).csv')
cols = {c.split('__')[1]: c for c in df if c.startswith('soft_weighted_mean__')}
assert set(cols) == {f'F{i:02d}' for i in range(59)}
S = df[[cols[f'F{i:02d}'] for i in range(59)]].to_numpy(float)
hard = df.soft_hdbscan_hard_facet_id.to_numpy(int)
primary = df.two_tier_primary_facet_id.to_numpy(int)
valid = hard >= 0
assert df.poem_id.is_unique and np.isfinite(S).all()
assert ((S >= 0) & (S <= 1)).all()
top = S.argmax(axis=1)
print('agreement', (top[valid] == hard[valid]).mean())
print('own affinity median', np.median(S[valid, hard[valid]]))
print('hard/primary disagreements', (hard != primary).sum())
```

Expected results on the supplied fixed export (independently reproduced when testing the starter script):

| Metric | Weighted mean | Mean | Max |
|---|---:|---:|---:|
| Hard/soft agreement, among non-outliers | 60.8241% | 59.7891% | 44.9894% |
| Median own-facet affinity | 0.54737446 | 0.53116357 | 0.62254320 |
| At least two affinities ≥ 0.65 | 910 | 650 | 3,798 |
| Highest affinity < 0.55 | 6,599 | 7,334 | 2,190 |
| Top-two gap < 0.05 | 10,206 | 10,264 | 9,841 |

Also verify 3,158 hard/primary disagreements; 9,543 complete D-ETM profiles, 2,580 missing; 1,785 final residual outliers in the supplied CSV. D-ETM probability sums agree with one to within approximately 6e-6 in the current export. Use tolerance 1e-5 for this precision, not exact floating-point equality. Report ties and near-threshold rounding cases separately. If numbers differ, inspect source version before modifying assumptions.

### 2.2 Define each metric once

| Field or derived value | Meaning | Denominator |
|---|---|---|
| `soft_hdbscan_hard_facet_id` | Final hard facet used by affinity export (verify exact upstream stage) | All poems or non-outliers, explicitly stated |
| `two_tier_hdbscan_cluster` | Two-Tier cluster identifier; inspect stage mapping | Relevant stage population |
| `two_tier_primary_facet_id` | Primary Two-Tier assigned facet | All canonical poems |
| `two_tier_theme_abstained` | Thematic admission rejection | All poems |
| `argmax(S)` | Highest centroid affinity; exists even for outliers | All poems; exclude noise for agreement |
| `S[:, f] >= .65` | Exploratory affinity support | All poems |
| Non-top support | Supported facet is not affinity argmax | Supported poems, not necessarily different hard/primary facet |
| `detm_profile_present` | Complete D-ETM posterior available | All canonical poems |

The corrected score is **HDBSCAN-derived final-facet centroid cosine affinity**. Keep legacy field names for backward compatibility but update human-facing titles, formulas and legends. Do not call cosine values posterior probabilities or calibrated confidence. “Soft abstention” is a heuristic low-affinity flag, not a human judgment of motif absence.

### 2.3 Rebuild the report from data, not text substitutions

Generate tables from `facet_summary.csv` and `aggregation_audit.csv` (starter outputs). Compute `100 * primary_count / N` for all-corpus percentages. If non-outlier percentages are also wanted, add a separately named column. Do not replace counts using regular expressions in existing prose.

```python
facets = pd.read_csv('runs/preflight_001/diagnostics/facet_summary.csv')
assert facets.facet.is_unique and len(facets) == 59
print(facets.loc[facets.facet.isin(['F38','F56']),
      ['facet','hard_count','primary_count','primary_pct_all','wm_support']])
# F38: 233 hard; 93 primary; 338 supported.
# F56: 50 hard; 82 primary; 31 supported.
```

Generate machine-readable JSON first, then render both Markdown and HTML from it. Preserve separately authored interpretations and representative poems with their source provenance, rather than deriving their labels from statistics. Correct the corrupted F38/F56 strings, all stale percentages, and any contradictory labels or rationale. Store `facet_catalog` with `facet_id`, original label, reviewed label, review status, label version and evidence references. Titles are interpretations, not cluster ground truth.

### 2.4 Repair hierarchy using authoritative upstream mappings

Retrieve the actual final facet-to-submacro-to-macro mapping used by the pipeline. Do **not** infer a parent from the English label, assume `M1` equals `M00`, or force the observed modal parent to be the structural parent. Primary poem assignment and taxonomy membership can be different concepts. Use `observed_primary_facet_macro_crosstab.csv` only to diagnose discrepancies.

Proposed canonical tables (adapt upstream names with an explicit adapter):

```text
facet_hierarchy.csv: facet_id, submacro_id, macro_id, taxonomy_version
submacro_catalog.csv: submacro_id, macro_id, label
macro_catalog.csv: macro_id, label
facet_catalog.csv: facet_id, original_label, reviewed_label, label_version
```

```python
h = pd.read_csv('facet_hierarchy.csv', dtype=str)
s = pd.read_csv('submacro_catalog.csv', dtype=str)
m = pd.read_csv('macro_catalog.csv', dtype=str)
assert h.facet_id.is_unique and set(h.facet_id) == {f'F{i:02d}' for i in range(59)}
assert s.submacro_id.is_unique and m.macro_id.is_unique
assert set(h.submacro_id) <= set(s.submacro_id)
assert set(h.macro_id) <= set(m.macro_id)
joined = h.merge(s[['submacro_id','macro_id']], on='submacro_id',
                 validate='many_to_one', suffixes=('_facet','_submacro'))
assert joined.macro_id_facet.eq(joined.macro_id_submacro).all()
```

If the real taxonomy is a DAG/multiple-parent hierarchy, change the contract and preserve every edge; do not flatten it silently. Verify the reported 13 macros, 35 submacros and 59 facets against the actual hierarchy. The supplied exports alone cannot certify the parent mappings.

### 2.5 Reconcile pre-export metrics, residual outliers and D-ETM manifest

Build a metric-provenance register:

| Metric | Reported A | Reported B | Required evidence |
|---|---:|---:|---|
| Alignment | 86.5% | 60.82% | Exact unit (segment/poem), score matrix, population, facet mapping, code and aggregation |
| Median own affinity | 0.6723 | 0.5474 | Same provenance as above |
| Residual outliers | 1,742 | 1,785 | Stage definitions, source IDs, reassignment versions |
| D-ETM poems | 8,064 | 9,543 | Live theta/chunk IDs vs manifest, run hashes, eligibility filters |

For outliers, compare sets, not just the difference of 43 in counts:

```python
# Adapt the real upstream schema; these are example field names.
old_ids = set(old_stage.loc[old_stage.final_noise, 'poem_id'])
new_ids = set(df.loc[df.soft_hdbscan_residual_outlier, 'poem_id'])
print('old only', len(old_ids-new_ids), 'new only', len(new_ids-old_ids))
```

For D-ETM, derive live counts from the actual theta/chunk export, validate unique `chunk_id`, one-to-many joins, word-count weighting, all 30 probability values and coverage by author/period. Distinguish poems excluded by model eligibility from missing output or join failures. Retain missing as missing; never fill with zeros. Generate updated manifest from actual run artifacts. If the historical manifest cannot be reconstructed, mark it superseded/unverified and cite only the verified poem-level snapshot. Do not invent the reason for the 86.5% result or overwrite it without provenance. A clearly quarantined nonessential historical metric need not block motif research.

### 2.6 Dashboard reconciliation

The script parses `two-tier-soft-membership-review-json` from the supplied HTML. Match every ID and score vector by poem ID; verify hard assignments and expected rounding (maximum absolute difference about 0.00005 for all three methods in the current files). Confirm summary counts from full precision; avoid deriving flags from rounded scores at boundary cases. Check metadata, thresholds, reviewed facet labels, D-ETM coverage and every dashboard panel's source version. The script does not audit the entire dashboard or render its UI; inspect the relevant tabs manually after regenerating.

**Deliverables:** `manifest.json`, `aggregation_audit.csv`, `flag_audit.csv`, `facet_summary.csv`, `observed_primary_facet_macro_crosstab.csv`, D-ETM coverage tables, corrected catalogs/report/dashboard, `metric_provenance.csv`, `unresolved_issues.md`.

**Gate WP1:** All values used in the proposed research reconcile exactly (or within documented rounding tolerance); stage-specific disagreements are named, not concealed; unresolved upstream historical metrics are explicitly quarantined. No unsupported parent mapping remains in the analytic dataset. No retraining required.

## 3. WP2 — Semantic-specificity and redundancy feasibility experiment

### 3.1 Establish the raw baseline

The prior evaluation found mean off-diagonal Pearson correlation 0.6966 across 1,711 pairs. Only 236 poems have at least ten weighted-mean affinities ≥ 0.65, yet they generate 29,794 of 35,930 unordered poem–facet-pair occurrences (82.92%). Verify with:

```python
B = S >= .65
k = B.sum(axis=1)
contribution = k * (k-1) // 2
print(contribution[k>=10].sum()/contribution.sum())
C = np.corrcoef(S, rowvar=False)
print(C[np.triu_indices(59, 1)].mean())
```

Export degree histogram, raw correlation matrix, top 20 high-degree poem IDs, their titles, authors, lengths if available, and period. Inspect a small sample of high-degree and low-degree poems; investigate whether broad scores track author, length, lexical repetition, or general similarity. Do not automatically remove high-degree poems: real literary multiplicity is possible. A high correlation of scores does not prove the embedding space itself is anisotropic; upstream vectors are required for that diagnosis.

### 3.2 Compare five representations on exactly the same rows

| ID | Score | Purpose / limitation |
|---|---|---|
| A | Raw cosine `S` | Frozen baseline; generic affinity can dominate |
| B | `S_if - mean(S_i,-f)` | Within-poem specificity; can suppress true broad themes |
| C | `(S_if - mean_i)/sd_i` | Within-poem z-score; creates relative competition and undefined zero-variance cases |
| D | Empirical percentile within each facet | Comparable rarity; monotonic transform, not a cure for common affinity |
| E | Residual of `S_if ~ 1 + mean(S_i,-f)` | Linear adjustment; in-sample diagnostic, not calibrated truth |

```python
from scipy.stats import rankdata
n, p = S.shape
other = (S.sum(axis=1, keepdims=True)-S)/(p-1)
R = S-other
mu = S.mean(axis=1, keepdims=True)
sd = S.std(axis=1, keepdims=True)
Z = np.divide(S-mu, sd, out=np.zeros_like(S), where=sd>1e-12)
P = rankdata(S, axis=0, method='average')/n
E = np.empty_like(S)
for f in range(p):
    X = np.column_stack([np.ones(n), other[:,f]])
    E[:,f] = S[:,f] - X @ np.linalg.lstsq(X,S[:,f],rcond=None)[0]
```

Flag near-constant rows (zero z-score is a computational placeholder). For future predictive validation, estimate percentile reference distributions and regression coefficients on training/development authors only, then apply frozen transformations to held-out authors. Here all-corpus fitting is descriptive, not test-set evidence. Preserve negative adjusted scores; do not clip back to [0,1] or impose 0.65 on them.

### 3.3 Compare pairs at matched marginal coverage

Use the original per-facet support count as the number of top-ranked candidates for each alternative representation. This isolates changes in *which poems* are selected from differences in candidate prevalence. Resolve ties deterministically by poem ID and report any ties at the cutoff. Also compare continuous correlations and retrieval performance; matching counts is not precision calibration.

```python
def matched_hits(scores, raw, ids):
    hits = np.zeros_like(raw, dtype=bool)
    for f in range(raw.shape[1]):
        count = int((raw[:,f] >= .65).sum())
        order = np.lexsort((ids, -scores[:,f]))
        hits[order[:count],f] = True
    return hits

def pair_stats(hits, i, j):
    a,b = hits[:,i],hits[:,j]
    both = a & b
    na,nb,nab = int(a.sum()),int(b.sum()),int(both.sum())
    return {'n_a':na,'n_b':nb,'joint':nab,
            'conditional_b_given_a':nab/na if na else np.nan,
            'lift':nab*len(a)/(na*nb) if na*nb else np.nan}

print(pair_stats(matched_hits(R,S,df.poem_id.to_numpy(str)),53,42))
```

Primary exploratory pairs: F53×F35, F53×F42, F46×F42, F46×F45; F56×F07, F56×F17 and F38×F10. Redundancy candidates: F35×F42, F35×F45, F46×F53. Contrasting pairs: F56×F03 and F04×F16 (not assumed genuine negatives; inspect text). A priori small set avoids searching every pair for a favorable result. High lift with sparse marginal counts can be unstable.

**New illustrative actual results from the companion script, tested on the fixed export:**

| Pair | Raw joint | Background subtraction | Within-poem z | Facet percentile | Residual |
|---|---:|---:|---:|---:|---:|
| F53 × F42 | 216 | 48 | 6 | 216 | 25 |
| F46 × F45 | 212 | 37 | 6 | 212 | 13 |

All columns use the same marginal candidate counts for each pair; F53 and F42 have 313 and 387 candidates respectively. This is a strong sensitivity result, **not proof** that the adjusted methods are more accurate. Percentile preserves ranks, so matching the original coverage should give the same candidates except ties. The purpose of the next step is to see which candidates contain independent motif evidence.

### 3.4 Pair-specific general-affinity control

For pairwise continuous correlation, regress both scores against the mean of the other 57 scores, excluding BOTH target facets to reduce mechanical coupling. This is different from the per-facet ranking residual in step 3.2.

```python
i,j = 53,42
g = (S.sum(axis=1)-S[:,i]-S[:,j])/57
X = np.column_stack([np.ones(len(g)),g])
Y = S[:,[i,j]]
res = Y-X@np.linalg.lstsq(X,Y,rcond=None)[0]
print(np.corrcoef(Y,rowvar=False)[0,1], np.corrcoef(res,rowvar=False)[0,1])
# F53×F42: approximately .936 and .330.
```

Residual correlation is an association conditional on one proxy, not causal proof or a complete geometry correction. Assess nonlinearity with scatterplots and compare high/low degree subsets; never select the adjustment that happens to produce the desired historical conclusion.

### 3.5 Inspect actual centroid geometry (if available)

Require vectors for the **same 59 final facets**, original embedding dimension, explicit facet-ID order, model/revision, normalization and construction rules. A centroid-to-centroid matrix is distinct from correlation of poem scores. With `centroid_ids` aligned explicitly to F00–F58:

```python
C = np.asarray(centroids_in_facet_order, dtype=float)  # upstream artifact
assert C.shape[0] == 59 and np.isfinite(C).all()
norm = np.linalg.norm(C,axis=1,keepdims=True)
assert (norm>0).all()
U = C/norm
G = U@U.T
```

Flag pairs above a provisional 0.90 similarity for review; inspect keywords and examples, not automatic merging. Compare geometry to score correlation and lexical evidence. A common direction may reflect corpus-wide embedding structure or related labels; do not assert a cause solely from the matrix. No centroids? Record missing prerequisite and proceed with score-based diagnostics, but do not claim a geometric diagnosis.

### 3.6 Historical and author controls at exploratory level

For each selected pair and representation, output N, both margins, joint count, conditional rate, lift, unique authors, largest author/share, HHI, poem-weighted joint rate, equal-author joint rate, and rate excluding Felicia Hemans. Report counts and denominators for each period, plus author-weighted conditional rate among authors with at least one A-positive poem. Do not call the latter the same estimand as population-level conditional prevalence. The starter writes `specificity_period_comparison.csv`. Repeat leave-one-author-out for any author with >25% of pair occurrences (an audit flag, not exclusion rule). Inspect sensitivity at .45, .50, .55, .60, .65, .70, .75 for raw affinities, and 0.01/0.02/0.03/0.05 for ambiguity margins. Do not adopt new thresholds yet.

### 3.7 Candidate review design

For each focal family, compare top 20 raw vs background and residual rankings. Sample from their intersection, raw-only, adjusted-only, and low-score controls; blind reviewer to score representation. Use the same independently defined motif rubric from WP3. A small diagnostic sample (e.g. 8–12 poems per nonempty group) is enough to identify gross problems, not to declare a winner. Record whether a candidate includes the concrete motif, which theme is present, whether a link is textual, and evidence spans. Consider author diversity and avoid inspecting the same poem repeatedly. Keep separate code for any pair-specific diagnostic to avoid confusing ranking and pair residuals.

**Deliverables:** `degree_distribution.csv`, `poem_affinity_diagnostics.csv`, `raw_correlation.csv`, `specificity_pair_comparison.csv`, `specificity_period_comparison.csv`, `candidate_rankings.csv`, `selected_scores.csv`, `threshold_sensitivity.csv`, centroid audit if possible, brief review notes.

**Gate WP2:** Characterize the common-affinity effect, demonstrate at least two alternative representations, identify redundant candidate facets, and record whether candidate evidence appears promising. Neither persistence nor disappearance of the floral–religious bridge is a pass/fail criterion. Raw and adjusted results remain parallel exploratory representations until independently calibrated during research.

## 4. WP3 — Independent motif retrieval feasibility study

### 4.1 Export the canonical corpus text

The poem-level score CSV does not contain full poem bodies. Obtain them from the canonical catalog used to train the models, not from newly downloaded copies or representative excerpts in the dashboard. Use an adapter if current field names differ.

```text
canonical_poems.parquet (one row per poem)
  poem_id: string, unique, same 12,123 IDs
  poem_text: string, original cleaned body with line/stanza breaks
  poem_title: string
  author: string
  book_title: string
  gutenberg_id: string, if available
  year: integer, same operational year as score CSV
  text_sha256: string, hash of exact UTF-8 text
  date_source: string, if available
```

Verify exact ID sets, one-to-one joins, text nonemptiness, metadata agreement and no accidental inclusion of headers, tables of contents or editorial notes. Do not substitute an alternate poem version merely because it has the same title. Preserve text as Unicode without changing offsets; if an alternate normalized text is needed, retain its coordinate mapping. Store poem titles separately and search the body first. A title-only hit can be evaluated separately during research.

```python
import hashlib
poems = pd.read_parquet('inputs/canonical_poems.parquet')
assert poems.poem_id.is_unique and set(poems.poem_id)==set(df.poem_id)
assert poems.poem_text.notna().all() and poems.poem_text.str.strip().ne('').all()
poems['text_sha256'] = poems.poem_text.map(
    lambda text: hashlib.sha256(text.encode('utf-8')).hexdigest())
```

A canonical full-text export is a blocking prerequisite. Do not infer missing texts from nearest poems or fill missing IDs with empty strings.

### 4.2 Define motifs independently of facet labels

The two case studies are hypotheses about different motif behaviors, not established regimes. Divide the second into two separate retrieval families so a larger vocabulary does not automatically inflate its extent relative to bells.

| Family | Core concept | Initial lexical candidates | Ambiguities to flag |
|---|---|---|---|
| Bells | Bell or bell-like ringing sound or image | bell(s), belfry, carillon, knell, chime | toll (payment), peal (other sounds), curfew (rule), bell-shaped flowers, surnames |
| Flowers/gardens | Botanical flowers and gardens as images or objects | flower, petal, lily, violet, blossom, garden, daisy, daffodil | rose (past tense of rise), bloom (abstract), bud (name), wither (nonbotanical) |
| Seasonal | Seasonal transition, especially spring | springtime, April, vernal, autumn, winter, summer | spring (leap, water source), May (modal), season (noncalendar senses) |

The `direct` tier is a relatively direct retrieval vocabulary, not a list of unambiguous positives. The `ambiguous` tier is an expansion list for candidate screening. Log false-positive senses separately. Expand vocabulary after exploratory review only, version every addition, and reserve a later held-out set for estimating performance. Do not add religious or grief vocabulary to botanical queries: doing so would bake the hypothesized association into retrieval.

### 4.3 Retrieve candidates and preserve exact spans

Run the companion script with `--poems`:

```bash
python scripts/pre_research_audit.py \
  --csv 'inputs/hdbscan_soft_membership_results(1).csv' \
  --poems inputs/canonical_poems.parquet \
  --out runs/preflight_001/with_text
```

The script records exact character offsets (Python Unicode code-point indices, zero-based start and exclusive end), matched term, candidate tier, context and family. Example:

```python
import re
text = 'The bells rang at dawn; the rose had faded.'  # invented demonstration
pat = re.compile(r'(?<!\w)(?:bells?|chimes?|knells?)(?!\w)', re.I)
for hit in pat.finditer(text):
    print(hit.start(), hit.end(), hit.group(), text[hit.start():hit.end()])
# 4 9 bells bells
```

Test boundary handling on plurals, apostrophes, hyphens, upper case, archaic spellings and non-motif senses. Keep first-pass regex simple; do not force stemming or modernize historical text before detection. Use one poem-family row for prevalence and one row per span for occurrence-level analysis, so multiple references do not inflate poem counts.

Suggested regression examples (invented, not corpus evidence):

| Text | Expected candidate behavior | Human/contextual interpretation |
|---|---|---|
| “The funeral bell tolled.” | Bells candidate, two spans | Bell motif; possible mourning |
| “He paid the toll.” | Ambiguous bells candidate | Not a bell motif |
| “A lily opened in the garden.” | Flowers candidate, two spans | Botanical imagery |
| “She rose and left.” | Ambiguous flowers candidate | Not a flower |
| “They drink from a spring.” | Ambiguous seasonal candidate | Water source, not springtime |
| “May I go?” | Ambiguous seasonal candidate | Modal verb, not month |

Test retrieval at the span level and verify every stored span against the exact source text. Repeated hits in a segment count once for segment coverage. Keep explicit references separate from inferred references; a semantic candidate without an evidence span remains unverified.

### 4.4 Compare retrieval methods using set intersections

Use union-of-facets within a family, without summing overlapping poem counts:

- Bells: F56.
- Flowers: F04, F46, F53.
- Seasonal: F05, F38.
- F38 is a composite Spring and Sorrow facet. Never equate it with independently verified spring presence.
- The wider floral/seasonal union can be reported secondarily, not as the sole comparison with bells.

```python
# df and S aligned as in WP1; lexical_hits comes from the retrieval script.
lexical_hits = pd.read_csv('runs/preflight_001/with_text/lexical_hits.csv')
L = df.poem_id.isin(lexical_hits.loc[lexical_hits.family=='bells','poem_id']).to_numpy()
W = S[:,56] >= .65
print({'both':int((L&W).sum()),'lexical_only':int((L&~W).sum()),
       'affinity_only':int((~L&W).sum()),'neither':int((~L&~W).sum())})
```

Repeat for hard-cluster membership, Two-Tier primary assignment, maximum affinity, background-adjusted candidate selection, and the common D-ETM subset. Report Jaccard overlap, count of candidates, overlap per method, author counts, and lexical match fraction among method candidates. Do **not** call overlap precision or recall: the lexical list is not ground truth. An affinity-only result may be a legitimate implicit reference or a false positive. A lexical-only result may be a polysemous non-motif sense. The script produces separate `primary`, `hard`, `wm`, `max`, `adjusted` and `lexical` booleans for each poem-family. D-ETM is a broad theme lens, not an equivalent concrete-motif detector; for the common subset, compare its topic posterior distributions descriptively rather than using a universal cutoff.

### 4.5 Assess historical coverage and author diversity

For each family, period and decade report: total corpus poems; number of candidate poems; direct-tier candidates; candidate prevalence; unique authors; leading author and share; HHI; D-ETM availability among candidates and non-candidates. Retain raw counts, poem-weighted prevalence, equal-author prevalence, and leading-author-excluded sensitivity. The starter script supplies the basic period overlap table; extend grouping to `decade` and join `detm_profile_present` by ID for coverage. Avoid interpreting a missing decade as motif absence until sample size, texts and dates are checked.

Suggested feasibility flags (not optimized scientific cutoffs): at least 100 lexical candidates overall, at least 10 distinct authors, at least three historical periods with 15 or more candidates and three or more authors, and no unsupported assumption that the leading author represents the period. For a five-period trend, aim for this coverage in all five periods or predeclare coarser periods; if the criteria fail, do not claim full-span change. These thresholds guide planning only and can be revised transparently after initial review. They are not a power analysis or grounds for dropping negative results. A small or highly concentrated family may still support a narrower close-reading or author-comparative study.

### 4.6 Conduct a limited independent feasibility review

The supplied script produces a mutually exclusive stratified sample (up to 12 per nonempty group per family) and a blinded file containing poem text, family and blank annotation columns. It records inclusion probabilities in the separate key. Strata: lexical and weighted mean; lexical and max-only; lexical with neither affinity; weighted-mean without lexical; max-only without lexical; hard/primary-only; missed by all baseline methods. Adjusted affinity is included as a separate flag; if it is a proposed method, add an adjusted-only sample and exclude it from a literal “missed by all methods” group. The current `missed_all` label refers to the baseline methods, not all conceivable methods. Add a representative subset across periods and lengths if the first draw misses important strata. Sampling a subset now is a feasibility check; the full annotation study belongs in the research phase.

Optional additional adjusted-score sample:

```python
ov = pd.read_csv('runs/preflight_001/with_text/lexical_overlap_by_poem.csv')
for family, group in ov.groupby('family'):
    pool = group[group.adjusted & ~group.wm & ~group['max'] &
                 ~group.lexical & ~group.primary & ~group.hard]
    sample = pool.sample(n=min(12,len(pool)),random_state=42)
    # Preserve pool size, selection probability, and separate blind poem texts.
```

Review **without model labels, affinity scores or historical trend expectations** where practical. Do not treat the preselected case-study hypothesis as truth. Human review is recommended for this bounded feasibility sample; a second reader for a small overlap is desirable. If only one reader is available, report single-reader judgments as provisional. If avoiding human annotation entirely is a requirement, label automatic outcomes as candidate retrieval rather than verified motif presence and narrow the claims accordingly.

Proposed annotation fields:

| Field | Allowed values / definition |
|---|---|
| `motif_present` | yes / no / uncertain |
| `expression` | explicit / figurative / implicit / uncertain |
| `extent` | single passage / recurrent / pervasive / uncertain |
| `theme_present` | one or more themes defined separately, or none / uncertain |
| `motif_theme_link` | direct symbolic function / contextual / incidental / uncertain |
| `function` | free provisional category, e.g. mourning, worship, time, love |
| `evidence` | exact quotation or character offsets |
| `false_positive_sense` | e.g. rose as verb, toll as fee |
| `notes` | alternative readings, date/source doubts |

A poem with two motifs is not necessarily a poem with two themes. A poem with flowers and religious vocabulary does not necessarily make flowers a symbol of faith. For this short review, focus on presence and the plausibility of thematic functions; postpone stable codebook development and agreement assessment to the main project.

A balanced set of retrieved strata is not representative of the whole corpus. For any pilot population estimates, weight by inverse inclusion probability (using mutually exclusive strata) and report uncertainty. Random negatives are needed to estimate misses; a 12-poem missed-all sample may have little power for rare motifs. Do not promise corpus-level recall from this small sample.

### 4.7 Determine whether contextual retrieval is practical

Inspect ambiguous matches in their neighboring lines or stanza. Try a small number of explicit cue rules or a contextual semantic retrieval prototype, if convenient, but do not optimize against the same examples used for assessment. Preserve both accepted and rejected candidates. For later independent validation, prefer a separately defined contextual model or textual rules rather than reusing the same centroids as both predictor and judge. A future semantic-only retrieval stream should search passages beyond lexical hits, not merely filter the lexical results. Require a span and a rationale for every accepted implicit candidate. Semantic-only coverage and final thresholds are deferred to the research phase.

**Deliverables:** canonical text manifest; versioned lexicon and tests; `lexical_hits.csv`; `lexical_overlap_by_poem.csv`; `lexical_period_summary.csv`; decade and author tables; `feasibility_sample_key.csv`; `feasibility_sample_blind.csv`; small review notes; scope decision for bells, flowers, and seasonal imagery separately.

**Gate WP3:** Both principal case studies have a usable, independently retrievable candidate population, sufficient diversity for the intended analysis (or an explicitly narrowed scope), and documented false-positive/missed-candidate examples. No requirement that the affinity models agree with lexical retrieval or that bells and flora behave as originally predicted.

## 5. WP4 — Segment-level evidence, locality and dating

### 5.1 Inventory existing upstream artifacts

Find existing files before producing replacements. Record path, version, row count, key, source model, and whether the artifact is directly available, reproducible, or missing.

| Artifact | Minimum required information | Why needed |
|---|---|---|
| Canonical texts | stable poem ID, exact text | Independent retrieval and validation |
| Analysis segmentation | non-overlapping stanzas or blocks with offsets | Comparable motif extent |
| Original model segments | original chunk/stanza ID, exact input, index, length, offsets when known | Reconstruct pooling and find local maxima |
| Segment affinities | all 59 final-facet cosine scores per original model segment | Local co-affinity and reconstruction |
| Centroids | vectors and facet IDs, embedding model/version, construction | Geometry and reproducibility |
| D-ETM theta/chunk export | posterior vectors, poem/chunk mapping, lengths | Complementary thematic analysis |
| D-ETM time-specific topic terms | per topic/time keywords, scores or beta | Check meaning drift |
| Date provenance | date type, evidence, uncertainty, edition/source | Historical reliability |

A model segment may be overlapping, truncated, concatenated, or defined differently from a stanza. Keep original model segmentation intact for reconstruction; use separate non-overlapping analysis segmentation for measuring locality. Do not change the original pooling method for convenience.

### 5.2 Proposed data contracts

```text
analysis_segments.parquet
  poem_id, segment_id, segment_index, segment_text,
  start_char, end_char, word_count, segmentation_version

model_segments.parquet
  poem_id, model_segment_id, model_segment_index,
  model_input_text, model_word_count, pooling_weight,
  source_start_char, source_end_char, segmentation_version,
  embedding_model_id, embedding_model_revision

model_segment_affinities.parquet (wide)
  poem_id, model_segment_id, F00, F01, ... F58

facet_centroids.npz (or Parquet)
  facet_ids, centroids; separate manifest with model and construction metadata
```

If raw offsets were not preserved for model chunks, record that fact and retain available model text. Do not claim exact source localization without a verifiable mapping. The `--segments` option in the starter expects `analysis_segments` with exact offsets and non-overlapping segments, not necessarily the original model chunks.

### 5.3 Build analysis segmentation without rerunning topic models

Use existing stanza boundaries if available. Otherwise implement an explicit blank-line stanza splitter and record that some poems lack blank lines. For those, use a documented fallback such as non-overlapping four-line blocks, retaining lineation and exact offsets. Compare stanza-based and fixed-line segmentation in a later sensitivity study. Do not treat model chunk counts as literary stanza counts.

```python
import re

def stanza_segments(poem_id, text):
    # Illustrative blank-line splitter; preserve original text and offsets.
    spans=[]; start=0
    for sep in re.finditer(r'\r?\n[ \t]*\r?\n(?:[ \t]*\r?\n)*',text):
        spans.append((start,sep.start())); start=sep.end()
    spans.append((start,len(text)))
    out=[]
    for start,end in spans:
        body=text[start:end]
        if not body.strip(): continue
        index=len(out)
        out.append({'poem_id':poem_id,'segment_id':f'{poem_id}:s{index}',
                    'segment_index':index,'segment_text':body,
                    'start_char':start,'end_char':end,'word_count':len(body.split()),
                    'segmentation_version':'blankline-v1'})
    return out
```

The example does not implement the fallback; decide and document it after inspecting actual stanza structure. Preserve excluded whitespace, verify offsets exactly, and confirm every non-whitespace body character is represented. Check positive word counts, unique keys, monotonic indices, full poem coverage and no overlap for analysis segments. The model segmentation may overlap by design; do not apply the same constraint to it.

### 5.4 Reconstruct existing segment pooling on a small sample

Retrieve segment-level scores if already computed. If not, generate them from the existing normalized embeddings and centroids with the original model/version and the exact upstream weighting and clipping order; do not retrain. If only text and centroids are available, re-embedding must use the same tokenizer, model revision, input cleaning, truncation and normalization, and be logged as a reconstruction. Do not assume simple word counts equal upstream weights without checking.

```python
import numpy as np

def aggregate_segments(A, weights):
    A=np.asarray(A,float); weights=np.asarray(weights,float)
    assert A.ndim==2 and A.shape[1]==59 and len(A)==len(weights)
    assert np.isfinite(A).all() and ((A>=0)&(A<=1)).all()
    assert np.isfinite(weights).all() and (weights>=0).all() and weights.sum()>0
    return {'weighted_mean':np.average(A,axis=0,weights=weights),
            'mean':A.mean(axis=0),'max':A.max(axis=0)}
```

Use at least 30 poems stratified across single/multiple model segments, short/long poems, high/low affinity, noise/non-noise, and key case studies. Include a very long poem and a short lyric. Compare all 59 scores for all methods against the full-precision CSV; start with absolute tolerance `1e-5`, adjust only if source precision justifies it. Explain discrepancies by exact processing steps, not by averaging errors away. If a representative sample reconstructs correctly, full export can be scheduled during research. If raw segment scores are available, exporting all now is useful and not a new model fit. A failure to recover the original input contract blocks claims about original segment-level localization, but does not block independent lexical analysis of original texts.

### 5.5 Run a preliminary localization comparison

Use the script with both optional inputs:

```bash
python scripts/pre_research_audit.py \
  --csv 'inputs/hdbscan_soft_membership_results(1).csv' \
  --poems inputs/canonical_poems.parquet \
  --segments inputs/analysis_segments.parquet \
  --out runs/preflight_001/with_segments
```

`lexical_localization.csv` contains, for each poem and family, total analysis segments, number containing a lexical candidate, fraction of segments containing a candidate, total words, words in hit segments, and hit-segment word fraction. The latter measures extent of affected segments, not fraction of words that are motifs. Confirm segmentation coverage manually and compare both direct and expanded tiers if ambiguous terms dominate.

For positive candidate poems, report medians and quartiles of extent by family, length band, period, and author. Separate single-segment poems: their positive segment fraction is always one and does not establish pervasiveness. Compare bells separately against flowers and seasonal imagery, rather than against a larger pooled lexicon. Optionally use a matched subset by poem length and segment count, ensuring adequate common support.

```python
loc = pd.read_csv('runs/preflight_001/with_segments/lexical_localization.csv')
positive = loc[(loc.hit_segments>0)&(loc.segments>1)].copy()
positive['length_band'] = pd.cut(positive.words,[0,50,150,500,np.inf],
                                 labels=['≤50','51–150','151–500','>500'])
print(positive.groupby(['family','length_band'],observed=True).segment_fraction.agg(
    n='size',median='median',q25=lambda x:x.quantile(.25),q75=lambda x:x.quantile(.75)))
```

The localization hypothesis may be false or depend on segmentation, term frequency and poem length. Report uncertainty; do not select a segmentation because it confirms the expected contrast. Maximum affinity alone proves neither a localized motif nor same-segment motif–theme co-occurrence. The future research should record whether the highest motif and theme scores originate from the same, neighboring or distant passages, then validate the actual symbolic relationship.

### 5.6 Check date provenance and historical eligibility

The CSV year is an operational canonical date, not automatically a verified first-publication date. Check upstream documentation to establish its semantics. Create a date-provenance table without replacing year indiscriminately:

```text
poem_dates.csv
  poem_id, operational_year, composition_year_min, composition_year_max,
  first_publication_year_min, first_publication_year_max,
  collection_first_publication_year, edition_year,
  date_type, date_source, confidence, issue_flag
```

Null unknown fields rather than inventing dates. Flag poem titles/text with years later than their assigned date, posthumous editions, multi-author collections, and high-risk case-study examples. For example, the report gives Whittier's *The Pine-Tree* year 1840 while its introductory note mentions an event in 1846; this requires checking an authoritative edition, not a blind substitution of 1846. Sample 10–20 candidate poems per family from different periods plus flagged examples and document whether the historical bin is reliable. Full dating work belongs in research. If only collection dates are recoverable, frame findings as patterns by collection-publication date, not composition or first circulation.

**Deliverables:** artifact inventory; data dictionary; schema adapters; segment reconstruction report; optional segment export; `lexical_localization.csv`; provisional date-provenance register; D-ETM common-subset description.

**Gate WP4:** Full canonical texts and reliable IDs are available; local analysis segmentation is reproducible; original affinity segment evidence is available or recoverable with a documented test, or its use is explicitly downgraded; dating semantics and priority exceptions are documented. Do not require perfect individual poem dating before the proposal, but do not promise unsupported historical precision.

## 6. WP5 — Focused literature review and research-gap decision

### 6.1 Review scope

Limit this to a targeted scoping review rather than an exhaustive literature survey. Search for prior methods and literary frameworks in Digital Humanities, computational literary studies, historical semantics and literary thematology. Use Google Scholar, Crossref, ACL Anthology, DH journals, library databases, and backward/forward citation tracing. Record actual search dates and exact queries. A claim that the project is original requires comparing against prior work, not simply finding a few references.

Suggested search strings:

```text
("poetry" OR "poems") AND ("topic modeling" OR "topic modelling") AND ("motif" OR "theme")
"literary motif" AND ("computational" OR "digital humanities")
"poetry" AND ("symbolic function" OR "imagery") AND ("diachronic" OR "historical")
"motif" AND "theme" AND ("co-occurrence" OR "semantic network") AND literature
("sentence embeddings" OR "cosine similarity") AND ("anisotropy" OR "specificity" OR "common component")
"English poetry" AND ("bells" OR "floral imagery" OR "spring") AND symbolism
```

Screen titles/abstracts first, then read the most relevant methods and results. Include works that explicitly distinguish concrete imagery, topics and literary meaning, even when the corpus is not English. Look for analyses that directly measure changing symbolic functions, not just changing word frequency. Include relevant literary criticism about bells, seasons and flowers if it can inform coding categories. Record inclusion/exclusion rationale and avoid overclaiming novelty based on English-language database coverage.

### 6.2 Initial scholarly anchors (verify and expand)

1. Borja Navarro-Colorado (2018), *On Poetic Topic Modeling: Extracting Themes and Motifs From a Corpus of Spanish Poetry*, Frontiers in Digital Humanities. https://doi.org/10.3389/fdigh.2018.00015 — directly relevant precedent distinguishing poetic themes and motifs in topic-model outputs. Compare the Spanish sonnet corpus, model and manual interpretation with the proposed retrieval-plus-affinity design.
2. William L. Hamilton, Jure Leskovec and Dan Jurafsky (2016), *Diachronic Word Embeddings Reveal Statistical Laws of Semantic Change*, ACL. https://aclanthology.org/P16-1141/ — methodological background for historical semantic comparison; word-level meaning change is not the same as literary symbolic function.
3. Jiaqi Mu and Pramod Viswanath (2018), *All-but-the-Top: Simple and Effective Postprocessing for Word Representations*, ICLR. https://collaborate.princeton.edu/en/publications/all-but-the-top-simple-and-effective-post-processing-for-word-rep/ — background on common directions in word embeddings. This does not validate row-level subtraction for the present model; it motivates testing geometry separately.
4. Franco Moretti, *Distant Reading*; Matthew L. Jockers, *Macroanalysis: Digital Methods and Literary History* — conceptual framework for corpus-level literary investigation and the relationship between large-scale patterns and interpretation. Verify editions and page-specific arguments through library access before citing.

The first three bibliographic anchors were verified against online scholarly records when preparing this implementation plan. These are starting points, not a systematic review or proof of novelty.

### 6.3 Literature extraction matrix

Use a spreadsheet/CSV or Markdown table with fields:

```text
citation, doi_or_url, publication_year, research_question, corpus,
unit_of_analysis, motif_definition, theme_definition, retrieval_method,
validation_method, historical_method, treatment_of_frequency_vs_function,
limitations, relevance_to_our_design, exact_page_or_section, review_status
```

For each study answer: Is a motif independently operationalized? Is the thematic role of the motif verified in text? Are changing associations distinguished from changing frequency? Are corpus composition and author dominance controlled? Does the method address local vs global evidence? Does this study already do what is proposed? Record similarities honestly rather than forcing a gap.

### 6.4 Decision on the contribution

Potential gap to verify: recurring motifs are identifiable computationally, but changes in the symbolic roles of those motifs require independent contextual evidence and historical controls beyond simple dominant-topic or raw co-affinity trends. The contribution may be (a) a new historical case study, (b) a validated combination of existing methods, (c) evidence of the limits of topic-model-based motif retrieval, or a combination. Avoid the claim that no prior work has separated motifs and themes; Navarro-Colorado is direct evidence to the contrary.

**Deliverables:** search log, screened literature matrix, annotated bibliography (aim for approximately 10–20 genuinely relevant works, not a quota), short research-gap statement with evidence and competing studies, terminology definitions. **Gate WP5:** A defensible contribution is identified, even if narrower than initially imagined. Literature review need not prove algorithmic novelty.

## 7. WP6 — Readiness decision and revision of the research proposal

### 7.1 Acceptance matrix

| Gate | Pass / qualified pass condition | If not met |
|---|---|---|
| WP0 reproducibility | Frozen inputs, hashes and versions | Resolve before interpreting outputs |
| WP1 reconciliation | All research-used counts/IDs reconcile; unrelated historical metrics quarantined | Repair exports; no training unless genuine upstream defect affects data |
| WP2 specificity | Common affinity characterized; alternatives and candidate sets compared | Keep raw affinities only as descriptive context, not evidence of multiplicity |
| WP3 independent retrieval | Usable candidate texts, diversity, coverage and review evidence | Narrow case study/period; reconsider lexicon; no automatic corpus expansion |
| WP4 evidence availability | Texts, reproducible segmentation, date provenance; model segment evidence recovered or scope limited | Block only claims depending on missing evidence; resolve essential inputs |
| WP5 literature | Plausible contribution grounded in scholarship | Refine question and methodological contribution |

Use status values `pass`, `qualified_pass`, `blocked`, `not_applicable`. Record owner, evidence path, limitation, decision and date. A qualified pass is valid when the missing element affects only a clearly excluded secondary claim. The essential blockers are missing canonical texts, untrustworthy poem identity, irreconcilable research-used scores, or inability to define a feasible literary investigation. An unfavorable hypothesis result is not a blocker.

### 7.2 Deliver a concise pre-research report

Create `PRE_RESEARCH_SUMMARY.md` containing:

1. Exact data/run versions, corpus and coverage.
2. Reconciled and unresolved metrics; their scope.
3. Raw vs adjusted affinity results with candidate review examples, not simply the best-looking model.
4. Lexical retrieval counts, intersections, coverage and observed ambiguity for bells, flowers and seasons.
5. Preliminary extent results, if segment data are ready.
6. Candidate author dominance and dating limitations.
7. Literature review and research-gap statement.
8. Decisions: keep/narrow/defer each case study and analytical method.
9. Unresolved issues moved into the actual research rather than expanded into pre-research work.

### 7.3 Revise proposal v1.2 only after the feasibility results

Keep the central literary question. Replace claims that affinity proves multiplicity or that the two regimes are established. Specify the actual research design in terms of independently retrieved motif presence, symbolic function, local/global context, and prevalence versus conditional association. Make the following future hypotheses falsifiable:

- H1: Dominant-topic assignment misses independently verified motif references.
- H2: Bells and botanical/seasonal imagery differ in extent after accounting for length and segmentation; direction remains to be tested.
- H3: Some independently verified motif–theme relationships survive controls for semantic nonspecificity.
- H4: Conditional thematic context or symbolic function given a motif changes across time, beyond overall motif/theme frequency and author composition.
- H5: Combining methods improves held-out motif retrieval or interpretation relative to individual methods.

Do not turn every exploratory result into a formal hypothesis. Predefine the two focal case studies and a limited set of contrasts; label all additional searches exploratory. If the evidence does not support a localized-versus-pervasive comparison, retain the motif-function question with a simpler retrieval design. If raw and adjusted affinities both fail independent validation, keep the lexical/contextual literary study and use topic models only as contextual tools. The project remains worthwhile without demonstrating superiority of a particular model.

### 7.4 What to defer explicitly to the research phase

- Comprehensive contextual disambiguation, semantic-only discovery, validated multi-label function codebook and annotation reliability.
- Author-held-out threshold calibration, final precision/recall with suitable probability samples, and robustness testing.
- Full historical date verification of the selected motif populations.
- Statistical inference, including author-clustered uncertainty, multiple testing, length controls, degree-aware null models and conditional motif-function analysis.
- Final motif–theme networks, interpretation and close reading; full-corpus expansion only if feasibility results justify it.

### 7.5 Suggested sequence of work (researcher effort, not a delivery promise)

Start WP0/WP1 and the CSV-only WP2 diagnostics immediately; the companion script can run them on the existing exports. In parallel, locate canonical text and segment artifacts (WP4) and conduct the literature review (WP5). Run WP3 as soon as full texts are available; add localization when segmentation is available. Review the candidate examples and write the readiness memo before revising v1.2. Limit the preliminary phase to these outputs rather than repeated threshold tuning or pipeline redesign.

## 8. Starter implementation: execution and verification notes

The companion script is a standalone, read-only diagnostic utility. It writes output tables rather than modifying models, CSV input, Markdown report or dashboard. It has been executed successfully on the supplied fixed CSV and HTML: it reproduces the stated baseline statistics and the matched-coverage affinity comparisons. It does not automatically repair the upstream taxonomy, regenerate the full dashboard, locate unknown source artifacts, or prove any literary hypothesis. Those tasks require your project's existing implementation and source data. The optional full-text and segment inputs use the proposed schemas; adapt them to your pipeline with explicit column mappings. The optional retrieval and analysis-segment branches were smoke-tested on a small synthetic text fixture linked to a subset of score rows. Full corpus text and segment exports were not supplied for this turn, so real lexical retrieval and segment reconstruction are not yet verified. Inspect sample outputs and use versioned paths before extending the script.

### 8.1 Minimum files to return for the next review

Please provide the revised summary and the following machine-readable evidence, preferably in one ZIP of outputs (large text and affinity data may be separate):

```text
PRE_RESEARCH_SUMMARY.md
manifest.json
metric_provenance.csv
aggregation_audit.csv
flag_audit.csv
facet_summary.csv
facet_hierarchy.csv (or authoritative taxonomy edge table)
corrected topic-modeling results report and dashboard (or relevant JSON)
raw_correlation.csv
poem_affinity_diagnostics.csv
specificity_pair_comparison.csv
specificity_period_comparison.csv
candidate_rankings.csv
threshold_sensitivity.csv
centroid audit / reconstruction report (if available)
lexical_period_summary.csv and decade/author equivalents
lexical_overlap_by_poem.csv
lexical_hits.csv (with evidence spans)
feasibility_sample_key.csv and reviewed sample (if completed)
lexical_localization.csv (if segments ready)
artifact inventory, date provenance and literature matrix
readiness decision memo
```

Do not include huge embeddings unless necessary to diagnose reconstruction. If a gate is blocked, include the reason and scope instead of inventing outputs. The next review should evaluate these results and determine whether to revise the proposal, not trigger another unlimited model-repair cycle.

**Stopping rule:** When the research-used data are trustworthy, semantic specificity is characterized, independent motif retrieval is feasible, and data availability and the scholarly contribution are documented, stop pre-research development. The objective is to start a well-defined literary research project, not to prove the hypotheses in advance.
