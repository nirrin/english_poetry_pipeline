# Proposed improvement plan

Prepared 2026-11-15 for review. No implementation changes are included.

Updated to incorporate the user-supplied Thirteenth Review of v0.5.2. Its source-text findings and recalculated figures are review evidence to reproduce during implementation, not independently reverified findings of this planning update.

## Direction

Use the two-tier reflective discovery pipeline as the proposed primary research workflow. Keep the original BERTopic and hybrid NLI/LLM workflows as explicitly documented alternatives until their future is agreed. Prioritize trustworthy corpus evidence and evaluation before changing models or tuning for better-looking results.

## 1. Preserve evidence and resolve corpus integrity (P0)

Evidence:
- `scripts/02c_parse_and_segment.py` writes automatic spans with `boundary_verified=true` and `is_complete=true`; `README_START_HERE.md` requires actual source review before certification.
- `src/dates.py:resolve_poem_date` caps conflicting dates at the edition year while preserving confidence, and assigns 1900 when no date is available. This can turn missing or conflicting evidence into apparently usable historical dates.
- Corpus counts disagree: README says 9,767, the specification says 8,077, and the current dedup audit reports 8,566 analysis-ready B records. These may reflect different generations, but their lineage is not explicit.

Work:
- Separate machine proposals, rule checks, and human verification; record reviewer, evidence, source hash, and rule version. Audit existing verification claims before migrating them.
- Preserve conflicting date candidates and missing dates; route them to review instead of silently changing them. Distinguish first publication, source edition, composition, confidence, and eligibility.
- Define schemas and validation rules at extraction, canonicalization, sampling, and modeling boundaries, including IDs, foreign keys, complete-work versus sequence-member policy, date evidence, and duplicate identities.
- Generate a corpus reconciliation report from actual inputs, explaining every exclusion and stage count.
- Implement source-region typing before extraction: `poem_body`, `table_of_contents`, `illustration_list`, `editorial_prose`, `preface`, and `dedication`. Unknown or mixed regions require review; semantic similarity cannot override region eligibility.
- Add a `poem_completeness_audit` using source-region continuity, stanza/section continuation, the next genuine work heading, and source-backed ending evidence. A heuristic boundary alone cannot certify completeness. Preserve edition-specific variants and consult independent editions when the source is ambiguous.
- Make every observation reconstructable from immutable source bytes: source/edition ID and hash, preparation version and hash, exact body line/character ranges, extraction rule revision, transformations and offset mappings, and work/unit/occurrence IDs. Verify the reconstruction against the model-input text hash.

Review 13 regression cases:

| Case | Required result |
| --- | --- |
| Arnold, *Dover Beach*, PG 13364 | Include the Sea of Faith passage and final stanza through the source-backed ending; do not stop at “Hearing it by this distant northern sea.” |
| Moore, *The Fish*, PG 62833 | Include the two reported missing sections and the complete source-edition ending. |
| PG 16776, `LIST OF ILLUSTRATIONS ...` | Exclude the illustration/title list. |
| PG 1019, `Selections From Poems By Acton Bell` | Exclude editorial prose about Anne Brontë. |
| PG 136, `The Child Alone I The Unseen Playmate ...` | Exclude the contents listing; extract actual literary units separately where appropriate. |
| PG 261, `Leisure On Carpaccio's Picture ...` | Exclude the poem-title listing. |
| PG 1021, `The Congo The Santa Fe Trail ...` | Exclude the contents listing. |
| PG 66785, `Scenes and Hymns of Life ...` | Exclude dedication, preface, and correspondence from poem observations. |

Freeze source-backed fixtures for these eight cases and include nearby valid poems to check that exclusions do not discard legitimate works. Audit the full corpus for the same failure classes rather than treating these examples as an exhaustive blacklist.

Acceptance: unknown dates cannot enter historical trends as 1900; contradictory evidence remains visible; automatic proposals cannot acquire human verification implicitly; corpus totals reconcile from occurrences to the final eligible sample.

