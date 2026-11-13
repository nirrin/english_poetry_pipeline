"""Synthetic integration check; does not require internet or datasketch.

Run from repository root: python tests/run_smoke.py
All test poems are invented, not real texts or historical records.
"""
from pathlib import Path
import csv, subprocess, sys, tempfile

ROOT=Path(__file__).resolve().parents[1]
SCRIPTS=ROOT/'scripts'

def cmd(*args):
    subprocess.run([sys.executable,*map(str,args)],check=True,cwd=ROOT)

def read(p):
    with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

with tempfile.TemporaryDirectory(prefix='poetry-smoke-') as t:
    t=Path(t)
    cmd(SCRIPTS/'02_prepare.py','--raw',ROOT/'tests/raw','--out',t/'prepared')
    cmd(SCRIPTS/'02b_draft_spans.py','--prepared',t/'prepared','--manifest',ROOT/'tests/toy_A.csv','--out',t/'draft.csv')
    assert all(r['boundary_verified']=='false' for r in read(t/'draft.csv'))
    cmd(SCRIPTS/'03_extract.py','--bodies',t/'prepared/bodies','--spans',ROOT/'tests/toy_spans.csv','--out',t/'extracted.csv')
    assert len(read(t/'extracted.csv'))==4
    cmd(SCRIPTS/'05_canonicalize.py','--poems',t/'extracted.csv', '--corpus-a',ROOT/'tests/toy_A.csv','--outdir',t/'canonical')
    assert len(read(t/'canonical/analysis_ready_A.csv'))==2
    assert len(read(t/'canonical/analysis_ready_B.csv'))==3
    cmd(SCRIPTS/'06_sample.py','--ready',t/'canonical/analysis_ready_B.csv','--outdir',t/'sample','--n','5')
    assert len(read(t/'sample/sample_3.csv'))==3
    cmd(SCRIPTS/'08_audit.py','--corpus-a',ROOT/'manifests/corpus_A_canonical_100.csv',
        '--corpus-b',ROOT/'manifests/corpus_B_broad_150.csv',
        '--ready-a',t/'canonical/analysis_ready_A.csv','--ready-b',t/'canonical/analysis_ready_B.csv')
    print('PASS: synthetic poem boundary extraction, exact dedup, 100/150 manifests, sampling, QA.')
