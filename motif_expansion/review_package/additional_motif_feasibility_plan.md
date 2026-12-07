# Additional motif feasibility study
## Execution specification for Where Motifs Gather (1798–1929)

**Purpose:** decide whether to retain one or two additional motif families in the research proposal, without reopening the completed pre-research pipeline. This is a development/selection exercise, not a confirmatory literary study. Do not rewrite the proposal until the selection memo is complete. Maintain bells/chimes and flowers/gardens as the established case studies; seasonal imagery remains optional.

### 1. Questions the feasibility study must answer

1. Can each family be retrieved independently of the existing topic models with reproducible, contextually interpretable lexical rules?
2. Does it have enough candidate poems and sufficiently diverse author labels in all four historical periods to justify a diachronic study?
3. Is the family frequently expressed locally, repeatedly or pervasively, and does that distribution differ from the reference families?
4. Do global topic assignments miss context-supported instances, and do maximum affinities or background-adjusted scores offer complementary candidates at an equal selection budget?
5. Can we identify genuinely different literary functions from exact passages, including counterexamples to a simple narrative of historical change?
6. Does adding the motif yield a distinct literary comparison rather than merely enlarge the project?

Do not test H1–H5 confirmatorily here. Do not choose families on the basis of the direction or significance of historical trends. A motif that is not hidden by the models can still be a valuable contrast. Negative feasibility findings are useful.

### 2. Scope and candidate-family specification

| Family ID | Scope and internal distinctions | Primary comparison facets | Related contexts (NOT occurrence labels) |
|---|---|---|---|
| birds | Bird as creature; birdsong; flight/nesting only when context supports avian reference | F06 | F07 song, F18 animals |
| ghosts | Apparition/spectral figure; haunted place; figurative haunting that explicitly invokes spectral imagery | F55 | F10 grief, F11 afterlife, F24 memory, F29 faith, F54 war/memory |
| rivers | Flowing inland watercourse, named river, stream/brook; distinguish metaphorical flow | F48 | F52 mountain/river scenery, F24 time |
| maritime | Sea/coast; vessel/voyage; maritime disaster | F00 | Other historical or thematic contexts to inspect separately |
| celestial | Moon and lunar imagery; stars and stellar imagery; other celestial bodies as secondary flags | F43, F47 | F28 light/heat; generic night is not sufficient |
| bells (reference) | Existing frozen bell/chime definition | F56 | Existing comparison |
| flowers (reference) | Existing frozen floral/garden definition | F04, F46, F53 | Existing comparison |

Keep the lexical families independent of facet labels. The related facets are possible contexts, not additional automatic retrieval rules. The celestial combined family is useful for feasibility only; report lunar and stellar subtypes separately and decide whether to narrow. Distinguish river water from sea imagery, but allow a poem or passage to belong to both. Likewise birds and flowers, bells and ghosts may co-occur; never force mutually exclusive poem assignments. The new config deliberately retains the historical bell/flower vocabularies, including their imperfect tiers, for a fair baseline. Do not silently improve the reference lexicons and compare with old counts.

Literary motivation to investigate (not expected outcomes or pre-assigned labels):

- Birds/birdsong: poetic voice, imaginative freedom, natural sound, ecological observation, mortality, irony; compare human-made bell sounds with natural sound and floral with animal imagery.
- Ghosts/hauntings: supernatural belief, afterlife, remembrance, guilt, interior experience and collective historical violence; compare ritual and spectral remembrance. Ordinary memory alone is not a ghost motif.
- Rivers: temporal flow, mortality, movement, belonging and transformed landscapes; compare literary continuity and change with gardens. A current of opinion is not automatically flowing-water imagery.
- Maritime: sublime, exile, migration, labor, commerce, imperial identity, loss and war; distinguish sea setting from voyage plot and localized maritime metaphor. Avoid conflating a long maritime narrative with a local sea image.
- Moon/stars: transcendence, knowledge, solitude, intimacy, distance, irony and cosmic uncertainty. Distinguish moon from stars; a stage celebrity is not a celestial reference unless the image is actually activated.

Representative poems for a later textual check, not a sampling frame or verified dates: Wordsworth's *To the Cuckoo*, Shelley's *To a Skylark*, Keats's *Ode to a Nightingale*, Hardy's *The Darkling Thrush*, Dickinson's ghost/haunting poems, Dunbar's *The Haunted Oak*, Tennyson's *The Brook*, Longfellow's *To the River Charles*, Coleridge's *Rime of the Ancient Mariner*, Hopkins's *The Starlight Night*. Confirm exact canonical text, title, author and version before quoting. Named examples must not be used as the sole basis for eligibility or as validation data after tuning.

