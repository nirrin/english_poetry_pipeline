"""Edition-bound layout profiles for page headers and proposed work spans.

Profiles guide reconstruction and draft segmentation; they never imply human
verification. Checked completeness rules remain a separate registry.
"""
from functools import lru_cache
import hashlib
import json
import re
from pathlib import Path

PROFILES=Path(__file__).with_name('book_profiles.json')


@lru_cache(maxsize=4)
def _load_at_revision(path,mtime):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def load_profiles():
    return _load_at_revision(str(PROFILES),PROFILES.stat().st_mtime_ns) if PROFILES.exists() else {}


def get_profile(gid,prepared_sha256):
    profile=load_profiles().get(str(gid))
    if profile and profile['prepared_sha256']!=prepared_sha256:
        raise ValueError('Layout profile belongs to a different prepared source revision')
    return profile


def profile_identity(profile):
    return hashlib.sha256(json.dumps(profile,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()


def prepare_span(text,gid,start,end,prepared_sha256):
    """Remove only explicitly listed source artifacts at checked absolute lines."""
    profile=get_profile(gid,prepared_sha256)
    if not profile:
        return text,'clean_poem_text_v1',''
    if not any(w['start']==start and w['end']==end for w in profile['proposed_works']):
        raise ValueError('Profiled edition requires a complete proposed work span; fragment/overlap needs review')
    lines=text.splitlines()
    if len(lines)!=end-start+1:
        raise ValueError('Source text length does not match the declared full span')
    omissions={x['line']:x for x in profile.get('omitted_lines',[]) if start<=x['line']<=end}
    inline={}
    for artifact in profile.get('inline_artifacts',[]):
        if start<=artifact['line']<=end:
            inline.setdefault(artifact['line'],[]).append(artifact)
    kept=[]
    for offset,line in enumerate(lines,start):
        omission=omissions.get(offset)
        if omission:
            if omission['text']!=line:
                raise ValueError('Source artifact does not match the frozen layout profile')
        else:
            spans=sorted(inline.get(offset,[]),key=lambda x:x['start'])
            if any(a['end']>b['start'] for a,b in zip(spans,spans[1:])):
                raise ValueError('Inline source artifacts overlap')
            for artifact in reversed(spans):
                a,b=artifact['start'],artifact['end']
                if not 0<=a<b<=len(line) or line[a:b]!=artifact['text']:
                    raise ValueError('Inline source artifact does not match the frozen layout profile')
                line=line[:a]+line[b:]
            kept.append(line)
    version=profile.get('transform_version') or ('source_profile_v2' if profile.get('inline_artifacts') else 'source_profile_v1')
    work = next(w for w in profile.get('proposed_works', []) if w['start'] == start and w['end'] == end)
    version=work.get('transform_override', version)
    if version not in ('source_profile_v1','source_profile_v2','source_profile_v3','source_profile_v3_identity'):
        raise ValueError('Unknown source profile transform version')
    return '\n'.join(kept),version,profile_identity(profile)


def model_view(text, transform):
    """Keep v3 source removals explicit; reproduce historical transforms exactly."""
    if transform == 'source_profile_v3_identity':
        return text
    if transform == 'source_profile_v3':
        return re.sub(r'\n{3,}', '\n\n', text.strip('\n'))
    from src.quality_gate import clean_poem_text
    text=re.sub(r'\[Illustration(?::[^\]]*)?\]', '', text, flags=re.I).strip('\n')
    return re.sub(r'\n{3,}', '\n\n', clean_poem_text(text))
