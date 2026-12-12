"""Source-backed region, reconstruction, and completeness gates.

Machine checks never imply independent human review. Character offsets are Unicode
code-point offsets into the exact UTF-8 prepared source, not raw Gutenberg bytes.
"""
from __future__ import annotations
from functools import lru_cache
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RULES = Path(__file__).with_name('review13_sources.json')


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@lru_cache(maxsize=4)
def _rules_at_revision(path, mtime):
    return json.loads(Path(path).read_text(encoding='utf-8'))

def load_rules() -> dict:
    return _rules_at_revision(str(RULES), RULES.stat().st_mtime_ns) if RULES.exists() else {}

# Keep source bodies and their line-offset tables bounded in memory. Reviewed
# spans are ordinarily grouped by Gutenberg ID, so a small working set preserves
# reuse while avoiding a 150-book cache that can consume hundreds of megabytes.
@lru_cache(maxsize=16)
def _source_at_revision(path,mtime,size):
    data=Path(path).read_bytes()
    text=data.decode('utf-8')
    lines=text.splitlines(keepends=True)
    offsets=[0]
    for line in lines: offsets.append(offsets[-1]+len(line))
    return text,offsets,sha256(data)



def source_span(path: Path, start: int, end: int) -> dict:
    stat=path.stat()
    text,offsets,source_hash=_source_at_revision(str(path),stat.st_mtime_ns,stat.st_size)
    if not 1 <= start <= end < len(offsets):
        raise ValueError(f'invalid source span {path.name}:{start}-{end}')
    a, b = offsets[start-1],offsets[end]
    excerpt = text[a:b].rstrip('\r\n')
    return dict(prepared_sha256=source_hash, source_start_char=a,
                source_end_char=a + len(excerpt), source_span_sha256=sha256(excerpt.encode()),
                source_text=excerpt, start_line=start, end_line=end)


def region_type(gid: str, start: int, end: int, source_hash: str) -> str:
    rule = load_rules().get(str(gid), {})
    if rule and rule['prepared_sha256'] != source_hash:
        return 'unknown_source_revision'
    hits = [r['type'] for r in rule.get('regions', [])
            if start <= r['end'] and end >= r['start']]
    return hits[0] if len(set(hits)) == 1 else ('mixed' if hits else 'unknown')


def completeness(gid: str, title: str, start: int, end: int, source_hash: str) -> dict:
    rule = load_rules().get(str(gid), {})
    if rule and rule['prepared_sha256'] != source_hash:
        return dict(status='ERROR', reason='source_revision_mismatch')
    matches = [w for w in rule.get('works', [])
               if title.strip().casefold().rstrip('.') == w['title'].casefold().rstrip('.')]
    exact = [w for w in matches if start == w['start'] and end == w['end']]
    overlapping = [w for w in matches if start <= w['end'] and end >= w['start']]
    candidates = exact or overlapping or matches
    if len(candidates) == 1:
        work = candidates[0]
        scope = work.get('completeness_scope', 'source_work')
        if exact and scope not in ('source_work','source_parent_sequence','source_fragment','review_required'):
            return dict(status='INSUFFICIENT_DATA',reason='unknown_completeness_scope',
                        expected_start=work['start'],expected_end=work['end'])
        if exact and work.get('completeness_scope') in ('source_fragment','review_required'):
            return dict(status='INSUFFICIENT_DATA',reason='documented_source_fragment' if work['completeness_scope']=='source_fragment' else 'boundary_review_required',
                        expected_start=work['start'],expected_end=work['end'])
        return dict(status='PASS' if exact else 'FAIL', reason='source_checked_work_boundary',
                    expected_start=work['start'], expected_end=work['end'])
    if candidates:
        return dict(status='INSUFFICIENT_DATA', reason='ambiguous_repeated_work_title')
    return dict(status='INSUFFICIENT_DATA', reason='no_checked_end_of_work_evidence')