### 3. M0 — Freeze inputs and baseline

Use the existing research workspace, not a newly downloaded corpus. Relevant artifacts were inspected in the supplied `pre_research_preflight_001.zip` and actual affinity CSV. Expected locations in the project workspace:

| Input | Required fields or use |
|---|---|
| `data/corpus/parsed_poems.parquet` | `poem_id`, `poem_text`; exact canonical Unicode text |
| `hdbscan_soft_membership_results(1).csv` (or the hash-identical current export) | `poem_id`, `author`, `year`, `poem_title`, `two_tier_primary_facet_id`, `soft_hdbscan_hard_facet_id`, 59 `soft_weighted_mean__Fxx__...` columns and 59 `soft_max__Fxx__...` columns; D-ETM availability and 30 topic columns |
| `preflight_001/04_segment_provenance/analysis_segments.parquet` | `poem_id`, `segment_id`, `segment_index`, `segment_text`, `start_char`, `end_char`, `word_count` |
| `preflight_001/04_segment_provenance/poem_dates.csv` | operational and sourced date fields, source/edition information |
| `preflight_001/01_baseline/facet_catalog.csv` | reviewed facet labels and IDs |
| `preflight_001/diagnostics/lexical_hits.csv` and `lexical_overlap_by_poem.csv` | frozen reference candidate sets and spans |
| `preflight_001/03_retrieval/lexical_localization.csv` | frozen reference localization results |
| latest proposal `Where_Motifs_Gather_Research_Proposal_Decade_Periods.md` | scope and four-period policy |

Hash all inputs (SHA-256); preserve original archives. Validate 12,123 unique identical poem IDs across the canonical texts, model and date records; 89 author labels (not necessarily 89 distinct persons); 103,830 analysis segments, 1,731 fallback poems in the frozen segment snapshot. Compare operational year/author across sources; do not silently resolve disagreements. Verify all texts are nonempty and all segment offsets against exact text, with non-overlap and non-whitespace coverage. If source paths differ, document the actual paths and hashes. Do not substitute prompt texts for the complete corpus.

Use half-open bins `[1798,1840,1870,1900,1930)`; final year inclusive 1929. Baseline check:

| Period | Poems | Bells | Flowers |
|---|---:|---:|---:|
| 1798–1839 | 1650 | 264 | 829 |
| 1840–1869 | 2806 | 245 | 835 |
| 1870–1899 | 3413 | 253 | 916 |
| 1900–1929 | 4254 | 227 | 1167 |
| All | 12123 | 989 | 3747 |

Verify counts **and poem-ID sets** against the archived lexical results. Retain earlier seasonal results separately (4,440). If the benchmark scanner produces a different candidate set or span count, investigate and report differences; use frozen reference sets until reconciled. Do not alter archived files. All historical grouping at this stage uses operational dates, not verified first publication. Author and period counts are feasibility diagnostics only.

**Outputs:** `input_manifest.json`, `baseline_reconciliation.csv`, `period_population.csv`. Gate: identical corpus IDs and frozen reference populations, or explicitly separated analyses if a known source difference remains. No historical comparison if dates cannot be aligned.

### 4. M1 — Define lexical retrieval rules

Use the supplied `motif_expansion_lexicon.json` as provisional v0.1. It is a seed vocabulary, not an exhaustive or literature-validated lexicon. Review words before running the full scan, using historical spellings and inflections as needed. Use two retrieval tiers: relatively direct (more specific candidate evidence) and ambiguous (requires context). Both require contextual assessment; direct is not a positive literary label.

| Family | Illustrative relatively direct terms | Ambiguous/expansion examples |
|---|---|---|
| Birds | bird, nightingale, skylark, thrush, robin, cuckoo, raven, eagle, sparrow, birdsong | lark, swallow, dove, crow, wing, nest, feather, warble |
| Ghosts | ghost, spectre/specter, phantom, apparition, wraith | haunt, shade, spirit, shadow, spiritual |
| Rivers | river, brook, rivulet, riverbank, waterfall | stream, current, bank, spring, burn, named rivers |
| Maritime | sea, ocean, seashore, ship, shipwreck, sailor, mariner | wave, tide, sail, bark, port, anchor, deck, wreck |
| Celestial | moon, moonlight, moonbeam, star, starlight, constellation, comet | crescent, heaven, firmament, Venus, Orion |