Additional release gate: both truncated poems match their verified edition boundaries, all six non-poem records are excluded or correctly reconstructed, and every modeled observation passes source reconstruction. Invalidate downstream embeddings, centroids, calibration, assignments, and reports affected by corrected inputs; corrected scoring must not reuse a taxonomy trained on contaminated observations.

## 2. Make validation independent and failure reporting honest (P0)

Evidence:
- `src/automatic_validation.py:evaluate_stability` usually assigns a subsample to existing centroids rather than rerunning discovery; its exception path compares against slightly perturbed base centroids.
- `evaluate_lexical_agreement` constructs lexical profiles using the dense scores being evaluated, then evaluates on the same corpus; its exception path returns a correlation above the pass threshold.
- `evaluate_perturbations` re-encodes both versions through a simpler scoring path instead of testing the full production chunk scorer.
- The checked-in validation report claims all pillars meet LOAO >= 0.85 while its own table contains a pillar at 0.844 with FAIL.
- `src/scoring.py` describes resampling existing negative scores as breaking lexical co-occurrence; resampling alone does not create that control.

Work:
- Represent PASS, FAIL, ERROR, and INSUFFICIENT_DATA explicitly; errors and missing evidence must never synthesize successful measurements.
- Refit discovery and hierarchy across seeds and subsamples, then align topics and measure assignment stability as well as centroid similarity.
- Split fit, calibration, and evaluation data by author/work/source as appropriate; fit centering, taxonomy, and thresholds only on the training partition.
- Build lexical comparisons independently; test perturbations and negative controls through the production embedding and scoring path.
- Document what the empirical background estimates; distinguish bootstrap uncertainty from genuine negative controls, and report threshold floors/caps honestly.
- Generate report verdicts, prose, and tables from one structured result so contradictions cannot arise.
- Distinguish mean LOAO criteria from per-pillar criteria: a mean of 0.934 cannot justify saying every pillar exceeds 0.85 when Arthurian Chivalry is 0.844.
- Report author diversity separately for hard discovery members, primary-ranked assignments, and confident active multi-label assignments. Include numerator, denominator, assignment rule, and threshold revision. Reproduce the review's approximate 15.8% primary versus 12.4% confident multi-label maxima before replacing the report.
- Keep coverage definitions explicit: all-pattern versus admitted-literary-theme coverage, and confident versus tentative coverage. Reproduce the reported 590/2,000 (29.5%) confident admitted-theme coverage for the reviewed snapshot; this is a historical regression target, not a desired coverage rate after correction.

Acceptance: deliberately broken validation produces ERROR/FAIL; held-out observations do not influence fitting; independent reruns are recorded; every summary claim agrees with its detailed measurements. Automated consistency is described separately from literary validity. Propose a small expert-reviewed evaluation set as a separate research decision.

## 2a. Test thematic relationships against motif-only explanations (P1)

This is a required milestone, distinct from clustering coherence, source cleanliness, and label generation. A coherent cluster or an LLM interpretation alone does not demonstrate a shared literary theme.

