# WP2.2 Engineering Freeze Report (`wp22_v1`)

**Frozen at:** 2026-12-31T19:58:20+00:00  
**Git commit:** `9e59e2d7454b3c605417395e013c2a3b86eca161`  
**Scanner version:** `wp22_scanner_v1.0`  
**Lexicon version:** `wp22_lexicon_v1.0`  
**Bundle SHA-256:** `caff843a8d12ff2448086d1b8a0539cbf94c2d67d27260a8eb5955cc1c16d095`

## Engineering Freeze Gates (Not G2 Qualification)

- **G1 Corpus A eligible works accounted:** 11983/11983 (**100.0%**, 0 failures)
- **Exact span alignment (`exact_text == body[start:end]`):** 22514/22514 (**100.0%**, 0 mismatches)
- **Corpus B leakage check:** PASS (0 Corpus B texts read or scanned; Corpus B remains sealed until WP4)
- **Holdout isolation check:** PASS (discovery mining, collocations, embeddings, and LLM context jobs ran strictly on `A_discovery` = 7,190 works; `A_holdout` = 4,793 works remained unseen prior to frozen scan)
- **Full Corpus A strata:** `{'ambiguous': 544, 'clear': 2552, 'no_hit': 8887}`
- **Total raw / retained / suppressed hits:** 22514 / 12308 / 10206
- **Overlap groups:** 21286

## Limitations & Next Step

- This engineering freeze certifies deterministic retrieval integrity, provenance, crash recovery, and audit-frame protection — **not** empirical literary precision/recall (Gate G2).
- WP2.3 independent human audit on unseen `A_holdout` (96-poem core + optional ~60-case no-hit supplement) will evaluate empirical clear-hit precision (0.90 target), retrieval recall, and downstream presence/centrality/frame admission.
- Cultural/idiomatic phrase candidates (`wp3_phrase_candidates.csv` and Class E entries) carry `historical_status = deferred/unverified` until WP3 historical verification.
