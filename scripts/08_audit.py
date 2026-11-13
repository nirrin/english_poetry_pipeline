#!/usr/bin/env python3
"""Lightweight strict integrity checks for the two manifests and final poem views."""
import argparse, csv, sys
from collections import Counter
from pathlib import Path

csv.field_size_limit(sys.maxsize)

def load(path):
    with open(path,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def main():
    p=argparse.ArgumentParser();p.add_argument('--corpus-a',required=True)
    p.add_argument('--corpus-b',required=True)
    p.add_argument('--ready-a');p.add_argument('--ready-b');a=p.parse_args()
    A,B=load(a.corpus_a),load(a.corpus_b)
    a_ids=[x['pg_id'] for x in A]; b_ids=[x['pg_id'] for x in B]
    assert len(a_ids)==len(set(a_ids)), 'A duplicate IDs'
    assert len(b_ids)==len(set(b_ids)), 'B duplicate IDs'
    assert set(a_ids).issubset(b_ids),'A not a subset of B'
    print(f'Manifests: A {len(A)} books, B {len(B)} books; B has {len(set(b_ids)-set(a_ids))} additional sources')
    for corpus,filename in [('A',a.ready_a),('B',a.ready_b)]:
        if not filename:continue
        records=load(filename)
        cid=[x['canonical_poem_id'] for x in records]
        assert len(cid)==len(set(cid)),f'Canonical duplicates in ready {corpus}'
        unknown_years=[x.get('canonical_first_publication_year','') for x in records if
           not x.get('canonical_first_publication_year','').isdigit() or not 1798<=int(x.get('canonical_first_publication_year','0') or '0')<=1929]
        assert not unknown_years,f'Missing/out-of-range year in {corpus}'
        for x in records:
            assert x.get('extraction_verified','').lower()=='true'
            assert str(x.get('canonical_date_verified','')).lower()=='true'
            assert x.get('is_complete','').lower()=='true'
            assert str(x.get('is_translation','')).lower() in ('false','no','0')
        print(f'Ready {corpus}: {len(records)} unique eligible poem works; {len(set(x["poet"] for x in records))} poets')
    print('PASS: structural checks. Manual edition/segmentation/similarity audits are still required.')

if __name__=='__main__':main()
