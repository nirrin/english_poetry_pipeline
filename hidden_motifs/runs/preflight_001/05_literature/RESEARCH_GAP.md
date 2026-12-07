# Research contribution and gap — provisional

## What is already established

Computational work has already separated poetic topic-model outputs into theme-like and motif-like relationships through manual poem analysis. Diachronic models have tracked emerging/vanishing poetic tropes in large poetry corpora. English literary work has also attempted automated theme/motif classification, and a 2026 English-poetry study combines contextual models with whole-poem thematic mining. Therefore neither ‘computational motif detection’, ‘poetic themes over time’, nor ‘LLMs can interpret poetry’ is a defensible standalone novelty claim.

GOLEM is especially relevant to validation: it labels motif-candidate uses as motific, referential, eponymic, or unrelated, uses community-informed human annotation, reports Fleiss’ κ above .55, and reports that few-shot LLM classification was difficult. Its folkloric narrative motif definition is not the same as a bell or flower image, but its distinction between a string match and meaningful invocation transfers methodologically. A small study of LLM literary metaphor interpretation also had a human critic assess outputs, but only eight novel English poems were included in the whole-poem component.

## Narrow, testable contribution

A defensible contribution is a **corpus-specific, span-grounded comparison of concrete motif extent and motif–theme relationship** in English-language poetry dated 1798–1929: independent lexical/contextual retrieval of bells and flowers, exact segment localization, comparison with existing topic-model signals, and blinded human assessment of motif presence, extent, significance, and symbolic relation. Historical change would concern the conditional relationship between independently verified motif evidence and independently reviewed theme/function, with author composition and poem length treated as controls.

This combination appears distinct from the reviewed studies, but the review is focused rather than systematic; it does not establish priority or prove that no comparable study exists. The contribution is an empirical design and validated corpus-specific analysis, not a claim of a new general-purpose motif detector. The seasonal family remains a separate exploratory extension.

## Design implications from the literature

1. Preserve separate levels: lexical candidate → contextual motif judgment → possible symbolic function/theme relation. Do not treat these as one label.
2. Ask for full poem context while recording exact local evidence spans; whole-poem theme models and local spans answer different questions.
3. Treat segmentation choice as a substantive sensitivity (Fujita), and keep analysis stanzas distinct from model chunks.
4. Use the LLM only for provisional structured annotation. Human review is necessary to establish acceptable usage distinctions; model-model agreement is not human reliability.
5. Historical analysis should measure changes in motif–theme association, not merely word frequencies or topic labels, and should preserve publication/composition-date uncertainty.
6. Do not cite high classification accuracy from a mixed or weakly documented label pipeline as evidence of literary interpretation accuracy.

## Decision

Proceed with the bounded contextual pilot. The proposal can state a provisional gap while explicitly acknowledging prior poetic motif/topic modeling, trope diachrony, motif annotation, and automated English-literature classifiers. Final priority claims require a broader database search and full review of Yang (2025) and other recent mixed-literature systems.
