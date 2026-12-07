# Human validation findings — preflight_002

## Status: blocked pending independent human review

The selected blind packet contains 24 cases: 12 bells and 12 flowers/gardens. **No human responses were supplied or entered (0/24 complete).** The packet in `01_human_review/private_blind/human_review_blind.csv` remains blank, the separate sampling key is in `01_human_review/locked/`, and `review_lock_manifest.json` records that human labels have not been locked.

Consequently, no human–model confusion matrix, exact agreement, Cohen's kappa, dimension agreement, thematic-label overlap, or disagreement-case analysis is reported. Those quantities are undefined, not zero. No model output was used as a human substitute. The 160-case LLM results and 25-case Stage B repair remain provisional model judgments.

The model sample is stratified and enriched by retrieval/model agreement and disagreement groups. Even after human annotation, it would not support unweighted population precision or recall. The clarified codebook addendum is provided to the reviewer; the archived original v1.0 remains frozen. Any comparison to the original model answers must disclose this instruction difference.

## Materials for completion

- Blind packet: `../01_human_review/private_blind/human_review_blind.csv`
- Codebook v1.0 and clarification: `../01_human_review/private_blind/annotation_codebook_v1.0.md` and `../01_human_review/private_blind/annotation_codebook_addendum.md`
- Locked stratum key: `../01_human_review/locked/human_review_sample_key.csv`
- Lock status: `../01_human_review/locked/review_lock_manifest.json`

Do not reveal the key or model predictions until the reader's completed CSV is saved and hashed. A second reader on a predeclared subset is desirable. Until then, this project supports model-assisted candidate exploration only, not independent literary validation.
