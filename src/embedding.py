"""Shared token-budgeted chunks and fitted embedding transformations."""
from dataclasses import dataclass
import re
import numpy as np


@dataclass(frozen=True)
class Chunk:
    text: str
    start: int
    end: int


def split_chunks(text, tokenizer=None, max_tokens=192, overlap=32, model_limit=256):
    special=tokenizer.num_special_tokens_to_add(pair=False) if tokenizer else 0
    budget=min(max_tokens,model_limit-special)
    if budget<1 or not 0<=overlap<budget:
        raise ValueError('chunk budget must be positive and overlap smaller than budget')
    if tokenizer:
        encoded=tokenizer(text,add_special_tokens=False,return_offsets_mapping=True,truncation=False)
        offsets=[(a,b) for a,b in encoded['offset_mapping'] if b>a]
    else:
        # Used by lightweight test doubles only; production embedder supplies a tokenizer.
        offsets=[m.span() for m in re.finditer(r'\S+',text)]
    if not offsets:
        return [Chunk(text,0,len(text))]
    chunks=[];i=0
    while i<len(offsets):
        j=min(len(offsets),i+budget)
        # Prefer a stanza boundary only if it preserves most of this token budget.
        if j<len(offsets):
            candidates=[k for k in range(i+max(1,budget//2),j) if '\n\n' in text[offsets[k-1][1]:offsets[k][0]]]
            if candidates:
                j=candidates[-1]
        a=0 if i==0 else offsets[i][0]
        b=len(text) if j==len(offsets) else offsets[j-1][1]
        if tokenizer:
            # Retokenizing a substring can change wordpiece boundaries. Check the
            # actual chunk budget instead of assuming original offsets suffice.
            while j > i:
                check=tokenizer(text[a:b],add_special_tokens=False,return_offsets_mapping=True,truncation=False)
                count=len(check.get('input_ids',check['offset_mapping']))
                if count<=budget:
                    break
                j-=1
                b=offsets[j-1][1] if j>i else a
            if j<=i:
                raise ValueError('Tokenizer cannot fit a single source span within the chunk budget')
        chunks.append(Chunk(text[a:b],a,b))
        if j==len(offsets): break
        i=max(i+1,j-overlap)
    return chunks


def normalize(values):
    return values/np.maximum(1e-9,np.linalg.norm(values,axis=-1,keepdims=True))


def affinities(embeddings,centroids,corpus_mean):
    return np.clip(.20+1.25*(normalize(embeddings-corpus_mean) @ normalize(centroids-corpus_mean).T),0,1)
