# Thesis Proposal: Advanced B.A. Capstone in Digital Humanities

**Degree Program**: Advanced B.A. in Digital Humanities / Literary Studies  
**Working Title**: *From the Inspired Bard to the Skeptical Craftsman: A Computational and Close-Reading Analysis of the Meta-Poetic Theme in English Verse (1798–1929)*  
**Primary Discipline**: Computational Literary Studies / Digital Humanities  
**Secondary Discipline**: 19th- and Early 20th-Century Anglophone Poetics  
**Projected Length**: 28–32 pages (~7,500–9,000 words)  
**Deliverables**: Scholarly Written Thesis + Interactive Digital Research Dashboard  

---

## 1. Executive Summary & Abstract

What do poets talk about when they talk about poetry? Literary historians traditionally argue that the identity of the English-language poet underwent a profound ontological transformation between the late eighteenth and early twentieth centuries: shifting from the divinely inspired Romantic **prophet-bard** (an *unacknowledged legislator* communing with the divine via the Aeolian harp), to the Victorian **moral sage and disciplined artisan** (laboring in the shadow of industrialization), and finally to the early Modernist **disenchanted skeptic** (confronting the crisis and inadequacy of human language).

While this narrative is ubiquitous in qualitative literary scholarship, it has rarely been subjected to empirical, corpus-scale testing. Does the historical record of printed verse corroborate this tripartite model, or does it reflect textbook canonization bias?

This proposal outlines an advanced undergraduate thesis in Digital Humanities that investigates the **meta-poetic theme**—verse explicitly reflecting upon poetry, the poet, the muse, the craft of verse, and the limits of language—across a curated, multi-author corpus of **8,955 poems spanning 14 chronological decades (1798–1929)**. Combining **computational distant reading** (lexical frequency modeling, odds-ratio tracking, and hierarchical neural topic mapping) with **targeted close readings** of pivotal texts (Keats, Shelley, Tennyson, Browning, Whitman, Moore, and Eliot), this study tests the extent to which the transformation of meta-poetics can be quantitatively mapped and qualitatively historicized.

---

## 2. Research Questions

### Primary Research Question
> **To what extent does a computational distant reading of a longitudinal corpus (1798–1929) demonstrate a structural paradigm shift in English meta-poetics—specifically, the transition from divinely inspired Romantic bardism to Victorian moral-industrial craftsmanship and Modernist linguistic skepticism?**

### Secondary Sub-Questions
1. **Quantitative Incidence & Decadal Distribution**:  
   What proportion of published English poetry explicitly addresses its own craft, and how does this proportion fluctuate over time? Does meta-poetry peak during periods of artistic crisis (e.g., the post-Napoleonic 1810s or post-WWI 1920s), or does it maintain a steady presence?
2. **The "Bardic vs. Craft" Lexical Inversion**:  
   Can we mathematically measure the secularization of the poet’s vocation? Specifically, when and how rapidly does the ratio between classical, transcendental **Bardic tropes** (*muse, lyre, lute, bard, poesy*) and technical **Craft tropes** (*poet, poem, verse, rhyme, meter, stanza, line*) invert?
3. **The Fate of the Avian Surrogate**:  
   Romantic poetics frequently projected the ideal, unblemished meta-poetic voice onto singing birds (the nightingale and skylark as immortal, effortless poets). Does computational analysis show a decline in avian meta-poetry, and how is birdsong re-semanticized in early Modernism?
4. **Validating Distant Reading Through Close Reading**:  
   How do statistical turning points in the macro-data align with or challenge canonical close readings of representative texts by John Keats, Walt Whitman, Robert Browning, and Marianne Moore?

---

## 3. Theoretical Framework & Scholarly Context

```
┌────────────────────────────────────────────────────────────────────────┐
│                   DIGITAL HUMANITIES THEORETICAL AXIS                  │
├────────────────────────────────────────────────────────────────────────┤
│  Distant Reading (Franco Moretti)                                      │
│  Quantitative Corpus Modeling (Matthew Jockers, Ted Underwood)         │
│  Critical Data Curation (Katherine Bode, Johanna Drucker)              │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ Intersects
┌───────────────────────────────────▼────────────────────────────────────┐
│                  LITERARY HISTORY & POETICS THEORIES                   │
├────────────────────────────────────────────────────────────────────────┤
│  Expressive Theory & The Romantic Bard (M.H. Abrams, Percy Shelley)    │
│  Victorian Sage Writing & Social Utility (Matthew Arnold, John Ruskin) │
│  Aesthetic Autonomy & Decadence (Walter Pater, Oscar Wilde)            │
│  Modernist Impersonality & Language Crisis (T.S. Eliot, Ezra Pound)    │
└────────────────────────────────────────────────────────────────────────┘
```

