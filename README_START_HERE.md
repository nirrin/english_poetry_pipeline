> Historical detailed guide: consult [README.md](README.md) for the supported v0.6 workflow. Automatic parser output is now unverified; strict provenance/completeness and independent thematic-evidence gates supersede older certification and validation claims below.

# English Poetry 1798–1929: reproducible corpus construction and canonical poem deduplication

**Status:** executable **workflow and code**, not a claim that 100/150 books have been downloaded or that their poems have already been independently certified. Book manifests are candidates and contain unresolved edition/date checks. Human verification is intentionally required to produce publication-date-qualified analytical data.

**Goal:** produce corpus A (100 canonical Gutenberg source books), corpus B (150 source books, including A), and poem-level tables with **one observation per verified canonical poem per analysis corpus**. Optionally draw a 5,000-poem reproducible sample from B and fit BERTopic.

**Primary output:** `analysis_ready_B.csv`, not a list of Gutenberg volumes. A row represents a chosen **complete textual witness** of a single canonical poem, with other Gutenberg occurrences retained in `poem_occurrences_all.csv`.

## 0. Setup

Requirements: Python 3.10+, sufficient local storage, internet access to obtain the source files through an access method permitted by Project Gutenberg, and a spreadsheet editor or text editor for verifying boundaries and bibliographic records. Use a reproducible virtual environment.

```bash
cd english_poetry_pipeline
python -m venv .venv
source .venv/bin/activate             # macOS/Linux; on Windows use .venv\\Scripts\\activate
python -m pip install -r requirements-base.txt
mkdir -p data/raw data/prepared data/dedup data/sample data/topics
```

Before using real data, run the synthetic, offline smoke test:

```bash
python tests/run_smoke.py
```

The test poems and books are **invented fixtures** used only to check processing behavior. The MinHash and BERTopic stages require optional installed dependencies and have not been run on the real 150-source collection in this environment.

The two source lists are in `manifests/corpus_A_canonical_100.csv` and `manifests/corpus_B_broad_150.csv`. Read their `selection_status`, `source_type`, `date_confidence`, and `curation_note` columns. A book ID is **not** a poem ID.

```bash
python scripts/08_audit.py \
  --corpus-a manifests/corpus_A_canonical_100.csv \
  --corpus-b manifests/corpus_B_broad_150.csv
```

Expected manifest-level counts: A=100 distinct Gutenberg IDs; B=150 distinct IDs; A is contained in B. These counts do **not** establish eligibility of every constituent poem.

## 1. Download all 150 Gutenberg texts (book level)

Consult Gutenberg's **official robot-access policy before automated retrieval**: https://www.gutenberg.org/policy/robot_access.html . It distinguishes human-facing pages from the catalog and permitted retrieval/mirroring methods. For a large ongoing collection, prefer an authorized mirror or official harvest; if an individual-text download method is permitted in your setting, use a slow rate and do not bypass access controls. The included `01_download.py` is a rate-limited demonstration downloader using direct text-file locations, not a claim that bulk website crawling is authorized.

```bash
python scripts/01_download.py \
  --manifest manifests/corpus_B_broad_150.csv \
  --output data/raw \
  --delay 2.0 --acknowledge-policy
```

It tries common `.txt` source locations and logs HTTP errors, size, URL, timestamp and SHA-256 in `data/raw/download_log.jsonl`. Verify failures manually and **do not** silently substitute a different Gutenberg book. Download B **once**; do not redownload A because it is included in B.

Archive the exact downloaded bytes, download timestamp, original URL, file hash, filename, and any alternative HTML/EPUB file selected because plain text lacked trustworthy headings. Gutenberg generated files may change over time; hashes make the run traceable. Prefer formats that preserve semantic headings (HTML/EPUB) when plain-text segmentation is ambiguous; the example scripts here parse plain text. Do not rename publisher or digitizer years as historical print-publication dates.

