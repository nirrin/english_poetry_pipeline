"""Pure v3.1 admission helpers used by replay, repair prompts and regression tests."""
from __future__ import annotations
from copy import deepcopy

SET_FIELDS=('subtypes','acoustic_statuses','presence_evidence_ids')

def normalize_sets(raw):
    result,log=deepcopy(raw),[]
    for field in SET_FIELDS:
        values=result.get(field)
        if isinstance(values,list) and all(isinstance(x,str) for x in values):
            unique=list(dict.fromkeys(values))
            if unique!=values:
                log.append({'field':field,'before':values,'after':unique,'rule':'deduplicate_unordered_set'})
                result[field]=unique
    return result,log

def normalize_absent_function(annotation,*,absence_admitted):
    a=deepcopy(annotation)
    if not absence_admitted or a.get('motif_presence')!='Absent':return a,[]
    if any(a.get(k) for k in ('presence_evidence_ids','subtypes','symbolic_functions','motif_theme_links')):return a,[]
    if a.get('function_status')=='Not_assessed':return a,[]
    old=a.get('function_status');a['function_status']='Not_assessed'
    return a,[{'field':'function_status','before':old,'after':'Not_assessed','rule':'absent_dependent_state'}]

def make_alias_map(registry):
    ordered=sorted(registry,key=lambda x:(x['start_char'],x['end_char'],x['evidence_id']))
    return {f'E{i:02d}':x['evidence_id'] for i,x in enumerate(ordered,1)}

def constrained_schema(base,family,allowed_subtypes,aliases):
    schema=deepcopy(base)
    schema['properties']['subtypes']['items']={'enum':sorted(allowed_subtypes[family])}
    if family=='flowers':schema['properties']['acoustic_statuses']['items']={'enum':['not_applicable','uncertain']}
    arrays=[schema['properties']['presence_evidence_ids']]
    arrays += [schema['$defs'][kind]['properties']['evidence_ids'] for kind in ('theme','function','link')]
    if aliases:
        for item in arrays:item['items']={'enum':list(aliases)}
    else:
        schema['properties']['presence_evidence_ids']['maxItems']=0
        for field in ('literary_themes','symbolic_functions','motif_theme_links'):schema['properties'][field]['maxItems']=0
    return schema

def targeted_repair_schema(dimensions,aliases):
    """Minimal schema for presence/evidence plus only a specifically queued function claim."""
    ids=list(aliases); citations={'type':'array','items':{'type':'string'},'uniqueItems':True,'maxItems':0 if not ids else 32}
    if ids:citations['items']={'enum':ids}
    properties={'motif_presence':{'type':'string','enum':['Present','Absent','Uncertain']},'presence_evidence_aliases':deepcopy(citations)}
    required=['motif_presence','presence_evidence_aliases']
    if 'symbolic_functions' in dimensions:
        fn_cites=deepcopy(citations)
        properties['symbolic_functions']={'type':'array','items':{'type':'object','additionalProperties':False,'required':['label','evidence_aliases','rationale','alternative','uncertainty'],'properties':{
            'label':{'type':'string','minLength':1},'evidence_aliases':fn_cites,'rationale':{'type':'string','minLength':1},'alternative':{'type':'string','minLength':1},'uncertainty':{'type':'string','minLength':1}}},'maxItems':16}
        properties['function_assessment']={'type':'string','enum':['Supported_proposal','None_supported','Uncertain','Not_assessed']}
        required += ['symbolic_functions','function_assessment']
    return {'$schema':'https://json-schema.org/draft/2020-12/schema','type':'object','additionalProperties':False,'required':required,'properties':properties}

def claim_reference_errors(claim,verified_ids,presence_ids,admitted_theme_ids,kind):
    ids=claim.get('evidence_ids')
    if not isinstance(ids,list) or not ids or not all(isinstance(x,str) for x in ids):return ['invalid_evidence_id_array']
    idset=set(ids);errors=[]
    if not idset<=set(verified_ids):errors.append('unknown_or_unverified_evidence_id')
    if not isinstance(claim.get('rationale'),str) or not claim['rationale'].strip():errors.append('missing_rationale')
    if kind in ('function','link') and not idset.intersection(presence_ids):errors.append('no_focal_evidence_reference')
    if kind=='link' and claim.get('theme_id') not in set(admitted_theme_ids):errors.append('theme_not_admitted')
    if kind=='function':
        for key in ('alternative','uncertainty'):
            if not isinstance(claim.get(key),str) or not claim[key].strip():errors.append('missing_'+key)
    return errors

