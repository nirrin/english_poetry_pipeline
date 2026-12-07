#!/usr/bin/env python3
"""Prepare and validate bounded two-stage LLM repairs for preflight_002.

This tool never creates human annotations, silently edits the frozen baseline, or
accepts fuzzy quotations. Repaired model output remains provisional.
"""
import csv, json, hashlib
from pathlib import Path
import pandas as pd
import sys

ROOT=Path(__file__).resolve().parents[2]
RUN1=ROOT/'hidden_motifs/runs/preflight_001'
RUN2=ROOT/'hidden_motifs/runs/preflight_002'
CTX=RUN1/'03_retrieval/contextual_validation'
OUT=RUN2/'02_annotation_repair'
MARKER='\nCOMPLETE POEM TEXT:\n'

def jread(p): return [json.loads(x) for x in p.read_text(encoding='utf-8').splitlines() if x.strip()]
def jwrite(p,rows): p.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf-8')
def csvwrite(p,rows,fields):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def exact_in_segment(text, quote):
    if not isinstance(quote,str) or not quote.strip(): return ('invalid_quote',None,None,0)
    matches=[]; i=0
    while (pos:=text.find(quote,i))>=0:
        matches.append(pos); i=pos+1
    if len(matches)!=1: return ('not_found' if not matches else 'ambiguous',None,None,len(matches))
    p=matches[0]; return ('verified',p,p+len(quote),1)

def prepare_stage_b():
    requests={ (r['poem_id'],r['family']):r for r in jread(CTX/'annotation_requests.jsonl') }
    stage_a={(r['poem_id'],r['family']):r for r in jread(OUT/'stage_a_requests.jsonl') }
    raw=jread(OUT/'stage_a_results.jsonl')
    rawmap={(r['poem_id'],r['family']):r for r in raw}
    seg=pd.read_parquet(RUN1/'04_segment_provenance/analysis_segments.parquet')
    segmap={str(r.segment_id):(str(r.poem_id),int(r.start_char),int(r.end_char),str(r.segment_text)) for r in seg.itertuples(index=False)}
    evidence_rows=[]; stage_b=[]; bycase={}
    for key,req in requests.items():
        if key not in stage_a or key not in rawmap: continue
        a=rawmap.get(key,{})
        ann=a.get('annotation',{}) if isinstance(a,dict) else {}
        items=ann.get('evidence',[]) if isinstance(ann,dict) else []
        verified=[]
        if isinstance(items,list):
            for n,e in enumerate(items):
                if not isinstance(e,dict): e={}
                sid=str(e.get('segment_id','')); quote=e.get('quote',''); segrow=segmap.get(sid)
                status='invalid_segment_id'; start=end=None; count=0
                if segrow and segrow[0]==key[0]:
                    status,ls,le,count=exact_in_segment(segrow[3],quote)
                    if status=='verified': start=segrow[1]+ls;end=segrow[1]+le
                    else: ls=le=None
                elif segrow: status='segment_wrong_poem'
                ev_id=f'E{n+1}'
                row={'poem_id':key[0],'family':key[1],'evidence_id':ev_id,'segment_id':sid,'quote':quote,
                     'role':e.get('role',''),'stage_a_status':status,'start_char':start,'end_char':end,
                     'match_count_in_segment':count,'source_segment_sha256':hashlib.sha256(segrow[3].encode()).hexdigest() if segrow else '',
                     'motif_relevance_status':'model_candidate_only' if status=='verified' else 'unverified'}
                evidence_rows.append(row)
                if status=='verified': verified.append({**row,'local_start':ls,'local_end':le})
        prompt_text=requests[key]['prompt'].split(MARKER,1)[1]
        if len(verified):
            evidence_text='\n'.join(f"[{v['evidence_id']}] segment={v['segment_id']} role={v['role']} exact_quote={v['quote']}\ncontext_before={segmap[v['segment_id']][3][max(0,v['local_start']-180):v['local_start']]}\ncontext_after={segmap[v['segment_id']][3][v['local_end']:v['local_end']+180]}" for v in verified)
        else: evidence_text='No Stage A quotation was verified. Do not invent or quote evidence.'
        famdef=('Bells: literal bell, chime, knell, carillon, belfry, or identifiable bell-like ringing. Cockcrow, bellows, surf, generic music, drums or mere announcement do not qualify by analogy alone.' if key[1]=='bells' else 'Flowers/gardens: botanical flowers, named flowers, blossoms or gardens in literal or figurative use. Exclude unrelated word senses; general green scenery or unnamed fragrance alone is insufficient.')
        prompt=f'''Stage B: make a provisional contextual annotation from the complete poem and the supplied Stage A evidence. Do not see or infer prior model labels, scores, author, date, sample stratum, or expected trend.\n\nMotif definition: {famdef}\n\nClarified rules: presence is separate from significance; a real motif can be incidental. Theme co-presence does not prove a link. Repeated words in one passage do not establish recurrence. If absent, use expression/extent/significance Not_applicable, relationship None, and no symbolic functions; independent themes may still be named.\n\nOnly these evidence IDs may be cited. Do not create new quotations. A traceable quote is not automatically motif-relevant. If the verified passages do not support presence, state Absent or Uncertain as warranted by the whole text, and explain the issue. For every cited evidence ID, identify whether it supports motif presence, function context, ambiguity, or counterevidence.\n\nVerified Stage A evidence:\n{evidence_text}\n\nReturn ONLY JSON with keys motif_presence, expression, extent, significance, symbolic_functions (array of strings), literary_themes (array of strings), motif_theme_relationship, relationship_rationale (string), evidence (array of objects {{"evidence_id":"E1","role":"presence|function|ambiguity|counterevidence"}}), ambiguities_or_alternative_readings (array of strings), confidence. Enums: presence Present/Absent/Uncertain; expression Literal/Figurative/Implicit/Mixed/Not_applicable/Uncertain; extent Localized/Recurring/Pervasive/Not_applicable/Uncertain; significance Incidental/Supporting/Central/Not_applicable/Uncertain; relationship Direct/Contextual/Incidental/None/Uncertain; confidence High/Medium/Low. Cite no nonexistent ID.\n\nCOMPLETE POEM TEXT:\n{prompt_text}'''
        stage_b.append({'poem_id':key[0],'family':key[1],'prompt':prompt,'verified_evidence_ids':[v['evidence_id'] for v in verified]})
        bycase[key]=ann.get('presence_candidate','Invalid') if isinstance(ann,dict) else 'Invalid'
    expected={k for k,v in rawmap.items() if isinstance(v.get('annotation'),dict)}; got={(r['poem_id'],r['family']) for r in stage_b}
    if expected!=got: raise ValueError(f'Stage B cases mismatch missing={len(expected-got)} extra={len(got-expected)}')
    csvwrite(OUT/'stage_a_evidence_ledger.csv',evidence_rows,['poem_id','family','evidence_id','segment_id','quote','role','stage_a_status','start_char','end_char','match_count_in_segment','source_segment_sha256','motif_relevance_status'])
    jwrite(OUT/'stage_b_requests.jsonl',stage_b)
    print(json.dumps({'stage_b_cases':len(stage_b),'stage_a_evidence_items':len(evidence_rows),'stage_a_verified_quotes':sum(x['stage_a_status']=='verified' for x in evidence_rows),'stage_a_unverified_quotes':sum(x['stage_a_status']!='verified' for x in evidence_rows)},indent=2))