Work:
- Begin with Sea-Faring Reverie. Define and freeze separate propositions before evaluation: M1 water/maritime imagery; T1 environments lead to sustained reflection; T2 environments express longing for something absent; T3 environments express uncertainty, isolation, or vulnerability. Supporting M1 must not automatically support any T proposition.
- Reserve complete, valid held-out poems independently of label synthesis and calibration, grouping repeated works and relevant author/source partitions to avoid leakage. Include motif-positive/theme-negative controls, thematic-positive cases with different imagery, and contradictory cases. Match controls on author/period/length where feasible and report limitations.
- Produce proposition-level judgments with supported, contradicted, or insufficient-evidence status; exact quotations and offsets mapped back to frozen source spans; evidence for the interpretive relationship; reviewer/model identity and revision; and adjudication history. Require independently reviewed judgments for the evaluation reference set. Model-generated proposals remain proposals until checked.
- Compare predicted thematic relationships with the independent judgments and motif-only baseline. Report per-proposition precision/recall, false positives among motif-matched controls, contrastive specificity, sample sizes, uncertainty, and disagreements. Freeze decision criteria on calibration data before inspecting held-out results; insufficient evidence keeps a pillar provisional.
- Publish poem-level evidence and controls alongside aggregate results so another reviewer can reproduce the admission decision.
- Challenge labels with the review's examples: *Summer Streams*, *Lines Composed in a Wood on a Windy Day*, and complete *Dover Beach* for Sea-Faring Reverie; Dunbar's *How Lucy Backslid* and *The Spellin'-Bee* for Medieval Revival; Cullen's *Incident* and Frost's *The Vanishing Red* for Folkloric Whimsy; Macaulay's Roman narratives for Dialect Balladry; and the high-scoring Whitman, Lowell, and Lawrence poems for Celtic Twilight.
- Until the relationship tests pass, keep Sea-Faring Reverie provisional; if only shared imagery is supported, classify it as a motif and choose an evidence-supported label. Apply the same admission policy to every proposed literary theme, including competing or contradictory examples. Do not hard-code a favorable reinterpretation of these cases.

Acceptance: every admitted literary theme has independently checked, source-grounded relationship evidence and passes preregistered held-out contrasts against a motif-only explanation. The delivered dossier includes poem-level judgments, offsets, controls, metrics, and the admission decision. Failures or unavailable judgments block admission rather than blocking exploratory pattern exports.

## 3. Unify embedding, chunking, and cache semantics (P1)

Evidence:
- `src/discovery.py` and `src/chunk_scoring.py` duplicate word-based chunking despite descriptions implying tokenizer limits.
- `TopicDiscoveryEngine.compute_embeddings` trusts any existing cache file without checking document order, text, model, or configuration.
- Discovery centers raw chunks using a cohort mean; scoring re-encodes chunks and applies a different centering path. The specification and implementation also differ over normalization before pooling.
- `src/pipeline.py` always constructs and runs chunk scoring despite the `use_chunk_thematic_scoring` option.

Work:
- Specify one embedding transformation and implement a shared tokenizer-aware chunker with recorded stanza/character offsets and model token budgets.
- Persist fitted centering parameters and reuse the same transformations during scoring and evaluation; compare the change against the current baseline.
- Key caches by ordered IDs/text hashes, model revision, tokenizer, preprocessing, configuration, and code version; reject mismatched or malformed arrays.
- Reuse encoded chunks across discovery and evidence scoring. Honor configuration switches and validate overlap/window settings, embedding dimensions, and tiny or empty eligible cohorts.

Acceptance: no silent tokenizer truncation; changed text/order/config invalidates caches; shared transformations behave consistently; disabling chunk scoring works; empty and all-rejected inputs return a clear result or actionable error.

## 4. Make research runs reproducible and outputs traceable (P1)

Work:
- Introduce isolated run directories with an explicit run manifest: input hashes, sample IDs, effective configuration, random seeds, package/model versions, model revision, LLM prompts/responses and fallback status, timings, and artifact hashes.
- Avoid overwriting shared `data/topics`, `data/trends`, and reports during experiments. Publish a selected run through an explicit promotion step.
- Carry sampling strata and inclusion weights into aggregation. Report raw sample prevalence and any justified weighted estimand separately; state when author caps restrict inference to the capped frame.
- Include per-decade denominators, author/source composition, uncertainty intervals, and sensitivity to uncertain dates and author concentration.
- Capture a baseline run before numerical changes so differences can be explained.
- Give corpus snapshots, embedding runs, clustering runs, labeling runs, and scoring configurations separate immutable identities. Distinguish software version `0.5.2` from a frozen taxonomy identity.
- Compute a taxonomy content hash over stable facet/pillar IDs, memberships, definitions, labels, typology, admission decisions, and relevant fitted artifacts. Any change creates a new immutable revision; assignments and trend exports reference that revision and the full run lineage. Use stable IDs as machine keys rather than mutable display titles.
- Preserve old snapshots and publish explicit crosswalks for comparisons. Treat the review's ARI of 0.132 on overlapping records as an uncontrolled between-run comparison, not a seed-stability measurement.

