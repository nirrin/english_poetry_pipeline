import unittest
from v311_payload import build_smoke_payload,build_production_repair_context
CTX={'source_interval_coverage':'unknown','technical_coverage_complete':'unknown','model_reported_coverage_complete':'unknown','model_selection_complete':'unknown','evidence_verification_complete':'unknown','interpretive_scope':'unknown','window_observations':None}
class PayloadContract(unittest.TestCase):
 def test_unknown_not_inferred_from_empty_registry(self):
  p=build_smoke_payload({'case_id':'x','family':'birds','poem_text':'x','verified_evidence_registry':[]},CTX,targeted=True,requested_dimensions=['function_assessment'])
  self.assertEqual(p['evidence_selection_complete'],'unknown');self.assertIn('window_observations',p)
 def test_missing_fields_fail(self):
  with self.assertRaises(ValueError):build_smoke_payload({'case_id':'x','family':'birds','poem_text':'x'}, {},targeted=True,requested_dimensions=[])
 def test_long_context_not_proof_of_scope(self):
  case={'segments':[{'segment_id':'s1'}],'technical_source_complete':False};queue={'scope_segment_ids':['s1']}
  c=build_production_repair_context(case,queue,[],True,prompt_tokens=9000,context_limit=16384)
  self.assertFalse(c['source_interval_coverage']);self.assertEqual(c['interpretive_scope'],'unknown')
if __name__=='__main__':unittest.main()
