"""A complete mixed-author source must not manufacture an individual author."""
import importlib
import json
import sys

from src.corpus.rebuild import apply_source_metadata, read_csv, write_csv
from src.quality_gate import CorpusQualityGate


def test_explicit_author_hold_clears_legacy_identity_and_blocks_ready_cohort(tmp_path, monkeypatch):
    row = dict(occurrence_id='JOINT', gutenberg_id='1', start_line=1, end_line=4,
        poet='Bliss Carman', author_id='CARMAN_BLISS', country='Canada', poem_title='A Song',
        poem_text='The branches bend beneath the sky.\nThe singing birds return at dawn.\nThe flowing waters hurry by.',
        genre='poetry', text_language='English', is_translation='false',
        first_publication_year='1900', date_verified='true', is_complete='true', extraction_verified='true')
    work = dict(poet='Unknown', author_id='', authorship_review_required=True,
        authorship_status='poem_level_authorship_unresolved', authorship_evidence='Collection credits two authors; no per-poem signatures.',
        collection_authors_json=json.dumps(['Bliss Carman','Richard Hovey']))
    apply_source_metadata(row, work, {})
    assert row['poet']=='Unknown' and row['author_id']==''
    assert row['country']==''
    assert json.loads(row['collection_authors_json'])==['Bliss Carman','Richard Hovey']
    assert 'unresolved_poem_authorship' in CorpusQualityGate().audit_record(row).flags
    poems=tmp_path/'poems.csv';write_csv(poems,[row],[])
    manifest=tmp_path/'manifest.csv';write_csv(manifest,[dict(pg_id='1')],[])
    out=tmp_path/'canonical'
    monkeypatch.setattr(sys,'argv',['canonicalize','--poems',str(poems),'--corpus-a',str(manifest),'--outdir',str(out)])
    importlib.import_module('scripts.05_canonicalize').main()
    actual=read_csv(out/'analysis_candidates_B.csv')[0]
    assert actual['is_english_poetry'].lower()=='true'
    assert actual['authorship_scope_compatible'].lower()=='false'
    assert read_csv(out/'analysis_ready_B.csv')==[]
