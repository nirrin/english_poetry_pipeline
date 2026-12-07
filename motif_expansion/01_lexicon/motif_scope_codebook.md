# Motif scope codebook (lexicon v1.0)

These rules generate candidates, not motif judgments. Candidate spans use the original canonical `poem_text`, Unicode-aware case-insensitive regex matches with word boundaries, and half-open character offsets. Overlap is resolved within each family by longest span, then direct tier, then rule order; families may overlap.

- **Birds:** avian creatures and birdsong are direct lexical candidates. Nesting, wings, feathers, and bird-associated sounds are ambiguous unless context establishes an avian reference.
- **Ghosts:** explicit ghost/spectre/phantom/apparition/wraith forms are direct. Haunting, shade, spirit, shadow and spiritual forms are ambiguous; ordinary memory or frequenting is not a ghost motif by itself.
- **Rivers:** explicit inland watercourses and riverbanks are direct. Streams, currents, springs, banks, burns, named rivers and similar terms are ambiguous pending context; metaphorical flow is eligible if the water image is activated.
- **Maritime:** sea/ocean environment and named vessel/crew forms are direct. Waves, tides, shores, ports, sails, boats and wreck terms are ambiguous pending sense.
- **Celestial:** moon/moonlight and explicit stellar phenomena are direct, except bare star(s), which are ambiguous because of non-celestial senses. Lunar terms and named celestial references are ambiguous. Generic night, heaven, light, or nature is not sufficient on its own.
- **Reference families:** bells/chimes and flowers/gardens retain the supplied historical v0.1 vocabulary and tiers unchanged for comparison.

Figurative language is not excluded automatically: a metaphor may invoke the image. A candidate still requires contextual review. No title, author, collection heading, facet label, model score, period, or historical expectation is used to determine lexical presence.
