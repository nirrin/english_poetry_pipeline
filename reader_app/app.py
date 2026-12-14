#!/usr/bin/env python3
"""Local-only masked self-review workbench. Standard-library Python 3.10+."""
import argparse,csv,io,json,zipfile,sqlite3,hashlib,uuid,secrets,datetime as dt,os,re,sys,random
from pathlib import Path
from collections import Counter
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.parse import urlsplit,parse_qs
ROOT=Path(__file__).resolve().parent
UTC=dt.timezone.utc
FAMILIES={'bells':['bell_object','ringing_sound','bell_setting','Uncertain'],'flowers':['botanical_flower','garden_setting','Uncertain'],'birds':['avian_creature','avian_vocalization','flight','nesting','plumage','Uncertain']}
TOPICS={'bells':'Bells and chimes','flowers':'Flowers and gardens','birds':'Birds and birdsong'}
ACOUSTIC=['actual','imagined_recalled','explicitly_silenced_absent','unspecified','not_applicable','uncertain']
PRESENCE=['Present','Absent','Uncertain']; EXP=['Literal','Figurative','Implicit','Mixed','Uncertain','Not_applicable']; EXT=['Localized','Recurring','Pervasive','Uncertain','Not_applicable']; SIG=['Incidental','Supporting','Central','Uncertain','Not_applicable']; REL=['Direct','Contextual','Incidental','None','Uncertain','Not_applicable']; STATUS=['Supported_proposal','None_supported','Uncertain','Not_assessed']; COVERAGE=['Complete','Partial','Uncertain']; FAMILIAR=['No','Suspected','Recognized','Uncertain']
FORM_VERSION='reader-form-v1.1'
PROTOCOL_ID='R1-self-review-v1.1-title-blind'
COVERAGE_REASONS=['truncated_or_garbled','fragment_missing_context','obscure_or_unreadable_wording','did_not_finish','other']
RECOGNITION_REASONS=['known_poem_or_author','familiar_lines','suspected_author_or_period','uncertain_source','remember_prior_round']
PRESENCE_REASONS=['ambiguous_wording','figurative_vs_literal','implicit_context_weak','incomplete_coverage','title_blind_limitation','other']
ALTERNATIVE_KINDS=['none_plausible','literal_descriptive','incidental_conventional','specific_competing','unable_to_evaluate']
FUNCTION_UNCERTAINTY=['none_identified','ambiguous_wording','literal_vs_figurative','context_or_addressee','title_blind_limitation','historical_context_unclear','other']
def now():return dt.datetime.now(UTC).isoformat()
def h(x):return hashlib.sha256(x if isinstance(x,bytes) else x.encode('utf-8')).hexdigest()
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def assessment_spec_artifacts():
 files=['assessment_spec.json','app.py','static/app.js','static/glossary.json','static/style.css']
 return {name:h((ROOT/name).read_bytes()) for name in files}
def assessment_spec_hash():return h(canonical(assessment_spec_artifacts()))
class ClosingConnection(sqlite3.Connection):
 def __exit__(self,kind,value,tb):
  try:return super().__exit__(kind,value,tb)
  finally:self.close()
def conn(path):
 c=sqlite3.connect(path,timeout=15,factory=ClosingConnection);c.row_factory=sqlite3.Row;c.execute('PRAGMA foreign_keys=ON');c.execute('PRAGMA busy_timeout=15000');return c
SCHEMA='''
CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE TABLE cases(id TEXT PRIMARY KEY, common_id TEXT, family TEXT NOT NULL, body TEXT NOT NULL, source_body TEXT NOT NULL, text_hash TEXT NOT NULL, display_hash TEXT NOT NULL, masks TEXT NOT NULL, segments TEXT NOT NULL, source_r1 TEXT, source_r2 TEXT);
CREATE TABLE reviews(alias TEXT PRIMARY KEY,pair_id TEXT NOT NULL REFERENCES cases(id),round INTEGER NOT NULL CHECK(round IN (1,2)),position INTEGER NOT NULL,draft TEXT NOT NULL DEFAULT '{}',revision INTEGER NOT NULL DEFAULT 0,locked_at TEXT,lock_hash TEXT,active_seconds INTEGER NOT NULL DEFAULT 0,updated_at TEXT,UNIQUE(pair_id,round),UNIQUE(round,position));
CREATE TABLE events(id INTEGER PRIMARY KEY,alias TEXT REFERENCES reviews(alias),at TEXT NOT NULL,kind TEXT NOT NULL,seconds INTEGER DEFAULT 0,step INTEGER,detail TEXT);
CREATE TABLE seals(round INTEGER PRIMARY KEY,locked_at TEXT NOT NULL,hash TEXT NOT NULL);
CREATE TRIGGER immutable_review BEFORE UPDATE ON reviews WHEN OLD.locked_at IS NOT NULL BEGIN SELECT RAISE(ABORT,'Locked assessment is immutable'); END;
CREATE TRIGGER no_delete_review BEFORE DELETE ON reviews BEGIN SELECT RAISE(ABORT,'Cannot delete review'); END;
CREATE TRIGGER immutable_cases BEFORE UPDATE ON cases BEGIN SELECT RAISE(ABORT,'Frozen case'); END;
CREATE TRIGGER no_delete_cases BEFORE DELETE ON cases BEGIN SELECT RAISE(ABORT,'Frozen case'); END;
CREATE TRIGGER immutable_seal BEFORE UPDATE ON seals BEGIN SELECT RAISE(ABORT,'Frozen round'); END;
CREATE TRIGGER no_delete_seal BEFORE DELETE ON seals BEGIN SELECT RAISE(ABORT,'Frozen round'); END;
'''
def meta(c,k):return c.execute('SELECT value FROM meta WHERE key=?',(k,)).fetchone()[0]
def state(c,clock=None):
 clock=clock or dt.datetime.now(UTC);s={r['round']:dict(r) for r in c.execute('SELECT * FROM seals')};n=c.execute('SELECT count(*) FROM cases').fetchone()[0];counts={r['round']:r['n'] for r in c.execute('SELECT round,count(*) n FROM reviews WHERE locked_at IS NOT NULL GROUP BY round')};unlock=None
 if 1 in s:unlock=dt.datetime.fromisoformat(s[1]['locked_at'])+dt.timedelta(seconds=int(meta(c,'delay_seconds')))
 stage='round1' if 1 not in s else 'waiting' if clock<unlock else 'round2' if 2 not in s else 'complete'
 return dict(mode=meta(c,'mode'),stage=stage,round=1 if stage=='round1' else 2 if stage=='round2' else None,total=n,locked1=counts.get(1,0),locked2=counts.get(2,0),round1_sealed=s.get(1,{}).get('locked_at'),unlock_at=unlock.isoformat() if unlock else None,server_now=clock.isoformat(),round2_sealed=s.get(2,{}).get('locked_at'))