## 2. Strip Gutenberg boilerplate, preserve verse formatting

```bash
python scripts/02_prepare.py --raw data/raw --out data/prepared
```

Outputs:

- `data/prepared/bodies/pg<ID>.txt`: source text with the standard `*** START/END ... PROJECT GUTENBERG EBOOK` wrapper removed.
- `data/prepared/numbered/pg<ID>.txt`: same file with stable **one-indexed** line numbers, for review.
- `data/prepared/heading_candidates.csv`: **unverified suggestions**, NOT extracted poems.
- `data/prepared/preparation_audit.csv`: failed header/footer detection, encoding, text/line counts.

**Important:** Gutenberg's start/end markers do not remove all prefatory essays, titles, tables of contents, index entries, annotations, editorial notes, advertisements, or plays. The entire body is still provisional until reviewed. If the boilerplate markers are missing or ambiguous, the script quarantines that text rather than guessing.

Do not discard original line breaks, stanza spacing, case, punctuation, em dashes, or contractions in source text. Keep raw and prepared files immutable after a reviewed span is recorded; if corrected, version the extraction and revalidate line numbers.

## 3. Identify actual poem boundaries (human-in-the-loop, source-specific)

There is **no reliable one-size-fits-all rule** for every nineteenth-century poetry collection. A blank line can mark a stanza, a Roman numeral can mark a stanza or a new poem, and a title can also be a section heading. `02_prepare.py` creates candidate headings for triage, not automatic splits.

Open `data/prepared/numbered/pg<ID>.txt` and the relevant Gutenberg HTML/EPUB or scanned edition where needed. For each poem record its exact start and end **body** line numbers and its poet. Annotate a copy of `templates/poem_spans_reviewed_template.csv`. Every row is one **poem occurrence in one source**. Fill:

`pg_id,start_line,end_line,poem_title,poet,author_id,country,composition_year,sequence_id,source_type,boundary_verified,is_complete,genre,is_translation,first_publication_year,date_verified,source_edition_year,date_evidence,reviewer,boundary_notes`

To accelerate review, automatically draft **unverified** line spans from the candidate headings:

```bash
python scripts/02b_draft_spans.py \
  --prepared data/prepared \
  --manifest manifests/corpus_B_broad_150.csv \
  --out data/poem_spans_reviewed.csv
```

This convenience step only proposes text between headings. It can include tables of contents, prefaces, unrelated poems, chapter headings, and incomplete poems. **Every single draft begins `boundary_verified=false` and `is_complete=false`**, so nothing reaches the analysis until you check and approve it. For sources with no detected heading it proposes the whole body, also unverified. Use it as an annotation starting point, not a trusted automatic poem extractor.

### Boundary rules

1. A **short lyric** with multiple stanzas = **one poem**, not one document per stanza.
2. A **book-length narrative poem**, e.g. *Endymion*, *The Lady of the Lake*, *The Waste Land* = normally **one work** for the whole poem. If analyzing books/cantos internally, create a separate segmentation level `work -> section`, but do not mix canto observations into the poem-level corpus. Verify whether multipart titles actually contain separate independent poems.
3. A **poetic sequence**, e.g. *Hugh Selwyn Mauberley* or sonnet cycles = preserve **sequence_id** and each component where independently identified. Define and use a single written policy for whether the complete cycle or its constituent poems are analytical documents. Avoid counting both levels together.
4. Poems lacking a printed title can be titled by incipit, flagged `title_source=incipit`; do not conflate similar or generic titles.
5. Exclude contents lists, repeated headers, explanatory notes, page numbers, editorial introductions, verse drama if the research excludes drama, translations, non-English material, and incomplete excerpts **or flag for review rather than pretending completeness**.
6. In jointly authored books (notably *Lyrical Ballads*), use the **actual poet** for each poem, not the book-level multi-author string.
7. Mark `boundary_verified=true` only after seeing the **full poem**, including the last line. `is_complete=true` means a complete work, not an isolated quotation.
8. A chapter-like heading, all-uppercase text, an isolated numeral, or large white space is **not sufficient** to certify a boundary.
9. If the original Gutenberg plain text is too ambiguous, use its HTML/EPUB edition structure or a checked source facsimile to define spans; never invent missing boundaries.
10. The provided extractor expects non-overlapping selected spans. Nested section records belong to a separate section table, not overlapping poem spans.