Move polysemous terms to the ambiguous tier if necessary (e.g., "barks" of dogs/trees; "swallows" as a verb; "port" as wine). Do not exclude a figurative use simply because the reference is not literal: "a sea of grief" may actually invoke sea imagery, while "a star of the stage" may be a conventionalized sense. Record borderline and dead-metaphor policy. Generic "water", "night", "song", "memory", "death" and "nature" are not standalone positive lexical rules. Named geographical/person names must be contextually checked. If no literal word exists, contextual review of model-only candidates can find implicit instances; do not call lexically negative cases motif-absent.

Search only `poem_text`, not external title, author, collection headings or model keywords. If titles/headings remain embedded in canonical text, flag their location rather than silently change offsets. Use Unicode-aware case-insensitive matching on original text; word boundaries prevent `bellows` from counting as bell and `superstar` as star. Match compound forms and variants explicitly. Avoid stemming that erases historical or semantic distinctions. Preserve raw offsets and matched strings. Record rule ID, subtype and tier. Deduplicate overlapping variants of a family using longest match then direct-tier preference, retaining cross-family overlaps. The supplied scanner implements a simple greedy overlap policy; for newly added rules, test longer alternatives before shorter ones. Keep an audit of revisions and changed candidate sets. Do not use model scores to tune lexical rules.

Synthetic regression tests (extend the nine included in the starter):

| Input | Expected retrieval behavior |
|---|---|
| A bird sings at dawn | direct bird candidate |
| He swallows his grief | ambiguous bird hit, not confirmed motif |
| The swallow returns | ambiguous hit, contextual avian instance |
| The ghost of a child | direct ghost candidate |
| She haunts the library | ambiguous, may be ordinary frequenting |
| A bank of the river | river direct, bank ambiguous; one poem-family candidate |
| A bank of money | ambiguous bank, likely unrelated |
| The ship struck the reef | maritime direct |
| The dog barks | ambiguous maritime, unrelated |
| The tide of battle | maritime ambiguous, possibly figurative |
| She became a star | direct candidate, context-dependent |
| Moon-lit hills; a moonlit hill | test compound variants (add moon-lit explicitly if needed) |
| He heard the bellows | no bell substring match |
| She rose from her seat | old flower ambiguous candidate, not confirmed flower |

Add at least three real examples per family drawn from a separate development queue, with exact text verification. Keep versioned exclusions and record a fixed seed. Freeze lexicon before selecting the blinded sample. Limit to one refinement cycle; preserve initial and revised outputs. If reviewing development examples, do not recycle them as independent evaluation.

**Outputs:** `lexicon_v1.json`, `lexicon_revision_log.csv`, `lexicon_tests.txt`, `motif_scope_codebook.md`.

### 5. M2 — Independent retrieval across all poems

The companion starter script has been tested on the actual affinity export and synthetic lexical cases. It supports CSV and Parquet (install pyarrow locally for the latter). Run from the project root with the JSON config alongside the script:

```bash
python -m pip install pandas numpy pyarrow
python motif_expansion_screen.py \
  --model 'hdbscan_soft_membership_results(1).csv' \
  --poems data/corpus/parsed_poems.parquet \
  --lexicon motif_expansion_lexicon.json \
  --out motif_expansion/02_screen_v1
```

Omit `--poems` for a model-only check; never use model-only mode as evidence of lexical feasibility. Script refuses overwrite of an output directory. Keep the old results unchanged. Validate reference candidates against archive independently. Script outputs `lexical_hits.csv`, `poem_family_signals.csv`, `family_period_summary.csv`, `manifest.json`. The canonical corpus file is not in the review archive, so full-text mode must be run locally. No LLM or embedding computation is necessary for this stage.

Required `lexical_hits.csv` keys/fields: `poem_id,family,tier,subtype,rule_index,start,end,matched_text`. Add optional context from original text and source text hash to the evidence table. Verify `text[start:end] == matched_text` and offsets are valid. Every (poem,family) pair appears once in the signal table including zero hits (7 x 12,123 = 84,861 rows). Missing text must not become a negative. `lexical` = any direct or ambiguous match; `lexical_direct` = at least one direct hit; `ambiguous_only` = any hit without a direct match. Count each poem once per family; total family candidates can exceed total poems across families. Separate lexical subtype flags (e.g. moon and stars) from eventual contextual subtype labels. Report overlaps and intersections, not an exclusive partition.

