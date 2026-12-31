# WP2.2 Scanner & Ledger Validation Report (frozen)

**Generated:** 2026-12-31T19:58:19+00:00  
**Bundle:** `wp2/scanner/work/scanner_bundle_frozen.json`  
**Result:** 10/10 PASSED

| Check | Status | Details |
|---|---|---|
| `substring_isolation_crow_vs_crown` | PASS | raw_hits=0 |
| `homograph_crane_machine_vs_bird` | PASS | machine=no_hit(sup=1), bird=ambiguous |
| `homograph_swallow_and_bill` | PASS | non_avian=no_hit, avian=ambiguous |
| `generic_wing_metaphor_suppressed` | PASS | stratum=no_hit, sup=1 |
| `phrase_boundary_no_stanza_or_punct_crossing` | PASS | wrap_phrase_hits=2, crossed_hits=0 |
| `unicode_crlf_apostrophe_and_utf16_offsets` | PASS | hits=3, offsets_ok=True, astral_shift_ok=True |
| `overlap_groups_and_refrain_preserved` | PASS | raw=5, groups=3 |
| `synthetic_S01_S30_exact_offsets_and_key_controls` | PASS | S01=clear, S04=no_hit, S06=no_hit, S11A=no_hit, S29=clear |
| `ledger_crash_lease_stale_manifest_backup` | PASS | mismatch_refused=True, stale_rejected=True, backup_status=succeeded |
| `zero_holdout_and_corpus_b_leakage` | PASS | disc=7190, holdout=4793, overlap=0, non_a=0 |
