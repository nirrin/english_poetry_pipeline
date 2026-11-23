"""Checked source artifacts can be removed without certifying unreviewed works."""
import csv
import importlib
import json
from pathlib import Path
import subprocess
import sys
import pytest
from src.corpus.integrity import source_span,audit_observation,completeness,sha256
from src.corpus.source_profiles import get_profile,prepare_span

ROOT=Path(__file__).resolve().parents[1]


def test_packaged_profile_matches_manifest():
    manifest_path = ROOT / 'manifests/integrity/book_profiles.json'
    assert manifest_path.is_symlink()
    assert json.loads((ROOT / 'src/corpus/book_profiles.json').read_text()) == json.loads(manifest_path.read_text())


def test_changed_edition_cannot_use_layout_profile():
    with pytest.raises(ValueError,match='different prepared source'):
        get_profile('679','wrong source hash')


@pytest.mark.corpus
def test_harper_profile_reassembles_42_units_and_does_not_certify_them():
    source=ROOT/'data/prepared/bodies/pg679.txt'
    if not source.exists():pytest.skip('Frozen local source required')
    profile=get_profile('679',sha256(source.read_bytes()))
    assert len(profile['proposed_works'])==42
    assert all(w.get('human_verified', False) is False for w in profile['proposed_works'])
    parser=importlib.import_module('scripts.02c_parse_and_segment')
    segments=parser.parse_book_lines(source.read_text().splitlines(),{'pg_id':'679'})
    assert len(segments)==42
    assert any((a,b)==(94,144) for a,b,t in segments)
    assert not any(t.startswith('2 My') or t.startswith('4 The Crocuses') for a,b,t in segments)
    unreviewed=next(w for w in profile['proposed_works'] if w['start']==348)
    title=unreviewed.get('title','Dedication Poem')
    assert completeness('679',title,unreviewed['start'],unreviewed['end'],profile['prepared_sha256'])['status']=='INSUFFICIENT_DATA'


@pytest.mark.corpus
def test_reviewed_extraction_removes_only_profiled_artifacts_and_reconstructs(tmp_path):
    source=ROOT/'data/prepared/bodies/pg679.txt'
    if not source.exists():pytest.skip('Frozen local source required')
    span=source_span(source,94,144)
    clean,version,identity=prepare_span(span['source_text'],'679',94,144,span['prepared_sha256'])
    assert "2 MY MOTHER'S KISS." not in clean and '(1)' not in clean
    assert 'The music of her voice is stilled' in clean
    assert clean.endswith("At our Redeemer's feet.")
    assert len([x for x in clean.splitlines() if x.strip()])==37
    fields=dict(pg_id='679',start_line=94,end_line=144,poem_title="My Mother's Kiss",poet='Frances E. W. Harper',
        boundary_verified='true',is_complete='true',genre='poetry',is_translation='false',first_publication_year='',date_verified='false',reviewer='TEST ONLY')
    inp=tmp_path/'reviewed_fixture.csv';out=tmp_path/'extracted.csv'
    with inp.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(fields));writer.writeheader();writer.writerow(fields)
    subprocess.run([sys.executable,str(ROOT/'scripts/03_extract.py'),'--bodies',str(source.parent),'--spans',str(inp),'--out',str(out)],check=True,capture_output=True)
    with out.open(encoding='utf-8-sig') as f:row=next(csv.DictReader(f))
    assert row['text_transform']==version=='source_profile_v3'
    assert row['source_profile_id']==identity
    row['canonical_poem_id']='TEST-P1'
    assert audit_observation(row,source.parent)['reconstruction_status']=='PASS'
    row['source_profile_id']='tampered'
    assert audit_observation(row,source.parent)['status']=='ERROR'
    with pytest.raises(ValueError,match='complete proposed work span'):
        prepare_span(span['source_text'],'679',94,116,span['prepared_sha256'])


@pytest.mark.corpus
def test_lays_are_four_narrative_units_not_their_prose_introductions():
    source=ROOT/'data/prepared/bodies/pg847.txt'
    if not source.exists():pytest.skip('Frozen local source required')
    profile=get_profile('847',sha256(source.read_bytes()))
    parser=importlib.import_module('scripts.02c_parse_and_segment')
    segments=parser.parse_book_lines(source.read_text().splitlines(),{'pg_id':'847'})
    assert len(segments)==4
    assert (657,1459,'Horatius') in segments
    assert all(w['unit_type']=='narrative_work' and not w['human_verified'] for w in profile['proposed_works'])
    assert completeness('847','Virginia',2899,3262,profile['prepared_sha256'])['status']=='INSUFFICIENT_DATA'
    for a,b,t in segments:assert not any(a<=y and b>=x for x,y in [(1,656),(1466,1720),(2649,2896),(3269,3423)])


@pytest.mark.corpus
def test_strange_meeting_retains_variants_without_appending_them():
    source=ROOT/'data/prepared/bodies/pg1034.txt'
    if not source.exists():pytest.skip('Frozen local source required')
    parser=importlib.import_module('scripts.02c_parse_and_segment')
    segments=parser.parse_book_lines(source.read_text().splitlines(),{'pg_id':'1034'})
    assert (157,203,'Strange Meeting') in segments
    assert not any(a<=203 and b>=210 for a,b,t in segments)
    assert any(a==212 and b==229 for a,b,t in segments)
    assert not any(a==234 for a,b,t in segments)
    assert not any('Alternative line' in t for a,b,t in segments)
    rules=json.loads((ROOT/'src/corpus/review13_sources.json').read_text())['1034']
    assert len(rules['variants'])==1 and rules['variants'][0]['title']=='Strange Meeting: Another Version'
    text=source_span(source,157,203)['source_text']
    assert text.endswith('Let us sleep now . . ."') and 'Another Version' not in text


def test_inline_artifacts_are_literal_offset_checked_and_versioned(monkeypatch):
    from src.corpus import source_profiles
    text='A titledeg.\nKeep authorial * stars.\nAnother deg. in verse.'
    profile=dict(prepared_sha256='hash',proposed_works=[dict(start=1,end=3)],inline_artifacts=[dict(line=1,start=7,end=11,text='deg.')])
    monkeypatch.setattr(source_profiles,'get_profile',lambda *args:profile)
    cleaned,version,identity=source_profiles.prepare_span(text,'1',1,3,'hash')
    assert cleaned=='A title\nKeep authorial * stars.\nAnother deg. in verse.'
    assert version=='source_profile_v2'
    profile['inline_artifacts'][0]['text']='oops'
    with pytest.raises(ValueError,match='Inline source artifact'):
        source_profiles.prepare_span(text,'1',1,3,'hash')


@pytest.mark.corpus
def test_profile_and_checked_rule_scopes_agree():
    from src.corpus.source_profiles import load_profiles
    from src.corpus.integrity import load_rules
    rules=load_rules()
    for gid,profile in load_profiles().items():
        spans={(w['start'],w['end']):w for w in rules[gid]['works']}
        for work in profile['proposed_works']:
            if (work['start'],work['end']) in spans:
                assert work.get('completeness_scope','source_work')==spans[work['start'],work['end']].get('completeness_scope','source_work')