For each family, period, decade and author calculate: all eligible poems, any lexical candidates, direct-tier candidates, ambiguous-only candidates, matched occurrence counts, candidate rate, author counts, leading author share, HHI, effective author count, equal-author candidate rate, leave-leading-author-out rate. Show top terms and ambiguity burden. Output per-subtype period counts and term distribution. Compare against benchmark counts above. Treat counts as candidates, not motif prevalence. Example Python (use signal table):

```python
import pandas as pd
s = pd.read_csv('motif_expansion/02_screen_v1/poem_family_signals.csv')
rows = []
for (f, period), g in s.groupby(['family','period']):
    a = g.groupby('author').lexical.agg(['sum','size'])
    total = int(a['sum'].sum())
    shares = a['sum']/total if total else a['sum']*0
    hhi = float((shares**2).sum()) if total else None
    leader = shares.idxmax() if total else None
    rem = g[g.author != leader] if leader else g
    rows.append(dict(family=f, period=period, n=len(g), candidates=total,
        author_balanced_rate=(a['sum']/a['size']).mean(),
        candidate_author_labels=int((a['sum']>0).sum()),
        hhi=hhi, effective_authors=1/hhi if hhi else None,
        leading_author=leader, leading_author_share=shares.max() if total else None,
        without_leader_rate=rem.lexical.mean() if len(rem) else None))
pd.DataFrame(rows).to_csv('motif_expansion/family_author_sensitivity.csv',index=False)
```

Use the same population and denominators for matched comparisons. In addition to concentration among candidates, report candidate rate per author and per period for all corpus authors, including zeros. Treat author labels as operational; collaborative volumes need later resolution. No geographic comparison unless provenance is adequate.

**Outputs:** `lexical_hits.csv`, `poem_family_signals.csv`, `family_period_summary.csv`, `family_decade_summary.csv`, `family_author_summary.csv`, `family_author_sensitivity.csv`, `subtype_period_summary.csv`, `lexical_term_summary.csv`, `family_overlap.csv`.

### 6. M3 — Textual distribution and recurrence

Reuse exact-offset `analysis_segments.parquet` (nonoverlapping stanza blocks with four-line fallback for single-block poems). Do not use overlapping model chunks as independent occurrence units. Locate each span in the full canonical text first, then map it to any intersecting segment by half-open interval: `segment.start_char < hit.end and segment.end_char > hit.start`. Verify text and segment coverage before analysis. For a rare match spanning more than one segment, count one occurrence, flag it, mark intersecting segments separately and show a sensitivity excluding cross-boundary matches. Do not infer recurrent motif occurrence merely because one span crosses a boundary.

For each candidate poem-family, calculate:

- number of analysis segments and word count;
- unique candidate spans, number of hit segments, segment coverage = hit segments / all segments;
- occurrence density = 100 x spans / poem word count;
- recurrence in at least two distinct segments with separate occurrences;
- single-segment poem and four-line fallback flags;
- direct and ambiguous counts, and whether direct-tier only recurrence persists;
- optional distribution of hits across relative poem positions (not a literary significance score).

Example mapping (adapt to actual segmentation schema):

```python
from collections import defaultdict
hits_by_segment = defaultdict(set)
# hit_rows and seg_rows are validated and grouped by poem_id
for hit in hit_rows:
    matched = [seg for seg in seg_rows
               if seg.start_char < hit.end and seg.end_char > hit.start]
    assert matched, (hit.poem_id, hit.start, hit.end)
    span_id = (hit.start, hit.end)
    for seg in matched:
        hits_by_segment[(hit.family, seg.segment_id)].add(span_id)
# Recurrence requires two distinct span IDs in distinct segments, not a single cross-boundary span.
```

For comparable reporting reproduce the prior definitions (raw segment-based recurrence and restricted direct-tier-candidate subset) and also report the stricter distinct-occurrence recurrence if cross-boundary spans occur. Compute all-hit localization; multi-segment only; multi-segment with at least one direct hit (can still contain ambiguous hits); **direct-hit-only** recurrence and coverage in direct-hit-positive multi-segment poems; stanza-only versus fallback separately; by poem length bins or quartiles; author-balanced recurrence and remove leading author; sensitivity excluding exceptionally long narrative poems (e.g., predeclare >5,000 words as a sensitivity, not exclusion from the corpus). Retain long poems with flags, and do not compare their segment coverage directly to short lyrics without controls. Use historical word count definition from the previous analysis; record if changed. Report both mean and median where sensible.