### Assisted search for an independent edition

`scripts/27_external_edition_assist.py` reduces repeated catalog searching and
text comparison. It searches Internet Archive's public metadata API for a
candidate scan/transcription using the book title and author in the corpus
manifest. Search results are discovery leads only: inspect the edition, date,
author attribution, and scan/OCR quality before treating any result as a witness.
The script does not download candidate books automatically.

```bash
python scripts/27_external_edition_assist.py discover \
  --pg-id 5720 \
  --out data/runs/external-edition-discovery/pg5720.json
```

Review the candidate list, then download OCR for a selected Internet Archive
item. This saves the source text and a provenance sidecar with its identifier,
download URL, metadata, retrieval time, and SHA-256:

```bash
python scripts/27_external_edition_assist.py download \
  --identifier SELECTED_ARCHIVE_IDENTIFIER \
  --out data/external_witnesses/pg5720_scan_ocr.txt
```

Then compare all reviewed spans for that source book in one pass:

```bash
python scripts/27_external_edition_assist.py compare \
  --pg-id 5720 \
  --witness data/external_witnesses/pg5720_scan_ocr.txt \
  --out data/runs/external-edition-comparison/pg5720.json
```

The comparison report records the witness SHA-256 and exact normalized token
anchors near poem starts and endings. Missing anchors and wording/edition
differences become review leads. Exact matches are not proof of a correct
boundary: repeated lines, OCR errors, excerpts, and edition variants require
checking the surrounding witness pages or scan. Reports never edit poem spans,
registries, or review queues. Cache and cite the candidate catalog record, item
identifier, scan page/URL, retrieval date, and witness hash in the final review
dossier.

Publication years are **poem-level first publication**, not the year of the Gutenberg eBook or a twentieth-century collected edition. Blank is appropriate when unknown. Mark translation status explicitly as `false` only after checking original language; unknown translation status is ineligible. Set `date_verified=true` only when supported by evidence (bibliography, first-edition table of contents, editorial apparatus, a first publication reference). Record `date_evidence` and `source_edition_year` separately.

### Example span row (illustrative only; line numbers must be checked against your local files)

```csv
pg_id,start_line,end_line,poem_title,poet,author_id,country,composition_year,sequence_id,source_type,boundary_verified,is_complete,genre,is_translation,first_publication_year,date_verified,source_edition_year,date_evidence,reviewer,boundary_notes
9622,100,121,EXAMPLE TITLE,William Wordsworth,wordsworth_william,England,,,poetry_collection,false,false,poetry,false,,false,,,reviewer,REPLACE WITH VERIFIED REAL SPAN
```

**Never paste these invented line numbers into a production verified annotation.**

## 4. Extract and validate poems

```bash
python scripts/03_extract.py \
  --bodies data/prepared/bodies \
  --spans data/poem_spans_reviewed.csv \
  --out data/extracted_poems.csv
```

The extractor ignores unapproved draft rows and refuses invalid or overlapping approved spans. Each `occurrence_id` contains the Gutenberg ID and its source line span. The output preserves `poem_text` **with original lineation** and includes evidence, verification flags and a raw SHA-256. An occurrence is a **witness**, not automatically a unique work.

Carry an extraction audit: number of books downloaded; preparation successes; how many remain unsegmented; poems reviewed; notes/translations excluded; books with multiple authors; long poem/sequence cases; and extracted text coverage. If a poet/date/genre cannot be confirmed, quarantine it for the date-sensitive analytic corpus rather than guessing.

