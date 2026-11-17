"""Exact source profiles must not run a second heuristic truncation pass."""
import json

from src.corpus import integrity, rebuild, source_profiles
from src.quality_gate import CorpusQualityGate


def test_explicit_profile_preserves_resumed_verse_and_bracketed_stage_direction(tmp_path, monkeypatch):
    bodies = tmp_path / 'bodies'
    bodies.mkdir()
    source = bodies / 'pg1.txt'
    lines = ['A Play', 'ACT I', 'Opening words.', '[From the northern tower a voice calls.]',
             'NOTES:', 'Words sung by the chorus.', 'EXACT EDITORIAL FOOTNOTE',
             'The commentary discusses variants.', 'ACT II', 'Ending of the complete work.']
    source.write_text('\n'.join(lines) + '\n')
    digest = integrity.sha256(source.read_bytes())
    work = dict(title='A Play', start=1, end=10, ending=lines[-1], genre='verse_drama')
    rules = {'1': dict(prepared_sha256=digest, works=[work], regions=[])}
    profile = dict(prepared_sha256=digest, transform_version='source_profile_v3', proposed_works=[work],
        omitted_lines=[dict(line=i, text=lines[i - 1], kind='editorial_footnote') for i in (7, 8)])
    monkeypatch.setattr(integrity, 'load_rules', lambda: rules)
    monkeypatch.setattr(rebuild, 'load_rules', lambda: rules)
    monkeypatch.setattr(rebuild, 'load_profiles', lambda: {'1': profile})
    monkeypatch.setattr(source_profiles, 'load_profiles', lambda: {'1': profile})
    span = integrity.source_span(source, 1, 10)
    row = dict(canonical_poem_id='P1', occurrence_id='O1', gutenberg_id='1', poet='A Poet',
        poem_title='A Play', poem_text=span['source_text'], start_line=1, end_line=10,
        prepared_sha256=digest, text_transform='identity_v1')
    old = tmp_path / 'old.csv'
    rebuild.write_csv(old, [row], [])
    manifest = tmp_path / 'manifest.csv'
    rebuild.write_csv(manifest, [dict(pg_id='1', author='A Poet', title='Collected Works')], [])
    audit = tmp_path / 'audit'
    audit.mkdir()
    (audit / 'cross_format_evidence.json').write_text(json.dumps([
        dict(canonical_poem_id='P1', status='UNRESOLVED')]))
    out = tmp_path / 'rebuilt'
    rebuild.rebuild_candidates(old, bodies, audit, manifest, out)
    candidate = rebuild.read_csv(out / 'candidate_occurrences.csv')[0]
    expected = '\n'.join(lines[:6] + lines[8:])
    assert candidate['text_transform'] == 'source_profile_v3'
    assert candidate['poem_text'] == expected
    assert candidate['extraction_verified'] == candidate['is_complete'] == 'false'
    result = integrity.audit_observation(candidate, bodies)
    assert result['reconstruction_status'] == 'PASS'
    quality = CorpusQualityGate(require_provenance=True, bodies_dir=bodies).audit_record(candidate)
    assert quality.cleaned_text == expected
    assert not any(flag.startswith('source_integrity:') for flag in quality.flags)
    # Old revisions retain their exact historical cleaning semantics.
    assert 'ACT II' not in source_profiles.model_view(span['source_text'], 'source_profile_v1')
