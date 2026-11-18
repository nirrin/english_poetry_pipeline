# Review 13 implementation status

> Current source work: [Review 49](POEM_VERIFICATION_REVIEW49.md) validates 8,765 source reconstructions, 4,827 checked boundaries, and 1,306 remaining source cases after the Brontë, Lowell, and corrected Carroll source profiles passed a fresh audit. Two reviewers continue step 1. Earlier counts below are historical; the corpus is not release-ready.

> Earlier follow-up: [Review 14 poem verification](POEM_VERIFICATION_REVIEW14.md) records a full 150-book cross-format comparison, additional source defects, and the current repair queue. The counts below describe the earlier Review 13 delivery.

Updated 2026-11-18. This is an implementation and audit delivery, **not a validated replacement literary taxonomy or full-corpus historical release**.

## Delivered

| Area | Implemented behavior |
| --- | --- |
| Completeness | Hash-bound source-edition boundaries restore *Dover Beach* through line 4003 and *The Fish* through line 531. Frozen complete-text fixtures check their actual endings. Unknown completeness remains an explicit review result. |
| Non-poem regions | Edition-bound contents, illustration-list, editorial, and preface regions exclude all six reported examples and additional observations overlapping those regions. Source changes invalidate the rules. |
| Verification | Parser proposals have false verification/completeness/date flags and write to a new draft destination. Machine reconstruction cannot invent independent source review. |
| Provenance | Exact prepared-source hashes, inclusive line ranges, character ranges, extracted-span hashes, versioned text transformation, model-text hashes, and source/model offset mapping support reconstruction. Audits freeze source bytes and queues; raw and prepared hashes are distinguished in new provenance exports. |
| Dates | Unknown dates no longer become 1900. Conflicting publication dates are retained and flagged rather than capped to an edition year. |
| Embeddings | Shared token-budgeted chunks record exact offsets and check actual retokenized budgets. Discovery, scoring, and evaluation share fitted centering; encoded chunks can be reused. Caches bind ordered text, model revision, parameters, and array identity. |
| Validation | PASS/FAIL/ERROR/INSUFFICIENT_DATA replace favorable fallbacks. Seed stability requires actual alternative fits; lexical profiles do not use evaluation scores; held-out validation requires a real frozen/disjoint experiment; perturbations and negative controls use the production scoring callback. |
| Controlled experiments | Training, calibration, and held-out authors are disjoint. Training transforms and thresholds remain frozen for evaluation. Seed/subsample refits and descriptive assignment ARI are recorded. A synthetic isolation test verifies that fitting never sees calibration/evaluation poems. |
| Literary evidence | Separate propositions, source-grounded quotes/offsets, independent references, motif-matched controls, frozen protocol identity, precision/recall, contrastive specificity, intervals, and a motif-only control baseline govern admission. Missing evidence keeps all proposed literary themes provisional. The old title-specific admission/reclassification shortcut is removed. |
| Author reporting | Hard-cluster, primary-ranked, and confident multi-label populations have separate counts/shares. LOAO mean and minimum are distinguished; no report asserts that every pillar passes because the mean passes. |
| Reproducibility | Isolated output directories, frozen inputs, code/source snapshots, fitted arrays, labeling prompts/responses, effective configuration, package/model revisions, artifact hashes, and separate corpus/embedding/clustering/labeling/scoring identities are recorded. Frozen taxonomy content determines its revision; self-identities are excluded from the hash. Descriptive run comparisons produce explicit crosswalks. |
| Historical estimates | Raw sample prevalence and justified frame-weighted estimates are distinct. Date-unverified/conflicting records are excluded from the explicit historical estimator. Per-decade denominators, author/source composition, and author-bootstrap sensitivity are exported. These intervals are not presented as population-representative confidence intervals. |
| Packaging and workflow | v0.6 package metadata/extras, tested dependency constraints, six CLI commands, safe numbered-script compatibility, offline/corpus/integration test markers, CI, and corrected reproduction documentation are included. A wheel includes the integrity rules. |

## Actual local audit and migration

### Continuing frozen-source review

