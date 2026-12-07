# v3.1 admission policy

Apply the same frozen admission rules to all 120 cases. Keep raw model response, evidence registry, normalized fields, dimension dispositions, and claim dispositions separately. `admitted` is technical/conceptual eligibility, not literary agreement. Literary status remains `not_reviewed` until a human review is locked.

- Normalize only duplicate unordered categorical sets or whitespace around exact enum values; log each lossless change. Never fuzzy-correct evidence IDs or enums.
- Present requires a cited, verified, case-local focal span; unknown extra citations are not silently discarded. Presence may remain unresolved while independent dimensions or themes remain usable.
- Absent requires complete source interval and technical coverage, complete model-reported coverage and candidate selection, verified evidence selection, complete windows all marked Absent, and no focal claim or local Present/Uncertain conflict.
- Uncertain is a valid abstention. Stage A/Stage B conflicts remain explicit and unresolved.
- Each claim must resolve its evidence IDs and dependencies. Functions require non-empty rationale, alternative, uncertainty and evidence shared with admitted focal presence. Links require an admitted unique theme.
- `None_supported` requires a complete adequate assessment with no rejected/lost function proposal. Otherwise report Uncertain or Not_assessed.
- Offline v3.1 is the uniform result. The five targeted repairs are a separate adaptive layer; only requested fields are merged. New evidence is locally re-verified against canonical source offsets and stable IDs.

See `scripts/v31_policy.py`, `scripts/replay_v31.py`, `scripts/merge_v31_repairs.py`, and `scripts/validate_v31.py` for executable rules.
