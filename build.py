#!/usr/bin/env python3
"""Build the Oresti.me Field Notes static blog from Markdown."""
from pathlib import Path
from datetime import date, datetime, timezone
from email.utils import format_datetime
from html.parser import HTMLParser
from html import escape
from xml.etree import ElementTree as ET
import re
import shutil
import subprocess
import yaml

BASE = Path(__file__).resolve().parent
DIST = BASE / 'dist'
SITE = 'https://oresti.me'
AUTHOR = 'Oresti Tushe'
ESC = lambda x: escape(str(x), quote=True)

def render_markdown(text):
    p = subprocess.run(['pandoc', '--from=markdown+pipe_tables+fenced_code_attributes', '--to=html5', '--no-highlight', '--wrap=none'],
                       input=text, text=True, capture_output=True, check=True)
    return p.stdout

class HeadingParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.headings = []
        self.active = None
    def handle_starttag(self, tag, attrs):
        if tag == 'h2':
            self.active = [dict(attrs).get('id', ''), '']
    def handle_data(self, text):
        if self.active is not None:
            self.active[1] += text
    def handle_endtag(self, tag):
        if tag == 'h2' and self.active is not None:
            self.headings.append(self.active)
            self.active = None

def load_posts():
    result = []
    for path in sorted((BASE / 'content').glob('*.md')):
        text = path.read_text(encoding='utf8')
        if not text.startswith('---\n'):
            raise ValueError(f'Missing front matter: {path.name}')
        _, front, body = text.split('---', 2)
        m = yaml.safe_load(front)
        if m.get('draft'):
            continue
        slug = m.get('slug', path.stem)
        if not re.fullmatch(r'[a-z0-9]+(?:[-/][a-z0-9]+)*',slug):
            raise ValueError(f'Invalid slug: {slug}')
        published = m['published']
        if isinstance(published, datetime):
            published = published.date()
        if not isinstance(published,date):
            published = date.fromisoformat(str(published)[:10])
        m.update(slug=slug, url=f'/posts/{slug}/', published=published, body=body.strip())
        m.setdefault('tags', [])
        m.setdefault('category','Notes')
        m.setdefault('description','')
        result.append(m)
    assert len({p['url'] for p in result}) == len(result), 'Duplicate post slugs'
    return sorted(result,key=lambda p:p['published'], reverse=True)

def write(path, text):
    file = DIST / path.lstrip('/')
    file.parent.mkdir(parents=True,exist_ok=True)
    file.write_text(text,encoding='utf8')

def layout(page, title, description, body, url, image=None, extra=''):
    nav=[('Writing','/'),('Archive','/archive/'),('About','/about/')]
    links=''.join(f'<a href="{href}"'+(' aria-current="page"' if page==name.lower() else '')+f'>{name}</a>' for name,href in nav)
    canonical=SITE+url
    og_image=f'<meta property="og:image" content="{ESC(SITE+image)}">' if image else ''
    return f'''<!doctype html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{ESC(description)}"><meta name="theme-color" content="#f8f6ef"><title>{ESC(title)}</title><link rel="canonical" href="{ESC(canonical)}"><link rel="stylesheet" href="/assets/style.css"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="alternate" type="application/rss+xml" title="Oresti.me — Field Notes" href="/rss.xml"><meta property="og:title" content="{ESC(title)}"><meta property="og:description" content="{ESC(description)}"><meta property="og:url" content="{ESC(canonical)}">{og_image}</head>
<body><div class="shell"><header class="top"><a class="brand" href="/">oresti<span>.me</span></a><nav aria-label="Main navigation">{links}<a href="https://github.com/ICodKid" rel="noopener noreferrer">GitHub ↗</a></nav></header>{body}<footer><span>© {date.today().year} Oresti Tushe · <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/" rel="noopener noreferrer">CC BY-NC-SA 4.0</a></span><span><a href="/about/">About</a> · <a href="/rss.xml">RSS</a> · <a href="https://github.com/ICodKid" rel="noopener noreferrer">GitHub ↗</a></span></footer></div>{extra}</body></html>'''

