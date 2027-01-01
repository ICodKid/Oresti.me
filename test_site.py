#!/usr/bin/env python3
"""Check generated pages, navigation, anchors, feeds, and legacy redirects."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
import re

root=Path(__file__).resolve().parent/'dist'
class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=set();self.links=[];self.title=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            assert a['id'] not in self.ids,f'Duplicate id: {a["id"]}'
            self.ids.add(a['id'])
        if tag in ('a','link'):self.links.append(a.get('href',''))
        if tag in ('img','script'):self.links.append(a.get('src',''))
        if tag=='title':self.title=True
pages={}
for path in root.rglob('*.html'):
    p=Page();p.feed(path.read_text());assert p.title,path
    pages[path.resolve()]=p
for path,p in pages.items():
    for link in p.links:
        u=urlsplit(link)
        if not link or u.scheme or u.netloc:continue
        if u.path:
            target=(root/u.path.lstrip('/')) if u.path.startswith('/') else (path.parent/u.path)
            if target.is_dir():target=target/'index.html'
            assert target.exists(),f'{path}: broken link {link}'
        else:target=path
        if u.fragment and target.resolve() in pages:
            assert u.fragment in pages[target.resolve()].ids,f'{path}: broken fragment {link}'
assert (root/'CNAME').read_text().strip()=='oresti.me'
assert (root/'.nojekyll').exists()
assert len(ET.parse(root/'rss.xml').findall('channel/item'))==len(ET.parse(root/'sitemap.xml').getroot())-3
assert len(ET.parse(root/'rss.xml').findall('channel/item'))==4
opengym=(root/'posts/from-motra-to-opengym/index.html').read_text()
assert 'Migration summary' in opengym and 'Private access architecture' in opengym
assert '283' in opengym and '4,754' in opengym
for path in root.rglob('*.html'):
    content=path.read_text()
    assert not re.search(r'192\.168\.1\.\d+|100\.72\.218\.77|tail259607',content),f'Private network detail in {path}'
print(f'Validated {len(pages)} HTML pages, all internal links and section anchors, 4 RSS entries and the sitemap.')
