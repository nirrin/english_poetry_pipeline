#!/usr/bin/env python3
"""Schema plus cross-field validation for harmonized Stage B annotations."""
from __future__ import annotations
import json
from copy import deepcopy
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SCHEMA=json.loads((ROOT/'hidden_motifs/runs/three_motif_harmonization_final/02_protocol/annotation_schema_v2.json').read_text())

def validate_schema(value, schema, *, root_schema=None, path='$'):
    """Validate the small, frozen JSON Schema vocabulary used by this protocol.

    This avoids making the inference environment depend on an optional package;
    the frozen annotation schema uses only these standard structural keywords.
    """
    root_schema = root_schema or schema
    if '$ref' in schema:
        ref=schema['$ref']
        if not ref.startswith('#/$defs/'):
            raise ValueError(f'{path}: unsupported schema reference {ref}')
        schema=root_schema['$defs'][ref.rsplit('/',1)[1]]
    typ=schema.get('type')
    type_ok={'object':lambda x:isinstance(x,dict),'array':lambda x:isinstance(x,list),'string':lambda x:isinstance(x,str)}
    if typ in type_ok and not type_ok[typ](value):
        raise ValueError(f'{path}: expected {typ}')
    if 'enum' in schema and value not in schema['enum']:
        raise ValueError(f'{path}: value {value!r} is outside enum')
    if typ=='string' and len(value)<schema.get('minLength',0):
        raise ValueError(f'{path}: string shorter than minLength')
    if typ=='object':
        missing=set(schema.get('required',[]))-set(value)
        if missing: raise ValueError(f'{path}: missing required keys {sorted(missing)}')
        props=schema.get('properties',{})
        if schema.get('additionalProperties') is False:
            extra=set(value)-set(props)
            if extra: raise ValueError(f'{path}: unexpected keys {sorted(extra)}')
        for key,item in value.items():
            if key in props: validate_schema(item,props[key],root_schema=root_schema,path=f'{path}.{key}')
    if typ=='array' and 'items' in schema:
        for i,item in enumerate(value): validate_schema(item,schema['items'],root_schema=root_schema,path=f'{path}[{i}]')

def sanitize_annotation(obj:dict, *, evidence_by_id:dict)->tuple[dict,list[str]]:
    """Admit only claims tied to exact, verified evidence with compatible roles.

    The untouched model response remains in the raw record. This returns the
    conservative admitted view and an explicit list of deterministic exclusions.
    """
    out=deepcopy(obj);edits=[]
    supplied={str(k):v for k,v in evidence_by_id.items()}
    admitted=[]
    for e in out.get('evidence',[]):
        src=supplied.get(str(e.get('evidence_id','')))
        if src and all(e.get(k)==src.get(k) for k in ('segment_id','quote','role')):
            admitted.append(e)
        else:edits.append(f"excluded unsupported evidence entry {e.get('evidence_id','')}")
    out['evidence']=admitted
    valid_ids={str(e['evidence_id']) for e in admitted}
    roles={str(e['evidence_id']):e['role'] for e in admitted}
    pids=[str(x) for x in out.get('presence_evidence_ids',[]) if str(x) in valid_ids and roles.get(str(x))=='presence']
    if pids!=out.get('presence_evidence_ids',[]):edits.append('removed invalid or non-presence presence_evidence_ids')
    out['presence_evidence_ids']=pids
    kept_functions=[]
    for f in out.get('symbolic_functions',[]):
        ids=[str(x) for x in f.get('evidence_ids',[]) if str(x) in valid_ids and roles.get(str(x))=='function']
        if ids: f['evidence_ids']=ids;kept_functions.append(f)
        else: edits.append(f"excluded function without role-matched verified evidence: {f.get('label','')}")
    if len(kept_functions)!=len(out.get('symbolic_functions',[])):out['symbolic_functions']=kept_functions
    kept_themes=[]
    for t in out.get('literary_themes',[]):
        ids=[str(x) for x in t.get('evidence_ids',[]) if str(x) in valid_ids]
        if ids:t['evidence_ids']=ids;kept_themes.append(t)
        else:edits.append(f"excluded theme without verified evidence: {t.get('label','')}")
    out['literary_themes']=kept_themes
    kept_links=[]
    for l in out.get('motif_theme_links',[]):
        ids=[str(x) for x in l.get('evidence_ids',[]) if str(x) in valid_ids]
        if ids:l['evidence_ids']=ids;kept_links.append(l)
        else:edits.append(f"excluded motif-theme link without verified evidence: {l.get('theme','')}")
    out['motif_theme_links']=kept_links
    p=out.get('motif_presence')
    if p=='Present' and not pids:
        out['motif_presence']='Uncertain';out['presence_evidence_ids']=[];edits.append('demoted Present to Uncertain because no verified role=presence evidence remained')
        p='Uncertain'
    if p=='Absent':
        out['subtypes']=[];out['presence_evidence_ids']=[];out['expression']='Not_applicable';out['extent']='Not_applicable';out['significance']='Not_applicable';out['symbolic_functions']=[];out['motif_theme_links']=[]
        if out.get('function_status')=='Supported_proposal':out['function_status']='None_supported'
        edits.append('applied required Absent-field constraints')
    elif p=='Uncertain':
        if out.get('symbolic_functions') or out.get('motif_theme_links'):
            out['symbolic_functions']=[];out['motif_theme_links']=[];edits.append('removed function/link claims under Uncertain presence')
        if out.get('function_status')=='Supported_proposal':out['function_status']='Uncertain';edits.append('changed function_status to Uncertain')
    elif p=='Present' and not out.get('symbolic_functions') and out.get('function_status')=='Supported_proposal':
        out['function_status']='None_supported';edits.append('changed function_status to None_supported after unsupported functions were excluded')
    return out,edits