def segments(body,raw):
 result=[];cursor=0
 for i,r in enumerate(raw):
  text=r['segment_text'];start=body.find(text,cursor)
  if start<0: raise ValueError('Unmapped ordered segment; resolve frozen source first')
  result.append(dict(id=f'S{i+1:03}',source_id=r['segment_id'],start=start,end=start+len(text)));cursor=start+len(text)
 return result

def load_panel_parquet(path):
 """Load and validate the fixed panel locally; PyArrow is needed only for import."""
 try:
  import pyarrow.parquet as pq
 except ImportError as e:
  raise RuntimeError('Parquet import requires PyArrow. Install it in the import environment; serving the app does not require it.') from e
 required={'canonical_poem_id','round1_case_id','family','topic','operational_period','sampling_stratum','poem_text','poem_text_sha256','analysis_segments_json'}
 schema=pq.read_schema(path)
 missing=required-set(schema.names)
 if missing:raise ValueError('Parquet is missing required columns: '+', '.join(sorted(missing)))
 rows=pq.read_table(path,columns=sorted(required)).to_pylist()
 if len(rows)!=48:raise ValueError('Panel must contain exactly 48 poems')
 if Counter(r['family'] for r in rows)!=Counter({k:16 for k in FAMILIES}):raise ValueError('Panel must contain exactly 16 poems per family')
 if len({r['canonical_poem_id'] for r in rows})!=48:raise ValueError('Canonical poem IDs must be unique')
 if len({r['round1_case_id'] for r in rows})!=48:raise ValueError('Source Round 1 aliases must be unique')
 if len({(r['family'],r['operational_period'],r['sampling_stratum']) for r in rows})!=48:raise ValueError('Expected one poem in each locked family × period × stratum panel cell')
 out=[]
 for row in rows:
  family=row['family']; body=row['poem_text']
  if family not in TOPICS or row['topic']!=TOPICS[family]:raise ValueError('Unexpected topic label for family')
  if not isinstance(body,str) or not body.strip() or not isinstance(row['canonical_poem_id'],str):raise ValueError('Invalid poem identity or text')
  if row['poem_text_sha256']!=h(body):raise ValueError('Poem text SHA-256 mismatch')
  raw=row['analysis_segments_json']
  if isinstance(raw,str):raw=json.loads(raw)
  if not isinstance(raw,list) or not raw:raise ValueError('Missing analysis segments')
  mapped=[]; cursor=0; seen=set()
  for segment in raw:
   if not isinstance(segment,dict):raise ValueError('Invalid analysis segment')
   sid=segment.get('segment_id'); text=segment.get('segment_text')
   if not isinstance(sid,str) or sid in seen or not isinstance(text,str) or not text:raise ValueError('Invalid or duplicate segment')
   seen.add(sid); start=body.find(text,cursor)
   if start<0:raise ValueError('Analysis segment does not map exactly in source order')
   end=start+len(text)
   if 'start_char' in segment and segment['start_char']!=start:raise ValueError('Segment start offset mismatch')
   if 'end_char' in segment and segment['end_char']!=end:raise ValueError('Segment end offset mismatch')
   mapped.append(dict(id=f'S{len(mapped)+1:03}',source_id=sid,start=start,end=end));cursor=end
  out.append(dict(family=family,body=body,segments=mapped,common_id=row['canonical_poem_id'],source_r1=row['round1_case_id']))
 return out,hashlib.sha256(Path(path).read_bytes()).hexdigest()

def load_archive(path):
 with zipfile.ZipFile(path) as z:
  def get(s):
   names=[n for n in z.namelist() if n.endswith('/'+s)];
   if len(names)!=1:raise ValueError('Expected unique member: '+s)
   return z.read(names[0])
  a,b=[list(csv.DictReader(io.StringIO(get(f'05_literary_review/round{i}_form.csv').decode('utf-8-sig')))) for i in (1,2)]
  common=[json.loads(x) for x in get('03_common/inputs/cases.jsonl').decode().splitlines() if x.strip()]
  codebooks=[get('01_protocol/'+n) for n in ('common_codebook_v2.md','codebook_v3_addendum.md')]
  for n,data in zip(('common_codebook_v2.md','codebook_v3_addendum.md'),codebooks):
   if data!=(ROOT/'protocol'/n).read_bytes():raise ValueError('Different frozen codebook; review compatibility')
 def key(r):return (r['family'],r['poem_text'],canonical(json.loads(r['analysis_segments_json'])))
 if len(a)!=48 or len(b)!=48 or Counter(r['family'] for r in a)!=Counter({k:16 for k in FAMILIES}):raise ValueError('Wrong locked panel size/balance')
 if len({r['case_id'] for r in a+b})!=96:raise ValueError('Aliases not unique')
 bb={key(r):r for r in b};
 if len(bb)!=48 or set(map(key,a))!=set(bb):raise ValueError('Round membership/text/segment mismatch')
 bybody={}
 for r in common:bybody.setdefault((r['family'],r['poem_text']),[]).append(r)
 out=[]
 for r in a:
  q=bb[key(r)];body=r['poem_text'];raw=json.loads(r['analysis_segments_json']);matches=bybody.get((r['family'],body),[])
  if len(matches)!=1:raise ValueError('Common-case linkage ambiguous')
  m=matches[0];raw2=[{k:s[k] for k in ('segment_id','segment_text')} for s in m['segments']]
  if raw!=raw2:raise ValueError('Common case segment mismatch')
  if m.get('poem_text_sha256')!=h(body):raise ValueError('Common text digest mismatch')
  seg=[]
  for j,s in enumerate(m['segments']):
   start,end=s['start_char'],s['end_char'];
   if body[start:end]!=s['segment_text']:raise ValueError('Segment offset mismatch')
   seg.append(dict(id=f'S{j+1:03}',source_id=s['segment_id'],start=start,end=end))
  out.append(dict(family=r['family'],body=body,segments=seg,common_id=m['case_id'],source_r1=r['case_id'],source_r2=q['case_id']))
 return out

