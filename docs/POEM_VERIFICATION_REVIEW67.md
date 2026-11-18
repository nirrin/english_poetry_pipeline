# Step 1 source-integrity continuation — Review 67

Full-corpus audits use one thread, and each registry update is followed by a fresh 150-book audit before the next integration. Queue-binding work currently uses **two workers** at the user's direction; the two reviews write isolated dossiers and do not edit shared registries.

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
| 68 | 8,794 | 8,776 | 5,130 | 7,561 | 1,215 |
| 69 | 8,778 | 8,760 | 5,165 | 7,573 | 1,187 |
| 70 | 8,778 | 8,760 | 5,192 | 7,600 | 1,160 |
| 71 | 8,785 | 8,767 | 5,251 | 7,633 | 1,134 |
| 72 | 8,830 | 8,812 | 5,298 | 7,678 | 1,134 |
| 73 | 8,822 | 8,804 | 5,321 | 7,687 | 1,117 |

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
- **PG8824, Review 68 correction v1:** 36 clearly titled candidate works are integrated. Ten untitled or incipit-only spans remain typed as boundary-review holds and are excluded from modeling; the 28 frozen queue observations remain unresolved. *The Ode* ends at line 2796, with the following notes excluded. All 2,317 nonblank lines are accounted for.
- **PG70516, Review 69:** 35 works and 1,376 nonblank lines are mapped. Two editorial footnotes and both inline markers are exact v3 exclusions. Acceptance checks heading intervals and endings but does not report exact full-body text comparisons; the integration record preserves that limitation. All 28 frozen queue observations remain unresolved.
- **PG40200, Review 70:** 27 contents-listed poems and 883 nonblank lines are mapped. The legacy parser's merged works and split envoi are corrected. Publisher notice, contextual prose, two footnotes, and translation credits are excluded. The 27 frozen queue observations remain unresolved; exact full-body comparison is recorded separately from title-to-next-title interval checks.
- **PG69866, Review 71:** 59 poems across nine sections and all 1,487 source lines are mapped. Ten legacy spans that swallowed later works or section headings are corrected. All 59 v3 maps and same-edition full-body/ending checks pass; 26 frozen queue observations remain unresolved.
- **PG22403, Review 72:** 72 numbered verse units and all 4,438 lines are mapped. Items 73–74 are in editorial notes only and are not modeled. The five units whose accepted maps preserve all source line breaks use an explicit identity-preserving transform; composite/fragment units remain `review_required`. All 25 frozen queue observations remain unresolved.
- **PG22650, Review 73:** 30 contents-listed works and all 5,559 source lines are mapped with exact identity-preserving transforms. Same-edition checks match 23/30 full bodies and 28/30 endings; seven text differences (including two ending discrepancies) remain held as `review_required`. All 24 frozen queue observations remain unresolved. The fresh one-thread corpus audit validated 8,822 source reconstructions and 8,804 canonical identities; zero records are analysis-ready.

The source review and acceptance dossiers, integration manifests, one-thread audit outputs, and reconstruction validation reports are under the corresponding `data/runs/reviewNN-*` directories. PG1034's adapter integration is recorded in `data/runs/review64-integration-pg1034-adapter/`.

## Current queue and remaining gates

PG22403 and PG2679 are the two active queue-binding reviews. PG12241's Review77 queue-binding replay reused its sealed Review64 evidence: all 166 source spans, v3 reconstructions, offsets, full HTML body and ending checks, and its complete line partition passed. Both revision 73 queues preserve the same 77 observations verbatim; none were resolved, and all 166 completeness holds remain. PG15652's Review76 queue-binding replay reused its sealed Review31 evidence: all 171 source spans, v3 reconstructions, offsets, and source partition passed. It preserved all 82 revision 73 queue rows and all 82 final-audit rows without resolving or editing any registry entry; six text differences, eight completeness holds, and the joint-song authorship hold remain. PG66785's Review75 queue-binding replay reused its sealed Review21 source dossier: all 678 source spans, v3 reconstructions, same-edition body checks, and the 76,386-line source partition passed. It preserved all 186 revision 73 queue rows (185 `REVIEW_REQUIRED`, one `STRUCTURALLY_CORROBORATED`) and all 185 final-audit rows without resolving or editing any registry entry; three existing fragment-completeness holds remain. PG4800's Review74 replay reused its sealed Review21 source dossier: all 302 source spans, reconstructions, offsets, interval checks, and line partition passed. It preserved all 276 revision 73 queue rows (274 `REVIEW_REQUIRED`, one `UNRESOLVED`, one `STRUCTURALLY_CORROBORATED`) without resolving or editing any registry entry. PG22650 is integrated with seven source/HTML discrepancy holds and 24 unresolved frozen queue observations. The broader repair queue remains unresolved; reviews preserve queue cases as holds unless source evidence resolves them.

The project remains blocked from corrected-corpus model refitting and historical release until unresolved completeness/date evidence and the independent thematic-versus-motif evaluation are addressed. No taxonomy or historical prevalence result is certified by this source-integrity work.
