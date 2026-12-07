#!/usr/bin/env python3
"""Retry only pilot API errors once; preserve initial failure and never exceed two attempts."""
from pathlib import Path
import json,time
from run_pilot_llm import call,prompt,parse
P=Path('motif_expansion/05_contextual_pilot')
raw=P/'pilot_raw.jsonl'; blind=Path(P/'pilot_blind.csv')
rows=[json.loads(x) for x in raw.read_text().splitlines() if x.strip()]
import pandas as pd
texts=pd.read_csv(blind,keep_default_na=False).set_index('case_id')
for r in rows:
    if r.get('status')!='error':continue
    case=r['case_id']; started=time.time(); attempt={'attempt':2,'status':'error'}
    try:
        response=call(r.get('model','llama3:latest'),prompt(r['family'],texts.loc[case,'poem_text']),r.get('seed',1798),r.get('context_window',8192),800)
        content=response.get('response',''); annotation=parse(content)
        attempt.update(status='ok' if annotation is not None else 'invalid_json',raw_response=content,eval_count=response.get('eval_count'),prompt_eval_count=response.get('prompt_eval_count'),done_reason=response.get('done_reason'))
        r.update(raw_response=content,annotation=annotation,status='ok' if annotation is not None else 'invalid_json_after_retries',duration_seconds=round(time.time()-started,2),eval_count=response.get('eval_count'),prompt_eval_count=response.get('prompt_eval_count'),done_reason=response.get('done_reason'))
    except Exception as e:
        attempt.update(error=f'{type(e).__name__}: {e}')
        r['status']='error_after_retry';r['retry_error']=attempt['error']
    prior=list(r.get('attempts',[]))
    if not prior and r.get('error'):
        prior=[{'attempt':1,'status':'error','error':r['error']}]
    r['attempts']=prior+[attempt]
    print(json.dumps({'case_id':case,'retry_status':attempt['status'],'duration_seconds':round(time.time()-started,2)}),flush=True)
raw.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
