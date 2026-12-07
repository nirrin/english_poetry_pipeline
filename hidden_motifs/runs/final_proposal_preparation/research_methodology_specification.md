# Research methodology specification (design only)

## Workflow

```mermaid
flowchart TD
 A[Freeze corpus, source/version metadata, hashes and lexicon] --> B[Independent lexical and semantic candidate streams]
 B --> C[Deduplicate by poem × family; preserve occurrence spans and sampling probabilities]
 C --> D[Select probability-sampled candidates, overlaps and missed-by-all controls]
 D --> E[Stage A: evidence spans with canonical offsets and IDs]
 E --> F[Deterministic text, quote, hash, segment and schema checks]
 F --> G[Stage B: full-poem contextual presence, extent, themes, functions and relations]
 G --> H[Independent blind human pilot; lock labels before joining model outputs]
 H --> I[Author-held-out validation and matched-coverage model comparison]
 I --> J[Localization and historical estimands on eligible dated populations]
 J --> K[Select representative, transition and counterexample poems for close reading]
 K --> L[Reconcile patterns with readings; report uncertainty and alternatives]
```

## Dataset flow and evidence

| Input | Unit/known coverage | Operation | Planned output |
|---|---|---|---|
| Canonical poetry texts | 12,123 records; 89 author labels; metadata/source-frame documentation incomplete | Freeze IDs, exact text hashes, source and text-version fields; reconstruct eligibility and dedup logic before sampling | versioned corpus eligibility table |
| Lexical retrieval | 989 bell; 3,747 flowers/gardens; 4,440 seasonal candidate poem-family cases | Keep direct and ambiguous vocabulary tiers/versioned; preserve occurrence offsets; separate botanical flower core/garden setting prospectively | occurrence ledger and poem-family candidate table |
| Independent semantic retrieval | Future research task; not completed in preflight | Freeze model/query version and candidate budget without motif-label leakage; sample candidate union and missed-by-all cases | retrieval flags, candidate inclusion probabilities |
| Two-Tier primary / hard HDBSCAN | existing assignment streams | compare their distinct dominant categories/stages against independent reference cases | model-specific assignment overlap/detection table |
| Centroid cosine affinities | raw, max/mean/weighted mean and background-adjusted outputs | freeze transforms on development authors; thresholds for matched coverage; keep scales as affinities | matched-coverage comparison; no posterior claim |
| D-ETM | 9,543/12,123 profiles (78.7%) | matched subset; report missingness by family/author/period; inspect topic trajectories and label stability | subset coverage and time-specific topic context |
| Analysis segmentation | 103,830 exact-offset blocks | compute hit segments, segment/word coverage, density, recurrence; isolate single-segment cases; sensitivity to segmentation and lexicon | localization table by family, length, form, author, period |
| Model chunks | 91,235 upstream chunks; 77,484 exactly mapped, 13,751 unmapped | use local comparison only after mapping verified; otherwise state mismatch or omit | mapped chunk-to-evidence table |
| Stage A/Stage B contextual annotation | 160-case stratified development set; active 002 labels are provisional | future Stage B targeted reconsideration for 14 cases is optional research work; preserve original/002 revision lineage; never substitute recovered quote for interpretation | versioned annotation and claim-specific evidence links |
| Human validation | existing 24-case blind packet, 0/24 complete | first research task; blind independent reader, locked key, second reader overlap if feasible | pilot disagreement/usability report; later author-held-out reference set |
| Date/version sources | 24/33 audited unique poems unknown confidence | source first publication of relevant version; track composition, collection and operational year separately | date provenance/eligibility table and interval sensitivity |

## Retrieval and sampling

Candidate generation remains separate from contextual judgment. Freeze term lists, direct/ambiguous tiers, semantic retrieval version, family definitions, text hashes, offsets and source-version rules. Keep independent stream flags and unions; a poem in two families remains two poem-family cases, but its text is one underlying work. For estimating corpus coverage, draw missed-by-all controls with known inclusion probabilities. Separate authors between development and evaluation to limit author leakage. The existing 160-case stratified sample and 24-case blind packet are not held-out accuracy samples.

## Evidence and contextual analysis

Stage A identifies exact occurrence candidates and evidence IDs. Stage B sees the complete poem and verified passages without model scores, assignments, date, stratum or expected hypothesis. Validate JSON structure and enum compatibility; check evidence ID membership, source text hash, segment ID, bounds and canonical slice. Whitespace-only matches can be recovered only by re-extracting the canonical source substring at unique offsets. Unresolved quotes are quarantined. For long poems, document a chunking/context strategy; failed output is missing, not Absent. Store original and repaired model versions and distinguish passage authenticity from motif relevance/function support.

Presence, extent, themes, functions, relation type, alternatives and confidence remain separate fields. Preserve independent themes even when motif presence is Absent. Function evidence must include supporting occurrence/context roles; a context-only or counterevidence span does not establish presence.

## Localization

Use the exact-offset analysis segmentation (103,830 blocks) and state that it differs from the upstream 91,235 modeling chunks. Report the number/proportion of segments with a family occurrence, word-normalized occurrence density, recurrence across separate segments, and continuous numeric coverage. Keep single-segment poems separate; their segment fraction is mechanically 1 and cannot establish pervasive extent. Interpretive extent is assigned from passages and whole-poem context, not solely a ratio. Control comparisons for word count, segment count, author, reliable poetic form/genre, ambiguity, and lexicon breadth. The max-minus-weighted-mean affinity difference is a diagnostic for score concentration, not direct textual proof. Compare local model scores only on source-mapped model chunks or a separately validated reconstruction.

## Existing model signals

- **Two-Tier primary assignment / hard HDBSCAN:** distinct dominant categories or stages; evaluate separately.
- **Centroid cosine affinities:** continuous similarities, not normalized probabilities. Raw, max/weighted-mean pooling and background-adjusted variants are alternative measurement choices. Learn any transform on development authors and evaluate at matched coverage and review cost.
- **D-ETM:** dynamic thematic context from a model whose topics vary over time. It is not a concrete motif detector. Use common poems only, report missingness by author/period/family, never fill absent profiles with zeros, and inspect semantic topic continuity instead of assuming stable labels.

## Literary close reading

Define whether each function/link label applies to a motif occurrence or poem-family case; preserve the occurrence-level evidence and aggregate without double-counting poems. Select examples across recurrent patterns, apparent transitions, ambiguous/non-motif controls, and counterexamples. Include multiple plausible readings when warranted. Use corpus patterns to select passages; use contextual interpretation to qualify or revise the quantitative categories.
