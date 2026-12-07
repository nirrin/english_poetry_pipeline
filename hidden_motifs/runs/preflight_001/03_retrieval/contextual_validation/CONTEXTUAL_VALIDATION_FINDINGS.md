# Contextual validation findings

**Run:** preflight_001; local Qwen 2.5 14B, temperature 0. **Unit:** score-blind structured model annotation of full poem text for bells or flowers/gardens. The model received no title, author, date, topic assignment, affinity value, sample stratum, or expected trend.

## Sample and annotation status

The designed sample contains 160 unique poems (80 per family). Parsed model annotations are available for 160; 0 are missing and 0 returned request errors. The sample targets lexical/model agreement and disagreement, max-only, adjusted-only, broad-affinity, and missed-by-all controls; shortages were redistributed, especially in the bell adjusted-only pool. See `sample_allocation.csv`.

| Family | Present | Absent | Uncertain / other | Annotated n |
|---|---:|---:|---:|---:|
| Bells | 36 (45.0%) | 42 (52.5%) | 2 (2.5%) | 80 |
| Flowers | 35 (43.8%) | 45 (56.2%) | 0 (0.0%) | 80 |

These are **sample proportions from a model**, not candidate precision, population prevalence, or human-validated motif rates. The strata are enriched and are not representative without design weighting; the model is not ground truth.

## Provisional interpretive outputs

The model returned separate fields for expression, extent, significance, themes, symbolic functions, and motif–theme relationship. `annotation_summary.csv`, `annotation_summary_by_stratum.csv`, and `annotation_theme_function_summary.csv` report their distributions. Open-ended theme/function labels have not been merged into a validated codebook; similar phrases may refer to different readings, and a stable symbolic-function taxonomy cannot yet be claimed.

It returned 147 evidence spans. 108 (73.5% if any spans were returned) have exact or uniquely recovered offsets; ambiguous repeated quotations and non-matching quotations are flagged in `feasibility_annotations.jsonl`, not silently accepted. Exact evidence coverage is a provenance check, not proof that an interpretation is correct.

## Human review and reliability

A blind human-review packet is ready with 24 poems (12 bells; 12 flowers) sampled across the comparison groups. It contains complete text, motif family, and blank annotation fields; a separate key keeps strata hidden. No human annotations have been entered. Therefore no human–LLM agreement or inter-reader reliability is reported, and symbolic-function judgments remain provisional.

## Feasibility decision

The structured task is operational and returns inspectable contextual judgments with textual evidence. This supports proceeding to a human-checked pilot. It does not establish consistent motif identification or reliable symbolic-function distinctions. Have a reader annotate the blind packet with `annotation_codebook.md`; compare only after the human labels are locked, and retain uncertainty and multiple readings.

## Files

- `feasibility_annotations.jsonl`: provisional model outputs and offset validation.
- `annotation_summary.csv` and `annotation_summary_by_stratum.csv`: distributions by family and sample stratum.
- `annotation_theme_function_summary.csv`: common open labels, not an ontology.
- `human_review_blind.csv`: blind review packet; empty annotation fields are intentional.
- `human_review_sample_key.csv`: hidden sampling-stratum key for later error analysis.
- `annotation_codebook.md` and `validation_manifest.json`: schema and run summary.

## Representative model-generated readings

The examples below demonstrate the range of provisional relationships returned by the model; they are selected for illustration and do not establish a validated symbolic taxonomy. Exact evidence is available in the annotation JSONL and the offset validation column records whether the quote is exact/recovered.

| Family | Poem ID | Motif presence | Relationship | Provisional theme/function | Evidence quote |
|---|---|---|---|---|---|
| Bells | `json_900002_0912` | Present | Direct | Death and transition; Announcement of departure or transition | “The Bells a Winter Night” |
| Bells | `json_900002_1008` | Present | Contextual | Imagery; Personification; Representation of transition or change | “How still the Bells in Steeples stand” |
| Bells | `json_900030_0020` | Present | Contextual | Labor and industry; Cycle of life; Marking the passage of time | “You can hear his bellows blow;” |
| Bells | `json_900030_0066` | Present | Contextual | Displacement; Loss; Announcement of events | “Cheerily called the cock to the sleeping maids of the farm-house.” |
| Flowers | `json_900006_0092` | Present | Contextual | Marriage and partnership; Life and mortality; Representing the beauty and fragility of life | “Meanwhile, my Eve, with flower and grass” |
| Flowers | `json_900015_0102` | Present | Direct | Renewal; Hope; Spring as renewal and hope | “spring shall flower again” |
| Flowers | `json_900017_0062` | Present | Contextual | Love and loss; Gardening and nurturing; Healing fragrance | “filling my life with healing fragrance” |
| Flowers | `json_900018_0016` | Present | Contextual | War and Sacrifice; Life and Death; Symbolizes the beauty and transience of life | “flowering fields” |

These are Qwen-produced readings, not human-confirmed interpretations. `representative_model_examples.csv` preserves exact offsets for these quotations.
