"""Independent HTML structure may corroborate, never silently certify human review."""
from src.corpus.cross_format import EditionHTML,compare_observation,propose_boundaries

HTML='''<html><head><title>Edition</title></head><body>
<p class="toc"><a href="#song">A Song</a><a href="#next">The Next</a></p>
<p><a id="song"></a></p>\n<div><br><br></div>
<h2>A Song</h2><pre>The sea is bright.\nThe waves are white.\nThe shore is quiet.</pre>
<p><a id="next"></a></p><h2>The Next</h2>
<div class="poem"><p>And daylight fades.</p></div>
<div id="pg-footer">Gutenberg license is not part of a poem.</div></body></html>'''


def row(text):
    return dict(canonical_poem_id='P1',gutenberg_id='1',poem_title='A Song',start_line='1',end_line='4',
        prepared_sha256='fixture',poem_text=text)


def test_exact_preformatted_poem_needs_independent_toc_and_full_boundary():
    blocks=EditionHTML(HTML).blocks()
    result=compare_observation(row('A Song\nThe sea is bright.\nThe waves are white.\nThe shore is quiet.'),blocks,'htmlhash')
    assert result['status']=='STRUCTURALLY_CORROBORATED'
    assert result['human_verified'] is False
    assert result['evidence']['toc_targets']==['song']
    assert 'license' not in blocks[-1]['body']


def test_truncated_or_merged_poems_cannot_pass():
    blocks=EditionHTML(HTML).blocks()
    result=compare_observation(row('A Song\nThe sea is bright.\nThe waves are white.'),blocks,'hash')
    assert result['status']=='REVIEW_REQUIRED'
    assert result['comparisons'][0]['comparison']=='source_is_partial_HTML_work'
    merged=row('A Song\nThe sea is bright.\nThe waves are white.\nThe shore is quiet.\nThe Next\nAnd daylight fades.')
    assert compare_observation(merged,blocks,'hash')['status']=='REVIEW_REQUIRED'


def test_matching_prose_without_poem_markup_does_not_pass():
    html='<h2>A Song</h2><p>This is an editorial essay about a song.</p><h2>Next</h2>'
    result=compare_observation(row('A Song\nThis is an editorial essay about a song.'),EditionHTML(html).blocks(),'hash')
    assert result['status']=='REVIEW_REQUIRED'


def test_unique_html_blocks_map_back_to_source_lines_without_certification(tmp_path):
    text='A Song\nThe sea is bright.\nThe waves are white.\nThe shore is quiet.\n\nThe Next\nAnd daylight fades.\n'
    (tmp_path/'pg1.txt').write_text(text)
    rows=[row(text)];rows[0]['end_line']='7'
    proposals=propose_boundaries('1',EditionHTML(HTML).blocks(),rows,tmp_path)
    song=next(p for p in proposals if p['poem_title']=='A Song')
    assert (song['start_line'],song['end_line'])==(1,4)
    assert song['boundary_verified']=='false' and song['human_verified']=='false'
    assert song['relationship']=='boundary_or_missing_unit_proposal'


def test_repeated_source_text_is_not_automatically_resolved(tmp_path):
    text='A Song\nThe sea is bright.\nThe waves are white.\nThe shore is quiet.\n'
    (tmp_path/'pg1.txt').write_text(text+'\n'+text)
    assert not [p for p in propose_boundaries('1',EditionHTML(HTML).blocks(),[row(text)],tmp_path) if p['poem_title']=='A Song']


def test_anchor_inside_heading_is_an_independent_toc_reference():
    html=HTML.replace('<p><a id="song"></a></p>\n<div><br><br></div>\n<h2>A Song</h2>', '<h2><a id="song"></a>A Song</h2>')
    result=compare_observation(row('A Song\nThe sea is bright.\nThe waves are white.\nThe shore is quiet.'),EditionHTML(html).blocks(),'hash')
    assert result['status']=='STRUCTURALLY_CORROBORATED' and result['evidence']['toc_targets']==['song']


def test_numbered_heading_can_match_the_printed_title_without_number():
    html='<h3>II\nA Song</h3><div class="poetry">The sea is bright.\nThe waves are white.\nThe shore is quiet.</div><h3>III\nNext Song</h3>'
    result=compare_observation(row('A Song\nThe sea is bright.\nThe waves are white.\nThe shore is quiet.'),EditionHTML(html).blocks(),'hash')
    assert result['status']=='STRUCTURALLY_CORROBORATED'
    assert result['evidence']['title']=='II\nA Song'


