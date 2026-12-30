# WP0.2 — Analytical Definitions & Conceptual Framework (`protocol v1.0`)

**Project:** The bird motif and birdsong in English-language poetry, 1798–1929  
**Purpose:** Operational literary-theoretical definitions governing WP2 codebook construction, WP3 historical lexicon verification, WP4 annotation, WP5 quantitative comparison, and WP6 close reading.  
**Note:** Working definitions below are synthesized and adapted from our WP0.5 readings (`curtius2013european`, `tomashevsky2012thematics`, `karlin2013figure`, `dawson2022poeticbirds`, `piper2018enumerations`, `navarrocolorado2018poetic`); none are presented as verbatim quotations except where explicitly cited.

---

## 1. Six Distinct Objects of Analysis

| Concept | Operational Working Definition | Criterion of Evidence & Boundary | Non-Example / Exclusion | Relation to Other Dimensions |
|---|---|---|---|---|
| **Avian reference** | A contextually established textual reference to a bird, bird species, avian voice/song, anatomy (wing, feather, beak, plume), movement (flight, soar, perch), habitat (nest, cage, eyrie), behavior, or recognizable bird-related figurative expression. | Context in the poem (and authorial title, per 4-tier title rule) must establish an avian referent or avian-derived figurative domain. | Homographs or non-avian uses: mechanical *crane*, architectural *wing*, *lark* = prank (if non-avian), *bill* = invoice/law, *swallow* = verb "ingest", *kite* = paper toy without avian salience. | Necessary surface/semantic entry condition for motif assessment; a lexical keyword hit is only a **candidate**, never an automatic positive. |
| **Motif** *(umbrella operational term: avian motif)* | A recurring textual or representational unit within a poem or across the corpus that participates in descriptive, thematic, affective, symbolic, or formal organization (adapted from `tomashevsky2012thematics` for lyric as well as narrative verse). | A single occurrence inside one poem can instantiate a corpus-level motif. Presence, recurrence count, dispersion, and interpretive centrality are scored **independently**. | Raw lexical frequency without contextual verification; mechanical coincidence of unrelated homographs. | Primary analytical object for RQ1–RQ4; operationalized across the 9 independent dimensions in §2. |
| **Topos** | A historically transmitted, recognizable conventional pattern of thought or poetic representation (e.g., the singing bird as figure of the poet, or Philomela/nightingale in elegiac lament), grounded in literary tradition (`curtius2013european`, Ch. 5). | Requires demonstrable literary-historical continuity across texts/traditions (not merely statistical co-occurrence in a single corpus). | High lexical frequency alone; an isolated descriptive bird mention; anachronistic back-projection of a modern ecological cliché. | Subset of motif uses; reserved for historically grounded conventional configurations investigated in RQ2, RQ5, and WP6. |
| **Theme** | A broader semantic, emotional, or conceptual concern developed across the poem's total textual organization (`tomashevsky2012thematics`). | Established through holistic literary reading of the poem's language, structure, and tonal progression. | A computational BERTopic or DETM cluster label. | An avian motif may be *organizing* even when the poem's dominant theme concerns grief, politics, faith, or time. |
| **Computational topic** | A statistical probability distribution or cluster assignment produced by the frozen Corpus A topic-modeling pipeline (`two_tier_assignments_all.parquet` + `detm_k30_delta0.005_seed42`). | Defined strictly by frozen model provenance and verified text-hash match (`wp1_v1`). As `navarrocolorado2018poetic` demonstrates for poetry, statistical topics mix themes, semantic motifs, and formal/rhyme patterns. | Proof of a poem's literary theme, or an exhaustive detector of bird motifs. | Comparison variable in **RQ1c** (Corpus A only), anchored on **Macro 11 (`Birds, Nests & Avian Life`)**, with Macro 6 and Facet 6 as secondary sensitivity checks. |
| **Linguistic / cultural convention** | A recurrent socially shared idiom, proverb, fixed/semi-fixed phrase, lexicalized metaphor, or conventional literary image evidenced **outside** the single analyzed poem. | Requires independent historical or literary-historical attestation (WP3); corpus-discovered collocations remain *candidates* until independently verified. | An author's nonce metaphor; a modern idiom assumed without 1798–1929 attestation; self-citation of the target poem. | Governs the cross-cutting **RQ5 axis** (§4), orthogonal to Frames F1–F4. |

---

## 2. Nine Independent Literary Annotation Dimensions

All nine dimensions are assessed **independently** in WP2/WP4 so that no dimension is mechanically inferred from another (e.g., literal ≠ secondary; figurative ≠ organizing; repetition ≠ centrality; mechanism ≠ function, reconciling `Literary_Codebook_v2_draft.md` item C1).

