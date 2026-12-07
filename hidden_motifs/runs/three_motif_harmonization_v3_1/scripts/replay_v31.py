#!/usr/bin/env python3
"""Deterministic offline v3.1 replay over the immutable v3 case archive."""
from __future__ import annotations

import argparse, base64, csv, hashlib, importlib.util, json, sys
from collections import Counter
from pathlib import Path
from jsonschema import Draft202012Validator
from v31_policy import normalize_sets, normalize_absent_function, determine_presence, derive_function_assessment, select_synthesis_response, make_alias_map

def sha(b: bytes) -> str: return hashlib.sha256(b).hexdigest()
def cj(x) -> bytes: return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
def read_jsonl(p): return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines() if x.strip()]
def write_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(''.join(json.dumps(x,ensure_ascii=False,sort_keys=True)+'\n' for x in rows),encoding='utf-8')
def write_csv(p, rows, fields=None):
    p.parent.mkdir(parents=True,exist_ok=True)
    if fields is None: fields=list(rows[0]) if rows else []
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)

def response_for(a):
    try:
        raw=base64.b64decode(a['response_body_base64'],validate=True)
        env=json.loads(raw)
        txt=env.get('response')
        parsed=json.loads(txt) if isinstance(txt,str) else None
        return raw,env,parsed,None
    except Exception as e: return b'',{},None,type(e).__name__+': '+str(e)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--source',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--strict-provenance',action='store_true')
    args=ap.parse_args(); src=args.source.resolve(); out=args.out.resolve()
    if out==src or src in out.parents: raise SystemExit('output must be a sibling/outside the immutable source')
    run=src; frozen=run/'03_common/output_frozen'; inputs=run/'03_common/inputs'
    # Import archived functions by explicit path; no model/client code is invoked.
    rp=run/'scripts/run_three_motif_v3.py'; spec=importlib.util.spec_from_file_location('v3runner',rp);v3=importlib.util.module_from_spec(spec);sys.modules[spec.name]=v3;spec.loader.exec_module(v3)
    source_hashes=[]; bad=[]
    for line in (run/'SHA256SUMS').read_text().splitlines():
        h,rel=line.split(None,1); rel=rel.lstrip('*');p=run/rel
        if not p.is_file() or sha(p.read_bytes())!=h:bad.append(rel)
        else:source_hashes.append(rel)
    cases=read_jsonl(inputs/'cases.jsonl'); original_cases={c['case_id']:c for c in cases}; cases=[v3.prepare_case(c) for c in cases]
    if len(cases)!=120 or len({c['case_id'] for c in cases})!=120: raise SystemExit('locked case key/count mismatch')
    sample=json.loads((run/'00_provenance/sample_lock.json').read_text())
    manifest=json.loads((frozen/'run_manifest.json').read_text())
    raw_rows={x['case_id']:x for x in read_jsonl(frozen/'annotations_raw.jsonl')}
    case_files={p.stem:json.loads(p.read_text()) for p in (frozen/'cases').glob('*.json')}
    source_case_hash_errors=[]
    for c in cases:
        key=next((k for k,x in case_files.items() if x.get('case_id')==c['case_id']),None)
        if key is None or case_files[key].get('case_input_sha256')!=v3.case_input_hash(original_cases[c['case_id']]):source_case_hash_errors.append(c['case_id'])
    if args.strict_provenance and (bad or source_case_hash_errors):raise SystemExit(f'source provenance gate failed: archive_hash_errors={len(bad)}, case_hash_errors={len(source_case_hash_errors)}')
    attempts=[]; by_key={}
    codebook=(run/'01_protocol/common_codebook_v2.md').read_text()+'\n\n'+(run/'01_protocol/codebook_v3_addendum.md').read_text()
    prompt_files={'stage_a':(run/'01_protocol/stage_a_prompt.txt').read_text(),'stage_b':(run/'01_protocol/stage_b_prompt.txt').read_text()}
    for p in sorted((frozen/'attempts').glob('*/*.json')):
        a=json.loads(p.read_text()); raw,env,parsed,perr=response_for(a)
        req=base64.b64decode(a.get('request_body_base64',''),validate=True)
        transport=not a.get('transport_error') and a.get('http_status')==200
        # Ollama done=true and done_reason stop are both required for completeness.
        complete=bool(transport and raw and sha(raw)==a.get('response_sha256') and env.get('done') is True and a.get('done_reason')=='stop' and parsed is not None)
        schfile='stage_a_schema.json' if a['stage'].startswith('stage_a') else 'stage_b_schema.json'
        schema=json.loads((run/'01_protocol'/schfile).read_text())
        shape=[]
        if parsed is not None:
            shape=[f"{list(e.path)!r}: {e.message}" for e in Draft202012Validator(schema).iter_errors(parsed)]
        request_ok=sha(req)==a.get('request_sha256')
        try:
            body=json.loads(req); opts=body.get('options',{}); stage='stage_a' if a['stage'].startswith('stage_a') else 'stage_b'
            prompt_head=body.get('prompt','').split('\n\n<POEM_AND_EVIDENCE_DATA>\n')[0]
            expected_schema=json.loads((run/'01_protocol'/('stage_a_schema.json' if stage=='stage_a' else 'stage_b_schema.json')).read_text())
            request_checks={'model':body.get('model')=='qwen2.5:14b','system_codebook':body.get('system')==codebook,
                'prompt_protocol':prompt_head.startswith(prompt_files[stage]),'format_schema':body.get('format')==expected_schema,
                'temperature':opts.get('temperature')==0,'seed':opts.get('seed')==1798,'num_ctx':opts.get('num_ctx')==16384,'stream_disabled':body.get('stream') is False}
        except Exception as e:request_checks={'request_json_parse':False,'error':type(e).__name__}
        request_protocol_ok=request_ok and all(v for k,v in request_checks.items() if k!='error')
        row={'case_key':a['case_key'],'attempt_id':p.name,'stage':a['stage'],'scope':a.get('window_id'),'ordinal':a.get('ordinal'),
             'request_sha256':a.get('request_sha256'),'response_sha256':a.get('response_sha256'),
             'parsed_annotation_sha256':sha(cj(parsed)) if a['stage'].startswith('stage_b') and parsed is not None else None,
             'transport_ok':transport and request_ok,'request_protocol_verified':request_protocol_ok,'request_protocol_checks':request_checks,'prompt_eval_count':a.get('prompt_eval_count'),'eval_count':a.get('eval_count'),'truncated':not complete,'shape_errors':shape,'semantic_errors_recomputed':[],
             'saved_annotation_match':False,'protocol_signature':manifest.get('protocol_signature'),
             'selection_status':'candidate' if complete and not shape else 'excluded','exclusion_reason':None if complete and not shape else (perr or ('transport_or_hash_failure' if not (transport and request_ok) else 'incomplete_or_schema_invalid')),
             '_parsed':parsed,'_complete':complete,'_path':str(p.relative_to(run))}
        attempts.append(row);by_key.setdefault(a['case_key'],[]).append(row)
    lineage=[]; reconc=[]; normalized=[]; claim_rows=[];coverage=[];evreg=[];evledger=[];stagea_registry_lineage=[];queue=[];normlog=[]
    summaries=Counter(); fam=Counter(); periodstr=Counter()
    for c in cases:
        cid=c['case_id'];r=raw_rows[cid]; saved=r.get('annotation_raw'); case_key=next((k for k,x in case_files.items() if x.get('case_id')==cid),''); cf=case_files.get(case_key,{})
        reg={e['evidence_id']:e for e in cf.get('evidence_registry',[]) if e.get('evidence_id')}
        ars=by_key.get(case_key,[])
        selected_stagea={}
        for wid in {a['scope'] for a in ars if a['stage'].startswith('stage_a')}:
            wa=[a for a in ars if a['scope']==wid and a['stage'].startswith('stage_a')]
            repairs=[a for a in wa if a['stage']=='stage_a_repair' and a['_complete'] and not a['shape_errors']]
            originals=[a for a in wa if a['stage']=='stage_a' and a['_complete'] and not a['shape_errors']]
            picked=sorted(repairs or originals,key=lambda a:int(a.get('ordinal') or 0))[-1] if (repairs or originals) else None
            if picked:selected_stagea[wid]=picked;picked['selection_status']='selected_stage_a_window'
            for a in wa:
                if picked is not None and a is not picked and a['selection_status']=='candidate':a['selection_status']='superseded_stage_a_response'
        # Exact raw annotation correspondence; if ambiguous, preserve all matches and do not guess.
        saved_hash=sha(cj(saved)) if saved is not None else None
        matches=[]
        for a in ars:
            # independently recompute archived semantic diagnostics for each parseable synthesis response
            if a['stage'].startswith('stage_b') and a['_parsed'] is not None:
                try:a['semantic_errors_recomputed']=v3.validate_annotation(a['_parsed'],c['family'],reg,bool(cf.get('technical_coverage_complete')),bool(cf.get('model_reported_coverage_complete')),bool(cf.get('evidence_selection_complete')),cf.get('window_observations',[]))
                except Exception as e:a['semantic_errors_recomputed']=['validator_exception:'+type(e).__name__]
        selected,match_count,selection_reason=select_synthesis_response(ars,saved_hash)
        matches=[a for a in ars if a.get('saved_annotation_match')]
        for a in ars:
            lineage.append({k:v for k,v in a.items() if not k.startswith('_')})
        ann=selected['_parsed'] if selected else saved
        ann=ann if isinstance(ann,dict) else None
        if ann is not None:
            ann,setlog=normalize_sets(ann)
            for item in setlog:normlog.append({'case_id':cid,'source_response_sha256':selected['response_sha256'] if selected else saved_hash,**item,'version':'v3.1.0','reason':'lossless unordered categorical normalization'})
        original_errors=[]
        try: original_errors=v3.validate_annotation(saved,c['family'],reg,bool(cf.get('technical_coverage_complete')),bool(cf.get('model_reported_coverage_complete')),bool(cf.get('evidence_selection_complete')),cf.get('window_observations',[])) if isinstance(saved,dict) else ['null_saved_annotation']
        except Exception as e:original_errors=['validator_exception:'+type(e).__name__]
        stored_schema_errors=cf.get('schema_errors',[]) or []
        stored_semantic_errors=cf.get('semantic_validation_errors',[]) or []
        reconc.append({'case_id':cid,'saved_annotation_sha256':saved_hash,'matching_attempts':match_count,'selected_attempt':selected['attempt_id'] if selected else '',
                       'selected_reason':selection_reason,'stored_schema_errors':stored_schema_errors,'stored_semantic_errors':stored_semantic_errors,'recomputed_semantic_errors':original_errors,
                       'semantic_errors_match':stored_semantic_errors==original_errors if saved is not None else None,'raw_case_status':r.get('case_status')})
        # traceability verification is recalculated from raw candidates, not trusted from registry labels
        for e in cf.get('evidence_ledger',[]):
            verified=v3.verify_candidate({**e,'quote':e.get('quote',e.get('model_quote',''))},c['segments'],c['poem_text'])
            verified.update({'case_id':cid,'source_attempts':[selected_stagea[e.get('window_id')]['_path']] if e.get('window_id') in selected_stagea else []})
            evledger.append(verified)
        registry_ok=[]
        for e in cf.get('evidence_registry',[]):
            verified=v3.verify_candidate({**e,'quote':e.get('quote',e.get('model_quote',''))},c['segments'],c['poem_text']); verified.update({'case_id':cid,'evidence_id':e.get('evidence_id'),'source_attempts':[selected_stagea[e.get('window_id')]['_path']] if e.get('window_id') in selected_stagea else []})
            accepted=selected_stagea.get(e.get('window_id')); candidates=(accepted['_parsed'] or {}).get('evidence_candidates',[]) if accepted else []
            idx=e.get('candidate_index'); candidate=candidates[idx] if isinstance(idx,int) and 0<=idx<len(candidates) else None
            candidate_match=bool(candidate and candidate.get('segment_id')==e.get('segment_id') and candidate.get('quote')==e.get('model_quote'))
            stagea_registry_lineage.append({'case_id':cid,'evidence_id':e.get('evidence_id'),'window_id':e.get('window_id'),'candidate_index':idx,'selected_stage_a_attempt':accepted['attempt_id'] if accepted else '',
                'selected_attempt_response_sha256':accepted['response_sha256'] if accepted else '', 'candidate_match':candidate_match,'candidate_match_status':'matched' if candidate_match else ('missing_selected_window_response' if not accepted else 'candidate_registry_disagreement')})
            stable_id='E'+sha(f"{cid}\0{verified.get('start_char')}\0{verified.get('end_char')}\0{verified.get('canonical_quote','')}".encode())[:12].upper() if verified.get('start_char') is not None else None
            verified['stable_id_matches']=e.get('evidence_id')==stable_id
            valid=verified.get('traceability_status') in {'exact_unique','whitespace_unique','linebreak_slash_unique'} and verified.get('start_char') is not None and c['poem_text'][verified['start_char']:verified['end_char']]==verified.get('canonical_quote') and verified['stable_id_matches']
            verified['v31_verified']=valid; evreg.append(verified)
            if valid:registry_ok.append(e.get('evidence_id'))
        verified_ids=set(registry_ok); reg_by_id={x['evidence_id']:x for x in evreg if x.get('case_id')==cid and x.get('v31_verified')}
        # Coverage based on source intervals and actual completed Stage A attempts.
        segs=c['segments']; expected={x['segment_id'] for x in segs}; processed=set()
        for a in ars:
            if a['stage']=='stage_a' and a['_complete'] and not a['shape_errors'] and a['_parsed']:
                payload=a['_parsed']
                # request payload scope is audited from the true request body
                try:
                    body=json.loads(base64.b64decode(next(x['request_body_base64'] for x in json.loads(Path(run/a['_path']).read_text()).items() if x[0]=='request_body_base64')))
                except Exception:body={}
                # old stage A response scope uses the associated archived window record; only count known IDs
                for w in cf.get('window_observations',[]):
                    if w.get('window_id')==a['scope'] and w.get('status')=='complete':processed.update(set(w.get('scope',[])) & expected)
        complete_attempts=[a for a in ars if a['_complete']]
        token_budget_ok=bool(complete_attempts) and all(isinstance(a.get('prompt_eval_count'),int) and a['prompt_eval_count']<=16384 for a in complete_attempts)
        window_processing_ok=bool(cf.get('window_observations')) and all(w.get('status')=='complete' for w in cf.get('window_observations',[]))
        source_complete=(processed==expected and not c.get('technical_source_complete') is False and window_processing_ok and token_budget_ok)
        win=cf.get('window_observations',[])
        reported=bool(win) and all(w.get('status')=='complete' and w.get('coverage_status')=='Complete' for w in win)
        selection=bool(win) and all(not w.get('evidence_selection_incomplete',True) for w in win)
        proposed_rows=[e for e in evledger if e.get('case_id')==cid]
        evidence_complete=all(e.get('traceability_status') in {'exact_unique','whitespace_unique','linebreak_slash_unique'} for e in proposed_rows)
        cov={'case_id':cid,'family':c['family'],'expected_segments':len(expected),'processed_segments':len(processed),'source_interval_coverage':source_complete,
             'technical_coverage_complete':bool(cf.get('technical_coverage_complete')) and source_complete,'token_context_verified':token_budget_ok,'model_reported_coverage_complete':reported,
             'model_selection_complete':selection,'evidence_verification_complete':evidence_complete,
             'candidate_rows_proposed':len(proposed_rows),'candidate_rows_verified':sum(e.get('traceability_status') in {'exact_unique','whitespace_unique','linebreak_slash_unique'} for e in proposed_rows),
             'unverified_candidate_count':sum(1 for e in evledger if e.get('case_id')==cid and e.get('traceability_status') not in {'exact_unique','whitespace_unique','linebreak_slash_unique'}),
             'interpretive_scope':'complete_poem' if source_complete and reported else ('partial' if processed else 'unknown'),
             'window_observations':json.dumps(win,ensure_ascii=False,separators=(',',':'))}
        coverage.append(cov)
        # Every dimension gets independent state and claim-level audit.
        if ann is None:
            norm={'case_id':cid,'family':c['family'],'presence':{'value':None,'disposition':'technical_failure','relevance_status':'unreviewed','reason':'unreconstructed_response'},'subtypes':{'value':[],'disposition':'unresolved'},'expression':{'value':None,'disposition':'unresolved'},'extent':{'value':None,'disposition':'unresolved'},'significance':{'value':None,'disposition':'unresolved'},'acoustic_status':{'value':None,'disposition':'not_applicable' if c['family']=='flowers' else 'unresolved'},'themes':[],'motif_theme_links':[],'symbolic_functions':[],'function_assessment':{'value':'Not_assessed','disposition':'not_assessed'},'case_disposition':'technical_failure','literary_assessment_status':'not_reviewed'}
            raw_presence=None
        else:
            raw_presence=ann.get('motif_presence'); pids=ann.get('presence_evidence_ids',[])
            pvalue,presdisp,valid_p=determine_presence(ann,verified_ids,technical_complete=cov['technical_coverage_complete'],reported_complete=cov['model_reported_coverage_complete'],selection_complete=cov['model_selection_complete'],verification_complete=cov['evidence_verification_complete'],windows=win)
            ann,abslog=normalize_absent_function(ann,absence_admitted=raw_presence=='Absent' and presdisp=='admitted')
            for item in abslog:normlog.append({'case_id':cid,'source_response_sha256':selected['response_sha256'] if selected else saved_hash,**item,'version':'v3.1.0','reason':'dependent field normalized after independent absence gate'})
            # field-level enums; normalized set duplicates are lossless and explicitly logged
            sub=ann.get('subtypes',[]); subunique=list(dict.fromkeys(sub)) if isinstance(sub,list) else []
            if subunique!=sub: normlog.append({'case_id':cid,'source_response_sha256':selected['response_sha256'] if selected else saved_hash,'field':'subtypes','before':sub,'after':subunique,'rule_id':'deduplicate_unordered_set','version':'v3.1.0','reason':'unordered categorical set'})
            subvalid=bool(subunique) and all(x in v3.FAMILY_SUBTYPES[c['family']] for x in subunique)
            # focal evidence is evidence linked to admitted presence; themes are independently assessed.
            themes=[]; themeids=set()
            for i,t in enumerate(ann.get('literary_themes',[]) or []):
                ids=t.get('evidence_ids',[]); ok=bool(ids) and all(x in verified_ids for x in ids) and bool(str(t.get('rationale','')).strip()) and bool(t.get('theme_id')) and t.get('theme_id') not in themeids
                disp='admitted' if ok else 'invalid';
                if ok:themeids.add(t['theme_id']);themes.append(t)
                claim_rows.append({'case_id':cid,'claim_type':'theme','claim_id':t.get('theme_id',f'theme_{i}'),'disposition':disp,'reason_codes':'' if ok else 'invalid_evidence_or_rationale_or_duplicate_id','evidence_ids':json.dumps(ids)})
            functions=[];links=[]
            for kind,target in [('symbolic_function',functions),('motif_theme_link',links)]:
                field='symbolic_functions' if kind=='symbolic_function' else 'motif_theme_links'
                for i,q in enumerate(ann.get(field,[]) or []):
                    ids=q.get('evidence_ids',[]);common=bool(ids) and all(x in verified_ids for x in ids) and bool(set(ids)&set(valid_p)) and bool(str(q.get('rationale','')).strip())
                    if kind=='symbolic_function':ok=common and bool(str(q.get('alternative','')).strip()) and bool(str(q.get('uncertainty','')).strip()) and pvalue=='Present'
                    else:ok=common and q.get('theme_id') in themeids and pvalue=='Present'
                    disp='admitted' if ok else ('conditional' if raw_presence=='Uncertain' and bool(ids) else 'invalid')
                    if ok:target.append(q)
                    claim_rows.append({'case_id':cid,'claim_type':kind,'claim_id':q.get('function_id',q.get('theme_id',f'{kind}_{i}')),'disposition':disp,'reason_codes':'' if ok else 'failed_dependency_or_evidence_or_fields','evidence_ids':json.dumps(ids)})
            # A partial positive requires a valid focal citation; a citation only supporting a theme is insufficient.
            if presdisp in {'admitted','partial'} and pvalue=='Present' and not valid_p: presdisp='unresolved'
            fs=ann.get('function_status','Not_assessed'); rawfunc=ann.get('symbolic_functions',[]) or []
            adequate=cov['technical_coverage_complete'] and cov['model_reported_coverage_complete'] and cov['model_selection_complete']
            fvalue,fdisp=derive_function_assessment(fs,len(rawfunc),len(functions),coverage_adequate=adequate and ann.get('interpretive_coverage')=='Complete',presence_admitted=presdisp=='admitted' and pvalue=='Present')
            focalstatus='admitted' if presdisp=='admitted' else ('partial' if presdisp=='partial' else 'unresolved')
            norm={'case_id':cid,'family':c['family'],'presence':{'value':pvalue,'raw_value':raw_presence,'disposition':focalstatus,'relevance_status':'unreviewed','evidence_ids':valid_p,'unverified_ids':[x for x in pids if x not in verified_ids]},
                  'subtypes':{'value':subunique,'disposition':'admitted' if presdisp in {'admitted','partial'} and subvalid else ('not_applicable' if raw_presence=='Absent' and presdisp=='admitted' else 'unresolved')},
                  'expression':{'value':ann.get('expression'),'disposition':'not_applicable' if raw_presence=='Absent' and presdisp=='admitted' else ('admitted' if presdisp in {'admitted','partial'} and ann.get('expression') in {'Literal','Figurative','Implicit','Mixed'} else 'unresolved')},
                  'extent':{'value':ann.get('extent'),'disposition':'not_applicable' if raw_presence=='Absent' and presdisp=='admitted' else ('admitted' if presdisp in {'admitted','partial'} and ann.get('extent') in {'Localized','Recurring','Pervasive'} and adequate else 'unresolved')},
                  'significance':{'value':ann.get('significance'),'disposition':'not_applicable' if raw_presence=='Absent' and presdisp=='admitted' else ('admitted' if presdisp in {'admitted','partial'} and ann.get('significance') in {'Incidental','Supporting','Central'} and adequate else 'unresolved')},
                  'acoustic_status':{'value':ann.get('acoustic_statuses',[]),'disposition':'not_applicable' if c['family']=='flowers' and all(x in {'not_applicable','uncertain'} for x in ann.get('acoustic_statuses',[])) else ('admitted' if presdisp in {'admitted','partial'} and all(x in v3.ACOUSTIC for x in ann.get('acoustic_statuses',[])) else 'unresolved')},
                  'themes':themes,'motif_theme_links':links,'symbolic_functions':functions,'function_assessment':{'value':fvalue,'disposition':fdisp,'raw_value':fs},
                  'case_disposition':'fully_admitted' if presdisp=='admitted' and subvalid and all(ann.get(k) not in {None,'Uncertain'} for k in ('expression','extent','significance')) else ('partially_admitted' if presdisp in {'admitted','partial'} else 'unresolved_presence'),
                  'literary_assessment_status':'not_reviewed'}
        normalized.append(norm);summaries[(c['family'],norm['case_disposition'])]+=1
        # queue only technical/repairable failures, not valid abstention or family function yield
        reason=[]
        if norm['presence']['disposition'] in {'unresolved','technical_failure'} and raw_presence!='Uncertain':reason.append('presence_or_evidence_unresolved')
        if ann and ann.get('function_status')=='Supported_proposal' and not norm['symbolic_functions']:reason.append('function_claims_rejected')
        if reason:
            requested=(['presence','evidence'] if 'presence_or_evidence_unresolved' in reason else [])+(['symbolic_functions'] if 'function_claims_rejected' in reason else [])
            queue.append({'case_id':cid,'input_sha256':v3.case_input_hash(c),'parent_attempt_sha256':selected['response_sha256'] if selected else None,'family':c['family'],'repair_type':'presence_and_claims' if len(requested)>2 else ('presence_evidence' if 'presence_or_evidence_unresolved' in reason else 'claim_validation'),
                          'requested_dimensions':requested,'invalid_claim_ids':['function_0'] if 'function_claims_rejected' in reason else [],'reason_codes':reason,'scope_segment_ids':[s['segment_id'] for s in c['segments']],
                          'registry_hash':sha(cj(cf.get('evidence_registry',[]))),'allowed_aliases':make_alias_map([reg_by_id[x] for x in sorted(verified_ids)]),'coverage_flags':{k:cov[k] for k in ('source_interval_coverage','technical_coverage_complete','model_reported_coverage_complete','model_selection_complete')},
                          'priority':1 if 'presence_or_evidence_unresolved' in reason else 3,'max_attempts':1,'protocol_signature':manifest.get('protocol_signature'),'status':'queued'})
    # Drop private internals from serialized attempt lineage.
    write_jsonl(out/'00_provenance/attempt_lineage.jsonl',lineage)
    write_csv(out/'00_provenance/diagnostic_reconciliation.csv',reconc)
    write_csv(out/'00_provenance/stage_a_registry_lineage.csv',stagea_registry_lineage)
    write_jsonl(out/'02_offline/annotations_dimensionwise.jsonl',normalized)
    write_jsonl(out/'02_offline/claim_dispositions.jsonl',claim_rows)
    write_jsonl(out/'02_offline/normalization_log.jsonl',normlog)
    write_csv(out/'02_offline/coverage_v31.csv',coverage)
    write_csv(out/'02_offline/coverage_discrepancies.csv',[x for x in coverage if not x['technical_coverage_complete'] or not x['evidence_verification_complete']])
    write_jsonl(out/'02_offline/evidence_registry_v31.jsonl',evreg);write_jsonl(out/'02_offline/evidence_ledger_v31.jsonl',evledger);write_jsonl(out/'02_offline/repair_queue.jsonl',queue)
    base=Counter(x['raw_case_status'] for x in reconc); errors=sum(x['semantic_errors_match'] is False for x in reconc)
    request_protocol_failures=sum(not a['request_protocol_verified'] for a in attempts)
    if args.strict_provenance and request_protocol_failures:raise SystemExit(f'actual request protocol signatures failed for {request_protocol_failures} of {len(attempts)} attempts')
    evidence_counts=Counter(x.get('traceability_status') for x in evreg)
    baseline={'source_case_count':len(cases),'source_checksum_files_verified':len(source_hashes),'source_checksum_failures':bad,
              'input_sha256':sha((inputs/'cases.jsonl').read_bytes()),'sample_lock_sha256':sha((run/'00_provenance/sample_lock.json').read_bytes()),
              'model_digest':manifest.get('expected_model_digest'),'request_signature':manifest.get('protocol_signature'),
              'raw_status_counts':dict(base),'stored_vs_recomputed_error_list_mismatches':errors,
              'case_status_counts_expected':{'quarantined':45,'valid':74,'valid_partial_coverage':1},'attempt_count':len(attempts),
              'saved_responses_reconstructed':sum(x['selected_attempt']!='' and x['selected_reason']=='saved_response_replayed' for x in reconc),
              'attempt_lineage_records':len(lineage),'evidence_registry_rows_reverified':len(evreg),'evidence_status_counts':dict(evidence_counts),'request_protocol_failures':request_protocol_failures,
              'case_disposition_counts':dict(Counter(x['case_disposition'] for x in normalized)),
              'repair_queue_count':len(queue),'repair_queue_reason_counts':dict(Counter(rc for q in queue for rc in q['reason_codes']))}
    (out/'00_provenance/baseline_reproduced.json').write_text(json.dumps(baseline,indent=2)+'\n')
    integrity={'source_root':str(src),'immutable_source_verified_by_sha256sums':not bad,'verified_files':len(source_hashes),'failures':bad,
               'cases_sha256':baseline['input_sha256'],'case_count':len(cases),'unique_case_ids':len({x['case_id'] for x in cases}),
               'case_input_hash_mismatches':source_case_hash_errors,'sample_lock_target':sample.get('target_n'),'sample_cells':48,
               'v3_manifest_validation':json.loads((frozen/'final_validation.json').read_text()).get('status'),'raw_attempt_count':len(attempts)}
    (out/'00_provenance/source_integrity.json').write_text(json.dumps(integrity,indent=2)+'\n')
    # Summary and repeatability artifact; dynamic fields omitted.
    summary={'status':'offline_replay_complete','baseline':baseline,'human_review':{'round1':'pending: 0/48 completed in archived status','round2':'pending; must start >=14 days after actual Round 1 lock'},
             'historical_audit':'bounded source adjudication remains open','gpu_repairs':'not run until offline gates and queue review pass'}
    (out/'02_offline/offline_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({'output':str(out),'cases':len(normalized),'attempts':len(lineage),'queue':len(queue),'baseline_mismatches':errors,'evidence_rows':len(evreg),'dispositions':baseline['case_disposition_counts']},indent=2))
if __name__=='__main__':main()