def tag_list(tags):
    return '<ul class="tags" aria-label="Topics">'+''.join(f'<li>{ESC(t)}</li>' for t in tags)+'</ul>'

def publication(p):
    return f'''<article class="publication" data-publication data-search="{ESC(' '.join([p['title'],p['description'],p['category'],*p['tags'],str(p['published'])]))}">
    <div class="pub-year"><time datetime="{p['published'].isoformat()}">{p['published'].strftime('%d %b %Y')}</time><span class="topic">{ESC(p['category'])}</span></div>
    <div class="pub-main"><h3><a href="{p['url']}">{ESC(p['title'])}</a></h3><p>{ESC(p['description'])}</p>
    {tag_list(p['tags'])}<a class="read-link" href="{p['url']}">Read the article →</a></div></article>'''

def build_home(posts):
    body='''<main><section class="hero"><div><div class="eyebrow">A personal research notebook</div><h1>Notes on systems,<br>security &amp; <em>self-hosting.</em></h1><p class="intro">A place to document what I build, what I break, and what I learn along the way. Written by Oresti Tushe.</p></div><aside class="profile"><div class="section-label">About the author</div><h2>Oresti Tushe</h2><p>BSc Cyber Security &amp; Digital Forensics student at the University of Greenwich.</p><a href="/about/">Background &amp; interests →</a></aside></section><section class="publications" aria-labelledby="writing-title"><div class="section-head"><h2 id="writing-title">Recent writing</h2><a href="/archive/">View archive →</a></div>'''+''.join(publication(p) for p in posts[:5])+'''</section><section class="lower"><div><h2>Areas of interest</h2><ul class="interest-list"><li>Cyber security</li><li>Digital forensics</li><li>Linux &amp; networking</li><li>Open-source systems</li></ul></div><div><h2>About the notebook</h2><p>Practical notes, technical write-ups and experiments from my homelab. A record of learning in public, rather than a finished body of research.</p></div></section></main>'''
    write('index.html',layout('writing','Oresti.me — Field Notes','Notes on systems, security and self-hosting by Oresti Tushe.',body,'/'))

def build_archive(posts):
    opts=''.join(f'<option value="{ESC(c)}">{ESC(c)}</option>' for c in sorted({p['category'] for p in posts}))
    body=f'''<main><header class="page-header"><div class="eyebrow">Writing</div><h1>Archive</h1><p>Technical write-ups, experiments and reflections, in chronological order.</p></header><div class="archive-filter"><label for="search">Find a note</label><input type="search" id="search" placeholder="Search articles or topics"><label class="sr-only" for="category">Filter by category</label><select id="category"><option value="">All categories</option>{opts}</select><output id="count" aria-live="polite">{len(posts)} articles</output></div><section class="archive-list" aria-label="Published articles">'''+''.join(publication(p) for p in posts)+'''<p class="empty" id="empty" hidden>No matching articles. Try another search.</p></section></main>'''
    js="""<script>const search=document.getElementById('search'),category=document.getElementById('category'),posts=[...document.querySelectorAll('[data-publication]')],count=document.getElementById('count'),empty=document.getElementById('empty');function filter(){const q=search.value.trim().toLowerCase(),c=category.value;let n=0;for(const p of posts){p.hidden=!(p.dataset.search.toLowerCase().includes(q)&&(!c||p.querySelector('.topic').textContent===c));if(!p.hidden)n++}count.textContent=n+' '+(n===1?'article':'articles');empty.hidden=n!==0}search.addEventListener('input',filter);category.addEventListener('change',filter);filter();</script>"""
    write('archive/index.html',layout('archive','Archive — Oresti.me','Published articles and technical notes by Oresti Tushe.',body,'/archive/',extra=js))

