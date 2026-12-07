# Model smoke test

Model: `qwen2.5:14b`

Cases: 3 exposed cases (one per principal family).

Valid JSON/schema-shape responses: 3/3.

This is a runtime and structured-output check, not annotation validation or reliability evidence. See the raw request/response JSON files and results CSV.


## Frozen v2.2 consistency smoke

Three exposed cases (one per family) were run under the final Stage A/B prompts. Stage A and Stage B passed their schemas in 3/3; all three admitted views passed cross-field validation. One bounded repair was not needed. The sanitizer applied the required Absent-field constraints in two cases and logged those edits. Raw requests/responses and exact wire bytes are preserved in `consistency_smoke_v23_raw/`. This is a protocol check, not evidence of annotation reliability.
