#!/usr/bin/env python3
"""Apply the shared v3.1.1 offline correction to uniform and repaired panels."""
from __future__ import annotations
import argparse,base64,csv,hashlib,importlib.util,json,shutil,sys
from pathlib import Path
from closure_policy_v311 import close_record

ALLOWLIST={"acoustic_status","function_assessment","case_disposition"}

def sha(b): return hashlib.sha256(b).hexdigest()
def cj(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
def readj(path): return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
def writej(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text("".join(json.dumps(x,ensure_ascii=False,sort_keys=True)+"\n" for x in rows),encoding="utf-8")
def readcsv(path):
    with path.open(encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def writecsv(path,rows,fields=None):
    path.parent.mkdir(parents=True,exist_ok=True)
    fields=fields or (list(rows[0]) if rows else [])
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def load_selected_responses(source_v3, source_v31):
    run=source_v3; frozen=run/"03_common/output_frozen"
    case_key={json.loads(p.read_text(encoding="utf-8"))["case_id"]:p.stem for p in (frozen/"cases").glob("*.json")}
    diagnostics={x["case_id"]:x for x in readcsv(source_v31/"00_provenance/diagnostic_reconciliation.csv")}
    out={}
    for cid,key in case_key.items():
        row=diagnostics.get(cid,{})
        attempt_name=row.get("selected_attempt")
        if not attempt_name:
            out[cid]={"annotation":None,"response_sha256":None,"attempt_id":None,"interpretive_complete":False,"error":"no selected synthesis attempt"};continue
        path=frozen/"attempts"/key/attempt_name
        if not path.is_file():
            out[cid]={"annotation":None,"response_sha256":None,"attempt_id":attempt_name,"interpretive_complete":False,"error":"selected attempt file missing"};continue
        attempt=json.loads(path.read_text(encoding="utf-8"))
        raw=base64.b64decode(attempt.get("response_body_base64",""),validate=True)
        if sha(raw)!=attempt.get("response_sha256"):
            raise ValueError(f"selected response hash mismatch for {cid}")
        env=json.loads(raw); text=env.get("response")
        annotation=json.loads(text) if isinstance(text,str) else None
        out[cid]={"annotation":annotation,"response_sha256":attempt.get("response_sha256"),"attempt_id":attempt_name,
                  "interpretive_complete":bool(isinstance(annotation,dict) and annotation.get("interpretive_coverage")=="Complete"),"error":None}
    return out

def check_allowed_change(before,after,cid,panel):
    keys=set(before)|set(after)
    changed={k for k in keys if before.get(k)!=after.get(k)}
    illegal=changed-ALLOWLIST
    if illegal:raise ValueError(f"{panel}/{cid}: closure changed out-of-scope fields {sorted(illegal)}")
    if before.get("presence")!=after.get("presence"):
        raise ValueError(f"{panel}/{cid}: presence was altered")
    for field in ("symbolic_functions","themes","motif_theme_links"):
        if before.get(field)!=after.get(field):raise ValueError(f"{panel}/{cid}: claim text/arrays changed: {field}")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--source-v31",type=Path,required=True)
    ap.add_argument("--source-v3",type=Path,required=True)
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--strict",action="store_true")
    a=ap.parse_args();s31=a.source_v31.resolve();s3=a.source_v3.resolve();out=a.out.resolve()
    if out in (s31,s3) or out in s31.parents or out in s3.parents:raise SystemExit("output must be a separate v3.1.1 root")
    covrows=readcsv(s31/"02_offline/coverage_v31.csv");coverage={x["case_id"]:x for x in covrows}
    rawclaims=readj(s31/"02_offline/claim_dispositions.jsonl")
    claims_by={}
    for x in rawclaims:
        if x.get("claim_type")=="symbolic_function":claims_by.setdefault(x["case_id"],[]).append(x)
    source_responses=load_selected_responses(s3,s31)
    input_panels={
        "offline":readj(s31/"02_offline/annotations_dimensionwise.jsonl"),
        "post_repair":readj(s31/"04_comparison/final_annotations.jsonl"),
    }
    repair_results={x["case_id"]:x for x in readj(s31/"03_gpu_repair/remote_output/repair_results.jsonl")}
    normalized={}; all_events=[]; provenance=[]; issues=[]
    expected={x["case_id"] for x in readj(s3/"03_common/inputs/cases.jsonl")}
    if len(expected)!=120:raise ValueError("frozen source key set is not 120 unique cases")
    for panel,records in input_panels.items():
        by={x["case_id"]:x for x in records}
        if len(by)!=120 or set(by)!=expected:raise ValueError(f"{panel}: case key set mismatch")
        outputs=[]
        for cid in sorted(expected):
            before=by[cid];cov=coverage.get(cid)
            if cov is None:raise ValueError(f"missing coverage row {cid}")
            selected=source_responses.get(cid,{})
            annotation=selected.get("annotation") or {}
            selected_count=len(annotation.get("symbolic_functions",[]) or [])
            claim_count=len(claims_by.get(cid,[]))
            if selected_count!=claim_count:
                issues.append({"panel":panel,"case_id":cid,"issue":"selected_response_claim_ledger_count_mismatch","selected_count":selected_count,"claim_ledger_count":claim_count})
            proposal_count=selected_count
            response_hashes=[selected.get("response_sha256")] if selected.get("response_sha256") else []
            repair=None
            if panel=="post_repair" and cid in repair_results:
                repair=repair_results[cid]
                for att in repair.get("attempts",[]):
                    if att.get("response_sha256"):response_hashes.append(att["response_sha256"])
                if "symbolic_functions" in repair.get("requested_dimensions",[]):
                    proposal_count += len((repair.get("annotation_raw") or {}).get("symbolic_functions",[]) or [])
            interp=bool(selected.get("interpretive_complete") and cov.get("interpretive_scope")=="complete_poem")
            source_hash=sha(cj(before));coverage_hash=sha(cj(cov))
            after,events=close_record(before,cov,panel=panel,proposed_function_count=proposal_count,
                interpretive_complete=interp,source_record_sha256=source_hash,
                source_response_sha256s=response_hashes,coverage_sha256=coverage_hash)
            check_allowed_change(before,after,cid,panel)
            if repair and repair.get("status")!="complete":issues.append({"panel":panel,"case_id":cid,"issue":"historical_repair_record_not_complete"})
            outputs.append(after);all_events.extend(events)
            provenance.append({"case_id":cid,"panel":panel,"source_record_sha256":source_hash,
                "selected_response_sha256":selected.get("response_sha256"),"selected_attempt_id":selected.get("attempt_id"),
                "selected_interpretive_coverage_complete":selected.get("interpretive_complete",False),
                "coverage_sha256":coverage_hash,"selected_function_proposal_count":selected_count,
                "function_claim_ledger_count":claim_count,"targeted_function_proposal_count":len((repair or {}).get("annotation_raw",{}).get("symbolic_functions",[]) or []) if repair else 0,
                "repair_stage_response_sha256s":[x.get("response_sha256") for x in (repair or {}).get("attempts",[]) if x.get("response_sha256")],
                "proposal_count_used_for_none_gate":proposal_count})
        normalized[panel]=outputs
    if issues and a.strict:raise SystemExit("strict closure input audit failed: "+json.dumps(issues[:10]))
    writej(out/"02_offline/annotations_dimensionwise.jsonl",normalized["offline"])
    writej(out/"04_comparison/final_annotations.jsonl",normalized["post_repair"])
    writej(out/"00_provenance/closure_normalization_log.jsonl",all_events)
    writej(out/"00_provenance/closure_lineage.jsonl",provenance)
    writej(out/"00_provenance/closure_input_issues.jsonl",issues)
    # Preserve the historical summary files as exact source evidence.
    shutil.copy2(s31/"02_offline/offline_summary.json",out/"00_provenance/source_v31_offline_summary.json")
    shutil.copy2(s31/"04_comparison/postrepair_acceptance_audit.json",out/"00_provenance/source_v31_acceptance_audit.json")
    # The reader state is copied as a status only; forms, crosswalks and keys remain excluded.
    for panel,records in normalized.items():
        writecsv(out/("02_offline/case_dispositions.csv" if panel=="offline" else "04_comparison/final_case_dispositions.csv"),
          [{"case_id":x["case_id"],"family":x["family"],"case_disposition":x["case_disposition"],
            "presence_value":x["presence"]["value"],"presence_disposition":x["presence"]["disposition"],
            "subtypes_disposition":x["subtypes"]["disposition"],"expression_disposition":x["expression"]["disposition"],
            "extent_disposition":x["extent"]["disposition"],"significance_disposition":x["significance"]["disposition"],
            "acoustic_disposition":x["acoustic_status"]["disposition"],"function_assessment":x["function_assessment"]["value"],
            "function_disposition":x["function_assessment"]["disposition"],"active_function_claims":len(x.get("symbolic_functions",[]) or [])} for x in records])
    print(json.dumps({"case_counts":{k:len(v) for k,v in normalized.items()},"events":len(all_events),"issues":len(issues),
        "offline_dispositions":{k:sum(x["case_disposition"]==k for x in normalized["offline"]) for k in ("fully_admitted","partially_admitted","unresolved_presence","technical_failure")},
        "post_repair_dispositions":{k:sum(x["case_disposition"]==k for x in normalized["post_repair"]) for k in ("fully_admitted","partially_admitted","unresolved_presence","technical_failure")}},indent=2))
if __name__=="__main__":main()
