"""Offline regressions for source evidence and fail-closed research gates."""
import importlib
import json
from pathlib import Path
import numpy as np
import pytest
from src.corpus.integrity import source_span, completeness, audit_observation, sha256
from src.dates import resolve_poem_date
from src.embedding import split_chunks
from src.relational_evidence import evaluate_dossier
from src.run_registry import content_id

ROOT=Path(__file__).resolve().parents[1]


def test_missing_dates_and_conflicts_are_preserved():
    assert resolve_poem_date('Unknown','Unknown','0','')[0]==''
    year,confidence,evidence=resolve_poem_date('Matthew Arnold','Dover Beach','13364','1800')
    assert int(year)>1800 and confidence=='low' and 'date_conflict' in evidence


def test_exact_source_reconstruction_and_unknown_completeness(tmp_path):
    source=tmp_path/'pg1.txt';source.write_text('Title\n\nVerse here\nMore verse\n')
    span=source_span(source,1,4)
    row=dict(pg_id='1',start_line=1,end_line=4,poem_title='Title',poem_text=span['source_text'],
        prepared_sha256=span['prepared_sha256'],text_transform='identity_v1',boundary_verified='true',is_complete='true')
    assert audit_observation(row,tmp_path)['status']=='INSUFFICIENT_DATA'
    row.update(verification_method='independent_source_review',reviewer='reviewer',boundary_evidence='Source next heading checked')
    assert audit_observation(row,tmp_path)['status']=='PASS'
    row['poem_text']='Changed'
    assert audit_observation(row,tmp_path)['status']=='ERROR'


def test_chunk_offsets_budget_and_overlap():
    class Tokenizer:
        def num_special_tokens_to_add(self,pair=False): return 2
        def __call__(self,text,**kwargs):
            return {'offset_mapping':[(i,i+1) for i,c in enumerate(text) if not c.isspace()]}
    text='abcdef ghijk\n\nlmnopqrstuv'
    chunks=split_chunks(text,Tokenizer(),8,2,10)
    assert chunks[0].start==0 and chunks[-1].end==len(text)
    assert all(c.text==text[c.start:c.end] and len(c.text.replace(' ','').replace('\n',''))<=8 for c in chunks)
    assert all(a.end>=b.start for a,b in zip(chunks,chunks[1:]))
    with pytest.raises(ValueError): split_chunks(text,None,8,8)


def test_no_reference_no_admission():
    assert evaluate_dossier({})['admission_allowed'] is False


def dossier(tmp_path):
    protocol=dict(min_cases=1,min_controls=1,min_precision=.8,min_recall=.8,min_specificity=.8,
        calibration_ids=['calibration'],calibration_work_groups=['training'],frozen_at='2026-11-15',
        propositions={'M1':'Water motif','T1':'Water leads to contemplation'},target_propositions=['T1'])
    observations=[]
    for i,reference in enumerate(['supported','contradicted']):
        text='The water invites reflection.' if i==0 else 'The water fills the bucket.'
        judgment=lambda status:dict(reference=status,prediction=status,reviewer='independent reader',predictor='model',independent_reviewed=True,
            relationship_rationale='Checked the relation in this invented test example',evidence=[dict(start=0,end=len(text),quote=text)])
        source=tmp_path/f'pg{i+1}.txt';source.write_text(text+'\n')
        span=source_span(source,1,1)
        source_row=dict(pg_id=str(i+1),start_line=1,end_line=1,poem_title=f'Invented {i}',poem_text=text,
            prepared_sha256=span['prepared_sha256'],text_transform='identity_v1',boundary_verified='true',is_complete='true',
            verification_method='independent_source_review',reviewer='synthetic reader',boundary_evidence='Invented fixture entire work')
        observations.append(dict(source_observation=source_row,poem_id=f'P{i}' ,work_group=f'W{i}',split='held_out',text=text,text_sha256=sha256(text.encode()),
            prepared_sha256=span['prepared_sha256'],source_span_sha256=span['source_span_sha256'],source_integrity_status='PASS',match_group='pair1',control_type='case' if i==0 else 'motif_matched',
            judgments={'M1':judgment('supported'),'T1':judgment(reference)}))
    return dict(protocol=protocol,protocol_sha256=sha256(json.dumps(protocol,sort_keys=True,separators=(',',':')).encode()),observations=observations)


