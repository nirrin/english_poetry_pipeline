#!/usr/bin/env python3
"""Download eligible Gutenberg text source files from a vetted CSV manifest.

Run from a computer with internet access. Avoid scraping Gutenberg website search pages.
Does not segment poems, certify dates, or determine historical analysis eligibility.
"""
import argparse,csv,hashlib,json,time,urllib.request,urllib.error,pathlib,datetime

def get_candidates(pg, url_template=None):
    if url_template:
        return [url_template.format(pg=pg)]
    return [
      f'https://www.gutenberg.org/cache/epub/{pg}/pg{pg}.txt',
      f'https://www.gutenberg.org/files/{pg}/{pg}-0.txt',
      f'https://www.gutenberg.org/files/{pg}/{pg}.txt',
      f'https://www.gutenberg.org/ebooks/{pg}.txt.utf-8',
    ]

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--manifest',required=True);ap.add_argument('--output',required=True)
    ap.add_argument('--delay',type=float,default=2.0);ap.add_argument('--timeout',type=int,default=25)
    ap.add_argument('--url-template',help='Approved mirror URL template, e.g. https://YOUR-MIRROR/path/{pg}.txt')
    ap.add_argument('--acknowledge-policy',action='store_true',help='Explicitly confirm you reviewed Gutenberg robot access policy before using direct official file URLs')
    args=ap.parse_args()
    if not args.url_template and not args.acknowledge_policy:
        ap.error('Review https://www.gutenberg.org/policy/robot_access.html and supply --acknowledge-policy, or set an authorized --url-template mirror')
    if args.url_template and ('{pg}' not in args.url_template):
        ap.error('--url-template must contain {pg}')
    dest=pathlib.Path(args.output);dest.mkdir(parents=True,exist_ok=True)
    with open(args.manifest,encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
    logfile=dest/'download_log.jsonl'
    with logfile.open('a',encoding='utf-8') as log:
      for ix,row in enumerate(rows):
        pg=int(row['pg_id']); target=dest/f'pg{pg}.txt'
        if target.exists():
            print(pg,'already exists');continue
        record={'pg_id':pg,'title':row['title'],'timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'failed','tried':[]}
        for url in get_candidates(pg,args.url_template):
            try:
                req=urllib.request.Request(url,headers={'User-Agent':'AcademicPoetryCorpus/0.1 (individual noncommercial research; rate-limited)'})
                with urllib.request.urlopen(req,timeout=args.timeout) as response:
                    data=response.read()
                # reject HTML errors, too-short text, or PDF/audio
                if len(data)<1000 or data.lstrip().lower().startswith((b'<!doctype html',b'<html')):raise ValueError('response is not Gutenberg plain text')
                decoded=data.decode('utf-8-sig',errors='replace')
                if 'PROJECT GUTENBERG' not in decoded[:20000].upper() and 'PROJECT GUTENBERG' not in decoded[-20000:].upper():raise ValueError('not recognized as Gutenberg content')
                target.write_bytes(data)
                record.update(status='downloaded',bytes=len(data),source_url=url,sha256=hashlib.sha256(data).hexdigest())
                print(pg,'downloaded',len(data));break
            except (OSError,ValueError,urllib.error.URLError) as e:
                record['tried'].append({'url':url,'error':str(e)[:180]})
            finally: time.sleep(max(0,args.delay))
        if record['status']=='failed':print(pg,'FAILED; inspect Gutenberg page manually')
        log.write(json.dumps(record,ensure_ascii=False)+'\n');log.flush()
if __name__=='__main__':main()
