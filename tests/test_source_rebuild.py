"""Reassembly accounting and identity persistence must survive real boundary changes."""
import csv
import importlib
import json
from pathlib import Path
import pytest
from src.corpus import integrity, rebuild


def test_repeated_titles_use_the_matching_source_span(monkeypatch):
    monkeypatch.setattr(integrity, 'load_rules', lambda: {'1': dict(prepared_sha256='hash', works=[
        dict(title='A Song', start=1,end=4),dict(title='A Song',start=10,end=13)])})
    assert integrity.completeness('1','A Song',10,13,'hash')['status']=='PASS'
    assert integrity.completeness('1','A Song',10,12,'hash')['expected_end']==13
    assert integrity.completeness('1','A Song',20,21,'hash')['status']=='INSUFFICIENT_DATA'


def write_csv(path, rows):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def test_rebuild_merges_fragments_without_silent_identity_redirect_or_text_loss(tmp_path,monkeypatch):
    bodies=tmp_path/'bodies';bodies.mkdir()
    source=bodies/'pg1.txt'
    source.write_text('A Song\nThe wind blows.\nThe water flows.\nThe story ends.\nEnd\nThe night descends.\nEDITORIAL\n')
    prepared=integrity.sha256(source.read_bytes())
    rule={'1':dict(prepared_sha256=prepared,works=[dict(title='A Song',start=1,end=4)],
        regions=[dict(start=7,end=7,type='editorial_prose')])}
    monkeypatch.setattr(integrity,'load_rules',lambda:rule)
    monkeypatch.setattr(rebuild,'load_rules',lambda:rule)
    monkeypatch.setattr(rebuild,'load_profiles',lambda:{})
    originals=[]
    for cid,title,start,end in [('P1','A Song',1,2),('P2','Wrong title',3,4),('P3','End',5,6),('P4','Editorial',7,7)]:
        span=integrity.source_span(source,start,end)
        originals.append(dict(canonical_poem_id=cid,occurrence_id='O'+cid,gutenberg_id='1',poet='Test Author',
            poem_title=title,poem_text=span['source_text'],start_line=start,end_line=end,
            prepared_sha256=prepared,text_transform='identity_v1',first_publication_year='1901',
            text_language='Italian' if cid=='P3' else '',original_language='Italian' if cid=='P3' else ''))
    inp=tmp_path/'old.csv';write_csv(inp,originals)
    manifest=tmp_path/'manifest.csv';write_csv(manifest,[dict(pg_id='1',author='Test Author',title='A Test Book')])
    audit=tmp_path/'audit';audit.mkdir()
    (audit/'cross_format_evidence.json').write_text(json.dumps([dict(canonical_poem_id=r['canonical_poem_id'],status='UNRESOLVED') for r in originals]))
    out=tmp_path/'rebuilt'
    summary=rebuild.rebuild_candidates(inp,bodies,audit,manifest,out)
    assert summary['input_observations']==4 and summary['candidate_occurrences']==2
    assert summary['frozen_prepared_sources']==1
    assert (out/'sources/prepared/pg1.txt').read_bytes()==source.read_bytes()
    assert summary['preserved_identity_seeds']==1
    assert summary['legacy_outcomes']==dict(reconciled_to_source_units=2,retained_candidate=1,excluded_typed_source_region=1)
    candidates=rebuild.read_csv(out/'candidate_occurrences.csv')
    assert candidates[0]['poem_text']==integrity.source_span(source,1,4)['source_text']
    assert candidates[0]['first_publication_year']==''
    assert candidates[1]['text_language']==candidates[1]['original_language']=='Italian'
    assert candidates[0]['occurrence_id'].startswith('PG1-000001-000004-R')
    assert all(r['date_verified']=='false' and r['is_complete']=='false' for r in candidates)
    assert rebuild.read_csv(out/'identity_seed.csv')==[dict(canonical_poem_id='P3',occurrence_id='OP3')]
    ledger=json.loads((out/'legacy_reconciliation.json').read_text())
    assert ledger[0]['replacement_occurrence_ids']==ledger[1]['replacement_occurrence_ids']
    assert len(rebuild.read_csv(out/'legacy_observations.csv'))==4
    canonical = importlib.import_module('scripts.24_rebuild_canonical_candidates')
    cohort = tmp_path/'corpus_A.csv'
    write_csv(cohort,[dict(pg_id='1')])
    canonical_out=tmp_path/'canonical'
    result=canonical.rebuild_canonical(out,cohort,canonical_out)
    assert result['canonical_occurrences']==2 and result['analysis_ready']==0
    crosswalk=json.loads((canonical_out/'legacy_canonical_crosswalk.json').read_text())
    assert crosswalk[0]['new_canonical_poem_ids']==crosswalk[1]['new_canonical_poem_ids']
    assert crosswalk[2]['new_canonical_poem_ids']==['P3']
    assert crosswalk[3]['new_canonical_poem_ids']==[]
    assert all(not x['historical_alias_authorized'] for x in crosswalk)
    with pytest.raises(FileExistsError):rebuild.rebuild_candidates(inp,bodies,audit,manifest,out)


