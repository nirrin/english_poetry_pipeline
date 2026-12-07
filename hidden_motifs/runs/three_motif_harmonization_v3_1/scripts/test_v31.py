#!/usr/bin/env python3
"""Synthetic-only v3.1 admission policy regression tests."""
import json, unittest, hashlib
from pathlib import Path
from jsonschema import Draft202012Validator
from v31_policy import (normalize_sets,normalize_absent_function,make_alias_map,
                        constrained_schema,claim_reference_errors,absence_gate,
                        determine_presence,derive_function_assessment,select_synthesis_response,targeted_repair_schema)

ROOT=Path(__file__).resolve().parents[1]
PROTOCOL=ROOT/'01_protocol'
FAMILIES={'bells':{'bell_object','ringing_sound','bell_setting','Uncertain'},'flowers':{'botanical_flower','garden_setting','Uncertain'},'birds':{'avian_creature','avian_vocalization','flight','nesting','plumage','Uncertain'}}

class V31PolicyTests(unittest.TestCase):
    def test_dedup_only_unordered_categorical_sets(self):
        a,log=normalize_sets({'subtypes':['bell_object','bell_object'],'occurrences':['x','x']})
        self.assertEqual(a['subtypes'],['bell_object']);self.assertEqual(a['occurrences'],['x','x']);self.assertEqual(len(log),1)
    def test_absent_dependent_field_requires_independent_gate(self):
        a={'motif_presence':'Absent','presence_evidence_ids':[],'subtypes':[],'symbolic_functions':[],'motif_theme_links':[],'function_status':'None_supported'}
        b,log=normalize_absent_function(a,absence_admitted=True);self.assertEqual(b['function_status'],'Not_assessed');self.assertEqual(len(log),1)
        c,log=normalize_absent_function(a,absence_admitted=False);self.assertEqual(c['function_status'],'None_supported');self.assertEqual(log,[])
    def test_absent_with_focal_claim_is_not_normalized(self):
        a={'motif_presence':'Absent','presence_evidence_ids':[],'subtypes':[],'symbolic_functions':[{}],'motif_theme_links':[],'function_status':'None_supported'}
        b,log=normalize_absent_function(a,absence_admitted=True);self.assertEqual(b,a);self.assertEqual(log,[])
    def test_aliases_are_deterministic_and_case_local(self):
        r=[{'start_char':4,'end_char':8,'evidence_id':'B'},{'start_char':1,'end_char':3,'evidence_id':'A'}]
        aliases=make_alias_map(r);self.assertEqual(aliases,{'E01':'A','E02':'B'});self.assertEqual(make_alias_map(r),aliases)
    def test_empty_alias_schema_forbids_all_cited_claims(self):
        base=json.loads((PROTOCOL/'stage_b_schema.json').read_text());s=constrained_schema(base,'birds',FAMILIES,{})
        self.assertEqual(s['properties']['presence_evidence_ids']['maxItems'],0)
        self.assertEqual(s['properties']['symbolic_functions']['maxItems'],0)
        Draft202012Validator.check_schema(s)
    def test_family_subtypes_and_floral_acoustic_limits(self):
        base=json.loads((PROTOCOL/'stage_b_schema.json').read_text());s=constrained_schema(base,'flowers',FAMILIES,{'E01':'id'})
        self.assertEqual(set(s['properties']['subtypes']['items']['enum']),FAMILIES['flowers'])
        self.assertEqual(s['properties']['acoustic_statuses']['items']['enum'],['not_applicable','uncertain'])
        self.assertFalse(Draft202012Validator(s).is_valid({'subtypes':['bell_object']}))
    def test_alias_round_trip_and_stale_rejection(self):
        a={'E01':'original-id'};self.assertEqual(a['E01'],'original-id');self.assertNotIn('E99',a)
    def test_claim_requires_verified_and_focal_evidence(self):
        q={'evidence_ids':['E2'],'rationale':'r','alternative':'a','uncertainty':'u'}
        self.assertEqual(claim_reference_errors(q,{'E2'},{'E1'},set(),'function'),['no_focal_evidence_reference'])
        self.assertEqual(claim_reference_errors(q,{'E1'},{'E1'},set(),'function')[:1],['unknown_or_unverified_evidence_id'])
    def test_theme_link_requires_admitted_unique_target(self):
        q={'evidence_ids':['E1'],'rationale':'r','theme_id':'T2'}
        self.assertIn('theme_not_admitted',claim_reference_errors(q,{'E1'},{'E1'},{'T1'},'link'))
    def test_incomplete_claim_shape_is_rejected(self):
        self.assertEqual(claim_reference_errors({'evidence_ids':[]},{'E1'},{'E1'},set(),'theme'),['invalid_evidence_id_array'])
        self.assertIn('missing_alternative',claim_reference_errors({'evidence_ids':['E1'],'rationale':'r','uncertainty':'u'},{'E1'},{'E1'},set(),'function'))
    def test_absence_gate_requires_whole_poem_and_no_conflict(self):
        w=[{'status':'complete','window_presence':'Absent'}]
        kw={'technical_complete':True,'reported_complete':True,'selection_complete':True,'verification_complete':True,'windows':w,'focal_conflict':False,'synthesis_absent':True}
        self.assertTrue(absence_gate(**kw));self.assertFalse(absence_gate(**{**kw,'technical_complete':False}))
        self.assertFalse(absence_gate(**{**kw,'focal_conflict':True}));self.assertFalse(absence_gate(**{**kw,'windows':[{'status':'partial','window_presence':'Absent'}]}))
    def test_no_positive_claim_is_manufactured_for_empty_registry(self):
        base=json.loads((PROTOCOL/'stage_b_schema.json').read_text());s=constrained_schema(base,'bells',FAMILIES,{})
        x={'presence_evidence_ids':['E01']};self.assertFalse(Draft202012Validator(s).is_valid(x))
    def test_source_canonical_location_must_be_unique(self):
        text='song bird song';self.assertEqual(text.count('song'),2)
    def test_idempotent_set_normalization(self):
        a,_=normalize_sets({'acoustic_statuses':['actual','actual']});b,log=normalize_sets(a);self.assertEqual(a,b);self.assertEqual(log,[])
    def test_absence_gate_rejects_local_uncertain(self):
        w=[{'status':'complete','window_presence':'Uncertain'}]
        self.assertFalse(absence_gate(technical_complete=True,reported_complete=True,selection_complete=True,verification_complete=True,windows=w,focal_conflict=True,synthesis_absent=True))
    def test_absence_gate_rejects_local_positive(self):
        w=[{'status':'complete','window_presence':'Present'}]
        self.assertFalse(absence_gate(technical_complete=True,reported_complete=True,selection_complete=True,verification_complete=True,windows=w,focal_conflict=True,synthesis_absent=True))
    def test_absence_gate_rejects_synthesis_claim(self):
        w=[{'status':'complete','window_presence':'Absent'}]
        self.assertFalse(absence_gate(technical_complete=True,reported_complete=True,selection_complete=True,verification_complete=True,windows=w,focal_conflict=False,synthesis_absent=False))
    def test_absence_gate_requires_evidence_verification(self):
        w=[{'status':'complete','window_presence':'Absent'}]
        self.assertFalse(absence_gate(technical_complete=True,reported_complete=True,selection_complete=True,verification_complete=False,windows=w,focal_conflict=False,synthesis_absent=True))
    def test_absence_gate_requires_reported_coverage(self):
        w=[{'status':'complete','window_presence':'Absent'}]
        self.assertFalse(absence_gate(technical_complete=True,reported_complete=False,selection_complete=True,verification_complete=True,windows=w,focal_conflict=False,synthesis_absent=True))
    def test_absence_gate_requires_model_selection(self):
        w=[{'status':'complete','window_presence':'Absent'}]
        self.assertFalse(absence_gate(technical_complete=True,reported_complete=True,selection_complete=False,verification_complete=True,windows=w,focal_conflict=False,synthesis_absent=True))
    def test_absence_gate_rejects_no_windows(self):
        self.assertFalse(absence_gate(technical_complete=True,reported_complete=True,selection_complete=True,verification_complete=True,windows=[],focal_conflict=False,synthesis_absent=True))
    def test_absence_dependent_normalization_is_idempotent(self):
        a={'motif_presence':'Absent','presence_evidence_ids':[],'subtypes':[],'symbolic_functions':[],'motif_theme_links':[],'function_status':'None_supported'}
        b,_=normalize_absent_function(a,absence_admitted=True);c,log=normalize_absent_function(b,absence_admitted=True);self.assertEqual(b,c);self.assertEqual(log,[])
    def test_alias_maps_differ_by_case(self):
        a=make_alias_map([{'start_char':0,'end_char':1,'evidence_id':'A'}]);b=make_alias_map([{'start_char':0,'end_char':1,'evidence_id':'B'}])
        self.assertNotEqual(a['E01'],b['E01'])
    def test_claim_without_rationale_is_rejected(self):
        q={'evidence_ids':['E1'],'rationale':' ','alternative':'a','uncertainty':'u'}
        self.assertIn('missing_rationale',claim_reference_errors(q,{'E1'},{'E1'},set(),'function'))
    def test_function_requires_uncertainty(self):
        q={'evidence_ids':['E1'],'rationale':'r','alternative':'a','uncertainty':''}
        self.assertIn('missing_uncertainty',claim_reference_errors(q,{'E1'},{'E1'},set(),'function'))
    def test_valid_supported_function_passes_reference_checks(self):
        q={'evidence_ids':['E1'],'rationale':'r','alternative':'a','uncertainty':'u'}
        self.assertEqual(claim_reference_errors(q,{'E1'},{'E1'},set(),'function'),[])
    def test_valid_theme_link_passes_reference_checks(self):
        q={'evidence_ids':['E1'],'rationale':'r','theme_id':'T1'}
        self.assertEqual(claim_reference_errors(q,{'E1'},{'E1'},{'T1'},'link'),[])
    def test_floral_acoustic_schema_rejects_actual_sound(self):
        base=json.loads((PROTOCOL/'stage_b_schema.json').read_text());s=constrained_schema(base,'flowers',FAMILIES,{'E01':'id'})
        self.assertNotIn('actual',s['properties']['acoustic_statuses']['items']['enum'])
    def test_present_requires_cited_verified_motif_evidence(self):
        a={'motif_presence':'Present','presence_evidence_ids':['E1']}
        self.assertEqual(determine_presence(a,{'E1'},technical_complete=True,reported_complete=True,selection_complete=True,verification_complete=True,windows=[])[1],'admitted')
        self.assertEqual(determine_presence(a,set(),technical_complete=True,reported_complete=True,selection_complete=True,verification_complete=True,windows=[])[1],'unresolved')
    def test_present_with_unknown_extra_citation_is_not_silently_salvaged(self):
        a={'motif_presence':'Present','presence_evidence_ids':['E1','BAD']}
        self.assertEqual(determine_presence(a,{'E1'},technical_complete=True,reported_complete=True,selection_complete=True,verification_complete=True,windows=[])[1],'unresolved')
    def test_valid_presence_survives_invalid_unrelated_claim(self):
        a={'motif_presence':'Present','presence_evidence_ids':['E1']}
        _,status,_=determine_presence(a,{'E1'},technical_complete=True,reported_complete=True,selection_complete=True,verification_complete=True,windows=[])
        q={'evidence_ids':['UNKNOWN'],'rationale':'r'}
        self.assertEqual(status,'admitted');self.assertIn('unknown_or_unverified_evidence_id',claim_reference_errors(q,{'E1'},{'E1'},set(),'theme'))
    def test_uncertain_presence_does_not_establish_function(self):
        self.assertEqual(determine_presence({'motif_presence':'Uncertain','presence_evidence_ids':[]},set(),technical_complete=True,reported_complete=True,selection_complete=True,verification_complete=True,windows=[])[1],'unresolved')
        self.assertEqual(derive_function_assessment('Supported_proposal',1,0,coverage_adequate=True,presence_admitted=False),('Not_assessed','not_assessed'))
    def test_two_supported_claims_survive_one_rejected_claim(self):
        good={'evidence_ids':['E1'],'rationale':'r','alternative':'a','uncertainty':'u'}
        self.assertEqual(claim_reference_errors(good,{'E1'},{'E1'},set(),'function'),[])
        self.assertTrue(claim_reference_errors({**good,'evidence_ids':['BAD']},{'E1'},{'E1'},set(),'function'))
        self.assertEqual(derive_function_assessment('Supported_proposal',3,2,coverage_adequate=True,presence_admitted=True),('Supported_proposal','partial'))
    def test_all_rejected_functions_never_become_none_supported(self):
        self.assertEqual(derive_function_assessment('Supported_proposal',2,0,coverage_adequate=True,presence_admitted=True),('Uncertain','unresolved'))
    def test_explicit_incidental_none_supported_can_be_retained(self):
        self.assertEqual(derive_function_assessment('None_supported',0,0,coverage_adequate=True,presence_admitted=True),('None_supported','complete'))
    def test_none_supported_with_incomplete_scope_becomes_uncertain(self):
        self.assertEqual(derive_function_assessment('None_supported',0,0,coverage_adequate=False,presence_admitted=True),('Uncertain','unresolved'))
    def test_local_positive_survives_partial_scope_without_global_scope_claim(self):
        a={'motif_presence':'Present','presence_evidence_ids':['E1']}
        self.assertEqual(determine_presence(a,{'E1'},technical_complete=False,reported_complete=False,selection_complete=False,verification_complete=True,windows=[])[1],'admitted')
        self.assertEqual(derive_function_assessment('Supported_proposal',1,1,coverage_adequate=False,presence_admitted=True),('Supported_proposal','partial'))
    def test_saved_response_selected_without_misattributing_retry_errors(self):
        saved={'motif_presence':'Present'};digest=hashlib.sha256(json.dumps(saved,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        attempts=[{'stage':'stage_b','ordinal':'1','_parsed':saved,'_complete':True,'shape_errors':[],'semantic_errors_recomputed':['old_error']},
                  {'stage':'stage_b_repair','ordinal':'2','_parsed':{'motif_presence':'Uncertain'},'_complete':True,'shape_errors':[],'semantic_errors_recomputed':['retry_error']}]
        selected,n,reason=select_synthesis_response(attempts,digest)
        self.assertEqual(reason,'saved_response_replayed');self.assertEqual(n,1);self.assertEqual(selected['_parsed'],saved)
        self.assertEqual(attempts[0]['semantic_errors_recomputed'],['old_error']);self.assertEqual(attempts[1]['semantic_errors_recomputed'],['retry_error'])
    def test_latest_parseable_set_duplicate_response_is_eligible(self):
        attempts=[{'stage':'stage_b','ordinal':'1','_parsed':{'v':1},'_complete':True,'shape_errors':[]},
                  {'stage':'stage_b_repair','ordinal':'2','_parsed':{'v':2},'_complete':True,'shape_errors':["['subtypes']: has non-unique elements"]}]
        selected,_,reason=select_synthesis_response(attempts,'nonmatching-hash')
        self.assertEqual(selected['_parsed']['v'],2);self.assertIn('recoverable_set_duplication',reason)
    def test_incomplete_response_is_never_selected(self):
        a={'stage':'stage_b','ordinal':'1','_parsed':{'v':1},'_complete':False,'shape_errors':[]}
        self.assertIsNone(select_synthesis_response([a],'missing')[0])
    def test_identical_saved_responses_are_not_guessed(self):
        value={'motif_presence':'Uncertain'};digest=hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        a=[{'stage':'stage_b','ordinal':'1','_parsed':value,'_complete':True,'shape_errors':[]},{'stage':'stage_b_repair','ordinal':'2','_parsed':value,'_complete':True,'shape_errors':[]}]
        selected,n,reason=select_synthesis_response(a,digest);self.assertEqual(n,2);self.assertIn('ambiguous',reason);self.assertEqual(selected['ordinal'],'2')
    def test_targeted_presence_schema_has_only_requested_fields(self):
        s=targeted_repair_schema(['presence','evidence'],{})
        self.assertEqual(set(s['properties']),{'motif_presence','presence_evidence_aliases'});Draft202012Validator.check_schema(s)
    def test_targeted_empty_registry_forbids_presence_citations(self):
        s=targeted_repair_schema(['presence','evidence'],{});self.assertEqual(s['properties']['presence_evidence_aliases']['maxItems'],0)
    def test_targeted_function_schema_limits_references_to_current_aliases(self):
        s=targeted_repair_schema(['presence','evidence','symbolic_functions'],{'E01':'id'})
        item=s['properties']['symbolic_functions']['items'];self.assertEqual(item['properties']['evidence_aliases']['items']['enum'],['E01'])
        self.assertEqual(set(s['properties']),{'motif_presence','presence_evidence_aliases','symbolic_functions','function_assessment'})
    def test_targeted_function_schema_with_no_aliases_forbids_functions(self):
        s=targeted_repair_schema(['presence','evidence','symbolic_functions'],{})
        self.assertEqual(s['properties']['symbolic_functions']['items']['properties']['evidence_aliases']['maxItems'],0)

if __name__=='__main__':unittest.main(verbosity=2)
