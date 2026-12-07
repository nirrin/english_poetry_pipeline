#!/usr/bin/env python3
"""Create the WP2 author sensitivity and WP5/WP6 decision artifacts."""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "runs/preflight_001"
CSV = ROOT / "inputs/hdbscan_soft_membership_results.csv"
OUT = RUN / "06_readiness"
LIT = RUN / "05_literature"
OUT.mkdir(parents=True, exist_ok=True)
LIT.mkdir(parents=True, exist_ok=True)

# WP2: leave-one-author-out counts for predeclared pairs, raw support threshold .65.
df = pd.read_csv(CSV)
score_cols = []
for i in range(59):
    prefix = f"soft_weighted_mean__F{i:02d}__"
    matches = [c for c in df.columns if c.startswith(prefix)]
    if len(matches) != 1:
        raise ValueError(f"Expected one column beginning {prefix!r}; found {matches}")
    score_cols.append(matches[0])
S = df[score_cols].to_numpy()
authors = df.author.fillna("[missing]").astype(str).to_numpy()
ids = df.poem_id.astype(str).to_numpy()
pairs = [(53,35),(53,42),(46,42),(46,45),(56,7),(56,17),(38,10),(35,42),(35,45),(46,53),(56,3),(4,16)]
records = []
for a,b in pairs:
    hit_a, hit_b = S[:,a] >= .65, S[:,b] >= .65
    joint = hit_a & hit_b
    counts = pd.Series(authors[joint]).value_counts()
    top_author = counts.index[0] if len(counts) else ""
    top_n = int(counts.iloc[0]) if len(counts) else 0
    n_joint = int(joint.sum())
    records.append({
        "facet_a":f"F{a:02d}","facet_b":f"F{b:02d}","threshold":.65,
        "poems_a":int(hit_a.sum()),"poems_b":int(hit_b.sum()),"joint":n_joint,
        "conditional_b_given_a":float(joint.sum()/hit_a.sum()) if hit_a.sum() else None,
        "unique_authors":int(pd.Series(authors[joint]).nunique()),
        "largest_author":top_author,"largest_author_share":top_n/n_joint if n_joint else None,
        "largest_author_joint_count":top_n,
        "joint_excluding_largest_author":n_joint-top_n,
        "conditional_excluding_largest_author":float((joint & (authors != top_author)).sum()/(hit_a & (authors != top_author)).sum()) if top_author and (hit_a & (authors != top_author)).sum() else None,
        "poem_weighted_rate":float(joint.mean()),
        "equal_author_rate":float(pd.DataFrame({"author":authors,"joint":joint}).groupby("author").joint.mean().mean()),
    })
pd.DataFrame(records).to_csv(OUT/"pair_author_sensitivity.csv",index=False)