def create_db(path,cases,mode,source,delay):
 if Path(path).exists():raise ValueError('Database already exists; never overwrite')
 Path(path).parent.mkdir(parents=True,exist_ok=True);os.chmod(Path(path).parent,0o700)
 c=conn(path);c.executescript(SCHEMA);c.execute('PRAGMA journal_mode=WAL');c.execute('PRAGMA synchronous=FULL')
 with c:
  for k,v in {'mode':mode,'source_hash':source,'protocol_hash':h(b''.join((ROOT/'protocol'/n).read_bytes() for n in ('common_codebook_v2.md','codebook_v3_addendum.md'))),'created_at':now(),'delay_seconds':str(delay),'protocol_id':PROTOCOL_ID,'form_version':FORM_VERSION,'assessment_spec_hash':assessment_spec_hash(),'assessment_spec_artifacts':canonical(assessment_spec_artifacts()),'schema_version':'reader-db-v1.1'}.items():c.execute('INSERT INTO meta VALUES (?,?)',(k,v))
  ids=[]
  for r in cases:
   id=uuid.uuid4().hex;ids.append(id);c.execute('INSERT INTO cases VALUES (?,?,?,?,?,?,?,?,?,?,?)',(id,r.get('common_id'),r['family'],r.get('display_body',r['body']),r['body'],h(r['body']),h(r.get('display_body',r['body'])),canonical(r.get('masks',[])),canonical(r['segments']),r.get('source_r1'),r.get('source_r2')))
  order1=ids[:];random.SystemRandom().shuffle(order1);order2=ids[:];random.SystemRandom().shuffle(order2)
  if len(ids)>1 and order1==order2:order2.reverse()
  for rnd,order in [(1,order1),(2,order2)]:
   for pos,id in enumerate(order,1):c.execute('INSERT INTO reviews(alias,pair_id,round,position) VALUES (?,?,?,?)',(secrets.token_hex(8),id,rnd,pos))
 c.close();os.chmod(path,0o600)

def apply_masks(cases,path):
 """Use independently verified metadata spans; preserve all source offsets."""
 byid={r['common_id']:r for r in cases}; bycase={}
 with open(path,encoding='utf-8-sig',newline='') as f:
  rows=csv.DictReader(f);required={'common_case_id','start','end','kind','expected_sha256'}
  if not required.issubset(rows.fieldnames or []):raise ValueError('Invalid mask CSV columns')
  for m in rows:
   r=byid.get(m['common_case_id']);a,b=int(m['start']),int(m['end']);kind=m['kind']
   if r is None or kind not in ('title','author','date','editorial_heading') or not 0<=a<b<=len(r['body']) or h(r['body'][a:b])!=m['expected_sha256']:raise ValueError('Unverified metadata mask span')
   bycase.setdefault(m['common_case_id'],[]).append(dict(start=a,end=b,kind=kind,expected_sha256=m['expected_sha256']))
 for id,masks in bycase.items():
  r=byid[id];masks.sort(key=lambda x:x['start']);chars=list(r['body']);last=-1
  for m in masks:
   a,b=m['start'],m['end']
   if a<last:raise ValueError('Overlapping mask spans')
   chars[a:b]=['\n' if ch=='\n' else ' ' for ch in chars[a:b]];last=b
  r['display_body']=''.join(chars);r['masks']=masks
 return len(bycase),sum(map(len,bycase.values()))

def demo_cases():
 texts=[('flowers','The garden lay behind the wall.\nA single flower leaned toward rain.\nI folded up the letter there,\nAnd left the gate unlatched again.'),('bells','Across the square the evening bell\nWas sounding through the falling snow.\nThe baker closed his wooden door;\nI watched the last pale window glow.'),('birds','A sparrow waited on the sill.\nNo song disturbed the empty room.\nThe light went slowly down the wall,\nAnd shadows crossed the woven loom.')]
 return [dict(family=f,body=t,segments=[dict(id='S001',source_id='practice',start=0,end=len(t))]) for f,t in texts]

def review(c,alias,write=False,clock=None):
 st=state(c,clock);r=c.execute('SELECT r.*,c.family,c.body,c.segments,c.text_hash,c.display_hash,c.masks FROM reviews r JOIN cases c ON c.id=r.pair_id WHERE alias=?',(alias,)).fetchone()
 if not r or r['round']!=st['round']:raise PermissionError('Case unavailable in the active round')
 if r['locked_at']:raise PermissionError('Case locked; previous answers unavailable')
 return r

def bounded_string(x,maxlen=1200):return isinstance(x,str) and len(x)<=maxlen