Reference values (archived): bells 249/989 = 25.18%, flowers 1606/3747 = 42.86%, seasons 1843/4440 = 41.51%. Restricted to multi-segment direct-tier candidates: 236/849 = 27.80%, 1420/2765 = 51.36%, 1134/2073 = 54.70%. These are not necessarily direct-only recurrence. Compare on matched definitions, not identical target rates. A localized motif can be central; extent is not symbolic importance.

**Outputs:** `hit_segment_mapping.parquet`, `poem_family_localization.csv`, `localization_summary.csv`, `localization_period_summary.csv`, `localization_sensitivity.csv`. Gate: no unaccounted spans, denominator/zero handling explicit, reference results reconciled or differences documented. The starter does not implement this stage; reuse existing localization functions or implement from the mapping above.

### 7. M4 — Compare existing computational signals

Use frozen 59-facet export. No model retraining. The supplied starter reproduces these family model counts:

| Family | Primary | Hard | Weighted mean >= .65 | Maximum >= .65 |
|---|---:|---:|---:|---:|
| bells | 82 | 50 | 31 | 283 |
| flowers | 530 | 785 | 464 | 1820 |
| birds | 189 | 224 | 91 | 703 |
| ghosts | 137 | 103 | 35 | 385 |
| rivers | 110 | 138 | 147 | 843 |
| maritime | 426 | 494 | 56 | 569 |
| celestial | 272 | 189 | 124 | 899 |

For multiple-facet families use union of hard/primary IDs and maximum across the specified facet-level weighted scores (not averaging facets). `soft_*` columns represent clipped independent centroid cosine affinities, not probabilities. Weighted mean refers to segment-word-weighted pooling; maximum refers to strongest model segment. These model chunks differ from analysis segments used for extent; do not equate them. Preserve prior raw threshold .65, test .55/.60/.65/.70/.75 descriptively. Report full score distributions and rank ties.

For each family and method report N eligible, |L| lexical candidates, |A| selected by model, |L∩A|, lexical-overlap fraction |L∩A|/|L|, model-overlap fraction |L∩A|/|A|, Jaccard |L∩A|/|L∪A|. Denominator zero -> NA, not zero. Report lexical-only, model-only, agreement and missed-by-all. No precision/recall claims without independent reference labels.

Equal selection budgets: compare rankings of weighted, maximum and family background-adjusted scores at K = number selected by weighted score >= .65, and secondary predeclared K=100, 250, 500 when K<=N. The starter implements the first budget; extend for fixed budgets. Also compare at K=primary assignment count if useful; hard assignment has no inherent ranking, so report its actual size. Break ties by stable poem_id and report tied cutoff counts. Do not tune K to yield favorable overlap. Example:

```python
# x: N x 59 weighted-mean affinities; m: N x 59 maxima
# js: family facet columns, other: all non-family columns
w = x[:, js].max(axis=1)
maximum = m[:, js].max(axis=1)
background = x[:, other].mean(axis=1)
adjusted = w - background
order = np.lexsort((poem_ids, -adjusted))
selected = order[:K]
```

This family-level subtraction is NEW, defined explicitly to compare families and exclude own facets from background. It is not the old per-facet matched-background union. Keep separate names; do not compare its counts to earlier adjusted-affinity counts as if identical. Degree = number of 59 weighted affinities >= .65; inspect high-degree poems (>=10) and leading-author effects. Compare within length/segment-count strata to check maximum pooling's opportunity bias. If equal-budget maximum does not improve lexical overlap, report that. Avoid claims of better actual retrieval based on lexical overlap alone.

D-ETM optional secondary analysis: 9,543 complete profiles vs 2,580 missing in the frozen export. Audit coverage per family/period and on common subset. Inspect topic labels/keywords/representative texts before any prospective mapping (e.g. maritime T05; no automatic one-to-one match); do not treat thematic probabilities as occurrence labels. Missing profiles are NA, never zero or absent motifs. Do not train a new D-ETM or semantic retriever for this feasibility exercise.

**Outputs:** `model_overlap_summary.csv`, `matched_budget_comparison.csv`, `threshold_sensitivity.csv`, `affinity_degree_audit.csv`, `detm_coverage_by_family.csv` (if used), `retrieval_disagreement_examples.csv`.

### 8. M5 — Bounded contextual feasibility pilot

**Budget:** 20 poem-family cases per new family (100 total). This is a proposed screening budget, not a powered validation sample. Do not rerun the established 160-case bells/flowers development experiment or expose the original 24-case R1 packet. Keep original pilot separate. Select new cases by a fixed random seed within mutually exclusive strata, before viewing LLM results. In each of four periods, target:

