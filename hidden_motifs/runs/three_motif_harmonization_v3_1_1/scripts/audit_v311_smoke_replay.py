#!/usr/bin/env python3
"""Offline replay audit of archived smoke request/response bytes; no network calls."""
import argparse,base64,hashlib,json
from pathlib import Path
import jsonschema
from v311_payload import build_smoke_payload

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    root=a.out; files=sorted((root/'smoke_output/attempts').glob('*.json'))+[p for p in sorted((root/'targeted_smoke_output').glob('*.json')) if p.name[:2].isdigit()]
    results=[]
    for p in files:
        x=json.loads(p.read_text());req=base64.b64decode(x['request_body_base64'],validate=True);resp=base64.b64decode(x['response_body_base64'],validate=True)
        rec=x['record']; qhash=x.get('request_sha256',rec.get('request_sha256')); rhash=x.get('response_sha256',rec.get('response_sha256'))
        if sha(req)!=qhash or sha(resp)!=rhash:raise ValueError('archived smoke body hash mismatch '+str(p))
        request=json.loads(req);env=json.loads(resp); raw=rec.get('parsed_model_output') or rec.get('parsed_output') or {}
        parsed=json.loads(env['response']); jsonschema.Draft202012Validator.check_schema(request['format']); jsonschema.validate(parsed,request['format'])
        fam=rec.get('family');cid=rec.get('case_id');fixture=rec.get('fixture_type','targeted_archived')
        semantic='pass';reason='raw output parsed and recorded';
        if raw.get('motif_presence')=='Uncertain' and raw.get('function_status')=='None_supported':semantic='fail';reason='raw semantic contradiction: uncertain presence paired with completed None_supported'
        if raw.get('motif_presence')=='Absent' and not raw.get('presence_evidence_ids'):semantic='indeterminate';reason='absence lacks a cited source span; coverage is not established by archived request'
        if not rec.get('well_formed',False):semantic='indeterminate';reason='archived driver did not report a well-formed parsed response'
        normalized={'function_assessment':'Uncertain','disposition':'unresolved'} if raw.get('motif_presence')=='Uncertain' and raw.get('function_status')=='None_supported' else {'function_assessment':raw.get('function_status'),'disposition':'historical_only'}
        results.append({'file':p.name,'case_id':cid,'family':fam,'fixture_type':fixture,'request_sha256':sha(req),'response_sha256':sha(resp),'request_schema_present':bool(request.get('format')),'actual_historical_schema_validation':'pass','structural_test':'pass' if rec.get('well_formed') else 'fail','schema_errors':rec.get('schema_errors',[]),'raw_semantic_test':semantic,'raw_semantic_reason':reason,'normalized_production_policy_test':'pass' if normalized['disposition']=='unresolved' else 'not_applicable','normalized_result':normalized,'corrected_payload_status':'not_tested_by_model','historical_prompt_eval_count':rec.get('prompt_eval_count')})
    # Test adapter contracts on archived case shapes, with coverage explicitly unknown.
    good={'source_interval_coverage':'unknown','technical_coverage_complete':'unknown','model_reported_coverage_complete':'unknown','model_selection_complete':'unknown','evidence_verification_complete':'unknown','interpretive_scope':'unknown','window_observations':None,'context_provenance':'archived_request_missing_coverage'}
    smoke=[]
    for item in results:
        case={'case_id':item['case_id'],'family':item['family'],'poem_text':'fixture-only','verified_evidence_registry':[]}
        try:
            payload=build_smoke_payload(case,good,targeted='targeted' in item['file'],requested_dimensions=['function_assessment'] if 'targeted' in item['file'] else None)
            ok='window_observations' in payload and payload['evidence_selection_complete']=='unknown'
        except Exception as e:ok=False;payload_error=str(e)
        smoke.append({'file':item['file'],'contract_test':'pass' if ok else 'fail','corrected_payload_status':'not_tested_by_model','unknown_coverage_preserved':ok,'error':None if ok else locals().get('payload_error','builder contract failed')})
    audit={'mode':'offline_archived_bytes_only','network_calls':0,'archived_record_count':len(results),'expected_record_count':9,'historical_structural':{'pass':sum(x['structural_test']=='pass' for x in results),'fail':sum(x['structural_test']=='fail' for x in results)},'historical_raw_semantic':{s:sum(x['raw_semantic_test']==s for x in results) for s in ('pass','fail','indeterminate')},'records':results}
    (root/'smoke_replay_semantic_audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    (root/'smoke_payload_contract_tests.json').write_text(json.dumps({'network_calls':0,'corrected_prompts_executed':False,'results':smoke,'pass':all(x['contract_test']=='pass' for x in smoke)},indent=2)+'\n')
    print(json.dumps({'records':len(results),'structural_pass':audit['historical_structural']['pass'],'raw_semantic':audit['historical_raw_semantic'],'payload_contract_pass':sum(x['contract_test']=='pass' for x in smoke)},indent=2))
    if len(results)!=9 or not all(x['contract_test']=='pass' for x in smoke):raise SystemExit(1)
if __name__=='__main__':main()
