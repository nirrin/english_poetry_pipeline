#!/usr/bin/env python3
"""Apply checked source repairs and layout proposals without certifying a release."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.corpus.rebuild import rebuild_candidates

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,required=True)
    p.add_argument('--audit',type=Path,required=True)
    p.add_argument('--bodies',type=Path,default=Path('data/prepared/bodies'))
    p.add_argument('--manifest',type=Path,default=Path('manifests/corpus_B_broad_150.csv'))
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(rebuild_candidates(a.input,a.bodies,a.audit,a.manifest,a.out),indent=2))
