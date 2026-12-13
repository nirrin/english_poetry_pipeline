# Where Motifs Gather
## Thematic and Symbolic Transformations in English-Language Poetry, 1798–1929

*A comparative study of bells and chimes, flowers and gardens, and birds and birdsong*

**Research proposal — Digital Humanities / Computational Literary Studies**

## Abstract

Recurring poetic motifs may carry considerable literary significance without constituting a poem's dominant subject. This research investigates how bells, flowers and birds participate in changing thematic relationships and symbolic functions in English-language poetry between 1798 and 1929. The three families provide a comparative framework for examining human-made and natural sound, representations of living nature, and the continuity and transformation of poetic conventions from Romanticism through Victorian poetry to the early twentieth century.

The existing core corpus comprises 12,123 poem records from 166 source volumes associated with 89 author labels. A purposive extension of eligible Project Gutenberg poetry collections will prioritize early-period author and regional diversity, with approximately 300 combined volumes as an upper ceiling. Preliminary retrieval identified 989 bell, 3,747 floral and 3,273 avian candidate poems, with contrasting patterns of recurrence. A harmonized 120-case feasibility study using Qwen2.5 14B retained 95 usable presence or absence judgments and 30 symbolic-function proposals (Section 6). These findings motivate contextual investigation rather than substitute for it.

Combining distant reading and macroanalysis with close reading, the research examines how poetic images acquire, retain and transform their literary functions. Stanzaic architecture, line length and refrain-sensitive parallelism support the study of distribution. A masked literary review with an independent second reader, a paired four-model comparison and a bounded title-inclusion experiment will establish a candidate interpretive procedure, subject to independent reference checks (Section 8). Probability sampling within the realized corpora and a staged audit of unselected poems support four-period weighted descriptive trajectories of symbolic functions and at most two prespecified historical contrasts. Full multivariable regression remains conditional on adequate evidence. The intended contribution is a comparative literary history of sound, nature and poetic voice grounded in reproducible textual evidence.

**Keywords:** poetic motifs; symbolism; birdsong; acoustic imagery; floral imagery; distant reading; macroanalysis; historical poetics; digital humanities.

---

## 1. Introduction and research motivation

### 1.1. The literary problem

Poetic imagery acquires significance through its relationships with other elements of a text. Bells can evoke worship, time or memory; flowers may represent transience or poetic creation; birdsong may express joy or contrast with a speaker’s despair. These associations depend on context, form, voice and historical convention rather than on the object alone.

The central problem is that occurrence, textual prominence and symbolic function are distinct. Literary history must ask not only how frequently images appear, but what poets make of them and whether their functions persist or change across generations.

Three examples from the working collection illustrate the problem. Emily Dickinson's poem beginning “How still the Bells in Steeples stand” presents the sudden animation of a familiar acoustic object:

> How still the Bells in Steeples stand  
> Till swollen with the Sky  
> They leap upon their silver Feet

The transition from stillness to movement, expressed through personification, invites a reading of the bells as an imaginative event. The steeple establishes an architectural context but does not by itself determine a religious function.

In Isaac Rosenberg's “First Fruit,” natural imagery participates in a very different imaginative process:

> The flake-blossoms thickly fall  
> And the hid roots sigh, “How long will our flowers be marred?”

The association of flowers with concealed roots, damage and questioning suggests deferred fulfillment rather than uncomplicated regeneration. This interpretation depends on the poem's wider treatment of frustrated possibility, not simply on identifying the word *flowers*.

Lola Ridge's “The Star” brings two of the proposed families into a single passage:

> My heart is like a rousing bell--  
> And but the dead to hear...  
>
> My heart is like a mother bird,  
> Circling ever higher,

Ridge’s parallel similes juxtapose human-made sound and animal imagery: the bell summons an absent audience, while the bird’s movement figures another aspect of emotional experience. The bird is not necessarily singing. Their relationship to loss, attachment and voice requires interpretation of the complete poem.

These readings demonstrate how the same image can participate in different imaginative structures. Appendix A identifies the source records.

### 1.2. Why dominant-topic classification is insufficient

Topic modeling organizes collections through recurring vocabulary and semantic patterns. Its categories may reflect genre, diction, imagery or subject rather than a literary theme. An elegy may be appropriately classified as mourning without its tolling bell, grave-side flower or solitary bird receiving a corresponding primary label.

Dominant content and the function of an individual image are different objects of inquiry. The study uses topic models as complementary evidence rather than authoritative interpretations.

### 1.3. Why bells, flowers and birds?

The three families offer complementary perspectives on the relationship between the human world and nature. Bells represent culturally organized sound; flowers and gardens represent botanical life and cultivated space; birds connect living nature with sound, movement and poetic voice.

| Motif family | Literary concerns to investigate |
|---|---|
| Bells and chimes | Ritual, communal and public time, warning, celebration, memory, mourning and poetic expression |
| Flowers and gardens | Beauty, affection, growth and decay, mortality, cultivated nature, refuge, remembrance and poetic self-representation |
| Birds and birdsong | Song and silence, poetic voice, imagination, freedom and captivity, vulnerability, mortality and human–animal relationships |

Bells and birdsong allow comparison of human-made and natural sound, including their representation as voices or figures of poetic expression. Flowers and birds enable comparison of botanical and animal imagery, Romantic inheritances and ecological experience. Mourning, memory and poetic self-representation may connect all three.

Flowers will be distinguished from garden settings, and avian references from specific singing, calling, flight or nesting. Wings, feathers and unspecified metaphors of freedom or song will qualify only where the text supports an avian reference.

Feasibility screening supports the selection of these three families through their literary relationships, substantial candidate populations and contrasting recurrence profiles (Section 6). Other motif families remain outside the principal scope.

### 1.4. Literary-historical stakes

The study investigates three intersecting historical possibilities rather than assuming an inevitable progression from Romanticism to Modernism.

**Sound, ritual and poetic voice.** The representation of bells may move away from affirmative communal and devotional forms of time toward urban noise, industrial rhythms, wartime disruption or ironic reuse of ritual. Birdsong may likewise move from a figure of imaginative aspiration toward uncertainty about the adequacy of human song or toward more attentive observation of animal life. Alternatively, traditional acoustic and metapoetic functions may persist and be reworked in new historical settings. Comparing bells and birdsong offers a way to examine whether changing conceptions of poetic voice are shared across human-made and natural sound.

**Nature, mortality and renewal.** Flowers and birds may become less securely associated with idealized organic unity, sentimental consolation or transcendence and more closely connected with fragility, altered landscapes, alienation or irony. Yet botanical renewal and avian song may also continue to offer images of persistence, regeneration or hope. The comparison invites attention to different treatments of living beings, rather than reducing the historical development of natural imagery to a decline in Romantic optimism.

**Continuity, diversification and historical composition.** Familiar motifs may retain their traditional symbolic roles while acquiring additional functions. Apparent transitions might instead reflect the changing prominence of individual authors, forms or national literary traditions within the corpus. A recurring elegiac function, for example, may be shared by bells, flowers and birds while its mode of expression changes from ritual affirmation to uncertainty or irony. The project will investigate shared transformations and motif-specific trajectories separately.

These possibilities guide the inquiry without predetermining historical labels. Continuity, coexistence and differences confined to particular writers are meaningful outcomes. H4 remains non-directional.

