# Contextual pilot status

The 100-case stratified sample is complete. Each of the five new families has 20 poem-family cases across four operational-year periods; all 100 poem IDs are unique across the sample. The 20-case human subset contains one case per family-period, with the four candidate/model strata rotated across periods and selected before model predictions were reviewed.

Qwen2.5 14B was not installed. The study used the already-installed local `llama3:latest` (Meta-Llama-3-8B-Instruct) through Ollama 0.40.19, CPU, 8,192-token context, temperature 0, seed 1798, and an 800-token output cap. This fallback is disclosed in `pilot_run_manifest.json`; its predictions are exploratory and are not independent human judgments.

Of 100 sampled cases, 98 returned schema-valid annotations, one 6,045-word poem exceeded the predeclared 5,600-word cap, and one request remained an HTTP error after one retry. The error and context-limited case are missing model judgments, not Absent. The machine predicted presence in 90/98 schema-valid cases; these enriched-sample counts are not accuracy or prevalence estimates.

`pilot_annotations.jsonl` and `pilot_evidence_ledger.csv` report structure and quote provenance. Exact or unique whitespace-only recovered quotations establish wording and offsets only. Function support remains pending contextual human interpretation; untraceable function quotes are quarantined.

The 20-case human review has not been completed (0/20). Use `pilot_review_20_blind.csv` and `pilot_review_20_form.csv`. The key and ID crosswalk remain separate in the workspace. No reader lock, human result file, or by-stratum comparison is generated before the blind judgments are locked.
