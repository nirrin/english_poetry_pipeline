# Focused literature review and research-gap decision

This is a bounded pre-research scan, not a systematic review. Records were screened at abstract, article metadata, or publisher-description level as indicated in `literature_matrix.csv`; the full books were not read for this phase.

## Relevant findings

- Poetry topic modeling already distinguishes thematic topics from recurring motifs and depends on human interpretation ([Navarro-Colorado 2018](https://www.frontiersin.org/articles/10.3389/fdigh.2018.00015/full)).
- Diachronic computational work has already studied semantic change and emerging tropes in poetry ([Haider & Eger 2019](https://aclanthology.org/W19-4727/)). A claim that computationally tracking poetic motifs or tropes over time is itself novel would therefore be too broad.
- Segmentation scale has been examined as a substantive modeling choice in poetry analysis ([Fujita 2022](https://www.jstage.jst.go.jp/article/jadh/3/1/3_2/_html/-char/en)). This is directly relevant because the corpus has separate analytical stanzas and upstream model chunks.
- Recent work applies bimodal LLMs to computational thematic analysis of poetry ([Choi 2023](https://doi.org/10.1002/pra2.812)); it supports the relevance of automated assistance, but not replacing contextual human evidence for symbolic function.
- Literary topic modeling and computational literary history provide established methodological context ([Schöch 2017](http://www.digitalhumanities.org/dhq/vol/11/2/000291/000291.html); [Jockers & Mimno 2013](https://doi.org/10.1016/j.poetic.2013.08.005); [Underwood 2019](https://press.uchicago.edu/ucp/books/book/chicago/D/bo35853783.html); [Bode 2018](https://press.umich.edu/Books/A/A-World-of-Fiction)). Embedding and topic-model sources are recorded in the matrix for technical framing.

## Narrow research gap (provisional)

A defensible contribution may lie in a reproducible, span-grounded comparison of independently retrieved concrete motifs (bells, botanical imagery, seasonal imagery) with model-derived thematic associations across English-language poems dated 1798–1929, followed by blinded contextual review of whether and how a motif functions symbolically. The gap is provisional: this scan does not establish priority, and existing scholarship may address parts of this combination. Novelty should be framed around the corpus, paired retrieval/model comparison, segment-level evidence, and explicit validation—not the general idea of computationally tracing motifs or tropes.

## Decision

Keep bells and flowers as feasible retrieval families for a narrowed pilot; retain seasonal imagery as a separately reported family rather than combining it with flowers. Do not yet promise a five-period historical trend: lexical candidates exist in all five bins, but early-period candidate concentration is high (for example, Felicia Hemans supplies about half of early-period lexical hits for all three families). Contextual annotation, author sensitivity, date-source review, and an independent validation sample are required before interpreting changes as symbolic-function shifts.
