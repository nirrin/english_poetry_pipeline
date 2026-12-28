"""Local synthetic regression tests; no reader/model outputs."""
import unittest,tempfile,os,sqlite3,datetime as dt,io,zipfile,json,subprocess,threading,urllib.request,urllib.error
from pathlib import Path
import app
class ReviewTest(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name)/'test.sqlite';app.create_db(self.path,app.demo_cases(),'practice','test',14*86400)
 def tearDown(self):self.tmp.cleanup()
 def records(self,c,r):return list(c.execute('SELECT r.*,c.family,c.body,c.segments,c.text_hash FROM reviews r JOIN cases c ON c.id=r.pair_id WHERE round=?',(r,)))
 def valid(self,r):
  ev={'id':'123456789abcdef0','start':0,'end':len(r['body'].split('\n')[0]),'quote':r['body'].split('\n')[0]};return dict(step=4,coverage='Complete',coverage_reasons=[],interpretation_difficulty=False,familiarity='No',recognition_reasons=[],presence_uncertainty_reasons=[],presence='Present',origin='Explicit_body',expression='Literal',extent='Localized',significance='Supporting',subtypes=[app.FAMILIES[r['family']][0]],acoustic=['unspecified'],presence_evidence=[ev['id']],theme_state='Supported',themes=[dict(label='Practice theme',link='Direct',link_note='Practice link',evidence=[ev['id']],link_evidence=[ev['id']])],function_status='Supported_proposal',functions=[dict(label='Practice role',disposition='Supported',evidence=[ev['id']],rationale='Practice rationale',alternative='Practice alternative',alternative_kind='specific_competing',uncertainty='Practice uncertainty',uncertainty_reasons=['ambiguous_wording'])],evidence=[ev])
 def test_birds_only_scope(self):
  self.assertEqual(set(app.FAMILIES),{'birds'})
  self.assertEqual(set(app.TOPICS),{'birds'})
  self.assertTrue(all(c['family']=='birds' for c in app.demo_cases()))
  panel=app.ROOT.parent/'research/Where_Motifs_Gather_R0_Panel_48.parquet'
  if panel.exists():
   cases,_=app.load_panel_parquet(panel)
   self.assertEqual(len(cases),16)
   self.assertTrue(all(c['family']=='birds' for c in cases))
 def test_panel_masking_and_delay(self):
  with app.conn(self.path) as c:
   a,b=self.records(c,1),self.records(c,2);self.assertEqual({x['pair_id'] for x in a},{x['pair_id'] for x in b});self.assertFalse({x['alias'] for x in a}&{x['alias'] for x in b});self.assertRaises(PermissionError,app.review,c,b[0]['alias']);self.assertRaises(PermissionError,app.export,c)
   for r in a:self.assertEqual(app.finalize(c,r,self.valid(r),r['revision']),[])
   self.assertEqual(app.state(c)['stage'],'waiting');self.assertRaises(PermissionError,app.review,c,a[0]['alias']);self.assertRaises(PermissionError,app.review,c,b[0]['alias']);self.assertRaises(PermissionError,app.export,c);self.assertRaises(sqlite3.IntegrityError,c.execute,'UPDATE reviews SET draft=? WHERE alias=?',('{}',a[0]['alias']))
   t=dt.datetime.fromisoformat(app.state(c)['unlock_at']);self.assertEqual(app.state(c,t-dt.timedelta(seconds=1))['stage'],'waiting');self.assertEqual(app.state(c,t)['stage'],'round2');self.assertRaises(PermissionError,app.review,c,a[0]['alias'],False,t);self.assertEqual(app.review(c,b[0]['alias'],False,t)['draft'],'{}')
   # Synthetic future-time test of transition; use pure test functions for sealing round 2.
   for r in b:self.assertEqual(app.finalize(c,r,self.valid(r),r['revision']),[])
   # Export tests use a separate zero-delay test DB rather than alter sealed research data.
 def test_validation(self):
  with app.conn(self.path) as c:
   r=self.records(c,1)[0];d=self.valid(r);self.assertEqual(app.validate(d,r,True),[]);d['evidence'][0]['quote']='wrong';self.assertRaises(ValueError,app.validate,d,r,True)
   d=self.valid(r);d['coverage']='Partial';d['presence']='Absent';self.assertIn('Absent requires complete whole-poem reading',app.validate(d,r,True));d=self.valid(r);d['functions']=[];self.assertTrue(app.validate(d,r,True))

 def test_v11_structured_validation(self):
  with app.conn(self.path) as c:
   r=self.records(c,1)[0];d=self.valid(r)
   d['coverage']='Partial';d['coverage_reasons']=['did_not_finish'];d['extent']='Uncertain'
   self.assertEqual(app.validate(d,r,True),[])
   d['coverage_reasons']=['other'];self.assertTrue(any('coverage_note' in x for x in app.validate(d,r,True)))
   d=self.valid(r);d['functions'][0]['alternative_kind']='';self.assertTrue(any('alternative assessment' in x for x in app.validate(d,r,True)))
   d=self.valid(r);d['functions'][0]['uncertainty_reasons']=['none_identified','ambiguous_wording'];self.assertRaises(ValueError,app.validate,d,r,False)
   d=self.valid(r);d['functions'][0]['alternative_kind']='unable_to_evaluate';d['functions'][0]['alternative']='';self.assertEqual(app.validate(d,r,True),[])
   d=self.valid(r);d['presence']='Uncertain';d['presence_uncertainty_reasons']=['ambiguous_wording'];d['functions']=[];d['function_status']='Uncertain';self.assertTrue(app.validate(d,r,True)==[])

 def test_metadata_mask(self):
  r=app.demo_cases()[0];r['common_id']='fixture';body=r['body'];m=Path(self.tmp.name)/'masks.csv';m.write_text('common_case_id,start,end,kind,expected_sha256\nfixture,0,3,title,'+app.h(body[:3])+'\n');self.assertEqual(app.apply_masks([r],m),(1,1));self.assertEqual(r['display_body'][:3],'   ');self.assertEqual(len(r['body']),len(r['display_body']));self.assertEqual(r['display_body'][3:],body[3:]);db=Path(self.tmp.name)/'mask.sqlite';app.create_db(db,[r],'practice','test',0)
  with app.conn(db) as c:
   alias=c.execute('SELECT alias FROM reviews WHERE round=1').fetchone()[0];case=app.review(c,alias);self.assertNotIn('source_body',case.keys());self.assertRaises(ValueError,app.validate,{'evidence':[dict(id='12345678',start=0,end=8,quote=r['display_body'][:8])]},case)
 def test_export(self):
  p=Path(self.tmp.name)/'export.sqlite';app.create_db(p,app.demo_cases(),'practice','test',0)
  with app.conn(p) as c:
   for i in [1,2]:
    for r in self.records(c,i):self.assertEqual(app.finalize(c,r,self.valid(r),r['revision']),[])
   self.assertEqual(app.state(c)['stage'],'complete');z=zipfile.ZipFile(io.BytesIO(app.export(c)));self.assertIsNone(z.testzip());self.assertEqual(len(json.loads(z.read('judgments.json'))),6);self.assertEqual(len(json.loads(z.read('paired_comparison.json'))),3);self.assertEqual(len(json.loads(z.read('claims.json'))),12);self.assertEqual(len(json.loads(z.read('evidence.json'))),6)
 def test_http_and_resume(self):
  server=app.Server(('127.0.0.1',0),app.Handler);server.db=str(self.path);th=threading.Thread(target=server.serve_forever,daemon=True);th.start();base=f'http://127.0.0.1:{server.server_port}'
  def get(p):return json.load(urllib.request.urlopen(base+p))
  def post(p,d):return json.load(urllib.request.urlopen(urllib.request.Request(base+p,data=json.dumps(d).encode(),headers={'Content-Type':'application/json','X-WMG-Local':'1'})))
  try:
   s=get('/api/state');alias=s['cases'][0]['alias'];r=get('/api/case/'+alias);self.assertEqual(set(r),{'alias','position','round','display_hash','family','topic','body','segments','draft','revision','active_seconds'});self.assertNotIn('source_id',r['segments'][0]);x=post('/api/save',dict(alias=alias,revision=0,draft={'step':2,'coverage':'Complete'},active_seconds=13));self.assertEqual(x['revision'],1);r=get('/api/case/'+alias);self.assertEqual(r['draft']['step'],2);self.assertEqual(r['active_seconds'],13)
   self.assertRaises(urllib.error.HTTPError,post,'/api/save',dict(alias=alias,revision=0,draft={},active_seconds=0));self.assertRaises(urllib.error.HTTPError,get,'/api/export');self.assertRaises(urllib.error.HTTPError,get,'/app.py')
  finally:server.shutdown();server.server_close()
if __name__=='__main__':unittest.main(verbosity=2)
