"""Render concise news cards, full editorial pages and their sitemap routes."""
from pathlib import Path
from html import escape as e
from datetime import date
from urllib.parse import urlparse
import json,re,math
import subprocess,sys

root=Path(__file__).resolve().parents[1];dist=root/'dist'
data=json.loads((root/'news-content.json').read_text())
stories=sorted(data['stories'],key=lambda a:a['date'],reverse=True)
from site_seo import clear_managed_head, sync_seo
def pretty(d): return date.fromisoformat(d).strftime('%d %b %Y').lstrip('0')
def route(a): return '/news/'+a['id']+'/'
def sections(a): return a.get('sections',[])
def readtime(a): return max(1,math.ceil(len((' '.join([a['summary'],a['detail']]+[p['heading']+' '+p['text'] for p in sections(a)])).split())/200))
def meta(a):
 return '<div class="news-meta"><span>'+e(', '.join(a['categories']))+'</span><span class="news-date">Source date: <time datetime="'+a['date']+'">'+pretty(a['date'])+'</time>, '+str(readtime(a))+' min read</span></div>'
def photo(a,article=False):
 im=a.get('photo')
 if not im:return ''
 credit=e(im['author'])+', '+e(im['license'])
 if article:
  credit='<a href="'+e(im['sourceUrl'],quote=True)+'" target="_self">'+e(im['author'])+'</a> · <a href="'+e(im['licenseUrl'],quote=True)+'" target="_self">'+e(im['license'])+'</a>'
 return '<figure class="news-photo'+(' article-photo' if article else '')+'"><img src="'+e(im['path'],quote=True)+'" alt="'+e(im['alt'],quote=True)+'" loading="lazy" decoding="async"><figcaption>'+e(im['caption'])+' <span>'+credit+'</span></figcaption></figure>'
def heading_link(a,tag):return '<'+tag+'><a class="news-card-link" href="'+route(a)+'" target="_self">'+e(a['title'])+'</a></'+tag+'>'
def card(a,kind,lead=False):
 # Keep full body searchable without cluttering the summary.
 search=' '.join([a['title'],a['summary'],a['source'],a['detail']]+[p['text'] for p in sections(a)])
 attrs=(' id="'+a['id']+'" data-categories="'+e('|'.join(a['categories']),quote=True)+'" data-date="'+a['date']+'" data-search="'+e(search,quote=True)+'"') if kind=='news-story' else ''
 return '<article class="'+kind+(' lead-story' if lead else '')+(' has-photo' if a.get('photo') else '')+'"'+attrs+'>'+photo(a)+meta(a)+heading_link(a,'h2' if kind=='news-story' else 'h3')+'<p class="story-deck">'+e(a['summary'])+'</p><div class="news-bottom"><span>'+e(a['source'])+'</span><span class="news-read" aria-hidden="true">Read article</span></div></article>'

# Preserve the original navigation on existing pages.
for f in dist.rglob('*.html'):
 if 'news' in f.relative_to(dist).parts or f.parent.name=='government-schemes':continue
 s=f.read_text();hm=re.search(r'<header>.*?</header>',s,re.S)
 if hm and 'href="/news/"' not in hm.group(): f.write_text(s.replace('<a href="/about/"','<a href="/news/" target="_self">News</a><a href="/about/"'))
home=dist/'index.html';s=home.read_text()
basehead=clear_managed_head(re.sub(r'/home\.css[^"]*','/news-articles.css',re.search(r'<head>.*?</head>',s,re.S).group()))
def head(title,desc,path):
 h=re.sub(r'<title>.*?</title>','<title>'+e(title)+'</title>',basehead)
 h=re.sub(r'<meta name="description"[^>]*>',lambda _:'<meta name="description" content="'+e(desc,quote=True)+'">',h)
 return h
header=re.search(r'<header>.*?</header>',s,re.S).group()
header=re.sub(r' aria-current="page"','',header)
header=re.sub(r'(<a\b[^>]*href="/news/"[^>]*)(>)',r'\1 aria-current="page"\2',header)
footer=re.search(r'<footer>.*?</footer>',s,re.S).group()
def document(title,desc,path,body,script=''):
 return '<!doctype html><html lang="en">'+head(title,desc,path)+'<body><a class="skip" href="#main" target="_self">Skip to content</a>'+header+'<main id="main">'+body+'</main>'+footer+script+'</body></html>'
def crumbs(a=None):
 return '<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/" target="_self">Home</a><span>/</span>'+('<a href="/news/" target="_self">News</a><span>/</span><span aria-current="page">Article</span>' if a else '<span aria-current="page">News</span>')+'</nav>'