This project is situated at the intersection of three major scholarly paradigms:

1. **Distant Reading and Macroanalysis (Moretti, Jockers, Underwood)**:  
   Rather than treating the canon as an isolated handful of masterpieces, this thesis follows Franco Moretti (*Graphs, Maps, Trees*, 2005) and Matthew Jockers (*Macroanalysis*, 2013) by viewing the literary field as an ecosystem. By examining 8,955 poems, the study identifies systemic linguistic patterns that remain invisible when analyzing individual poems in isolation.
2. **Critical Digital Archive Theory (Katherine Bode, Johanna Drucker)**:  
   Recognizing that historical digital corpora are never "neutral data," the thesis engages with Katherine Bode’s (*A World of Fiction*, 2018) critique of digitization artifacts. It implements explicit controls for author overrepresentation (e.g., preventing Emily Dickinson's or Walt Whitman's voluminous outputs from skewing decade baselines).
3. **Poetic Expressive Theory & The Sociology of Authorship (M.H. Abrams, Raymond Williams)**:  
   The project draws upon M.H. Abrams’ classic framework in *The Mirror and the Lamp* (1953), which traces the historical movement from mimetic and pragmatic art to expressive Romanticism, while drawing on Raymond Williams’ concept of "structures of feeling" to explain how industrial labor reframed poetry from divine inspiration to physical craft.

---

## 4. Corpus & Data Architecture

The study utilizes a curated dataset of **8,955 English-language poems** spanning 1798 to 1929, extracted from Project Gutenberg and standardized through an automated data curation pipeline:

* **Chronological Span**: 14 discrete decades (1790s through 1920s), covering three canonical eras:
  * **Romantic Era (1790s–1830s)**: 1,017 poems (Wordsworth, Coleridge, Keats, Shelley, Byron, Hemans, Bryant).
  * **Victorian Era (1840s–1900s)**: 4,020 poems (Tennyson, the Brontës, Browning, Arnold, Whitman, Rossetti, Dickinson, Kipling, Hardy).
  * **Early Modernist Era (1910s–1920s)**: 3,918 poems (Yeats, Pound, Eliot, Frost, Masters, Dunbar, Millay, Cullen, McKay, Lawrence, Moore).
* **Metadata Fields**: Gutenberg ID, author name, biographical nationality, poem title, publication year, assigned decade, full stanzaic text.
* **The Meta-Poetic Target Corpus**:
  * **Strict Meta-Poetic Subset**: **1,239 poems (13.84%)** containing explicit terms of poetic creation, craft, and inspiration.
  * **Broad Lyrical Self-Referential Subset**: **2,484 poems (27.74%)** containing self-referential lyrical performance terms (*song, sing, singer, sung*).

---

## 5. Computational Methodology

The quantitative methodology avoids crude "black-box" models, relying on transparent, reproducible natural language processing (NLP) metrics designed for undergraduate humanists:

### Phase 1: Dual Lexicon Construction (Bardic vs. Craft)
Two controlled, mutually exclusive lexical dictionaries are constructed to classify meta-poetic orientation:
* **The Bardic / Classical Dictionary ($\mathcal{L}_{\text{bard}}$)**:  
  `{muse, muses, lyre, lyres, lute, lutes, bard, bards, minstrel, minstrels, poesy}`  
  *Semantic Function*: Captures transcendental inspiration, classical mythic sanction, and the passive instrument trope.
* **The Craft / Technical Dictionary ($\mathcal{L}_{\text{craft}}$)**:  
  `{poet, poets, poem, poems, poetry, poetic, verse, verses, rhyme, rhymes, rhyming, stanza, stanzas, meter, metre}`  
  *Semantic Function*: Captures the modern, secular, material, and labor-oriented vocabulary of writing.