| # | Dimension | Provisional Values | Governing Distinction |
|---|---|---|---|
| 1 | **Presence** | `present` / `absent` / `ambiguous` / `not_assessed` / `technical_failure` | A lexical scanner hit is a candidate; `present` requires contextual avian verification. `not_assessed` and `technical_failure` are never coerced to `absent`. |
| 2 | **Representation** | `literal` / `figurative` / `mixed` / `unresolved` / `not_applicable` | A literal living bird can be *organizing* (cf. `dawson2022poeticbirds` on Rossetti's thrush & Thomas's rooks); a dead figurative cliché can be *secondary*. |
| 3 | **Centrality** | `secondary` / `significant` / `organizing` / `unresolved` / `not_applicable` | Adapted from Tomashevsky's narrative bound/free distinction to lyric verse: judged by contribution to meaning, affective arc, or formal organization—never by mention count alone. |
| 4 | **Literary role** | `descriptive`, `thematic`, `symbolic`, `formal`, `other` *(multi-label allowed)* | Roles are non-exclusive. Concrete description may carry major literary force without symbolism. Separates *role/function* from *interpretive mechanism* (personification, apostrophe, metonymy, acoustic framing, conventional emblem). |
| 5 | **Interpretive frame** | `F1_poetic_voice`, `F2_freedom_confinement`, `F3_mourning_memory_transience`, `F4_living_being`, `other`, `none`, `unresolved` *(multi-label allowed)* | Evidence-backed contextual interpretation; never mapped mechanically from a keyword list. |
| 6 | **Vocal representation** | `audible_represented` / `imagined_or_remembered` / `explicit_silence` / `non_vocal` / `mixed_or_ambiguous` / `not_applicable` | Absence of sound vocabulary is `non_vocal`, **not** `explicit_silence`; rhythmic/musical verse form alone is not represented birdsong (`karlin2013figure`, `picker2003soundscapes`). |
| 7 | **Structural position** | Exact character offsets, line indices, stanza indices, normalized position (opening/body/turn/closing), refrain/repetition group ID | Surface/formal distribution (`piper2018enumerations`, Ch. 3) is recorded independently of interpretive salience; overlapping lexical hits collapse into one unique occurrence span. |
| 8 | **Conventionality** | `documented_linguistic_expression` / `documented_literary_topos` / `recurrent_corpus_candidate` / `potentially_distinctive_image` / `unresolved` / `not_applicable` | Documented conventionality requires independent WP3 external evidence; non-attestation does not prove authorial invention. |
| 9 | **Treatment of convention** | `conventional_sense` / `extension_or_shift` / `mixed_literal_figurative` / `defamiliarization` / `irony_or_tension` / `other` / `unresolved` / `not_applicable` | Compares historically attested sense/convention against actual poetic deployment in context. |

### 2.1 Four-Tier Centrality Rubric (Adapted for Lyric & Narrative Verse, to be Validated in WP2)
Because `tomashevsky2012thematics` explicitly notes that lyric poetry lacks causal plot (*fabula*), centrality is defined by interpretive and structural consequence rather than plot causation:
- **`secondary`**: Local scenic detail, incidental simile, or substitutable atmospheric touch with no material consequence for the poem's central argument, emotional movement, or form.
- **`significant`**: Contributes materially to an important thematic, affective, symbolic, or structural movement; removing or altering the avian element would noticeably weaken a major interpretive strand of the poem.
- **`organizing`**: The bird or its voice structures the poem's development, sustained apostrophe, governing image, central contrast, or formal architecture; removal would fundamentally transform the poem as a whole.
- **`unresolved`**: Plausible competing interpretations, fragmentary context, or sustained ambiguity prevent a stable classification.

*(Removal is an interpretive heuristic for human readers, not a computational deletion test; every score requires explicit evidence spans and a brief rationale.)*

### 2.2 Four-Tier Title-Evidence Rule (Carried Forward from `Literary_Codebook_v2_draft.md`)
1. **Explicit body evidence** → principal eligible evidence.
2. **Implicit body evidence clarified by an authorial title** → principal eligible evidence (title role logged).
3. **Authorial title-only avian reference** (no body avian span) → separate supplementary status (`title_only`), excluded from body-span dispersion denominators.
4. **Editorial heading only** (non-authorial PG/editor title) → not automatically eligible as poem evidence.

---

## 3. Four Non-Exclusive Interpretive Frames (F1–F4)

