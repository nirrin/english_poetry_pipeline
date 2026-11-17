#!/usr/bin/env python3
"""Rebuild provisional canonical identities, preserving an explicit legacy crosswalk.

Exact duplicates alone merge automatically. Fuzzy pairs remain pending. Neither
source-layout proposals nor inherited dates can make a candidate release-ready.
"""
import argparse,csv,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.corpus.integrity import sha256
from src.corpus.rebuild import read_csv,write_csv,compose_crosswalks
from src.run_registry import seal_artifacts


def rebuild_canonical(source_run,corpus_a,out,previous_crosswalk=None,decisions=None):
    source_run=Path(source_run);out=Path(out)
    # Validate the complete frozen reconciliation, not just its candidate file.
    for name,digest in json.loads((source_run/'artifact_hashes.json').read_text()).items():
        if sha256((source_run/name).read_bytes())!=digest:
            raise ValueError(f'Source rebuild artifact changed: {name}')
    out.mkdir(parents=True,exist_ok=False)
    root=Path(__file__).resolve().parents[1]
    code=[Path(__file__),root/'scripts/04_minhash_candidates.py',root/'scripts/05_canonicalize.py',root/'src/corpus/rebuild.py']
    snapshots={p:p.read_bytes() for p in code}
    previous_bytes=Path(previous_crosswalk).read_bytes() if previous_crosswalk else None
    inp=source_run/'candidate_occurrences.csv'
    decision_bytes=Path(decisions).read_bytes() if decisions else None
    if decisions:
        known={r['occurrence_id'] for r in read_csv(inp)}
        for choice in read_csv(decisions):
            if not {choice['occurrence_a'],choice['occurrence_b']}<=known:
                raise ValueError('Identity decision references an observation outside this source run')
    fuzzy=out/'fuzzy_candidates.csv'
    commands=[
        [sys.executable,str(root/'scripts/04_minhash_candidates.py'),'--poems',str(inp),'--out',str(fuzzy)],
        [sys.executable,str(root/'scripts/05_canonicalize.py'),'--poems',str(inp),'--corpus-a',str(corpus_a),
         '--registry',str(source_run/'identity_seed.csv'),'--fuzzy-candidates',str(fuzzy),'--outdir',str(out)]]
    if decisions:commands[-1].extend(['--decisions',str(decisions)])
    for index,command in enumerate(commands,1):
        with (out/f'stage_{index}.log').open('w') as log:
            subprocess.run(command,stdout=log,stderr=subprocess.STDOUT,check=True)
    assigned={r['occurrence_id']:r['canonical_poem_id'] for r in read_csv(out/'identity_registry.csv')}
    ledger=json.loads((source_run/'legacy_reconciliation.json').read_text())
    crosswalk=[]
    for old in ledger:
        targets=sorted({assigned[oid] for oid in old['replacement_occurrence_ids']})
        crosswalk.append(dict(**old,new_canonical_poem_ids=targets,
            identity_relation='retained' if targets==[old['legacy_canonical_poem_id']] else
                'source_reassembly_or_exact_deduplication' if targets else 'removed_from_candidate_corpus',
            historical_alias_authorized=False))
    (out/'legacy_canonical_crosswalk.json').write_text(json.dumps(crosswalk,indent=2,ensure_ascii=False)+'\n')
    if previous_bytes is not None:
        original_crosswalk=compose_crosswalks(json.loads(previous_bytes),crosswalk)
        (out/'original_legacy_canonical_crosswalk.json').write_text(json.dumps(original_crosswalk,indent=2,ensure_ascii=False)+'\n')
        (out/'previous_legacy_canonical_crosswalk.json').write_bytes(previous_bytes)
        if Path(previous_crosswalk).read_bytes()!=previous_bytes:
            raise RuntimeError('Previous identity crosswalk changed during the rebuild')
    occurrences=read_csv(out/'poem_occurrences_all.csv')
    # Export a source-supported review pool, never a certified analysis sample.
    supported=[r for r in occurrences if r['source_boundary_status']=='PASS' or r['source_comparison_status']=='STRUCTURALLY_CORROBORATED']
    write_csv(out/'source_supported_review_pool.csv',supported,['occurrence_id'])
    if any(str(r['ready_B']).lower()=='true' for r in occurrences):
        raise ValueError('Unreviewed rebuild unexpectedly generated analysis-ready observations')
    seeds={r['occurrence_id']:r['canonical_poem_id'] for r in read_csv(source_run/'identity_seed.csv')}
    redirects={r['old_canonical_id']:r['new_canonical_id'] for r in read_csv(out/'canonical_id_redirects.csv')}
    assert all(assigned[oid]==cid or redirects.get(cid)==assigned[oid] for oid,cid in seeds.items())
    evidence=out/'rebuild_code';evidence.mkdir()
    for path,data in snapshots.items():
        if path.read_bytes()!=data:raise RuntimeError('Canonical rebuild code changed during the run')
        (evidence/path.name).write_bytes(data)
    (out/'corpus_A_manifest.csv').write_bytes(Path(corpus_a).read_bytes())
    summary=dict(status='PROVISIONAL_CANONICAL_REBUILD',release_ready=False,
        corpus_snapshot_id='corpus-'+sha256(inp.read_bytes()),
        source_run=str(source_run.resolve()),source_artifacts_sha256=sha256((source_run/'artifact_hashes.json').read_bytes()),
        canonical_occurrences=len(occurrences),canonical_identities=len(set(assigned.values())),
        legacy_crosswalk_records=len(crosswalk),source_supported_review_occurrences=len(supported),
        pending_fuzzy_pairs=sum(r['decision']=='unresolved' for r in read_csv(out/'review_queue.csv')),
        preserved_identity_seeds=len(seeds),explicit_identity_redirects=len(redirects),analysis_ready=0,
        commands=commands,code_hashes={p.name:sha256(v) for p,v in snapshots.items()})
    if previous_bytes is not None:
        summary.update(original_legacy_crosswalk_records=len(original_crosswalk),previous_crosswalk_sha256=sha256(previous_bytes))
    if decision_bytes is not None:
        if Path(decisions).read_bytes()!=decision_bytes:
            raise RuntimeError('Source identity decisions changed during canonicalization')
        (out/'source_identity_decisions.csv').write_bytes(decision_bytes)
        summary['source_identity_decisions_sha256']=sha256(decision_bytes)
    (out/'canonical_rebuild_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    seal_artifacts(out)
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source-run',type=Path,required=True)
    p.add_argument('--corpus-a',type=Path,default=Path('manifests/corpus_A_canonical_100.csv'))
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--previous-crosswalk',type=Path)
    p.add_argument('--decisions',type=Path)
    a=p.parse_args();print(json.dumps(rebuild_canonical(a.source_run,a.corpus_a,a.out,a.previous_crosswalk,a.decisions),indent=2))
