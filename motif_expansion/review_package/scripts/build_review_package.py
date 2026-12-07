#!/usr/bin/env python3
"""Assemble an auditable review ZIP without full corpus data or the unsealed key."""
from pathlib import Path
import shutil,hashlib,json,zipfile,datetime
ROOT=Path('.'); SRC=Path('motif_expansion'); STAGE=SRC/'review_package'; ZIP=Path('motif_expansion_feasibility_review.zip')
if STAGE.exists(): shutil.rmtree(STAGE)
STAGE.mkdir(parents=True)

def add(src,dst):
    src=Path(src)
    if not src.exists():
        missing.append(str(src));return False
    target=STAGE/dst; target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,target);return True
missing=[]
add('motif_expansion/MOTIF_EXPANSION_SUMMARY.md','MOTIF_EXPANSION_SUMMARY.md')
add('motif_expansion/family_comparison_summary.csv','family_comparison_summary.csv')
add('additional_motif_feasibility_plan.md','additional_motif_feasibility_plan.md')
for f in ['input_manifest.json','baseline_reconciliation.csv','period_population.csv','source_field_comparison.json','source_field_disagreements.csv','family_facet_alignment.csv']:
 add('motif_expansion/00_baseline/'+f,'00_baseline/'+f)
for f in ['motif_expansion_lexicon_v0.1.json','motif_expansion_lexicon.json','lexicon_revision_log.csv','lexicon_tests.txt','motif_scope_codebook.md']:
 add('motif_expansion/01_lexicon/'+f,'01_lexicon/'+f)
for f in ['lexical_hits.csv','poem_family_signals.csv','family_period_summary.csv','family_decade_summary.csv','family_author_summary.csv','family_author_sensitivity.csv','subtype_period_summary.csv','lexical_term_summary.csv','family_overlap.csv','family_overlap_patterns.csv','reference_reconciliation.csv']:
 add('motif_expansion/02_screen_v1/'+f,'02_retrieval/'+f)
for f in ['hit_segment_mapping.parquet','poem_family_localization.csv','localization_summary.csv','localization_period_summary.csv','localization_sensitivity.csv']:
 add('motif_expansion/03_localization/'+f,'03_localization/'+f)
for f in ['model_overlap_summary.csv','matched_budget_comparison.csv','matched_budget_set_overlap.csv','threshold_sensitivity.csv','affinity_degree_audit.csv','detm_coverage_by_family.csv','retrieval_disagreement_examples.csv']:
 add('motif_expansion/04_model_comparison/'+f,'04_model_comparison/'+f)
for f in ['pilot_allocation.csv','pilot_blind.csv','pilot_review_20_blind.csv','pilot_review_20_form.csv','development_examples.csv','pilot_raw.jsonl','pilot_annotations.jsonl','pilot_evidence_ledger.csv','pilot_summary_by_family.csv','PILOT_STATUS.md','pilot_sample_manifest.json','pilot_run_manifest.json']:
 add('motif_expansion/05_contextual_pilot/'+f,'05_contextual_pilot/'+f)
for f in ['family_dossiers.md','motif_selection_matrix.csv','motif_selection_decision.md','proposal_addendum_notes.md']:
 add('motif_expansion/06_selection/'+f,'06_selection/'+f)
add('motif_expansion_screen.py','scripts/motif_expansion_screen.py')
for f in ['build_m2_m3_m4.py','build_pilot_sample.py','run_pilot_llm.py','retry_pilot_errors.py','validate_pilot_outputs.py','finish_m6.py','build_review_package.py']:
 add('motif_expansion/scripts/'+f,'scripts/'+f)
readme='''# Motif expansion feasibility review package\n\nStart with `MOTIF_EXPANSION_SUMMARY.md`. The package contains the frozen lexicon, exact-offset full-corpus retrieval, localization and model-comparison outputs, the blinded Llama 3 8B pilot, and a provisional selection memo.\n\nThe pilot allocation key and case-ID crosswalk are intentionally excluded because independent reader labels are not locked. The selected human packet is available at `05_contextual_pilot/pilot_review_20_blind.csv` with its blank form. When the 20 labels are locked, join the separately held workspace key and produce the by-stratum comparison. Missing human-only files are listed in `manifest.json`.\n\nNo full canonical corpus, full model export, or model embeddings are included. Their source paths and SHA-256 values are recorded in `00_baseline/input_manifest.json`.\n'''
(STAGE/'README.md').write_text(readme)
# Hash all packaged files before writing manifest; manifest itself is excluded from its file hash map.
def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
files=sorted(p for p in STAGE.rglob('*') if p.is_file())
source_manifest=json.loads((STAGE/'00_baseline/input_manifest.json').read_text())
manifest={'created':datetime.datetime.now(datetime.timezone.utc).isoformat(),'package_root':'motif_expansion_feasibility','file_count':len(files),'files_sha256':{p.relative_to(STAGE).as_posix():sha(p) for p in files},'source_input_hashes':source_manifest.get('sha256',{}),'execution_status':{'M0':'complete; source IDs, operational years, segment offsets and reference sets reconciled','M1':'complete; v1.0 frozen, 18 synthetic checks passed, development examples exact','M2':'complete; seven-family lexical screen and author/period outputs','M3':'complete; exact mapping and recurrence reconciled','M4':'complete; threshold, matched-budget and overlap comparisons','M5':'LLM pilot complete as available; human review remains pending','M6':'provisional selection memo complete','M7':'review package assembled'},'omitted_files':{'pilot_key.csv':'held separately until independent human labels are locked','pilot_case_id_crosswalk.csv':'held separately with the allocation key','pilot_review_selection_key.csv':'held separately until human labels are locked','pilot_review_results.csv':'not generated because no human judgments were supplied','pilot_reader_lock.json':'not generated because no human labels were locked','pilot_summary_by_stratum.csv':'not generated before the blind key can be joined'},'other_missing_optional_outputs':missing,'full_corpus_or_model_data_included':False}
(STAGE/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
if ZIP.exists():ZIP.unlink()
with zipfile.ZipFile(ZIP,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted(STAGE.rglob('*')):
  if p.is_file():z.write(p,Path('motif_expansion_feasibility')/p.relative_to(STAGE))
Path(str(ZIP)+'.sha256').write_text(f'{sha(ZIP)}  {ZIP.name}\n')
print(json.dumps({'zip':str(ZIP),'bytes':ZIP.stat().st_size,'sha256':sha(ZIP),'packaged_files':len(files)+1,'missing_optional':missing},indent=2))