def test_motif_does_not_prove_relation_and_offsets_are_enforced(tmp_path):
    data=dossier(tmp_path);assert evaluate_dossier(data,bodies_dir=tmp_path)['admission_allowed']
    data['observations'][1]['judgments']['T1']['prediction']='supported'
    result=evaluate_dossier(data,bodies_dir=tmp_path)
    assert result['status']=='FAIL' and result['metrics']['T1']['contrastive_specificity']==0
    data['observations'][0]['judgments']['T1']['evidence'][0]['end']=2
    assert evaluate_dossier(data,bodies_dir=tmp_path)['status']=='ERROR'


def test_independent_review_and_protocol_identity_required(tmp_path):
    data=dossier(tmp_path);data['observations'][0]['judgments']['T1']['reviewer']='model'
    assert evaluate_dossier(data,bodies_dir=tmp_path)['status']=='ERROR'
    data=dossier(tmp_path);data['protocol']['min_precision']=0
    assert evaluate_dossier(data,bodies_dir=tmp_path)['status']=='ERROR'


@pytest.mark.corpus
def test_review13_complete_works_and_six_nonpoems():
    parser=importlib.import_module('scripts.02c_parse_and_segment')
    rules=json.loads((ROOT/'manifests/integrity/review13_sources.json').read_text())
    for gid,rule in rules.items():
        path=ROOT/f'data/prepared/bodies/pg{gid}.txt'
        if not path.exists(): pytest.skip('Local frozen Gutenberg sources required')
        lines=path.read_text().splitlines();spans=parser.parse_book_lines(lines,{'pg_id':gid})
        for work in rule['works']:
            assert (work['start'],work['end'],work['title']) in spans
            span=source_span(path,work['start'],work['end'])
            assert span['source_text'].rstrip().endswith(work['ending'])
            import re
            group=rule.get('fixture_group','review13' if gid in ('13364','62833') else 'review14')
            suffix=re.sub(r'[^a-z0-9]+','_',work['title'].lower()).strip('_') if len(rule['works'])>1 else 'work'
            fixture=ROOT/f'tests/fixtures/{group}'/work.get('fixture_name',f'pg{gid}_{suffix}.txt')
            assert span['source_text']==fixture.read_text().rstrip('\n')
            assert completeness(gid,work['title'],work['start'],work['end']-1,span['prepared_sha256'])['status']=='FAIL'
        for region in rule['regions']:
            assert not any(a<=region['end'] and b>=region['start'] for a,b,t in spans)
        assert spans, f'Region filter removed every legitimate poem in {gid}'


def test_validation_missing_refits_does_not_pass():
    from src.automatic_validation import AutomatedValidationEngine
    engine=AutomatedValidationEngine()
    with pytest.raises(ValueError,match='Independent discovery'):
        engine.evaluate_stability(np.eye(3))
    # Every alternate seed contributes, not just the first favorable seed.
    mean,rate=engine.evaluate_stability(np.eye(3),[np.eye(3),-np.eye(3)])
    assert mean<.85 and rate<.85


def test_validation_error_and_population_scope(tmp_path):
    import pandas as pd
    from src.automatic_validation import AutomatedValidationEngine
    df=pd.DataFrame({'poem_text':['same poem']*6,'author':['A','B','C','A','B','C']})
    scores=np.array([[.9,.1],[.1,.9],[.9,.1],[.1,.9],[.9,.1],[.1,.9]])
    def broken(texts): raise RuntimeError('embedding failure')
    report=tmp_path/'validation.md'
    metrics=AutomatedValidationEngine().run_full_validation(df,np.ones((6,2)),scores,np.eye(2),[['sea'],['war']],None,
        np.zeros((1,2)),[.6,.6],out_report=report,score_texts=broken)
    assert metrics.seed_stability_status=='INSUFFICIENT_DATA'
    assert metrics.held_out_status=='INSUFFICIENT_DATA'
    assert metrics.perturbation_status=='ERROR'
    assert metrics.overall_verdict=='NOT VALIDATED'
    text=report.read_text()
    assert 'confident active multi-label' in text and 'every pillar passes' in text
    assert 'embedding failure' in text


