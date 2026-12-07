#!/usr/bin/env python3
"""Validate LLM output structure and quote provenance without unsealing the pilot key."""
from pathlib import Path
import json,re,hashlib,collections
import pandas as pd
P=Path('motif_expansion/05_contextual_pilot')
rows=[json.loads(x) for x in (P/'pilot_raw.jsonl').read_text().splitlines() if x.strip()]
blind=pd.read_csv(P/'pilot_blind.csv',keep_default_na=False).set_index('case_id')
valid_presence={'Present','Absent','Uncertain'}
valid_enum={'expression':{'Literal','Figurative','Implicit','Mixed','Not_applicable','Uncertain'},'extent':{'Localized','Recurring','Pervasive','Not_applicable','Uncertain'},'significance':{'Incidental','Supporting','Central','Not_applicable','Uncertain'},'motif_theme_relationship':{'Direct','Contextual','Incidental','None','Uncertain'},'confidence':{'High','Medium','Low'}}
def norm_map(s):
    out=[]; mapping=[]; i=0
    while i<len(s):
        if s[i].isspace():
            j=i+1
            while j<len(s) and s[j].isspace(): j+=1
            if out and out[-1]!=' ':
                out.append(' ');mapping.append((i,j))
            i=j
        else:
            out.append(s[i].casefold());mapping.append((i,i+1));i+=1
    return ''.join(out),mapping

def locate(text,q):
    if not isinstance(q,str) or not q.strip():return 'empty_quote',[]
    exact=[]; start=0
    while True:
        x=text.find(q,start)
        if x<0:break
        exact.append((x,x+len(q)));start=x+1
    if exact:return 'exact',exact
    nt,mp=norm_map(text); nq,_=norm_map(q.strip()); positions=[];start=0
    while True:
        x=nt.find(nq,start)
        if x<0:break
        y=x+len(nq)
        if x<len(mp) and y>0: positions.append((mp[x][0],mp[y-1][1]))
        start=x+1
    # Unique normalized matches only are recoverable; repeated matches are quarantined as ambiguous.
    if len(positions)==1:return 'whitespace_only_unique',positions
    if len(positions)>1:return 'whitespace_only_ambiguous',positions
    return 'unmatched',[]

def schema_check(a):
    if not isinstance(a,dict):return False,'not_object'
    required=['motif_presence','subtypes','expression','extent','significance','literary_themes','symbolic_functions','motif_theme_relationship','relationship_rationale','evidence','ambiguities_or_alternative_readings','confidence']
    miss=[k for k in required if k not in a]
    if miss:return False,'missing:'+','.join(miss)
    if a['motif_presence'] not in valid_presence:return False,'bad_motif_presence'
    for k,vals in valid_enum.items():
        if a[k] not in vals:return False,'bad_'+k
    for k in ['subtypes','literary_themes','symbolic_functions','evidence','ambiguities_or_alternative_readings']:
        if not isinstance(a[k],list):return False,'bad_type_'+k
    if any(not isinstance(x,dict) or not isinstance(x.get('evidence_quote'),str) for x in a['symbolic_functions']):return False,'bad_function_entry'
    if any(not isinstance(x,dict) or not isinstance(x.get('quote'),str) for x in a['evidence']):return False,'bad_evidence_entry'
    return True,'valid'