def validate_annotation(obj:dict, *, evidence_by_id:dict|None=None)->list[str]:
    errors=[]
    try:validate_schema(obj,SCHEMA)
    except Exception as e:return [f'json_schema:{type(e).__name__}:{e}']
    ev={str(x['evidence_id']):x for x in obj['evidence']}
    if evidence_by_id is not None:
        for eid,item in ev.items():
            source=evidence_by_id.get(eid)
            if source is None or source.get('segment_id')!=item.get('segment_id') or source.get('quote')!=item.get('quote'):
                errors.append(f'evidence_mismatch:{eid}')
    p=obj['motif_presence'];pids=set(obj['presence_evidence_ids'])
    if not pids.issubset(ev):errors.append('presence_evidence_id_missing')
    if p=='Present' and not pids:errors.append('present_without_evidence')
    if any(ev[eid]['role']!='presence' for eid in pids if eid in ev):errors.append('presence_evidence_wrong_role')
    if p=='Absent' and (pids or obj['symbolic_functions'] or obj['function_status']=='Supported_proposal'):
        errors.append('absent_with_positive_motif_claim')
    if p=='Absent' and (obj['extent']!='Not_applicable' or obj['significance']!='Not_applicable' or obj['expression']!='Not_applicable'):
        errors.append('absent_fields_not_applicable')
    if p=='Uncertain' and (obj['symbolic_functions'] or obj['function_status']=='Supported_proposal'):
        errors.append('uncertain_presence_promoted_to_supported_function')
    allids=set(ev)
    if obj['function_status']=='Supported_proposal' and not obj['symbolic_functions']:
        errors.append('supported_function_status_without_functions')
    for i,f in enumerate(obj['symbolic_functions']):
        if not f['evidence_ids'] or not set(f['evidence_ids']).issubset(allids):errors.append(f'function_{i}_invalid_evidence_ids')
        if any(ev[eid]['role']!='function' for eid in f['evidence_ids'] if eid in ev):errors.append(f'function_{i}_evidence_wrong_role')
    for i,t in enumerate(obj['literary_themes']):
        if not set(t['evidence_ids']).issubset(allids):errors.append(f'theme_{i}_invalid_evidence_ids')
    for i,l in enumerate(obj['motif_theme_links']):
        if not set(l['evidence_ids']).issubset(allids):errors.append(f'link_{i}_invalid_evidence_ids')
    return errors

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('json_file',type=Path);a=p.parse_args();o=json.loads(a.json_file.read_text());e=validate_annotation(o);print(json.dumps({'valid':not e,'errors':e},indent=2));raise SystemExit(bool(e))
