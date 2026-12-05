import unittest
from closure_policy_v311 import close_record,derive_case_disposition

def rec(family='bells',presence='Present',pdisp='admitted',acoustic=None):
 return {'case_id':'fixture','family':family,'presence':{'value':presence,'disposition':pdisp},'subtypes':{'disposition':'admitted'},'expression':{'disposition':'admitted'},'extent':{'disposition':'admitted'},'significance':{'disposition':'admitted'},'acoustic_status':acoustic or {'value':['actual'],'disposition':'admitted'},'function_assessment':{'value':'Supported_proposal','disposition':'complete','raw_value':'Supported_proposal'},'symbolic_functions':[{'claim_id':'f1'}],'case_disposition':'fully_admitted'}
def close(x,cov,proposals=1,interp=True):return close_record(x,cov,panel='offline',proposed_function_count=proposals,interpretive_complete=interp,source_record_sha256='a'*64,source_response_sha256s=['b'*64],coverage_sha256='c'*64)
COV={k:True for k in ('source_interval_coverage','technical_coverage_complete','model_reported_coverage_complete','model_selection_complete','evidence_verification_complete')}
class ClosureTests(unittest.TestCase):
 def test_positive_full(self): self.assertEqual(derive_case_disposition(rec()),'fully_admitted')
 def test_dimension_partial(self): x=rec();x['extent']['disposition']='unresolved';self.assertEqual(derive_case_disposition(x),'partially_admitted')
 def test_absence_and_acoustic(self):
  x=rec(presence='Absent');x['presence']['disposition']='admitted';x.update({k:{'disposition':'not_applicable'} for k in ('subtypes','expression','extent','significance')});x['function_assessment']={'value':'Not_assessed','disposition':'not_assessed'}
  y,e=close(x,COV);self.assertEqual(y['acoustic_status'],{'value':['not_applicable'],'disposition':'not_applicable'});self.assertEqual(y['case_disposition'],'fully_admitted')
 def test_uncertain_none_downgraded(self):
  x=rec();x['function_assessment']={'value':'None_supported','disposition':'complete','raw_value':'None_supported'};x['symbolic_functions']=[];cov=dict(COV,evidence_verification_complete=False)
  y,_=close(x,cov,0);self.assertEqual(y['function_assessment']['value'],'Uncertain');self.assertEqual(y['presence'],x['presence'])
 def test_complete_none_preserved(self):
  x=rec();x['function_assessment']={'value':'None_supported','disposition':'complete','raw_value':'None_supported'};x['symbolic_functions']=[]
  y,_=close(x,COV,0);self.assertEqual(y['function_assessment']['value'],'None_supported')
 def test_floral_acoustic_na_idempotent(self):
  x=rec('flowers',acoustic={'value':['actual'],'disposition':'admitted'});y,_=close(x,COV);z,e=close(y,COV);self.assertEqual(y['acoustic_status']['disposition'],'not_applicable');self.assertEqual(y,z);self.assertEqual(e,[])
 def test_unresolved_presence_acoustic(self):
  x=rec(presence='Uncertain',pdisp='unresolved');y,_=close(x,COV);self.assertEqual(y['acoustic_status']['disposition'],'unresolved');self.assertEqual(y['case_disposition'],'unresolved_presence')
 def test_false_csv_not_true(self):
  from closure_policy_v311 import is_true
  self.assertFalse(is_true('False'));self.assertTrue(is_true('True'))
if __name__=='__main__':unittest.main()
