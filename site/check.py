#!/usr/bin/env python3
"""Check every generated internal file reference and fragment; no network needed."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json
ROOT = Path(__file__).resolve().parent.parent / 'dist'
class Page(HTMLParser):
    def __init__(self, p):
        super().__init__(); self.ids=set(); self.links=[]
        self.feed(p.read_text(encoding='utf-8'))
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.add(a['id'])
        for k in ('href','src'):
            if a.get(k): self.links.append(a[k])
        if a.get('data-root'): self.links.append(a['data-root'])
    handle_startendtag=handle_starttag
pages={p.resolve():Page(p) for p in ROOT.rglob('*.html')}
errors=[]; checked=0
for p, page in pages.items():
    for link in page.links:
        u=urlsplit(link)
        if u.scheme or u.netloc: continue
        if u.path.startswith('/'):
            errors.append(f'{p.relative_to(ROOT)}: absolute path {link}'); continue
        target=(p.parent/unquote(u.path)).resolve() if u.path else p
        if target.is_dir(): target=target/'index.html'
        checked+=1
        if not target.is_relative_to(ROOT.resolve()) or not target.is_file():
            errors.append(f'{p.relative_to(ROOT)}: missing {link}'); continue
        if u.fragment and target in pages and unquote(u.fragment) not in pages[target].ids:
            errors.append(f'{p.relative_to(ROOT)}: missing fragment {link}')
for item in json.loads((ROOT/'search.json').read_text()):
    u=urlsplit(item['url']); p=(ROOT/unquote(u.path)).resolve()
    if p not in pages or (u.fragment and u.fragment not in pages[p].ids):
        errors.append('search: '+item['url'])
if not (ROOT/'index.html').is_file(): errors.append('missing index.html')
if not (ROOT/'.nojekyll').is_file(): errors.append('missing .nojekyll')
if errors: raise SystemExit('\n'.join(errors))
print(f'Checked {len(pages)} HTML pages and {checked} internal references; no broken links.')