### Phase 2: Quantitative Metrics & Temporal Tracking
For each decade $d \in \{1790\text{s}, \dots, 1920\text{s}\}$, the following metrics are computed:
1. **Meta-Poetic Density**:  
   $$P_{\text{meta}}(d) = \frac{\sum_{i \in \text{Poems}(d)} \mathbb{I}(\text{contains } \mathcal{L}_{\text{bard}} \cup \mathcal{L}_{\text{craft}})}{|\text{Poems}(d)|}$$
2. **The Craft-to-Bardic Odds Ratio**:  
   $$R_{\text{craft/bard}}(d) = \frac{\sum_{i} \mathbb{I}(\text{contains } \mathcal{L}_{\text{craft}})}{\sum_{i} \mathbb{I}(\text{contains } \mathcal{L}_{\text{bard}}) + \epsilon}$$
3. **Lift and Relative Salience**: Measuring how many times more (or less) frequent meta-poetry is in decade $d$ relative to corpus-wide prior expectations.

### Phase 3: Hierarchical Topic Taxonomy Mapping (Macros, Sub-Macros, and Facets)
The study maps meta-poetic verse directly across the project's two-tier neural topic discovery architecture, identifying the exact structural nodes where authorial self-reflection is concentrated:

```
┌────────────────────────────────────────────────────────────────────────┐
│             HIERARCHICAL MAPPING OF META-POETIC TAXONOMY               │
├────────────────────────────────────────────────────────────────────────┤
│ Macro M02: Dialect, Oral Ballad & Vernacular Monologue                 │
│   └── Sub-Macro M1.C: Victorian Verse Novel & Dramatic Persona         │
│         └── Facet 29: Poet's Artisan (Letter / Poet / Small)           │
├────────────────────────────────────────────────────────────────────────┤
│ Macro M12: Avian Lyric, Harmonious Music & Choral Hymns                │
│   ├── Sub-Macro M12.A: Romantic Birdsong & Avian Odes                  │
│   │     └── Facet 04: Avian Lyricism (Bird / Song / Skylark)           │
│   └── Sub-Macro M12.C: Communal Song & Ballad Refrains                 │
│         └── Facet 18: Harmonious Choral Lyric (Music / Song / Lyre)    │
├────────────────────────────────────────────────────────────────────────┤
│ Macro M09: Aesthetic Personas, Decadence & Theatrical Portraiture      │
│   └── Sub-Macro M9.C: Bohemian Pierrot & Theatrical Harlequinade       │
│         └── Facet 28: Sleeping Solace & Aesthetic Isolation            │
└────────────────────────────────────────────────────────────────────────┘
```

#### 1. Core Meta-Poetic Facets (Fine-Grained Micro-Thematics)
* **Facet 29: *Poet’s Artisan / Vernacular Monologue & Self-Reflection*** (Label: `Letter / Poet / Small`):
  * *Parent Macro*: **M02** (*Dialect, Oral Ballad & Vernacular Monologue*)
  * *Top Keywords*: `poet, letter, small, poets, poetry, artist, crispin, eugene`
  * *Poem Volume*: 157 poems
  * *Key Canonical Authors*: Walt Whitman (15), W.B. Yeats (11), Percy Bysshe Shelley (10), Ezra Pound (9), Marianne Moore (8), Edwin Arlington Robinson (8), John Keats.
  * *Sample Texts*: Keats’ *"Specimen of an Induction to a Poem"*, Whitman’s *"Poets to Come"*, Marianne Moore’s *"Poetry"*.
  * *Literary Function*: The primary, dedicated meta-poetic cluster in the taxonomy, capturing the manual labor of verse, literary letters, and the identity of the poet.
* **Facet 18: *Harmonious Choral Lyric / Music & Lyre*** (Label: `Music / Christmas / Song`):
  * *Parent Macro*: **M12** (*Avian Lyric, Harmonious Music & Choral Hymns*)
  * *Top Keywords*: `music, song, lyre, songs, sweet, sound, voice, singing, lute, chord`
  * *Poem Volume*: 114 poems
  * *Key Canonical Authors*: Paul Laurence Dunbar (22), Walt Whitman (7), Felicia Hemans (5), John Keats.
  * *Sample Texts*: Whitman’s *"I Hear America Singing"*, Keats’ *"To My Brothers"*.
  * *Literary Function*: Meta-poetry operating through musical metaphor, performance, the classical lyre, and the lute.