def validate(d,r,full=False):
 """Validate v1.1 drafts and lock completeness without inferring blank answers."""
 if not isinstance(d,dict):raise ValueError('Invalid form')
 allowed={'step','coverage','coverage_note','coverage_reasons','interpretation_difficulty','familiarity','recognition_reasons','recognition_note','presence','origin','expression','subtypes','acoustic','extent','significance','presence_note','presence_uncertainty_reasons','presence_evidence','acoustic_evidence','confidence','themes','theme_state','function_status','functions','uncertainty','notes','evidence'}
 if set(d)-allowed:raise ValueError('Unknown form field')
 if len(canonical(d).encode())>250000:raise ValueError('Form too large')
 errors=[];body=r['body'];segs=json.loads(r['segments']);masks=json.loads(r['masks']) if 'masks' in r.keys() else [];evidence=d.get('evidence',[]);ids=set();spans=set()
 if not isinstance(evidence,list) or len(evidence)>150:raise ValueError('Invalid evidence list')
 for e in evidence:
  if not isinstance(e,dict) or set(e)!={'id','start','end','quote'}:raise ValueError('Invalid evidence shape')
  id,a,b,q=e['id'],e['start'],e['end'],e['quote']
  if not isinstance(id,str) or not re.fullmatch(r'[a-f0-9-]{8,64}',id) or id in ids or type(a)!=int or type(b)!=int or not 0<=a<b<=len(body) or body[a:b]!=q or not q.strip():raise ValueError('Evidence does not match frozen text')
  if not any(a<s['end'] and b>s['start'] for s in segs):raise ValueError('Evidence outside mapped segments')
  if any(a<m['end'] and b>m['start'] for m in masks):raise ValueError('Evidence crosses masked metadata; choose body only')
  span=(a,b)
  if span in spans:raise ValueError('Duplicate evidence span; reuse the existing evidence ID')
  spans.add(span);ids.add(id)
 def refs(x,required=False,label='Evidence'):
  if not isinstance(x,list) or any(not isinstance(v,str) or v not in ids for v in x) or len(x)!=len(set(x)):raise ValueError('Unknown or duplicate evidence reference')
  if full and required and not x:errors.append(label+': select supporting text')
 def choice(k,opts,required=True):
  v=d.get(k,'')
  if v!='' and v not in opts:raise ValueError('Invalid '+k)
  if full and required and v=='':errors.append('Choose '+k.replace('_',' '))
  return v
 def text(k,required=False):
  v=d.get(k,'')
  if not bounded_string(v,2000):raise ValueError('Invalid '+k)
  if full and required and not v.strip():errors.append('Enter '+k.replace('_',' '))
  return v
 def reasons(k,opts,required=False):
  v=d.get(k,[])
  if not isinstance(v,list) or any(not isinstance(x,str) or x not in opts for x in v) or len(v)!=len(set(v)):raise ValueError('Invalid '+k)
  if full and required and not v:errors.append(k.replace('_',' ')+': choose at least one reason')
  return v
 if type(d.get('step',0))!=int or not 0<=d.get('step',0)<=4:raise ValueError('Invalid step')
 cov=choice('coverage',COVERAGE);fam=choice('familiarity',FAMILIAR);p=choice('presence',PRESENCE);present=p=='Present';absent=p=='Absent'
 cr=reasons('coverage_reasons',COVERAGE_REASONS,cov in ('Partial','Uncertain'))
 rr=reasons('recognition_reasons',RECOGNITION_REASONS)
 pr=reasons('presence_uncertainty_reasons',PRESENCE_REASONS,p=='Uncertain')
 if type(d.get('interpretation_difficulty',False)) is not bool:raise ValueError('Invalid interpretation_difficulty')
 for k in ['coverage_note','recognition_note','presence_note','uncertainty','notes']:text(k)
 if full and cov in ('Partial','Uncertain') and 'other' in cr and not d.get('coverage_note','').strip():errors.append('coverage_note: enter a short explanation for Other')
 if full and p=='Uncertain' and 'other' in pr and not d.get('presence_note','').strip():errors.append('presence_note: enter a short explanation for Other')
 if r['round']==1 and 'remember_prior_round' in rr:raise ValueError('Round 1 cannot record prior-round recognition')
 if fam=='No' and rr:raise ValueError('Recognition reasons require a non-No familiarity choice')
 if cov=='Complete' and cr:raise ValueError('Coverage reasons require Partial or Uncertain coverage')
 if p!='Uncertain' and pr:raise ValueError('Presence uncertainty reasons require Uncertain presence')
 if full and absent and cov!='Complete':errors.append('Absent requires complete whole-poem reading')
 origin=choice('origin',['Explicit_body','Implicit_body','Uncertain','Not_applicable'],present)
 expr=choice('expression',EXP,present);ext=choice('extent',EXT,present);sig=choice('significance',SIG,present)
 if full and present and any(v=='Not_applicable' for v in [origin,expr,ext,sig]):errors.append('Present motif requires applicable classifications')
 if full and present and cov in ('Partial','Uncertain') and ext!='Uncertain':errors.append('Incomplete reading requires uncertain global extent')
 for k,opts,req in [('subtypes',FAMILIES[r['family']],present),('acoustic',ACOUSTIC,present and r['family']!='flowers')]:
  v=d.get(k,[])
  if not isinstance(v,list) or any(not isinstance(x,str) or x not in opts for x in v) or len(v)!=len(set(v)):raise ValueError('Invalid '+k)
  if full and req and not v:errors.append('Choose '+k)
 refs(d.get('presence_evidence',[]),full and present,'Presence')
 choice('confidence',['Low','Moderate','High','Uncertain'],False)
 ae=d.get('acoustic_evidence',{})
 if not isinstance(ae,dict) or any(k not in ACOUSTIC for k in ae):raise ValueError('Invalid acoustic evidence mapping')
 for evs in ae.values():refs(evs)
 if full and present and r['family']!='flowers' and len(d.get('acoustic',[]))>1:
  for status in d.get('acoustic',[]):refs(ae.get(status,[]),True,'Acoustic status '+status)
 theme_state=choice('theme_state',['Supported','None_supported','Uncertain']);themes=d.get('themes',[]);funcs=d.get('functions',[])
 if not isinstance(themes,list) or not isinstance(funcs,list) or len(themes)>40 or len(funcs)>40:raise ValueError('Invalid claims')
 for kind,items in [('theme',themes),('function',funcs)]:
  for i,item in enumerate(items,1):
   if not isinstance(item,dict):raise ValueError('Invalid claim')
   label=f'{kind.title()} {i}';fields=['label','rationale','alternative','uncertainty','mechanism','alternative_kind','uncertainty_reasons'] if kind=='function' else ['label','link_note']
   optional=['evidence','disposition'] if kind=='function' else ['evidence','link','link_evidence']
   if set(item)-set(fields+optional):raise ValueError('Unknown claim field')
   for k in fields:
    if k=='uncertainty_reasons':continue
    if not bounded_string(item.get(k,''),2000):raise ValueError('Invalid claim text')
   if full and not item.get('label','').strip():errors.append(label+': write a short description')
   refs(item.get('evidence',[]),full,label)
   if kind=='theme':
    link=item.get('link','')
    if link and link not in REL:raise ValueError('Invalid relation')
    if full and present and not link:errors.append(label+': select motif relation')
    if full and present and link in ['Direct','Contextual'] and not item.get('link_note','').strip():errors.append(label+': explain relation briefly')
    if full and present and link=='Uncertain' and not item.get('link_note','').strip():errors.append(label+': explain relationship uncertainty')
    refs(item.get('link_evidence',[]),full and present and link in ['Direct','Contextual','Incidental'],label+' relation')
   else:
    disp=item.get('disposition','')
    if disp not in ('','Supported','Uncertain','Rejected'):raise ValueError('Invalid function disposition')
    if full and not disp:errors.append(label+': choose disposition')
    ak=item.get('alternative_kind','')
    if ak and ak not in ALTERNATIVE_KINDS:raise ValueError('Invalid alternative_kind')
    ur=reasons_for_claim(item.get('uncertainty_reasons',[]))
    if disp=='Supported':
     for k in ['rationale']:
      if full and not item.get(k,'').strip():errors.append(label+': enter '+k)
     if full and not ak:errors.append(label+': choose an alternative assessment')
     if full and not ur:errors.append(label+': choose at least one uncertainty assessment')
    if full and disp=='Supported' and ak=='specific_competing' and not item.get('alternative','').strip():errors.append(label+': describe the competing interpretation')
    if full and 'other' in ur and not item.get('uncertainty','').strip():errors.append(label+': explain what remains unresolved')
 if full and theme_state=='Supported' and not themes:errors.append('Add at least one supported theme')
 if full and theme_state=='None_supported' and themes:errors.append('Remove theme claims or change theme status')
 if full and cov!='Complete' and theme_state=='None_supported':errors.append('Incomplete coverage cannot establish no supported theme')
 fs=choice('function_status',STATUS)
 if full and not present and fs not in ['Not_assessed','Uncertain']:errors.append('Only supported presence permits a supported function or completed no-function judgment')
 if full and not present and funcs:errors.append('Function claims require supported presence; clear or resolve them')
 if full and present and fs=='Not_assessed':errors.append('Assess function status or mark uncertain')
 if full and fs=='None_supported' and cov!='Complete':errors.append('None supported requires complete assessment')
 supported=any(f.get('disposition')=='Supported' for f in funcs)
 if full and ((fs=='Supported_proposal')!=supported):errors.append('Function status must agree with supported claims')
 if full and fs=='None_supported' and any(f.get('disposition')=='Uncertain' for f in funcs):errors.append('Unresolved function claims require Uncertain status')
 return errors