def test_taxonomy_identity_changes_on_admission_or_membership():
    from src.hierarchy import MacroPillar,TwoTierTaxonomy
    from src.discovery import DiscoveryResult
    from src.run_registry import taxonomy_snapshot
    import pandas as pd
    from types import SimpleNamespace
    pillar=MacroPillar(0,[1],['sea'],np.array([1.,0.]),title='Water',cluster_type='subject_motif')
    tax=TwoTierTaxonomy({0:pillar},{1:0})
    discovery=SimpleNamespace(centroids={1:np.array([1.,0.])},doc_assignments=[1])
    admission=pd.DataFrame([{'pillar_id':0,'admission_decision':'provisional_subject_motif'}])
    first=content_id(taxonomy_snapshot(tax,discovery,admission))
    assert first==content_id(taxonomy_snapshot(tax,discovery,admission))
    pillar.title='Water and longing'
    assert first!=content_id(taxonomy_snapshot(tax,discovery,admission))
    pillar.title='Water';admission.loc[0,'admission_decision']='admitted_subject_motif'
    assert first!=content_id(taxonomy_snapshot(tax,discovery,admission))


def test_pipeline_source_gate_stops_before_loading_models(tmp_path,monkeypatch):
    from src.pipeline import TwoTierReflectivePipeline
    import pandas as pd
    pipeline=TwoTierReflectivePipeline()
    monkeypatch.setattr(pipeline.discovery_engine,'_get_embedder',lambda:pytest.fail('model must not load'))
    data=pd.DataFrame([dict(canonical_poem_id='P1',poet='Unknown',poem_title='Unreviewed',poem_text='Wind over meadow\nWind over water\nThe wind goes on')])
    with pytest.raises(ValueError,match='eligible poems'):
        pipeline.run(data,use_llm=False,output_dir=tmp_path/'run')
    status=json.loads((tmp_path/'run/run_status.json').read_text())
    assert status['status']=='INSUFFICIENT_DATA'
    with pytest.raises(FileExistsError): pipeline.run(data,output_dir=tmp_path/'run')


def test_configuration_adaptation_preserves_non_size_settings():
    from src.config import PipelineConfig
    cfg=PipelineConfig(full_corpus_size=123,require_source_provenance=False,embedding_revision='snapshot')
    adapted=cfg.adapt_for_sample_size(30)
    assert adapted.full_corpus_size==123 and not adapted.require_source_provenance and adapted.embedding_revision=='snapshot'


def test_embedding_cache_rejects_changed_order_and_corruption(tmp_path):
    from types import SimpleNamespace
    from src.discovery import TopicDiscoveryEngine
    from src.config import PipelineConfig
    class Tokenizer:
        def num_special_tokens_to_add(self,pair=False): return 2
        def __call__(self,text,**kwargs):
            import re
            return {'offset_mapping':[m.span() for m in re.finditer(r'\S+',text)]}
    class Embedder:
        tokenizer=Tokenizer();max_seq_length=12
        calls=0
        def __getitem__(self,index): return SimpleNamespace(auto_model=SimpleNamespace(config=SimpleNamespace(_commit_hash='test-revision')))
        def get_sentence_embedding_dimension(self): return 3
        def encode(self,docs,**kwargs):
            self.calls+=1
            rows=np.array([[len(t),sum(map(ord,t))%17+1,t.count('a')+1] for t in docs],dtype=np.float32)
            return rows/np.linalg.norm(rows,axis=1,keepdims=True)
    engine=TopicDiscoveryEngine(PipelineConfig(chunk_max_tokens=8,chunk_overlap=2))
    embedder=Embedder();engine._embedder=embedder
    cache=tmp_path/'vectors.npy';texts=['water and waves','grass and trees']
    first=engine.compute_embeddings(texts,cache);calls=embedder.calls
    assert np.array_equal(engine.compute_embeddings(texts,cache),first) and embedder.calls==calls
    engine.compute_embeddings(texts[::-1],cache)
    assert embedder.calls==calls+1
    cache.write_bytes(b'not an array')
    # Malformed files must not be accepted as compatible arrays.
    with pytest.raises(ValueError): engine.compute_embeddings(texts[::-1],cache)
    mean=engine.chunk_mean_.copy();engine.compute_embeddings(['novel heldout poem'],fit=False)
    assert np.array_equal(mean,engine.chunk_mean_)


def test_chunk_scoring_reuses_encoded_chunks_and_offsets():
    from src.chunk_scoring import ChunkThematicScorer
    class NoEncode:
        max_seq_length=20
        def encode(self,*args,**kwargs): pytest.fail('cached chunks must be reused')
    texts=['one two three four five six seven eight']
    scorer=ChunkThematicScorer(NoEncode(),4,1,chunk_mean=np.zeros((1,2)),encoded_chunks=np.array([[1.,0.],[0.,1.],[1.,0.]]))
    result=scorer.score_chunks_and_aggregate(texts,['P'],np.array([[1.,1.]]),np.eye(2),['A','B'],np.zeros((1,2)))
    for row in result.chunk_evidence_df.to_dict('records'):
        assert texts[0][row['start_char']:row['end_char']]==row['chunk_text']


