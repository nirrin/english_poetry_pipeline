# WP2.2 Multi-Method Discovery & Saturation Report

**Generated:** 2026-12-31T19:58:19+00:00  

## Method-by-Method Discovery Yields

| Method | Raw / Extracted Records | Unique Candidate Forms | Active Senses Supported |
|---|---:|---:|---:|
| **P0 Seed (`motif_expansion_lexicon.json`)** | 36 | 36 | 59 |
| **Method A (Historical Dictionaries + IOC 15.1)** | 23260 | 21174 | 2061 |
| **Method B (Offline WordNet 3.0)** | 2095 | 1934 | 1339 |
| **Method C (Remote Qwen2.5-14B GENERATE/TRIAGE/CONTEXT)** | 504 gen / 240 triaged / 31 ctx | — | 115 |
| **Method D (`A_discovery` Collocations + spaCy + Word2Vec/FastText)** | 920 colloc / 1855 emb / 66 dep | 529 phrases | 116 |

## Governed Lexicon Composition (`wp22_lexicon_v1.0`)

- **Active senses:** 2611 (357 observed in `A_discovery`)
- **Active variants / rules:** 7378 variants / 7378 rules (4264 clear, 3114 weak)
- **Provisional (parked) / Rejected candidates:** 19321 / 341
- **By association class:** `{'A': 2194, 'B': 319, 'C': 39, 'D': 36, 'E': 23}`
- **By historical status:** `{'historically_documented': 1777, 'modern_only_evidence': 822, 'unverified': 12}`
- **By matching policy:** `{'context_required': 135, 'phrase_only': 1182, 'standalone_strong': 452, 'standalone_weak': 842}`

## Coverage Lift (`A_discovery`: v0 Seed vs. Frozen v1) & Unseen `A_holdout` Strata

- **`A_discovery` v0 seed (7,190 poems):** `{'ambiguous': 239, 'clear': 1383, 'no_hit': 5568}`
- **`A_discovery` frozen v1 (7,190 poems):** `{'ambiguous': 332, 'clear': 1536, 'no_hit': 5322}`
- **Unseen `A_holdout` frozen v1 (4,793 poems — WP2.3 Audit Frame):** `{'ambiguous': 212, 'clear': 1016, 'no_hit': 3565}`

## WP2.3 Audit-Frame Feasibility Check (`A_holdout` per Period vs. 16 clear / 4 ambiguous / 4 no_hit Needed)

| Period | Holdout Clear | Holdout Ambiguous | Holdout No-Hit | Audit Cell Feasibility |
|---|---:|---:|---:|---|
| `P1` | 207 | 23 | 369 | PASS (ample reserve) |
| `P2` | 251 | 37 | 830 | PASS (ample reserve) |
| `P3` | 249 | 73 | 1094 | PASS (ample reserve) |
| `P4` | 309 | 79 | 1272 | PASS (ample reserve) |
