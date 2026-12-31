# WP2.2.2 — Dictionary & Historical Source Parser QA Pilot

**Generated:** 2026-12-31T19:09:35+00:00  
**Probe terms (rare bird names + broad anchors):** `nightingale, mavis, throstle, cushat, eyas, wing, net, egg, cage, song`

| Source Family | Volumes / Files | Probes Found | Segmentation & Extraction Strategy |
|---|---:|---:|---|
| `GCIDE_0.54` | 36 | ['cage', 'cushat', 'egg', 'eyas', 'mavis', 'net', 'nightingale', 'song', 'throstle', 'wing']/10 | PASS — clean <p><ent><pos><def><source> markup; suitable for full structured parsing. |
| `IOC_15.1` | 25 | n/a (XML) | PASS — valid XML <species><english_name><latin_name>; modern-only leads, do not auto-activate full list. |
| `Newton_1893-1896` | 1 | 10/10 | PASS (headword + page-bounded extraction; dictionary body starts after ~120-page intro; inspect OCR against facsimile before citation) |
| `Swainson_1886` | 1 | 10/10 | PASS (structured provincial/folk sections with form-feed page markers; suitable for regional-name & folk-idiom extraction) |
| `Webster_1913_PG` | 11 | 10/10 | PASS (clean PG plain text; shared lineage with GCIDE — do not double-count) |
| `Wright_1898-1905` | 6 | 9/10 | CONDITIONAL (multi-column raw OCR; use targeted headword/concordance lookup rather than blind full-entry segmentation) |
| `Webster_1838` | 2 | 9/10 | CONDITIONAL (two-column 1838 OCR; use targeted lookup & concordance windows) |
| `Century_late_19th_century` | 9 | 10/10 | CONDITIONAL (multi-column raw OCR across 9 vols.; use targeted concordance windows) |
| `Brewer_historical` | 1 | 6/10 | CONDITIONAL (undated scan with 1901 accession mark; use targeted phrase/idiom concordance lookup) |
| `Farmer_Henley_1890-1904` | 7 | 8/10 | CONDITIONAL (raw OCR across 7 vols.; use targeted figurative/slang concordance lookup) |
| `Johnson_1755` | 1 | 8/10 | DEGRADED (heavy long-s and column OCR noise; targeted lookup only, never automated bulk segmentation) |

## Sample GCIDE Parsed Entries (Cross-Alphabet Verification)

- `CIDE.A` **0**: indicating the absence of any or all units under consideration; -- representing the number
- `CIDE.A` **1**: used of a single unit or thing; not two or more; -- representing the number one as an Arab
- `CIDE.A` **1-dodecanol**: An insoluble solid alcohol (C12H25OH) with an unbranched paraffin chain, used to make dete
- `CIDE.B` **B**: is the second letter of the English alphabet. (See Guide to Pronunciation, p, v, f, w, and
- `CIDE.B` **B-52**: A large long-range bomber airplane of the U. S. military aircraft fleet; B- stands for bom
- `CIDE.B` **Ba**: To kiss.
- `CIDE.C` **C**: C is the third letter of the English alphabet. It is from the Latin letter C, which in old
- `CIDE.C` **Ca**: the chemical symbol for calcium, the fifth most abundant element in the earth's crust, hav
- `CIDE.C` **Caaba**: The small and nearly cubical stone building, toward which all Muslims must pray.
- `CIDE.E` **E**: The fifth letter of the English alphabet.
- `CIDE.E` **E-**: A Latin prefix meaning out, out of, from; also, without. See Ex-.
- `CIDE.E` **Ea**: the Akkadian god of wisdom; son of Apsu and father of Marduk; counterpart of the Sumerian 
- `CIDE.F` **F**: F is the sixth letter of the English alphabet, and a nonvocal consonant. Its form and soun
- `CIDE.F` **Fa**: A syllable applied to the fourth tone of the diatonic scale in solmization.
- `CIDE.F` **fab**: extremely pleasing.
- `CIDE.L` **L**: L is the twelfth letter of the English alphabet, and a vocal consonant. It is usually call
- `CIDE.L` **L**: An extension at right angles to the length of a main building, giving to the ground plan a
- `CIDE.L` **L**: Having the general shape of the (capital) letter L; as, an L beam, or L-beam.
- `CIDE.M` **M**: M, the thirteenth letter of the English alphabet, is a vocal consonant, and from the manne
- `CIDE.M` **M**: A quadrat, the face or top of which is a perfect square; also, the size of such a square i
- `CIDE.M` **M-1**: A semiautomatic rifle which was standard issue to infantrymen in the United States Army in
- `CIDE.N` **N**: the fourteenth letter of English alphabet, is a vocal consonant, and, in allusion to its m
- `CIDE.N` **N**: A measure of space equal to half an M (or em); an en.
- `CIDE.N` **Na**: No, not. See No.

## Decision
- **Full structured entry parsing (P1):** GCIDE 0.54, IOC World Bird List 15.1, Newton (1896) dictionary section, Swainson (1886) provincial/folk entries.
- **Targeted concordance-window mining (P2 & lineage companion):** Wright EDD, Webster 1838, Century vols. 1–9, Brewer, Farmer & Henley, Webster 1913 PG (de-duplicated against GCIDE), and targeted Johnson 1755 lookup. Failure to extract from degraded OCR is never treated as absence from the historical dictionary.