def build_about():
    body='''<main><header class="page-header"><div class="eyebrow">About the author</div><h1>Oresti Tushe</h1><p>Cyber security student, homelab enthusiast and open-source advocate.</p></header><div class="about-layout"><div class="prose"><h2>Learning by doing</h2><p>I'm studying Cyber Security &amp; Digital Forensics at the University of Greenwich. My interest in cyber security started during the pandemic, when I began exploring how game servers worked and why misconfigured software could introduce vulnerabilities.</p><p>That curiosity led me to hands-on security labs, including Hack The Box and TryHackMe, and projects involving Linux, hardware, wireless networking and virtualisation. I enjoy exploring different areas of cyber security, from offensive security and penetration testing to incident response and digital forensics.</p><h2>Experience and interests</h2><p>Receiving a Certificate of Achievement in Cyber Security from the British Transport Police was an early milestone for me. It reinforced the importance of professionalism and confidentiality when working with sensitive systems.</p><p>Outside of studying, I enjoy experimenting with my homelab, listening to podcasts such as <em>Darknet Diaries</em> and <em>Hacked</em>, and going to the gym.</p><h2>Why I write</h2><p>This website is where I document practical experiments, projects and things I learn. Writing helps me understand what I have built and gives me a record to return to later. I'm open to connecting with people in the security community, learning from mentors and exploring opportunities in the field.</p><p><a href="/archive/">Browse the writing archive →</a></p></div><aside class="about-aside"><h2>Education</h2><p>University of Greenwich<br>BSc Cyber Security &amp; Digital Forensics</p><h2>Online</h2><p><a href="https://github.com/ICodKid" rel="noopener noreferrer">GitHub / ICodKid ↗</a><br><a href="https://linkedin.com/in/oresti-tushe/" rel="noopener noreferrer">LinkedIn ↗</a><br><a href="https://github.com/ICodKid/Oresti.me" rel="noopener noreferrer">Site source ↗</a></p></aside></div></main>'''
    write('about/index.html',layout('about','About — Oresti.me','About Oresti Tushe and his research interests.',body,'/about/'))

MIGRATION='''<figure class="data-figure"><h3>Migration summary</h3><dl><div><dt>Workouts with recorded sets</dt><dd>283</dd></div><div><dt>Total recorded sets</dt><dd>4,754</dd></div><div><dt>Different exercises</dt><dd>47</dd></div><div><dt>Timed sets</dt><dd>55</dd></div></dl><figcaption>Training history exported from Motra, November 2025 – January 2027.</figcaption></figure>'''
ARCHITECTURE='''<figure class="data-figure"><h3>Private access architecture</h3><div class="architecture"><div class="node">Phone<small>openGym client</small></div><span class="arrow" aria-hidden="true">→</span><div class="node">Tailscale<small>Private HTTPS</small></div><span class="arrow" aria-hidden="true">→</span><div class="node">Nginx<small>Reverse proxy</small></div><span class="arrow" aria-hidden="true">→</span><div class="node">openGym<small>Docker on Proxmox</small></div></div><figcaption>Traffic stays within the private tailnet; the application runs on a dedicated Debian VM.</figcaption></figure>'''