| Stratum per family/period | n | Rationale |
|---|---:|---|
| Direct-tier lexical candidate (any model status) | 2 | Check recognizable motif and variety |
| Ambiguous-only lexical candidate | 1 | Check ambiguity burden |
| No lexical hit, model selected by primary/hard/weighted/max | 1 | Look for complementary/implicit evidence |
| No lexical hit and none of those model signals | 1 | Negative-control candidate, NOT known negative |
| Total per period | 5 | 20 cases per family, 100 total |

Within model-only stratum record which signal selected it; across the family seek examples of maximum-only and high general affinity as available. Sample using stable sorted IDs and seeded SRS without replacement within each cell. Record pool size, n, selection probability n/N and actual stratum. If a pool is empty or smaller than n, exhaust it; report deficit and do not silently duplicate or redistribute. Author concentration in this small probability sample may be large; separately select illustrative contrasting authors if desired, mark them as purposive and exclude them from sample statistics. Optional author cap for a purposive sample is not equivalent to equal-probability sampling. Keep all target/actual counts. If a sampled poem appears for two families, flag dependency and preserve the two separate cases. Record model names/versions, random seed and text hashes. Long poems require staged passage selection plus complete-text review; if impossible mark unassessable, not absent.

Create a blinded packet with randomized `case_id`, family and complete canonical poem text only; hide title/author/year metadata, lexical spans, strata, scores and prior judgments (titles may be embedded or poems recognizable; record familiarity). Keep sealed key separate. Reuse the original annotation codebook and extend only motif-scope rules. Ask LLM for independent motif identification and exact quotation evidence. Use existing local Qwen2.5:14b setup for comparability if available, record version/context/truncation/errors; no need to add a new model. The LLM output is provisional even if text is authentic. Optional second-model comparison is model consistency only. Suggested machine schema:

```json
{
  "motif_presence": "Present|Absent|Uncertain",
  "subtypes": [],
  "expression": "Literal|Figurative|Implicit|Mixed|Not_applicable|Uncertain",
  "extent": "Localized|Recurring|Pervasive|Not_applicable|Uncertain",
  "significance": "Incidental|Supporting|Central|Not_applicable|Uncertain",
  "literary_themes": [],
  "symbolic_functions": [],
  "motif_theme_relationship": "Direct|Contextual|Incidental|None|Uncertain",
  "relationship_rationale": "",
  "evidence": [],
  "ambiguities_or_alternative_readings": [],
  "confidence": "High|Medium|Low"
}
```

Evidence entries should include `quote`, `segment_id` when known, `role` (presence/context/function), `claim_id` or a clear link to the specific supported interpretation. Validate schema and logical consistency; invalid/missing is not Uncertain. For each positive case require at least one motif-relevant canonical passage; each proposed function must link to its own evidence and rationale. A poem may contain multiple functions or none supported. Separate literal reference, metaphor/implicit representation, thematic association and function. Do not require a historical narrative or a predefined symbolic function; collect alternative readings and uncertainty.

Reuse the two-stage evidence recovery protocol from preflight_003: (1) select quotes and segment IDs without inventing offsets; exact match, then unique whitespace-only recovery within declared segment; recover canonical substring and offsets; unresolved matches quarantined, no fuzzy rewriting; (2) interpret using verified evidence IDs and complete poem. Preserve original/recovered text and audit ledger. A traceable quote may still fail to support a motif or function. Limit retries to two; do not overwrite original output. Record failure/long-text exclusion. No inference from surrounding author/period or facet labels.

Suggested prompt (not a final model prompt): "Identify whether the supplied text invokes the specified motif according to the scope. Distinguish direct reference, figurative/implicit reference and unrelated word senses. Read the complete poem. Return uncertain when context is insufficient. Provide exact excerpts for motif presence and each proposed function, noting alternative readings. Do not assume the motif is central or force symbolic meaning. Do not infer author, period or historical change. Return the agreed JSON schema."

Researcher review: for each family, select four of the 20 cases before seeing predictions (one per period; vary strata), complete 20 blinded human assessments if feasible, lock them, then compare with LLM outputs. This is a bounded literary feasibility check, not the original delayed intra-rater R1 exercise, not a representative gold standard. If time permits repeat after a delay, otherwise report single-reader assessment only. If no human review is performed, retain the family-selection decision as provisional and do not assert model accuracy. Do not label LLM responses as human judgments. Review a few contrasting textual examples separately for literary interest; keep purposive examples apart from the pilot counts. Report explicit valid/invalid/unassessable denominators, model positive cases, traceable positives, motif-supported cases after review, functions supported, incidental cases, uncertain cases and contradictions. Do not extrapolate sample positive rates to all poems. Formal held-out validation belongs in the research phase.