Acceptance: any published table traces to a single configuration and cohort; repeated deterministic stages match; alternate runs coexist; historical claims state their population and uncertainty.

Additional release gate: changing pillar membership, definition, label, or admission status necessarily changes taxonomy identity; the same frozen revision cannot resolve to different content.

## 5. Repair installation, commands, and test isolation (P1)

Evidence:
- `pyproject.toml` omits direct dependencies used by the two-tier package, including BERTopic, sentence-transformers, UMAP, HDBSCAN, SciPy, and the OpenAI client used for the local compatible endpoint.
- README commands omit required arguments; sampling documents `--sample-size` while the script accepts `--n`.
- Tests combine small unit checks with real prepared-corpus fixtures and model-dependent integration runs.

Work:
- Define consistent base, discovery, hybrid, plotting, and development dependencies with a reproducible lock or constraints strategy.
- Separate fast offline unit tests, local corpus regressions, model integration tests, and expensive research benchmarks using explicit markers and fixtures.
- Add focused regressions for date conflicts, verification transitions, cache identity, independent validation, configuration switches, malformed inputs, and report consistency.
- Add CI for installation, offline tests, and the synthetic smoke workflow; run model benchmarks explicitly with recorded resources.

Acceptance: a clean environment installs each supported workflow; the documented offline test command requires no network/model service; copied reproduction commands parse and identify all required inputs.

## 6. Simplify architecture and documentation after behavior is secured (P2)

Work:
- Move the generic `src` package into a descriptive namespace and separate corpus construction, discovery, scoring, evaluation, and reporting behind clear stage interfaces.
- Reduce the orchestration method by extracting tested stage functions. Centralize score transformations, schemas, chunking, and configuration adaptation; replace broad silent exception handling with explicit diagnostics.
- Provide one CLI with subcommands and configuration files while retaining compatibility wrappers for numbered scripts.
- Rewrite README around the supported workflow; label historical designs/results, generate current counts from run metadata, and fix missing artifact/license references.

Acceptance: one documented entry point per workflow; package imports and compatibility commands work; documented artifacts exist or are clearly identified as generated outputs.

## Suggested delivery sequence

1. Freeze the reviewed baseline and its identities; implement completeness, source-region, reconstruction, and date/verification gates, including all eight Review 13 cases.
2. Correct validation/report logic and implement immutable run/taxonomy identities before generating replacement research artifacts.
3. Unify embedding/chunking transformations and caches, and prepare the independent motif-versus-theme evaluation set and frozen criteria.
4. Refit from the corrected corpus; regenerate stability, calibration, author-diversity, relationship evidence, challenged labels, and admission decisions. No centroids learned from contaminated observations may be reused.
5. Deliver the review package: corpus/completeness audits, source-span registry, frozen taxonomy/lineage, assignments, proposition evidence and controls, validation metrics, population-specific author tables, and the three separate historical export families. Compare changed and unchanged observations against the baseline.
6. Proceed to full-corpus historical analysis only after corpus, taxonomy, and thematic-evidence gates pass; include statistically explicit trends and uncertainty.
7. Complete packaging/CI/reproduction documentation alongside the relevant deliveries; defer namespace/CLI restructuring until numerical behavior has regression coverage.

Each delivery should include its own focused checks and a before/after comparison. Do not regenerate or overwrite published research artifacts until the corrected workflow has been reviewed.

## Review decisions

- Approve the two-tier pipeline as the primary supported workflow, retaining the others as alternatives?
- Approve integrity and independent validation as the first delivery, even if corrected counts or verdicts become less favorable?
- Agree on the independent review resources and calibrated acceptance criteria for thematic propositions. If these are unavailable, keep literary-theme admission provisional and continue only with clearly typed exploratory motifs/styles and unresolved patterns.
