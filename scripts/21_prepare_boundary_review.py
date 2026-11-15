#!/usr/bin/env python3
"""Prioritize frozen source verification results for repairs and unit-policy review."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.corpus.review_queue import prepare_review_queue
p=argparse.ArgumentParser()
p.add_argument('--input',type=Path,required=True)
p.add_argument('--audit',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
if __name__=='__main__':
    a=p.parse_args();print(json.dumps(prepare_review_queue(a.input,a.audit,a.out),indent=2))
