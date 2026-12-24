"""Render concise news cards, full editorial pages and their sitemap routes."""
from pathlib import Path
from html import escape as e
from datetime import date
from urllib.parse import urlparse
import json,re,math,xml.etree.ElementTree as ET
import subprocess,sys

root=Path(__file__).resolve().parents[1];dist=root/'dist'
data=json.loads((root/'news-content.json').read_text())
stories=sorted(data['stories'],key=lambda a:a['date'],reverse=True)
origin='https://renew-india.pages.dev'
def pretty(d): return date.fromisoformat(d).strftime('%d %b %Y').lstrip('0')
def route(a): return '/news/'+a['id']+'/'
def sections(a): return a.get('sections',[])
def readtime(a): return max(1,math.ceil(len((' '.join([a['summary'],a['detail']]+[p['heading']+' '+p['text'] for p in sections(a)])).split())/200))
def meta(a):
 return '<div class="news-meta"><span>'+e(' · '.join(a['categories']))+'</span><span class="news-date"><time datetime="'+a['date']+'">'+pretty(a['date'])+'</time> · '+str(readtime(a))+' min read</span></div>'
def photo(a,article=False):
 im=a.get('photo')
 if not im:return ''
 credit=e(im['author'])+' · '+e(im['license'])
 if article:
  credit='<a href="'+e(im['sourceUrl'],quote=True)+'" target="_self">'+e(im['author'])+'</a> · <a href="'+e(im['licenseUrl'],quote=True)+'" target="_self">'+e(im['license'])+'</a>'
 return '<figure class="news-photo'+(' article-photo' if article else '')+'"><img src="'+e(im['path'],quote=True)+'" alt="'+e(im['alt'],quote=True)+'" loading="lazy" decoding="async"><figcaption>'+e(im['caption'])+' <span>'+credit+'</span></figcaption></figure>'
def heading_link(a,tag):return '<'+tag+'><a class="news-card-link" href="'+route(a)+'" target="_self">'+e(a['title'])+'</a></'+tag+'>'
def card(a,kind,lead=False):
 # Keep full body searchable without cluttering the summary.
 search=' '.join([a['title'],a['summary'],a['source'],a['detail']]+[p['text'] for p in sections(a)])
 attrs=(' id="'+a['id']+'" data-categories="'+e('|'.join(a['categories']),quote=True)+'" data-date="'+a['date']+'" data-search="'+e(search,quote=True)+'"') if kind=='news-story' else ''
 return '<article class="'+kind+(' lead-story' if lead else '')+(' has-photo' if a.get('photo') else '')+'"'+attrs+'>'+photo(a)+meta(a)+heading_link(a,'h2' if kind=='news-story' else 'h3')+'<p class="story-deck">'+e(a['summary'])+'</p><div class="news-bottom"><span>'+e(a['source'])+'</span><span class="news-read-link" aria-hidden="true">Read article →</span></div></article>'

# Preserve the original navigation on existing pages.
for f in dist.rglob('*.html'):
 if 'news' in f.relative_to(dist).parts or f.parent.name=='government-schemes':continue
 s=f.read_text();hm=re.search(r'<header>.*?</header>',s,re.S)
 if hm and 'href="/news/"' not in hm.group(): f.write_text(s.replace('<a href="/about/"','<a href="/news/" target="_self">News</a><a href="/about/"'))
home=dist/'index.html';s=home.read_text()
featured=[a for a in stories if a['featured']][:3]
news='<section id="daily-renew" class="section daily-renew"><div class="section-head"><div><span class="eyebrow">The Daily Renew</span><h2>Big stories.<br>A cleaner tomorrow.</h2></div><div><p>Explore the news shaping India’s clean-energy journey.</p><p class="micro">Last updated '+pretty(data['updated'])+'</p><a class="news-all" href="/news/" target="_self">View all news →</a></div></div><div class="news-highlights">'+''.join(card(a,'news-highlight',i==0) for i,a in enumerate(featured))+'</div></section>'
if 'id="daily-renew"' in s:s=re.sub(r'<section id="daily-renew".*?</section>',lambda _:news,s,flags=re.S)
else:s=re.sub(r'(<section id="pathways".*?</section>)',lambda m:m.group()+news,s,count=1,flags=re.S)
css='<link rel="stylesheet" href="/news-articles.css?v=1">'
if '/news-articles.css' not in s:s=s.replace('</head>',css+'</head>')
home.write_text(s)
basehead=re.search(r'<head>.*?</head>',s,re.S).group()
def head(title,desc,path):
 h=re.sub(r'<title>.*?</title>','<title>'+e(title)+'</title>',basehead)
 h=re.sub(r'<meta name="description"[^>]*>',lambda _:'<meta name="description" content="'+e(desc,quote=True)+'">',h)
 h=re.sub(r'<link rel="canonical"[^>]*>','',h)
 return h.replace('</head>','<link rel="canonical" href="'+origin+path+'"></head>')
