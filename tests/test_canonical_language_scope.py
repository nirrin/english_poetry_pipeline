"""Declared body language must survive into actual cohort selection."""
import csv
from pathlib import Path
import subprocess
import sys


def test_declared_foreign_body_is_excluded_even_with_all_other_flags(tmp_path):
    cases = [
        ('english', 'English', 'false', 'English', True),
        ('italian', 'Italian', 'false', 'Italian', False),
        ('latin', 'Latin', 'false', 'Latin', False),
        ('translation', 'English', 'true', 'French', False),
        ('unknown', 'unknown', 'false', '', False),
        ('legacy', '', 'false', '', True),
        ('epigraph', 'en_GB', 'false', 'English', True),
    ]
    rows = []
    for number, (key, language, translated, original, expected) in enumerate(cases):
        rows.append(dict(occurrence_id=key, gutenberg_id=str(number + 1), poet=f'Poet {key}',
            poem_title=f'Work {key}', poem_text=f'Unique complete text for the {key} work.',
            text_language=language, original_language=original, is_translation=translated,
            genre='poetry', first_publication_year='1900', date_verified='true',
            extraction_verified='true', is_complete='true'))
    poems = tmp_path / 'poems.csv'
    with poems.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    manifest = tmp_path / 'corpus.csv'
    manifest.write_text('pg_id\n' + '\n'.join(r['gutenberg_id'] for r in rows) + '\n')
    output = tmp_path / 'canonical'
    script = Path(__file__).resolve().parents[1] / 'scripts/05_canonicalize.py'
    subprocess.run([sys.executable, str(script), '--poems', str(poems), '--corpus-a', str(manifest),
                    '--outdir', str(output)], check=True, capture_output=True, text=True)
    with (output / 'poem_occurrences_all.csv').open(encoding='utf-8-sig') as stream:
        actual = {r['occurrence_id']: r for r in csv.DictReader(stream)}
    for key, language, translated, original, expected in cases:
        assert actual[key]['text_language'] == language
        assert actual[key]['original_language'] == original
        assert actual[key]['is_english_poetry'].lower() == str(expected).lower()
    with (output / 'analysis_ready_B.csv').open(encoding='utf-8-sig') as stream:
        assert {r['occurrence_id'] for r in csv.DictReader(stream)} == {'english', 'legacy', 'epigraph'}
