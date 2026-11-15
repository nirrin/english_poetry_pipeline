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