def test_historical_estimands_and_date_exclusions():
    from src.historical import historical_summary
    import pandas as pd
    frame=pd.DataFrame([dict(author='A',gutenberg_id='1',first_publication_year=1820,date_verified=True,
        all_macro_scores_by_id_json='{"0":0.8}',sampling_weight=1,design_weights_valid_for_full_frame=True),
        dict(author='B',gutenberg_id='2',first_publication_year=1820,date_verified=True,
        all_macro_scores_by_id_json='{"0":0.1}',sampling_weight=3,design_weights_valid_for_full_frame=True),
        dict(author='C',gutenberg_id='3',first_publication_year=1900,date_verified=False,
        all_macro_scores_by_id_json='{"0":0.9}',sampling_weight=1,design_weights_valid_for_full_frame=True)])
    trend,scope=historical_summary(frame,[.5],admitted_ids=[0],bootstrap_replicates=20)
    row=trend.iloc[0]
    assert row.raw_sample_prevalence==.5 and row.weighted_frame_prevalence==.25
    assert row.n_authors==2 and row.n_sources==2 and scope['excluded_uncertain_dates']==1
    frame['design_weights_valid_for_full_frame']=False
    trend,_=historical_summary(frame,[.5],bootstrap_replicates=20)
    assert np.isnan(trend.iloc[0].weighted_frame_prevalence)


def test_frozen_source_archive_reconstructs_without_live_body(tmp_path):
    from src.corpus.integrity import resolve_source
    text='A frozen source\n';digest=sha256(text.encode())
    (tmp_path/'sources').mkdir();(tmp_path/f'sources/{digest}.txt').write_text(text)
    (tmp_path/'source_manifest.json').write_text(json.dumps([dict(gutenberg_id='1',prepared_sha256=digest,path=f'sources/{digest}.txt')]))
    assert resolve_source(tmp_path,'1').read_text()==text
    (tmp_path/f'sources/{digest}.txt').write_text('changed')
    with pytest.raises(ValueError,match='hash mismatch'): resolve_source(tmp_path,'1')


def test_provenance_migration_never_invents_review(tmp_path):
    import csv
    from src.corpus.migration import migrate_legacy
    bodies=tmp_path/'bodies';bodies.mkdir()
    text='A Song\n\nThe wind goes on\nAcross the summer meadow\nAnd down to the sea'
    (bodies/'pg1.txt').write_text(text+'\n')
    inp=tmp_path/'legacy.csv'
    row=dict(canonical_poem_id='P1',occurrence_id='old',gutenberg_id='1',poem_title='A Song',
             poem_text=text,start_line=1,end_line=5,is_complete='true',date_verified='true',ready_B='true')
    with inp.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(row));writer.writeheader();writer.writerow(row)
    report=migrate_legacy(inp,bodies,tmp_path/'migration')
    assert report['reconstructed_candidates']==1 and not report['unmatched_texts']
    with (tmp_path/'migration/reconstructed_review_candidates.csv').open(encoding='utf-8-sig') as f: candidate=next(csv.DictReader(f))
    assert candidate['is_complete']=='false' and candidate['ready_B']=='false' and candidate['date_verified']=='false'
    assert candidate['verification_method']=='legacy_review_claim'
    assert audit_observation(candidate,bodies)['status']=='INSUFFICIENT_DATA'
    assert audit_observation(candidate,bodies)['reconstruction_status']=='PASS'


def test_packaged_integrity_rules_match_documented_manifest():
    from src.corpus.integrity import RULES
    manifest_path = ROOT / 'manifests/integrity/review13_sources.json'
    assert manifest_path.is_symlink()
    assert json.loads(RULES.read_text()) == json.loads(manifest_path.read_text())