## 5. Identity: keep raw, analysis and matching text separate

For each occurrence preserve these separate representations:

- **Raw original**: original Gutenberg bytes and the corresponding exact extracted verse with line breaks, punctuation and historical orthography; immutable archive.
- **Analysis text**: exclude page headers, editorial intrusions and print artifacts; preserve words, case if possible, punctuation and verse breaks. This, not dedup normalized text, enters embeddings/BERTopic.
- **Strict matching normalization**: Unicode NFKC, case folding, punctuation-to-spaces and repeated-space collapse, used for SHA-256 matching. Normalize curly apostrophes and em-dashes consistently. Do not remove stopwords or reorder lines.
- **Optional tolerant matching channel**: normalize some unambiguous poetic contractions (`o'er -> over`, `ne'er -> never`, `e'er -> ever`) for **candidate retrieval only**, with original versions always retained. Evaluate the dictionary; `thou -> you`, `doth -> does`, `hast -> have`, `art -> are`, etc. are **not recommended** for the principal matching or analysis text: they change grammar, nuance, and historical signal and can conflate distinct poems.

Store matching normalization policy/version in the run metadata. Even two texts with the same strict normalized SHA-256 can differ meaningfully in typography or lineation; preserve the separate raw-text version hash.

## 6. Exact and fuzzy duplicate candidate retrieval

First, the canonicalizer will merge verified **same-author exact strict-normalized texts**. For broader, recall-oriented candidate retrieval:

```bash
python scripts/04_minhash_candidates.py \
  --poems data/extracted_poems.csv \
  --out data/fuzzy_candidates.csv \
  --num-perm 128 \
  --word-retrieval 0.55 \
  --char-retrieval 0.68
```

### What the algorithms do

- **SHA-256**: exact identity of string after strict matching normalization, deterministic but misses wording revisions.
- **Word trigram shingle Jaccard**: let `A` and `B` be sets of consecutive three-word phrases; `J(A,B) = |A intersect B| / |A union B|`. A useful, interpretable exact recheck of word overlap that preserves some ordering information.
- **Character 5-gram Jaccard**: tolerates occasional misspellings or punctuation/spacing variants after matching normalization. Especially useful for small edits and inconsistent scanning/transcription.
- **MinHash + LSH**: cheaply retrieve approximate nearest-neighbor candidate pairs using each shingle representation. LSH may miss matches (false negatives); it is **not** an exhaustive proof of uniqueness.
- **RapidFuzz ordered-character ratio**: helps distinguish reprints differing by minor edits from texts with similar vocabularies but different ordering. Compare text length, first lines and author/title metadata as well.
- **Containment checks**: flag excerpts or broken extraction; substantial text containment does not establish a complete duplicate.

The LSH retrieval thresholds `.55` / `.68` are **starting points for candidate generation, not automatic deletion thresholds**. They should be tuned by an adjudicated validation set. Candidate output includes exact Jaccard scores, RapidFuzz similarity, length ratio and review flags. If your collection contains very short poems, repeated formulaic lines, heavy spelling changes, or substantially revised long poems, extend the retrieval with per-author title/incipit blocking, character n-grams, and/or additional candidate passes. The script includes deterministic same-author title/incipit blocks to supplement LSH, but still cannot guarantee complete recall.

### Why not use a single `fuzz.ratio >= 90` deletion loop?

1. It is order-dependent: whichever poem appears first becomes the surviving witness.
2. It misses important revisions and may merge similar but distinct compositions.
3. It can compare every poem to all already accepted poems (quadratic cost).
4. It erases provenance, work/edition distinctions, and human review decisions.
5. It mistakes excerpts or OCR/segmentation errors for independent poems.
6. No fixed threshold guarantees deduplication accuracy across authors, lengths and periods.

## 7. Human adjudication of fuzzy pairs