The publication of *Lyrical Ballads* in 1798 provides a conventional starting point. The fixed 1929 endpoint reflects the original corpus design and the practical availability of older digitized texts, facilitated by the United States copyright term used in Gutenberg's collection development. The boundary is bibliographic rather than the end of Modernism: Gutenberg's [copyright guidance](https://www.gutenberg.org/help/copyright) identifies qualifying works published through 1930 as unrestricted in the United States in 2026. The project retains its original period rather than moving the endpoint with each copyright year.

English-language poetry outside Britain is integral to the comparative design. Australian bush verse, Canadian poetry and Indian English-language lyrics, for example, draw on distinct ecological environments, species, seasonal cycles and colonial or national poetic histories (Rudy 2017; Gibson 2011; Ramazani 2009). While the four 30–40 year bins provide a consistent analytical calendar across the corpus, they do not presuppose a single British literary chronology. The study will examine regional composition and tradition-specific patterns as bounded sensitivity and interpretive analyses (Section 9.3), rather than impose one British trajectory on all Anglophone poems.

## 2. Theoretical and conceptual framework

### 2.1. Distant reading, macroanalysis and close reading

Moretti's (2000) distant reading and Jockers's (2013) macroanalysis establish a framework for investigating literary patterns beyond the scale of individually studied works. Subsequent quantitative literary history has refined this paradigm in three ways central to the present design. Underwood (2019) demonstrates how relational, perspectival modeling across long historical arcs can trace gradual shifts in literary convention without relying on a single canonical narrative. Piper (2018) shows how computational measurements of *topoi*, dispersion and textual similarity make the conditions of interpretive judgment explicit while foregrounding long-term stability and duration alongside rupture. Crucially, Bode (2020) cautions that computational models cannot “model away” the archival, editorial and socioeconomic biases embedded in digitized collections; quantitative literary history must therefore document bibliographic provenance, edition history and selection boundaries rather than treat digital corpora as neutral mirrors of the literary past.

The project combines this macroanalytic perspective with what Jockers (2013) describes as a full-circle return to sustained close reading. Corpus-level observations will guide the selection of passages and poems; their language, form, context and ambiguities will in turn inform the interpretation of the quantitative patterns. Measures of stanzaic organization and repetition will help relate corpus-scale observations to poetic form. A numerical increase in mourning-related bird imagery, for example, would invite examination of whether the bird figures the mourner, represents the deceased, marks the persistence of nature, or simply appears in an elegiac setting. These are different literary relationships that a broad thematic label may obscure.

Close reading informs category development; definitions will be fixed before evaluation.

### 2.2. Motifs, themes and symbolic functions

The conceptual framework draws on Tomashevsky’s “Thematics” (1925; English translation 1965), particularly the relationship between a work’s constituent motifs and its thematic organization, and Curtius’s historical study of inherited *topoi* (2013 edition, chapter 5, “Topics”). These approaches connect recurring elements with textual structure and literary tradition. The present project distinguishes recurrence within a poem from recurrence across works and asks whether a recognizable image performs a comparable function in each context. A recurring lexical unit is not assumed to carry a stable inherited meaning: symbolic function is a text-bound interpretive claim, distinguishable from incidental setting or conventional ornament.

Operationalization rests on three distinctions. First, recurrence across poems establishes a family of related motifs, whereas recurrence within a poem concerns textual distribution. A motif need not recur within an individual text to be significant. Second, frequency and thematic significance are independent: an isolated image can organize a poem's meaning, and repeated imagery can remain primarily descriptive. Third, the co-presence of a motif and a theme does not demonstrate that the motif performs a symbolic function related to that theme.

Literal, figurative and implicit uses will be distinguished, preserving uncertainty. Descriptive and incidental occurrences remain eligible rather than being discarded to produce artificially uniform symbolic categories.

Themes will be assessed independently of the motif where possible, then related to the relevant passage and complete poem. Multiple functions and alternative readings may coexist.

### 2.3. Levels of analysis

| Unit | Role in the research |
|---|---|
| Occurrence | Individual literal or figurative reference, linked to its textual evidence |
| Passage | Immediate context, textual distribution and relationships with neighboring imagery |
| Poem–motif pair | Presence, thematic significance and one or more supported functions for a given family within one poem |
| Historical population | Distribution of motifs, themes and functions across eligible poems in a period |

The poem–motif pair is primary: a poem with bells and birds contributes once to each family, regardless of repeated references. Occurrence-level evidence supports supplementary analysis.

### 2.4. Evidence and interpretive claims

The study distinguishes four levels of evidence: retrieval candidates, computational descriptions of textual distribution or semantic association, contextually supported literary judgments, and historically eligible population estimates. Lexical hits and topic affinities identify material for examination; verified quotations establish textual grounding; neither establishes a motif's symbolic role. The researcher assesses the contextual support and plausible alternatives, and independent reader agreement measures reproducibility rather than a unique correct reading. The enriched feasibility panel supports development decisions, not corpus prevalence, accuracy or historical inference. Uncertain, absent, unassessed and technically failed judgments remain separate. The same evidentiary standard applies to all families. The populations, date confidence, sampling and uncertainty conditions for quantitative claims are specified in Sections 7–9. These principles govern the remaining sections.

## 3. Literature review and research gap

### 3.1. Literary scholarship and historical poetics

The literary foundations of the project concern sound, the representation of nature and the persistence of poetic conventions. Boutin (2002) examines the changing symbolism of bells in nineteenth-century French poetry, providing a comparative precedent rather than direct evidence about English-language traditions. Tomalin (2016) situates literary representations of time within eighteenth-century and Romantic literature, while Kimber (2015) studies the role of bells in recitation and musical melodrama. Placing English-language bell poetry alongside Anglophone sound studies—specifically Romantic auditory culture, temporality and collective listening (Grande and Raz 2023) and Victorian acoustic environments, urban noise and vocal technology (Picker 2003)—situates bells within historically changing soundscapes of ritual, public time and collective life, putting the bell family on equal literary-historical footing with flowers and birds.

Seaton (1995) demonstrates the historical variability of floral conventions, making it inappropriate to treat the language of flowers as a universal symbolic dictionary. Maxwell's (2026) discussion of Victorian floral poetics provides a more specifically literary context, including the association of flowers with poetic identity and vocation, while Parton (2024) offers a comparative approach to floral imagery in Clara Schumann's songs. Expanding this perspective into Victorian ecocriticism and gender-conscious literary history, Moine (2015) examines how canonical and neglected Victorian women poets mobilized botanical, garden and animal imagery to interrogate cultural practices and social identity, and Denisoff (2021) traces late-Victorian “decadent ecology,” where decay, entanglement and anti-pastoral environments unsettle idealized Romantic organicism. Together, this scholarship equips the study to distinguish sentimental consolation, metapoetic self-representation and ecological fragility across botanical and avian verse.

Karlin (2013), particularly the chapter “Hark! Nineteenth-Century Poetry and the Song of Birds,” investigates the connection between avian song and the figure of the poet as singer. Dawson (2022) expands attention beyond the bird as an emblem of human expression by examining the material relationships between humans, animals and environments in poems by Christina Rossetti, Thomas Hardy and Edward Thomas. These complementary approaches provide a basis for distinguishing metapoetic, ecological and other avian functions, and for comparing birdsong with the acoustic imagery of bells and the botanical conventions of flowers.

Bristow (2000), de Groote (2022), Mays (2025) and Carr (2015) contextualize overlapping British literary traditions, while Rudy (2017), Gibson (2011) and Ramazani (2009) frame colonial, settler and transnational English-language poetics. Motif-specific scholarship will be extended during close reading.

### 3.2. Computational literary analysis

Jockers and Mimno (2013) demonstrate the value of large-scale thematic analysis in literary studies, yet applying probabilistic topic modeling to poetry introduces distinct interpretive constraints. Rhody (2012) shows that topic models of figurative verse frequently yield “opaque” clusters that reflect symbolic, affective or rhetorical associations rather than transparent subject headings, requiring close reading to interpret. Building on this insight in a large corpus of Spanish Golden Age sonnets, Navarro-Colorado (2018) demonstrates that poetic topic models extract both overarching themes and recurring poetic motifs, and cautions against aggressive morphological normalization (such as lemmatization) that strips poetic features—a finding consistent with Schofield and Mimno’s (2016) evidence that stemmers offer no reliable improvement in topic coherence and can degrade model stability. Haider and Eger (2019) further examine diachronic semantic change and emerging tropes in historical German poetry, Choi (2023) explores language-model approaches to poetic themes, and Fujita (2022) highlights the methodological importance of textual segment size in poetic topic modeling.

The GOLEM motif dataset (Yarlott et al. 2024) provides a useful precedent for distinguishing meaningful motif use from irrelevant or merely referential matches. Its categories and source corpus are not identical to the present project, but it motivates the need for contextual judgments rather than treating lexical or semantic retrieval as literary identification.

Because poetic recurrence is shaped by verse structure, computational stylistics also motivates explicit formal controls. Classical prosodic theory treats stanzaic division and lineation as constitutive of poetic organization (Fussell 1979), while computational poetics offers methodological precedents for automated stanza classification in Spanish poetry (Pérez Pozo et al. 2022) and character-bigram string-similarity detection of parallel lines in Finnic oral folk poetry (Janicki, Kallio, and Sarv 2023). Both serve as cross-linguistic methodological precedents adapted to English verse rather than direct empirical validation of the present measures. Section 7.3 adapts these structural and repetition controls to separate refrain repetition from cross-stanza dispersion. Houston (2023) examines rhyme-word frequencies in nineteenth-century English poetry and Brysbaert, Warriner, and Kuperman (2014) provide lexical concreteness norms; both offer possible directions for supplementary contextual studies (Appendix C), outside the required formal analysis.

### 3.3. Language models and literary interpretation

Recent computational social science research demonstrates that large language models (LLMs) can assist structured text annotation on bounded tasks (Gilardi, Alizadeh, and Kubli 2023; Ziems et al. 2024), while also emphasizing task-specific validation and documenting substantial sensitivity to prompt wording, repeated inputs and configuration changes (Reiss 2023, preprint). In cultural analytics specifically, Bamman, Chang, Lucy, and Zhou (2024) find that while prompt-based LLMs are competitive with supervised models on well-established literary categories, they perform less reliably on *de novo* theoretical constructs—making them most valuable as intermediary inputs to formal sensemaking rather than standalone arbiters. Addressing how to integrate such outputs rigorously, Karjus (2025) formalizes “machine-assisted quantitizing designs,” pairing LLM-scaled qualitative annotation with explicit unitization, human validation, error-rate accounting and principled statistical modeling.

In literary interpretation, Ichien, Stamenković, and Holyoak (2024) investigate LLM capacity to interpret novel literary metaphors, while Beaufoy and Kjær (2026) examine LLM-assisted identification of interactions between artificial lighting and emotions in French literature from 1838 to 1928. Beaufoy and Kjær provide an especially instructive methodological caution: blind expert evaluation revealed substantially lower agreement with GPT-4o than initial unblinded review, surfacing recurring failure modes—insufficient thematic presence, metaphorical or idiomatic lexical uses, and incidental co-presence without symbolic interaction—alongside a tendency to project contemporary semantics onto historical texts.

These findings directly motivate why comparable prompts, deterministic quotation verification, explicit separation of co-presence from symbolic function, independent masked human readers and held-out reference checks are indispensable in this study. Language models assist motif retrieval and contextual triage under the evidence framework in Section 2.4; prior annotation benchmarks do not certify this project's 48-case panel or local operational scaling gates (Section 8.3), which remain pragmatic design safeguards.

### 3.4. Research gap

Taken together, these three literatures leave an important methodological and literary-historical gap. First, historical poetics offers rich close readings of acoustic, botanical and avian imagery, yet typically studies bells, flowers or birds in isolation and within bounded national or canonical selections rather than comparing human-made sound, botanical life and animal voice within a shared Anglophone historical framework. Second, computational literary studies has established topic modeling, lexical motif detection and stylometric form analysis, but dominant-topic assignments frequently obscure localized motifs (Rhody 2012; Navarro-Colorado 2018), while lexical retrieval rarely separates occurrence, refrain-driven textual distribution and contextually verified symbolic function. Third, emerging LLM-assisted literary studies demonstrate both the promise of scaling contextual reading and the acute risks of unvalidated “automatic close reading” (Bamman et al. 2024; Karjus 2025; Beaufoy and Kjær 2026).

The contribution of *Where Motifs Gather* lies in integrating these established strands—multi-representation retrieval, peer-reviewed verse-form controls, provenance-audited corpus expansion (Bode 2020) and masked, human-audited LLM-assisted close reading—to compare how three symbolically linked motif families retain, diversify or transform their literary functions across 1798–1929, rather than claiming priority for motif extraction or topic modeling.

## 4. Research questions and hypotheses

### 4.1. Central research question

**How do recurring poetic motifs shift their thematic associations and symbolic functions across 1798–1929, beyond what dominant-topic classifications reveal?**

Five question groups organize the existing six question identifiers. The first two establish methodological prerequisites; the last three form the literary investigation.

| Group | Research question |
|---|---|
| **Methodological M1 — Identification (RQ1)** | Which lexical and semantic candidates constitute contextually supported motif occurrences? |
| **Methodological M2 — Model coverage and complementarity (RQ2, RQ6)** | To what extent do dominant-topic and hard-cluster assignments omit supported motifs, and which complementary retrieval signals recover additional supported occurrences or passages at comparable review cost? |
| **Literary L1 — Textual distribution (RQ3)** | How do motif families differ in distribution within poems, and how is this related to detectability after accounting for author, length, form and segmentation? |
| **Literary L2 — Thematic relationships (RQ4)** | Which themes are associated with each family, and which connections express the motif's actual literary role? |
| **Literary-historical L3 — Historical transformation (RQ5; principal)** | How do symbolic functions vary across periods, and which changes are shared or motif-specific, beyond changes in occurrence, general thematic trends and corpus composition? |

RQ5 is the intellectual centerpiece. The methodological questions establish a credible evidence base; RQ3 and RQ4 connect poetic form and contextual meaning to historical interpretation.

### 4.2. Research hypotheses

**H1 — Hidden motifs (RQ2).** A meaningful proportion of supported motif-positive poems will lack the corresponding primary-topic or hard-cluster assignment. Omission will be estimated separately for each family and model. The practical threshold for a substantial omission rate will be specified after the pilot and before evaluation.

**H2 — Textual distribution and detectability (RQ3).** The three motif families differ in their distribution within poems, and less widely distributed motifs tend to be less detectable by global model signals. The family comparison and the association with detectability are separate tests. Preliminary evidence suggests an ordering from bells through birds to flowers; it is not a requirement for the hypothesis to be supported. Length, form, vocabulary and author composition must be accounted for before interpreting the difference.

**H3 — Thematic relationships (RQ4).** The same motif participates in multiple textually supported literary relationships rather than corresponding uniquely to one theme. Some associations will remain informative when compared with general thematic prevalence and broad semantic similarity. Evidence of co-presence alone is insufficient.

**H4 — Historical transformation (RQ5; principal hypothesis).** The distribution of supported symbolic functions conditional on motif presence differs across reliably dated historical periods. The study will examine whether these differences are shared across families or motif-specific. The hypothesis is non-directional; neither secularization nor the replacement of Romantic symbolism by Modernist irony is assumed. Its primary deliverables are four-period weighted descriptive trajectories by family and contextually grounded close readings, supplemented by at most two prespecified binary contrasts selected before accessing evaluation labels (Section 9.4).

**H5 — Method complementarity (RQ6).** Combining independent lexical and semantic retrieval with existing model signals provides additional supported occurrences or passages compared with individual methods at matched coverage or review cost. Retrieval accuracy and interpretive validity will be evaluated separately.

| Hypothesis | Principal evidence and comparison |
|---|---|
| H1 | Supported positives lacking primary or hard assignments; independently assessed references |
| H2 | Verified occurrence distribution; family differences and controlled association with model detection |
| H3 | Claim-specific passages; independent theme assessments; supported links versus incidental co-presence |
| H4 | Dated four-period weighted descriptive function trajectories, close readings and up to two prespecified binary contrasts |
| H5 | Author-held-out evaluation, matched selection budgets and staged missed-by-all controls |

Negative findings will be substantive. Continuity in poetic symbolism, no association between localization and detectability, or a lack of improvement from model combinations would constrain the proposed explanations rather than invalidate the literary question.

## 5. Research corpus and existing infrastructure

### 5.1. Corpus and provenance

The working corpus contains 12,123 retained poem records drawn from 166 source volumes, associated with 89 author labels and operational years from 1798 to 1929. The texts are drawn primarily from Project Gutenberg, supplemented by separately imported author collections. The records are canonical in the sense of being the retained versions within this dataset, not necessarily authoritative critical editions. Author labels may include collective or collection-level attribution.

The existing corpus (Corpus A) combines canonical poetry with an additional selection intended to broaden the range of poetic voices. It is a substantial sample of available digitized poetry, not a representative census. Survival, edition selection, collection availability and author prominence shape its composition. The estimated coverage of roughly 15% of Gutenberg poetry books is a preliminary book-level figure, not the proportion of eligible poems or a verified sampling fraction.

Core A exhibits acute early-period author concentration. Computed across **all retained unique poem records with operational dates** (author-label baseline, before final historical eligibility verification), inverse Simpson concentration ($N_{\text{eff}} = 1 / \sum p_a^2$) is:

| Early operational period | Corpus A poems | Author labels | All-poem $N_{\text{eff}}$ | Largest all-poem author share |
|---|---:|---:|---:|---:|
| 1798–1839 | 1,650 | 15 | 4.40 | 41.1% (Felicia Hemans) |
| 1840–1869 | 2,806 | 20 | 4.06 | 45.5% (Emily Dickinson) |

These baselines will be recomputed after preliminary language, date, duplicate and author-identity reconciliation using the same operational-period rules in both corpora. They are construction-stage diversity measures, not final historical population estimates. Motif-specific early $N_{\text{eff}}$ values (3.67 bells, 3.63 flowers, 4.20 birds for 1798–1839) remain post-freeze diagnostics, never selection targets.

R2 will construct Corpus B, a **purposive, diversity-targeted extension** drawn from remaining eligible Project Gutenberg collections. A preliminary catalog search identified 134 prospective additional sources (Appendix B), which were initially partitioned into two discovery priority waves: **56 early-period candidates (Wave 1: 25 in 1798–1839 and 31 in 1840–1869)** in the original early screening queue, and **78 later-period candidates (Wave 2: 49 in 1870–1899 and 29 in 1900–1929)** in reserve.

The original discovery allocation remains 56 early / 78 reserve (25/31/49/29). The expanded 51-column metadata snapshot contains 82 date-ready candidates (23 early, 59 reserve) and 52 temporal holds (33 early, 19 reserve); all 134 remain pending admission. Four date-ready records suggest provisional screening changes: B017 1798–1839 → 1840–1869; B057 1870–1899 → 1840–1869; B088 1870–1899 → 1900–1929; B133 1900–1929 → 1870–1899. The proposed operational queue is 24/33/48/29 (57 early / 77 reserve), subject to R2 contents confirmation and metadata-only ordering before motif outcomes. Preserve original allocation, all date evidence and pending holds; do not interpret screening priority as a poem date. `screening_order` remains unset until author/region reconciliation.

| Original discovery period | Corpus A source volumes | Original Corpus B candidates | Discovery wave | Indicative ceiling |
|---|---:|---:|---|---:|
| 1798–1839 | 17 | 25 | Wave 1 (Early) | 42 |
| 1840–1869 | 22 | 31 | Wave 1 (Early) | 53 |
| 1870–1899 | 42 | 49 | Wave 2 (Reserve) | 91 |
| 1900–1929 | 85 | 29 | Wave 2 (Reserve) | 114 |
| **Total** | **166** | **134** | **56 Early / 78 Reserve** | **300 (ceiling)** |

These are provisional source-volume allocations, not verified poem-level period assignments. Retrospective editions may contain poems from several periods. The proposed sources have 121 distinct displayed author labels, of which 118 are provisionally classified as new to the core after accounting for existing authors, including collaborative attribution. Author identities require reconciliation, including documented **author gender** as a bounded descriptive metadata attribute (recorded from biographical and bibliographic reference sources where reliably known, while preserving unknown, anonymous and collective attributions; motivated by Moine 2015). The shortlist includes previously underrepresented English-language traditions, notably Canadian, Irish and Australian poetry, together with Indian English-language verse, and broadens coverage of dialectal, devotional, narrative, children's and other verse traditions.

To preserve **strict motif neutrality**, Corpus B replaces a fixed 300-volume quota with an **all-poem diversity stopping gate**, calculated for the combined reconciled Corpus A and admitted Corpus B in each early operational period. No motif counts, model scores or expected findings may guide selection, replacement or stopping.
* **Proposed operational targets (not scientific thresholds):** In both early periods (1798–1839 and 1840–1869), aim for all-poem $N_{\text{eff}} \ge 8$ and largest author share $\le 30\%$, plus at least three additional identified authors per early period with eligible distinct poems and documented literary associations outside Britain/Ireland (US counted as outside and reported separately, with broader colonial/settler traditions prioritized where eligible sources exist). These targets and the candidate order are fixed using bibliographic metadata, the all-poem baseline and candidate supply before examining motif outcomes. Within each early period, prioritize previously unrepresented authors and documented regional gaps; use stable candidate identifiers to break ties. Preserve the recorded order and reasons for any eligibility-based changes.
* **Batch execution and clean stopping:** Screen and extract the reconciled early queue in small batches (10–15 volumes), recomputing all-poem diversity by period, author and region after eligibility screening, deduplication and attribution reconciliation. Use defensible operational period assignments, report uncertain-period records separately, and do not require definitive poem-level archival dating at this stage. If a period meets its targets, prioritize the remaining deficient period. Before consulting the later reserve, conduct targeted Gutenberg replacement searches for rejected or redundant early sources and documented early-period gaps, subject to the same metadata-only criteria and resource cap. Stop early expansion when declared diversity targets are achieved or when eligible candidate supply or the R2 resource cap (75–110 hours) is reached. In 1840–1869, where Dickinson holds 45.5% of 2,806 poems, if candidate supply or the R2 cap is reached before share falls below 30%, the stopping rule triggers cleanly and remaining concentration is handled via author-weighted sensitivity.
* **Later reserve (original Wave 2, reconciled queue):** Later-period reserve candidates are screened only for documented metadata or regional coverage gaps within the same R2 cap. Approximately 300 combined source volumes is an upper ceiling, not a completion condition. Realized Corpus B is frozen before retrieval and evaluation outcomes are used. Retain a screening and replacement log, batch diversity summaries, an admission manifest and the reasons for stopping, including unmet targets.

Book-selection probabilities will not be assigned. Probability sampling applies to poem–motif pairs within the realized corpora (Section 7.1); inference to all Gutenberg poetry is outside the design. The two corpora will remain distinguishable. Cross-corpus exact and near-duplicate detection will prevent the same poem or redundant version from being counted twice; shared authors will be identified rather than treated as independent evidence. Corpus B will provide an out-of-selection robustness comparison, with previously unseen authors forming a further sensitivity subset. The existing corpus is not exclusively canonical, and the extension is not automatically noncanonical; any comparison by canonical status will require a prespecified independent definition. Consistent with Bode’s (2020) critique of treating digitized archives as neutral statistical mirrors, neither corpus nor their union will be described as representative of all English-language poetry.

The computational snapshot is frozen for feasibility reporting. The main historical analysis will be restricted to poems originally composed in English within the study’s 1798–1929 scope; translations and adaptations will be excluded from that population and may be reported separately. Composition dates will be verified where available, with documented admissible dating proxies distinguished from established composition dates. A later collection may supply eligible earlier poetry, but its edition date alone does not establish composition or the first publication of the analyzed text. Eligibility and the historical date used for analysis will be recorded separately in accordance with Section 9.1. The research will consolidate authorship, edition, extraction and duplicate/version decisions before larger sampling. Stable identifiers, text versions, dates and eligibility will be retained, together with SHA-256 checksums for the cleaned digital texts. Exact text identity, near-duplicate similarity and bibliographic edition identity will be recorded separately. Original lineation and stanza boundaries will be preserved for formal analysis; uncertain or reconstructed formatting will be flagged. Two eligibility levels are distinguished: **corpus construction eligibility** covers poetry-collection identity, original-language and preliminary period screening, text quality, duplicate removal and author reconciliation across all records; **historical analytical eligibility** applies the tiered date and version protocol in Section 9.1 to sampled evaluation and comparison cases. Include original English poetry collections or substantial verse works with separable eligible verse, not redundant standalone poems; exclude editorial prose and translations/adaptations from the analytical population. Records with uncertain language or dates are flagged and not silently certified. The diversity gate uses the construction-stage population with defensible operational dates; final historical estimates use verified or admissibly proxied period assignments, with exclusions and sensitivity analyses reported. No corpus-wide manual poem-level dating is required.

### 5.2. Computational representations

Three existing representations will support the research. They will be reused rather than retrained as part of this proposal. During R1, a **bounded preprocessing provenance audit** (capped at 4–6 researcher hours, with no retraining) will inspect the archived pipeline configurations for the frozen Two-Tier, HDBSCAN and D-ETM representations—documenting tokenization, stopword/lemmatization rules, segment-to-poem aggregation, centroid construction and D-ETM missing-profile mechanisms—to establish what the existing models actually represent and whether their target facets provide meaningful motif comparisons. Additional poems will undergo the same extraction, segmentation and embedding procedures and be scored against the frozen facet centroids. Existing primary and hard-cluster assignments will be extended only where the original fitted methods support comparable out-of-sample assignment, retaining abstention and unassigned cases. D-ETM comparisons will include extension poems only if compatible inference under the frozen model and temporal vocabulary is feasible; otherwise they will be restricted to eligible poems with existing profiles. Coverage and comparability will be reported separately for the two corpora.

| Method | Description and role |
|---|---|
| Two-Tier hierarchy | 13 broad categories, 35 intermediate categories and 59 finer semantic facets. The primary facet summarizes dominant content. |
| HDBSCAN-derived hard assignments and centroid affinities | Hard assignments group similar text representations; continuous affinity scores measure resemblance to facet centers, allowing secondary and passage-level comparisons. |
| Dynamic Embedded Topic Model (D-ETM) | 30 probabilistic topics with evolving word distributions; 9,543 available poem profiles provide complementary historical context. |

HDBSCAN groups dense regions of embedding space and leaves some texts unassigned (Campello, Moulavi, and Sander 2013). Its hard assignment and the Two-Tier primary facet are distinct signals. The continuous scores in the corrected export are clipped cosine similarities to the fitted facet centroids, not HDBSCAN membership probabilities or probabilities of literary motif presence. Embedding-based topic modeling such as BERTopic provides relevant methodological context (Grootendorst 2022), but evaluation will use the actual archived implementation.

D-ETM (Dieng, Ruiz, and Blei 2019) will be interpreted using time-specific vocabulary and representative texts. Its 2,580 missing profiles (21.3%) will not be imputed as zeros; comparisons will use common eligible subsets and examine missingness. D-ETM profiles are available for 112 of the 120 common feasibility cases (38 bells, 39 flowers and 35 birds).

## 6. Preliminary findings and feasibility

Completed computational pre-research establishes substantial candidate populations, exact-offset segmentation, existing model outputs and a common annotation procedure. The results below describe the frozen core corpus and a stratified development sample.

### 6.1. Candidate populations and historical coverage

| Operational period | Corpus poems | Bells | Flowers/gardens | Birds |
|---|---:|---:|---:|---:|
| 1798–1839 | 1,650 | 264 | 829 | 703 |
| 1840–1869 | 2,806 | 245 | 835 | 704 |
| 1870–1899 | 3,413 | 253 | 916 | 840 |
| 1900–1929 | 4,254 | 227 | 1,167 | 1,026 |
| **Total** | **12,123** | **989** | **3,747** | **3,273** |

The three families yield 8,009 lexical poem–motif pairs across 5,581 distinct poems (46.0% of the corpus). Direct-tier vocabulary identifies 855 bell, 2,788 floral and 2,294 avian candidates; contextual assessment remains necessary.

Early candidate rates are high, but Felicia Hemans accounts for 48.1% of bell, 48.3% of floral and 43.7% of avian candidates (307 of 703) in 1798–1839. Historical interpretations require author, length and form controls.

### 6.2. Textual distribution

| Measurement | Bells | Flowers/gardens | Birds |
|---|---:|---:|---:|
| All lexical candidates | 989 | 3,747 | 3,273 |
| Multi-segment recurrence, all candidates | 249 (25.2%) | 1,606 (42.9%) | 1,203 (36.8%) |
| Multi-segment candidates with a direct hit | 849 | 2,765 | 2,271 |
| Recurrence counting only direct-tier hits in that population | 200 (23.6%) | 1,022 (37.0%) | 682 (30.0%) |
| Median fraction of segments with lexical matches | 12.5% | 25.0% | 20.0% |

Birds provide an intermediate recurrence case between bells and flowers, even when only direct hits are counted. Vocabulary, segment boundaries and length may affect these measurements; recurrence is not literary centrality.

### 6.3. Model intersections and matched-budget comparisons

| Model signal | Bell candidates ($n = 989$) | Floral candidates ($n = 3,747$) | Avian candidates ($n = 3,273$) |
|---|---:|---:|---:|
| Two-Tier primary facet | 60 (6.1%) | 466 (12.4%) | 186 (5.7%) |
| Hard assignment | 44 (4.4%) | 626 (16.7%) | 215 (6.6%) |
| Weighted mean affinity $\ge 0.65$ | 9 (0.9%) | 294 (7.8%) | 78 (2.4%) |
| Maximum affinity $\ge 0.65$ | 170 (17.2%) | 1,335 (35.6%) | 638 (19.5%) |

Comparison facets are F56 (bells), F04/F46/F53 (flowers) and F06 (birds). Intersections are not recall; the 0.65 maximum score selects more poems than the weighted mean, requiring matched budgets.

| Family | Equal selection budget | Weighted mean overlap | Maximum overlap | Adjusted affinity overlap |
|---|---:|---:|---:|---:|
| Bells | 31 | 9 | 29 | 28 |
| Flowers | 464 | 294 | 405 | 367 |
| Birds | 91 | 78 | 91 | 88 |

Maximum-affinity selections have higher lexical overlap at these budgets, motivating the independent retrieval comparison in R3.

The strong correlations among raw facet affinities (mean pairwise correlation approximately 0.697) and concentration of joint selections in a small subset of poems motivate specificity analysis. Background adjustment can substantially change apparent associations; its accuracy remains to be assessed.

### 6.4. Harmonized annotation feasibility

A common stratified development panel comprises 120 poem–motif pairs (119 distinct poems), with 40 pairs per family and ten per family in each of the four operational periods. Within each family–period combination, four cases are direct lexical candidates, two ambiguous-only, two model-only and two selected by neither method. All cases were processed with the same Qwen2.5 14B checkpoint (Q4_K_M), shared literary codebook, structured annotation procedure and deterministic evidence verification. A dimension-specific admission policy assesses individual judgments and claims rather than rejecting an entire case when one interpretation is unsupported.

| Uniform analysis | Bells | Flowers/gardens | Birds | Total |
|---|---:|---:|---:|---:|
| Selected pairs | 40 | 40 | 40 | 120 |
| Present | 22 | 28 | 29 | 79 |
| Absent | 8 | 4 | 4 | 16 |
| Unresolved presence | 10 | 8 | 7 | 25 |
| Usable presence/absence judgments | 30 (75.0%) | 32 (80.0%) | 33 (82.5%) | 95 (79.2%) |
| Retained symbolic-function proposals | 10 | 4 | 16 | 30 |
| Cases with at least one function proposal | 9 | 4 | 14 | 27 |

The uniform analysis is the principal comparative feasibility result. Of 120 cases, 76 are fully admitted and 19 partially admitted under the dimension-specific policy. Among the 79 admitted positives, 68 have complete function assessments, including 42 with no supported function; 30 retained proposals occur across 27 cases. A retained proposal may belong to a case whose overall function assessment remains incomplete. The numbers distinguish technical admission from interpretive completeness. All 51 positive bell and bird cases have admitted acoustic-status assessments, which may indicate sound, silence, non-acoustic imagery or unspecified status rather than the presence of sound itself.

Of the 25 unresolved presence cases, 20 carry an explicit model judgment of uncertainty; five carry raw positive judgments with no admitted evidence reference. There were no final technical-failure cases. Explicit uncertainty does not establish genuine literary ambiguity: R1 will distinguish ambiguity, incomplete context and model/evidence-selection limitations. A supplementary bounded repair procedure addressed five cases using the same model. It recovered three positive judgments and one additional function proposal, yielding 98 usable presence/absence judgments (82 present, 16 absent, 22 unresolved) and 31 function proposals across 28 cases. Both analyses concern the same 120 cases, not independent samples. Deterministic verification reproduced the reported counts.

Function proposals were retained for 4 of 28 floral positives (14.3%), compared with 9 of 22 bell positives (40.9%) and 14 of 29 avian positives (48.3%). The lower floral yield is a substantive development signal for R1: it may reflect descriptive usage, conventionalized floral mechanisms (such as transience, seasonal mourning, domestic enclosure or metonymic setting) being under-coded if the codebook or model favors overt personification or acoustic agency, or shared model limitations (Section 8.3). The balanced 48-case masked review is prepared but not yet completed. These yields motivate the sample-size scenarios in Section 9.4; they are not estimates of researcher-supported function prevalence.

### 6.5. Remaining research constraints

The independent segmentation comprises 103,830 exact-offset analysis blocks. Unresolved original model-segment mappings will not be treated as exact passage evidence. A bounded 24-case historical source audit found publication and text-version discrepancies, including cases crossing period boundaries; it is not a corpus-wide dating validation. Historical inference requires separately adjudicated dates and text versions. Computational pre-research is complete, with independent literary assessment and historical verification assigned to the research phase.

## 7. Research methodology

### 7.1. Independent retrieval and sampling

Lexical retrieval will use versioned lists of terms and phrases. Relatively specific terms will be distinguished from ambiguous expansions; both will require contextual assessment.

| Family | Illustrative lexical rules | Contextual ambiguities |
|---|---|---|
| Bells and chimes | bell, belfry, chime, knell, toll | toll as a payment; peals of laughter; unrelated bellows |
| Flowers and gardens | flower, lily, rose, petal, blossom, garden | rose as a verb; figurative bloom; garden settings without floral imagery |
| Birds and birdsong | bird, nightingale, skylark, thrush, raven, cuckoo, dove | swallow as a verb; crow as a verb; non-avian wings; song without birds |

Versioned lexical rules will handle spelling variants, plurals and word boundaries. The narrow `avian_sound` rule retrieves only 15 distinct candidates; birdsong must be assessed contextually. Function words such as *mourning* or *freedom* will not be required for retrieval. Consistent with the title-evidence policy in Section 7.2, body-based retrieval remains the primary selection mechanism; poems in which a motif appears exclusively in an authorial title are tracked separately from body-supported principal cases, and motifs appearing only in editorial headings are not automatically eligible.

Independent semantic retrieval will search passages by similarity to motif descriptions and verified examples, allowing retrieval without the exact lexical term. It will be developed separately from the existing target facet scores, without using predicted historical functions as retrieval requirements. Candidate sets will retain their provenance, so lexical, semantic and model-only contributions remain distinguishable.

The evaluation sampling frame comprises construction-eligible poem–motif pairs in the realized core and extension corpora, with preliminary operational dates and unresolved eligibility flags; historical analysis applies the additional date, version and original-language checks in Section 9.1. Within each corpus, probability samples will cover direct lexical candidates, ambiguous-only candidates, overlapping selections, semantic/model-only candidates and missed-by-all cases. Mutually exclusive strata, frame sizes and inclusion probabilities will be recorded in a sampling allocation register. Development and evaluation cases will be separated by author where feasible; shared poems and near-duplicate versions will remain in the same partition, and any structural impossibility of an author-disjoint split will be reported explicitly rather than silently leaking cases. Previously examined cases are development material.

#### Staged missed-by-all audit

The missed-by-all stratum serves primarily as an **upper-bound check on residual motif prevalence among unselected pairs**, not as a source of positive examples for function modeling. Define the missed-by-all pool only after lexical, independent semantic and existing topic/affinity retrieval are frozen, retaining eligible pairs without a model profile rather than treating missing model scores as zero. Draw a simple random sample of **30 missed-by-all pairs per family (90 pairs total)** across the combined construction-eligible missed pool, or census if smaller. Record each sampled pair’s family, corpus, operational period and inclusion probability; retain poem-level dependence when a poem is sampled for multiple families. The primary audit supports family-level residual prevalence, not separately precise period-specific bounds.

Under a simple binomial approximation, zero supported positives (all resolved) gives a one-sided 95% upper bound of $1 - 0.05^{1/n}$:

| Per-family sample | Total across families | Upper bound if zero positives and all resolved |
|---:|---:|---:|
| 30 (initial fixed stage) | 90 | 9.50% |
| 60 (conditional maximum) | 180 | 4.87% |

Zero observed positives do not establish zero residual prevalence. This is residual prevalence within the missed pool, not the overall false-negative rate or overall recall: multiply by missed-pool frame size and propagate missed-by-all sampling uncertainty into population estimates of motif prevalence, recall and symbolic-function prevalence alongside retrieved-stratum estimates. Use exact hypergeometric limits for finite simple random samples where appropriate; for unresolved cases, report best/worst-case counts and conservative intervals rather than counting them as absent. Where propagating missed-pool uncertainty renders full-population historical estimates too wide to interpret reliably, report explicitly restricted **retrieved-population estimates** alongside the omission diagnostic.

**Prespecified follow-up rule:** If at least one supported positive or at least three unresolved presence judgments (10% of 30) remain after standard assessment in a family’s initial audit, investigate omission mechanisms and, if resources permit, draw 30 additional non-overlapping random cases in that family (maximum 60 per family). For a smaller census, investigate all unresolved cases without additional sampling. Otherwise expand only if additional precision was declared a priority before outcomes were viewed and the assisted-review budget permits. The initial fixed-stage estimate remains the primary design-based result; outcome-triggered follow-up is a separate diagnostic, not naively pooled with the first stage. A combined estimate would require a valid prespecified sequential sampling and inference design. Every additional audit pair displaces one planned, not-yet-drawn retrieved pair within the fixed total unless additional assessment capacity is justified within Section 12’s resource cap; the allocation branches are prespecified as described below. The nominal 4.87% fixed-size bound is not asserted after adaptive stopping.

#### Annotation budget and allocation

The provisional working target is **500–600 newly evaluated poem–motif pairs**, inclusive of the **90 initial missed-by-all pairs** (consuming 15%–18% of the working budget rather than 30%–36%), with shared R3–R5 assessments rather than separate annotation campaigns. A conditional maximum of **900 pairs** is permitted only if model-assisted review achieves the timing and resource conditions in Section 12.

| Total newly reviewed pairs | Missed-by-all audit | Retrieved pairs | Retrieved pairs per family $\times$ period cell (if balanced) |
|---:|---:|---:|---:|
| 500 | 90 (revised initial) | 410 | 34.2 |
| 540 (illustrative planning) | 90 | 450 | 37.5 |
| 600 | 90 | 510 | 42.5 |
| 900 (conditional maximum) | 180 (max) | 720 | 60.0 |

Remaining retrieved pairs (410–510 under the working target) are allocated across mutually exclusive retrieval strata by family, period and corpus using known inclusion probabilities, oversampling underrepresented periods, Corpus B and non-dominant authors while maintaining coverage of all cells. Before opening any evaluation labels, freeze the planned allocation and any permitted audit-expansion branches using candidate frame sizes, reader-locked development yield ranges, author distribution, date confidence and measured effort (documented in the historical precision forecast). Reserve any conditional audit capacity before drawing the retrieved sample. If initial audit outcomes determine the permitted allocation branch, finalize that branch before drawing retrieved cases, with random selection and known conditional inclusion probabilities in each retrieved stratum; retain the initial audit probabilities unchanged and use a variance procedure respecting both sampling stages. Do not remove already reviewed retrieved cases to make room for follow-up. The historical contrast plan is locked before even the initial audit labels are opened; neither target guarantees statistical adequacy for multivariable modeling. No exhaustive manual review of the candidate pool is planned. The initial audit and retrieved-stratum sample together support the primary population estimates: apply the same contextual, theme and function assessment to all confirmed missed-by-all positives as to retrieved positives, and independent theme assessment to comparison negatives as required by Section 9.2. Date-check the sampled cases used in historical estimates under Section 9.1. Initial audit weights are the inverse of the family-specific sampling fraction (pool size divided by sample size); retrieved-pair weights reflect the frozen stratum-specific probabilities. Report any function or date assessments that cannot be completed rather than treating them as negative. Follow-up audit cases remain supplementary unless a valid combined estimator is specified in advance.

### 7.2. Contextual assessment and textual evidence

The researcher will lead contextual assessment. The workflow explicitly separates **LLM-assisted motif identification and evidence localization** (screening candidate presence, isolating verbatim text spans and flagging candidate contextual links) from **researcher-led symbolic-function interpretation** (determining supported thematic relationships, symbolic functions and historical readings). Model-assisted contextual annotation after the R3 readiness check will use the common procedure established with Qwen2.5 14B in pre-research and assessed across additional models in R1, with a shared codebook and prespecified family-specific criteria. Qwen2.5 14B remains the baseline; the choice of primary model or limited supplementary use of other models will be justified from the paired R1 results and fixed before subsequent evaluation. For each sampled poem–motif pair, the procedure will record presence, absence or uncertainty; subtype and expression; textual distribution and thematic significance; independently identified themes; and supported motif–theme relationships and symbolic functions. Bell and avian cases will also distinguish actual, imagined or recalled sound, silence and other non-acoustic or unspecified imagery.

The two-stage procedure first selects textual evidence, then proposes interpretations using verified passages and the poem's context. Exact offsets and stable evidence identifiers connect each claim to the canonical text. A passage may support several claims, but its relevance to each must be assessed separately. Long poems are processed in token-aware windows with explicit coverage; a local negative cannot establish whole-poem absence. Quotation recovery requires verified canonical matches, and formatting changes and unresolved matches are documented.

Dimension-specific admission preserves valid presence judgments when particular subtypes, themes or functions remain unresolved. A completed assessment finding no supported function is distinct from an incomplete assessment. Researcher assessments determine supported functions for historical analysis under Section 2.4.

#### Treatment of title-only and title-supported motifs

To preserve comparability with existing body-based retrieval results while respecting genuine authorial titles, motif evidence is classified consistently across retrieval, contextual assessment and title diagnostics:

| Motif evidence | Analytical treatment |
|---|---|
| Explicit motif in poem body | Principal analysis |
| Implicit motif in body clarified by title | Principal analysis |
| Motif exclusively in authorial title | Separate supplementary analysis |
| Motif appearing only in editorial heading | Not automatically eligible |

#### Anachronistic semantic projection and periodic blind audits

Two ongoing safeguards govern production annotation:
* **Historical semantic projection check:** During refinement and production adjudication distinguish textually/historically supported claims, explicitly framed modern critical readings with textual justification, and unsupported historical projection. Contemporary analytical frameworks are legitimate; claims about historical meanings, conventions or intentions require textual evidence and historical scholarship when materially dependent on context. Record evidence, possible projection, framing, alternative and disposition; reject or leave unresolved unsupported claims, not modern criticism as such.
* **Periodic blind audits and anchoring suspension:** Randomly designate 10% (round up; optionally 15% under prespecified criteria and available hours) of otherwise assisted production pairs before model-output exposure, distributed across production batches and families. Read independently, record and lock presence, significance, themes, functions, evidence and uncertainty; reveal the same frozen model proposal; record post-exposure judgments, changes, rationale and new evidence. Distinguish supported revisions, unsupported shifts toward the model, unchanged and unresolved judgments. Preserve both versions. Count each pair once; held-out references and initial missed-by-all audits remain independent, and are not automatically counted as ongoing paired audits. Report by family/dimension the agreement, unsupported-shift rate (unsupported shifts / comparable audited judgments), unsupported-positive rate and uncertainty changes with denominators. R1 calibrates tolerances, minimum audit counts, aggregation window and action rules from locked reader consistency and paired development checks before evaluation. If evidence is too sparse to calibrate, restrict assistance rather than invent thresholds. Suspend affected family/dimension on material deterioration, quarantine and blindly reassess affected batches, revert to researcher-led review and require fresh held-out validation or fallback before resumption. This monitors anchoring susceptibility, not a causal estimate of model-induced bias.

The selected model checkpoint or checkpoints, shared prompts, codebook, annotation schema, coverage and evidence criteria will be frozen as a candidate production protocol at the end of R1. R2 may proceed with corpus construction, formal measures and retrieval, but large-scale model-assisted contextual interpretation requires the independent R3 readiness check in Section 8.3. Any substantive protocol change must be documented and applied consistently across affected families; reference cases used to guide the change become development material and a fresh held-out subset is required before assisted scaling. If resources do not permit fresh validation, use the researcher-led fallback. Earlier development runs and adaptive repairs remain separate from the principal uniform comparisons.

### 7.3. Textual distribution and thematic significance (H2)

Measures will include occurrences per poem and per 100 words, segment coverage and multi-segment recurrence, distinguished from literary significance.

Stanzas, or four-line blocks where needed, provide the primary segmentation. Sensitivity analyses will distinguish fallback cases, short lyrics, narrative poems, single-segment texts and direct-only occurrences.

Detection will be modeled against distribution, length, form, segment count, family and author, separately from family differences in recurrence.

#### Required formal controls and priority hierarchy

Two feature families are adapted from the project's *Stylometric Metrics Handbook: Theoretical, Mathematical, Statistical, and NLP Formulations* (internal methods documentation, Appendix A), drawing on classical prosodic theory (Fussell 1979) and cross-linguistic computational precedents for Spanish stanza classification (Pérez Pozo et al. 2022) and Finnic parallel-line string similarity (Janicki, Kallio, and Sarv 2023). Those external studies are methodological precedents adapted to English verse, not direct validation of the proposed English-poetry measures. They address H2 directly and provide a limited formal sensitivity analysis for H4, organized by analytical priority:

| Measure | Revised priority | Operational role |
|---|---|---|
| Total word count | Essential | Core exposure control for H2 and H4 |
| Line and segment counts | Essential | Core structural and segmentation exposure controls |
| Strophic architecture | Principal structural control | Regular, variable or undivided architecture from original lineation |
| Stanza-length sequence | Principal structural control | Preserved stanza-length signature; distinguishes structure from genre |
| Stanza regularity | Supporting structural control | Captures isometric/regular vs. heterostrophic organization |
| Mean line length | Supplementary | Mean words per line; checked for collinearity with word/line counts |
| Exact refrain detection | Principal H2 diagnostic | Separates verbatim refrain repetition from cross-stanza recurrence |
| Character-bigram parallelism | Supplementary H2 diagnostic | Approximate near-parallel line grouping ($d_{\cos} < 0.30$ development parameter) |
| Semantic development through repetition | Close-reading investigation | Evaluates how repeated lines shift or deepen literary meaning |

Strophic architecture will use original lineation, not four-line fallback blocks. Short undivided lyrics and long continuous verse will be distinguished using length; uncertain layout is flagged. Stanza patterns are not automatic genre labels. Before fitting any adjusted H2 or H4 models, check **predictor redundancy** and collinearity among total word count, line count, segment count, mean line length and related structural measures so algebraically coupled terms are not entered simultaneously without justification (Section 9.4).

Raw recurrence counts all motif-bearing segments. Exact refrain repetitions and approximate near-parallel lines will also be grouped, treating the handbook's character-bigram cosine-distance threshold of $d_{\cos} < 0.30$ strictly as a **development parameter requiring validation** on English verse (with threshold sensitivity and checks of motif-bearing membership), rather than a universally established threshold. Report whole-poem parallelism, motif-bearing parallelism, and **repetition-adjusted textual recurrence** as separate measures. Explicitly distinguish **formal repetition** from **repeated or developing literary meaning**: repeated refrains remain meaningful literary devices whose semantic development is evaluated through close reading rather than collapsed into an automated count. Missing line anchors remain missing.

R1 will check these formal measures against locked judgments and inspect a small set of layout and refrain cases. Definitions are frozen before evaluation. Both families are computed consistently for the two corpora; expensive pairwise comparisons on very long poems may be handled with indexed or bounded candidate matching whose coverage is documented. Dependency-based semantic distance, concreteness, terminal/rhyme ratios and phonetic diagnostics are deferred to optional Appendix C; no required pipeline depends on them.

### 7.4. Comparing computational signals (H1 and H5)

To evaluate model coverage without conflating technical gaps with analytical misses, every supported motif-positive poem is classified into one of **four mutually exclusive model statuses** for each representation:

Technical availability and computational selection precede literary omission. For discrete assignments use target assigned, other assigned, abstained/unassigned, missing compatible output; for continuous affinities use selected, not selected, missing score at the locked threshold/budget; for D-ETM use profile available/unavailable, with motif-specific detection only if a mapping is validated. R2 logs these statuses by method and corpus. R3 joins supported presence labels: among comparable covered motif positives distinguish detected, omitted by alternative assignment, and abstained; report missing coverage separately, never as omission or zero. State denominator and optionally report end-to-end non-detection including abstention. D-ETM remains contextual on common-profile subsets.

The centroid affinities will be compared using length-weighted mean, maximum and background-adjusted scores. Maximum pooling may recover a strong local signal obscured by averaging, but can also favor long poems with more opportunities for high scores. Affinities are not probabilities of motif presence.

Background adjustment will examine whether a facet score is distinctive relative to the poem's general semantic affinity. A poem close to many unrelated facet centers may appear to contain a strong thematic relationship without specific textual support. Raw and adjusted rankings will be compared at matched budgets, with candidate coverage, uncertainty and sensitivity to thresholds reported.

D-ETM provides broader dynamic thematic context on common eligible subsets, not primary local motif detection.

Evaluation will compare precision (the proportion of selected cases that are supported positives), recall (the proportion of supported positives retrieved), omission, additional supported passages and review effort. Population estimates will use appropriate sampling weights; naive metrics from the enriched pilot will not be generalized. Methods will be compared at equal numbers of reviewed poems or comparable measured review cost. Additional model-only candidates must be assessed for genuine implicit or figurative references rather than assumed relevant because of similarity. Thresholds and any combination of methods will be selected on development data and frozen before held-out evaluation.

### 7.5. Thematic and symbolic analysis (H3)

Themes will be assessed without knowledge of the computational motif scores. The motif's relationship to an identified theme will subsequently be characterized as direct, contextual, incidental, absent or uncertain, with passage-specific evidence. A poem about death that mentions a bird is not automatically a poem in which the bird symbolizes death. A supported connection requires the text to establish the motif's role.

The initial interpretive framework will consider remembrance, mourning, poetic expression, transcendence, renewal, identity, freedom and uncertainty, alongside candidate floral mechanisms such as transience/ephemerality, seasonal mourning or renewal, domestic enclosure and metonymic association. These are candidate categories, not an exhaustive or fixed symbolic vocabulary. Personification, speaking or represented sound is explicitly **not** required for symbolic function. After the masked development judgments and controlled floral title experiment are locked, planned R1 codebook refinement (Section 8.3) will establish a documented crosswalk that explicitly distinguishes **theme**, **symbolic function** and **interpretive mechanism**, defines title-only versus title-supported motif evidence (Section 7.2), and supplies positive, negative and ambiguous boundary examples across all three motif families. Additional or more specific functions may emerge. A common set of sufficiently comparable categories will enable cross-family comparisons, supplemented by family-specific functions. For example, metapoetic voice may be shared by bells and birdsong, while cultivated space may have a distinctive role in garden imagery.

Close readings will examine formal features, rhetorical devices, lyric voice and intertextual references. For bells and birdsong, distinguish represented sound, recalled or imagined sound, silence and non-acoustic imagery through the text. Select representative and contradictory cases across authors and periods, including cases outside expected dominant-topic assignments. Refrains and stanzaic organization will inform these readings; computational semantic and acoustic features are optional only (Appendix C). Co-occurring motif families will be considered where the text warrants it, without a separate network project.

## 8. Validation and conditions for literary claims

### 8.1. Masked development review and second reader

Before launching masked human assessment, the project will seek a named, consenting second reader familiar with literary analysis with a firm 5–8 hour commitment (plus brief coordination) as a **gate for independently validated literary assessment**, not a prerequisite for all computational or exploratory work.

R1 begins with the prepared 48-case panel (16 per family, one per period–retrieval-stratum combination). The primary researcher independently assesses presence, subtype, expression, textual distribution, significance, themes, links and functions, with supporting quotations and alternatives. The primary reviewer repeats the assessment in a new order at least 14 days after the actual first-round lock. The second reader independently assesses a prespecified overlap of 24 cases (eight per family, two per family–period cell; retrieval strata balanced across periods), provided with the codebook, neutral training examples outside the 48 cases, and an independent randomized packet. Independent overlap is prioritized over the delayed repeat assessment if resources conflict; independence will never be simulated with an LLM.

Both readers receive the complete poem and its original title, where available, because the title is part of the literary text and may frame its imagery. Author, date and publication metadata, model outputs, stylistic scores, retrieval strata and earlier judgments remain hidden. Untitled poems remain untitled; editorial identifiers are not presented as authorial titles. Recognized poems and familiarity are recorded. Both readers' judgments are locked independently before discussion. Inter-rater agreement (observed agreement, dimension-specific denominators, and chance-corrected agreement where meaningful), intra-rater consistency and model–reader agreement are reported separately. Adjudication preserves prior labels, alternatives and unresolved differences. If no second reader is secured for independent assessment, R1 cannot support inter-rater validation; the project proceeds only under the single-reader exploratory fallback in Section 8.4 (R2 screening may still run concurrently).

### 8.2. Paired model comparison and controlled title-inclusion ablation

Qwen2.5 14B remains the uniform baseline. Gemma 3 12B, Phi-4 14B and Mistral NeMo 12B independently assess the same 48 pairs (144 new model–case assessments) with equivalent texts, codebook, evidence requirements and two-stage procedure. Record exact checkpoints, quantization, decoding, source coverage and technical failures; apply the same evidence verification and dimension-level admission rules. Use Qwen's existing uniform results for the matched subset; preserve the original 120-case panel and supplementary repair separately. To maintain the four-model comparison on equivalent inputs, the three new checkpoints first receive the same title-blind texts as the original Qwen baseline. Models work independently and are locked before reader/model alignment, with no selective substantive retries. Compare paired presence tables including unresolved outcomes, dimension-specific agreement, claim equivalence and passage relevance, with family-specific denominators. Model choice is based on contextual support, evidence quality, uncertainty and measured cost rather than majority vote or function yield.

**Fixed 16-case floral title-inclusion ablation:** Because human reviews are title-inclusive while the four-model benchmark is title-blind, model–reader comparisons on the 48-case benchmark measure agreement under documented asymmetric input conditions. After locking all independent human judgments and selecting a provisional primary model, run that single checkpoint **with original titles** on all **16 floral development cases**, paired against its title-blind outputs (changing title availability only: identical text version, windows, codebook, prompt instructions, checkpoint, settings and validation, with source offset coordinates remaining body-based and token coverage verified so added titles do not truncate text). Distinguish genuine authorial titles from editorial labels or first-line headings, applying the consistent four-way title-evidence classification in Section 7.2 (explicit body motif and title-clarified implicit body motif in principal analysis; authorial title-only motifs in separate supplementary analysis; editorial-heading-only motifs not automatically eligible). Log paired transitions in presence, significance, themes, function and evidence support—including deterioration, unchanged and unresolved cases. Complete the title-blind benchmark, lock independent human judgments and select a provisional primary model before the title ablation. Keep the original codebook unchanged through both title conditions, then conduct any floral codebook refinement. If a substantive revision is necessary before the ablation, rerun both title conditions under the same revised codebook; archived outputs from a different version cannot serve as the paired control. *(If budget permits, a small prespecified bell/bird title-sensitive subset may be added as exploratory evidence; a full 48-case title-inclusive benchmark is not required.)*

This 16-case floral ablation is a development diagnostic, not an independent validation of all three families; it cannot establish the 48-case overall presence gate for a title-inclusive configuration. If a title-inclusive protocol is selected, title-sensitivity for bells and birds and overall readiness of the final frozen configuration must be examined on the held-out R3 reference set before large-scale assisted interpretation. A small paired title-blind comparison on prespecified bell and bird reference cases may assess title effects; no floral-only result is extrapolated to all families.

The four checkpoints occupy a similar parameter range. If the locked floral judgments reveal shared model limitations after the title diagnostic and resources permit, a single larger instruction-tuned model (or a reasoning-tuned checkpoint if larger-model access is impractical) will assess all 16 floral development cases independently under the same evidence criteria. The checkpoint and budget are fixed before viewing its outputs; the comparison remains exploratory and cannot isolate capacity causally from training, architecture or tuning. The optional diagnostic is capped at 16 extra case assessments, is not a prerequisite for R1 completion, and is omitted first if time is constrained.

### 8.3. Floral diagnostic and readiness gates

After all required independent judgments are locked and the controlled title ablation is complete, audit the 16 floral development cases alongside the bell and bird cases to test whether the archived 4/28 floral function-proposal yield (14.3%) reflects genuinely descriptive/incidental setting, conventionalized floral imagery (ephemerality, seasonal mourning/renewal, domestic enclosure, metonymy) being under-coded if the codebook or model privileges overt personification or acoustic agency, insufficient context, model-specific omission, shared model omission, or defensible interpretive ambiguity.

Maintain a case-level diagnostic ledger governing the **planned R1 codebook refinement** (retaining the original frozen codebook version intact without finalizing a new taxonomy prior to locked independent review). The R1 refinement procedure must satisfy six requirements:
1. Explicitly distinguish **theme**, **symbolic function** and **interpretive mechanism** (e.g., personification, metonymy, acoustic framing, conventional emblem).
2. Explicitly define **title-only** versus **title-supported** motif evidence in alignment with Section 7.2.
3. Include **positive, negative and ambiguous boundary examples** for every refined category.
4. Classify each disagreement by source: **codebook ambiguity**, **insufficient evidence**, **model limitations** or **genuine literary ambiguity**.
5. Incorporate **anachronistic semantic projection checks** into the diagnostic ledger to flag and exclude unsupported contemporary interpretations imposed on historical verse.
6. Test the revised codebook on development cases **across all three motif families** before freezing it for held-out R3 validation.

Do not tune the codebook to equalize yields across families; if the codebook changes, document old and new versions, apply changes consistently to all families in the frozen production protocol and validate on separate reference material without overwriting the original panel. R1 will use the required formal controls and textual close reading, not a new dependency or pronunciation pipeline.

The following are prespecified **operational gates**, not claims of validated accuracy or statistical significance:

| Gate | Criterion and response |
|---|---|
| Presence usability | Selected model-assisted procedure should yield at least 85% usable presence judgments overall ($\ge 41/48$) and at least 75% in each family ($\ge 12/16$) on the matched development configuration; count all failures and unresolved cases. No unsupported positive or negative is promoted to meet the target. |
| Evidence and reader comparison | Every admitted positive has verified source evidence; every admitted absence meets whole-text coverage. Report model–reader confusion tables and unresolved causes, including false or unsupported positives, and agreement on the independent 24-case overlap. Investigate all substantive disagreements. |
| Interpretive scope | Freeze a small shared function vocabulary and family-specific categories only where the text and reviewers support substantive equivalence. If function agreement is weak, prioritize researcher-led assessments and narrow quantitative contrasts. |
| Workload | Record minutes by case type, review burden, unresolved rates and expected historically eligible positive/negative yields. After independent judgments are locked, time a bounded model-assisted verification exercise on development cases, including reading, evidence checking, disagreement resolution and recording; use the measured assisted workload rather than assume a speed gain. Set the evaluation allocation and historical contrast plan before R3–R5; use Section 9.4 to decide whether modeling is feasible. |

**Prespecified anchoring-deterioration and suspension criteria:** Before R3–R4 production evaluation opens, R1 will record numeric tolerances for the periodic 10% (optionally 15%) blind audits (Section 7.2) calibrated to the primary reader’s locked intra-rater consistency and model–reader baseline. Material anchoring deterioration is triggered if a blind audit shows (a) a prespecified drop in blind-vs.-assisted agreement relative to R1 intra-rater consistency, (b) systematic drift toward model-proposed functions or presence judgments that lack independent textual support, or (c) an unsupported-positive rate exceeding the R1-calibrated tolerance. If triggered, model-assisted interpretation is **suspended** for the affected dimension or family, prior affected batch assessments are audited blind, and subsequent production reverts to researcher-led unassisted assessment.

The 85% threshold is a scaling criterion for the selected workflow, not an obligation to eliminate genuine uncertainty. Failure to meet it does not invalidate the literary project; use independent retrieval and researcher-led assessment, narrow the sample or restrict the role of the model. The 48-case development panel is not held-out validation. **Authorization for assisted interpretation:** At the start of R3, assess the frozen final protocol on an initial held-out reference subset of the shared evaluation sample, with author separation where feasible, no previously examined or near-duplicate cases, and known inclusion probabilities. Plan for up to 48 reference pairs (aim for 16 per family across the four periods and available retrieval strata); freeze the allocation before labels are opened, document any infeasible cells and count these pairs within the 500–600 working target, not in addition to it. Keep the primary reader’s reference judgments independent of model outputs until locked. Apply the same usability targets (at least 85% overall and 75% per family, rounding counts upward) to the final configuration, with explicit denominators. Before reference labels are examined, record from R1 the minimum acceptable reader agreement and contextual-support criteria by dimension, including treatment of unresolved judgments. Evaluate presence agreement, unsupported positives and negatives, evidence coverage and the contextual relevance of proposed links/functions, not usability alone. No dimension is authorized for assistance on usability alone; retain human adjudication and restrict unsupported dimensions to researcher-led assessment. Report the realized reference size and uncertainty, and do not claim inter-rater validation of the held-out set unless separately assessed by an independent second reader. If the final protocol fails these conditions, restrict assisted work or use the researcher-led fallback. Changes informed by reference results require fresh held-out validation or fallback within the same budget; any affected sample labels used for development are identified and excluded from independent model-validation claims. No expansion of the model benchmark is required to compensate for limited literary agreement.

### 8.4. Decision rules

| Outcome | Research response |
|---|---|
| Adequate independent review, presence usability and contextual support in R1 and held-out R3 | Authorize the supported dimensions of the frozen procedure for assisted verification; proceed with prespecified comparisons. |
| Final procedure fails the held-out R3 gate or changes after reference review | Restrict assistance to supported dimensions, or use researcher-led assessment; any revised procedure requires fresh held-out checks within the existing budget before scaling. |
| Weak presence or function agreement, or shared unsupported model interpretations | Retain independent retrieval; researcher-led annotation and narrower descriptive function comparisons. |
| Second reader unavailable for independent assessment | Report single-reader exploratory interpretations; omit inter-rater validity claims and restrict confirmatory function comparisons. |
| Insufficient historically eligible positives, author coverage or events | Report weighted descriptive estimates with uncertainty, close readings and supported narrower contrasts; omit unstable regressions. |

The 48-case reader packet is prepared and will be regenerated with original titles before the first masked assessment, preserving case membership and masking the other metadata. Neither human agreement nor the additional model assessments have been completed.

## 9. Historical and statistical analysis

### 9.1. Periodization and dating

| Primary analytical period | Literary-historical context |
|---|---|
| 1798–1839 | Romanticism and transition to Victorian poetry |
| 1840–1869 | Early and Mid-Victorian poetry |
| 1870–1899 | Late Victorian poetry, Aestheticism and Decadence |
| 1900–1929 | Early twentieth-century poetry and Modernism |

These decade-based conventions accommodate Romantic continuities in the 1830s, the transition within Victorian literary culture around the 1870s, and overlapping Edwardian, Georgian, wartime and Modernist traditions (Bristow 2000; de Groote 2022; Mays 2025; Carr 2015). They provide substantial candidate coverage without implying abrupt literary change. Analytical calendar bins are distinguished from region-specific periodization and local ecological traditions; British periodization will not be assumed to describe colonial, settler or transnational Anglophone traditions equally (Rudy 2017; Gibson 2011; Ramazani 2009).

The four bins are operational strata in pre-research. The principal historical date is the first publication of the analyzed text version where sourced; composition year, first poem publication, collection publication, edition date and operational year are separate fields. Dating is scoped to sampled evaluation and historical comparison populations, not every corpus poem. Construction-stage operational dates used in the diversity gate and sampling strata remain distinct from the historical dates determined after sampling. Retain original inclusion probabilities when records are reassigned to another historical period; report date exclusions and their sensitivity rather than replacing cases based on their literary outcomes. A two-tier protocol limits manual archival work while preserving the distinction between exact dates and proxies.

| Tier | Eligible sources and procedure | Historical use |
|---|---|---|
| 1 — Metadata reconciliation | For original, non-retrospective single-author collections, reconcile first-edition date, title page/catalog and contents using available bibliographic records. Confirm original English and period eligibility; check for reprints, earlier publications, revisions or conflicting dates. Record collection date as a proxy, not the poem's verified first publication. | Admit as a period-level proxy only when evidence supports the relevant period and no known plausible date/version crosses its boundary; retain the proxy flag. |
| 2 — Targeted poem-level verification | Retrospective/collected editions, known revisions, conflicting metadata, uncertain composition/language, and cases near a period boundary (within five years or any plausible interval crossing a boundary) receive manual source checks. Record evidence, date intervals, version relationship and unresolved status. | Use verified dates or defensible within-period intervals; exclude unresolved cross-period/version and language eligibility from principal historical estimates. |

Apply the same rules to positive and comparison cases. Audit a prespecified stratified 10% of Tier 1 cases (minimum 20 where available), including both corpora and all periods; if material period or version discrepancies appear, escalate the affected source class to Tier 2. Primary period estimates include separately flagged Tier 1 proxies and Tier 2 supported assignments; repeat key comparisons on verified poem-level dates only and report missingness and sensitivity. No composition date is invented from a collection date. The principal original-English historical population remains restricted to eligible poems in 1798–1929; translations and adaptations are excluded or analyzed separately. If the Tier 2 workload exceeds the cap in Section 12, reduce the comparison scope rather than admit unsupported dates. The frozen feasibility sample is unchanged.

Use `analysis_year`/`analysis_period` only for defensible construction-stage assignments, checking `temporal_screening_status`, `date_precision`, `Year Meaning`, `Year Confidence` and evidence. `collection_year_supported`, `source_edition_year`, and `First Publication Date` describe distinct bibliographic assertions. `Resolved Year (best available)` is mixed-purpose metadata, not an analytical date: never assign a historical year from a placeholder, lower bound, candidate year or edition date alone (e.g., B048). Hold retrospective sources until an eligible subset is defensible; detailed poem/version verification remains sampled R5 work.

Decade-level and continuous-year comparisons will assess sensitivity to the principal boundaries **only where verified poem-level date precision (exact dates, not period-only collection proxies), sufficient event counts and adequate author coverage support finer temporal resolution**. Where adequate evidence exists, the final period may be divided secondarily into 1900–1913, 1914–1918 and 1919–1929 to investigate wartime and postwar developments. The primary four-period design will remain fixed before confirmatory analysis.

### 9.2. Distinguishing historical quantities (H4)

Let $M$ denote motif presence, $T$ an independently assessed theme, $F_k$ a supported function $k$, and $t$ the period. Each conditional proportion refers to the specified population.

| Quantity | Expression | Literary question |
|---|---|---|
| Motif prevalence | $P(M=1 \mid t)$ | How widespread is the motif? |
| Thematic association | $P(T=1 \mid M=1, t)$ | Which themes appear in motif-positive poems? |
| Thematic specificity | $P(T=1 \mid M=1, t) - P(T=1 \mid M=0, t)$ | Is a theme more common among motif-positive than comparable motif-negative poems? |
| Symbolic-function prevalence | $P(F_k=1 \mid M=1, t)$ | How widely does the motif perform a particular supported function? |

The final quantity is the principal historical estimand (quantity to be estimated). A function is present if at least one occurrence supports it. Multiple functions may coexist, so percentages need not sum to 100%. Occurrence-weighted analysis is secondary.

The primary target population is historically eligible poems in the realized corpora covered by the frozen evaluation sampling frame, including motif-positive poems from the initial missed-by-all sample, not only the retrieved candidates. If development material or author-disjoint validation constraints require excluding records or authors from probability sampling, enumerate those exclusions and explicitly restrict the population estimate to the resulting frame; do not generalize to uncovered records. An author-held-out reference subset for protocol validation does not by itself require excluding all other authors from the population estimation sample. For family and period $t$, use a design-weighted ratio of estimated function-positive and motif-positive totals. With $w_i=1/\pi_i$ (the inverse of the sampling inclusion probability) and $S_t$ the sampled pairs assigned to that historical period, the complete-data estimator is

$$\widehat{P}(F_k=1\mid M=1,t)=\frac{\sum_{i\in S_t} w_i M_i F_{ik}}{\sum_{i\in S_t} w_i M_i}.$$

All principal historical estimates use **researcher-adjudicated labels**; machine-only projections and misclassification-error propagation (e.g., Karjus 2025) remain optional supplementary diagnostics rather than substitutes for researcher-adjudicated inference. The sum combines the retrieved probability sample and the initial fixed-stage audit, propagating missed-by-all sampling uncertainty into motif prevalence, recall and symbolic-function prevalence estimates; exclude outcome-triggered follow-up from primary estimates unless a valid sequential estimator was prespecified. Use the analogous weighted totals for prevalence and thematic comparisons. In observed data, report the function-specific complete-assessment ratio and weighted unresolved masses separately; for unresolved function status among known positives, bound the ratio by treating unresolved cases as respectively non-events and events. Account separately for uncertain motif presence and unresolved historical eligibility using joint worst/best-case sensitivity where feasible. Do not label the complete-case ratio as the unqualified full-population prevalence. If audit-positive function or date assessments cannot be supported or the full-frame estimate is too unstable, label retrieved-only or other restricted estimates by their actual target population; retain an explicit omission diagnostic. Zero observed audit positives do not establish zero population positives.

For the initial fixed family-level SRS without replacement use exact hypergeometric confidence limits on missed positives (conservatively count unresolved as positive for an upper bound and negative for a lower bound). At zero positives and all resolved, binomial upper approximation 1−0.05^(1/30)=9.50%; a zero-only bootstrap is inadequate. For retrieved estimated positives R and function-positive total A, an upper missed-positive count U implies omission-only sensitivity [A/(R+U), (A+U)/(R+U)] when R>0 and 0≤A≤R. Prevalence bounds use missed counts divided by the actual frame size; recall of the retrieval union uses R/(R+U) to 1 if no lower missed bound. For nonzero audit positives use the design-weighted estimate and lower/upper missed-count limits, not the zero formula. Incorporate retrieved-stratum sampling uncertainty using design-aware intervals and conservative joint confidence sets (e.g., allocate alpha across components for simultaneous coverage); unresolved presence/function and date eligibility require separate or joint worst/best-case scenarios. These omission-only limits are not complete confidence intervals. Pooled family bounds do not provide four independent period bounds: constrain period-specific missed totals jointly by the family limit and period pool capacities, including uncertain dates, or explicitly restrict historical estimates to retrieved eligible cases and report the omission diagnostic. Do not pool adaptive follow-up naively.

For illustration, suppose 100 of 1,000 poems in an earlier period contain flowers, of which 40 use floral imagery for mourning. In a later period, only 50 of 1,000 poems contain flowers, of which 30 use them for mourning. Floral prevalence declines from 10% to 5%, while mourning among floral poems increases from 40% to 60%. This hypothetical example demonstrates why a decline in motif frequency does not necessarily mean that a function becomes less important among poems using it.

Likewise, if mourning increases from 30% to 45% among flower-positive poems, but from 15% to 30% among comparable flower-negative poems, the difference remains 15 percentage points. Increased thematic co-presence does not establish a specifically floral transformation, much less a change in the symbolic role of flowers. The textual evidence is essential to the latter conclusion.

For functions with comparable meanings across families, the historical comparisons will examine differences in within-family changes: for example, whether the prevalence of metapoetic function among bird-positive poems changes differently from its prevalence among bell-positive poems. An observed contrast may reflect different historical meanings of sound or changes in the types of birds and bells represented. Family-specific subtypes, shared poems and author composition will therefore be considered. Incomparable interpretive categories will be discussed qualitatively rather than forced into a common numerical scale.

### 9.3. Author, form and corpus composition

Report poem-weighted and equal-author-weighted distributions, leading-author exclusion and leave-one-author-out sensitivity. Within-author comparisons require sufficient dated works spanning periods; where author and period are inseparable, no independent period effect can be identified.

Historical comparisons will first be reported separately for Corpus A and Corpus B. The extension will test the robustness of findings across corpus selections, with an additional analysis restricted to previously unseen authors where feasible. Combined estimates refer only to the realized eligible combined collection, using poem-level sampling weights where appropriate. Differences in historical coverage, eligibility, author composition and overlapping authors will be accounted for. Canonical/noncanonical comparisons, if feasible, will use independently defined categories rather than equating corpus membership with canonical status.

Poem length, stanzaic architecture, line length, parallelism, segment count, subtype and source confidence provide the main sensitivity controls. H2 distinguishes raw from repetition-adjusted textual recurrence; H4 presents unadjusted distributions first, then form- and author-sensitive comparisons when supported. Adjustment describes associations rather than a causal period effect.

Regional literary association will be recorded using documented author and publication context, allowing multiple or unknown associations. Report region-by-period composition and, where supported, within-region or common-region comparisons; repeat key comparisons in a British/Irish subset and in other adequately represented traditions rather than treating all regions as interchangeable. The choice of grouping is fixed from metadata before function outcomes are examined. Rare regional strata remain in descriptive tables and close readings, not unstable interaction models. Botanical and avian references may depend on local species, environments and seasonal conventions; preserve specific referents and local ecological context rather than coding a universal symbolic progression. Colonial and national literary contexts will inform interpretation of differences (Rudy 2017; Gibson 2011; Ramazani 2009). Pooling an early/late binary contrast is not permission to pool regional traditions indiscriminately. Sparse or nonoverlapping regional/period populations limit what can be inferred. Weighted and unweighted estimates will be distinguished.

**Author gender (bounded descriptive and sensitivity dimension):** Motivated by Victorian women’s nature-poetry scholarship (Moine 2015), documented author gender (recorded in R2 metadata with unknown and collective attributions preserved) will be reported descriptively by period and corpus and examined in bounded sensitivity comparisons where author counts and event numbers support it, without claiming exhaustive historical gender classification or fitting unstable multivariable interactions.

### 9.4. Statistical approach, analysis hierarchy and uncertainty

#### Revised H4 analysis hierarchy

At an illustrative joint yield of 65% (confirmed motif presence, historical eligibility and assessability for the function), the ordinary 500–600-pair target with 90 initial audit pairs would provide approximately 22–28 assessable dated positives per family–period cell under balanced allocation. The conditional 900-pair ceiling with 180 audit assessments would provide approximately 39 per cell. These are planning scenarios for retrieved pairs only; eligible positives from the initial audit may contribute separately.

| Total pairs | Audit pairs | Retrieved pairs | Expected assessable positives per cell at 65% joint yield |
|---:|---:|---:|---:|
| 500 | 90 | 410 | 22.2 |
| 540 | 90 | 450 | 24.4 |
| 600 | 90 | 510 | 27.6 |
| 900 | 180 | 720 | 39.0 |

Even with 720 retrieved pairs, a balanced allocation would need an 83.3% joint yield to reach 50 positives per cell, before event-count, author-coverage and effective-sample-size constraints. These scenarios reinforce the priority of descriptive historical trajectories over full interaction models. H4 therefore has three analytical tiers:

1. **Primary H4 deliverables:** Four-period weighted descriptive trajectories of **researcher-adjudicated** supported symbolic functions conditional on motif presence, independently reported by family with inverse-inclusion weights for the retrieved sample and initial missed-by-all audit, propagated missed-by-all sampling uncertainty (reporting explicitly restricted retrieved-population estimates alongside the omission diagnostic where full-population intervals become too wide), stratified/cluster-aware uncertainty, explicit denominators (supported, assessed-no-function, unresolved, inapplicable), sensitivity bounds for unresolved positives, dating flags, and contextually grounded close readings addressing continuity, coexistence and transformation. Machine-only projections and misclassification-error propagation remain optional supplementary diagnostics. The four periods remain visible even when formal contrasts pool adjacent periods.
2. **Limited prespecified contrasts:** Select **at most two binary contrasts in total** before accessing evaluation labels, using locked R1 development judgments, literary rationale and an outcome-blind feasibility forecast documented in a prespecified historical contrast plan. A useful template is early (1798–1869) versus late (1870–1929) within one family for one codebook-validated function (for example, floral temporality/ephemerality or bell commemoration—illustrative templates, not predetermined findings). Record function definition, family, group boundaries, target population, primary effect (risk difference in percentage points), weighting, author/poem clustering, missingness rule, precision requirement and multiplicity adjustment (e.g., Holm for two tests). All three families receive descriptive analysis even if only one or two support formal contrasts. If no contrast meets the precision gate, report estimates and intervals without a confirmatory claim; do not search for a significant alternative.
3. **Conditional stretch analysis:** Full adjusted family $\times$ period logistic modeling is contemplated **only** under the demonstrated assisted-review ceiling (900 pairs) and strict satisfaction of all modeling gates below; reaching 900 pairs does not automatically license regression.

#### Feasibility and statistical precision

The floral pilot yield of 4/28 is the proportion with a model-generated function proposal, not the prevalence of any particular researcher-supported function. For planning only, consider a hypothetical binary function with baseline prevalence 0.143. An independent equal-sized two-group normal approximation for a two-sided test at $\alpha = 0.05$ and 80% power gives the following rounded-up sample sizes of assessable motif-positive cases per group (Cohen's arcsine proportion effect size). A design-effect multiplier of 1.5 illustrates possible loss of information from clustering/weights; it is not an estimated design effect.

| Hypothetical contrast | Independent positives per group | Illustrative design effect 1.5 |
|---|---:|---:|
| 14.3% to 24.3% (10 percentage points) | 241 | 362 |
| 14.3% to 29.3% (15 points) | 116 | 174 |
| 14.3% to 34.3% (20 points) | 70 | 105 |

These are single unadjusted two-group contrasts, not power calculations for an interaction, multiple outcomes or author-clustered regression. With 50 independent positives per cell, the 14.3% rate implies roughly seven events and an approximate 95% normal interval half-width of 9.7 percentage points before clustering. Obtaining 116 positives in all 12 family–period cells would require 1,392 assessable positives even before negatives, missed-by-all controls or clustering. At the end of R1 and before freezing the R3 evaluation allocation after R2 construction, estimate joint yield directly from reader-locked development evidence (not a product of assumed independent probabilities) and simulate finite-sample precision under optimistic, central and pessimistic yields and author clustering (documented in the historical precision forecast). The calculation uses the normal approximation to the arcsine-transformed difference in proportions, with equal group sizes; sample sizes are rounded up after applying the stated design-effect multiplier. The reproducible calculation and exact parameters are recorded in Appendix A.

#### Modeling gates and fallback

A full family $\times$ period binary function model is considered only if each included cell has at least 50 historically eligible, assessable motif-positive cases, at least ten events and ten non-events for that particular function, at least ten distinct authors per cell, and at least 30 independent author clusters overall. These are minimum screening conditions, not sufficient evidence of power. Assess weighted effective sample size, event counts relative to fitted parameters (aim for at least 15 events and non-events per effective parameter), separation, overlap, concentration and simulated precision; do not fit a full interaction if these checks fail. Narrow adjusted models require separately justified sample and cluster support. Sparse cells may be displayed descriptively but not used for unstable regression. Adjacent periods may be pooled only for a prespecified literary rationale, not to produce significance. Cross-family historical contrasts can remain qualitative if common functions or adequate sample sizes are unavailable.

Report the weighted effective sample size, $(\sum_i w_i)^2/\sum_i w_i^2$, for each principal estimate as a weight-dispersion diagnostic, alongside raw case, event and author counts; it does not by itself account for author clustering. Where supported, logistic models estimate adjusted probabilities of specific supported functions using period, family and limited prespecified controls; interactions are secondary and conditional on the gates. H2 models detectability against distribution (checking predictor redundancy and collinearity among word count, line count, segment count, mean line length and related structural controls before fitting adjusted models), and thematic-specificity analyses compare motif-positive and motif-negative poems with comparable support. Use paired effects for repeated/model comparisons and author/poem-aware clustered resampling or suitable multilevel uncertainty methods, respecting strata and sampling weights. Report medians, IQR, MAD where useful, means and SD for skewed continuous measures; Cliff's delta may describe prespecified two-group contrasts with dependency-aware uncertainty. Report effect sizes, intervals, denominators and zero/missing proportions. Uncertain functions are not negative; report complete-assessment proportions and sensitivity bounds across unresolved cases. Dates and model coverage missingness will be documented. No statistical adjustment establishes a causal historical effect.

## 10. Expected scholarly contribution

The intended **literary contribution** is a comparative account of how recurring motifs participate in poetic meaning. By bringing human-made sound, botanical imagery and animal life into a common study, the research can examine relationships between poetic voice, temporality, mourning, memory and nature without reducing the different motifs to interchangeable symbols. Close reading will clarify when apparently similar functions have different rhetorical or imaginative consequences.

The **literary-historical contribution** is an investigation of whether and how poetic conventions change across Romantic, Victorian and early twentieth-century traditions. The separation of motif frequency, thematic association and actual symbolic function makes it possible to examine continuity and reinterpretation even when the frequency of a motif declines. Cross-family comparisons will distinguish motif-specific developments from broader shifts in the representation of sound, nature or mortality. The study will relate its historically eligible populations to relevant scholarship and particular poetic traditions.

The **methodological contribution** is a transparent framework for connecting recurring textual details with corpus-scale literary analysis. Independent motif retrieval, precise passage evidence and contextual interpretation provide a complement to dominant-topic classification. Evaluating different model signals at comparable budgets and retaining uncertain and contradictory readings will help establish where computational methods are useful and where literary judgment remains indispensable. The contribution is an integrated method and substantive case study, not a claim to have invented motif extraction or topic modeling.

## 11. Limitations and research scope

Digitization, purposive collection selection, author concentration, regional composition, poetic form and retrospective dating limit generalization to the realized eligible corpora. Literary readings may differ even with complete evidence. Section 2.4 defines the evidence hierarchy; Sections 8–9 specify independent review, historical eligibility and uncertainty. Formal measures depend on preserved lineation and do not identify genre or meaning automatically.

The project is limited to three families, four periods, a focused shared function vocabulary and a purposive, diversity-gated extension (with ~300 combined source volumes as an upper ceiling, not a fixed quota). New topic-model training, exhaustive manual annotation, additional motif families and the optional diagnostic features in Appendix C are outside the required work. The 134 additional sources remain pending admission. The resource and statistical gates allow a smaller realized extension or descriptive historical comparisons while preserving the principal literary question.

Texts, editions, quotations and scholarly references will be attributed. Data and reproducible artifacts will be shared subject to applicable rights and institutional requirements; reader assessments require appropriate consent and research-ethics procedures.

## 12. Research work plan

The completed computational pre-research provides the infrastructure. The remaining work prioritizes the literary-historical question; R1 and R2 are bounded preparatory stages, not separate benchmarking projects. The following durations and hours are provisional planning allocations, to be recalibrated using measured R1 effort. Weeks overlap; hours are active primary-researcher time, excluding unattended computing and the second reader's time.

| Phase | Indicative weeks | Researcher hours | Activities, deliverable and decision gate |
|---|---|---:|---|
| R1. Literary review and cross-model comparison | 1–5 | 40–60 | Second-reader commitment (independent-validation gate); bounded preprocessing provenance audit of frozen representations (4–6 hours, no retraining); 48 masked cases, second-reader overlap of 24, delayed reassessment, 144 title-blind model assessments, fixed 16-case floral title ablation, formal-control check, historical projection diagnostic, planned codebook refinement (C1–C6) and separate workload timing (unassisted, assisted and blind-audit rates). Freeze candidate protocol and record usability, agreement, timing, anchoring tolerances and precision forecast; if gates fail, researcher-led fallback. |
| R2. Purposive corpus extension and provenance | 2–10 | 75–110 | Screen reconciled early queue first (56 originally; 57 proposed) under motif-neutral all-poem diversity gate; consult reconciled later reserve (78 originally; 77 proposed) only for documented gaps within cap; extract/clean, deduplicate, preserve layout, record documented author-gender metadata and representation-specific model coverage, compute required formal controls, apply retrieval and compatible frozen models. Establish eligible sampling frame and H4 precision forecast. Stop at diversity gate or allocated hours. |
| R3. Textual distribution and model comparison | 10–15 | 55–85 | Initial held-out reference readiness check (up to 48 pairs) before large-scale assisted interpretation, within shared annotation budget; 90 initial missed-by-all controls (staged rule), bell/bird title check and periodic blind audits (10%, optionally 15%); raw and repetition-adjusted textual recurrence, representation-specific coverage/missingness distinctions, detectability and matched-budget comparison. Report H1, H2 and H5 with measured precision and coverage. |
| R4. Themes and functions | 13–21 | 130–215 | After R3 authorization or researcher-led fallback, complete shared sampled assessments (500–600 total inclusive of audit and held-out reference; 900 conditional max) with researcher-led symbolic-function coding, continued paired 10% (optionally 15%) blind anchoring audits, focused function categories and close-reading dossiers; R3 and R4 use one annotation table. Establish H3 and sufficient support/assessability for H4. |
| R5. Historical analysis | 19–25 | 65–95 | Tiered dating of sampled historical populations (including Tier 1 audit), four-period weighted descriptive trajectories using researcher-adjudicated labels, propagated missed-by-all residual-omission uncertainty, up to two prespecified binary contrasts (if precision adequate), bounded author-gender, regional, form and author sensitivity, and conditional continuous-year/decade sensitivity; regression stretch only if gates pass. |
| R6. Literary-historical synthesis | 24–30 | 65–90 | Integrate quantitative findings, historical context, counterexamples, literary scholarship and methodological limitations; write thesis and release reproducible supporting materials, including negative/inconclusive findings. |
| **Total** | **Approximately 30 weeks** | **430–655** | Planning envelope of approximately 14–22 active hours per week, with overlap and uneven workload; no added compulsory workstream. |

**Resource assumptions and caps.** R1 includes 96 primary-reader assessments (48 initial and 48 repeated); at an estimated 12–20 minutes each for unassisted masked review these take about 19–32 hours, plus **4–6 hours** for the bounded preprocessing provenance audit of the frozen representations, with remaining time for setup, comparisons, the fixed 16-case floral title ablation, historical projection diagnostics, codebook refinement and separate workload timing. The second reader requires a separate estimated 5–8 hours for 24 cases, plus brief coordination/adjudication; securing this commitment is an explicit gate for independently validated literary assessment (Section 8.1). Existing inference infrastructure will run the three additional checkpoints and the 16-case title ablation; record actual GPU time and context limits in R1 rather than assume equal runtime. Optional larger-model work is capped at 16 floral cases and omitted first if resources are constrained.

The following screening cost calculation uses the original discovery allocation; actual workload follows the reconciled queue, holds and R2 cap.

At 20–40 minutes of screening per candidate, the 56 early-wave candidates require approximately 19–37 hours of screening (compared with 45–89 hours for all 134; deferring the 78 reserves avoids approximately 26–52 hours of screening before extraction/validation differences). The existing 75–110 hour R2 envelope is retained as a maximum planning allowance; any measured savings may be reallocated explicitly to R1 independent review or R4 close-reading dossiers within the 430–655 hour total. An exhaustive eligible Gutenberg inventory is outside the workload. For Tier 2 dating, provisionally reserve up to 120 manual poem/version checks at 20 minutes each (40 hours within R5); group shared-source work and audit Tier 1 within the same dating budget.

R3–R4 together have 185–300 hours. Reserve at least 65 hours at the lower end and 100 hours at the upper end for coding, statistical analysis, close-reading dossiers and reporting, leaving approximately 120–200 hours for assessment. Use mutually exclusive assessment categories: held-out references, initial/follow-up missed-by-all audits (unassisted), paired periodic audits, ordinary assisted, ordinary unassisted. Reconcile overlap by pair ID and measure the full procedure (including reveal, comparison, recording and adjudication) once. Compute hours = sum(count × measured minutes)/60 + non-overlapping additional adjudication/coordination hours. R1 measures unassisted, assisted, held-out-style reference and complete paired-audit timing on bounded development cases after independent locks; log actual distributions and overhead. Keep R3–R4 assessment allowance 120–200 hours within 185–300, retaining 65–100 analysis hours. Illustrative only: 600 pairs, 48 reference and 90 initial missed-pool cases at 16 min, 47 paired audits (ceil(0.10 × 462)) at 24 min and 415 ordinary assisted cases at 8 min = 110.93 hours before extra overhead; if 900 pairs and 180 missed-pool cases, 48 references + 180 missed at 16 min, 68 audits at 24 min, 604 assisted at 8 min = 168.53 hours. Freeze feasible allocation branches; extra checks displace unreviewed cases if required. 500–600 is a working target; 900 only if ordinary assisted timing approximately 6–10 min AND full measured workload fits. Reduce sample/optional work rather than weaken evidence or analysis reserve.

**De-scoping priority order:** If timing, coverage or precision conflicts arise, (1) omit optional larger-model work and deferred Appendix C stylometry first, (2) defer Reserve Wave 2 volumes, (3) forego adaptive missed-by-all expansion beyond the initial 90 pairs, and (4) reduce formal contrasts from two to one or zero while preserving all three motif families, four operational periods, weighted descriptive trajectories and close-reading dossiers. Literature and revision work are bounded within the overall plan.

R1 review and R2 targeted screening/extraction may proceed concurrently; no evaluation labels or motif outcomes guide book selection. R3 begins with the candidate protocol and sampling design frozen; large-scale assisted R4 interpretation follows the held-out readiness check or proceeds under the researcher-led fallback. Shared R3–R4 evidence supports R5. The initial audit and held-out reference subset count within the same annotation budget; expanded audit cases and any fresh reference checks must displace other planned assessments unless measured capacity permits a larger total within the cap. No new topic-model training or full feasibility-panel rerun is required. The schedule is an estimate, not an existing commitment or measured performance forecast.

## 13. Conclusion

This research proposes a literary-historical investigation of the changing roles of bells, flowers and birds in English-language poetry from 1798 to 1929. Their comparative study connects acoustic experience, the representation of nature and questions of poetic voice, mortality and memory. The substantial candidate populations, contrasting textual distributions and harmonized computational feasibility study provide a foundation for this inquiry without prejudging its findings. A bounded cross-model comparison, controlled floral title ablation and purposive, diversity-gated corpus extension will examine robustness to model choice and corpus selection. The historical analysis will concentrate on weighted descriptive trajectories of supported functions, at most two prespecified contrasts and close reading at its center.

By combining corpus-scale analysis with textual evidence and close reading, the project aims to illuminate forms of continuity and transformation that dominant-topic classifications cannot alone capture. Its principal purpose is to understand what recurring poetic images do within texts, how their literary functions relate to wider thematic concerns, and how those functions may change or persist across historical traditions.

## Bibliography

Bamman, David, Kent K. Chang, Li Lucy, and Naitian Zhou. “On Classification with Large Language Models in Cultural Analytics.” In *Proceedings of the Computational Humanities Research Conference (CHR 2024)*, arXiv:2410.12029 (2024). https://doi.org/10.48550/arXiv.2410.12029

Beaufoy, Joanna, and Lars Kjær. “Can Automatic Reading Be Close? On the Implications of Using a Large Language Model to Identify Interactions between Lighting and Emotions in French Literature, 1838–1928.” *Digital Scholarship in the Humanities* 41, no. 4 (2026): 1974–1990. https://doi.org/10.1093/llc/fqag090

Bode, Katherine. “Why You Can’t Model Away Bias.” *Modern Language Quarterly* 81, no. 1 (2020): 95–124. https://doi.org/10.1215/00267929-7933102

Boutin, Aimée. “‘Ring out the Old, Ring in the New’: The Symbolism of Bells in Nineteenth-Century French Poetry.” *Nineteenth-Century French Studies* 30, nos. 3–4 (2002): 266–280. https://www.ncfs-journal.org/boutin-aimee/ring-out-old-ring-new-symbolism-bells-nineteenth-century-french-poetry

Bristow, Joseph. “Reforming Victorian Poetry: Poetics after 1832.” In *The Cambridge Companion to Victorian Poetry*, edited by Joseph Bristow, 1–24. Cambridge: Cambridge University Press, 2000. https://doi.org/10.1017/CCOL0521641152.001

Brysbaert, Marc, Amy Beth Warriner, and Victor Kuperman. “Concreteness Ratings for 40 Thousand Generally Known English Word Lemmas.” *Behavior Research Methods* 46, no. 3 (2014): 904–911. https://doi.org/10.3758/s13428-013-0403-5

Campello, Ricardo J. G. B., Davoud Moulavi, and Jörg Sander. “Density-Based Clustering Based on Hierarchical Density Estimates.” In *Advances in Knowledge Discovery and Data Mining*, LNCS 7819, 160–172. Springer, 2013. https://doi.org/10.1007/978-3-642-37456-2_14

Carr, Helen. “Edwardian, Georgian, Imagist, Vorticist, and ‘Amygist’ Poetry.” In *A History of Modernist Poetry*, edited by Alex Davis and Lee M. Jenkins, 157–185. Cambridge: Cambridge University Press, 2015. https://doi.org/10.1017/CBO9781139839242.011

Choi, Kahyun. “Computational Thematic Analysis of Poetry via Bimodal Large Language Models.” *Proceedings of the Association for Information Science and Technology* 60, no. 1 (2023): 538–542. https://doi.org/10.1002/pra2.812

Curtius, Ernst Robert. *European Literature and the Latin Middle Ages*. Translated by Willard R. Trask. With an introduction by Colin Burrow. Princeton: Princeton University Press, 2013. See chapter 5, “Topics.” https://press.princeton.edu/books/paperback/9780691157009/european-literature-and-the-latin-middle-ages

Dawson, Clara. “Poetic Birds and Material Forms in the Long Nineteenth Century.” *ISLE: Interdisciplinary Studies in Literature and Environment* 29, no. 3 (2022): 595–608. https://doi.org/10.1093/isle/isac010

de Groote, Brecht. “Change Time: Timing and Placing Late Romanticism.” *Literature Compass* 19, no. 6 (2022): e12661. https://doi.org/10.1111/lic3.12661

Denisoff, Dennis. *Decadent Ecology in British Literature and Art, 1860–1910: Decay, Desire, and the Pagan Revival*. Cambridge: Cambridge University Press, 2021. https://doi.org/10.1017/9781108991599

Dieng, Adji B., Francisco J. R. Ruiz, and David M. Blei. “The Dynamic Embedded Topic Model.” arXiv:1907.05545 (2019). https://arxiv.org/abs/1907.05545

Fujita, Iku. “On Segment Size in Poetry Analysis Using the Latent Dirichlet Allocation Method.” *Japanese Journal of Digital Humanities* 3, no. 1 (2022): 3–15. https://doi.org/10.24576/jadh.3.1_3

Fussell, Paul. *Poetic Meter and Poetic Form*. Rev. ed. New York: Random House, 1979.

Gibson, Mary Ellis. *Indian Angles: English Verse in Colonial India from Jones to Tagore*. Athens: Ohio University Press, 2011. https://muse.jhu.edu/book/2349

Gilardi, Fabrizio, Meysam Alizadeh, and Maël Kubli. “ChatGPT Outperforms Crowd Workers for Text-Annotation Tasks.” *Proceedings of the National Academy of Sciences* 120, no. 30 (2023): e2305016120. https://doi.org/10.1073/pnas.2305016120

Grande, James, and Carmel Raz, eds. *Sound and Sense in British Romanticism*. Cambridge: Cambridge University Press, 2023. https://doi.org/10.1017/9781009277839

Grootendorst, Maarten. “BERTopic: Neural Topic Modeling with a Class-Based TF-IDF Procedure.” arXiv:2203.05794 (2022). https://arxiv.org/abs/2203.05794

Haider, Thomas, and Steffen Eger. “Semantic Change and Emerging Tropes in a Large Corpus of New High German Poetry.” In *Proceedings of the 1st International Workshop on Computational Approaches to Historical Language Change*, 216–222. Association for Computational Linguistics, 2019. https://aclanthology.org/W19-4727/

Houston, Natalie M. “Rhyme Frequency in Nineteenth-Century English Poetry.” In *Computational Stylistics in Poetry, Prose, and Drama*, edited by Anne-Sophie Bories, Petr Plecháč, and Pablo Ruiz Fabo, 117–132. Berlin and Boston: De Gruyter, 2023. https://doi.org/10.1515/9783110781502-007

Ichien, Nicholas, Dušan Stamenković, and Keith J. Holyoak. “Large Language Model Displays Emergent Ability to Interpret Novel Literary Metaphors.” *Metaphor and Symbol* 39, no. 4 (2024): 296–309. https://doi.org/10.1080/10926488.2024.2380348

Janicki, Maciej, Kati Kallio, and Mari Sarv. “Exploring Finnic Written Oral Folk Poetry through String Similarity.” *Digital Scholarship in the Humanities* 38, no. 1 (2023): 180–194. https://doi.org/10.1093/llc/fqac034

Jockers, Matthew L. *Macroanalysis: Digital Methods and Literary History*. Urbana: University of Illinois Press, 2013. https://www.press.uillinois.edu/books/?id=p079078

Jockers, Matthew, and David Mimno. “Significant Themes in 19th-Century Literature.” *Poetics* 41, no. 6 (2013): 750–769. https://doi.org/10.1016/j.poetic.2013.08.005

Karjus, Andres. “Machine-Assisted Quantitizing Designs: Augmenting Humanities and Social Sciences with Artificial Intelligence.” *Humanities and Social Sciences Communications* 12 (2025). https://doi.org/10.1057/s41599-025-04503-w

Karlin, Daniel. *The Figure of the Singer*. Oxford: Oxford University Press, 2013. See chapter 3, “Hark! Nineteenth-Century Poetry and the Song of Birds.” https://doi.org/10.1093/acprof:osobl/9780199213986.003.0004

Kimber, Marian Wilson. “Ringing Bells in Accompanied Recitation and Musical Melodrama.” *Journal of Musicological Research* 34, no. 3 (2015): 249–265. https://doi.org/10.1080/01411896.2015.1048663

Maxwell, Catherine. “Floral Poetics.” In *The Cambridge Companion to Victorian Literature and the Environment*, edited by Dennis Denisoff, 129–141. Cambridge: Cambridge University Press, 2026. https://doi.org/10.1017/9781009412865.014

Mays, Kelly J. “The 1870s and the Invention of Victorian Literature.” In *Nineteenth-Century Literature in Transition: The 1870s*, edited by Alison Chapman, 22–42. Cambridge: Cambridge University Press, 2025. https://doi.org/10.1017/9781108954792.002

Moine, Fabienne. *Women Poets in the Victorian Era: Cultural Practices and Nature Poetry*. Farnham: Ashgate, 2015; London: Routledge, 2016. ISBN 9781472464774.

Moretti, Franco. “Conjectures on World Literature.” *New Left Review* 1 (January–February 2000): 54–68. https://newleftreview.org/issues/ii1/articles/franco-moretti-conjectures-on-world-literature

Navarro-Colorado, Borja. “On Poetic Topic Modeling: Extracting Themes and Motifs From a Corpus of Spanish Poetry.” *Frontiers in Digital Humanities* 5 (2018): article 15. https://doi.org/10.3389/fdigh.2018.00015

Parton, Christopher. “Speech and Silence: Encountering Flowers in the Lieder of Clara Schumann.” *Nineteenth-Century Music Review* 21, special issue 1 (2024): 44–75. https://doi.org/10.1017/S1479409823000058

Picker, John M. *Victorian Soundscapes*. Oxford: Oxford University Press, 2003. https://academic.oup.com/book/36012

Piper, Andrew. *Enumerations: Data and Literary Study*. Chicago: University of Chicago Press, 2018. https://doi.org/10.7208/chicago/9780226568898.001.0001

Pérez Pozo, Álvaro, Javier de la Rosa, Salvador Ros, Elena González-Blanco, Laura Hernández, and Mirella De Sisto. “A Bridge Too Far for Artificial Intelligence?: Automatic Classification of Stanzas in Spanish Poetry.” *Journal of the Association for Information Science and Technology* 73, no. 2 (2022): 258–267. https://doi.org/10.1002/asi.24532

Ramazani, Jahan. *A Transnational Poetics*. Chicago: University of Chicago Press, 2009. https://doi.org/10.7208/chicago/9780226703374.001.0001

Reiss, Michael V. “Testing the Reliability of ChatGPT for Text Annotation and Classification: A Cautionary Remark.” arXiv:2304.11085 (2023, preprint). https://arxiv.org/abs/2304.11085

Rhody, Lisa M. “Topic Modeling and Figurative Language.” *Journal of Digital Humanities* 2, no. 1 (2012). https://journalofdigitalhumanities.org/2-1/topic-modeling-and-figurative-language-by-lisa-m-rhody/

Rudy, Jason R. *Imagined Homelands: British Poetry in the Colonies*. Baltimore: Johns Hopkins University Press, 2017. https://press.jhu.edu/books/title/11058/imagined-homelands

Schofield, Alexandra, and David Mimno. “Comparing Apples to Apple: The Effects of Stemmers on Topic Models.” *Transactions of the Association for Computational Linguistics* 4 (2016): 287–300. https://doi.org/10.1162/tacl_a_00099

Seaton, Beverly. *The Language of Flowers: A History*. Charlottesville: University Press of Virginia, 1995. ISBN 9780813915562. https://upress.virginia.edu/title/2776/

Tomalin, Marcus. “Literature and Time in the Eighteenth Century and the Romantic Period.” Oxford Handbook Topics in Literature (Oxford University Press online chapter), published online 2016. https://doi.org/10.1093/oxfordhb/9780199935338.013.131

Tomashevsky, Boris. “Thematics” (1925). In *Russian Formalist Criticism: Four Essays*, edited and translated by Lee T. Lemon and Marion J. Reis, 61–95. Lincoln: University of Nebraska Press, 1965. https://search.worldcat.org/title/Russian-formalist-criticism-%3A-four-essays/oclc/330644

Underwood, Ted. *Distant Horizons: Digital Evidence and Literary Change*. Chicago: University of Chicago Press, 2019. https://doi.org/10.7208/chicago/9780226612973.001.0001

Yarlott, W. Victor, Anurag Acharya, Diego Castro Estrada, Diana Gomez, and Mark Finlayson. “GOLEM: GOld Standard for Learning and Evaluation of Motifs.” In *Proceedings of the 2024 Joint International Conference on Computational Linguistics, Language Resources and Evaluation*, 7801–7813. ELRA and ICCL, 2024. https://aclanthology.org/2024.lrec-main.689/

Ziems, Caleb, William Held, Omar Shaikh, Jiaao Chen, Zhehao Zhang, and Diyi Yang. “Can Large Language Models Transform Computational Social Science?” *Computational Linguistics* 50, no. 1 (2024): 237–291. https://aclanthology.org/2024.cl-1.8/

## Appendix A. Evidence provenance

The preliminary retrieval and textual-distribution statistics in Section 6 derive from the archived pre-research data and motif-expansion study. The annotation figures derive from the harmonized 120-case feasibility study and its documented verification procedures. The uniform and supplementary analyses are recorded separately. The research records preserve the sampling design, annotation protocol, model responses, verified textual passages and the disposition of each judgment and claim. Independent computational verification reproduced the reported results; literary validity remains a separate question. The 24-case historical source audit documents outstanding publication and text-version questions.

### Reproducibility of the statistical planning calculation

The hypothetical independent two-group sample-size calculation in Section 9.4 can be reproduced in Python using `statsmodels.stats.power.NormalIndPower().solve_power(proportion_effectsize(p1, p2), power=.8, alpha=.05, ratio=1)` with `proportion_effectsize` from `statsmodels.stats.proportion`, a two-sided test, `p1 = .143` and `p2` equal to `.243`, `.293` or `.343`. Round up the independent or design-adjusted sample sizes; the multiplier 1.5 is illustrative, not measured.

### Cross-document and dashboard snapshot provenance

To prevent confusion across historical pipeline snapshots and companion web displays (`index.html`), all quantitative outputs adhere to the following provenance register:

| Snapshot / Artifact | Scope and key counts | Usage rule |
|---|---|---|
| Earlier Gutenberg-only snapshot | 8,955 retained poems, 150 volumes | Historical reference only (older Methodology/D-ETM dashboard tabs may report this scope); do not mix with Core A. |
| Frozen Core A (`wmg-aggregates-v3`) | 12,123 poem records, 166 source volumes, 89 author labels; 8,009 lexical poem–family candidates across 5,581 poems | Primary frozen baseline; lexical counts are candidates, not validated motifs. |
| D-ETM profile export | 9,543 of 12,123 poems profiled (2,580 missing) | Never impute zero for missing profiles; restrict D-ETM comparisons to common-profile subsets. |
| Uniform 120-case Qwen2.5 14B panel | 79 Present, 16 Absent, 25 unresolved; 95 usable, 30 retained function proposals | Report separately from the 5-case bounded adaptive repair (3 recovered positives, 98 usable, 31 proposals). |
| Corpus B candidate register | 134 candidates (56/78 discovery; proposed 57/77 screening queue) | Pending screening and admission; realized Corpus B counts and human judgments do not yet exist. |

The two required formal measures in Section 7.3 adapt the internal *Stylometric Metrics Handbook: Theoretical, Mathematical, Statistical, and NLP Formulations* (project methods document, `stylometric_metrics_handbook.md`), especially its structural organization and statistical reporting sections. Appendix C preserves optional diagnostics from its sound and figurative-expression sections. The original poetry–prose benchmarks do not establish thresholds for within-poetry motif analysis.

The primary textual examples in Section 1.1 reproduce wording from archived corpus records or exact development excerpts, with display indentation standardized. They identify the retained text records, not authenticated first-publication dates of the poems.

| Author | Poem | Stable corpus identifier |
|---|---|---|
| Emily Dickinson | “How still the Bells in Steeples stand” (first line) | `json_900002_1008` |
| Isaac Rosenberg | “First Fruit” | `legacy_003909` |
| Lola Ridge | “The Star” | `legacy_006961` |

---

## Appendix B. Corpus B candidate register (separate supplement)

The accompanying *Supplementary Appendix B — Proposed additional poetry collections* (`Where_Motifs_Gather_Supplementary_Appendix_B_Book_Register.md`) and `Where_Motifs_Gather_Corpus_B_134_Candidates.csv` preserve all 134 candidate entries, their Gutenberg identifiers, source links, provisional dates, geographic associations, priority-wave assignments (**56 Wave 1 early candidates** from 1798–1869; **78 Wave 2 reserve candidates** from 1870–1929), catalog status, screening disposition and admission notes. Section 5.1 summarizes the allocation and motif-neutral all-poem diversity stopping gate. The register is a purposive shortlist; all entries remain pending admission, and replacements will follow the same outcome-blind diversity criteria. In the earlier discovery snapshot, catalog/text records were located for 116 entries and 18 required individual record checks. The expanded register now has 82 date-ready and 52 temporal holds, and adds a provisional operational queue; see Section 5.1 and Supplementary Appendix B. Distinct identifiers do not guarantee distinct works or poems. See the supplement for the admission and replacement protocol.

## Appendix C. Deferred exploratory stylistic diagnostics

The following measures are preserved for possible later exploration only. They are not required R1–R6 deliverables, predictors in the principal H4 model, or criteria for reader/model validation. Reconsider them only after the core analysis is secure and time remains; no inference or parser implementation is required for the current research plan.

| Diagnostic | Possible literary use | Required safeguards |
|---|---|---|
| Terminal placement and rhyme vocabulary | Line-end placement of a motif word; adapted terminal-to-interior relative frequency, inspired by Houston (2023), and actual rhyme participation separately. | Fixed reference populations, raw counts, rare-word flags; historical/dialect pronunciation coverage. Terminal position or rhyme does not imply incidental meaning. |
| Local semantic distance and optional Tesserae-inspired salience | Motif-specific dependency-pair cosine distance; optional frequency/proximity weighting to explore unusual expression. | Validate historical parser and embedding coverage, retain missing anchors and compare with locked readings. Distance is not a metaphor classifier. |
| Concreteness | Lexical ratings and local line variance or motif/context contrasts (Brysbaert, Warriner, and Kuperman 2014). | Record rating coverage, archaic forms and motif-token exclusion sensitivity. Do not include algebraically redundant abstract/concrete ratios. |
| Phonetic foregrounding | Alliteration, assonance or overlap with semantic distance in selected sound passages. | Compare matched passages and document pronunciation uncertainty; no modern-dictionary assumption for historical or dialect rhyme. |

Temporal orientation, speech-act frequency and other general poetry–prose metrics are not planned. Any later exploratory diagnostics will be disclosed as such and kept separate from locked literary judgments and principal tests.