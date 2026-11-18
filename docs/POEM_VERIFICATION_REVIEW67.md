# Step 1 source-integrity continuation — Review 67

This continuation uses **one source reviewer** and one thread for each full-corpus audit. Each registry update is followed by a fresh 150-book audit before the next integration.

## Validated corpus revisions

| Revision | Source occurrences | Canonical identities | Checked boundaries | Source-supported | Remaining cases |
| --- | ---: | ---: | ---: | ---: | ---: |
| 59 | 8,782 | 8,764 | 4,937 | 7,474 | 1,290 |
| 60 | 8,782 | 8,764 | 4,938 | 7,475 | 1,289 |
| 61 | 8,780 | 8,762 | 5,013 | 7,485 | 1,277 |
| 63 | 8,792 | 8,774 | 5,062 | 7,504 | 1,270 |
| 64 | 8,794 | 8,776 | 5,062 | 7,504 | 1,272 |
| 65 | 8,794 | 8,776 | 5,062 | 7,504 | 1,272 |
| 66 | 8,797 | 8,779 | 5,094 | 7,536 | 1,243 |
| 67 | 8,797 | 8,779 | 5,094 | 7,536 | 1,243 |

Each validated revision reconstructs all model texts and source/model maps; the 8,555 legacy records remain accounted for, seven baseline artifacts remain unchanged, and no candidate is marked analysis-ready. The audit validates source linkage, not independent poem completeness, authorship, or dates. Validation records continue to show zero independent human reviews and zero date certifications. Existing suite evidence records 138 passing tests; it was not rerun for each source audit.

## Source reviews integrated

- **PG1567, Review 59:** 24 Eliot poems. Four replacement-footnote lines are excluded from model text; two unavailable Greek passages remain explicit inline placeholders. One prepared-source/HTML wording discrepancy remains a hold. The profile and in-work apparatus are preserved separately.
- **PG1719, Review 60:** *The Ballad of the White Horse* is represented as one work with nine nested sections. The prose preface is excluded. All 2,747 nonblank lines are accounted for.
- **PG1321, PG1381, and PG1382, Review 61:** Accepted source profiles were integrated after technical preflight. The three dossiers account for 166 poem units.
- **PG1247, Review 63:** A versioned correction moves *Dirge*'s end to line 1480 and excludes the `SONNETS` heading at 1485. The other 48 works are preserved.
- **PG1034, Review 64:** The sealed adapter separates “Strange Meeting” (157–203) from its linked fragments (212–229 and 234). Editorial lines 206–207 and variant labels are excluded. Both linked fragments remain explicitly incomplete.
- **PG12241, Review 65:** 166 units and 2,033 nonblank source lines are mapped, including 169 exact printed markers. All 77 frozen queue observations and all 166 independent-completeness questions remain held.
- **PG33902, Review 66:** 32 poems and 1,015 nonblank lines are mapped. Eight source/HTML spelling or diacritic differences across four poems remain explicit holds; the text was not normalized.
- **PG3168, Review 67:** 97 units and 3,185 nonblank lines are accounted for. Three inline footnote references are mapped. Acceptance reports heading intervals and endings, but no full-body text comparison; the integration record explicitly leaves those comparisons unverified. Translation/imitation flags and the Sapphic Fragment hold are preserved.

The source review and acceptance dossiers, integration manifests, one-thread audit outputs, and reconstruction validation reports are under the corresponding `data/runs/reviewNN-*` directories. PG1034's adapter integration is recorded in `data/runs/review64-integration-pg1034-adapter/`.

## Current queue and remaining gates

PG8824 is not integrated as poem observations. Review 68 mapped source blocks and found intervals that may combine headings, contents entries, or multiple poems. A versioned correction is underway to split only clear literary units and hold ambiguous blocks outside modeling. The most recently frozen broad repair queue still contains unresolved source cases; source reviews preserve queue cases as holds unless the available source evidence can resolve them.

The project remains blocked from corrected-corpus model refitting and historical release until unresolved completeness/date evidence and the independent thematic-versus-motif evaluation are addressed. No taxonomy or historical prevalence result is certified by this source-integrity work.