def test_individually_identified_rhyme_container_matches_untitled_verse():
    text='There was a small bird on a wall;\nIt sang in the rain through the fall.'
    html=f'<p class="rhyme" id="rhyme1_1">{text}</p>'
    result=compare_observation(dict(row(text),poem_title='There was a small bird'),EditionHTML(html).blocks(),'hash')
    assert result['status']=='STRUCTURALLY_CORROBORATED' and result['human_verified'] is False


def test_arbitrary_stanza_container_is_not_an_independent_poem_unit():
    text='There was a small bird on a wall;\nIt sang in the rain through the fall.'
    html=f'<div class="stanza">{text}</div>'
    assert compare_observation(row(text),EditionHTML(html).blocks(),'hash')['status']=='UNRESOLVED'


def test_pure_roman_chapter_headings_are_not_proposed_as_missing_poems(tmp_path):
    text='I\nThe sea is bright.\nThe waves are white.\nThe shore is quiet.\n'
    (tmp_path/'pg1.txt').write_text(text)
    html='<h2>I</h2><div class="poem">The sea is bright.\nThe waves are white.\nThe shore is quiet.</div><h2>II</h2>'
    assert not propose_boundaries('1',EditionHTML(html).blocks(),[row(text)],tmp_path)


def test_contents_titles_override_inconsistent_heading_levels():
    html='''<h3>CONTENTS</h3><p>First Poem<br>Second Poem<br>Third Poem</p>
    <h2>First Poem</h2><div class="poem">The waves move.\nThe sea is bright.\nThe shore is quiet.</div>
    <h4>Second Poem</h4><div class="poem">The stars move.\nThe sky is bright.\nThe night is quiet.</div>
    <h2>Third Poem</h2><div class="poem">Another work.</div>'''
    blocks=EditionHTML(html).blocks()
    first=[b for b in blocks if b['title_key']=='firstpoem']
    assert len(first)==1 and first[0]['next_heading']=='Second Poem'
    assert 'stars' not in first[0]['body']
    r=dict(row('First Poem\nThe waves move.\nThe sea is bright.\nThe shore is quiet.'),poem_title='First Poem')
    assert compare_observation(r,blocks,'hash')['status']=='STRUCTURALLY_CORROBORATED'


def test_short_contents_title_is_not_silently_merged_into_previous_poem():
    html='''<p>Contents</p><p>Roundel<br>\nDew<br>\nLast Poem</p>
    <p style="margin-top: 4em">Roundel</p><p>First line<br>Second line<br>Third line<br></p>
    <p style="margin-top: 4em">Dew</p><p>A small poem<br>Another line<br>Its last line<br></p>
    <p style="margin-top: 4em">Last Poem</p><p>Closing verse.</p>'''
    blocks=EditionHTML(html).blocks()
    first=next(b for b in blocks if b['title_key']=='roundel')
    assert first['next_heading']=='Dew'
    assert 'small poem' not in first['body']


def test_duplicate_generic_titles_still_stop_the_previous_toc_work():
    html='''<h3>CONTENTS</h3><p>First Poem\nSong\nSong\nLast Poem</p>
    <h2>First Poem</h2><div class="poem">First complete verse.</div>
    <h4>Song</h4><div class="poem">First song verse.</div>
    <h4>Song</h4><div class="poem">Second song verse.</div>
    <h2>Last Poem</h2><div class="poem">Last verse.</div>'''
    first=next(b for b in EditionHTML(html).blocks() if b['title_key']=='firstpoem')
    assert first['next_heading']=='Song' and 'song verse' not in first['body']


def test_page_header_does_not_define_an_independent_toc_work():
    html='''<h3>CONTENTS</h3><p>First Poem . . . 1\nSecond Poem . . . 3</p>
    <h2>First Poem</h2><p>First stanza<br>Last line<br>Still verse<br></p>
    <h4>2 FIRST POEM.</h4><p>Continuing stanza<br>Another line<br>Actual final line<br></p>
    <h4>SECOND POEM. 3</h4><h5>Second Poem</h5><p>Another work<br>More verse<br>Its end<br></p>'''
    blocks=EditionHTML(html).blocks()
    first=next(b for b in blocks if b['title_key']=='firstpoem')
    assert first['heading_tag']=='TOC-defined-heading'
    assert 'Continuing stanza' in first['body'] and 'Actual final line' in first['body']
    assert 'SECOND POEM. 3' not in first['body']