def finalize():
    sys.path.insert(0,str(ROOT))
    import final_annotation_repair_audit as audit
    originals={(r['poem_id'],r['family']):r for r in jread(CTX/'feasibility_annotations.jsonl')}
    raw_a={(r['poem_id'],r['family']):r for r in jread(OUT/'stage_a_results.jsonl')}
    raw_b={(r['poem_id'],r['family']):r for r in jread(OUT/'stage_b_raw.jsonl')}
    b_requests={(r['poem_id'],r['family']):r for r in jread(OUT/'stage_b_requests.jsonl')}
    ev_rows=list(csv.DictReader((OUT/'stage_a_evidence_ledger.csv').open(encoding='utf-8')))
    evmap={}
    for e in ev_rows: evmap.setdefault((e['poem_id'],e['family']),{})[e['evidence_id']]=e
    requests={(r['poem_id'],r['family']):r for r in jread(CTX/'annotation_requests.jsonl')}
    segments=pd.read_parquet(RUN1/'04_segment_provenance/analysis_segments.parquet')
    segments_by_poem={str(pid):g[['segment_id','start_char','end_char']].to_dict('records') for pid,g in segments.groupby('poem_id')}
    repaired=[]; log=[]; ledger=[]; flags=[]
    for key,orig in originals.items():
        row=json.loads(json.dumps(orig,ensure_ascii=False)); changed=key in raw_b
        old=(orig.get('annotation') or {}) if isinstance(orig.get('annotation'),dict) else {}
        stage_b=raw_b.get(key,{})
        if changed and isinstance(stage_b.get('annotation'),dict):
            new=stage_b['annotation']; mapped=[]; mapping_ok=True
            refs=new.get('evidence',[])
            if not isinstance(refs,list): refs=[]; mapping_ok=False
            for ref in refs:
                eid=ref.get('evidence_id') if isinstance(ref,dict) else None
                e=evmap.get(key,{}).get(str(eid))
                if not e or e['stage_a_status']!='verified': mapping_ok=False; continue
                mapped.append({'quote':e['quote'],'start':int(e['start_char']),'end':int(e['end_char']),'segment_id':e.get('segment_id',''),'role':str(ref.get('role','presence')),'stage_a_role':e.get('role',''),'evidence_id':str(eid)})
            new['evidence']=mapped
            row['annotation']=new
            row['annotation_status']='parsed'
            row['model']=stage_b.get('model','qwen2.5:14b')
            row['evidence_validation']=[{'valid':True,'reason':'stage_a_quote_exact_within_canonical_segment','start':x['start'],'end':x['end']} for x in mapped]
            row['evidence_count']=len(mapped); row['evidence_valid_count']=len(mapped)
            row['revision']={'revision_id':'preflight_002_stage_b','original_annotation_sha256':hashlib.sha256(json.dumps(old,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),'codebook_version':'1.0+clarification-addendum','stage_a_presence_candidate':raw_a.get(key,{}).get('annotation',{}).get('presence_candidate','Invalid'),'stage_b_response_valid_json':True,'evidence_mapping_complete':mapping_ok,'human_reviewed':False,'admission_status':'provisional_model_supported' if new.get('motif_presence')=='Present' and any(x.get('stage_a_role')=='motif_presence' for x in mapped) else ('quarantined_unsupported_positive' if new.get('motif_presence')=='Present' else 'provisional_model_only')}
            has_presence_evidence=any(x.get('stage_a_role')=='motif_presence' for x in mapped)
            log.append({'poem_id':key[0],'family':key[1],'revision_id':'preflight_002_stage_b','original_presence':old.get('motif_presence','Invalid'),'revised_presence':new.get('motif_presence','Invalid'),'change_reason':'targeted two-stage evidence repair; see response and ledger','repair_model':'qwen2.5:14b','attempts':1,'evidence_ids_old':';'.join(str(i+1) for i in range(len(old.get('evidence',[])))),'evidence_ids_new':';'.join(str(x.get('evidence_id','')) for x in mapped),'inclusion_status':'provisional_model_supported' if new.get('motif_presence')=='Present' and has_presence_evidence else ('quarantined_unsupported_positive' if new.get('motif_presence')=='Present' else 'provisional_model_only'),'stage_a_present':raw_a.get(key,{}).get('annotation',{}).get('presence_candidate','Invalid'),'stage_b_error':''})
        else:
            old_invalid=bool(audit.schema_errors(old))
            old_ev=old.get('evidence',[]) if isinstance(old.get('evidence'),list) else []
            row['revision']={'revision_id':'preflight_002_no_repair','original_annotation_sha256':hashlib.sha256(json.dumps(old,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),'human_reviewed':False,'admission_status':'excluded_schema_invalid' if old_invalid else ('quarantined_unsupported_positive' if old.get('motif_presence')=='Present' and not any(e.get('valid') for e in orig.get('evidence_validation',[]) if isinstance(e,dict)) else 'original_provisional_only')}
            if old_invalid: row['annotation_status']='excluded_schema_invalid'
            if changed:
                reason=stage_b.get('error','invalid_stage_b_response')
                log.append({'poem_id':key[0],'family':key[1],'revision_id':'preflight_002_failed','original_presence':old.get('motif_presence','Invalid'),'revised_presence':'Invalid','change_reason':'repair attempt failed; original preserved','repair_model':'qwen2.5:14b','attempts':1,'evidence_ids_old':';'.join(str(i+1) for i in range(len(old.get('evidence',[])))),'evidence_ids_new':'','inclusion_status':'excluded_repair_failed','stage_a_present':raw_a.get(key,{}).get('annotation',{}).get('presence_candidate','Invalid'),'stage_b_error':reason})
        ann=row.get('annotation',{}) if isinstance(row.get('annotation'),dict) else {}
        presence=ann.get('motif_presence','Invalid')
        schema_bad=bool(audit.schema_errors(ann))
        pos=presence=='Present'; ev=ann.get('evidence',[]) if isinstance(ann.get('evidence'),list) else []
        traceable=[]
        reqtext=requests[key]['prompt'].split(MARKER,1)[1]
        original_evidence=old.get('evidence',[]) if isinstance(old.get('evidence'),list) else []
        for i,oe in enumerate(original_evidence):
            if not isinstance(oe,dict): oe={}
            status,os,oeend,on=audit.verify(reqtext,oe)
            replacement=('superseded_by_stage_b' if ev else 'quarantined_no_replacement') if changed else ('quarantined_unresolved' if status not in ('exact_offsets','unique_exact_match') else 'original_traceable_provisional')
            segid=next((str(sg['segment_id']) for sg in segments_by_poem.get(key[0],[]) if os is not None and oeend is not None and int(sg['start_char'])<=os and oeend<=int(sg['end_char'])), '')
            ledger.append({'poem_id':key[0],'family':key[1],'evidence_revision':'original','evidence_id':f'original_{i+1}','prior_evidence_id':'','segment_id':segid,'old_quote':oe.get('quote',''),'new_quote':'','start_char':os,'end_char':oeend,'canonical_text_sha256':hashlib.sha256(reqtext.encode()).hexdigest(),'quote_verification':status,'motif_relevance_status':'not_independently_adjudicated','function_support_status':'original_model_claim_not_human_reviewed','disposition':replacement,'exclusion_reason':'' if status in ('exact_offsets','unique_exact_match') else status})
        for i,e in enumerate(ev):
            status,s,t,n=audit.verify(reqtext,e)
            traceable.append(status in ('exact_offsets','unique_exact_match'))
            original_quotes=[x.get('quote','') for x in old.get('evidence',[]) if isinstance(x,dict)]
            old_quote=e.get('quote','') if e.get('quote','') in original_quotes else ''
            stage_a_role=evmap.get(key,{}).get(e.get('evidence_id',''),{}).get('role','') if changed else ''
            segid=e.get('segment_id','')
            if not segid and s is not None and t is not None: segid=next((str(sg['segment_id']) for sg in segments_by_poem.get(key[0],[]) if int(sg['start_char'])<=s and t<=int(sg['end_char'])), '')
            prior=[]
            if changed and e.get('evidence_id'): prior.append('stage_a_candidate:'+str(e['evidence_id']))
            prior.extend(f'original_{j+1}' for j,q in enumerate(original_quotes) if q==e.get('quote',''))
            ledger.append({'poem_id':key[0],'family':key[1],'evidence_revision':'repaired' if changed else 'current_original','evidence_id':e.get('evidence_id',f'original_{i+1}'),'prior_evidence_id':';'.join(prior),'segment_id':segid,'old_quote':old_quote,'new_quote':e.get('quote',''),'start_char':s,'end_char':t,'canonical_text_sha256':hashlib.sha256(reqtext.encode()).hexdigest(),'quote_verification':status,'motif_relevance_status':'provisional_stage_b_presence' if status in ('exact_offsets','unique_exact_match') and stage_a_role=='motif_presence' and presence=='Present' else ('traceable_not_human_adjudicated' if status in ('exact_offsets','unique_exact_match') else 'unverified'),'function_support_status':'provisional_model_judgment_pending_human_review','disposition':'provisional_not_human_adjudicated' if status in ('exact_offsets','unique_exact_match') else 'quarantined_unresolved','exclusion_reason':'' if status in ('exact_offsets','unique_exact_match') else status})
        stage_a_case=[x for x in ev_rows if (x['poem_id'],x['family'])==key]
        used_evidence_ids={str(e.get('evidence_id','')) for e in ev}
        for cand in stage_a_case:
            quote=cand.get('quote',''); oldquotes=[x.get('quote','') for x in original_evidence if isinstance(x,dict)]
            oldid=next((f'original_{j+1}' for j,q in enumerate(oldquotes) if q==quote),'')
            cstatus='exact_within_declared_segment' if cand.get('stage_a_status')=='verified' else cand.get('stage_a_status','unverified')
            cited=cand.get('evidence_id','') in used_evidence_ids
            if changed: disposition='cited_by_stage_b' if cited else ('not_cited_by_stage_b' if cstatus=='exact_within_declared_segment' else 'quarantined_unverified')
            else: disposition='stage_b_not_run'
            ledger.append({'poem_id':key[0],'family':key[1],'evidence_revision':'stage_a_candidate','evidence_id':cand.get('evidence_id',''),'prior_evidence_id':oldid,'segment_id':cand.get('segment_id',''),'old_quote':quote if oldid else '','new_quote':quote,'start_char':cand.get('start_char',''),'end_char':cand.get('end_char',''),'canonical_text_sha256':hashlib.sha256(reqtext.encode()).hexdigest(),'quote_verification':cstatus,'motif_relevance_status':'model_candidate_only','function_support_status':'provisional_stage_b_review' if cited else 'not_supported_or_not_reviewed','disposition':disposition,'exclusion_reason':'' if cstatus=='exact_within_declared_segment' else cstatus})
        f=[]
        if schema_bad:f.append('schema_invalid')
        if pos and not any(traceable):f.append('positive_without_traceable_evidence')
        if changed and pos and not any(ok and evmap.get(key,{}).get(e.get('evidence_id',''),{}).get('role')=='motif_presence' for e,ok in zip(ev,traceable)):f.append('positive_without_presence_role_evidence')
        if presence=='Absent' and ann.get('symbolic_functions'):f.append('absent_with_asserted_function')
        if ann.get('motif_theme_relationship') in ('Direct','Contextual') and not str(ann.get('relationship_rationale','')).strip():f.append('missing_relationship_rationale')
        if pos and any(traceable) and not ev:f.append('internal_evidence_error')
        flags.extend({'poem_id':key[0],'family':key[1],'flag':v,'is_repaired_case':changed} for v in f)
        repaired.append(row)
    queue=list(csv.DictReader((OUT/'original_audit/repair_queue.csv').open(encoding='utf-8')))
    queue += [{'poem_id':'json_900030_0020','family':'bells','repair_reason':'known bellows false-positive review'}, {'poem_id':'json_900030_0066','family':'bells','repair_reason':'known cockcrow false-positive review'}]
    logged={(x['poem_id'],x['family']) for x in log}
    for q in queue:
        key=(q['poem_id'],q['family'])
        if key not in logged:
            reason='long full-text prompt exceeded practical inference context/runtime; left for human review' if key[0] in {'legacy_004520','legacy_002922'} else 'no completed Stage B response; original annotation preserved and claim quarantined for human review'
            old=(originals.get(key,{}).get('annotation') or {})
            log.append({'poem_id':key[0],'family':key[1],'revision_id':'preflight_002_unresolved','original_presence':old.get('motif_presence','Invalid'),'revised_presence':'Unchanged/excluded','change_reason':reason,'repair_model':'qwen2.5:14b','attempts':1 if key in raw_a else 0,'evidence_ids_old':';'.join(str(i+1) for i in range(len(old.get('evidence',[])))),'evidence_ids_new':'','inclusion_status':'excluded_or_quarantined_pending_human_review','stage_a_present':raw_a.get(key,{}).get('annotation',{}).get('presence_candidate','Not completed'),'stage_b_error':'not completed'})
    jwrite(OUT/'feasibility_annotations_repaired.jsonl',repaired)
    csvwrite(OUT/'annotation_repair_log.csv',log,['poem_id','family','revision_id','original_presence','revised_presence','change_reason','repair_model','attempts','evidence_ids_old','evidence_ids_new','inclusion_status','stage_a_present','stage_b_error'])
    csvwrite(OUT/'evidence_ledger.csv',ledger,['poem_id','family','evidence_revision','evidence_id','prior_evidence_id','segment_id','old_quote','new_quote','start_char','end_char','canonical_text_sha256','quote_verification','motif_relevance_status','function_support_status','disposition','exclusion_reason'])
    csvwrite(OUT/'repaired_consistency_flags.csv',flags,['poem_id','family','flag','is_repaired_case'])
    by_revision={name:[x for x in ledger if x['evidence_revision']==name] for name in ('original','stage_a_candidate','repaired','current_original')}
    print(json.dumps({'repair_queue_cases_dispositioned':len(log),'full_cases':len(repaired),'schema_or_consistency_flags':len(flags),'original_spans':len(by_revision['original']),'original_unresolved_spans':sum(x['quote_verification'] not in ('exact_offsets','unique_exact_match') for x in by_revision['original']),'stage_a_candidate_spans':len(by_revision['stage_a_candidate']),'stage_a_exact_segment_quotes':sum(x['quote_verification']=='exact_within_declared_segment' for x in by_revision['stage_a_candidate']),'stage_a_rejected_or_unverified_quotes':sum(x['quote_verification']!='exact_within_declared_segment' for x in by_revision['stage_a_candidate']),'final_annotation_spans':len(by_revision['repaired'])+len(by_revision['current_original']),'final_traceable_spans':sum(x['quote_verification'] in ('exact_offsets','unique_exact_match') for x in by_revision['repaired']+by_revision['current_original']),'positive_without_trace':sum(x['flag']=='positive_without_traceable_evidence' for x in flags)},indent=2))

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(); ap.add_argument('action',choices=['prepare-stage-b','finalize']); args=ap.parse_args()
    prepare_stage_b() if args.action=='prepare-stage-b' else finalize()