@pytest.mark.corpus
def test_lear_profile_separates_merged_rhymes_and_retains_introductory_verse():
    from src.corpus.source_profiles import get_profile
    source=Path(__file__).resolve().parents[1]/'data/prepared/bodies/pg13646.txt'
    if not source.exists():pytest.skip('Frozen source required')
    profile=get_profile('13646',integrity.sha256(source.read_bytes()))
    assert len(profile['proposed_works'])==113
    assert profile['proposed_works'][0]['unit_type']=='verse_dedication'
    assert any((w['start'],w['end'])==(148,151) for w in profile['proposed_works'])
    assert any((w['start'],w['end'])==(155,158) for w in profile['proposed_works'])
    assert not any(w['start']==148 and w['end']==160 for w in profile['proposed_works'])


def test_long_repetitive_source_mapping_covers_offsets_without_false_equalities():
    source=('The tide returns.\n\n\n'*500)+'[EDITORIAL]\n'
    model=source.replace('\n\n\n','\n\n').replace('[EDITORIAL]\n','')
    mapping=rebuild.reconstruction_mapping(source,model)
    assert mapping[0]['source_start']==mapping[0]['model_start']==0
    assert mapping[-1]['source_end']==len(source) and mapping[-1]['model_end']==len(model)
    for left,right in zip(mapping,mapping[1:]):
        assert left['source_end']==right['source_start'] and left['model_end']==right['model_start']
    for m in mapping:
        if m['operation']=='equal':
            assert source[m['source_start']:m['source_end']]==model[m['model_start']:m['model_end']]


@pytest.mark.corpus
def test_hood_real_truncation_and_false_alarm_have_distinct_boundaries():
    bodies=Path(__file__).resolve().parents[1]/'data/prepared/bodies'
    source=bodies/'pg15652.txt'
    if not source.exists():pytest.skip('Frozen source required')
    short=integrity.source_span(source,13138,13157)
    assert integrity.completeness('15652','The Song of the Shirt',13138,13157,short['prepared_sha256'])['expected_end']==13239
    complete=integrity.source_span(source,13138,13239)['source_text']
    assert complete.endswith('She sang this "Song of the Shirt!"')
    assert 'Would that its tone could reach the Rich!' in complete
    friend=integrity.source_span(source,2096,2115)
    assert integrity.completeness('15652','To a False Friend',2096,2115,friend['prepared_sha256'])['status']=='PASS'
    assert friend['source_text'].endswith('I would our hands had never met!')
    assert '\nODE.' not in friend['source_text']


@pytest.mark.corpus
def test_dickinson_numbered_units_recover_untitled_poems_without_preface():
    from src.corpus.source_profiles import get_profile
    source=Path(__file__).resolve().parents[1]/'data/prepared/bodies/pg2679.txt'
    if not source.exists():pytest.skip('Frozen source required')
    profile=get_profile('2679',integrity.sha256(source.read_bytes()))
    units=profile['proposed_works']
    assert len(units)==167
    assert sum(w['unit_type']=='independent_poem' for w in units)==166
    assert (units[0]['start'],units[0]['end'])==(166,174)
    assert any((w['start'],w['end'])==(203,211) for w in units)
    assert min(w['start'] for w in units)>154
    assert integrity.region_type('2679',28,45,profile['prepared_sha256']) in ('preface','editorial_preface')
    assert all(not w['human_verified'] for w in units)


