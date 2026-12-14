# Validation record — Reader Workbench v1.1 implementation

- Local application state checked before edits: `reader_app/data/` did not exist, so there was no database to migrate or back up and no local locked assessment. No production panel was imported or opened.
- Frozen codebooks remain byte-identical: `common_codebook_v2.md` SHA-256 `929fd42547517667d60fd810ba9722efa91bcb9f6a02fab040e4c445ec511923`; `codebook_v3_addendum.md` SHA-256 `72cac9674197b710c934c764e3fd5d3c9b8afc33c5fd2cbac703f6a0a13c5d1d`.
- `python3 -m py_compile app.py` passed. `node --check static/app.js` passed.
- `python3 -m unittest test_app.py`: five tests passed; `test_http_and_resume` was blocked because the execution environment denies local socket creation (`PermissionError: Operation not permitted`). This is an environment limitation, not a passing HTTP test.
- No visual browser, keyboard-only, spellcheck, network-failure recovery, or two-round practice workflow was run. No practice workload observations were collected. These remain required before freezing the release and initializing a research database.
- The production-mode Parquet import now requires `--confirm-private-key`; the flag is an attestation only. It does not inspect or verify the restricted crosswalk.