**Outputs:** `pilot_allocation.csv`, `pilot_blind.csv`, `pilot_key.csv`, `pilot_raw.jsonl`, `pilot_annotations.jsonl`, `pilot_evidence_ledger.csv`, `pilot_review_blind.csv`, `pilot_reader_lock.json` (if done), `pilot_review_results.csv`, `pilot_summary_by_stratum.csv`, `representative_examples.md`. Missing optional review files explicitly documented, never synthetic replacements.

### 9. M6 — Literary comparison and selection

For each family write a short dossier with scope, sample examples, contrasting readings, provisional historical possibilities, alternative explanations, related scholarship to consult, limitations and expected added contribution. Use genuine text excerpts with poem ID, author, title, collection/version and operational date labeled as proxy. Source publication date for examples where possible; do not carry out corpus-wide historical verification here. For every claim distinguish quote authenticity, contextual motif relevance and interpretive function support. Identify cases where the same motif performs contrasting functions (including literal/incidental) across texts. Do not claim a diachronic shift from two examples. Avoid exclusively British historical narratives for an English-language corpus.

Use the following pragmatic **screening flags**, not statistical cutoffs, target values or requirements for literary importance. Fix before retrieval; do not lower them to admit preferred families. An amber flag triggers a scope discussion rather than a new cycle.

| Dimension | Favorable screening indication | Caution |
|---|---|---|
| Historical candidate coverage | At least 50 any-tier and 20 direct-tier candidates in each of four periods | Sparse family/period or mostly ambiguous terms |
| Author breadth | At least 8 candidate author labels in each period | Concentration in one collection or few authors |
| Author concentration | Leading author <= 50% per period (report HHI and leave-leader-out) | Strong sensitivity; reference bells/flowers already close to this flag in early period |
| Textual grounding | Pilot supplies traceable, contextually credible positive examples in multiple periods and across different authors | Quotes unrelated, unsupported or unassessable; human review missing -> provisional |
| Symbolic diversity | At least two clearly distinct supported functions and counterexamples across texts, not just different words | Mostly literal settings or speculative functions; not necessarily a reason to discard |
| Hidden-motif/comparison value | Contextually credible model omissions or informative contrast in distribution/model behavior | No independent evidence for hiddenness; may still merit literary study |
| Scope | Distinct comparison with existing families, feasible subtype boundaries and workload | Too broad/redundant or requires major new model development |

No automatic weighted score or aggregate ranking; the thresholds are pragmatic project-management choices only and cannot establish statistical power, representativeness or reliable function classification. Distinguish hard blockers (unreconciled sources, untraceable evidence) from feasibility flags. Rank families only after comparing all candidates on same criteria, and explain literary trade-offs. If a family is broad, allow a narrower subtype only if documented, supported by the existing screening and not selected because of favorable trends. New subtype rules must be prospectively validated during research. Keep original bells/flowers and existing seasonal analysis. Recommend at most **two** additions as core cases, and optionally one comparative extension. If none meets literary/feasibility expectations, retain two-family design. Do not require every additional family to be included.

Example decision table (fill with real outcomes, not example numbers):

| Family | Min period candidate n | Min direct n | Min author labels | Max leader share | Recurrence and sensitivity | Reviewed motif evidence / limitations | Distinct functions | Literary comparison | Decision |
|---|---|---|---|---|---|---|---|---|---|
| birds | | | | | | | | bells/flowers | |
| ghosts | | | | | | | | memory/mortality | |
| rivers | | | | | | | | time/place | |
| maritime | | | | | | | | history/identity | |
| celestial | | | | | | | | transcendence/knowledge | |

Possible decisions: CORE (subject to research validation), OPTIONAL, NARROW/DEFER, NOT SELECTED. If human review unavailable, CORE recommendation remains provisional and must explicitly depend on later R1/R2 assessment. For selected motifs, propose research question, rationale, comparative significance, subtype scope and estimated review workload. Do not commit to a larger corpus or rewrite proposal now. Literary historical discussion should emphasize competing possibilities (continuity, reinterpretation, change, diversification), not deterministic progression.

**Outputs:** `family_dossiers.md`, `motif_selection_matrix.csv`, `motif_selection_decision.md`, `proposal_addendum_notes.md` (notes only, not rewritten proposal).

### 10. M7 — Review package and acceptance checklist