Open `data/fuzzy_candidates.csv` and review all candidates. Prepare `data/review_decisions.csv` using `templates/review_decisions_template.csv` with one of these **strict script values**:

- `same_work`: the two full texts represent the same literary poem, including a revised version; record rationale/version differences in notes.
- `different_work`: not the same poem despite surface similarity; preserve both.
- `unresolved`: not sufficiently evidenced; both should be held out of the **relevant** analysis-ready corpus until resolved.

Additional literary labels should be recorded in `notes`: `same_text`, `revised_version`, `retitled`, `extraction_error`, `excerpt`, `attribution_dispute`, `sequence_section`. First **fix extraction errors** and regenerate the poem-level file when necessary, instead of merging a stray excerpt. Cross-author identical texts are an attribution problem, not a reason to automatically collapse identities.

Audit the candidate-retrieval method on a **stratified human-labeled evaluation set** including exact reprints, known revised editions, short poems, long poems, retitled poems, different poems with similar themes/titles, and excerpts. Report: pairwise candidate recall, precision of reviewer-assigned matches, false merges, false misses, per-decade errors and manual-review burden. No numeric threshold should be published as a certified one until evaluated.

## 8. Canonical ID registry and one selected witness per work

First pass with fuzzy queue (unresolved pairs remain pending):

```bash
python scripts/05_canonicalize.py \
  --poems data/extracted_poems.csv \
  --corpus-a manifests/corpus_A_canonical_100.csv \
  --fuzzy-candidates data/fuzzy_candidates.csv \
  --outdir data/dedup/v1
```

After adjudication:

```bash
python scripts/05_canonicalize.py \
  --poems data/extracted_poems.csv \
  --corpus-a manifests/corpus_A_canonical_100.csv \
  --fuzzy-candidates data/fuzzy_candidates.csv \
  --decisions data/review_decisions.csv \
  --registry data/dedup/v1/identity_registry.csv \
  --outdir data/dedup/v2
```

Every output `canonical_poem_id` groups one literary work. `poem_version_id` distinguishes raw textual states (including punctuation and lineation). `occurrence_id` preserves the Gutenberg source appearance. Keep `identity_registry.csv` across later runs, and respect `canonical_id_redirects.csv` when manual work-identity merges occur.

**Review the selected representative** in each work group. The automated preference is complete verified extraction, then earliest known source-edition year, then stable occurrence ID. Earlier Gutenberg editions are not necessarily faithful to the first poem publication. If historical wording matters, maintain an override table/manual selection record and rerun or amend only after an auditable decision; don't quietly replace the raw work.

Files:

| File | Contents |
|---|---|
| `poem_occurrences_all.csv` | All source occurrences and identities, including duplicates |
| `review_queue.csv` | Title/incipit/LSH candidates that still need review |
| `identity_registry.csv` | Persistent occurrence → canonical work mapping |
| `canonical_id_redirects.csv` | Redirects when previously distinct work IDs are merged |
| `analysis_candidates_A.csv`, `analysis_candidates_B.csv` | One proposed witness per work, including unverified/ineligible |
| `analysis_ready_A.csv`, `analysis_ready_B.csv` | Verified complete original-English eligible works, one row each |
| `audit_counts.csv` | Counts, pending cases, exclusions |

Important limitation: if **different versions belong to the same work**, even if their fuzzy scores are modest, only manual evidence can establish that relationship with confidence. The program deliberately does **not** merge unresolved fuzzy candidates. If a pair is still unresolved and could affect an analytical corpus, the candidate canonical identities are blocked from that ready view.

## 9. Date and language eligibility rules

For the **1798–1929** main research corpus, a selected poem must have:

- a confirmed **original-English** text; remove translations and works composed in other languages;
- a verified first-publication year **between 1798 and 1929 inclusive**;
- complete poem boundaries and a complete eligible literary text;
- a resolved canonical identity, without unresolved high-risk fuzzy neighbors;
- a traceable source/edition and author attribution (including joint-author works at poem level).

