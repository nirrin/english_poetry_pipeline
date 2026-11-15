# Independent motif-versus-theme evidence

A water image supports a motif proposition; it does not establish contemplation, longing, or existential uncertainty. Evaluate these separately, beginning with Sea-Faring Reverie:

| ID | Proposition |
| --- | --- |
| M1 | Water/maritime imagery recurs materially. |
| T1 | Aquatic environments lead to sustained reflection or imaginative absorption. |
| T2 | Aquatic environments express desire for something absent or unattainable. |
| T3 | Aquatic environments express isolation, doubt, or human vulnerability. |

Define the actual title/interpretation being tested and its target relational propositions. Do not require all three relationships merely because all three were proposed as competing explanations. Do not choose the successful relationship after inspecting held-out results.

## Review protocol

1. Freeze the exact candidate pillar identity, text definitions, and membership. Preserve its historical taxonomy identity separately from software version.
2. Separate discovery/labeling, calibration, and held-out evaluation work/author groups. Correct source/completeness failures before annotation. Repeated versions of a work are one evidence group.
3. On calibration data, choose minimum positive/control counts and thresholds for relational precision, recall, and contrastive specificity. Freeze the protocol JSON, timestamp, calibration IDs/work groups, and hash before evaluation. Save an externally reviewable copy; a hash proves content identity, not when it was created.
4. Assemble held-out positives, motif-positive/theme-negative matched controls, thematic examples with different imagery, and contradictory examples. Record author, period, source, length, matching rationale, and limitations. A labeler must not create its own independent reference judgments.
5. For each proposition, record supported, contradicted, or insufficient evidence. Record exact quote offsets in the complete model text, source observation metadata, an interpretation of the relationship, predictor identity/revision, independent reviewer, and adjudication history. `insufficient_evidence` does not become a negative or a pass.
6. Evaluate with `poetry-pipeline evaluate-evidence`. Inspect the returned poem counts, relationship precision/recall and intervals, motif-matched false positives, contrastive specificity, and motif-only control baseline. Inspect disagreements and limits as well as aggregate metrics.

The evaluator checks source reconstruction/completeness and exact quote offsets. Reviewers still need to judge whether the quoted passage supports the claimed relationship; matching offsets alone does not prove an interpretation. Wilson intervals describe binomial uncertainty in the provided cases, not representativeness of historical poetry.

## Dossier JSON

Start with `templates/sea_faring_evidence_review.json`. A completed dossier has these fields:

```json
{
  "candidate_pillar_id": "content hash from candidate evidence dossier",
  "protocol": {
    "propositions": {"M1": "Water motif", "T1": "Water leads to contemplation"},
    "target_propositions": ["T1"],
    "min_cases": 20,
    "min_controls": 20,
    "min_precision": 0.8,
    "min_recall": 0.8,
    "min_specificity": 0.8,
    "calibration_ids": ["calibration-example"],
    "calibration_work_groups": ["calibration-work"],
    "frozen_at": "ACTUAL_TIMESTAMP"
  },
  "protocol_sha256": "SHA256 of canonical sorted compact protocol JSON",
  "observations": []
}
```

The numbers above illustrate the schema; they are **not approved research thresholds**. Replace them with justified calibration choices before freezing. An empty observation list cannot pass.

Each observation supplies `poem_id`, `work_group`, `split="held_out"`, `text`, `text_sha256`, `prepared_sha256`, `source_span_sha256`, `source_integrity_status="PASS"`, `match_group`, `control_type` (for example `motif_matched`), and `source_observation` containing the actual extraction/provenance fields used by the source gate. Each `judgments` entry is keyed by proposition ID and contains:

```json
{
  "reference": "supported",
  "prediction": "supported",
  "reviewer": "independent reader identity",
  "predictor": "model/reviewer and revision",
  "independent_reviewed": true,
  "relationship_rationale": "Explain the environment-to-reflection relationship in this passage",
  "evidence": [{"start": 0, "end": 12, "quote": "exact text!!"}]
}
```

Offsets are zero-based Unicode character offsets, end-exclusive. They must match the exact frozen full text. Source observations contain line spans, source hash, text transform version, completeness evidence, and reviewer metadata. A control contributes to contrastive specificity only if independently judged M1-positive and target-negative and paired with a supported case through `match_group`.

For pipeline admission, supply a mapping from candidate pillar ID to dossier through `--proposition-dossiers`. A different label, definition, membership, or centroid requires another candidate identity and review. The resulting immutable taxonomy revision records the actual admission outcome.

## Mandatory challenge cases

Review complete *Dover Beach*, *Summer Streams*, and *Lines Composed in a Wood on a Windy Day* for the water/reverie claim. Challenge Medieval Revival with Dunbar's *How Lucy Backslid* and *The Spellin'-Bee*; Folkloric Whimsy with Cullen's *Incident* and Frost's *The Vanishing Red*; dialect labels with Macaulay's Roman narratives; and Celtic Twilight with its high-scoring Whitman, Lowell, and Lawrence observations. These are challenge cases, not preassigned reference labels.