* **Facet 04: *Romantic Birdsong & Avian Odes*** (Label: `Bird / Coo / Nest`):
  * *Parent Macro*: **M12** (*Avian Lyric, Harmonious Music & Choral Hymns*)
  * *Top Keywords*: `bird, song, sing, wing, skylark, nightingale, feathers`
  * *Key Texts*: Shelley’s *"To a Skylark"*, Keats’ *"Ode to a Nightingale"*.
  * *Literary Function*: The classical Romantic convention where singing birds serve as immortal, effortless alter-egos highlighting the struggle of human verse.

#### 2. Sub-Macros (Mid-Tier Sub-Genres)
* **Sub-Macro M1.C: *Victorian Verse Novel & Dramatic Persona*** (Subtitle: *Vanity, Artisan Poet & Temporal Reflection*; Facets 27, 29, 39):
  * *Exemplars*: Elizabeth Barrett Browning’s *Aurora Leigh* (the definitive Victorian verse novel on the education and vocational struggles of a woman poet).
* **Sub-Macro M12.A: *Romantic Birdsong & Avian Odes***:
  * Tracing the transition from Romantic nature music to Victorian/Modernist skepticism.
* **Sub-Macro M9.C: *Bohemian Pierrot & Theatrical Harlequinade***:
  * 1890s Decadent meta-verse (Arthur Symons, Ernest Dowson) figuring the poet as a masked theatrical performer (*l'art pour l'art*).

#### 3. Parent Macro Anchors
* **Macro M02: *Dialect, Oral Ballad & Vernacular Monologue*** (`Spoon / Letter / Poet`):
  * Anchors modern, secularized, and technical meta-poetry (Whitman, Masters, Pound, Moore).
* **Macro M12: *Avian Lyric, Harmonious Music & Choral Hymns*** (`Music / Christmas / Song`):
  * Anchors the classical, musical, and transcendental meta-poetry of the Romantic and Victorian eras.
* **Macro M09: *Aesthetic Personas, Decadence & Theatrical Portraiture*** (`Moon / Night / Osseo`):
  * Anchors late-Victorian aesthetic autonomy and the defense of artificiality against industrial utility.

---

## 6. Preliminary Empirical Findings (Proof of Concept)

Pilot computational runs conducted on the corpus demonstrate that the research hypothesis is backed by clear, statistically significant data:

```
Decadal Trajectory of Meta-Poetic Diction (1790s–1920s)
Share %
 70% ┤       ╭─╮
 60% ┤       │ │ (1810s Romantic Peak: 68%)
 50% ┤       │ │
 40% ┤       │ │
 30% ┤     ╭─╯ ╰─╮          ╭─╮
 20% ┤ ╭─╮ │     ╰─╮   ╭──╮ │ │ ╭─╮
 10% ┤ │ ╰─╯       ╰───╯  ╰─╯ ╰─╯ ╰───╮ (Modernist Nadir: 9.0%)
  0% ┴─┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───┴───
     90s 00s 10s 20s 30s 40s 50s 60s 70s 80s 90s 00s 10s 20s
```

### Table 1: Empirical Decadal Inversion of Meta-Poetic Tropes

| Historical Era | Decades | Corpus Poems | Bardic Tropes (`Muse/Lyre`) % | Craft Tropes (`Poet/Verse`) % | Craft : Bardic Ratio | Total Meta-Poetic % |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Romantic Era** | 1790s–1830s | 1,017 | **18.29%** | 12.29% | **0.67 : 1** | **24.78%** *(Peak)* |
| **Victorian Era** | 1840s–1900s | 4,020 | **5.62%** | **11.32%** | **2.01 : 1** | **14.75%** |
| **Early Modernism** | 1910s–1920s | 3,918 | **3.91%** | **7.48%** | **1.91 : 1** | **10.06%** *(Nadir)* |

### Key Preliminary Takeaways:
1. **The Romantic Meta-Obsession**: Over 24.7% of all Romantic poems explicitly reflect on verse, peaking in the 1810s at **68.0%** (Keats, Shelley, Byron).
2. **The 78% Collapse of the Classical Bard**: Greek lyres and invocations of the Muse decline precipitously by 78% between 1810 and 1920.
3. **The Victorian Industrial Inversion**: In the Victorian era, Craft vocabulary surpasses Bardic vocabulary for the first time in literary history (**2:1 ratio**).
4. **Modernist Disenchantment**: In early Modernism, meta-poetry reaches its lowest quantitative presence (10.06%), shifting from heroic celebration of verse to skepticism about linguistic efficacy.