For poems published across several years (e.g. a serialized narrative or multi-canto work), record the whole publication span and analyze sensitivity to choosing the earliest publication year. Do not silently imply that all later cantos existed in the first year.

For posthumous collections, separate poem composition year (often uncertain), first posthumous publication year, and anthology/source edition year. Analyze first-publication dates as the primary time axis, with composition-era and late-anthology sensitivity analyses. Example: Emily Dickinson's poems were written earlier than many of their posthumous print dates. Treat Whitman's multiple editions as one work identity with documented versions, not multiple independent observations per edition.

**Do not extrapolate a verified first date to all poems in a volume**. Mark unknown poem dates as unknown and audit exclusions by period/author because these exclusions could be systematically biased.

## 10. Corpus A and B analytical relationship

- **A** = a canonical-source **subset** of B, not an independent sample.
- **B** = A plus fifty additional sources; the poems from the 100 books occur in both views.
- Within each view, count a poem **once** by `canonical_poem_id`.
- To measure what the expanded selection contributes without overlap, compare **A** against **B-only additions**, or use a model accounting for nesting. Avoid incorrectly treating A and B as unrelated experimental groups.
- The 150-source collection is still a **purposive selection** of prominent works. It cannot by itself support unbiased statements about *all* English-language poems published from 1798 to 1929. A representative population study needs an explicit sampling frame and estimation weights, or appropriately qualified claims.

## 11. QA gates before drawing 5,000 poems

The following are necessary, not optional:

1. Source-level manifest integrity (unique, valid Gutenberg IDs and A subset B).
2. Complete download log with immutable hashes; failures listed and resolved or excluded with reasons.
3. Verified source boilerplate removal, source edition, author assignment.
4. Segmentation audit for every book; counted eligible poems and known omissions.
5. Exact/fuzzy dedup audit: candidate review queue resolved for selected poems, version/attribution/excerpt disputes handled; no identical canonical IDs twice in a ready corpus.
6. Publication dates and original language individually verified; unknown cases excluded or analyzed separately.
7. Period coverage by year/decade, authors, country, book, form and poem length.
8. Manual gold-standard sample for boundary precision/recall and duplicate retrieval precision/recall. Include high-risk author/edition overlap pairs.
9. No use of dedup-only archaic modernization in the embedding/BERTopic text.
10. Persist library versions, installed dependency versions, script commit/hash, random seed, sampling code, excluded poem counts and topic-model configuration.

```bash
python scripts/08_audit.py \
  --corpus-a manifests/corpus_A_canonical_100.csv \
  --corpus-b manifests/corpus_B_broad_150.csv \
  --ready-a data/dedup/v2/analysis_ready_A.csv \
  --ready-b data/dedup/v2/analysis_ready_B.csv
```

**Note:** The tool's automated QA establishes structural constraints, not scholarly correctness. Human audits and bibliographic evidence are still required. Do not call an analysis 'independently verified' based on passing a code test alone.

## 12. Draw a reproducible 5,000-poem sample, after deduplication

The **extended sampler** supports proportional, balanced, and partially balanced allocation by first-publication sampling period. For reproducible BERTopic model training, the default is partially balanced (50% equal allocation and 50% eligible-poem proportional allocation), with no author cap. The main historical estimates should preferably use **the full eligible poem corpus** scored with one fixed model, rather than only the 5,000 training poems.

```bash
python scripts/06_sample.py \
  --ready data/dedup/v2/analysis_ready_B.csv \
  --outdir data/sample \
  --n 5000 \
  --mode partially-balanced --balance-share 0.5 \
  --min-per-stratum 1 \
  --early-period separate \
  --seed 1798
```