def test_isolated_pipeline_without_chunk_scoring_and_immutable_revision(tmp_path,monkeypatch):
    from src.pipeline import TwoTierReflectivePipeline
    from src.config import PipelineConfig
    from src.discovery import DiscoveryResult
    from src.run_registry import taxonomy_snapshot
    import pandas as pd
    vectors=np.array([[1.,0.] if i%2==0 else [0.,1.] for i in range(12)],dtype=np.float32)
    data=pd.DataFrame([dict(canonical_poem_id=f'P{i}',poem_title=f'Invented lyric {i}',author=f'Poet {i%4}',
        poem_text=f'Wind over the meadow {i}\nThe waves rise to the shore\nDreams pass into the night',
        first_publication_year=1820,source_edition_year=1820,decade=1820) for i in range(12)])
    discovered=DiscoveryResult([0,1],{0:6,1:6},[i%2 for i in range(12)],[i%2 for i in range(12)],[False]*12,
        {0:['wind','meadow'],1:['waves','shore']},{0:vectors[0],1:vectors[1]},vectors,['wind','waves'],None)
    config=PipelineConfig(require_source_provenance=False,use_chunk_thematic_scoring=False,
        run_residual_discovery=False,run_automated_validation=False)
    pipeline=TwoTierReflectivePipeline(config)
    monkeypatch.setattr(pipeline.discovery_engine,'_get_embedder',lambda:pytest.fail('chunk-disabled path must not load a model'))
    monkeypatch.setattr(pipeline.discovery_engine,'discover_facets',lambda *args,**kwargs:discovered)
    output=pipeline.run(data,embeddings=vectors,use_llm=False,output_dir=tmp_path/'run')
    manifest=json.loads((tmp_path/'run/run_manifest.json').read_text())
    revision=manifest['taxonomy_revision']
    assert set(output.assignments_df.taxonomy_revision)=={revision}
    assert content_id(taxonomy_snapshot(output.taxonomy,output.discovery,output.thematic_admission_df))==revision
    assert all(p.evidence_dossier['taxonomy_revision']==revision for p in output.taxonomy.macro_pillars.values())
    assert 'llm_api_key' not in manifest['configuration']
    assert 'src/corpus/book_profiles.json' in manifest['code_files']
    assert (tmp_path/'run/code/src/corpus/book_profiles.json').exists()
    assert (tmp_path/'run/fitted_arrays.npz').exists() and (tmp_path/'run/artifact_hashes.json').exists()
    assert output.chunk_evidence_df.empty
    assert not (tmp_path/'topics').exists() and not (tmp_path/'quality').exists()
    with pytest.raises(FileExistsError): pipeline.run(data,embeddings=vectors,use_llm=False,output_dir=tmp_path/'run')


def test_independent_experiment_does_not_fit_on_calibration_or_evaluation(monkeypatch):
    import pandas as pd
    import src.experiments as experiment
    from src.config import PipelineConfig
    from src.discovery import DiscoveryResult
    from src.embedding import normalize
    from types import SimpleNamespace
    fits=[]
    class FakeEngine:
        def __init__(self,config): self.config=config
        def _get_embedder(self): return SimpleNamespace(max_seq_length=256)
        def compute_embeddings(self,docs,fit=True):
            indices=[int(t.split()[1]) for t in docs]
            raw=np.array([[1.,(i%2)*2.,(i%3)*.2,.1] for i in indices],dtype=np.float32)
            if fit:
                fits.append(set(indices));self.chunk_mean_=raw.mean(axis=0,keepdims=True)
            values=normalize(raw-self.chunk_mean_);self.encoded_chunks_=values
            return values
        def discover_facets(self,docs,embeddings):
            groups=[int(t.split()[1])%2 for t in docs]
            centers={k:normalize(embeddings[np.array(groups)==k].mean(axis=0)) for k in (0,1)}
            return DiscoveryResult([0,1],{k:groups.count(k) for k in (0,1)},groups,groups,[False]*len(docs),
                {0:['river','water'],1:['war','battle']},centers,embeddings,['river','war'],None)
    monkeypatch.setattr(experiment,'TopicDiscoveryEngine',FakeEngine)
    from src.quality_gate import CorpusQualityGate
    monkeypatch.setattr(CorpusQualityGate,'audit_dataframe',lambda self,df:pd.DataFrame({'status':['pass']*len(df)}))
    frame=pd.DataFrame([dict(canonical_poem_id=f'P{i}',author=f'Author{i//4}',
        poem_text=f'Lyric {i} river water night' if i%2==0 else f'Lyric {i} war battle morning') for i in range(40)])
    result=experiment.independent_experiment(frame,PipelineConfig(use_chunk_thematic_scoring=False),seeds=(1798,1848))
    train=set(result['training_ids']);cal=set(result['calibration_ids']);evaluation=set(result['evaluation_ids'])
    assert not (train&cal or train&evaluation or cal&evaluation)
    for fitted in fits: assert {f'P{i}' for i in fitted}<=train
    assert len(fits)==3 and len(result['refits'])==2
    assert result['validation'].held_out_status in ('PASS','FAIL')
