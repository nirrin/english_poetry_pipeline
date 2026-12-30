# WP1.5 — Chronology & Date Sensitivity Report (`wp1_v1`)

**Primary analysis chronology (per explicit user protocol decision, 2026-12-30):** `C2_creation_extended` (extended creation-oriented chronology, retaining clearly flagged death-capped and provisional working proxies).
Both `C1_creation_working` (strict, excluding death-only/weak proxies) and `C2_creation_extended` (primary), together with all five diagnostic/baseline scenarios, are preserved in `date_assignments.parquet`.

- **Canonical works:** 23,942
- **Historical event evidence rows (`date_evidence.csv`):** 103,881
- **Unmatched `need_verification_revised.csv` keys:** 0 (saved to `wp1/work/date_review_unmatched.csv`)
- **Known posthumous publications:** 3,374
- **Records with `death_capped_year` populated:** 3,374
- **Date conflicts flagged (`conflict_flag=True`):** 3

## 1. Scenario Coverage & Period Distribution (All Canonical Works)

| Scenario | Eligible (In-Window) | % of Corpus | P1 (1798–1839) | P2 (1840–1869) | P3 (1870–1899) | P4 (1900–1929) | Out of Window | Undated / Unassigned |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `C2_creation_extended` | 23,942 | 100.0% | 4,402 | 7,177 | 6,731 | 5,632 | 0 | 0 |
| `C1_creation_working` | 21,531 | 89.9% | 4,101 | 6,314 | 6,153 | 4,963 | 0 | 2,411 |
| `C3_composition_only` | 2,903 | 12.1% | 530 | 1,536 | 782 | 55 | 0 | 21,039 |
| `P1_pub_working` | 23,198 | 96.9% | 4,511 | 5,774 | 6,701 | 6,212 | 744 | 0 |
| `P2_pub_verified` | 1,827 | 7.6% | 395 | 208 | 664 | 560 | 744 | 21,371 |
| `L1_audited_baseline` | 21,107 | 88.2% | 3,507 | 5,262 | 6,877 | 5,461 | 2 | 2,833 |
| `L0_legacy_baseline` | 21,109 | 88.2% | 3,525 | 5,318 | 6,796 | 5,470 | 0 | 2,833 |

## 2. Primary (`C2_creation_extended`) vs. Strict (`C1_creation_working`) Basis Breakdown

| Date Basis | C2 Count | C2 % | C1 Count | C1 % |
|---|---:|---:|---:|---:|
| `lifetime_source_edition` | 12,831 | 53.59% | 12,831 | 53.59% |
| `lifetime_collection_appearance` | 4,800 | 20.05% | 4,800 | 20.05% |
| `composition` | 2,903 | 12.13% | 2,903 | 12.13% |
| `death_capped_proxy` | 1,425 | 5.95% | 0 | 0.00% |
| `lifetime_first_publication` | 997 | 4.16% | 997 | 4.16% |
| `ambiguous_source_edition_proxy` | 894 | 3.73% | 0 | 0.00% |
| `proxy:author_work_publication_proxy` | 92 | 0.38% | 0 | 0.00% |
| `unassigned_proxy_or_posthumous_only` | 0 | 0.00% | 2,411 | 10.07% |

## 3. Period Transition Matrix: `C2_creation_extended` (rows) → `P1_pub_working` (columns)

| C2_creation_extended   |   P1 |   P2 |   P3 |   P4 |   out_of_window |
|:-----------------------|-----:|-----:|-----:|-----:|----------------:|
| P1                     | 4268 |    9 |  108 |   15 |               2 |
| P2                     |  213 | 5763 |  440 |  261 |             500 |
| P3                     |   30 |    2 | 6153 |  304 |             242 |
| P4                     |    0 |    0 |    0 | 5632 |               0 |

## 4. Period Transition Matrix: `L1_audited_baseline` (rows) → `C2_creation_extended` (columns)

| L1_audited_baseline        |   P1 |   P2 |   P3 |   P4 |
|:---------------------------|-----:|-----:|-----:|-----:|
| P1                         | 3191 |  306 |   10 |    0 |
| P2                         |   21 | 4884 |  357 |    0 |
| P3                         |    2 |  368 | 6163 |  344 |
| P4                         |    0 |    1 |  177 | 5283 |
| out_of_window              |    2 |    0 |    0 |    0 |
| undated_or_one_sided_bound | 1186 | 1618 |   24 |    5 |

## 5. Key Author Chronology Spotlight

| Author | N Works | C2 Eligible (P1/P2/P3/P4) | C1 Eligible | P1 Pub Eligible (Out-of-Window) | Posthumous | Death-Capped in C2 |
|---|---:|---|---:|---|---:|---:|
| Emily Dickinson | 1,774 | 1,774 (0/1276/498/0) | 1,774 | 1,032 (742 OOW) | 1,458 | 0 |
| Gerard Manley Hopkins | 71 | 71 (0/0/71/0) | 71 | 71 (0 OOW) | 71 | 0 |
| Walt Whitman | 383 | 383 (0/212/171/0) | 383 | 383 (0 OOW) | 0 | 0 |
| Felicia Hemans | 678 | 678 (678/0/0/0) | 650 | 678 (0 OOW) | 9 | 9 |
| Thomas Moore | 916 | 916 (763/153/0/0) | 914 | 916 (0 OOW) | 0 | 0 |
| Robert Louis Stevenson | 333 | 333 (0/1/332/0) | 160 | 333 (0 OOW) | 184 | 173 |
| Edward Lear | 338 | 338 (0/112/226/0) | 338 | 338 (0 OOW) | 0 | 0 |
| Thomas Hood | 170 | 170 (90/80/0/0) | 92 | 170 (0 OOW) | 0 | 0 |