@pytest.mark.corpus
def test_review17_restores_narratives_and_splits_whitman_neighbors():
    parser=importlib.import_module('scripts.02c_parse_and_segment')
    bodies=Path(__file__).resolve().parents[1]/'data/prepared/bodies'
    if not (bodies/'pg70271.txt').exists():pytest.skip('Frozen source required')
    for gid,a,b,title in [('1322',10498,10507,'Reconciliation'),('1322',10512,10526,'How Solemn As One by One [Washington City, 1865]'),
                         ('4253',3098,3450,'The Pied Piper of Hamelin'),('70271',694,775,'Disobedience')]:
        path=bodies/f'pg{gid}.txt'
        segments=parser.parse_book_lines(path.read_text().splitlines(),{'pg_id':gid})
        assert any(x==a and y==b and t.casefold()==title.casefold() for x,y,t in segments)
        assert not any(x<=b and y>=a and (x,y)!=(a,b) for x,y,t in segments)
    reconciliation=integrity.source_span(bodies/'pg1322.txt',10498,10507)['source_text']
    assert 'How Solemn' not in reconciliation and reconciliation.endswith('white face in the coffin.')
    piper=integrity.source_span(bodies/'pg4253.txt',3098,3450)['source_text']
    assert "Hamelin Town's in Brunswick" in piper and 'NOTES:' not in piper
    assert piper.endswith("If we've promised them aught, let us keep our promise!")
    disobedience=integrity.source_span(bodies/'pg70271.txt',694,775)['source_text']
    assert 'FORTY SHILLINGS REWARD' in disobedience and 'W. G. Du P.' in disobedience
    assert disobedience.endswith('with ME!”') and 'SPRING MORNING' not in disobedience


def test_crosswalk_composition_preserves_splits_and_previously_removed_records():
    earlier=[dict(legacy_canonical_poem_id='Original1',new_canonical_poem_ids=['Middle1'],replacement_occurrence_ids=['M1']),
             dict(legacy_canonical_poem_id='Removed',new_canonical_poem_ids=[],replacement_occurrence_ids=[])]
    later=[dict(legacy_canonical_poem_id='Middle1',new_canonical_poem_ids=['Final1','Final2'],replacement_occurrence_ids=['F1','F2'])]
    result=rebuild.compose_crosswalks(earlier,later)
    assert result[0]['new_canonical_poem_ids']==['Final1','Final2']
    assert result[0]['replacement_occurrence_ids']==['F1','F2']
    assert result[0]['previous_replacement_occurrence_ids']==['M1']
    assert result[1]['new_canonical_poem_ids']==[]
    assert all(not r['historical_alias_authorized'] for r in result)
    with pytest.raises(ValueError,match='unaccounted identities'):
        rebuild.compose_crosswalks(earlier,[])


def test_source_translation_metadata_overrides_legacy_claim_without_review_certification():
    row=dict(start_line=10,end_line=20,is_translation='false',is_complete='false',date_verified='false')
    work=dict(is_translation=True,translator='A Translator',original_author='An Original Author',translation_evidence='Explicit translated section')
    rebuild.apply_source_metadata(row,work,{})
    assert row['is_translation']=='true' and row['original_author']=='An Original Author'
    assert row['is_complete']==row['date_verified']=='false'
    region=dict(start=8,end=25,is_translation='true',translation_evidence='TRANSLATIONS source heading')
    retained=dict(start_line=11,end_line=19,is_translation='false')
    rebuild.apply_source_metadata(retained,{},dict(metadata_regions=[region]))
    assert retained['is_translation']=='true'
    mixed=dict(start_line=1,end_line=19,is_translation='false')
    rebuild.apply_source_metadata(mixed,{},dict(metadata_regions=[region]))
    assert mixed['is_translation']=='unknown'
    assert mixed['source_metadata_review_status']=='crosses_metadata_region_boundary'
    with pytest.raises(ValueError,match='Conflicting'):
        rebuild.apply_source_metadata(dict(start_line=10,end_line=20),dict(is_translation=False),dict(metadata_regions=[region]))


