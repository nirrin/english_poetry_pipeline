# Conceptual framework and observation units

A literary motif is a recognizable recurring representational element—an image, object, sound, or related expression—that can acquire different thematic and symbolic functions across texts. “Recurring” describes a motif family across the corpus; a single occurrence can still instantiate a corpus-level recurring family. Recurrence within an individual poem is a separate extent measure.

The model-to-literature chain is: lexical/semantic candidate → verified occurrence span → poem–family presence and extent → independently identified theme → context-supported motif function and relationship → eligible historical population. A valid quotation verifies only textual provenance; it does not establish a motif or its interpretation.

| Construct | Operational distinction | Primary unit |
|---|---|---|
| Lexical candidate | Versioned string/phrase match, direct or ambiguous; may be false positive | occurrence span |
| Motif occurrence | Context-supported reference with canonical text and exact offsets | occurrence |
| Motif presence | At least one admissible occurrence in the poem-family case | poem × family |
| Extent | Numeric coverage plus separate contextual label: localized, recurring, pervasive | occurrence, passage, poem × family |
| Theme | Broader concern independently identified without deriving it from motif keywords or model labels | poem/theme, with supporting span |
| Symbolic function | Context-supported role performed by the motif; multiple/uncertain outcomes allowed | occurrence first; aggregated to poem × family |
| Motif–theme relation | Direct, contextual, incidental, none, uncertain; co-presence is not linkage | occurrence/function link |
| Model signal | Primary label, hard cluster, centroid affinity, or dynamic topic posterior; not literary ground truth | model-specific unit |

## Four linked levels

1. **Occurrence:** `occurrence_id`, poem ID, family, exact zero-based/end-exclusive offsets, source-text hash, lexical/retrieval provenance, evidence role and context.
2. **Passage/segment:** `segment_id`, poem ID, segmentation version, exact bounds, passage text hash, analysis/model-source mapping status.
3. **Poem–family case:** presence, occurrence count, numeric extent, interpretive extent, themes, functions, relations, alternatives and uncertainty. Count each poem once for poem-level prevalence, even if several occurrences/functions exist.
4. **Historical population:** date-eligible poem-family cases, date type/source/version/uncertainty interval, author composition, inclusion probabilities and numerator/denominator.

Author is a grouping and dependence unit across cases, not an occurrence. Preserve multi-label function outcomes: poem-level marginal rates may sum to more than one; occurrence-level and poem-level rates must not be pooled.

| Invented example | Candidate/evidence interpretation |
|---|---|
| “The funeral bell rang over the silent town.” | A literal bell occurrence is plausible; a mourning function requires surrounding textual support. |
| “The bellows roared.” | String resemblance is not evidence of a bell motif. |
| A rooster’s call described as “like a bell.” | Acoustic analogy may be relevant imagery, but do not count as a bell motif automatically; adjudicate using the frozen definitions. |
| “She rose and walked away.” | “Rose” may be a word-form false positive, not a flower. |
| A garden named as a location with no flower image | Garden-setting candidate; not automatically a floral motif or symbolic function. |