def reasons_for_claim(value):
 if not isinstance(value,list) or any(not isinstance(x,str) or x not in FUNCTION_UNCERTAINTY for x in value) or len(value)!=len(set(value)):raise ValueError('Invalid uncertainty_reasons')
 if 'none_identified' in value and len(value)>1:raise ValueError('none_identified cannot be combined with another uncertainty reason')
 return value

def finalize(c,r,d,revision,seconds=0):
 errors=validate(d,r,True)
 if errors:return errors
 if r['revision']!=revision:raise RuntimeError('Stale draft; reload before locking')
 # Preserve raw choices but normalize applicability at export. Remove contradictory hidden inputs only on explicit UI state changes.
 timestamp=now();total=r['active_seconds']+seconds;lock=h(canonical(dict(alias=r['alias'],round=r['round'],text_hash=r['text_hash'],display_hash=r['display_hash'] if 'display_hash' in r.keys() else r['text_hash'],protocol_hash=meta(c,'protocol_hash'),protocol_id=meta(c,'protocol_id'),form_version=meta(c,'form_version'),assessment_spec_hash=meta(c,'assessment_spec_hash'),schema_version=meta(c,'schema_version'),form=d,locked_at=timestamp,active_seconds=total)))
 c.execute('UPDATE reviews SET draft=?,revision=revision+1,locked_at=?,lock_hash=?,active_seconds=?,updated_at=? WHERE alias=?',(canonical(d),timestamp,lock,total,timestamp,r['alias']))
 c.execute('INSERT INTO events(alias,at,kind,seconds,step) VALUES (?,?,?,?,?)',(r['alias'],timestamp,'lock',seconds,d.get('step',4)))
 if c.execute('SELECT count(*) FROM reviews WHERE round=? AND locked_at IS NULL',(r['round'],)).fetchone()[0]==0:
  locks=[x[0] for x in c.execute('SELECT lock_hash FROM reviews WHERE round=? ORDER BY position',(r['round'],))];c.execute('INSERT INTO seals VALUES (?,?,?)',(r['round'],timestamp,h(canonical(locks))))
 return []

