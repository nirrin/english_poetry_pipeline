#!/usr/bin/env python3
"""Prepare unjudged challenge cases and motif-matched control candidates.

Selection heuristics create a review queue, never reference judgments or admission.
The reviewed historical cohort is useful for challenges but cannot be its own
independent held-out admission set.
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.corpus.integrity import source_span, audit_observation, sha256
from src.relational_evidence import SEA_PROPOSITIONS
from src.run_registry import content_id,seal_artifacts


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--input',required=True,type=Path)
    p.add_argument('--bodies',type=Path,default=Path('data/prepared/bodies'))
    p.add_argument('--out',required=True,type=Path)
    a=p.parse_args();csv.field_size_limit(sys.maxsize)
    with a.input.open(encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
    selected={}
    challenges=['summer streams','lines composed in a wood','dover beach','the fish','how lucy backslid',
                "spellin",'incident','the vanishing red']
    for row in rows:
        title=row.get('poem_title','').casefold()
        if any(c in title for c in challenges): selected[row['canonical_poem_id']]=(row,'review13_challenge')
    patterns=['Sea-Faring Reverie','Medieval Revival','Folkloric Whimsy','Dialect Balladry & Vernacular Verse','Celtic Twilight']
    for pattern in patterns:
        ranked=sorted(rows,key=lambda r:json.loads(r['all_macro_scores_json']).get(pattern,0),reverse=True)
        for row in ranked[:8]:selected.setdefault(row['canonical_poem_id'],(row,'high_score_label_challenge:'+pattern))
    # Candidate water controls: shared imagery, similar length/period, distinct work.
    water=re.compile(r'\b(?:sea|river|ocean|shore|water|stream|waves?|tide)\b',re.I)
    for row,role in list(selected.values()):
        if not water.search(row['poem_text']):continue
        size=len(row['poem_text'].split());year=int(row.get('first_publication_year') or 1900)
        candidates=[r for r in rows if r['canonical_poem_id'] not in selected and water.search(r['poem_text'])]
        if candidates:
            def distance(r):
                return abs(len(r['poem_text'].split())-size)/max(1,size)+abs(int(r.get('first_publication_year') or year)-year)/30
            candidate=min(candidates,key=distance)
            selected[candidate['canonical_poem_id']]=(candidate,'motif_matched_candidate:'+row['canonical_poem_id'])
    a.out.mkdir(parents=True,exist_ok=False);queue=[]
    for row,role in selected.values():
        audit=audit_observation(row,a.bodies)
        queue.append(dict(poem_id=row['canonical_poem_id'],title=row['poem_title'],author=row.get('author',row.get('poet')),
            role=role,cohort_use='challenge_only_not_independent_heldout',
            text=row['poem_text'],text_sha256=sha256(row['poem_text'].encode()),
            source_observation=row,source_audit=audit,
            judgments={k:dict(reference='',prediction='',reviewer='',predictor='',independent_reviewed=False,
                relationship_rationale='',evidence=[]) for k in SEA_PROPOSITIONS}))
    (a.out/'challenge_review_queue.json').write_text(json.dumps(queue,indent=2,ensure_ascii=False)+'\n')
    (a.out/'review_scope.json').write_text(json.dumps(dict(count=len(queue),input_sha256=sha256(a.input.read_bytes()),
        independent_evaluation=False,admission_allowed=False,
        reason='Existing discovery observations; source defects must be repaired and judgments independently reviewed. Select a disjoint new evaluation cohort for admission.'),indent=2)+'\n')
    seal_artifacts(a.out)
    print(f'Prepared {len(queue)} unjudged challenge/control candidates')

if __name__=='__main__':main()
