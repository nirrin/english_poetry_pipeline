# WP2.2 Performance & Scaling Report

**Generated:** 2026-12-31T19:58:19+00:00  
**Full Eligible Corpus A Frozen Scan (11983 poems):** 1.91s (6260.5 poems/s)

## CPU Scanner Worker Scaling Benchmarks (`A_discovery`, incl. longest poems)

| Bundle | Subset | Workers | Wall (s) | Poems/s | Words/s | Raw Hits | Retained | Suppressed | RSS (MB) | Determinism Hash |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `wp22_lexicon_v0_seed` | 100_poems | 1 | 0.6717 | 148.9 | 677350 | 755 | 539 | 216 | 622.1 | `b92b11aef65db177` |
| `wp22_lexicon_v0_seed` | 100_poems | 2 | 0.7458 | 134.1 | 610030 | 755 | 539 | 216 | 608.1 | `b92b11aef65db177` |
| `wp22_lexicon_v0_seed` | 100_poems | 4 | 0.7279 | 137.4 | 625046 | 755 | 539 | 216 | 607.9 | `b92b11aef65db177` |
| `wp22_lexicon_v0_seed` | 100_poems | 8 | 0.7721 | 129.5 | 589280 | 755 | 539 | 216 | 610.9 | `b92b11aef65db177` |
| `wp22_lexicon_v0_seed` | 1000_poems | 1 | 1.0537 | 949.1 | 706236 | 1524 | 1168 | 356 | 633.4 | `9c62d2f308bc6bfd` |
| `wp22_lexicon_v0_seed` | 1000_poems | 2 | 0.9653 | 1035.9 | 770861 | 1524 | 1168 | 356 | 624.1 | `9c62d2f308bc6bfd` |
| `wp22_lexicon_v0_seed` | 1000_poems | 4 | 0.7956 | 1256.9 | 935278 | 1524 | 1168 | 356 | 624.2 | `9c62d2f308bc6bfd` |
| `wp22_lexicon_v0_seed` | 1000_poems | 8 | 0.8127 | 1230.4 | 915593 | 1524 | 1168 | 356 | 627.3 | `9c62d2f308bc6bfd` |
| `wp22_lexicon_v1.0` | 100_poems | 1 | 0.8265 | 121.0 | 550529 | 1859 | 875 | 984 | 634.2 | `18d6afcf440a6e16` |
| `wp22_lexicon_v1.0` | 100_poems | 2 | 0.8803 | 113.6 | 516827 | 1859 | 875 | 984 | 618.5 | `18d6afcf440a6e16` |
| `wp22_lexicon_v1.0` | 100_poems | 4 | 0.9426 | 106.1 | 482681 | 1859 | 875 | 984 | 621.3 | `18d6afcf440a6e16` |
| `wp22_lexicon_v1.0` | 100_poems | 8 | 0.9488 | 105.4 | 479549 | 1859 | 875 | 984 | 624.4 | `18d6afcf440a6e16` |
| `wp22_lexicon_v1.0` | 1000_poems | 1 | 1.288 | 776.4 | 577747 | 3434 | 1810 | 1624 | 651.1 | `f35f9a92c0727e44` |
| `wp22_lexicon_v1.0` | 1000_poems | 2 | 1.1515 | 868.4 | 646232 | 3434 | 1810 | 1624 | 634.8 | `f35f9a92c0727e44` |
| `wp22_lexicon_v1.0` | 1000_poems | 4 | 1.0251 | 975.5 | 725918 | 3434 | 1810 | 1624 | 636.8 | `f35f9a92c0727e44` |
| `wp22_lexicon_v1.0` | 1000_poems | 8 | 1.0135 | 986.7 | 734197 | 3434 | 1810 | 1624 | 638.6 | `f35f9a92c0727e44` |

## Remote GPU LLM Benchmark (`qwen2.5:14b` Q4_K_M on 192.168.1.129)

| Task | Processed | Wall (s) | Mean (s/job) | p50 (s) | p95 (s) |
|---|---:|---:|---:|---:|---:|
| `CONTEXT` | 30 | 566.37 | 11.69 | 11.42 | 15.49 |
| `GENERATE` | 41 | 1081.54 | 26.35 | 26.21 | 27.94 |
| `TRIAGE` | 39 | 626.45 | 16.05 | 16.24 | 18.8 |