@pytest.mark.parametrize('scope,reason', [
    ('source_fragment','documented_source_fragment'),
    ('review_required','boundary_review_required'),
    ('source_selection','unknown_completeness_scope'),
])
def test_uncertain_source_scope_is_not_complete_even_with_review_flags(tmp_path,monkeypatch,scope,reason):
    source=tmp_path/'pg1.txt';source.write_text('A Fragment\nThe surviving verse.\n')
    span=integrity.source_span(source,1,2)
    monkeypatch.setattr(integrity,'load_rules',lambda:{'1':dict(prepared_sha256=span['prepared_sha256'],
        works=[dict(title='A Fragment',start=1,end=2,completeness_scope=scope)])})
    row=dict(pg_id='1',poem_title='A Fragment',start_line=1,end_line=2,poem_text=span['source_text'],
        prepared_sha256=span['prepared_sha256'],text_transform='identity_v1',boundary_verified='true',is_complete='true',
        verification_method='independent_source_review',reviewer='synthetic reviewer',boundary_evidence='Entire printed fragment')
    result=integrity.audit_observation(row,tmp_path)
    assert result['reconstruction_status']=='PASS' and result['status']=='INSUFFICIENT_DATA'
    assert result['reason']==reason


def test_source_sequence_and_imitation_metadata_survive_reconstruction():
    row=dict(start_line=10,end_line=20,is_translation='false',date_verified='false',is_complete='false')
    work=dict(is_translation='unknown',originality_status='explicit_imitation',parent_title='Printed cycle',sequence_id='source_cycle')
    rebuild.apply_source_metadata(row,work,{})
    assert row['originality_status']=='explicit_imitation' and row['is_translation']=='unknown'
    assert row['parent_title']=='Printed cycle' and row['sequence_id']=='source_cycle'
    assert row['date_verified']==row['is_complete']=='false'


def test_linked_variant_accepts_matching_embedded_provenance_but_rejects_tampering(tmp_path):
    source=tmp_path/'pg1.txt';source.write_text('Alternate verse.\nAnother line.\n')
    span=integrity.source_span(source,1,2)
    variant=dict(title='Variant',start=1,end=2,variant_of='Main work',**span)
    result=rebuild.linked_variant_record('1',variant,tmp_path)
    assert result['source_text']==span['source_text']
    assert result['analysis_role']=='linked_variant_not_independent_work' and not result['human_verified']
    variant['prepared_sha256']='wrong'
    with pytest.raises(ValueError,match='metadata mismatch'):
        rebuild.linked_variant_record('1',variant,tmp_path)