def build_article(p, posts):
    body = render_markdown(p['body'])
    if p['slug'] == 'from-motra-to-opengym':
        body = re.sub(r'<ul>\s*<li>283 workouts with recorded sets.*?</ul>', MIGRATION, body, flags=re.S)
        body = re.sub(r'(<ul>\s*<li><strong>Proxmox</strong>.*?</ul>)',r'\1'+ARCHITECTURE,body,flags=re.S)
    headings=HeadingParser()
    headings.feed(body)
    contents=''.join(f'<li><a href="#{ESC(i)}">{ESC(h)}</a></li>' for i,h in headings.headings if i)
    cover=''
    if p.get('image'):
        cover=f'<figure class="article-photo"><img src="{ESC(p["image"])}" alt="{ESC(p.get("image_alt","Project photo"))}" loading="eager" decoding="async"><figcaption>{ESC(p.get("image_caption",""))}</figcaption></figure>'
    date_label=p['published'].strftime('%d %B %Y').lstrip('0')
    siblings=[x for x in posts if x['url']!=p['url']][:2]
    related=''.join(f'<li><a href="{q["url"]}">{ESC(q["title"])}</a></li>' for q in siblings)
    html=f'''<main><div class="breadcrumb"><a href="/archive/">← All writing</a></div><header class="article-header"><div class="eyebrow">{ESC(p['category'])}</div><h1>{ESC(p['title'])}</h1><p class="dek">{ESC(p['description'])}</p><div class="byline"><a href="/about/">{AUTHOR}</a><time datetime="{p['published'].isoformat()}">{date_label}</time><span>{'CTF write-up' if p['category']=='Write-ups' else 'Personal project write-up'}</span></div></header><div class="article-layout"><aside class="contents"><h2>Contents</h2><ol>{contents}</ol></aside><article class="prose">{cover}{body}<div class="article-end">{tag_list(p['tags'])}<a class="read-link" href="/archive/">← Back to the archive</a><div class="related"><h2>More writing</h2><ul>{related}</ul></div></div></article></div></main>'''
    write(p['url']+'index.html',layout('writing',p['title']+' — Oresti.me',p['description'],html,p['url'],p.get('image')))
    for alias in p.get('aliases', []):
        if not re.fullmatch(r'/(?:[a-z0-9-]+/)+',alias):
            raise ValueError('Invalid alias: '+alias)
        if alias in [x['url'] for x in posts] or (DIST / alias.lstrip('/') / 'index.html').exists():
            raise ValueError('Duplicate alias: '+alias)
        write(alias+'index.html',f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Article moved — Oresti.me</title><meta name="robots" content="noindex"><link rel="canonical" href="{SITE+p["url"]}"><meta http-equiv="refresh" content="0; url={p["url"]}"></head><body><p>This article has moved to <a href="{p["url"]}">{ESC(p["title"])}</a>.</p></body></html>')

def feeds(posts):
    rss=ET.Element('rss',{'version':'2.0'})
    channel=ET.SubElement(rss,'channel')
    for k,v in [('title','Oresti.me — Field Notes'),('link',SITE+'/'),('description','Notes on systems, security and self-hosting'),('language','en-gb')]: ET.SubElement(channel,k).text=v
    for p in posts:
        item=ET.SubElement(channel,'item')
        for k,v in [('title',p['title']),('link',SITE+p['url']),('guid',SITE+p['url']),('description',p['description']),('pubDate',format_datetime(datetime.combine(p['published'],datetime.min.time(),tzinfo=timezone.utc)))]: ET.SubElement(item,k).text=v
    ET.ElementTree(rss).write(DIST/'rss.xml',encoding='utf-8',xml_declaration=True)
    xml=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for route in ['/', '/archive/', '/about/']+[p['url'] for p in posts]:
        ET.SubElement(ET.SubElement(xml,'url'),'loc').text=SITE+route
    ET.ElementTree(xml).write(DIST/'sitemap.xml',encoding='utf-8',xml_declaration=True)
    write('robots.txt',f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')

def main():
    # Only the generated output directory inside this project is replaced.
    if DIST.exists(): shutil.rmtree(DIST)
    DIST.mkdir()
    shutil.copytree(BASE/'assets',DIST/'assets')
    posts=load_posts()
    build_home(posts);build_archive(posts);build_about()
    for p in posts: build_article(p,posts)
    feeds(posts)
    write('CNAME','oresti.me\n');write('.nojekyll','')
    write('404.html',layout('','Page not found — Oresti.me','This page could not be found.','<main class="page-header"><h1>Page not found.</h1><p>That page may have moved. <a href="/archive/">Browse the archive</a> or <a href="/">return to the notebook</a>.</p></main>','/404.html'))
    print(f'Built {len(posts)} published posts in {DIST}')

if __name__=='__main__':main()