def audit_observation(row: dict, bodies: Path) -> dict:
    gid = str(row.get('gutenberg_id', row.get('pg_id', ''))).strip()
    result = dict(canonical_poem_id=row.get('canonical_poem_id', row.get('occurrence_id', '')),
                  gutenberg_id=gid, poem_title=row.get('poem_title', ''), status='INSUFFICIENT_DATA')
    try:
        start, end = int(row['start_line']), int(row['end_line'])
        span = source_span(resolve_source(bodies,gid), start, end)
        result.update({k: v for k, v in span.items() if k != 'source_text'})
        result['region_type'] = region_type(gid, start, end, span['prepared_sha256'])
        result['completeness'] = completeness(gid, result['poem_title'], start, end, span['prepared_sha256'])
        if result['region_type'] not in ('unknown', 'poem_body'):
            result.update(status='FAIL', reason='non_poem_or_unrecognized_source_region')
            return result
        if result['completeness']['status'] == 'FAIL':
            result.update(status='FAIL',reason='incomplete_work')
            return result
        expected = row.get('prepared_sha256')
        if expected and expected != span['prepared_sha256']:
            raise ValueError('prepared source hash mismatch')
        # A reconstructable raw span is not enough: verify the exact model text too.
        model_text = row.get('poem_text')
        if model_text is not None:
            transform = row.get('text_transform', '')
            if transform in ('source_profile_v1','source_profile_v2','source_profile_v3','source_profile_v3_identity'):
                from src.corpus.source_profiles import prepare_span, model_view
                profiled,version,identity=prepare_span(span['source_text'],gid,start,end,span['prepared_sha256'])
                if version!=transform or row.get('source_profile_id')!=identity:
                    raise ValueError('Missing or changed source-layout profile identity')
                reconstructed = model_view(profiled, transform)
            elif transform == 'clean_poem_text_v1':
                from src.quality_gate import clean_poem_text
                reconstructed = re.sub(r'\[Illustration(?::[^\]]*)?\]', '', span['source_text'], flags=re.I).strip('\n')
                reconstructed = re.sub(r'\n{3,}', '\n\n', clean_poem_text(reconstructed))
            elif transform == 'identity_v1':
                reconstructed = span['source_text']
            else:
                result['reason'] = 'missing_versioned_text_transform'
                return result
            if reconstructed != model_text:
                raise ValueError('model text does not reconstruct from source span')
            result['model_text_sha256'] = sha256(model_text.encode())
            result['reconstruction_status'] = 'PASS'
        checked = result['completeness']['status']
        if checked == 'FAIL':
            result.update(status='FAIL', reason='incomplete_work')
        elif checked == 'PASS':
            result.update(status='PASS', reason='source_checked_boundary')
        elif result['completeness'].get('reason') in (
                'documented_source_fragment','boundary_review_required','unknown_completeness_scope'):
            # An explicit source-rule hold needs a revised source adjudication;
            # inherited verification flags cannot override it.
            result['reason']=result['completeness']['reason']
        elif (str(row.get('boundary_verified', row.get('extraction_verified', ''))).lower() == 'true'
              and str(row.get('is_complete', '')).lower() == 'true'
              and str(row.get('verification_method', '')) == 'independent_source_review'
              and row.get('reviewer') and row.get('boundary_evidence') and expected):
            result.update(status='PASS', reason='independent_source_review')
        else:
            result['reason'] = 'missing_independent_completeness_evidence'
    except (OSError, ValueError, KeyError, TypeError) as exc:
        result.update(status='ERROR', reason=str(exc))
    return result


def repair_segments(lines: list[str], gid: str, segments: list[tuple]) -> list[tuple]:
    """Apply edition-hash-bound work boundaries and remove typed non-poem regions."""
    # Parser input is splitlines(); hash validation uses a separate canonical lines hash.
    rule = load_rules().get(str(gid), {})
    if not rule or sha256('\n'.join(lines).encode()) != rule['lines_sha256']:
        return segments
    from src.corpus.source_profiles import get_profile
    profile=get_profile(gid,rule['prepared_sha256'])
    proposed=profile.get('proposed_works',[]) if profile else []
    works=list({(w['start'],w['end']):w for w in proposed+rule.get('works', [])}.values())
    kept = []
    for start, end, title in segments:
        if any(start <= w['end'] and end >= w['start'] for w in works):
            continue
        if any(start <= r['end'] and end >= r['start'] for r in rule.get('regions', [])
               if r['type'] != 'poem_body'):
            continue
        kept.append((start, end, title))
    kept.extend((w['start'], w['end'], w['title']) for w in works)
    return sorted(kept)


def source_model_mapping(source_text: str, model_text: str) -> list[dict]:
    """Map unchanged model passages to source offsets; record inserted/deleted ranges.

    Offsets are local to the extracted source span and exact model text. A passage
    spanning a rewrite must be checked in the frozen source; it cannot be cited as
    one unchanged source quote.
    """
    if source_text == model_text:
        return [dict(operation='equal', source_start=0, source_end=len(source_text),
                     model_start=0, model_end=len(model_text))]

    from difflib import SequenceMatcher
    return [dict(operation=tag,source_start=a,source_end=b,model_start=c,model_end=d)
            for tag,a,b,c,d in SequenceMatcher(None,source_text,model_text,autojunk=False).get_opcodes()]


def resolve_source(bodies: Path, gid: str) -> Path:
    direct=bodies/f'pg{gid}.txt'
    if direct.exists():
        return direct
    # Audit snapshots use content-addressed files and a stable ID-to-hash map.
    for root in (bodies,bodies.parent):
        manifest=root/'source_manifest.json'
        if manifest.exists():
            for entry in json.loads(manifest.read_text()):
                if str(entry['gutenberg_id'])==str(gid):
                    path=(root/entry['path']).resolve()
                    if not path.is_relative_to(root.resolve()):
                        raise ValueError('source manifest path escapes frozen snapshot')
                    if sha256(path.read_bytes())!=entry['prepared_sha256']:
                        raise ValueError('frozen source hash mismatch')
                    return path
    return direct