def test_last_contents_entry_cannot_absorb_unlisted_appended_works():
    html='''<h3>Contents</h3><p>First Poem\nLast Listed Poem</p>
    <h2>First Poem</h2><div class="poem">A first complete work.</div>
    <h2>Last Listed Poem</h2><div class="poem">The final listed work.</div>
    <h4>Appended Poem</h4><div class="poem">An unlisted later work.</div>'''
    blocks=EditionHTML(html).blocks()
    last=next(b for b in blocks if b['title_key']=='lastlistedpoem')
    assert last['boundary_ambiguous'] is True and not last['body']
    r=dict(row('Last Listed Poem\nThe final listed work.\nAppended Poem\nAn unlisted later work.'),poem_title='Last Listed Poem')
    assert compare_observation(r,blocks,'hash')['status']!='STRUCTURALLY_CORROBORATED'


def test_audit_does_not_seal_results_if_evidence_profiles_change(tmp_path,monkeypatch):
    from src.corpus import cross_format,source_profiles
    fake=tmp_path/'profiles.json';fake.write_text('{}')
    monkeypatch.setattr(source_profiles,'PROFILES',fake)
    out=tmp_path/'audit';out.mkdir();html=out/'html';html.mkdir()
    text='A Song\nThe sea is bright.\nThe waves are white.\nThe shore is quiet.'
    (tmp_path/'pg1.txt').write_text(text)
    (html/'pg1.html').write_text('<html><head><link rel="dcterms.isFormatOf" href="https://www.gutenberg.org/ebooks/1"></head><body>'+HTML+'</body></html>')
    def changed(*args):
        fake.write_text('{"changed":true}')
        return dict(reconstruction_status='PASS',prepared_sha256='test',completeness={'status':'INSUFFICIENT_DATA'})
    monkeypatch.setattr(cross_format,'audit_observation',changed)
    import pytest
    with pytest.raises(RuntimeError,match='changed during verification'):
        cross_format.verify_corpus([row(text)],tmp_path,out)
    assert not (out/'verification_summary.json').exists()


def test_repeated_title_with_page_number_is_not_a_complete_work_boundary():
    html='''<h3>Maceo</h3><div class="poem">First verse line.\nSecond verse line.\nThird verse line.</div>
    <h3>80 MACEO</h3><div class="poem">A continuing stanza.</div><h2>Another poem</h2>'''
    r=dict(row('Maceo\nFirst verse line.\nSecond verse line.\nThird verse line.'),poem_title='Maceo')
    assert compare_observation(r,EditionHTML(html).blocks(),'hash')['status']!='STRUCTURALLY_CORROBORATED'


def test_dated_next_heading_is_a_work_boundary_even_when_contents_omit_date():
    html='''<h2>Contents</h2><p>Reconciliation\nHow Solemn As One by One\nAnother Song</p>
    <h2>Reconciliation</h2><div class="poem">First verse.\nSecond verse.\nLast verse.</div>
    <h2>How Solemn As One by One [Washington City, 1865]</h2><div class="poem">Separate first.\nSeparate second.\nSeparate last.</div>
    <h2>Another Song</h2><div class="poem">A final work.</div>'''
    blocks=EditionHTML(html).blocks()
    first=next(b for b in blocks if b['title_key']=='reconciliation')
    assert first['next_heading']=='How Solemn As One by One [Washington City, 1865]'
    assert 'Separate first' not in first['body']
    combined=dict(row('Reconciliation\nFirst verse.\nSecond verse.\nLast verse.\nHow Solemn As One by One [Washington City, 1865]\nSeparate first.\nSeparate second.\nSeparate last.'),poem_title='Reconciliation')
    assert compare_observation(combined,blocks,'hash')['status']!='STRUCTURALLY_CORROBORATED'
    separate=dict(row('Reconciliation\nFirst verse.\nSecond verse.\nLast verse.'),poem_title='Reconciliation')
    assert compare_observation(separate,blocks,'hash')['status']=='STRUCTURALLY_CORROBORATED'


def test_literal_page_span_is_edition_metadata_but_page_class_does_not_hide_verse():
    html='''<h2>First Song</h2><div class="poem">The first line.<span class="page"><a id="page2">[Page 2]</a></span>
    The second line.<span class="page">The page of life.</span>
    The final line.</div><h2>Next Song</h2>'''
    blocks=EditionHTML(html).blocks()
    first=next(b for b in blocks if b['title_key']=='firstsong')
    assert '[Page' not in first['body'] and 'The page of life.' in first['body']
    observation=dict(row('First Song\nThe first line.\nThe second line.The page of life.\nThe final line.'),poem_title='First Song')
    assert compare_observation(observation,blocks,'hash')['status']=='STRUCTURALLY_CORROBORATED'