def test_explicit_identity_decisions_preserve_versions_and_record_redirects(tmp_path):
    from src.run_registry import seal_artifacts
    source_run=tmp_path/'source';source_run.mkdir()
    candidates=[]
    for oid,gid,title in [('O1','1','Message'),('O2','2','To One Away')]:
        candidates.append(dict(occurrence_id=oid,gutenberg_id=gid,poet='Invented Author',poem_title=title,
            poem_text=title+'\nThe night is long.\nThe bells repeat their song.',
            source_boundary_status='INSUFFICIENT_DATA',source_comparison_status='UNRESOLVED',
            is_complete='false',extraction_verified='false',date_verified='false',is_translation='false',genre='poetry'))
    write_csv(source_run/'candidate_occurrences.csv',candidates)
    write_csv(source_run/'identity_seed.csv',[dict(occurrence_id='O1',canonical_poem_id='Old1'),dict(occurrence_id='O2',canonical_poem_id='Old2')])
    ledger=[dict(legacy_canonical_poem_id='Old1',replacement_occurrence_ids=['O1']),dict(legacy_canonical_poem_id='Old2',replacement_occurrence_ids=['O2'])]
    (source_run/'legacy_reconciliation.json').write_text(json.dumps(ledger));seal_artifacts(source_run)
    cohort=tmp_path/'A.csv';write_csv(cohort,[dict(pg_id='1'),dict(pg_id='2')])
    decisions=tmp_path/'decisions.csv';write_csv(decisions,[dict(occurrence_a='O1',occurrence_b='O2',decision='same_work',notes='Synthetic identity fixture')])
    module=importlib.import_module('scripts.24_rebuild_canonical_candidates')
    out=tmp_path/'canonical';summary=module.rebuild_canonical(source_run,cohort,out,decisions=decisions)
    assert summary['canonical_identities']==1 and summary['canonical_occurrences']==2
    assert summary['explicit_identity_redirects']==1 and summary['analysis_ready']==0
    occurrences=rebuild.read_csv(out/'poem_occurrences_all.csv')
    assert len({r['poem_version_id'] for r in occurrences})==2
    assert rebuild.read_csv(out/'canonical_id_redirects.csv')==[dict(old_canonical_id='Old2',new_canonical_id='Old1')]
    assert (out/'source_identity_decisions.csv').read_bytes()==decisions.read_bytes()
    write_csv(decisions,[dict(occurrence_a='MISSING',occurrence_b='O2',decision='same_work',notes='Invalid synthetic fixture')])
    with pytest.raises(ValueError,match='outside this source run'):
        module.rebuild_canonical(source_run,cohort,tmp_path/'invalid',decisions=decisions)


def test_explicit_joint_authorship_scope_stays_in_candidate_metadata():
    row=dict(start_line=1,end_line=20,date_verified='false',is_complete='false')
    work=dict(authorship_status='joint_authorship_review_required',
              authorship_evidence='Explicit source footnote credits another author with the final stanzas',
              completeness_scope='review_required')
    rebuild.apply_source_metadata(row,work,{})
    assert row['authorship_status']=='joint_authorship_review_required'
    assert row['authorship_evidence']==work['authorship_evidence']
    assert row['completeness_scope']=='review_required'
    assert row['date_verified']==row['is_complete']=='false'


def test_translated_and_imitated_work_metadata_preserves_text_language():
    row=dict(start_line=1,end_line=20,date_verified='false',is_complete='false')
    work=dict(is_translation='unknown',original_language='unknown',text_language='English',
              is_imitation='true',adaptation_evidence='Explicit source imitation attribution')
    rebuild.apply_source_metadata(row,work,{})
    assert row['text_language']=='English' and row['is_translation']=='unknown'
    assert row['is_imitation']=='true' and row['adaptation_evidence']==work['adaptation_evidence']
    assert row['date_verified']==row['is_complete']=='false'


def test_verse_drama_parent_gets_unit_policy_review_not_automatic_poem_split(tmp_path):
    from src.corpus.review_queue import prepare_review_queue
    audit=tmp_path/'audit';audit.mkdir()
    inp=tmp_path/'input.csv'
    write_csv(inp,[dict(canonical_poem_id='PLAY',gutenberg_id='1',poem_title='A Play',start_line=1,end_line=10,
        prepared_sha256='fixture',unit_type='verse_drama',source_type='poetry_collection')])
    (audit/'cross_format_evidence.json').write_text(json.dumps([dict(canonical_poem_id='PLAY',status='REVIEW_REQUIRED',reason='Unit-policy review')]))
    proposals=[dict(current_canonical_ids_json='["PLAY"]',poem_title='First speaker',start_line=2,end_line=4,html_sha256='fixture'),
               dict(current_canonical_ids_json='["PLAY"]',poem_title='Second speaker',start_line=6,end_line=9,html_sha256='fixture')]
    write_csv(audit/'HTML_boundary_proposals.csv',proposals)
    out=tmp_path/'queue';prepare_review_queue(inp,audit,out)
    actions=json.loads((out/'boundary_review_details.json').read_text())[0]['actions']
    assert any(a['type']=='review_sequence_or_narrative_unit_policy' for a in actions)
    assert not any(a['type']=='review_multiple_HTML_work_blocks_in_one_observation' for a in actions)