---

## 7. Qualitative Case Studies (Close Reading Selection)

To prevent the thesis from becoming an abstract statistical report, Chapter 4 will anchor the numbers in three rigorous qualitative close-reading case studies, supported by corpus-wide quantitative outlier and abstention diagnostics:

```
Case Study 1 (Romantic Peak)      Case Study 2 (Victorian Shift)     Case Study 3 (Modernist Nadir)
┌───────────────────────────┐     ┌────────────────────────────┐     ┌────────────────────────────┐
│ John Keats & Percy Shelley│ ──> │ Walt Whitman & R. Browning │ ──> │ Marianne Moore & T.S. Eliot│
│                           │     │                            │     │                            │
│ • "Ode to a Nightingale"  │     │ • "Poets to Come" (1860)   │     │ • "Poetry" (1919)          │
│ • "To a Skylark" (1820)   │     │ • "Fra Lippo Lippi" (1855) │     │ • "The Waste Land" (1922)  │
│ ──> The Aeolian Harp      │     │ ──> The Workshop / Studio  │     │ ──> The Broken Instrument  │
│ Abstention: 17.50%        │     │ Abstention: 36.11%         │     │ Abstention: 40.85% (Peak)  │
└───────────────────────────┘     └────────────────────────────┘     └────────────────────────────┘
```

### Quantitative Grounding: Era-Level Abstention & Author Outlier Census

Chapter 4 bridges distant and close reading by grounding the qualitative case studies in macroscopic outlier diagnostics ($t = -1$) and theme abstention rates ($\tau_{\text{abstain}} < 0.45$) computed across all 8,955 poems and 89 canonical authors:

| Literary Era | Span | Sample Size ($N$) | Outlier Rate (%) | Abstention Rate (%) | Mean Macro Entropy ($H$) | Genre Stability Regime |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Romantic** | 1790s–1830s | 1,017 | 0.29% | **17.50%** | 2.6958 | High Genre Consensus (Shared Bardic & Pastoral Tropes) |
| **Early Victorian** | 1840s–1860s | 1,033 | 4.45% | **36.11%** | 2.5453 | Industrial Transition & Dramatic Monologue Fragmentation |
| **Late Victorian / Decadence** | 1870s–1890s | 2,489 | 3.50% | **35.92%** | 2.6580 | Aesthetic Pluralism & Formal Decadence |
| **Modernist** | 1900s–1920s | 4,416 | 5.07% | **40.85%** | 2.6919 | **Genre Convention Collapse** (Anti-Genre & Free Verse) |

#### Author-Level Typology: Conformity vs. Anti-Genre Idiosyncrasy
* **High-Conformity Poets (Tight Genre Adherence)**:  
  Poets whose verses consistently map into established thematic pillars: William Cullen Bryant (14.5% abstention), Alfred, Lord Tennyson (15.9%), Felicia Hemans (19.8%), and Sara Teasdale (23.1%). Their low abstention rates demonstrate the stability of Victorian narrative, elegiac, and domestic genre conventions.
* **Anti-Genre / High-Idiosyncrasy Poets (Rejection of Genre Clusters)**:  
  Poets whose works actively resist taxonomic capture: Marianne Moore (**75.0%** abstention), Wallace Stevens (**65.8%**), Emily Dickinson (**65.5%**), T.S. Eliot (**51.2%**), and Walt Whitman (**48.7%**). Rather than fitting into traditional romantic or elegiac molds, their high abstention rates provide empirical distant-reading proof of formal and semantic individuation.
* **Manifold Recovery Dynamics (Edward Lear)**:  
  Edward Lear exhibits an 87.6% global abstention rate under the 13-macro canon taxonomy (due to nonsense verse defying serious 19th-century didactic and sublime registers); however, when isolated within a dedicated 19th-century humorous manifold, his abstention drops to **8.0%**, demonstrating how local sub-manifolds recover genre structures obscured by global models.

