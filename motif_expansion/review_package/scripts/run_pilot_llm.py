#!/usr/bin/env python3
"""Run the blinded motif feasibility packet against a local Ollama model."""
from pathlib import Path
import argparse, json, re, time, urllib.request, urllib.error
import pandas as pd

SCOPES={
'birds':'Bird as creature; birdsong; flight/nesting only when context supports avian reference. A word such as swallow or wing may have unrelated senses.',
'ghosts':'Apparition or spectral figure; haunted place; figurative haunting that explicitly invokes spectral imagery. Ordinary memory alone is not a ghost motif.',
'rivers':'Flowing inland watercourse, named river, stream or brook; distinguish metaphorical flow. A current of opinion is not flowing-water imagery.',
'maritime':'Sea/coast; vessel/voyage; maritime disaster. Distinguish sea setting from voyage plot and local metaphor; sea or ship words still need context.',
'celestial':'Moon and lunar imagery; stars and stellar imagery. Distinguish moon from stars. A stage celebrity is not a celestial reference unless the image is activated.'}
SCHEMA='''Return one compact JSON object with keys: motif_presence (Present|Absent|Uncertain), subtypes (array), expression (Literal|Figurative|Implicit|Mixed|Not_applicable|Uncertain), extent (Localized|Recurring|Pervasive|Not_applicable|Uncertain), significance (Incidental|Supporting|Central|Not_applicable|Uncertain), literary_themes (array, max 4), symbolic_functions (array of max 2 objects with function, evidence_quote, rationale), motif_theme_relationship (Direct|Contextual|Incidental|None|Uncertain), relationship_rationale (string), evidence (array of max 3 objects with quote and role), ambiguities_or_alternative_readings (array, max 2), confidence (High|Medium|Low). Keep rationales to one short sentence. Use exact quotes from the poem for presence and every proposed function. A function can be unsupported; do not force one. Multiple readings and uncertainty are allowed. Do not infer date, author, or historical change.'''

def prompt(family,text):
 return f'''Read the complete poem. Assess only this motif family: {family}. Scope: {SCOPES[family]}\n\nDistinguish a candidate word from a contextual motif. Do not assume the motif is central or symbolic. Figurative imagery may count when the image is activated. Read the whole text and cite exact passages.\n\n{SCHEMA}\n\nPOEM TEXT:\n{text}'''

def call(model,prompt,seed,ctx,num_predict):
 payload={'model':model,'prompt':prompt,'stream':False,'format':'json','options':{'temperature':0,'seed':seed,'num_ctx':ctx,'num_predict':num_predict}}
 req=urllib.request.Request('http://127.0.0.1:11434/api/generate',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'},method='POST')
 with urllib.request.urlopen(req,timeout=900) as resp: return json.loads(resp.read())

def parse(content):
 try:return json.loads(content)
 except Exception:
  m=re.search(r'\{.*\}',content,re.S)
  if m:
   try:return json.loads(m.group(0))
   except Exception: pass
 return None

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--limit',type=int,default=0);ap.add_argument('--model',default='llama3:latest');ap.add_argument('--ctx',type=int,default=8192);ap.add_argument('--seed',type=int,default=1798);ap.add_argument('--max-words',type=int,default=5600);ap.add_argument('--num-predict',type=int,default=800);ap.add_argument('--out',type=Path,default=Path('motif_expansion/05_contextual_pilot/pilot_raw.jsonl'));a=ap.parse_args()
 blind=pd.read_csv('motif_expansion/05_contextual_pilot/pilot_blind.csv',keep_default_na=False)
 existing={}
 if a.out.exists():
  for line in a.out.read_text().splitlines():
   try:
    x=json.loads(line);existing[x['case_id']]=x
   except Exception:pass
 todo=blind[~blind.case_id.isin(existing)].copy()
 if a.limit:todo=todo.head(a.limit)
 a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('a',encoding='utf-8') as f:
  for idx,row in todo.iterrows():
   text=row.poem_text; words=len(re.findall(r'\b\w+\b',text))
   base={'case_id':row.case_id,'family':row.family,'model':a.model,'seed':a.seed,'context_window':a.ctx,'word_count':words,'status':'ok'}
   if words>a.max_words:
    base.update(status='context_limited',raw_response='',annotation=None,error=f'{words} words exceeds predeclared {a.max_words}-word pilot cap')
   else:
    try:
     started=time.time(); attempts=[]; ann=None
     for attempt in range(3):
      pr=prompt(row.family,text)
      if attempt: pr+='\n\nThe previous output was incomplete. Return a compact, complete JSON object only; no more than two symbolic functions, concise evidence and rationales.'
      res=call(a.model,pr,a.seed,a.ctx,a.num_predict);content=res.get('response','');ann=parse(content)
      attempts.append({'attempt':attempt+1,'raw_response':content,'eval_count':res.get('eval_count'),'done_reason':res.get('done_reason'),'prompt_eval_count':res.get('prompt_eval_count')})
      if ann is not None: break
     base.update(raw_response=content,annotation=ann,attempts=attempts,duration_seconds=round(time.time()-started,2),prompt_eval_count=res.get('prompt_eval_count'),eval_count=res.get('eval_count'),done_reason=res.get('done_reason'))
     if ann is None:base['status']='invalid_json_after_retries'
    except Exception as e:
     base.update(status='error',raw_response='',annotation=None,error=f'{type(e).__name__}: {e}')
   f.write(json.dumps(base,ensure_ascii=False)+'\n');f.flush()
   print(json.dumps({k:base.get(k) for k in ['case_id','family','status','word_count','duration_seconds','prompt_eval_count','eval_count']}),flush=True)
if __name__=='__main__':main()
