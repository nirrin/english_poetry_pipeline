"""Immutable content identities and isolated research artifacts."""
from __future__ import annotations
import dataclasses
import hashlib
import importlib.metadata
import json
from pathlib import Path
import subprocess
import shutil
import numpy as np


def canonical(value):
    if dataclasses.is_dataclass(value):
        return canonical(dataclasses.asdict(value))
    if isinstance(value,dict):
        return {str(k):canonical(v) for k,v in sorted(value.items(),key=lambda kv:str(kv[0]))}
    if isinstance(value,(list,tuple)):
        return [canonical(v) for v in value]
    if isinstance(value,np.ndarray):
        return dict(shape=list(value.shape),dtype=str(value.dtype),sha256=hashlib.sha256(value.tobytes()).hexdigest())
    if isinstance(value,np.generic):
        return canonical(value.item())
    if isinstance(value,float) and not np.isfinite(value):
        return None
    if isinstance(value,Path):
        return str(value)
    return value


def content_id(value):
    return hashlib.sha256(json.dumps(canonical(value),sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def taxonomy_snapshot(taxonomy, discovery, admission):
    def without_identity(value):
        if isinstance(value,dict):
            return {k:without_identity(v) for k,v in value.items() if k not in ('taxonomy_version','taxonomy_revision','run_id')}
        if isinstance(value,list):
            return [without_identity(v) for v in value]
        return value
    return without_identity(canonical(dict(pillars=taxonomy.macro_pillars,facet_to_macro=taxonomy.facet_to_macro,
        facet_titles=taxonomy.facet_titles,facet_centroids=discovery.centroids,
        memberships=discovery.doc_assignments,admission=admission.to_dict('records'))))


def write_manifest(out: Path, config, input_records, taxonomy, discovery, admission, thresholds):
    snapshot=taxonomy_snapshot(taxonomy,discovery,admission)
    corpus_id=content_id(input_records);embedding_id=content_id(dict(corpus=corpus_id,model=config.embedding_model,
        config=canonical(config),embeddings=discovery.embeddings))
    clustering_id=content_id(dict(embedding_id=embedding_id,assignments=discovery.doc_assignments,centroids=discovery.centroids))
    labeling_id=content_id(dict(clustering_id=clustering_id,labels=taxonomy.facet_titles,pillars=snapshot['pillars']))
    scoring_id=content_id(dict(config=canonical(config),thresholds=thresholds))
    taxonomy_id=content_id(snapshot)
    versions={}
    for name in ('numpy','pandas','scikit-learn','torch','sentence-transformers','transformers','bertopic','umap-learn','hdbscan','openai'):
        try: versions[name]=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError: versions[name]=None
    git=subprocess.run(['git','rev-parse','HEAD'],capture_output=True,text=True,check=False)
    safe_config=canonical(config)
    safe_config.pop("llm_api_key",None)
    root=Path(__file__).resolve().parents[1]
    code_files={}
    for folder in ('src','poetry_pipeline','scripts'):
        for source in sorted(p for p in (root/folder).rglob('*') if p.is_file() and p.suffix in ('.py','.json')):
            relative=source.relative_to(root)
            code_files[str(relative)]=hashlib.sha256(source.read_bytes()).hexdigest()
            target=out/'code'/relative;target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source,target)
    from src.corpus.integrity import resolve_source
    frozen_sources=[]
    for gid in sorted({str(r.get('gutenberg_id',r.get('pg_id',''))) for r in input_records}):
        if not gid: continue
        source=resolve_source(Path(config.bodies_dir),gid)
        if source.exists():
            data=source.read_bytes();digest=hashlib.sha256(data).hexdigest()
            target=out/'sources'/f'{digest}.txt';target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
            frozen_sources.append(dict(gutenberg_id=gid,prepared_sha256=digest,path=f'sources/{digest}.txt'))
    (out/'source_manifest.json').write_text(json.dumps(frozen_sources,indent=2)+'\n')
    manifest=dict(code_snapshot_id=content_id(code_files),code_files=code_files,corpus_snapshot_id=corpus_id,embedding_run_id=embedding_id,clustering_run_id=clustering_id,
        labeling_run_id=labeling_id,scoring_configuration_id=scoring_id,taxonomy_revision=taxonomy_id,
        software_version=config.version,configuration=safe_config,packages=versions,git_commit=git.stdout.strip(),
        input_records=canonical(input_records),publication_status='exploratory')
    manifest['run_id']=content_id(manifest)
    (out/'taxonomy.json').write_text(json.dumps(snapshot,indent=2)+'\n')
    (out/'run_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return manifest


def seal_artifacts(out: Path):
    hashes={str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob('*'))
            if p.is_file() and p.name!='artifact_hashes.json'}
    (out/'artifact_hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