The latest validated source-integrity pass is Review 67. It covers 8,797 source occurrences and 8,779 canonical identities, with 5,094 checked boundaries and 1,243 source cases remaining. All reconstructed texts and source/model offset maps pass; 8,555 legacy records remain accounted for. Full-corpus audits now run with one thread, and only one book reviewer is active. Recent integrations include explicit corrections for PG1247 and PG1034, plus source profiles for PG1567, PG1719, PG12241, PG33902, and PG3168. See [Review 67](POEM_VERIFICATION_REVIEW67.md) for per-revision counts, source holds, and artifact locations. These checks do not certify independent completeness, authorship, poem dates, or thematic validity.

The preserved legacy analysis-ready B file contains **8,566 observations**. The source audit found:

- **11 observations overlapping confirmed non-poem regions**, including all six Review 13 examples.
- **2 truncated works** matching the review's *Dover Beach* and *The Fish* findings.
- **8,553 remaining observations without versioned reconstruction metadata** in the legacy file.

The migration excluded the 11 non-poem observations, repaired the two known work boundaries, and reconstructed **all 8,555 retained model texts** from their prepared source spans. There were **zero unmatched retained texts**. It reset inherited eligibility/verification flags and preserved the need for independent completeness/date review.

After migration, the release source audit reports **2 source-boundary passes** and **8,553 unresolved completeness reviews**. The two passes rely on the specific edition-bound checked work rules. All others need independently recorded end-of-work evidence. Consequently the modeling gate stops before fitting a replacement taxonomy. This does **not** mean that 8,553 poems are known to be incomplete.

The corrected parser also generated **8,758 unverified proposals across all 150 books**. The label-review preparation tool generated **62 unjudged challenge/control candidates** from the old 2,000-record cohort. Those are explicitly challenge cases, not an independent held-out evaluation set and not reference judgments.

Local artifacts (ignored by Git because they include large frozen sources):

- `data/runs/review13-baseline/`: preserved reviewed research artifacts and hashes.
- `data/runs/review13-full-corpus-audit/`: audit of the original 8,566 records.
- `data/runs/review13-corrected-drafts/`: corrected unverified proposals.
- `data/runs/review13-provenance-migration/migration_report.json`: repairs, exclusions, and migration accounting.
- `data/runs/review13-provenance-migration/reconstructed_review_candidates.csv`: reconstructable candidates requiring review.
- `data/runs/review13-release-audit/`: post-migration source/completeness audit, frozen prepared/raw sources, and review queue.
- `data/runs/review13-label-challenges/`: unjudged label challenges and potential motif-matched controls.
- `data/runs/review13-verification/`: test/build/smoke evidence.

Preserved sample, assignments, review spans, and historical report hashes were checked against the baseline and remain unchanged. New outputs live in isolated run directories.

## Verification

- Full local suite: **88 tests passed**, including corpus and cached-model integration checks.
- Subsequently added controlled-experiment isolation regression: **1 test passed**.
- Synthetic extraction/deduplication/sampling smoke workflow passed.
- Editable installation and CLI help passed; a v0.6 wheel built with packaged integrity rules.
- The current legacy sample was explicitly tried through the new discover command: it stopped with the expected source/completeness gate and did not fit a model.
- Changed Python source compiled, and scoped source diffs passed whitespace checks. Existing research CSV whitespace differences predate this implementation and were not normalized.

## Remaining gates and deferred work

1. Independently review the 8,553 unresolved work boundaries and date evidence, using the reconstructable queue and frozen editions. The code must not certify these automatically.
2. Choose and freeze justified proposition-evaluation criteria on calibration data, then independently judge complete poems and motif-matched controls from a disjoint evaluation cohort. No genuine reference annotations were available in this session.
3. Run real controlled refits on the corrected eligible cohort; evaluate the challenged pillar definitions against that evidence. The controlled experiment implementation is tested with synthetic isolation, but no corrected-corpus scientific results are claimed.
4. Regenerate taxonomy, thresholds, stability, author-diversity, thematic admissions, and historical exports after those gates pass. Never reuse centroids trained on contaminated observations.
5. Complete a full-corpus historical release only after source and thematic-evidence gates pass. The current runner deliberately labels its outputs exploratory.
6. The generic `src` package migration and broader legacy/hybrid consolidation remain deferred until reviewed numerical behavior can serve as a migration baseline. The public imports are lazy, aggregation/embedding/evaluation/run stages have explicit interfaces, and existing import compatibility is preserved.

The improvement plan is therefore **partially implemented with enforceable research gates**. The unresolved independent reviews, corrected-corpus validation, and final historical release remain outstanding; they have not been replaced by generated judgments or favorable fallback measurements.
