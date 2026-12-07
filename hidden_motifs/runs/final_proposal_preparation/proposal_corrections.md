# Proposal corrections and reconciliation

This note records corrections against the frozen `preflight_003` handoff. No archived run or experimental evidence was edited.

## Recovery counts

The 003 recovery utility reported 48 Stage A candidate quotations: 14 exact, 31 uniquely whitespace-recovered, and 3 not found. Recounting `stage_a_recovery_ledger.csv` by `(poem_id, family)` shows **45 locatable quotations across 19 poem-family cases**. The 31 whitespace-recovered quotations occur across **14 poem-family cases**. Those 14 affected cases contain **34 located quotations total** (31 newly recovered plus three exact quotations); the remaining 11 exact quotations occur in five other cases. The recovery did not update Stage B and nothing from it is admitted as a new interpretation.

## Numerical reconciliation

- All-candidate recurrence: bells 249/989 = 25.2%; flowers/gardens 1,606/3,747 = 42.9%; seasons 1,843/4,440 = 41.5%.
- Direct-tier recurrence denominator excludes one-segment poems: 236/849 = 27.8%; 1,420/2,765 = 51.36%; 1,134/2,073 = 54.7%. These are still lexical candidate cases, and ambiguous occurrences can remain.
- Existing 0.65 weighted-mean affinity intersections: 9/989 bells and 294/3,747 flowers/gardens. Maximum-pooling intersections: 170/989 and 1,335/3,747. These are overlaps, not recall or accuracy.
- Annotation records count `(poem_id, family)` cases. The frozen integrity file verifies 160 distinct poem IDs and 160 distinct canonical-text hashes; the sampling design is nevertheless a stratified development sample, not a representative evaluation set.
- Active 002 annotations: 158 structurally valid, 62 model Present, 95 model Absent, one model Uncertain and two INVALID. Of the 62 model-positive cases, 52 have traceable quotations and 10 remain unsupported/quarantined. The active 002 evidence set contains 97 traceable retained spans. Stage A's 45 locatable quotations are a separate ledger and must not be added to 97.
- Independent human review is 0/24. No human agreement, human validity, or literary reliability claim is available.

## Other copy edits for the final proposal

Use `12,123 canonical poem records` and `89 author labels`; do not imply 89 distinct individuals or a fully documented corpus sampling frame. Say the source is a Project Gutenberg-based working collection with imported author collections; the complete inclusion, edition, text-version and deduplication criteria for this exact 12,123-record hidden-motifs input are not consolidated in the available manifests and must be reconstructed during R2. Do not silently borrow the separate repository corpus's v2 deduplication counts.

Keep the 12,123/89 counts; lexical totals; D-ETM coverage; recurrence figures; affinity intersections; annotation counts; Stage A recovery counts; date-audit status; and author/date limitations as distinct quantities. In the abstract use only the corpus, primary families, central question, main recurrence comparison, method, and provisional status. Put detailed repair counts in a technical appendix or evidence note.
