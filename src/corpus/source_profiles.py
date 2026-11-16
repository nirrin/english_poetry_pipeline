"""Edition-bound layout profiles for page headers and proposed work spans.

Profiles guide reconstruction and draft segmentation; they never imply human
verification. Checked completeness rules remain a separate registry.
"""
from functools import lru_cache
import hashlib
import json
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
    kept=[]
    for offset,line in enumerate(lines,start):
        omission=omissions.get(offset)
        if omission:
            if omission['text']!=line:
                raise ValueError('Source artifact does not match the frozen layout profile')
        else:kept.append(line)
    return '\n'.join(kept),'source_profile_v1',profile_identity(profile)
