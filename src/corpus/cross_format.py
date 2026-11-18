"""Independent-format source-boundary corroboration, with no invented human review.

HTML heading/container evidence is stronger than re-running the plain-text parser,
but is still an automated source-structure check, not literary/date adjudication.
"""
from __future__ import annotations
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import current_thread
from time import perf_counter
from dataclasses import dataclass, field
from html.parser import HTMLParser
import csv
import json
from pathlib import Path
import re
import unicodedata
from src.corpus.integrity import audit_observation, sha256, source_span


def normalize(text):
    return ''.join(c for c in unicodedata.normalize('NFKC',text).casefold() if c.isalnum())


@dataclass
class Element:
    tag: str
    attrs: dict
    parent: int
    begin: int
    end: int = 0
    source_line: int = 0
    blocked: bool = False
    line_breaks: int = 0


class EditionHTML(HTMLParser):
    """Small stdlib DOM index; excludes explicit Gutenberg and annotation regions."""
    VOID={'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(self,text):
        super().__init__(convert_charrefs=True)
        self.elements=[];self.stack=[];self.fragments=[];self.links=[]
        self.feed(text);self.close()
        for index in self.stack:self.elements[index].end=len(self.fragments)
        self.headings=[i for i,e in enumerate(self.elements) if re.fullmatch('h[1-6]',e.tag) and not e.blocked and self.text(e).strip()]
        self.anchors={target for target,_ in self.links}

    def handle_starttag(self,tag,attrs):
        if tag=='br':
            for index in self.stack:self.elements[index].line_breaks+=1
            if not self.stack or not self.elements[self.stack[-1]].blocked:
                self.fragments.append('\n')
        attrs=dict(attrs);parent=self.stack[-1] if self.stack else -1
        identifier=attrs.get('id','');classes=attrs.get('class','')
        blocked=(self.elements[parent].blocked if parent>=0 else False) or tag in {'head','script','style','sup'}
        blocked=blocked or identifier in {'pg-header','pg-footer','pg-start-separator','pg-end-separator'}
        blocked=blocked or bool(re.search(r'\b(?:pagenum|pagenumber|linenum|fnanchor|footnoteref|footnote-ref|footnote)\b',classes,re.I))
        element=Element(tag,attrs,parent,len(self.fragments),source_line=self.getpos()[0],blocked=blocked)
        index=len(self.elements);self.elements.append(element)
        if tag=='a' and attrs.get('href','').startswith('#'):
            self.links.append((attrs['href'][1:],index))
        if tag not in self.VOID:self.stack.append(index)
        else:element.end=len(self.fragments)

    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in self.VOID:self.handle_endtag(tag)

    def handle_endtag(self,tag):
        for position in range(len(self.stack)-1,-1,-1):
            if self.elements[self.stack[position]].tag==tag:
                for index in self.stack[position:]:self.elements[index].end=len(self.fragments)
                element=self.elements[self.stack[position]]
                if tag in ('span','a') and 'page' in element.attrs.get('class','').split():
                    marker=''.join(self.fragments[element.begin:element.end]).strip()
                    if re.fullmatch(r'\[Page\s+[0-9IVXLCDM]+\]',marker,re.I):
                        # Some editions use class="page" for a literal folio.
                        # Never suppress a whole page or arbitrary verse in that class.
                        for index in range(element.begin,element.end):self.fragments[index]=''
                        element.blocked=True
                del self.stack[position:]
                return

    def handle_data(self,data):
        if not self.stack or not self.elements[self.stack[-1]].blocked:
            self.fragments.append(data)

    def text(self,element):
        return ' '.join(self.fragments[element.begin:element.end])

    def ancestors(self,index):
        while index>=0:
            yield self.elements[index]
            index=self.elements[index].parent

    def blocks(self):
        blocks=[]
        for position,index in enumerate(self.headings):
            heading=self.elements[index];level=int(heading.tag[1])
            stop=len(self.fragments);next_heading=None
            for following in self.headings[position+1:]:
                candidate=self.elements[following]
                if int(candidate.tag[1])<=level:
                    stop=candidate.begin;next_heading=following;break
            if stop<=heading.end:continue
            stop,marker,marker_line=self.boundary_marker(heading.end,stop)
            text=self.text(heading).strip()
            body=' '.join(self.fragments[heading.end:stop])
            # Poem-specific markup must occur after this heading, not merely elsewhere in the book.
            verse_nodes=[e for e in self.elements if heading.end<=e.begin<stop and not e.blocked
                and re.search(r'(?:^|[-_\s])(?:poem|poetry|stanza|verse|drama)(?:$|[-_\s])',e.attrs.get('class',''),re.I)]
            references=[]
            for target,link in self.links:
                if normalize(self.text(self.elements[link]))!=normalize(text):continue
                if heading.attrs.get('id')==target or any(e.attrs.get('id')==target for e in self.ancestors(index)):
                    references.append(target)
                else:
                    # A zero-width named anchor immediately before the heading is common.
                    for e in self.elements:
                        if e.attrs.get('id',e.attrs.get('name'))==target and ((heading.begin<=e.begin<=e.end<=heading.end) or (e.end<=heading.begin and not normalize(''.join(self.fragments[e.end:heading.begin])))):
                            references.append(target);break
            blocks.append(dict(title=text,title_key=normalize(text),body=body,full=text+' '+body,
                html_heading_line=heading.source_line,heading_tag=heading.tag,heading_id=heading.attrs.get('id',''),
                next_heading=marker or (self.text(self.elements[next_heading]).strip() if next_heading is not None else None),
                next_heading_line=marker_line or (self.elements[next_heading].source_line if next_heading is not None else None),
                verse_containers=len(verse_nodes),explicit_verse_paragraphs=sum(e.tag=='p' and e.line_breaks>=3 and not self.text(e).strip().startswith('[') for e in self.elements if heading.end<=e.begin<stop and not e.blocked),preformatted_verse_blocks=sum(e.tag=='pre' and len([x for x in self.text(e).splitlines() if x.strip()])>=3 for e in self.elements if heading.end<=e.begin<stop and not e.blocked),
                toc_targets=sorted(set(references))))
        toc_blocks=self.toc_heading_blocks()
        superseded={b['html_heading_line'] for b in toc_blocks} | getattr(self,'_toc_excluded_heading_lines',set())
        blocks=[b for b in blocks if b['html_heading_line'] not in superseded]
        blocks.extend(toc_blocks)
        blocks.extend(self.toc_paragraph_blocks())
        blocks.extend(self.explicit_rhyme_blocks())
        for b in blocks:
            current=b['title'].strip();following=(b.get('next_heading') or '').strip()
            bare_current=re.sub(r'^\d+\s+|\s+\d+$','',current).strip()
            bare_following=re.sub(r'^\d+\s+|\s+\d+$','',following).strip()
            if (current!=bare_current or following!=bare_following) and len(normalize(bare_current))>=3 and normalize(bare_current)==normalize(bare_following):
                b['boundary_ambiguous']=True
                b['boundary_ambiguity_reason']='repeated_title_with_folio_is_not_an_independent_work_ending'
            alias=re.sub(r'^\s*[IVXLCDM]+[.)]?\s*\n\s*','',b['title'])
            b['title_alias_key']=self.toc_entry_key(alias)
        return blocks

    @staticmethod
    def toc_entry_key(text):
        text=re.sub(r"(?:\.\s*){2,}\s*\d*\s*$",'',text.strip())
        # Printed date/location qualifiers can be absent from the contents.
        # Keep them in the actual text, but do not lose the next work boundary.
        text=re.sub(r'\s+\[[^\[\]]*\b(?:17|18|19|20)\d{2}\b[^\[\]]*\]\s*$', '', text)
        return normalize(text)

    def toc_heading_blocks(self):
        """Use an explicit contents list to handle inconsistent HTML heading levels.

        Bare, uniquely occurring TOC titles define work starts. Numeric page
        headers do not; internal headings absent from the TOC stay inside a work.
        Duplicated generic titles are left to the original comparison/review path.
        """
        contents=next((e for e in self.elements if not e.blocked and e.tag in ('p','h1','h2','h3','h4','h5','h6')
            and normalize(self.text(e)) in ('contents','tableofcontents','index')),None)
        if contents is None:return []
        # Learn titles only from the contents region. Scanning into the verse
        # can mistake a later repeated title for the beginning of the collection.
        following=[self.elements[i] for i in self.headings if self.elements[i].begin>=contents.end]
        if not following:return []
        toc_stop=following[0].begin
        keys=set()
        for e in self.elements:
            if e.blocked or not contents.end<=e.begin<toc_stop or e.tag not in ('p','pre','li','td','a'):continue
            text=self.text(e).strip()
            for line in text.splitlines():
                cleaned=self.toc_entry_key(line)
                if cleaned and len(line.split())<=24 and not re.fullmatch(r'[IVXLCDM\d.\s]+',line,re.I):keys.add(cleaned)
        first=next((e for e in following if self.toc_entry_key(self.text(e)) in keys),None)
        if first is None:return []
        self._toc_excluded_heading_lines={self.elements[i].source_line for i in self.headings if self.elements[i].begin<first.begin}
        for index in self.headings:
            element=self.elements[index]
            label=self.text(element).strip()
            stripped=re.sub(r'^\d+\s+|\s+\d+$','',label).strip()
            if self.toc_entry_key(label) not in keys and self.toc_entry_key(stripped) in keys and label!=stripped:
                self._toc_excluded_heading_lines.add(element.source_line)
        headings=[self.elements[i] for i in self.headings if self.elements[i].begin>=first.begin and
            self.toc_entry_key(self.text(self.elements[i])) in keys]
        counts=Counter(self.toc_entry_key(self.text(e)) for e in headings)
        blocks=[]
        for i,e in enumerate(headings):
            if counts[self.toc_entry_key(self.text(e))]!=1:continue
            stop=headings[i+1].begin if i+1<len(headings) else len(self.fragments)
            next_title=self.text(headings[i+1]).strip() if i+1<len(headings) else None
            next_line=headings[i+1].source_line if i+1<len(headings) else None
            stop,marker,marker_line=self.boundary_marker(e.end,stop)
            if marker:next_title,next_line=marker,marker_line
            # A running page header immediately before the next actual work is metadata.
            if i+1<len(headings):
                for h in (self.elements[j] for j in self.headings):
                    if not e.end<h.begin<h.end<=stop:continue
                    label=self.text(h).strip()
                    stripped=re.sub(r'^\d+\s+|\s+\d+$','',label).strip()
                    if normalize(stripped)==normalize(next_title or '') and label!=stripped and not normalize(''.join(self.fragments[h.end:stop])):
                        stop=h.begin;next_line=h.source_line;break
            title=self.text(e).strip();body=' '.join(self.fragments[e.end:stop])
            if i+1==len(headings):
                unknown=[self.elements[j] for j in self.headings if e.end<self.elements[j].begin<stop and
                    self.toc_entry_key(self.text(self.elements[j])) not in keys and
                    not re.fullmatch(r'[IVXLCDM\d.\s]+',self.text(self.elements[j]).strip(),re.I) and
                    not re.match(r'^\d+\s|.*\s\d+$',self.text(self.elements[j]).strip())]
                if unknown:
                    # The contents may omit appended poems or variants. Never let
                    # its last entry absorb these solely because heading levels vary.
                    self._toc_excluded_heading_lines.add(e.source_line)
                    blocks.append(dict(title=title,title_key=normalize(title),body='',full=title,
                        html_heading_line=e.source_line,heading_tag='TOC-heading-boundary-ambiguous',heading_id=e.attrs.get('id',''),
                        next_heading=self.text(unknown[0]).strip(),next_heading_line=unknown[0].source_line,
                        verse_containers=0,explicit_verse_paragraphs=0,preformatted_verse_blocks=0,
                        toc_targets=['exact_HTML_contents_title'],boundary_ambiguous=True))
                    continue
            scoped=[n for n in self.elements if e.end<=n.begin<stop and not n.blocked]
            blocks.append(dict(title=title,title_key=normalize(title),body=body,full=title+' '+body,
                html_heading_line=e.source_line,heading_tag='TOC-defined-heading',heading_id=e.attrs.get('id',''),
                next_heading=next_title,next_heading_line=next_line,toc_targets=['exact_HTML_contents_title'],
                verse_containers=sum(bool(re.search(r'(?:^|[-_\s])(?:poem|poetry|stanza|verse|drama)(?:$|[-_\s])',n.attrs.get('class',''),re.I)) for n in scoped),
                explicit_verse_paragraphs=sum(n.tag=='p' and n.line_breaks>=3 and not self.text(n).strip().startswith('[') for n in scoped),
                preformatted_verse_blocks=sum(n.tag=='pre' and len([line for line in self.text(n).splitlines() if line.strip()])>=3 for n in scoped)))
        return blocks

    def explicit_rhyme_blocks(self):
        # Explicit publisher unit IDs, not arbitrary stanza containers.
        units=[e for e in self.elements if not e.blocked and 'rhyme' in e.attrs.get('class','').split()
               and e.attrs.get('id','').startswith('rhyme')]
        blocks=[]
        for i,e in enumerate(units):
            text=self.text(e).strip()
            blocks.append(dict(title=text.splitlines()[0].strip(),title_key='',body=text,full=text,headingless_unit=True,
                html_heading_line=e.source_line,heading_tag='explicit-rhyme-container',heading_id=e.attrs['id'],
                next_heading=units[i+1].attrs['id'] if i+1<len(units) else 'explicit_container_close',
                next_heading_line=units[i+1].source_line if i+1<len(units) else None,
                verse_containers=1,explicit_verse_paragraphs=1,preformatted_verse_blocks=0,
                toc_targets=[e.attrs['id']] if e.attrs['id'] in self.anchors else []))
        return blocks

    def boundary_marker(self,start,stop):
        for e in self.elements:
            if e.tag!='p' or e.blocked or not start<e.begin<stop or e.begin<.7*len(self.fragments):continue
            if normalize(self.text(e)) in ('endoforiginaltext','theend','biographicalnote','advertisementsofbooksbythesameauthor'):
                return e.begin,self.text(e).strip(),e.source_line
        return stop,None,None

    def toc_paragraph_blocks(self):
        """Corroborate generated-HTML paragraph titles with its own contents list.

        A plain-text parser heading is never used to select these boundaries.
        Only repeated standalone titles independently present in the HTML TOC
        qualify. This verifies the heading block, not the literary genre.
        """
        elements=[e for e in self.elements if e.tag in ('p','h1','h2','h3','h4','h5','h6') and not e.blocked]
        contents=next((i for i,e in enumerate(elements) if normalize(self.text(e)) in ('contents','tableofcontents')),None)
        if contents is None:return []
        seen=set();begin=None
        for i in range(contents+1,len(elements)):
            e=elements[i];text=self.text(e).strip();key=normalize(text)
            lines=[x.strip() for x in text.splitlines() if x.strip()]
            if e.tag=='p' and key in seen and len(lines)==1 and re.search(r'margin-top:\s*[23456789](?:\.\d+)?em',e.attrs.get('style','')):
                begin=i;break
            if len(lines)>1:
                seen.update(normalize(x) for x in lines if 1<=len(x.split())<=20)
            elif e.tag=='p' and 1<=len(text.split())<=20:
                seen.add(key)
        if begin is None:return []
        titles=[]
        for e in elements[begin:]:
            text=self.text(e).strip();lines=[x.strip() for x in text.splitlines() if x.strip()]
            if e.tag=='p' and len(lines)==1 and normalize(text) in seen and normalize(text) and not re.fullmatch(r'[IVXLCDM\d.]+',text.strip(),re.I):
                titles.append(e)
        blocks=[]
        for i,e in enumerate(titles):
            stop=titles[i+1].begin if i+1<len(titles) else len(self.fragments)
            stop,marker,marker_line=self.boundary_marker(e.end,stop)
            # A trailing section heading with no following verse belongs to the next section.
            trailing=[h for h in self.elements if h.tag in ('h1','h2','h3','h4','h5','h6')
                and e.end<h.begin<h.end<=stop and not normalize(''.join(self.fragments[h.end:stop]))]
            if trailing:
                last=trailing[0];stop=last.begin;marker=self.text(last).strip();marker_line=last.source_line
            verse_paragraphs=sum(n.tag=='p' and e.end<=n.begin<stop and len([x for x in self.text(n).splitlines() if x.strip()])>=3
                                 for n in self.elements if not n.blocked)
            body=' '.join(self.fragments[e.end:stop]);title=self.text(e).strip()
            blocks.append(dict(title=title,title_key=normalize(title),body=body,full=title+' '+body,
                html_heading_line=e.source_line,heading_tag='TOC-corroborated-p',heading_id=e.attrs.get('id',''),
                next_heading=marker or (self.text(titles[i+1]).strip() if i+1<len(titles) else None),
                next_heading_line=marker_line or (titles[i+1].source_line if i+1<len(titles) else None),
                verse_containers=verse_paragraphs,explicit_verse_paragraphs=verse_paragraphs,preformatted_verse_blocks=0,toc_targets=['HTML_contents_exact_title']))
        return blocks


def compare_observation(row,blocks,html_hash):
    result=dict(canonical_poem_id=row.get('canonical_poem_id'),gutenberg_id=row.get('gutenberg_id',row.get('pg_id')),
        poem_title=row.get('poem_title'),start_line=row.get('start_line'),end_line=row.get('end_line'),
        prepared_sha256=row.get('prepared_sha256'),html_sha256=html_hash,
        method='automated_cross_format_boundary',human_verified=False)
    title=normalize(row.get('poem_title',''));source=normalize(row.get('poem_text',''))
    candidates=[b for b in blocks if b['title_key']==title or b.get('title_alias_key')==title or
                (b.get('headingless_unit') and normalize(b['body'])==source)]
    if not candidates:
        # Only exact source-heading text is eligible; no fuzzy title guess creates a pass.
        first_lines=[normalize(x) for x in row.get('poem_text','').splitlines()[:4] if x.strip()]
        candidates=[b for b in blocks if (b['title_key'] in first_lines and len(b['title_key'])>=4) or (b.get('title_alias_key') in first_lines and len(b.get('title_alias_key',''))>=4)]
    comparisons=[]
    for b in candidates:
        from src.quality_gate import clean_poem_text
        full=normalize(clean_poem_text(b['body'] if b.get('headingless_unit') else b['title']+'\n'+b['body']));body=normalize(clean_poem_text(b['body']))
        variants={source}
        if b['title_key'] and source.startswith(b['title_key']):variants.add(source[len(b['title_key']):])
        alias=b.get('title_alias_key','')
        if alias and source.startswith(alias):variants.add(source[len(alias):])
        match=source==full or body in variants
        excerpt={k:v for k,v in b.items() if k not in ('body','full','title_key')}
        excerpt.update(html_normalized_chars=len(body),source_normalized_chars=len(source),exact_full_work_match=match,
            html_opening=b['body'][:250],html_ending=b['body'][-350:])
        markup = not b.get('boundary_ambiguous') and (b['verse_containers'] or b.get('explicit_verse_paragraphs',0) or (b.get('preformatted_verse_blocks',0) and b['toc_targets']))
        if b['title_key'] in ('contents','tableofcontents','listofillustrations','preface','introduction','notes'):
            markup = False
        if match and markup and (b['toc_targets'] or b['next_heading']):
            result.update(status='STRUCTURALLY_CORROBORATED',reason='exact_complete_HTML_heading_block_with_verse_markup',evidence=excerpt)
            return result
        if match:
            excerpt['comparison']='exact_block_but_insufficient_independent_verse_or_boundary_markup'
        elif any(v and v in body and len(body)>len(v) for v in variants):
            excerpt['comparison']='source_is_partial_HTML_work'
        elif body and body in source and len(source)>len(body):
            excerpt['comparison']='source_contains_more_than_HTML_work'
        else:excerpt['comparison']='edition_or_extraction_text_difference'
        comparisons.append(excerpt)
    if comparisons:
        result.update(status='REVIEW_REQUIRED',reason='HTML_boundary_or_text_comparison_needs_review',comparisons=comparisons)
    else:
        result.update(status='UNRESOLVED',reason='no_exact_independent_HTML_poem_heading')
    return result


def _verify_book(gid,records,bodies,html_dir,quality_by_id):
    """Read one edition; return independent results without writing shared files."""
    from src.corpus import source_profiles
    results=[];editions=[];proposals=[]
    path=html_dir/f'pg{gid}.html'
    if not path.exists():
        results.extend(dict(canonical_poem_id=r.get('canonical_poem_id'),gutenberg_id=gid,poem_title=r['poem_title'],
            status='UNRESOLVED',reason='HTML_edition_unavailable',human_verified=False) for r in records);return results,editions,proposals
    data=path.read_bytes();text=data.decode('utf-8-sig');html_hash=sha256(data)
    identity=re.search(r'rel=["\']dcterms\.isFormatOf["\'][^>]*href=["\']https?://(?:www\.)?gutenberg\.org/ebooks/(\d+)',text,re.I)
    if identity is None or identity.group(1)!=gid:
        results.extend(dict(canonical_poem_id=r.get('canonical_poem_id'),gutenberg_id=gid,poem_title=r['poem_title'],
            status='ERROR',reason='HTML_edition_identity_mismatch',human_verified=False) for r in records)
        return results,editions,proposals
    parsed=EditionHTML(text);blocks=parsed.blocks()
    try:
        proposals.extend(dict(**proposal,html_sha256=html_hash) for proposal in propose_boundaries(gid,blocks,records,bodies))
    except ValueError as exc:
        editions.append(dict(gutenberg_id=gid,proposal_mapping_status='ERROR',reason=str(exc)))
    editions.append(dict(gutenberg_id=gid,html_sha256=html_hash,html_path=str(path.resolve()),heading_blocks=len(blocks),observations=len(records)))
    for row in records:
        source_audit=audit_observation(row,bodies)
        if source_audit.get('reason')=='non_poem_or_unrecognized_source_region':
            results.append(dict(canonical_poem_id=row.get('canonical_poem_id'),gutenberg_id=gid,poem_title=row['poem_title'],
                status='EXCLUDED_TEXTUAL_VARIANT' if source_audit.get('region_type')=='textual_variant' else 'EXCLUDED_CONFIRMED_NON_POEM',
                reason='linked_variant_not_independent_work' if source_audit.get('region_type')=='textual_variant' else 'source_checked_non_poem_region',human_verified=False))
            continue
        if source_audit.get('reason')=='incomplete_work':
            expected=source_audit['completeness']
            results.append(dict(canonical_poem_id=row.get('canonical_poem_id'),gutenberg_id=gid,poem_title=row['poem_title'],
                status='CONFIRMED_BOUNDARY_DEFECT',reason='checked_source_work_boundary_mismatch',
                actual_start=int(row['start_line']),actual_end=int(row['end_line']),
                expected_start=expected['expected_start'],expected_end=expected['expected_end'],human_verified=False))
            continue
        if source_audit.get('reconstruction_status')!='PASS':
            results.append(dict(canonical_poem_id=row.get('canonical_poem_id'),gutenberg_id=gid,poem_title=row['poem_title'],
                status='ERROR',reason='source_reconstruction_failed',human_verified=False));continue
        profile=source_profiles.get_profile(gid,source_audit['prepared_sha256'])
        if profile and not any(w['start']==int(row['start_line']) and w['end']==int(row['end_line']) for w in profile['proposed_works']):
            overlaps=[dict(title=w.get('title') or f"source work {w['start']}-{w['end']}",start=w['start'],end=w['end'],completeness_note=w.get('completeness_note','')) for w in profile['proposed_works']
                if int(row['start_line'])<=w['end'] and int(row['end_line'])>=w['start']]
            if overlaps:
                results.append(dict(canonical_poem_id=row.get('canonical_poem_id'),gutenberg_id=gid,poem_title=row['poem_title'],
                    status='SOURCE_LAYOUT_REASSEMBLY_REQUIRED',reason='legacy_observation_does_not_match_proposed_full_source_unit',
                    proposed_source_units=overlaps,human_verified=False))
                continue
        result=compare_observation(row,blocks,html_hash)
        q=quality_by_id[str(row['canonical_poem_id'])]
        result['text_quality_status']=q['status']
        result['text_quality_flags']=q['flags']
        if result['status']=='STRUCTURALLY_CORROBORATED' and q['status']!='pass':
            result.update(boundary_comparison='STRUCTURALLY_CORROBORATED',status='REVIEW_REQUIRED',reason='complete_HTML_block_with_text_quality_flags')
        results.append(result)
    return results,editions,proposals


def _timed_book(gid,records,bodies,html_dir,quality_by_id):
    started=perf_counter()
    result=_verify_book(gid,records,bodies,html_dir,quality_by_id)
    execution=dict(gutenberg_id=gid,observations=len(records),thread=current_thread().name,
                   elapsed_seconds=round(perf_counter()-started,6))
    return result,execution


def verify_corpus(rows,bodies,out,html_dir=None,workers=1):
    if isinstance(workers,bool) or not isinstance(workers,int) or workers<1:
        raise ValueError("workers must be a positive integer")
    from src import quality_gate
    from src.corpus import integrity, source_profiles
    code_files=[Path(__file__),Path(integrity.__file__),Path(quality_gate.__file__),integrity.RULES,
                Path(source_profiles.__file__),source_profiles.PROFILES]
    code_snapshots={path:path.read_bytes() for path in code_files}
    code_manifest={path.name:sha256(data) for path,data in code_snapshots.items()}
    code_dir=out/'verification_code';code_dir.mkdir(exist_ok=False)
    for path,data in code_snapshots.items():(code_dir/path.name).write_bytes(data)
    grouped=defaultdict(list)
    for row in rows:grouped[str(row.get('gutenberg_id',row.get('pg_id')))].append(row)
    results=[];editions=[];proposals=[]
    from src.quality_gate import CorpusQualityGate
    quality=CorpusQualityGate().audit_dataframe(__import__('pandas').DataFrame(rows))
    quality_by_id={str(r['canonical_poem_id']):r for r in quality.to_dict('records')}
    quality.to_csv(out/'text_quality_audit.csv',index=False)
    ordered_books=sorted(grouped.items(),key=lambda x:int(x[0]))
    by_book={};execution=[];started=perf_counter()
    cache=html_dir or out/'html'
    # Workers only read sources. One coordinator owns progress and final outputs.
    with (out/'book_progress.jsonl').open('w',encoding='utf-8') as progress:
        def collect(gid,completed):
            result,book_execution=completed
            by_book[gid]=result;execution.append(book_execution)
            progress.write(json.dumps(book_execution)+'\n');progress.flush()
            print(f'Compared PG{gid}: {book_execution["observations"]} observations '
                  f'[{book_execution["thread"]}] ({len(execution)}/{len(ordered_books)} books)',flush=True)
        if workers==1:
            for gid,records in ordered_books:
                collect(gid,_timed_book(gid,records,bodies,cache,quality_by_id))
        else:
            with ThreadPoolExecutor(max_workers=workers,thread_name_prefix='poem-book') as pool:
                pending={pool.submit(_timed_book,gid,records,bodies,cache,quality_by_id):gid
                         for gid,records in ordered_books}
                for future in as_completed(pending):
                    collect(pending[future],future.result())
    # Completion order must never change scientific evidence or proposal ordering.
    for gid,_ in ordered_books:
        book_results,book_editions,book_proposals=by_book[gid]
        results.extend(book_results);editions.extend(book_editions);proposals.extend(book_proposals)
    runtime=dict(executor='ThreadPoolExecutor' if workers>1 else 'serial',workers_requested=workers,
                 worker_threads_used=len({b['thread'] for b in execution}),books_processed=len(execution),
                 elapsed_seconds=round(perf_counter()-started,6),
                 books=sorted(execution,key=lambda b:int(b['gutenberg_id'])))
    if any(path.read_bytes()!=data for path,data in code_snapshots.items()):
        raise RuntimeError('Verifier code or evidence profiles changed during verification; use a fresh output directory')
    (out/'execution_manifest.json').write_text(json.dumps(runtime,indent=2)+'\n')
    (out/'cross_format_evidence.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
    (out/'edition_comparison_manifest.json').write_text(json.dumps(editions,indent=2)+'\n')
    if proposals:
        with (out/'HTML_boundary_proposals.csv').open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(proposals[0]));writer.writeheader();writer.writerows(proposals)
    counts=Counter(r['status'] for r in results)
    summary=dict(observations=len(rows),status_counts=dict(counts),independent_human_reviews=0,
        unique_HTML_blocks_mapped_to_source=len(proposals),boundary_or_missing_unit_proposals=sum(r['relationship']=='boundary_or_missing_unit_proposal' for r in proposals),
        interpretation='Automated corroboration of full source boundaries, not independent literary or date verification.')
    summary['verification_code_hashes']=code_manifest
    summary['execution']={k:v for k,v in runtime.items() if k!='books'}
    (out/'verification_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    with (out/'remaining_boundary_review.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['canonical_poem_id','gutenberg_id','poem_title','status','reason'],extrasaction='ignore')
        writer.writeheader();writer.writerows(r for r in results if r['status']!='STRUCTURALLY_CORROBORATED')
    from src.run_registry import seal_artifacts
    seal_artifacts(out)
    return summary


def normalized_positions(text):
    """Alphanumeric comparison text plus exact original character locations."""
    from array import array
    positions=array('I');characters=[]
    for index,char in enumerate(text):
        for normalized in unicodedata.normalize('NFKC',char).casefold():
            if normalized.isalnum():
                characters.append(normalized);positions.append(index)
    joined=''.join(characters)
    if joined!=normalize(text):
        raise ValueError('Unicode composition prevents exact source-position mapping')
    return joined,positions


def propose_boundaries(gid,blocks,records,bodies):
    """Propose only unique, exact, complete HTML blocks in the frozen plain text.

    A proposed block is not automatically a canonical independent literary work.
    Its relationship to existing units and any sequence/narrative policy is recorded.
    """
    from bisect import bisect_right
    path=bodies/f'pg{gid}.txt';text=path.read_text(encoding='utf-8')
    normalized,positions=normalized_positions(text)
    line_starts=[0]+[m.end() for m in re.finditer('\n',text)]
    proposals=[];seen=set()
    for block in blocks:
        if block.get('boundary_ambiguous'):continue
        markup=block['verse_containers'] or block.get('explicit_verse_paragraphs',0) or (block.get('preformatted_verse_blocks',0) and block['toc_targets'])
        if not markup or not (block['next_heading'] or block['toc_targets']):continue
        if block['title_key'] in ('contents','tableofcontents','preface','introduction','notes','listofillustrations'):continue
        if not block.get('headingless_unit') and re.fullmatch(r'[IVXLCDM\d\s.]+',block['title'],re.I):continue
        target=normalize(block['full'])
        if len(target)<30:continue
        offset=normalized.find(target)
        if offset<0 or normalized.find(target,offset+1)>=0:continue
        start=bisect_right(line_starts,positions[offset]);end=bisect_right(line_starts,positions[offset+len(target)-1])
        if (start,end) in seen:continue
        span=source_span(path,start,end)
        if normalize(span['source_text'])!=target:continue
        seen.add((start,end))
        overlaps=[r for r in records if int(r['start_line'])<=end and int(r['end_line'])>=start]
        exact=[r for r in overlaps if normalize(r['poem_text'])==target]
        policy_review=any(r.get('unit_type') in ('narrative_work','poem_sequence','verse_drama','canto','part','dramatic_fragment') or
            r.get('source_type')=='book_length_poem_or_sequence' for r in overlaps)
        proposals.append(dict(gutenberg_id=gid,poem_title=block['title'],start_line=start,end_line=end,
            prepared_sha256=span['prepared_sha256'],source_span_sha256=span['source_span_sha256'],
            html_heading_line=block['html_heading_line'],next_heading=block['next_heading'],
            current_canonical_ids_json=json.dumps([r['canonical_poem_id'] for r in overlaps]),
            relationship='existing_exact_complete_block' if exact else 'boundary_or_missing_unit_proposal',
            literary_unit_policy='review_sequence_or_narrative_policy' if policy_review else 'independent_unit_not_yet_adjudicated',
            human_verified='false',boundary_verified='false',is_complete='false',
            source_text=span['source_text']))
    return proposals
