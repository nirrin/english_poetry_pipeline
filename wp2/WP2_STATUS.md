# WP2 Execution Status & Resume Checkpoint

**Last updated:** 2027-01-02 03:35 (+02:00)  
**Branch:** `main` (synced with `origin/main`)  
**Upstream Gates:** WP0 (`protocol v1.0`, `3bcb017`) PASS · WP1 (`wp1_v1`, `59e249c`, 11,983 eligible Corpus A / 11,959 sealed Corpus B) PASS  
**Test Suite:** 26/26 passing (`tests/test_wp0_gate_g0.py`, `tests/test_wp1_gate_g1.py`, `tests/test_wp2_1_protocol_sync.py`, `tests/test_wp2_2_scanner_and_ledger.py`, `tests/test_wp2_3_sampling_and_masking.py`, `tests/test_wp2_4_and_wp2_5.py`, `tests/test_wp2_4_playwright_ui.py`, `tests/test_wp2_6_model_runner.py`)

---

## Completed Milestones

| Sub-Package | Status | Git Commit | Key Outputs |
|---|---|---|---|
| **WP2.1 — Avian Literary Codebook (`v0.4-draft`)** | Done (dev draft synced; freezes after WP2.6 pilot) | `9e59e2d` | `wp2/protocol/avian_codebook_draft.md`, `applicability_matrix.csv`, `legacy_to_wp2_field_map.csv`, `dimension_admission_rules.yaml` (`v0.4`), `synthetic_practice_cases.json` (S01–S30 / 31 masked records), `codebook_change_log.csv` |
| **WP2.2 — Vocabulary Discovery & Frozen CPU Scanner (`wp22_v1`)** | Done & Engineering-Frozen | `fb53e19` | `wp2/scanner/release/wp22_v1/` (19 SHA-256 verified files): 2,611 active senses / 7,378 rules across Methods A (offline historical dicts + IOC 15.1), B (WordNet 3.0), C (remote `qwen2.5:14b` 113/117 jobs), D (`A_discovery` collocations/spaCy/Word2Vec/FastText). Frozen all-A scan: 11,983/11,983 works in 1.91s (100% span integrity; `clear=2,552`, `ambiguous=544`, `no_hit=8,887`; 0 Corpus B exposure) |
| **WP2.3 — Sampling & Masked Packets (`wp2_v1`)** | Done | `6ca5ee5` | `wp2/scripts/03_sample.py`, `04_build_packets.py`, `wp2/output/wp2_v1/wp23_*`. Split: 20 dev (`A_discovery`, 20 authors), 96 core audit (`A_holdout`, 0 shortfalls, 41 authors), 16 delayed reread, 44 no-hit supplement (60 total no-hit), 4,653 untouched `A_holdout` reserve |
| **WP2.4 — Standalone Avian Reader Workbench** | Done & Tested | `091b833` | `wp2/reader_app/` (legacy `reader_app/` untouched): 9-step masked UI, UTF-16→codepoint offsets, SQLite WAL/FULL immutability triggers, post-lock `amendments`, 14-day Round 2 delay seal, masked ZIP export |
| **WP2.5 — Canonical Schema, Validator & Operational Prompt** | Done & Tested | `091b833` | `wp2/protocol/annotation_schema.json`, `wp2/lib/assessment_validator.py`, `wp2/protocol/operational_prompt_draft.txt` |

---

## Local Non-Tracked Runtime State (Gitignored)

- **Offline lexical bundle:** `instructions/WP2.2_Open_Resources/` mounted read-only at `resources/wp2.2/` (50/50 `SHA256SUMS` verified).
- **Private WP2.2/WP2.3 maps (confidential — never expose to masked reader or git):**
  - `wp2/scanner/work/private_partitions/a_partition.parquet` (frozen 60/40 `A_discovery=7,190` / `A_holdout=4,793`)
  - `wp2/work/audit_private/` (`sampling_frame.parquet`, `development_private_map.csv`, `audit_core_private_map.csv`, `reread_private_map.csv`, `no_hit_supplement_private_map.csv`, `reserve_pool.parquet`)
- **Strictly masked `body_only` packets:**
  - `wp2/work/development/dev_20_masked.jsonl` (20 cases: `DEV-001`..`DEV-020`)
  - `wp2/work/packets/audit_96_masked.jsonl` (96 cases: `AUD-001`..`AUD-096`)
  - `wp2/work/packets/reread_16_masked.jsonl` (16 cases: `RRD-001`..`RRD-016`)
  - `wp2/work/packets/no_hit_supp_44_masked.jsonl` (44 cases: `NHS-001`..`NHS-044`)