def export(c,include_linkage=False):
 if state(c)['stage']!='complete':raise PermissionError('Exports are sealed until both rounds are locked')
 data=[];evidence=[];claims=[];links=[]
 for r in c.execute('SELECT r.*,c.family,c.body,c.source_body,c.text_hash,c.display_hash,c.masks,c.segments,c.common_id,c.source_r1,c.source_r2 FROM reviews r JOIN cases c ON c.id=r.pair_id ORDER BY pair_id,round'):
  d=json.loads(r['draft']);p=d.get('presence');row=dict(pair_id=r['pair_id'],assessor_id='primary_self',round=r['round'],alias=r['alias'],family=r['family'],text_sha256=r['text_hash'],display_text_sha256=r['display_hash'],protocol_id=meta(c,'protocol_id'),protocol_hash=meta(c,'protocol_hash'),form_version=meta(c,'form_version') if 'form_version' in [x['key'] for x in c.execute('SELECT key FROM meta')] else 'legacy',assessment_spec_hash=meta(c,'assessment_spec_hash') if 'assessment_spec_hash' in [x['key'] for x in c.execute('SELECT key FROM meta')] else '',locked_at=r['locked_at'],lock_hash=r['lock_hash'],active_seconds=r['active_seconds'],active_minutes=round(r['active_seconds']/60,3),**{k:v for k,v in d.items() if k not in ['themes','functions','evidence','step']})
  if p!='Present':
   for k in ['expression','extent','significance','origin']:row[k]='Not_applicable' if p=='Absent' else 'Uncertain'
   row['subtypes']=[];row['acoustic']=[]
  if r['family']=='flowers':row['acoustic']=['not_applicable']
  if p!='Present' or r['family']=='flowers':row['acoustic_evidence']={}
  else:row['acoustic_evidence']={k:v for k,v in d.get('acoustic_evidence',{}).items() if k in row.get('acoustic',[])}
  row['presence_note_raw']=row.get('presence_note','');row['presence_note_text_source']='reader_and_codes' if row.get('presence_note','').strip() and d.get('presence_uncertainty_reasons') else 'reader' if row.get('presence_note','').strip() else ('derived_from_codes' if d.get('presence_uncertainty_reasons') else 'not_recorded')
  if not row.get('presence_note','').strip() and d.get('presence_uncertainty_reasons'):row['presence_note']='; '.join(' '.join(x.split('_')) for x in d['presence_uncertainty_reasons'])
  row['coverage_note_raw']=row.get('coverage_note','');row['coverage_note_text_source']='reader_and_codes' if row.get('coverage_note','').strip() and d.get('coverage_reasons') else 'reader' if row.get('coverage_note','').strip() else ('derived_from_codes' if d.get('coverage_reasons') else 'not_recorded')
  if not row.get('coverage_note','').strip() and d.get('coverage_reasons'):row['coverage_note']='; '.join(' '.join(x.split('_')) for x in d['coverage_reasons'])
  data.append(row)
  for e in d.get('evidence',[]):
   ss=[s for s in json.loads(r['segments']) if e['start']<s['end'] and e['end']>s['start']];evidence.append(dict(pair_id=r['pair_id'],round=r['round'],anchor_type='body',text_sha256=r['text_hash'],display_text_sha256=r['display_hash'],**e,line_start=r['body'].count('\n',0,e['start'])+1,line_end=r['body'].count('\n',0,e['end']-1)+1,segments=[s['source_id'] for s in ss],exact_verified=True,contextual_support='researcher_claim_not_automatic'))
  for kind in ('themes','functions'):
   for i,cl in enumerate(d.get(kind,[]),1):
    cl=cl.copy()
    if kind=='functions':
     cl['alternative_raw']=cl.get('alternative','');ak=cl.get('alternative_kind','');code_text=dict(none_plausible='No defensible alternative identified',literal_descriptive='Possibly descriptive rather than symbolic',incidental_conventional='Possibly incidental or conventional',unable_to_evaluate='Unable to evaluate alternatives').get(ak,'')
     cl['alternative_text_source']='reader' if ak=='specific_competing' and cl['alternative_raw'].strip() else ('reader_and_codes' if code_text and cl['alternative_raw'].strip() else 'derived_from_codes' if code_text else 'not_recorded')
     if ak!='specific_competing' and code_text:cl['alternative']=code_text+(' — reader qualification: '+cl['alternative_raw'] if cl['alternative_raw'].strip() else '')
     cl['uncertainty_raw']=cl.get('uncertainty','');cl['uncertainty_text_source']='reader_and_codes' if cl.get('uncertainty','').strip() and cl.get('uncertainty_reasons') else 'reader' if cl.get('uncertainty','').strip() else ('derived_from_codes' if cl.get('uncertainty_reasons') else 'not_recorded')
     if not cl.get('uncertainty','').strip() and cl.get('uncertainty_reasons'):
      cl['uncertainty']='; '.join(' '.join(x.split('_')) for x in cl['uncertainty_reasons'])
    if kind=='themes' and p!='Present':cl.update(link='Not_applicable' if p=='Absent' else 'Uncertain',link_note='',link_evidence=[])
    if kind=='themes' and cl.get('link')=='None':cl.update(link_note='',link_evidence=[])
    claims.append(dict(pair_id=r['pair_id'],round=r['round'],claim_id=f'{r["alias"]}:{kind}:{i}',kind=kind,**cl))
  if r['round']==1:links.append(dict(pair_id=r['pair_id'],common_case_id=r['common_id'],source_round1_id=r['source_r1'],source_round2_id=r['source_r2'],text_sha256=r['text_hash'],display_text_sha256=r['display_hash'],metadata_masks=json.loads(r['masks']),family=r['family']))
 pairs={}
 for r in data:pairs.setdefault(r['pair_id'],{})[r['round']]=r
 comparisons=[]
 for id,p in pairs.items():
  a,b=p[1],p[2];cmp=dict(pair_id=id,family=a['family']);
  for k in ['presence','expression','extent','significance','function_status','theme_state']:
   x,y=a.get(k),b.get(k);cmp.update({k+'_r1':x,k+'_r2':y,k+'_exact_agreement':(x==y if x and y and x!='Not_applicable' and y!='Not_applicable' else None)})
  comparisons.append(cmp)
 manifest=dict(meta={x['key']:x['value'] for x in c.execute('SELECT * FROM meta')},assessment_spec_artifacts=assessment_spec_artifacts(),protocol_id=meta(c,'protocol_id'),protocol_hash=meta(c,'protocol_hash'),form_version=meta(c,'form_version') if 'form_version' in [x['key'] for x in c.execute('SELECT key FROM meta')] else 'legacy',assessment_spec_hash=meta(c,'assessment_spec_hash') if 'assessment_spec_hash' in [x['key'] for x in c.execute('SELECT key FROM meta')] else '',export_semantics='Raw authored strings remain in raw_locked_reviews.json. Structured reason arrays are lossless; CSV arrays are JSON strings.',seals=[dict(x) for x in c.execute('SELECT * FROM seals')],limitations='Single-reader repeated assessment. Exact categorical agreement only; semantic claim equivalence requires separate post-lock adjudication. No inter-rater validation. Separate title metadata hidden; verified metadata masks, when supplied, preserve original character offsets and record display hash. Timing is focus/idle estimate.')
 raw=[dict(x) for x in c.execute('SELECT alias,pair_id,round,position,draft,revision,locked_at,lock_hash,active_seconds FROM reviews')];events=[dict(x) for x in c.execute('SELECT * FROM events')]
 def csvbytes(rows,expected=()):
  cols=list(dict.fromkeys([*expected,*(k for r in rows for k in r)]));f=io.StringIO();w=csv.DictWriter(f,cols);w.writeheader();
  for row in rows:w.writerow({k:canonical(v) if isinstance(v,(dict,list)) else ("'"+v if isinstance(v,str) and v.startswith(('=','+','-','@','\t','\r')) else v) for k,v in row.items()})
  return f.getvalue().encode('utf-8-sig')
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
  files=[('judgments',data),('evidence',evidence),('claims',claims),('paired_comparison',comparisons),('time_events',events)]
  if include_linkage:files=[('restricted_linkage',links)]
  columns={'judgments':['pair_id','assessor_id','round','alias','family','text_sha256','display_text_sha256','protocol_id','protocol_hash','form_version','assessment_spec_hash','locked_at','lock_hash','coverage','coverage_reasons','coverage_note_raw','coverage_note','coverage_note_text_source','interpretation_difficulty','familiarity','recognition_reasons','presence','presence_uncertainty_reasons','presence_note_raw','presence_note','presence_note_text_source','origin','expression','subtypes','acoustic','acoustic_evidence','extent','significance','presence_evidence','confidence','theme_state','function_status','uncertainty','notes','active_seconds','active_minutes'],'evidence':['pair_id','round','anchor_type','text_sha256','display_text_sha256','id','start','end','quote','line_start','line_end','segments','exact_verified','contextual_support'],'claims':['pair_id','round','claim_id','kind','label','link','link_note','link_evidence','evidence','disposition','rationale','alternative_kind','alternative_raw','alternative','alternative_text_source','uncertainty_reasons','uncertainty_raw','uncertainty','uncertainty_text_source','mechanism'],'paired_comparison':['pair_id','family','presence_r1','presence_r2','presence_exact_agreement','expression_r1','expression_r2','expression_exact_agreement','extent_r1','extent_r2','extent_exact_agreement','significance_r1','significance_r2','significance_exact_agreement','function_status_r1','function_status_r2','function_status_exact_agreement','theme_state_r1','theme_state_r2','theme_state_exact_agreement'],'time_events':['id','alias','at','kind','seconds','step','detail'],'restricted_linkage':['pair_id','common_case_id','source_round1_id','source_round2_id','text_sha256','display_text_sha256','metadata_masks','family']}
  for name,rows in files:z.writestr(name+'.csv',csvbytes(rows,columns.get(name,())));z.writestr(name+'.json',json.dumps(rows,ensure_ascii=False,indent=2))
  z.writestr('manifest.json',json.dumps(manifest,indent=2))
  if not include_linkage:z.writestr('raw_locked_reviews.json',json.dumps(raw,ensure_ascii=False,indent=2))
 return buf.getvalue()