| Frame ID | Frame Name | Positive Contextual Indicators | Counterexample / Guardrail |
|---|---|---|---|
| **F1** | **Poetic voice and metapoetics** | Birdsong or avian voice linked to poetic creation, inspiration, imagination, the poet-as-singer, expressive capacity, artistic rivalry, irony, failure of human language, or poetic silence (`karlin2013figure`, Ch. 2–3). | A bird singing in a spring landscape is **not** automatically metapoetic; a singing voice is not automatically identical with the biographical poet or poem speaker. |
| **F2** | **Freedom and confinement** | Flight, open sky, wings, migration, captivity, bars, nets, or a cage linked in context to liberty, longing, entrapment, agency, social/domestic restriction, or power relations. *(Guiding frame: targeted contextual reading required in WP6; cf. Montgomery's caged nightingale in `karlin2013figure`, p. 61).* | A caged bird does **not** automatically symbolize gendered domestic oppression; any social or gendered reading must be anchored in the poem's own language and historical context. |
| **F3** | **Mourning, memory and transience** | Bird presence, departure, seasonal return, absence, death, or song participates in grief, loss, remembrance, mortality, passage of time, or elegiac structure. | Mention of a dead bird does not by itself constitute an elegy, and diffuse melancholy is not equivalent to mourning. |
| **F4** | **The bird as a living being: body, vulnerability and environment** | Sustained attention to the bird's embodied life, physical vulnerability, behavior, agency, habitat, seasonal precarity, or human–nonhuman entanglement (`dawson2022poeticbirds`; `denisoff2026cambridge`). May coexist with figurative or symbolic layers. | A conventional catalog of bird names or generic pastoral backdrop does **not** qualify as F4. Avoid projecting twenty-first-century ecological ideology anachronistically onto nineteenth-century verse. |

*Multi-label rule:* A poem may carry 0, 1, or multiple frames (e.g., F1 + F2 in a caged-singer poem; F3 + F4 in Rossetti's dead thrush in `dawson2022poeticbirds`), or `unresolved`.

---

## 4. Cross-Cutting Linguistic-Cultural Axis (RQ5 — Orthogonal to F1–F4)

This axis is **not** Frame F5. It evaluates whether an avian phrase, idiom, proverb, or image engages historically documented shared linguistic/cultural conventions across any of Frames F1–F4 (or descriptive verse).

### 4.1 Five-Way Conventionality Taxonomy
1. **Documented linguistic expression:** Idiom, proverb, fixed/semi-fixed phrase, or lexicalized metaphor attested as such in an independent historical source (OED, HTE, historical proverb/slang dictionaries).
2. **Documented literary image / topos:** Recognizable association grounded in literary history even if absent from idiom dictionaries.
3. **Recurrent corpus candidate:** Phrase, simile, or collocation discovered via Corpus A recurrence; treated strictly as an unverified candidate until independently attested.
4. **Potentially distinctive poetic image:** Local or poet-specific figurative creation with no located prior convention (absence of attestation never proves absolute invention).
5. **Unresolved / non-avian / literal use:** Surface match that is literal or unrelated to the documented figurative sense (e.g., a literal nocturnal owl matching the string *night owl*).

### 4.2 Historical Attestation & Anachronism Policy (Governing WP3 & WP5)
- **Form ≠ sense:** Earlier literal occurrences of the words do not date a later idiomatic sense.
- **Located attestation ≠ origin:** Record the earliest independently verified *located* attestation, never a presumed coinage date.
- **Chronological alignment:** Separate in-window historical eligibility (sense attested by 1929) from poem-level availability (sense attested at or before the poem's documented date/lower bound). Where only a `C2` proxy or `P1` publication date exists, mark chronological fit as `provisional`.
- **No circular self-attestation:** Neither the analyzed poem nor a dictionary quotation drawn solely from that poem counts as independent proof that the poet drew on an established convention.
- **Geographic & register bounds:** Record British/US/Irish/regional and register labels where documented; attestation in one tradition does not prove uniform Anglophone currency.
- **No backward projection from the present:** Modern examples such as *night owl* and *morning lark* are treated strictly as **candidates** to be tested against historical evidence in WP3, not promised 1798–1929 attestations; corpus absence does not prove non-existence in the wider language, and post-1929 continuity is outside this corpus's evidentiary scope.

---

## 5. Adjudication & Refinement Items Handed Off to WP2 & WP3

| Target WP | Open Item to Adjudicate Before Freeze |
|---|---|
| **WP2** | Finalize exact prompt/rubric wording, positive/negative/borderline boundary examples across all 9 dimensions, and disagreement-source codes (`codebook_ambiguity`, `insufficient_evidence`, `model_limitation`, `genuine_literary_ambiguity` from `Literary_Codebook_v2_draft.md` C4). |
| **WP2** | Define exact span-deduplication rules for overlapping lexical hits (e.g., `"skylark singing"` = 1 unique occurrence span mapped to exact line/stanza indices). |
| **WP2** | Calibrate per-dimension admission thresholds on the frozen 96-poem Corpus A audit (provisional targets: ~90% lexical precision, ~85% presence P/R, ~80% literary-tag precision with `>=15` positives). |
| **WP3** | Verify OED/HTE/Mapping Metaphor/ODI 4th ed. access, freeze external candidate lexicon (incl. *night owl*, *morning lark* checks) before Corpus A discovery, and enforce sense-level historical verification prior to Corpus B transfer. |
| **WP6** | Complete remaining library-pending readings (`mackenney2022birdsong`, `jackson1999lyrical`, `ramazani1994mourning`, `culler2015theory`, `cowie1998phraseology`, `feldman1997british`) and targeted F2 contextual scholarship before final chapter drafting. |