# Literature matrix: scope of reading is stated in review_status and notes.
literature = [
 ["Navarro-Colorado, 2018","On Poetic Topic Modeling: Extracting Themes and Motifs From a Corpus of Spanish Poetry","Frontiers in Digital Humanities","10.3389/fdigh.2018.00015","https://www.frontiersin.org/articles/10.3389/fdigh.2018.00015/full","Poetry topic modeling; distinction between themes and motifs; human interpretation","Direct precedent for motif/theme distinction and computational poetry topic analysis","Abstract and article methods/conclusions checked","One Spanish corpus; does not establish English corpus findings"],
 ["Haider & Eger, 2019","Semantic Change and Emerging Tropes in a Large Corpus of New High German Poetry","Proceedings of the 3rd Joint SIGHUM Workshop","W19-4727","https://aclanthology.org/W19-4727/","Diachronic trope/semantic change in poetry","Shows historical trope tracking is an existing computational research direction","Abstract and paper metadata checked","German poetry; method and operationalization differ"],
 ["Fujita, 2022","On Segment Size in Poetry Analysis Using the Latent Dirichlet Allocation Method","Japanese Journal of Digital Humanities 3(1), 3–15","10.24576/jadh.3.1_3","https://www.jstage.jst.go.jp/article/jadh/3/1/3_2/_html/-char/en","Segmentation unit effects in poetry topic analysis","Supports treating poem segmentation as a methodological variable","Abstract and article metadata checked","Tennyson case; LDA, not motif validation"],
 ["Schöch, 2017","Topic Modeling Genre: An Exploration of French Classical and Enlightenment Drama","Digital Humanities Quarterly 11(2)","000291","http://www.digitalhumanities.org/dhq/vol/11/2/000291/000291.html","Genre, corpus design, interpretation of topic models","Useful methodological precedent for genre-sensitive interpretation","Abstract and article metadata checked","Drama rather than poetry"],
 ["Choi, 2023","Computational Thematic Analysis of Poetry via Bimodal Large Language Models","Proceedings of ASIS&T 60(1), 538–542","10.1002/pra2.812","https://doi.org/10.1002/pra2.812","LLM-supported thematic classification of poetry","Recent adjacent work on computational poem-level theme analysis","Abstract and publisher metadata checked","Short proceedings paper; not a validation standard for symbolic function"],
 ["Chen et al., 2023","Ditto: A Simple and Efficient Approach to Improve Sentence Embeddings","EMNLP 2023","2023.emnlp-main.359","https://aclanthology.org/2023.emnlp-main.359/","Sentence embedding quality and representation behavior","Relevant to interpretation of embedding-derived affinities","Abstract and paper metadata checked","General sentence representations; not poetry-specific"],
 ["Jockers & Mimno, 2013","Significant Themes in 19th-Century Literature","Poetics 41(6), 750–769","10.1016/j.poetic.2013.08.005","https://doi.org/10.1016/j.poetic.2013.08.005","Topic modeling and literary-historical themes","Provides literary topic-modeling precedent and cautions around interpretation","Bibliographic metadata and abstract-level description checked","Not specific to concrete motif spans"],
 ["Blei, Ng & Jordan, 2003","Latent Dirichlet Allocation","Journal of Machine Learning Research 3, 993–1022","JMLR 3","https://jmlr.org/papers/v3/blei03a.html","Probabilistic topic modeling foundations","Methodological background for D-ETM/topic-model comparison","Article metadata and abstract checked","Foundational method, not a literary validation study"],
 ["Hamilton, Leskovec & Jurafsky, 2016","Diachronic Word Embeddings Reveal Statistical Laws of Semantic Change","ACL 2016","P16-1141","https://aclanthology.org/P16-1141/","Historical semantic change in language representations","Background for distinguishing lexical change from changing motif function","Abstract and paper metadata checked","Word-level general language analysis, not poem-level symbolic reading"],
 ["Bode, 2018","A World of Fiction: Digital Collections and the Future of Literary History","University of Michigan Press","ISBN 9780472053863","https://press.umich.edu/Books/A/A-World-of-Fiction","Digital literary corpora and bibliographic/collection effects","Supports attention to corpus construction and textual provenance","Publisher description and metadata checked","Book-level description only in this bounded review"],
 ["Underwood, 2019","Distant Horizons: Digital Evidence and Literary Change","University of Chicago Press","ISBN 9780226612836","https://press.uchicago.edu/ucp/books/book/chicago/D/bo35853783.html","Computational literary history and evidence","Context for cautious historical inference from computational patterns","Publisher description and metadata checked","Book-level description only in this bounded review"],
]
pd.DataFrame(literature,columns=["citation","title","venue","doi_or_id","url","relevance","use_for_question","review_status","scope_limit"]).to_csv(LIT/"literature_matrix.csv",index=False)

queries = [
 ["2026-12-02","poetic topic modeling motifs themes corpus poetry Navarro Colorado","Google Scholar/web search","Frontiers article","Locate direct poetry topic/motif precedent"],
 ["2026-12-02","diachronic tropes poetry computational semantic change Haider Eger","ACL Anthology search","ACL paper","Check whether trope change over time is already studied"],
 ["2026-12-02","segment size poetry topic modeling LDA Tennyson","J-STAGE search","J-STAGE article","Find segment-unit sensitivity work"],
 ["2026-12-02","computational thematic analysis poetry large language models","Publisher/web search","ASIS&T proceedings","Locate recent LLM-assisted poetry theme analysis"],
 ["2026-12-02","topic modeling literary history genre DHQ poetry semantic change","ACL/DHQ/publisher searches","DHQ; ACL; press sources","Broaden method and literary-historical framing"],
]
pd.DataFrame(queries,columns=["date","query","search_route","source_found","purpose"]).to_csv(LIT/"search_log.csv",index=False)