def absence_gate(*,technical_complete,reported_complete,selection_complete,verification_complete,windows,focal_conflict,synthesis_absent):
    return bool(technical_complete and reported_complete and selection_complete and verification_complete and windows and
                all(w.get('status')=='complete' and w.get('window_presence')=='Absent' for w in windows) and
                not focal_conflict and synthesis_absent)

def determine_presence(annotation, verified_ids, *, technical_complete, reported_complete,
                      selection_complete, verification_complete, windows):
    """Independent focal-presence admission; unknown citations are never guessed away."""
    raw=annotation.get('motif_presence'); ids=annotation.get('presence_evidence_ids',[])
    if not isinstance(ids,list) or not all(isinstance(x,str) for x in ids):return raw,'invalid',[]
    valid=[x for x in ids if x in set(verified_ids)]
    conflict=any(w.get('window_presence') in {'Present','Uncertain'} for w in windows)
    if raw=='Present':
        return (raw,'admitted',valid) if valid and len(valid)==len(ids) else (raw,'unresolved',valid)
    if raw=='Absent':
        no_focal=not (ids or annotation.get('subtypes') or annotation.get('symbolic_functions') or annotation.get('motif_theme_links'))
        ok=absence_gate(technical_complete=technical_complete,reported_complete=reported_complete,
          selection_complete=selection_complete,verification_complete=verification_complete,windows=windows,
          focal_conflict=conflict,synthesis_absent=no_focal)
        return (raw,'admitted',[]) if ok else (raw,'unresolved',[])
    if raw=='Uncertain':return raw,'unresolved',valid
    return raw,'invalid',valid

def derive_function_assessment(original_status,proposed_count,retained_count,*,coverage_adequate,presence_admitted):
    if not presence_admitted:return ('Not_assessed','not_assessed')
    if retained_count:
        return 'Supported_proposal',('complete' if retained_count==proposed_count and coverage_adequate else 'partial')
    if original_status=='None_supported' and proposed_count==0 and coverage_adequate:return 'None_supported','complete'
    if original_status=='Not_assessed':return 'Not_assessed','not_assessed'
    return 'Uncertain','unresolved'

def select_synthesis_response(attempts,saved_annotation_sha256):
    """Fixed, outcome-independent replay choice. Returns response, match count and reason."""
    synth=[a for a in attempts if a.get('stage','').startswith('stage_b')]
    matches=[]
    if saved_annotation_sha256:
        for a in synth:
            parsed=a.get('_parsed')
            if a.get('_complete') and parsed is not None:
                import hashlib,json
                digest=hashlib.sha256(json.dumps(parsed,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
                if digest==saved_annotation_sha256:
                    a['saved_annotation_match']=True;matches.append(a)
    def safe_shape(a):
        errors=a.get('shape_errors',[])
        return not errors or all('non-unique elements' in e and any(f"['{k}']" in e for k in ('subtypes','acoustic_statuses','presence_evidence_ids')) for e in errors)
    if len(matches)==1:
        matches[0]['selection_status']='saved_response_replayed';return matches[0],1,'saved_response_replayed'
    candidates=[a for a in synth if a.get('_complete') and a.get('_parsed') is not None and safe_shape(a)]
    if candidates:
        selected=sorted(candidates,key=lambda a:int(a.get('ordinal') or 0))[-1]
        reason='ambiguous_saved_response_latest_complete_fallback' if len(matches)>1 else ('latest_complete_fallback_recoverable_set_duplication' if selected.get('shape_errors') else 'latest_complete_fallback')
        selected['selection_status']=reason
        return selected,len(matches),reason
    return None,len(matches),'no_reconstructable_complete_response'