Prepare one ZIP (no need to duplicate original full corpus, 40MB HTML or model embeddings). Include enough provenance and representative exact text to audit results. Include actual code/config, hashes and versioned changes. Recommended structure:

```text
motif_expansion_feasibility/
  MOTIF_EXPANSION_SUMMARY.md
  manifest.json
  00_baseline/
    input_manifest.json
    baseline_reconciliation.csv
    period_population.csv
  01_lexicon/
    motif_expansion_lexicon.json
    lexicon_revision_log.csv
    lexicon_tests.txt
    motif_scope_codebook.md
  02_retrieval/
    lexical_hits.csv
    poem_family_signals.csv
    family_period_summary.csv
    family_decade_summary.csv
    family_author_summary.csv
    family_author_sensitivity.csv
    subtype_period_summary.csv
    lexical_term_summary.csv
    family_overlap.csv
  03_localization/
    hit_segment_mapping.parquet
    poem_family_localization.csv
    localization_summary.csv
    localization_period_summary.csv
    localization_sensitivity.csv
  04_model_comparison/
    model_overlap_summary.csv
    matched_budget_comparison.csv
    threshold_sensitivity.csv
    affinity_degree_audit.csv
    detm_coverage_by_family.csv  # optional
    retrieval_disagreement_examples.csv
  05_contextual_pilot/
    pilot_allocation.csv
    pilot_blind.csv
    pilot_key.csv
    pilot_raw.jsonl
    pilot_annotations.jsonl
    pilot_evidence_ledger.csv
    pilot_summary_by_stratum.csv
    pilot_review_results.csv  # if performed
    pilot_reader_lock.json   # if performed
    representative_examples.md
  06_selection/
    family_dossiers.md
    motif_selection_matrix.csv
    motif_selection_decision.md
    proposal_addendum_notes.md
  scripts/
    motif_expansion_screen.py
    ... actual scripts used ...
```

The summary should contain one comparison table covering all seven families: candidate counts by period, direct and ambiguity ratios, author concentration, localization (all / restricted / direct-only), lexical/model overlap, matched-budget comparison, contextual pilot disposition, limitations and selection decision. Include exact denominators. Hash every exported file in final manifest, including code; hashes exclude the manifest itself. Store review key separately until judgments lock, then include in audit archive. Attach text and hashes for reviewed examples; don't assume this substitutes for full-corpus verification. If optional files not generated, state why in summary.

Acceptance criteria:

- M0: frozen corpus and periods reconciled; no source substitution.
- M1: versioned independent lexicon; tested ambiguity/word boundary/overlap rules.
- M2: complete poem-family table, authentic offsets, reference candidate sets reconciled.
- M3: segment mapping and localization denominators checked, including direct-only and length/fallback sensitivities.
- M4: raw and matched-budget results, correct affinity semantics, no lexical-overlap-as-recall claim.
- M5: bounded sample complete or exclusions documented; all admitted text spans traceable; unsupported functions quarantined; human vs LLM judgments separate.
- M6: compare literary rationale, feasibility and added contribution; choose zero to two extra core families or defer.
- M7: reproducible review package with claim-specific limitations.

**Stopping rule:** one lexicon refinement cycle, one full screening run after freeze, one bounded contextual pilot, one selection memo. No further full-corpus historical dating, model optimization, full-corpus LLM annotation, extensive literature survey, semantic retrieval development or formal hypothesis testing for proposal selection. The next proposal revision should incorporate only the chosen scope and concise preliminary findings. Do not restart the pre-research cycle merely because a motif fails or a pilot is inconclusive.

### 11. Implementation status and limitations of supplied starter

The companion JSON and Python script are actual starter artifacts. Model-only mode ran successfully on the frozen affinity CSV (12,123 poems, 89 labels), reproducing the model counts above. Nine synthetic lexical assertions passed. Full-text mode is designed for the canonical `poem_id,poem_text` input; the full canonical Parquet file was not present in the supplied review archives, and pyarrow is not installed in this review runtime. Therefore no new full-corpus lexical populations, segmentation or contextual judgments have been calculated here. The starter implements M1 basic scanning, M2 poem-family retrieval and model/period summaries, and M4 baseline plus one matched-budget comparison; it does NOT implement all downstream steps. Use the existing project functions and this specification for localization, further summaries, pilot, LLM calls, close reading and selection. Proposed lexical seeds, pilot allocation and feasibility flags are design defaults, not previously measured performance. No new literature claims or historical dates have been verified in preparing this experiment.