(LIT/"annotated_bibliography.md").write_text("""# Focused literature review and research-gap decision\n\nThis is a bounded pre-research scan, not a systematic review. Records were screened at abstract, article metadata, or publisher-description level as indicated in `literature_matrix.csv`; the full books were not read for this phase.\n\n## Relevant findings\n\n- Poetry topic modeling already distinguishes thematic topics from recurring motifs and depends on human interpretation ([Navarro-Colorado 2018](https://www.frontiersin.org/articles/10.3389/fdigh.2018.00015/full)).\n- Diachronic computational work has already studied semantic change and emerging tropes in poetry ([Haider & Eger 2019](https://aclanthology.org/W19-4727/)). A claim that computationally tracking poetic motifs or tropes over time is itself novel would therefore be too broad.\n- Segmentation scale has been examined as a substantive modeling choice in poetry analysis ([Fujita 2022](https://www.jstage.jst.go.jp/article/jadh/3/1/3_2/_html/-char/en)). This is directly relevant because the corpus has separate analytical stanzas and upstream model chunks.\n- Recent work applies bimodal LLMs to computational thematic analysis of poetry ([Choi 2023](https://doi.org/10.1002/pra2.812)); it supports the relevance of automated assistance, but not replacing contextual human evidence for symbolic function.\n- Literary topic modeling and computational literary history provide established methodological context ([Schöch 2017](http://www.digitalhumanities.org/dhq/vol/11/2/000291/000291.html); [Jockers & Mimno 2013](https://doi.org/10.1016/j.poetic.2013.08.005); [Underwood 2019](https://press.uchicago.edu/ucp/books/book/chicago/D/bo35853783.html); [Bode 2018](https://press.umich.edu/Books/A/A-World-of-Fiction)). Embedding and topic-model sources are recorded in the matrix for technical framing.\n\n## Narrow research gap (provisional)\n\nA defensible contribution may lie in a reproducible, span-grounded comparison of independently retrieved concrete motifs (bells, botanical imagery, seasonal imagery) with model-derived thematic associations across English-language poems dated 1798–1929, followed by blinded contextual review of whether and how a motif functions symbolically. The gap is provisional: this scan does not establish priority, and existing scholarship may address parts of this combination. Novelty should be framed around the corpus, paired retrieval/model comparison, segment-level evidence, and explicit validation—not the general idea of computationally tracing motifs or tropes.\n\n## Decision\n\nKeep bells and flowers as feasible retrieval families for a narrowed pilot; retain seasonal imagery as a separately reported family rather than combining it with flowers. Do not yet promise a five-period historical trend: lexical candidates exist in all five bins, but early-period candidate concentration is high (for example, Felicia Hemans supplies about half of early-period lexical hits for all three families). Contextual annotation, author sensitivity, date-source review, and an independent validation sample are required before interpreting changes as symbolic-function shifts.\n""",encoding="utf-8")

acceptance = [
 ["WP0","Freeze inputs, environment and run metadata","pass","Input hashes, library versions, git state and substitutions recorded in run manifest."],
 ["WP1","Reconcile poem population, assignments, dashboard and D-ETM","qualified_pass","12,123 poems/89 labels; hierarchy and dashboard reconcile. D-ETM 9,543 current profiles reproduce; historical eligibility explanation and 8,064 snapshot remain unresolved."],
 ["WP1","Define affinity metrics and separate historical metrics","pass","Affinity is final-facet centroid cosine; 86.5%/0.6723 and 60.82%/0.5474 are distinct units and both preserved."],
 ["WP1","Reconcile historical residual outlier sets","blocked","Current 1,785 verified; stale 1,742 description has no source ID set for setwise comparison."],
 ["WP2","Characterize general affinity and compare representations","qualified_pass","Correlation, degree concentration, threshold sensitivity and matched-coverage sensitivity are exported. No independent ground truth selects a winning representation."],
 ["WP2","Author/period sensitivity for focal facet pairs","qualified_pass","Period tables and leave-largest-author-out diagnostics included; high concentration warrants author-balanced analysis."],
 ["WP2","Centroid geometric audit","blocked","Exact fitted output is reconstructed, but the 59-vector centroid artifact needed for independent geometry audit is not available."],
 ["WP3","Canonical text and independent lexical retrieval","pass","12,123 canonical poems, exact offsets for lexical spans; six regression examples pass."],
 ["WP3","Candidate diversity and historical coverage","qualified_pass","Each family has >100 candidates, >10 authors and candidates in five periods; early-period author concentration is substantial."],
 ["WP3","Blind contextual feasibility review","blocked","Sample and key are prepared; no human annotations or second reader are present."],
 ["WP4","Reconstruct model segments and poem scores","pass","91,235 model chunks and all three poem aggregation matrices reproduce with zero observed error."],
 ["WP4","Exact model-segment source localization","qualified_pass","Offsets recover for 77,484/91,235; 13,751 remain unrecoverable due to upstream preprocessing."],
 ["WP4","Date provenance for historical inference","qualified_pass","Operational dates are available; poem-level composition/first-publication dates are not independently established."],
 ["WP5","Review precedent and formulate a narrow gap","qualified_pass","Focused abstract/metadata-level scan completed; not systematic and does not establish novelty priority."],
 ["WP6","Prepare proposal v1.2 against intended question","blocked","Named v1.1 hidden-motifs proposal is absent; available proposal concerns a different research question."],
]
pd.DataFrame(acceptance,columns=["work_package","gate","status","evidence_and_limit"]).to_csv(OUT/"acceptance_matrix.csv",index=False)