class Server(ThreadingHTTPServer):
 daemon_threads=True
class Handler(BaseHTTPRequestHandler):
 def log_message(self,fmt,*args):pass # do not log case identifiers
 def reply(self,data,status=200,ctype='application/json; charset=utf-8',headers=None):
  if not isinstance(data,bytes):data=canonical(data).encode()
  self.send_response(status);self.send_header('Content-Type',ctype);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; object-src 'none'; frame-ancestors 'none'; base-uri 'none'")
  for k,v in (headers or {}).items():self.send_header(k,v)
  self.end_headers();self.wfile.write(data)
 def host_ok(self):
  port=self.server.server_port;return self.headers.get('Host','') in (f'127.0.0.1:{port}',f'localhost:{port}')
 def run_request(self,post=False):
  if not self.host_ok():return self.reply({'error':'Local host only'},403)
  path=urlsplit(self.path).path
  if post:
   if self.headers.get('X-WMG-Local')!='1' or self.headers.get('Origin') not in (None,f'http://127.0.0.1:{self.server.server_port}',f'http://localhost:{self.server.server_port}'):return self.reply({'error':'Cross-origin request rejected'},403)
   n=int(self.headers.get('Content-Length','0'))
   if n>300000:return self.reply({'error':'Request too large'},413)
   payload=json.loads(self.rfile.read(n))
  with conn(self.server.db) as c:
   if meta(c,'mode')=='research' and (meta(c,'form_version')!=FORM_VERSION or meta(c,'assessment_spec_hash')!=assessment_spec_hash() or meta(c,'assessment_spec_artifacts')!=canonical(assessment_spec_artifacts())):return self.reply({'error':'Running assessment specification does not match the frozen research database'},409)
   if not post:
    if path=='/api/state':
     s=state(c);s['cases']=[]
     if s['round']:
      # No family, text, internal IDs, previous answers or per-round counterpart in list.
      s['cases']=[dict(alias=r['alias'],position=r['position'],status='locked' if r['locked_at'] else 'draft' if r['revision'] else 'new') for r in c.execute('SELECT alias,position,revision,locked_at FROM reviews WHERE round=? ORDER BY position',(s['round'],))]
     return self.reply(s)
    if path.startswith('/api/case/'):
     r=review(c,path.rsplit('/',1)[-1]);return self.reply(dict(alias=r['alias'],position=r['position'],round=r['round'],display_hash=r['display_hash'],family=r['family'],topic=TOPICS[r['family']],body=r['body'],segments=[{k:s[k] for k in ['id','start','end']} for s in json.loads(r['segments'])],draft=json.loads(r['draft']),revision=r['revision'],active_seconds=r['active_seconds']))
    if path=='/api/export':return self.reply(export(c),ctype='application/zip',headers={'Content-Disposition':'attachment; filename="wmg_analysis_export.zip"'})
    if path=='/api/export-linkage':return self.reply(export(c,include_linkage=True),ctype='application/zip',headers={'Content-Disposition':'attachment; filename="wmg_restricted_linkage.zip"'})
    if path in ('/','/app.js','/style.css','/glossary.json'):
     file={'/':'index.html','/app.js':'app.js','/style.css':'style.css','/glossary.json':'glossary.json'}[path];return self.reply((ROOT/'static'/file).read_bytes(),ctype={'/':'text/html; charset=utf-8','/app.js':'text/javascript; charset=utf-8','/style.css':'text/css; charset=utf-8','/glossary.json':'application/json; charset=utf-8'}[path])
    return self.reply({'error':'Not found'},404)
   if path not in ('/api/save','/api/lock'):return self.reply({'error':'Not found'},404)
   c.execute('BEGIN IMMEDIATE');r=review(c,payload.get('alias',''),True);revision=payload.get('revision');d=payload.get('draft');seconds=payload.get('active_seconds',0)
   if type(revision)!=int or revision!=r['revision']:return self.reply({'error':'Draft changed in another tab; reload before continuing'},409)
   if type(seconds)!=int or not 0<=seconds<=90:raise ValueError('Invalid active time increment')
   if path=='/api/save':
    if meta(c,'mode')=='research' and (meta(c,'form_version')!=FORM_VERSION or meta(c,'assessment_spec_hash')!=assessment_spec_hash() or meta(c,'assessment_spec_artifacts')!=canonical(assessment_spec_artifacts())):raise PermissionError('Running assessment specification does not match the frozen research database')
    validate(d,r);c.execute('UPDATE reviews SET draft=?,revision=revision+1,active_seconds=active_seconds+?,updated_at=? WHERE alias=?',(canonical(d),seconds,now(),r['alias']));c.execute('INSERT INTO events(alias,at,kind,seconds,step) VALUES (?,?,?,?,?)',(r['alias'],now(),'save',seconds,d.get('step',0)));c.commit();return self.reply(dict(revision=revision+1,active_seconds=r['active_seconds']+seconds))
   if meta(c,'mode')=='research' and (meta(c,'form_version')!=FORM_VERSION or meta(c,'assessment_spec_hash')!=assessment_spec_hash() or meta(c,'assessment_spec_artifacts')!=canonical(assessment_spec_artifacts())):raise PermissionError('Running assessment specification does not match the frozen research database')
   errs=finalize(c,r,d,revision,seconds)
   if errs:return self.reply({'error':'Review the missing fields','errors':errs},422)
   c.commit();return self.reply({'locked':True,'state':state(c)})
 def do_GET(self):self.safe(False)
 def do_POST(self):self.safe(True)
 def safe(self,post):
  try:self.run_request(post)
  except PermissionError as e:self.reply({'error':str(e)},403)
  except (ValueError,KeyError,TypeError,json.JSONDecodeError) as e:self.reply({'error':str(e)},400)
  except sqlite3.Error as e:self.reply({'error':'Database operation failed; draft not acknowledged'},409)
  except Exception:self.reply({'error':'Unexpected error; do not close unsaved assessment'},500)

