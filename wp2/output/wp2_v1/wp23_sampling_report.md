# WP2.3 Sampling Design & Audit-Frame Report (`wp2_v1`)

**Generated:** 2026-12-31T20:35:06+00:00  
**Upstream Frozen Releases:** `wp1_v1` (11,983 eligible Corpus A works), `wp22_v1` (frozen scanner)  
**Corpus B Exposure:** None (`0` Corpus B works read or sampled)

## Population & Reserve-First Frame Accounting

| Pool | Works | Role |
|---|---:|---|
| Eligible Corpus A (`C2_creation_extended`, P1–P4) | 11983 | Full Corpus A population |
| `A_discovery` (incl. 120 prior pilot/dev works) | 7190 | Scanner/vocabulary discovery + 20-poem development panel |
| `A_holdout` (strictly unseen pre-freeze) | 4793 | Independent WP2.3 audit frame + revalidation reserve |
| **WP2.3 Development Panel (`DEV-001`..`DEV-020`)** | **20** | Purposive calibration from non-prior-pilot `A_discovery` (5/period, 20 distinct authors) |
| **WP2.3 Core Audit (`AUD-001`..`AUD-096`)** | **96** | Stratified probability sample from unseen `A_holdout` (0 shortfalls, 41 distinct authors, max single-author share 11.5%) |
| **WP2.3 Delayed Blind Reread (`RRD-001`..`RRD-016`)** | **16** | Preselected from core audit (4/period: 2 clear, 1 ambiguous, 1 no_hit; ≥14-day delay; fresh opaque aliases) |
| **WP2.3 No-Hit Supplement (`NHS-001`..`NHS-044`)** | **44** | Preselected from remaining `A_holdout` no-hit (11/period → 60 total no-hit with core 16) |
| **Untouched Revalidation Reserve** | **4653** | Reserved unseen `A_holdout` pool for any post-change revalidation |

## Core 96-Poem Audit Stratum Inventory & Exact Design Weights (`A_holdout` Frame)

| Period | Stratum | `N_h` (Holdout) | `n_h` | Shortfall | Inclusion Prob (`n_h/N_h`) | Design Weight (`N_h/n_h`) |
|---|---|---:|---:|---:|---:|---:|
| `P1` | `clear` | 207 | 16 | 0 | 0.077295 | 12.94 |
| `P1` | `ambiguous` | 23 | 4 | 0 | 0.173913 | 5.75 |
| `P1` | `no_hit` | 369 | 4 | 0 | 0.010840 | 92.25 |
| `P2` | `clear` | 251 | 16 | 0 | 0.063745 | 15.69 |
| `P2` | `ambiguous` | 37 | 4 | 0 | 0.108108 | 9.25 |
| `P2` | `no_hit` | 830 | 4 | 0 | 0.004819 | 207.50 |
| `P3` | `clear` | 249 | 16 | 0 | 0.064257 | 15.56 |
| `P3` | `ambiguous` | 73 | 4 | 0 | 0.054795 | 18.25 |
| `P3` | `no_hit` | 1094 | 4 | 0 | 0.003656 | 273.50 |
| `P4` | `clear` | 309 | 16 | 0 | 0.051780 | 19.31 |
| `P4` | `ambiguous` | 79 | 4 | 0 | 0.050633 | 19.75 |
| `P4` | `no_hit` | 1272 | 4 | 0 | 0.003145 | 318.00 |

## Masking & Confidentiality Safeguard

- Private ID/metadata/stratum/weight maps are stored exclusively under `wp2/work/audit_private/` (gitignored; never served to the Reader Workbench or annotation LLMs).
- Masked `body_only` packets contain strictly `packet_version`, `round_id`, `case_alias`, `order`, `input_condition`, `poem_body`, `body_sha256`, `line_count`, and `char_count`.