(OUT/"proposal_v1_2_change_list.md").write_text("""# Proposal v1.2 change list (not applied)\n\nThe plan-named `hidden_motifs_research_plan_v1_1.md` / proposal v1.1 was not present in the checkout. The available `thesis_proposal_dh_metapoetics.md` asks a different question and is preserved unchanged. A line-edit cannot be responsibly made against the wrong proposal. Use this as the review checklist once the intended v1.1 is restored.\n\n1. Define the primary object as motif-to-theme/symbolic-function relations, not topic-model optimization.\n2. Frame bells, flowers/gardens, and seasonal imagery as three independent retrieval families; do not merge flora and seasonality.\n3. State candidate retrieval is not motif ground truth; require exact spans and blinded contextual annotation.\n4. Define the comparison between lexical candidates and final-facet cosine affinities, Two-Tier assignments, and D-ETM posteriors, keeping score scales distinct.\n5. Carry raw affinity and adjusted ranking representations in parallel; do not select a transformation without independent review.\n6. Include author-balanced and period-specific sensitivity; early-period concentration is a material risk.\n7. Document analysis segmentation separately from upstream model chunks and state the 13,751 missing exact source mappings.\n8. Treat corpus year as operational metadata until composition/publication dates are bibliographically checked.\n9. Narrow the historical claim to what the annotated sample and date evidence can support; do not promise a five-period trend yet.\n10. Cite prior computational studies of poetic themes, motifs, tropes and segmentation; claim only the specific validated workflow/corpus combination as a provisional contribution.\n\nRequired before drafting: recover the intended v1.1 and decide whether the meta-poetics proposal is a separate project.\n""",encoding="utf-8")

(OUT/"decision_memo.md").write_text("""# Pre-research decision memo — preflight_001\n\n## Decision\n\nProceed to a **bounded, human-validated pilot**, not the full historical study yet. The data and retrieval workflow are reproducible enough to support that pilot. The readiness gate for claims about motif presence, symbolic function, or historical change remains open pending blinded contextual review and date validation.\n\n## What reconciles\n\n- The frozen corpus contains 12,123 unique poems and 89 author labels. The current D-ETM snapshot contains profiles for 9,543 poems and is exactly reconstructed from 16,258 chunk posteriors with word-count-weighted means; 2,580 canonical poems have no profile. The older 8,064-poem manifest is a different, superseded snapshot with no matched eligibility ledger.\n- The 59-facet hierarchy maps to 35 submacros and 13 macros using the authoritative crosswalk. The dashboard matches assignment IDs exactly; displayed score differences are within 0.00005 rounding.\n- The 86.5% hard/soft alignment and 0.6723 median own affinity come from fitted poem embeddings. The 60.82% and 0.5474 values come from stanza/chunk affinities pooled to poem level. These are different units, and neither should replace the other.\n- Fitted poem and segment score reconstructions are exact against the available cached model inputs. The 1,785 current residual outliers are verified, but the older 1,742 count cannot be reconciled by IDs.\n\n## Feasibility and limits\n\nThe lexical candidate lists contain 989 bell, 3,747 flower/garden, and 4,440 seasonal poem-family candidates in the corpus. Each family appears in all five operational periods and spans at least 13 author labels in each period. However, early-period leading-author shares are high (about 0.46–0.51), and lexical presence is not contextual motif presence. Current thresholds and family vocabularies are exploratory.\n\nRaw affinities are highly correlated (mean pairwise correlation 0.6966), and 236 high-degree poems account for 82.92% of all weighted-mean supported poem-facet pair occurrences. Alternative rankings substantially alter joint selections: at matched marginal coverage, F53×F42 joint candidates change from 216 raw to 48 background-subtracted, 6 within-poem z-score, 216 percentile, and 25 regression residual. For F46×F45 the corresponding counts are 212, 37, 6, 212, and 13. These are sensitivity results, not evidence that one transform is more accurate.\n\n## Next bounded work\n\n1. Have a reader annotate the blinded sample using the supplied presence, expression, extent, theme-link, and evidence fields. Keep the score key separate until annotations are locked.\n2. Review a second-reader subset if available; otherwise label findings single-reader and provisional.\n3. Audit bibliographic dates for any poem used in historical claims.\n4. Recover the intended hidden-motifs proposal v1.1 before preparing v1.2; do not repurpose the available meta-poetics proposal.\n5. Only then decide whether to run a larger annotation study and formal historical analysis.\n\n## Deferrals\n\nNo model retraining, final threshold selection, centroid-geometry claim, full annotation, formal significance test, or literary claim is authorized by this feasibility run. The missing 59-centroid vectors and 13,751 source offsets are explicit limitations.\n""",encoding="utf-8")

print(json.dumps({"pair_rows":len(records),"literature_rows":len(literature),"acceptance_gates":len(acceptance)},indent=2))
