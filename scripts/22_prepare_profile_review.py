#!/usr/bin/env python3
"""Export complete source-profile proposals and legacy relationships for review.

Never creates canonical IDs, publication dates, or human-verification claims.
"""
import argparse,csv,json,re,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.corpus.integrity import load_rules,source_span,sha256,region_type,completeness
from src.corpus.source_profiles import load_profiles,prepare_span,profile_identity
from src.quality_gate import clean_poem_text
from src.run_registry import seal_artifacts


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',required=True,type=Path)
    p.add_argument('--bodies',type=Path,default=Path('data/prepared/bodies'))
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--rule-group',default='review15')
    a=p.parse_args();csv.field_size_limit(sys.maxsize)
    a.out.mkdir(parents=True,exist_ok=False)
    with a.input.open(encoding='utf-8-sig') as f:old=list(csv.DictReader(f))
    rules=load_rules();profiles=load_profiles();selected={}
    for gid,profile in profiles.items():
        for w in profile['proposed_works']:selected[(gid,w['start'],w['end'])]=dict(w)
    for gid,rule in rules.items():
        if rule.get('fixture_group')!=a.rule_group:continue
        for w in rule['works']:selected[(gid,w['start'],w['end'])]=dict(w)
    candidates=[];relations=[]
    for (gid,start,end),w in sorted(selected.items(),key=lambda item:(int(item[0][0]),item[0][1])):
        span=source_span(a.bodies/f'pg{gid}.txt',start,end)
        content,transform,profile_id=prepare_span(span['source_text'],gid,start,end,span['prepared_sha256'])
        content=re.sub(r'\[Illustration(?::[^\]]*)?\]','',content,flags=re.I).strip('\n')
        content=re.sub(r'\n{3,}','\n\n',clean_poem_text(content))
        identifier='SP-'+sha256(f'{gid}:{span["prepared_sha256"]}:{start}:{end}'.encode())[:20]
        candidates.append(dict(source_unit_proposal_id=identifier,pg_id=gid,poem_title=w['title'],start_line=start,end_line=end,
            prepared_sha256=span['prepared_sha256'],source_span_sha256=span['source_span_sha256'],
            text_transform=transform,source_profile_id=profile_id,model_text_sha256=sha256(content.encode()),
            source_boundary_status=completeness(gid,w['title'],start,end,span['prepared_sha256'])['status'],
            boundary_verified='false',is_complete='false',date_verified='false',first_publication_year='',reviewer='',
            unit_type=w.get('unit_type','independent_poem'),completeness_note=w.get('completeness_note',''),
            source_text=span['source_text'],poem_text=content))
    gids={c['pg_id'] for c in candidates}
    for row in old:
        gid=row['gutenberg_id']
        if gid not in gids:continue
        start,end=int(row['start_line']),int(row['end_line'])
        hits=[c for c in candidates if c['pg_id']==gid and start<=c['end_line'] and end>=c['start_line']]
        kind=region_type(gid,start,end,row['prepared_sha256'])
        if not hits and kind=='unknown':continue
        relations.append(dict(canonical_poem_id=row['canonical_poem_id'],old_title=row['poem_title'],gutenberg_id=gid,
            old_start=start,old_end=end,source_region_type=kind,
            proposed_unit_ids=[c['source_unit_proposal_id'] for c in hits],
            relationship='crosses_multiple_proposed_units' if len(hits)>1 else 'overlaps_one_proposed_unit' if hits else 'outside_proposed_poems_source_region',
            human_verified=False))
    with (a.out/'complete_source_proposals.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(candidates[0]));writer.writeheader();writer.writerows(candidates)
    (a.out/'legacy_to_proposed_units.json').write_text(json.dumps(relations,indent=2,ensure_ascii=False)+'\n')
    variants=[]
    for gid,rule in rules.items():
        if rule.get('fixture_group')!=a.rule_group:continue
        for v in rule.get('variants',[]):
            span=source_span(a.bodies/f'pg{gid}.txt',v['start'],v['end'])
            variants.append(dict(gutenberg_id=gid,**v,**span,analysis_role='linked_variant_not_independent_work',human_verified=False))
    (a.out/'linked_textual_variants.json').write_text(json.dumps(variants,indent=2,ensure_ascii=False)+'\n')
    summary=dict(proposed_units=len(candidates),related_legacy_observations=len(relations),linked_variants=len(variants),
        source_checked_boundaries=sum(c['source_boundary_status']=='PASS' for c in candidates),
        human_verified=0,canonical_ids_created=0,dates_certified=0,
        input_sha256=sha256(a.input.read_bytes()),instruction='Review complete source/model texts and identity relationships before rebuilding canonical data. No automatic verification flags are set.')
    (a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    seal_artifacts(a.out);print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