Other modes: `--mode proportional` (original baseline), `--mode balanced` (equal allocations), and `--early-period merge-1800s` to merge 1798–1799 with the 1800s **for sampling only**. Per-poem publication years and historical decades remain unchanged. Every selected period gets at least one poem when feasible; quotas are capped by eligible population sizes. If fewer than 5,000 poems are eligible, the script samples all of them without replacement and prints a warning.

The new output set includes `eligible_population.csv`, `sampling_frame.csv`, `sample_<actual_count>.csv`, `sampling_report.csv`, per-author/country/source/form/length diagnostics, an author-concentration report, and machine-readable configuration and QA reports. Without an author cap, each poem in stratum `h` has selection probability `n_h/N_h` and weight `N_h/n_h` (for nonempty strata). They describe only the **defined eligible Corpus B frame**, not all historical English-language poetry.

A nonzero `--max-poems-per-author` is an **opt-in training experiment** that truncates the frame before selection. Because a simple `n_h/N_h` probability no longer applies to the original eligible population, the script leaves its unconditional `inclusion_probability` / `sampling_weight` columns blank and reports only capped-frame conditional rates and weights. It retains all author-cap exclusions in `author_cap_excluded.csv`. Default is **no cap**, with author concentration monitored instead (20% top-author warning per period by default).

Read **[SAMPLING_DESIGN.md](SAMPLING_DESIGN.md)** for allocation equations, 1798–1799 handling, country/author audit outputs, illustrative command variants and interpretation limits. Test the revised script with:

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
```

**Research caution:** `07_fit_bertopic.py` trains on the supplied sample. To report full-corpus historical trends, you must additionally transform/score all eligible unique poems with the *same fitted model*. This full-frame inference stage is not implemented in the supplied scripts; the included `09_aggregate_topics.py` aggregates only rows for which topic scores have been provided. Within-stratum averages of the uncapped sample are valid descriptive estimates for the eligible poem frame; pooling across oversampled strata needs sampling weights, and author-balanced results from a sample can miss authors.

## 13. BERTopic: separate modeling text from matching text

Install optional model dependencies (downloads a model when first run; may need network and significant RAM):

```bash
python -m pip install -r requirements-topic.txt
python scripts/07_fit_bertopic.py \
  --sample data/sample/sample_5000.csv \
  --outdir data/topics --seed 1798
```

**Change `sample_5000.csv` to `sample_<actual_count>.csv` if fewer than 5,000 are available.**

By default the script embeds `poem_text` (verse, punctuation, line breaks retained). It exports `assigned_topics.csv`, `topic_descriptions.csv`, `top_two_topic_scores.csv`, `topic_scores_long.csv` (all topic scores, when mappings are verified), plus model artifacts. The model is a **baseline**, not a validated literary-topic recognizer. Compare embedding models suited to historical English, test short poem stability, evaluate coherence with human literary experts, record outliers, and keep a fixed topic model for across-decade comparisons. Retraining a separate BERTopic model by decade makes topic numbers noncomparable unless explicitly aligned.

BERTopic's `approximate_distribution` yields **document–topic scores**, not empirically calibrated probabilities of a poem 'being about' a historical theme. Export the full distribution as appropriate; retaining only the top two topics can discard relevant themes and distort aggregate prevalence. Treat the topic labels as **analytical constructs**, manually inspect representative poems and publish transparent validation. Related docs: https://maartengr.github.io/BERTopic/api/bertopic.html and https://maartengr.github.io/BERTopic/getting_started/visualization/visualize_documents.html .

Then aggregate the **full** document-topic score matrix by decade:

```bash
python scripts/09_aggregate_topics.py \
  --sample data/sample/sample_5000.csv \
  --scores data/topics/topic_scores_long.csv \
  --outdir data/trends