def six_book_inputs(tmp_path):
    from src.corpus.integrity import sha256
    bodies=tmp_path/'bodies';bodies.mkdir()
    html=tmp_path/'editions';html.mkdir()
    text='A Song\nThe sea is bright.\nThe waves are white.\nThe shore is quiet.'
    records=[]
    for number in range(6):
        gid=str(100001+number)
        source=bodies/f'pg{gid}.txt';source.write_text(text)
        edition=HTML.replace('<head>',f'<head><link rel="dcterms.isFormatOf" href="https://www.gutenberg.org/ebooks/{gid}">',1)
        (html/f'pg{gid}.html').write_text(edition)
        records.append(dict(row(text),gutenberg_id=gid,canonical_poem_id=f'P{gid}',
                            prepared_sha256=sha256(source.read_bytes()),text_transform='identity_v1'))
    return records,bodies,html


def test_six_threads_produce_identical_ordered_evidence_to_serial(tmp_path,monkeypatch):
    import json
    from threading import Barrier
    from src.corpus import cross_format
    records,bodies,html=six_book_inputs(tmp_path)
    serial=tmp_path/'serial';serial.mkdir()
    parallel=tmp_path/'parallel';parallel.mkdir()
    cross_format.verify_corpus(records,bodies,serial,html,workers=1)
    original=cross_format._verify_book
    started=Barrier(6)
    def all_workers_start(*args):
        started.wait(timeout=10)
        return original(*args)
    monkeypatch.setattr(cross_format,'_verify_book',all_workers_start)
    summary=cross_format.verify_corpus(records,bodies,parallel,html,workers=6)
    assert summary['execution']['worker_threads_used']==6
    assert summary['execution']['books_processed']==6
    for name in ('cross_format_evidence.json','edition_comparison_manifest.json','HTML_boundary_proposals.csv',
                 'remaining_boundary_review.csv','text_quality_audit.csv'):
        assert (serial/name).read_bytes()==(parallel/name).read_bytes(),name
    evidence=json.loads((parallel/'cross_format_evidence.json').read_text())
    assert [r['gutenberg_id'] for r in evidence]==sorted(r['gutenberg_id'] for r in records)
    assert len((parallel/'book_progress.jsonl').read_text().splitlines())==6


def test_failed_parallel_book_cannot_seal_a_successful_audit(tmp_path,monkeypatch):
    import pytest
    from src.corpus import cross_format
    records,bodies,html=six_book_inputs(tmp_path)
    out=tmp_path/'failed';out.mkdir()
    original=cross_format._verify_book
    def fail_one(gid,*args):
        if gid=='100003':raise RuntimeError('synthetic book failure')
        return original(gid,*args)
    monkeypatch.setattr(cross_format,'_verify_book',fail_one)
    with pytest.raises(RuntimeError,match='synthetic book failure'):
        cross_format.verify_corpus(records,bodies,out,html,workers=6)
    assert not (out/'verification_summary.json').exists()
    assert not (out/'artifact_hashes.json').exists()


def test_book_worker_count_must_be_a_positive_integer(tmp_path):
    import pytest
    from src.corpus import cross_format
    for invalid in (0,-1,True,1.5):
        with pytest.raises(ValueError,match='positive integer'):
            cross_format.verify_corpus([],tmp_path,tmp_path,workers=invalid)
    assert not list(tmp_path.iterdir())


def test_table_contents_cannot_learn_actual_verse_and_discard_earlier_works():
    html='''<h2>CONTENTS</h2><table><tr><td><a href="#first">First Song,</a></td><td>9</td></tr>
    <tr><td><a href="#year1">New Year,</a></td><td>12</td></tr><tr><td><a href="#year2">New Year,</a></td><td>20</td></tr></table>
    <h2>PASSIONAL</h2><h1>Book Title</h1><h3 id="first">First Song</h3><div class="poem">First line.\nSecond line.\nFinal line.</div>
    <h3 id="year1">New Year</h3><div class="poem">First year's work.</div>
    <h3 id="year2">New Year</h3><div class="poem">Second year's work.</div>'''
    blocks=EditionHTML(html).blocks()
    first=next(b for b in blocks if b['title_key']=='firstsong')
    assert 'First line.' in first['body'] and 'First year' not in first['body']
    assert len([b for b in blocks if b['title_key']=='newyear'])==2
