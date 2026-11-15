"""Independent proposition evaluation against motif-matched negative controls.

Input JSON has a frozen protocol, observations and proposition judgments. Evidence
is checked against full source-backed poem text before metrics or admission.
No lexical heuristic or generated interpretation creates a reference judgment.
"""
from __future__ import annotations
import math
from collections import Counter
from src.corpus.integrity import sha256

SEA_PROPOSITIONS = {
    'M1': 'Water or maritime imagery recurs materially.',
    'T1': 'Aquatic environments lead to sustained reflection or imaginative absorption.',
    'T2': 'Aquatic environments express desire for something absent or unattainable.',
    'T3': 'Aquatic environments express isolation, doubt or human vulnerability.',
}


def _wilson(successes, n):
    if not n:
        return [None, None]
    z=1.96; p=successes/n; d=1+z*z/n
    mid=(p+z*z/(2*n))/d
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [max(0,mid-half),min(1,mid+half)]


def evaluate_dossier(dossier: dict, *, bodies_dir=None) -> dict:
    """Return auditable metrics; missing independent evidence prevents admission.

    Protocol thresholds and minimum counts must be chosen on calibration data,
    locked before evaluation, and identified by hash. Each judgment is tied to
    a frozen poem hash, source span, independent reviewer, and exact offsets.
    """
    protocol=dossier.get('protocol', {})
    observations=dossier.get('observations', [])
    required=('min_cases','min_controls','min_precision','min_recall','min_specificity',
              'calibration_ids','frozen_at','propositions','target_propositions')
    if not all(k in protocol for k in required):
        return dict(status='INSUFFICIENT_DATA', admission_allowed=False, reason='missing_frozen_protocol')
    import json
    protocol_hash=sha256(json.dumps(protocol,sort_keys=True,separators=(',',':')).encode())
    if dossier.get('protocol_sha256') != protocol_hash:
        return dict(status='ERROR',admission_allowed=False,reason='protocol_hash_mismatch')
    calibration=set(protocol['calibration_ids'])
    seen=set(); groups=set(); metrics={}; checked=[]
    try:
        if not protocol['target_propositions'] or any(p=='M1' for p in protocol['target_propositions']):
            raise ValueError('theme targets must include relational propositions, not M1')
        for obs in observations:
            oid=obs['poem_id']
            if oid in seen or oid in calibration or obs['split']!='held_out':
                raise ValueError('duplicate or non-held-out observation')
            seen.add(oid)
            if obs['work_group'] in set(protocol.get('calibration_work_groups', [])):
                raise ValueError('work leakage from calibration')
            if obs['source_integrity_status']!='PASS' or sha256(obs['text'].encode())!=obs['text_sha256']:
                raise ValueError('unverified or changed poem text')
            if not obs.get('prepared_sha256') or not obs.get('source_span_sha256'):
                raise ValueError('missing frozen source provenance')
            if bodies_dir is None:
                return dict(status='INSUFFICIENT_DATA',admission_allowed=False,reason='frozen_source_directory_required')
            from pathlib import Path
            from src.corpus.integrity import audit_observation
            source_row=obs.get('source_observation',{})
            if source_row.get('poem_text')!=obs['text'] or source_row.get('prepared_sha256')!=obs['prepared_sha256']:
                raise ValueError('judgment not bound to reconstructable source observation')
            source_audit=audit_observation(source_row,Path(bodies_dir))
            if source_audit['status']!='PASS' or source_audit.get('reconstruction_status')!='PASS':
                raise ValueError('source observation fails completeness/reconstruction')
            if source_audit['source_span_sha256']!=obs['source_span_sha256']:
                raise ValueError('source span identity mismatch')
            if obs['work_group'] in groups:
                raise ValueError('repeated work counted as independent evidence')
            groups.add(obs['work_group'])
            for prop,j in obs.get('judgments',{}).items():
                if prop not in protocol['propositions']:
                    raise ValueError('undefined proposition')
                if j['reference'] not in ('supported','contradicted','insufficient_evidence'):
                    raise ValueError('invalid reference status')
                if j['prediction'] not in ('supported','contradicted','insufficient_evidence'):
                    raise ValueError('invalid prediction status')
                if not j.get('independent_reviewed') or not j.get('reviewer') or j['reviewer']==j.get('predictor'):
                    raise ValueError('reference judgment is not independently reviewed')
                if not j.get('relationship_rationale') or not j.get('evidence'):
                    raise ValueError('missing proposition-specific relationship evidence')
                for e in j['evidence']:
                    if not 0<=e['start']<e['end']<=len(obs['text']) or obs['text'][e['start']:e['end']]!=e['quote']:
                        raise ValueError('evidence offsets do not match frozen poem')
                checked.append((obs,prop,j))
        for prop in protocol['target_propositions']:
            rows=[(o,j) for o,p,j in checked if p==prop and j['reference']!='insufficient_evidence']
            tp=sum(j['prediction']=='supported' and j['reference']=='supported' for o,j in rows)
            fp=sum(j['prediction']=='supported' and j['reference']=='contradicted' for o,j in rows)
            positives=sum(j['reference']=='supported' for o,j in rows)
            controls=[(o,j) for o,j in rows if o.get('control_type')=='motif_matched' and j['reference']=='contradicted'
                      and o.get('match_group') and o.get('judgments',{}).get('M1',{}).get('reference')=='supported']
            case_matches={o.get('match_group') for o,j in rows if j['reference']=='supported'}
            controls=[(o,j) for o,j in controls if o.get('match_group') in case_matches]
            control_fp=sum(j['prediction']=='supported' for o,j in controls)
            motif_only_fp=sum(o.get('judgments',{}).get('M1',{}).get('prediction')=='supported' for o,j in controls)
            precision=tp/(tp+fp) if tp+fp else 0.0
            recall=tp/positives if positives else 0.0
            specificity=1-control_fp/len(controls) if controls else 0.0
            enough=positives>=protocol['min_cases'] and len(controls)>=protocol['min_controls']
            passed=enough and precision>=protocol['min_precision'] and recall>=protocol['min_recall'] and specificity>=protocol['min_specificity']
            metrics[prop]=dict(status='PASS' if passed else ('FAIL' if enough else 'INSUFFICIENT_DATA'),
                n=len(rows),positives=positives,motif_matched_controls=len(controls),true_positives=tp,false_positives=fp,
                control_false_positives=control_fp,motif_only_control_false_positives=motif_only_fp,
                motif_only_control_specificity=1-motif_only_fp/len(controls) if controls else None,precision=precision,recall=recall,contrastive_specificity=specificity,
                precision_ci95=_wilson(tp,tp+fp),recall_ci95=_wilson(tp,positives),specificity_ci95=_wilson(len(controls)-control_fp,len(controls)))
    except (KeyError,ValueError,TypeError) as exc:
        return dict(status='ERROR',admission_allowed=False,reason=str(exc),protocol_sha256=protocol_hash)
    admitted=bool(metrics) and all(m['status']=='PASS' for m in metrics.values())
    return dict(status='PASS' if admitted else ('FAIL' if any(m['status']=='FAIL' for m in metrics.values()) else 'INSUFFICIENT_DATA'),
                admission_allowed=admitted,protocol_sha256=protocol_hash,metrics=metrics,
                observations=len(seen),work_groups=len(groups),judgments_checked=len(checked))
