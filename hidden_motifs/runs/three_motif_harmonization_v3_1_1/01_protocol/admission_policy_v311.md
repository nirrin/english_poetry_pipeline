# v3.1.1 admission closure policy

This is a deterministic reporting/admission overlay on frozen v3.1 results; it is not a new model or inference protocol. Both 120-case panels use `scripts/closure_policy_v311.py`. Presence, evidence references, text, themes, function claims, locked sample and repair queue are preserved.

Floral cases and admitted absences receive canonical acoustic `not_applicable`. Bell/bird positive acoustic status must already be source-admitted and contain a nonempty allowed value; source uncertainty remains unresolved. `None_supported` remains complete only when presence is admitted positive, all five coverage flags and complete-poem scope pass, the selected response explicitly says `None_supported`, and the selected response/claim ledger contains no function proposals. Case disposition is recomputed from final applicable dimension states.

Every changed field has an audit event with panel, rule, reason, source annotation hash, selected/repair response hashes and coverage hash. The output script fails on key/count or claimed-ledger mismatch in strict mode.