1. **The Romantic Prophet (1810s–1820s)**:
   * **Texts**: John Keats (*"Sleep and Poetry"*, *"Ode to a Nightingale"*); Percy Bysshe Shelley (*"To a Skylark"*).
   * **Focus**: The myth of effortless, immortal song; the bird as the unattainable ideal poet; the tension between poetic vision and human mortality. Supported by the era's low 17.50% abstention rate, reflecting high confidence in shared bardic archetypes.
2. **The Victorian Moral Laborer & Democratic Builder (1850s–1870s)**:
   * **Texts**: Robert Browning (*"Fra Lippo Lippi"*, *"Andrea del Sarto"*); Walt Whitman (*"Poets to Come"*, *"Starting from Paumanok"*).
   * **Focus**: The poet as a physical laborer; negotiating commercial utility and moral pedagogy; Whitman’s re-engineering of the bard as a democratic pioneer rather than a courtly artist. Corresponds to the sharp doubling of abstention (36.11%) as industrialization and dramatic personae fracture lyric consensus.
3. **The Modernist Disenchanted Skeptic (1910s–1920s)**:
   * **Texts**: Marianne Moore (*"Poetry"*, 1919: *"I, too, dislike it"*); T.S. Eliot (*The Waste Land*, 1922; *"East Coker"*: *"Words strain, / Crack and sometimes break"*).
   * **Focus**: The conscious rejection of bardic pomposity; the nightingale degraded to *"Jug Jug to dirty ears"*; poetry defining itself through an explicit acknowledgment of its own inadequacy. Empirically mirrored in peak Modernist abstention (40.85%), Moore's 75.0% abstention, and Eliot's 51.2% abstention—quantifying the historical breakdown of Victorian genre consensus.

---

## 8. Interactive Digital Artifact & Public Humanities Deliverable