ann_out=[]; ledger=[]
for r in rows:
    case=r['case_id']; family=r['family']; text=blind.loc[case,'poem_text']; a=r.get('annotation'); ok,why=schema_check(a) if a is not None else (False,'no_annotation')
    ev=[]
    if isinstance(a,dict):
        for i,e in enumerate(a.get('evidence',[]) if isinstance(a.get('evidence'),list) else []):
            q=e.get('quote','') if isinstance(e,dict) else ''; status,spans=locate(text,q)
            ev.append((status,spans))
            ledger.append({'case_id':case,'family':family,'claim_type':'general_evidence','claim_index':i,'claim_label':e.get('role','') if isinstance(e,dict) else '', 'quote':q,'provenance_status':status,'offset_candidates':';'.join(f'{x}:{y}' for x,y in spans),'canonical_excerpt':text[spans[0][0]:spans[0][1]] if status=='whitespace_only_unique' else (text[spans[0][0]:spans[0][1]] if spans else ''),'interpretive_support':'pending_independent_human_review'})
        for i,f in enumerate(a.get('symbolic_functions',[]) if isinstance(a.get('symbolic_functions'),list) else []):
            q=f.get('evidence_quote','') if isinstance(f,dict) else ''; status,spans=locate(text,q)
            ledger.append({'case_id':case,'family':family,'claim_type':'function_evidence','claim_index':i,'claim_label':f.get('function','') if isinstance(f,dict) else '', 'quote':q,'provenance_status':status,'offset_candidates':';'.join(f'{x}:{y}' for x,y in spans),'canonical_excerpt':text[spans[0][0]:spans[0][1]] if status=='whitespace_only_unique' else (text[spans[0][0]:spans[0][1]] if spans else ''),'interpretive_support':'pending_independent_human_review' if status in {'exact','whitespace_only_unique'} else 'quarantined_untraceable'})
    traceable=sum(st in {'exact','whitespace_only_unique'} for st,_ in ev)
    function_status=[]
    if isinstance(a,dict):
        for f in a.get('symbolic_functions',[]) if isinstance(a.get('symbolic_functions'),list) else []:
            st,_=locate(text,f.get('evidence_quote','') if isinstance(f,dict) else '')
            function_status.append(st)
    presence=a.get('motif_presence','') if isinstance(a,dict) else ''
    ann_out.append({'case_id':case,'family':family,'model':r.get('model',''),'run_status':r.get('status',''),'schema_valid':ok,'schema_result':why,'motif_presence':presence, 'extent':a.get('extent','') if isinstance(a,dict) else '', 'significance':a.get('significance','') if isinstance(a,dict) else '', 'function_proposals_n':len(a.get('symbolic_functions',[])) if isinstance(a,dict) and isinstance(a.get('symbolic_functions'),list) else 0,'traceable_general_evidence_n':traceable,'general_evidence_n':len(ev),'positive_has_traceable_evidence':bool(presence=='Present' and traceable>0),'traceable_function_quotes_n':sum(x in {'exact','whitespace_only_unique'} for x in function_status),'function_quotes_n':len(function_status),'function_support_status':'pending_human_interpretation' if all(x in {'exact','whitespace_only_unique'} for x in function_status) else 'one_or_more_function_quotes_quarantined','annotation':a,'raw_response':r.get('raw_response',''),'attempts':r.get('attempts',[])})
with (P/'pilot_annotations.jsonl').open('w') as f:
    for x in ann_out:f.write(json.dumps(x,ensure_ascii=False)+'\n')
pd.DataFrame(ledger).to_csv(P/'pilot_evidence_ledger.csv',index=False)
# Per-family summaries only: the sampling key remains sealed until human reader labels are locked.
summary=[]
for fam,g in pd.DataFrame(ann_out).groupby('family'):
    valid=g[g.schema_valid]
    summary.append({'family':fam,'selected_n':len(g),'model_calls_completed_n':int((g.run_status=='ok').sum()),'context_limited_n':int((g.run_status=='context_limited').sum()),'error_or_invalid_run_n':int((~g.run_status.isin(['ok','context_limited'])).sum()),'schema_valid_n':int(g.schema_valid.sum()),'present_n':int((valid.motif_presence=='Present').sum()),'present_with_traceable_evidence_n':int(valid.positive_has_traceable_evidence.sum()),'absent_n':int((valid.motif_presence=='Absent').sum()),'uncertain_n':int((valid.motif_presence=='Uncertain').sum()),'traceable_function_quotes_n':int(valid.traceable_function_quotes_n.sum()),'function_proposals_n':int(valid.function_proposals_n.sum()),'function_interpretation':'not validated; human review pending'})
pd.DataFrame(summary).to_csv(P/'pilot_summary_by_family.csv',index=False)
# Do not produce the requested by-stratum summary without unlocking the independent review key.
(P/'PILOT_STATUS.md').write_text('''# Contextual pilot status\n\nThe 100-case sample, allocation, blinded packet and separate key are prepared. Llama 3 8B (`llama3:latest`) was used as an explicitly disclosed local fallback because the preferred Qwen2.5 14B model was not installed. Its outputs are exploratory model predictions, not human judgments.\n\n`pilot_annotations.jsonl` and `pilot_evidence_ledger.csv` report JSON/schema validity and quote provenance. Exact or whitespace-only recoverable quotations establish provenance only; all interpretive support remains pending independent review. Function quotes that cannot be traced are quarantined.\n\nThe independent human review has not been performed. `pilot_review_blind.csv` is a blank reader form. No `pilot_reader_lock.json`, `pilot_review_results.csv`, or by-stratum comparison is generated. The allocation key remains sealed in `pilot_key.csv`; do not join it to model predictions until the reviewer labels are locked. The 6,045-word case is marked context-limited under the predeclared 5,600-word cap.\n''')
print('validated',len(ann_out),'annotations; traceability ledger rows',len(ledger))
print(pd.DataFrame(summary).to_string(index=False))