body=crumbs()+'<section class="page-intro news-intro"><h1>Clean energy news</h1><p>Electric vehicles, rooftop solar, charging and government policy in India.</p><p class="micro">Last updated '+pretty(data['updated'])+'. Selected coverage. AI-assisted reporting with original sources.</p></section><section class="section news-archive"><div class="news-controls"><div class="tabs news-filters" aria-label="Filter news by topic">'
for cat in ['All','EVs','Solar','Solar farming','Government schemes']:
 body+='<button type="button" data-news-filter="'+cat+'" aria-pressed="'+str(cat=='All').lower()+'"'+(' class="active"' if cat=='All' else '')+'>'+cat+'</button>'
body+='</div><div class="news-search-row"><label class="search"><span aria-hidden="true">⌕</span><input id="news-search" type="search" aria-label="Search news" placeholder="Search stories, topics or sources"></label><label class="news-sort">Sort by <select id="news-sort"><option value="newest">Newest first</option><option value="oldest">Oldest first</option></select></label></div></div><p class="micro" id="news-count" role="status">'+str(len(stories))+' stories</p><div class="news-list" id="news-list">'
body+=''.join(card(a,'news-story',i==0) for i,a in enumerate(stories))
body+='</div><div id="news-empty" class="news-empty" hidden><h2>No stories found</h2><p>Try another search or topic.</p><button class="button" id="news-reset" type="button">Show all news</button></div><p class="micro news-disclosure">Source dates refer to the underlying announcement or original reporting. Our articles summarize and contextualize the linked sources. New stories are added when details can be verified.</p></section>'
(dist/'news/index.html').write_text(document('EV, Solar & Clean Energy News in India — Renew India','Source-linked reporting on Indian electric vehicles, charging, rooftop solar, farm solar pumps and government schemes. Read dated news and practical explanations.','/news/',body,'<script src="/news.js?v=3"></script>'))
for a in stories:
 assert re.fullmatch(r'[a-z0-9-]+',a['id']),a['id']
 source='<a href="'+e(a['url'],quote=True)+'" target="_self" rel="noopener">'+e(a['source'])+' ↗</a>'
 body=crumbs(a)+'<article class="news-article"><div class="article-heading">'+meta(a)+'<h1>'+e(a['title'])+'</h1><p class="article-deck">'+e(a['summary'])+'</p><p class="article-byline">Renew India, based on '+source+('. Published on Renew India <time datetime="'+a['publishedOn']+'">'+pretty(a['publishedOn'])+'</time>.' if a.get('publishedOn') else '')+'</p></div>'+photo(a,True)+'<div class="article-reading"><section class="article-lead"><h2>What happened</h2><p>'+e(a['detail'])+'</p><p class="article-reference">Source: '+source+'</p></section>'
 for p in sections(a): body+='<section><h2>'+e(p['heading'])+'</h2><p>'+e(p['text'])+'</p></section>'
 guides=a.get('guideLinks',[])
 if guides:
  body+='<p class="article-reference">Related guide: '+ ' · '.join('<a href="'+e(x['url'],quote=True)+'" target="_self">'+e(x['label'])+'</a>' for x in guides)+'</p>'
 extra_sources=''.join('<p class="article-reference"><a href="'+e(x['url'],quote=True)+'" target="_self" rel="noopener">'+e(x['label'])+' ↗</a></p>' for x in a.get('sources',[]))
 body+='<aside class="article-source"><span class="eyebrow">Original source</span><h2>'+e(a['source'])+'</h2><p>This story is an editorial explanation of the linked reporting or announcement, not a reproduction.</p><a class="button" href="'+e(a['url'],quote=True)+'" target="_self" rel="noopener">Read original source ↗</a>'+extra_sources+'</aside><a class="news-return" href="/news/#'+a['id']+'" target="_self">Back to News</a></div></article>'
 # Match substantive topics first; a generic scheme tag alone does not make EV and solar stories related.
 def topics(story):
  return set(story['categories'])-{'Government schemes'}
 a_topics=topics(a)
 related=[b for b in stories if b['id']!=a['id'] and
          (a_topics & topics(b) if a_topics else 'Government schemes' in b['categories'])]
 related=sorted(related,key=lambda b:len(a_topics & topics(b)),reverse=True)[:3]
 if related:body+='<section class="section news-related"><h2>More stories</h2><div class="news-list">'+''.join(card(b,'news-highlight') for b in related)+'</div></section>'
 path=dist/'news'/a['id'];path.mkdir(exist_ok=True)
 (path/'index.html').write_text(document(a['title']+' — Renew India',a['summary'],route(a),body))
subprocess.run([sys.executable,str(root/'scripts/build-home.py')],check=True)
print('Rendered',len(stories),'stories and article routes')

# Revalidate stylesheet URLs after generating pages.
from version_styles import version_styles
version_styles()

sync_seo()
