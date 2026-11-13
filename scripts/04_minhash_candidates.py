#!/usr/bin/env python3
"""Recall-oriented fuzzy candidate retrieval; NEVER automatically merges poems.

Two LSH indexes: word trigrams and character 5-grams. For every retrieved
pair compute exact set-Jaccard, ordered RapidFuzz ratio, length ratio, and
containment. A deterministic same-author title/incipit block supplements LSH.
Every output must receive a human decision or be excluded from analysis.
"""
from __future__ import annotations
import argparse, csv, hashlib, itertools, re, sys, unicodedata
from collections import defaultdict
from pathlib import Path
from datasketch import MinHash, MinHashLSH
from rapidfuzz import fuzz

csv.field_size_limit(sys.maxsize)


def norm(s):
    # Conservative matching channel: does NOT modernize grammar or vocabulary.
    s=unicodedata.normalize('NFKC',s).casefold().replace('’',"'")
    s=''.join(ch if unicodedata.category(ch)[0] in ('L','N') else ' ' for ch in s)
    return re.sub(r'\s+',' ',s).strip()


def char_grams(s, n=5):
    s=re.sub(r'\s+',' ',s)
    return {s[i:i+n] for i in range(len(s)-n+1)} if len(s)>=n else {s}


def word_grams(s,n=3):
    words=s.split()
    return {' '.join(words[i:i+n]) for i in range(len(words)-n+1)} if len(words)>=n else set(words)


def signature(shingles, perm):
    h=MinHash(num_perm=perm,seed=17)
    for s in sorted(shingles):h.update(s.encode('utf-8'))
    return h


def jac(a,b):
    return round(len(a&b)/len(a|b),5) if a or b else 0.0


def main():
    p=argparse.ArgumentParser();p.add_argument('--poems',required=True)
    p.add_argument('--out',required=True)
    p.add_argument('--num-perm',type=int,default=128)
    p.add_argument('--word-retrieval',type=float,default=.55)
    p.add_argument('--char-retrieval',type=float,default=.68)
    p.add_argument('--max-block-size',type=int,default=120)
    a=p.parse_args()
    with open(a.poems,encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    need={'occurrence_id','poem_text','poet','poem_title'}
    if rows and not need.issubset(rows[0]):raise SystemExit(f'Missing {sorted(need-set(rows[0]))}')
    if len({r['occurrence_id'] for r in rows})!=len(rows):raise SystemExit('Duplicate occurrence_id')
    data={}; pairs=defaultdict(set); blocks=defaultdict(list)
    word_index=MinHashLSH(threshold=a.word_retrieval,num_perm=a.num_perm)
    char_index=MinHashLSH(threshold=a.char_retrieval,num_perm=a.num_perm)
    for r in rows:
        oid=r['occurrence_id'];txt=norm(r['poem_text']);auth=norm(r.get('author_id') or r['poet'])
        title=norm(r['poem_title']);ww=word_grams(txt);cc=char_grams(txt)
        w_sig=signature(ww,a.num_perm); c_sig=signature(cc,a.num_perm)
        data[oid]=dict(row=r,text=txt,words=len(txt.split()),author=auth,title=title,
                       w=ww,c=cc,sha=hashlib.sha256(txt.encode()).hexdigest())
        # LSH is approximate; query BOTH channels, then verify exact metrics.
        if len(txt.split())>=5:
            for other in word_index.query(w_sig):pairs[tuple(sorted((oid,other)))].add('word_minhash_lsh')
            for other in char_index.query(c_sig):pairs[tuple(sorted((oid,other)))].add('char_minhash_lsh')
            word_index.insert(oid,w_sig);char_index.insert(oid,c_sig)
        if title:blocks[(auth,'title',title)].append(oid)
        tokens=txt.split()
        if len(tokens)>=5:blocks[(auth,'incipit',' '.join(tokens[:8]))].append(oid)
        blocks[('text_sha',data[oid]['sha'])].append(oid)
    oversized=[]
    for block,ids in blocks.items():
        if len(ids)>a.max_block_size:
            oversized.append((block,len(ids)));continue
        for x,y in itertools.combinations(sorted(ids),2):pairs[(x,y)].add(block[-2] if block[0]=='text_sha' else block[1])
    out=[]
    for (x,y),reasons in sorted(pairs.items()):
        aa,bb=data[x],data[y]
        wj=jac(aa['w'],bb['w']);cj=jac(aa['c'],bb['c'])
        length_ratio=min(aa['words'],bb['words'])/max(1,max(aa['words'],bb['words']))
        ratio=fuzz.ratio(aa['text'],bb['text'])/100
        containment=(aa['text'] in bb['text'] or bb['text'] in aa['text'])
        same_author=aa['author']==bb['author']
        identical=aa['sha']==bb['sha']
        # Screening criteria favor recall, never used as an auto-merge threshold.
        if not (identical or wj>=.50 or cj>=.70 or
                (same_author and length_ratio>=.5 and ratio>=.72) or
                (same_author and containment)):
            continue
        flags=[]
        if not same_author:flags.append('author_conflict')
        if length_ratio<.75:flags.append('length_difference_or_excerpt')
        if not identical and (wj>.9 or cj>.9):flags.append('close_revision_or_ocr')
        if 'title' in reasons:flags.append('matching_title')
        out.append(dict(occurrence_a=x,occurrence_b=y,
            pg_a=aa['row'].get('gutenberg_id',''),pg_b=bb['row'].get('gutenberg_id',''),
            title_a=aa['row']['poem_title'],title_b=bb['row']['poem_title'],
            poet_a=aa['row']['poet'],poet_b=bb['row']['poet'],
            jaccard_word_trigram=wj,jaccard_char_fivegram=cj,
            rapidfuzz_ratio=round(ratio,5),length_ratio=round(length_ratio,5),
            exact_normalized_text=identical,substring_containment=containment,
            reasons=';'.join(sorted(reasons)),flags=';'.join(flags),
            decision='unresolved',notes=''))
    path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True)
    fields=['occurrence_a','occurrence_b','pg_a','pg_b','title_a','title_b','poet_a',
            'poet_b','jaccard_word_trigram','jaccard_char_fivegram','rapidfuzz_ratio',
            'length_ratio','exact_normalized_text','substring_containment','reasons','flags',
            'decision','notes']
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(out)
    print(f'{len(rows)} poems; {len(pairs)} retrieved pairs; {len(out)} candidates for review; {len(oversized)} oversized blocks')
    if oversized:print('WARNING: large title/incipit blocks skipped; audit candidate recall')

if __name__=='__main__':main()
