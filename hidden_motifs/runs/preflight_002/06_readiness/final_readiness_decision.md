# Final readiness decision — preflight_002

## Decision: Qualified GO, with claims restricted

The project is ready for academic review of the bounded proposal and for model-assisted candidate exploration. It is **not** ready to claim independent literary validity, calibrated motif detection, or corpus-wide historical change.

### Gate status

- **F0 — pass:** 160/160 frozen model-input texts exactly match canonical poem text by `poem_id`; request, annotation, sample, and human-packet keys reconcile. Source checksums and runtime metadata are in `../00_manifest/manifest_002.json`.
- **F1 — blocked:** No human has completed the existing 24-case blind packet (0/24). Do not use model outputs as human labels.
- **F2 — qualified pass:** The full 160-case repaired JSONL preserves all cases. There are 97 traceable current evidence spans; two schema-invalid cases are excluded; ten positive cases without supported presence evidence are quarantined. All 39 originally unresolved spans have explicit dispositions. The two long-prompt cases remain excluded. Traceability and model judgments do not establish literary relevance or interpretation.
- **F3 — blocked:** No human–model agreement or dimension-level comparison can be computed without locked human labels.
- **F4 — qualified pass:** Localization and the targeted date audit are documented. Historical analysis needs sourced dates for its actual comparison population; 13,751 original model chunks lack exact source offsets.
- **F5 — qualified pass:** Standalone proposal v1.2 is prepared with explicit hypotheses, source limits, and deferred validation work. Literature review is focused and does not establish novelty priority.
- **F6 — qualified pass:** Final summary, limitations register, claim register, and final acceptance matrix are prepared. A human-validated literary study is still contingent on completing F1.

## Permitted next phase

Proceed with proposal/advisor review and, if appropriate, a narrowly scoped model-assisted retrieval pilot. Keep symbolic-function claims provisional and use human close reading for interpretation. Complete the blind review before describing results as independently validated. Source publication dates for the selected research population before historical inference.

## Explicitly not established

No accuracy superiority, human reliability, population precision/recall, universal motif taxonomy, verified historical trend, or causal localization effect has been established. Negative or mixed pilot outcomes do not require more model tuning; they may support a narrower textual study.