```

The output contains both poem-weighted and author-balanced historical topic-score means. Do not use only the two highest-scoring topics for this calculation: it treats every unreported topic as zero and biases the comparison.

For a topic `k` in decade `d`, one straightforward analysis is:

`mean_topic_score(k,d) = sum(score_i,k for unique poems i in d) / n_unique_poems(d)`

For an author-balanced alternative, first average within each poet's poems in the decade, then average across contributing poets. Report uncertainty intervals (e.g., cluster bootstrap by poet) and changing eligible poem counts. Do not interpret a model score as a historical prevalence probability without calibration and validation.

## 14. Recommended output data model

| Table | Grain | Important fields |
|---|---|---|
| `sources` | Gutenberg book | `pg_id, source_title, source_author, source_format, source_url, download_sha256, source_print_year, retrieval_timestamp` |
| `poem_occurrences` | One poem in one book | `occurrence_id, pg_id, start_line, end_line, raw_poem_text, extraction_verified, poet` |
| `canonical_poems` | One literary work | `canonical_poem_id, canonical_title, author_id, first_publication_year, date_verified, original_language, eligible` |
| `poem_versions` | One distinct textual state | `poem_version_id, canonical_poem_id, source_edition_year, raw_text_hash, version_notes` |
| `occurrence_identity` | Work/source link | `occurrence_id, canonical_poem_id, poem_version_id, decision_evidence` |
| `duplicate_review` | Candidate pair | `occurrence_a, occurrence_b, jaccard_word, jaccard_char, rapidfuzz_ratio, decision, reviewer, evidence` |
| `analysis_ready_A/B` | One eligible canonical poem per corpus | `canonical_poem_id, chosen_occurrence_id, poem_text, poet, country, year, sample_weight, etc.` |
| `topic_assignments` | Model result per selected poem | `canonical_poem_id, model_run_id, topic_id, score, score_type` |

The provided scripts persist the primary occurrence registry and analysis views as CSV. A later production system may migrate the same logical model to Parquet and SQLite/DuckDB for efficient joins and versioned audits.

## 15. Suggested execution milestones

| Milestone | Exit criteria |
|---|---|
| M1. Source ingest | All 150 inputs accounted for; raw bytes and metadata preserved |
| M2. Segmentation | Reviewed poem boundaries; no paragraph/stanza-to-poem false splits |
| M3. Identity | No unresolved likely duplicates among candidate eligible poems; versions and appearances retained |
| M4. Historical eligibility | Individual poem dates and original-English status checked |
| M5. Analysis-ready corpus | Exactly one selected witness per canonical poem per A/B view; QA documented |
| M6. Research sample | Sampling frame, selection method, counts and seed frozen |
| M7. Topic inference | Embedding/model configuration frozen, human topic evaluation, uncertainty estimates and trend analysis |

## 16. What these scripts cannot safely automate

They **cannot** certify which Gutenberg page is an original print edition, discover every poem's true first date from Gutenberg alone, distinguish every stanza from an independent lyric, resolve complex multi-author attribution without evidence, guarantee recall of heavily revised poems with MinHash, or validate what a BERTopic cluster *means*. These are not defects to hide: retain quarantine/review states and publish their counts. Full coverage requires additional digital bibliographic research and manual annotation.

## 17. Key references and source policies

- Gutenberg robot and catalog guidance: https://www.gutenberg.org/policy/robot_access.html
- Gutenberg ebook example: https://www.gutenberg.org/ebooks/9622
- datasketch MinHash/LSH: https://ekzhu.com/datasketch/minhash.html and https://ekzhu.com/datasketch/documentation.html
- BERTopic API: https://maartengr.github.io/BERTopic/api/bertopic.html
- BERTopic document–topic score distributions: https://maartengr.github.io/BERTopic/getting_started/visualization/visualize_documents.html

---

**Bottom line:** Do **not** take a 5,000-poem sample from extracted occurrences and then deduplicate it. **Download → verify poem boundaries → assign true poem dates → retrieve and adjudicate duplicates → canonicalize → construct analysis-ready views → sample/model**. Keep every discarded/replaced Gutenberg witness in the archival occurrence table.