def main():
 p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True)
 a=sub.add_parser('demo');a.add_argument('--db',default='data/practice.sqlite')
 a=sub.add_parser('import-panel');a.add_argument('archive');a.add_argument('--db',default='data/research.sqlite');a.add_argument('--mask-spans',help='Optional verified metadata spans CSV (see README)');a.add_argument('--confirm-private-key',action='store_true',help='Attest R0 private membership/crosswalk independently verified; required for research use')
 q=sub.add_parser('import-parquet');q.add_argument('panel');q.add_argument('--db',default='data/research.sqlite');q.add_argument('--mask-spans',help='Optional verified metadata spans CSV (see README)');q.add_argument('--confirm-private-key',action='store_true',help='Attest R0 private crosswalk and membership independently verified; required for research use')
 a=sub.add_parser('serve');a.add_argument('--db',default='data/practice.sqlite');a.add_argument('--port',type=int,default=8765)
 a=sub.add_parser('backup');a.add_argument('--db',required=True);a.add_argument('destination')
 a=sub.add_parser('verify-archive');a.add_argument('archive')
 args=p.parse_args()
 if args.cmd=='demo':create_db(args.db,demo_cases(),'practice','synthetic-practice',10);print('Practice DB created. Ten-second practice delay; no research data.')
 elif args.cmd=='import-parquet':
  if not args.confirm_private_key:raise SystemExit('Complete private crosswalk verification in R0, then supply --confirm-private-key. No research DB created.')
  cases,source=load_panel_parquet(args.panel)
  if args.mask_spans:
   affected,count=apply_masks(cases,args.mask_spans);print(f'Applied {count} verified metadata masks in {affected} cases; source offsets preserved.')
  create_db(args.db,cases,'research',source,14*86400)
  print('Research panel imported: 48 cases, 16 per topic. The database includes restricted linkage; keep it outside Git.')
 elif args.cmd in ['import-panel','verify-archive']:
  cases=load_archive(args.archive);print('Verified 48 matched cases, 16/family, common input text/segments/hashes. No private key verification performed by this command.')
  if args.cmd=='import-panel':
   if not args.confirm_private_key:raise SystemExit('Complete private crosswalk verification in R0, then supply --confirm-private-key. No research DB created.')
   if args.mask_spans:
    affected,count=apply_masks(cases,args.mask_spans);print(f'Applied {count} verified metadata masks in {affected} cases; source offsets preserved.')
   create_db(args.db,cases,'research',h(Path(args.archive).read_bytes()),14*86400);print('Research DB created. 14-day lock; no result or metadata imported.')
 elif args.cmd=='backup':
  if Path(args.destination).exists():raise SystemExit('Destination exists')
  Path(args.destination).parent.mkdir(parents=True,exist_ok=True)
  with conn(args.db) as source,sqlite3.connect(args.destination) as target:source.backup(target)
  os.chmod(args.destination,0o600);print('Private consistent SQLite backup saved. Do not inspect while blind.')
 else:
  if not Path(args.db).exists():raise SystemExit('Initialize database first')
  with conn(args.db) as c:
   if meta(c,'form_version')!=FORM_VERSION or meta(c,'assessment_spec_hash')!=assessment_spec_hash() or meta(c,'assessment_spec_artifacts')!=canonical(assessment_spec_artifacts()):raise SystemExit('Database instrument version does not match this release; do not serve or relabel active assessments.')
  server=Server(('127.0.0.1',args.port),Handler);server.db=args.db;print(f'Open http://127.0.0.1:{args.port} — local only. Ctrl+C to stop.');server.serve_forever()
if __name__=='__main__':main()