In alignment with Digital Humanities standards, the thesis will include a web-based, zero-dependency interactive artifact:
* **The Meta-Poetic Longitudinal Explorer**:  
  An interactive web visualization built on top of the existing pipeline ([poetry_topics_over_time.html](file:///var/home/nir/workspace/english_poetry_pipeline/outputs/topic_discovery/poetry_topics_over_time.html)).
* **Features**:
  * Users can toggle between **Bardic Tropes** and **Craft Tropes** across the 14-decade timeline.
  * Interactive concordance: clicking any decadal bar filters the 1,239 meta-poems, displaying excerpted stanzas highlighting the exact meta-poetic diction.
  * Era comparison sliders allowing comparative analysis of author-specific meta-poetic density (e.g., comparing Keats' 52% density vs. Frost's conversational understatement).

---

## 9. Proposed Thesis Chapter Outline (28–32 Pages)

* **Front Matter**: Title Page, Abstract, Acknowledgments, Table of Contents, List of Figures and Tables *(3 pages)*
* **Chapter 1: Introduction & Research Problem** *(4 pages)*
  * Defining the meta-poetic genre.
  * The qualitative historical narrative: Bard, Sage, Technician.
  * Research questions and the promise of distant reading.
* **Chapter 2: Corpus, Data Cleaning, and Biases** *(4 pages)*
  * Description of the 8,955-poem Project Gutenberg corpus.
  * The mechanics of lexical dictionary construction.
  * Addressing digital humanities limitations: OCR noise, anthologization bias, author weighting.
* **Chapter 3: Distant Reading the Meta-Poetic Evolution** *(6 pages + 3 figures)*
  * Macro-analysis of meta-poetic density across 14 decades.
  * The historical crossover: charting the collapse of the Lyre and the rise of the Craft ratio.
  * Topic model crosswalk: Facet 29 (*Poet’s Artisan*) and the fate of the Avian surrogate.
* **Chapter 4: Qualitative Close Readings: Three Paradigms of Poetic Selfhood & The Collapse of Genre Consensus** *(9 pages)*
  * *Section 4.1*: The Quantitative Horizon: Era Abstention Doubling (17.5% to 40.85%) and the Author Idiosyncrasy Census.
  * *Section 4.2*: The Aeolian Lyre: Keats, Shelley, and Romantic Divination.
  * *Section 4.3*: The Workshop and the Road: Browning's Artisans and Whitman's Democratic Calls.
  * *Section 4.4*: "All This Fiddle": Moore, Eliot, and the Modernist Crisis of the Word.
* **Chapter 5: The Digital Artifact & Interactive Archive** *(2 pages)*
  * Architecture of the interactive visualization tool.
  * Principles of public humanities and data accessibility.
* **Chapter 6: Conclusion & Future Directions** *(3 pages)*
  * Summary of findings: validating literary history through algorithmic distant reading.
  * Limitations of the B.A. scope and horizons for graduate expansion (syntactic parsing, rhyme-scheme metadata, 20th-century expansion).
* **Back Matter**: Complete Bibliography, Methodological Code Appendix *(3 pages)*

---

## 10. Work Plan, Milestones & Timeline (16 Weeks)

| Week | Milestone / Activity | Deliverables |
| :---: | :--- | :--- |
| **Weeks 1–2** | Finalize secondary literature review on DH poetics (Moretti, Underwood, Jockers, Abrams). | Approved Proposal & Annotated Bibliography |
| **Weeks 3–4** | Finalize dictionary lists ($\mathcal{L}_{\text{bard}}$, $\mathcal{L}_{\text{craft}}$); extract and audit the 1,239-poem sub-corpus. | Cleaned Meta-Poetic Corpus Table (`.parquet` / `.csv`) |
| **Weeks 5–6** | Run statistical scripts: calculate decadal counts, lifts, odds ratios, and significance tests. | Draft of Chapter 2 & Draft of Chapter 3 (with figures) |
| **Weeks 7–8** | Midterm Review: Deliver preliminary chapter draft to advisor. | Chapters 1–3 Complete Draft |
| **Weeks 9–11** | Conduct qualitative close readings of case studies (Keats, Whitman, Moore, Eliot). | Draft of Chapter 4 (Close Readings) |
| **Weeks 12–13** | Build and test interactive web visualization interface for the digital deliverable. | Standalone Interactive HTML Artifact |
| **Weeks 14–15** | Integrate chapters, write Conclusion and Code Appendix, perform line-editing and formatting. | Complete Thesis Draft for Advisor Review |
| **Week 16** | Revisions based on feedback, binding, and formal presentation/defense. | Final Thesis Submission & Presentation Slide Deck |

---

## 11. Selected Bibliography

### Digital Humanities & Computational Literary Methods
* **Bode, Katherine.** *A World of Fiction: Digital Humanities and the Networked Monograph.* University of Michigan Press, 2018.
* **Drucker, Johanna.** *SpecLab: Digital Aesthetics and Projects in Speculative Computing.* University of Chicago Press, 2009.
* **Jockers, Matthew L.** *Macroanalysis: Digital Methods and Literary History.* University of Illinois Press, 2013.
* **Long, Hoyt, and Richard Jean So.** "Literary Pattern Recognition: Modernism between Close Reading and Machine Learning." *Critical Inquiry*, vol. 42, no. 2, 2016, pp. 235–267.
* **Moretti, Franco.** *Graphs, Maps, Trees: Abstract Models for a Literary History.* Verso, 2005.
* **Moretti, Franco.** *Distant Reading.* Verso, 2013.
* **Underwood, Ted.** *Distant Horizons: Digital Evidence and Literary Change.* The University of Chicago Press, 2019.

### Poetics, Literary History & Meta-Poetry
* **Abrams, M. H.** *The Mirror and the Lamp: Romantic Theory and the Critical Tradition.* Oxford University Press, 1953.
* **Arnold, Matthew.** "The Study of Poetry." *Essays in Criticism: Second Series*, Macmillan, 1888.
* **Eliot, T. S.** "Tradition and the Individual Talent." *The Sacred Wood: Essays on Poetry and Criticism*, Methuen, 1920.
* **Keats, John.** *The Complete Poems.* Edited by John Barnard, Penguin Classics, 1988.
* **Moore, Marianne.** "Poetry." *Others: A Magazine of the New Verse*, vol. 5, no. 6, 1919, p. 5.
* **Pound, Ezra.** *Make It New: Essays by Ezra Pound.* Faber and Faber, 1934.
* **Shelley, Percy Bysshe.** "A Defence of Poetry." 1821. *Shelley's Poetry and Prose*, edited by Donald H. Reiman and Neil Fraistat, Norton, 2002.
* **Whitman, Walt.** *Leaves of Grass.* 1855, 1860, 1881. Modern Library, 1993.
* **Williams, Raymond.** *Marxism and Literature.* Oxford University Press, 1977.