header=re.search(r'<header>.*?</header>',s,re.S).group()
header=re.sub(r' aria-current="page"','',header)
header=re.sub(r'(<a\b[^>]*href="/news/"[^>]*)(>)',r'\1 aria-current="page"\2',header)
footer=re.search(r'<footer>.*?</footer>',s,re.S).group()
def document(title,desc,path,body,script=''):
 return '<!doctype html><html lang="en">'+head(title,desc,path)+'<body><a class="skip" href="#main" target="_self">Skip to content</a>'+header+'<main id="main">'+body+'</main>'+footer+script+'</body></html>'
def crumbs(a=None):
 return '<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/" target="_self">Home</a><span>/</span>'+('<a href="/news/" target="_self">News</a><span>/</span><span aria-current="page">Article</span>' if a else '<span aria-current="page">News</span>')+'</nav>'
body=crumbs()+'<section class="page-intro news-intro"><span class="eyebrow">The Daily Renew</span><h1>Clean Energy News</h1><p>The stories shaping how India moves, powers its homes and grows its food.</p><p class="micro">Last updated '+pretty(data['updated'])+' · Selected coverage · AI-assisted reporting with original sources</p></section><section class="section news-archive"><div class="news-controls"><div class="tabs news-filters" aria-label="Filter news by topic">'
for cat in ['All','EVs','Solar','Solar farming','Government schemes']:
 body+='<button type="button" data-news-filter="'+cat+'" aria-pressed="'+str(cat=='All').lower()+'"'+(' class="active"' if cat=='All' else '')+'>'+cat+'</button>'
body+='</div><div class="news-search-row"><label class="search"><span aria-hidden="true">⌕</span><input id="news-search" type="search" aria-label="Search news" placeholder="Search stories, topics or sources"></label><label class="news-sort">Sort by <select id="news-sort"><option value="newest">Newest first</option><option value="oldest">Oldest first</option></select></label></div></div><p class="micro" id="news-count" role="status">'+str(len(stories))+' stories</p><div class="news-list" id="news-list">'
body+=''.join(card(a,'news-story',i==0) for i,a in enumerate(stories))
body+='</div><div id="news-empty" class="news-empty" hidden><h2>No stories found</h2><p>Try another search or topic.</p><button class="button" id="news-reset" type="button">Show all news</button></div><p class="micro news-disclosure">Publication dates belong to the original reporting. Our articles summarize and contextualize the linked sources. New stories are added when details can be verified.</p></section>'
(dist/'news/index.html').write_text(document('Clean Energy News — Renew India','India’s clean energy news: EVs, rooftop solar, solar farming and government schemes. Dated reporting with original sources.','/news/',body,'<script src="/news.js?v=2"></script>'))
for a in stories:
 assert re.fullmatch(r'[a-z0-9-]+',a['id']),a['id']
 source='<a href="'+e(a['url'],quote=True)+'" target="_self" rel="noopener">'+e(a['source'])+' ↗</a>'
 body=crumbs(a)+'<article class="news-article"><div class="article-heading">'+meta(a)+'<h1>'+e(a['title'])+'</h1><p class="article-deck">'+e(a['summary'])+'</p><p class="article-byline">Renew India · Based on '+source+'</p></div>'+photo(a,True)+'<div class="article-reading"><section class="article-lead"><h2>What happened</h2><p>'+e(a['detail'])+'</p><p class="article-reference">Source: '+source+'</p></section>'
 for p in sections(a): body+='<section><h2>'+e(p['heading'])+'</h2><p>'+e(p['text'])+'</p></section>'
 extra_sources=''.join('<p class="article-reference"><a href="'+e(x['url'],quote=True)+'" target="_self" rel="noopener">'+e(x['label'])+' ↗</a></p>' for x in a.get('sources',[]))
 body+='<aside class="article-source"><span class="eyebrow">Go to the source</span><h2>'+e(a['source'])+'</h2><p>This story is an editorial explanation of the linked reporting or announcement, not a reproduction.</p><a class="button" href="'+e(a['url'],quote=True)+'" target="_self" rel="noopener">Read original source ↗</a>'+extra_sources+'</aside><a class="news-return" href="/news/#'+a['id']+'" target="_self">← Back to News</a></div></article>'
 related=[b for b in stories if b['id']!=a['id'] and set(a['categories'])&set(b['categories'])][:3]
 if related:body+='<section class="section news-related"><h2>More stories</h2><div class="news-list">'+''.join(card(b,'news-highlight') for b in related)+'</div></section>'
 path=dist/'news'/a['id'];path.mkdir(exist_ok=True)
 (path/'index.html').write_text(document(a['title']+' — Renew India',a['summary'],route(a),body))
ns='http://www.sitemaps.org/schemas/sitemap/0.9';ET.register_namespace('',ns)
sitemap=dist/'sitemap.xml';tree=ET.parse(sitemap);r=tree.getroot()
urls={x.findtext('{'+ns+'}loc') for x in r}
for a in stories:
 u=origin+route(a)
 if u not in urls: ET.SubElement(ET.SubElement(r,'{'+ns+'}url'),'{'+ns+'}loc').text=u
tree.write(sitemap,encoding='utf-8',xml_declaration=True)
subprocess.run([sys.executable,str(root/'scripts/build-home.py')],check=True)
print('Rendered',len(stories),'stories, article routes and',len(featured),'homepage highlights')