- **Initialized Reader Workbench SQLite DBs (`wp2/reader_app/data/`):**
  - `practice_avian.sqlite` (31 masked synthetic cases `S01`–`S30`; 1/31 locked)
  - `dev_20.sqlite` (**20/20 LOCKED & SEALED** at `2027-01-02T01:32:35Z`, `seal_hash=ca5caab30e2eb7a6b4237d40a3ab74739522c11ce31d76ca0eb6375cb8627156`; total active reading time `14,492s` / `241.5m`, median `902s` / `15.0m`, mean `724.6s` / `12.1m`, range `132s–1,460s`; masked export archived at `wp2/output/wp2_v1/wp26_dev_20_human_export.zip` and `wp2/work/development/dev_20_human_export.zip`)
- **Remote 16 GB GPU host (`.env`):** `192.168.1.129` (NVIDIA GeForce RTX 5060 Ti 16 GB, Ollama `0.40.19`) with all 4 WP2.8 models installed: `qwen2.5:14b` (`7cdf5a0187d5`), `gemma3:12b` (`b92b218582c5`), `phi4:14b` (`ac896e5b8b34`), `mistral-nemo:12b` (`e7e06d107c6c`).

---

## Immediate Next Steps (Resume Point)

1. **WP2.6 — Development Pilot & Instrument Freeze (Human & Model Pilots Complete — Ready to Unseal & Freeze!):**
   - **Done:** Built and tested `wp2/scripts/05_run_models.py` (crash-safe SQLite WAL/FULL sealed ledger, exact Ollama model/digest/GPU manifest capture, pre/post-flight `context_exceeded` guard with no silent truncation, WP2.8 status taxonomy, separately logged `<=1` transient retry and `<=1` structured syntax/schema/evidence repair, `--probe-only` / `--status` / `--export-dir --unseal`).
   - **Done:** All 4 WP2.8 models completed the 20-case sealed dev pilot (`dev_20_masked.jsonl`, `num_ctx=8192`, `num_predict=2048`, `temp=0.0`, `seed=20261231`; 80/80 attempted, 0 `runtime_failed`, 0 `context_exceeded`, currently sealed under `wp2/work/model_runs/wp26_dev_*.sqlite`):
     - `qwen2.5:14b`: 9/20 first-attempt valid → **16/20 final valid** (1 `schema_failed`, 3 `evidence_failed`, 0 `parse_failed`; 575s)
     - `phi4:14b`: 5/20 first-attempt valid → **10/20 final valid** (0 `schema_failed`, 9 `evidence_failed`, 1 `parse_failed`; 708s)
     - `gemma3:12b`: 7/20 first-attempt valid → **7/20 final valid** (2 `schema_failed`, 11 `evidence_failed`, 0 `parse_failed`; 632s)
     - `mistral-nemo:12b`: 1/20 first-attempt valid → **7/20 final valid** (7 `schema_failed`, 3 `evidence_failed`, 3 `parse_failed`; 527s)
   - **Done:** Upgraded Avian Reader Workbench UI & backend (`wp2/reader_app/`): underscore-free plain-English labels, step intros, inline guides (Literal/Figurative/Mixed, Salience, Themes, Functions & Centrality, Frames Not applicable vs. Not supported), evidence quote chips, expanded glossary with concrete examples, `[hidden]` button fix, `active_seconds` >5m fix + idle pause, checkbox closure & evidence-purge & final-lock fixes, and Playwright E2E test suite (`tests/test_wp2_4_playwright_ui.py`).
   - **Done:** Independent human `dev_20` pilot **20/20 LOCKED & SEALED** (`dev_20.sqlite`, `seal_hash=ca5caab30e2e...`, 241.5 min active reading time) and masked export archived at `wp2/output/wp2_v1/wp26_dev_20_human_export.zip` (`SHA256: d3a3b70d...`).
   - **Next (Immediate Resume Point):**
     1. Unseal all 4 `wp26_dev_*` model runs (`--export-dir ... --unseal`) and compare them against the locked human `dev_20` assessments (presence, representation, centrality, F1–F4 frames, voice, human notes, and exact quoting/schema failure causes).
     2. Refine prompt/codebook from `dev_20` findings only, test `num_ctx=16384` + `num_predict=3072` VRAM fit on `192.168.1.129` (covers 96/96 `audit_96` poems with 0 `context_exceeded`), run refined `dev_20` verification pass, and freeze `avian_codebook_v1.md` + `frozen_prompt.txt` + final `annotation_schema.json` + WP2.6 freeze record + provisional primary-model selection.
2. **WP2.7 — Independent Human Core Audit (96 cases) + 14-Day Delayed Blind Reread (16 cases):**
   - Initialize audit workbench DB via `import-packet wp2/work/packets/audit_96_masked.jsonl --reread-jsonl wp2/work/packets/reread_16_masked.jsonl --mode audit --delay-days 14 --db wp2/reader_app/data/audit_96.sqlite`.
3. **WP2.8–WP2.11 — Four-Model Benchmark, Title-Evidence Diagnostic (T1–T4), Validation Scoring (`07_score_validation.py`), Adjudication (`08_adjudicate.py`), and Gate G2 Dimension Admission Release (`09_validate_release.py`).**
