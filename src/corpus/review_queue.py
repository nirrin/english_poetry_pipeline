"""Turn frozen cross-format comparisons into an explicit, source-grounded repair queue."""
from collections import Counter,defaultdict
import csv
import json
from pathlib import Path
import re
import sys
from src.corpus.cross_format import normalize
from src.corpus.integrity import sha256
from src.run_registry import seal_artifacts


def title_key(title):
    return normalize(re.sub(r'^\s*[IVXLCDM]+[.)]?\s*\n\s*','',title))


def prepare_review_queue(input_csv: Path,audit_dir: Path,out: Path):
    csv.field_size_limit(sys.maxsize)
    out.mkdir(parents=True,exist_ok=False)
    with input_csv.open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
    comparisons=json.loads((audit_dir/'cross_format_evidence.json').read_text())
    by_id={r['canonical_poem_id']:r for r in comparisons}
    proposals=defaultdict(list)
    with (audit_dir/'HTML_boundary_proposals.csv').open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            for cid in json.loads(row['current_canonical_ids_json']):proposals[cid].append(row)
    issues=[];source_registry=[]
    for row in rows:
        cid=row['canonical_poem_id'];comparison=by_id[cid]
        start,end=int(row['start_line']),int(row['end_line'])
        registry=dict(canonical_poem_id=cid,gutenberg_id=row['gutenberg_id'],poem_title=row['poem_title'],
            status=comparison['status'],reason=comparison['reason'],human_verified=False,
            original_start=start,original_end=end,prepared_sha256=row['prepared_sha256'],
            text_quality_status=comparison.get('text_quality_status','not_evaluated'))
        source_registry.append(registry)
        actions=[]
        if comparison['status']=='EXCLUDED_CONFIRMED_NON_POEM':actions.append(dict(type='exclude_source_checked_non_poem',priority=0))
        elif comparison['status']=='SOURCE_LAYOUT_REASSEMBLY_REQUIRED':actions.append(dict(type='review_source_layout_reassembly',priority=1,proposed_source_units=comparison['proposed_source_units']))
        elif comparison['status']=='EXCLUDED_TEXTUAL_VARIANT':actions.append(dict(type='retain_as_linked_textual_variant',priority=0))
        elif comparison['status']=='CONFIRMED_BOUNDARY_DEFECT':actions.append(dict(type='repair_source_checked_boundary',priority=0,
            expected_start=comparison['expected_start'],expected_end=comparison['expected_end']))
        else:
            candidates=proposals[cid]
            contained=[p for p in candidates if start<=int(p['start_line'])<=int(p['end_line'])<=end]
            # Prefer leaf blocks; an enclosing book/section is not another poem.
            leaves=[p for p in contained if not any(p is not q and int(p['start_line'])<=int(q['start_line']) and
                int(q['end_line'])<=int(p['end_line']) and (p['start_line'],p['end_line'])!=(q['start_line'],q['end_line']) for q in contained)]
            distinct=[]
            for candidate in sorted(leaves,key=lambda p:(int(p['start_line']),int(p['end_line']))):
                if not distinct or int(candidate['start_line'])>int(distinct[-1]['end_line']):distinct.append(candidate)
            if len(distinct)>=2:
                protected=row.get('unit_type') in ('narrative_work','poem_sequence','verse_drama','canto','part','sequence_member') or row.get('source_type')=='book_length_poem_or_sequence'
                actions.append(dict(type='review_sequence_or_narrative_unit_policy' if protected else 'review_multiple_HTML_work_blocks_in_one_observation',priority=1,
                    blocks=[dict(title=p['poem_title'],start=int(p['start_line']),end=int(p['end_line']),html_sha256=p['html_sha256']) for p in distinct]))
            for p in candidates:
                if title_key(p['poem_title'])!=title_key(row['poem_title']):continue
                a,b=int(p['start_line']),int(p['end_line'])
                if start==a and end<b:
                    actions.append(dict(type='review_end_before_complete_HTML_work',priority=1,expected_start=a,expected_end=b,html_sha256=p['html_sha256']))
                elif start<a<=end or start<=b<end:
                    actions.append(dict(type='review_extra_material_outside_HTML_work',priority=2,expected_start=a,expected_end=b,html_sha256=p['html_sha256']))
            if comparison['status']!='STRUCTURALLY_CORROBORATED' and not actions:
                actions.append(dict(type='inspect_HTML_text_or_heading_difference',priority=3))
            if comparison.get('text_quality_status') not in (None,'pass'):
                actions.append(dict(type='inspect_text_quality_flags',priority=2,flags=comparison.get('text_quality_flags')))
        if actions:
            issues.append(dict(**registry,priority=min(a['priority'] for a in actions),actions=actions))
    issues.sort(key=lambda r:(r['priority'],int(r['gutenberg_id']),r['original_start']))
    (out/'boundary_review_details.json').write_text(json.dumps(issues,indent=2,ensure_ascii=False)+'\n')
    with (out/'boundary_review_queue.csv').open('w',encoding='utf-8-sig',newline='') as f:
        fields=['priority','canonical_poem_id','gutenberg_id','poem_title','status','original_start','original_end','prepared_sha256','actions_json']
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
        for row in issues:writer.writerow({**{k:row[k] for k in fields if k!='actions_json'},'actions_json':json.dumps(row['actions'],ensure_ascii=False)})
    with (out/'source_boundary_registry.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(source_registry[0]));writer.writeheader();writer.writerows(source_registry)
    summary=dict(observations=len(rows),review_records=len(issues),action_counts=dict(Counter(a['type'] for r in issues for a in r['actions'])),
        input_sha256=sha256(input_csv.read_bytes()),comparison_sha256=sha256((audit_dir/'cross_format_evidence.json').read_bytes()),
        independent_human_reviews=0,warning='HTML blocks and proposed repairs are evidence for review; they are not new canonical works or human certification.')
    (out/'review_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    seal_artifacts(out)
    return summary
