# Provisional contextual annotation codebook

**Version:** 1.0, preflight_001. **Unit:** one complete poem × one focal motif family. **Purpose:** screen lexical/model candidates for contextual literary feasibility. The annotation is interpretive and provisional; it is not ground truth.

## Blindness and sample

The annotator receives only the complete poem text and one motif-family definition. It does not receive author, date, topic label, affinity values, sampling stratum, or expected historical pattern. The two families are bells and flowers/gardens. Seasonal imagery is not included in this first contextual validation sample. Sampling is mutually exclusive within each family; the requested 80-per-family targets were met after redistribution where a stratum was too small.

## Independent family definitions

- **Bells:** bells, chimes, knells, carillons, belfries, or bell-like ringing sound/image, literal or figurative. A payment toll, unrelated peal, name, or incidental word match is not automatically a motif.
- **Flowers/gardens:** botanical flowers, petals, blossoms, named flowers, or gardens as concrete/figurative imagery. Rose as a form of *rise*, abstract *bloom*, names, and incidental word matches are not automatically motifs.

## Annotation fields

| Field | Values / instruction |
|---|---|
| `motif_presence` | `Present`, `Absent`, or `Uncertain`. A match must be a meaningful textual occurrence, not merely a matching character string. |
| `expression` | `Literal`, `Figurative`, `Implicit`, `Mixed`, `Not_applicable`, `Uncertain`. Describe how the motif is realized, not its significance. |
| `extent` | `Localized` (one passage), `Recurring` (more than one passage/segment), `Pervasive` (sustained across much of the poem), `Not_applicable`, `Uncertain`. Repeated words in one passage do not establish recurrence. |
| `significance` | `Incidental`, `Supporting`, `Central`, `Not_applicable`, `Uncertain`. Do not infer symbolism from presence alone. |
| `symbolic_functions` | Open labels (e.g. mourning, worship, memory, time, love) only where contextual evidence supports a function. Include plausible alternatives rather than forcing one category. |
| `literary_themes` | Independently stated themes; do not derive them from the motif label or topic-model catalog. |
| `motif_theme_relationship` | `Direct`, `Contextual`, `Incidental`, `None`, or `Uncertain`. Direct means the motif explicitly carries/supports the theme; contextual means the relationship depends on surrounding imagery or form; incidental means co-presence without a meaningful link. |
| `relationship_rationale` | Brief explanation tied to the poem; acknowledge ambiguity. |
| `evidence` | Up to three exact quotations and offsets. Offsets are zero-based Python Unicode code-point indices, with exclusive end; the quote must equal the poem text slice. Give a role (presence, ambiguity, function, etc.). |
| `ambiguities_or_alternative_readings` | Candidate false-positive sense, multiple readings, or context needed. |
| `confidence` | `High`, `Medium`, or `Low`; confidence in this provisional reading, not calibrated probability. |

## Decision rules

1. Read the complete poem. Do not infer a historical symbolic code or author's private intention from the word alone.
2. For a false-positive lexical sense, mark absence if the relevant motif is not otherwise present; quote the ambiguous span when useful.
3. Literal motif presence can be meaningful without being symbolic. Symbolic function and motif–theme relation are separate decisions.
4. Themes are open-ended and may be plural. Avoid an exhaustive interpretation; record only themes the poem supports.
5. If the evidence supports competing readings, use `Uncertain` or provide alternatives instead of over-resolving.
6. An automated annotation is not independent validation. A human reviewer should see the same complete poem and codebook without model scores; disagreements should be adjudicated transparently.

## Known reliability limitation

The primary run uses one local model (Qwen 2.5 14B, temperature 0) and one prompt. Model output consistency is not human inter-annotator reliability. A separate model check, if performed, is only a robustness probe. No statement about reliable symbolic-function distinctions is warranted without human review and an agreement analysis.
