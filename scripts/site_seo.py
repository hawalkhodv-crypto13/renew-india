"""Generate the canonical URLs, sharing metadata and sitemap for the public site.

Every generation path calls sync_seo(), so new model and news routes inherit
the same origin. Change ORIGIN here rather than in generated HTML or XML.
"""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
import json
import re

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
ORIGIN = 'https://renewindia.org'
NS = 'http://www.sitemaps.org/schemas/sitemap/0.9'
# Legacy redirect wrappers remain available to existing bookmarks, not search landing pages.
LEGACY_REDIRECTS = {'/government-schemes/': '/solar/', '/savings/': '/explore-evs/'}
BLOCK = re.compile(r'<!-- renew-seo:start -->.*?<!-- renew-seo:end -->', re.S)
CANONICAL = re.compile(r'<link\b[^>]*\brel=["\']canonical["\'][^>]*>', re.I)
OG = re.compile(r'<meta\b[^>]*\b(?:property|name)=["\']og:[^"\']+["\'][^>]*>', re.I)


class PageMetadata(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_title = False
        self.title = ''
        self.description = ''
        self.images = []
        self.in_main = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'title':
            self.in_title = True
        elif tag == 'meta' and a.get('name', '').lower() == 'description':
            self.description = a.get('content', '')
        elif tag == 'main':
            self.in_main = True
        elif tag == 'img' and self.in_main:
            src = a.get('src', '')
            if src.startswith('/') and not src.startswith('//'):
                self.images.append(src)

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False
        elif tag == 'main':
            self.in_main = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def page_route(page, dist=DIST):
    rel = page.relative_to(dist).as_posix()
    if not rel.endswith('index.html'):
        raise ValueError(f'Not a public index route: {page}')
    return '/' + rel.removesuffix('index.html')


def clear_managed_head(head):
    """Clear owned metadata before copying or rebuilding an HTML document."""
    return OG.sub('', CANONICAL.sub('', BLOCK.sub('', head)))


def with_seo(html, route, dist=DIST):
    head = re.search(r'<head>.*?</head>', html, re.S | re.I)
    if not head:
        raise ValueError(f'Missing head for {route}')
    if route in LEGACY_REDIRECTS:
        url = ORIGIN + LEGACY_REDIRECTS[route]
        tags = '<link rel="canonical" href="' + escape(url, quote=True) + '"><meta property="og:url" content="' + escape(url, quote=True) + '">'
        new_head = clear_managed_head(head[0]).replace('</head>', '<!-- renew-seo:start -->' + tags + '<!-- renew-seo:end --></head>')
        return html[:head.start()] + new_head + html[head.end():]
    parser = PageMetadata()
    parser.feed(html)
    title = parser.title.strip()
    if not title:
        raise ValueError(f'Missing title for {route}')
    url = ORIGIN + route
    description = parser.description.strip()
    image = next((p for p in parser.images if (dist / urlsplit(p).path.lstrip('/')).is_file()), '/apple-touch-icon.png')
    if not (dist / urlsplit(image).path.lstrip('/')).is_file():
        raise ValueError(f'Missing share image for {route}')
    graph = {
        '@context': 'https://schema.org',
        '@type': 'WebPage',
        '@id': url + '#webpage',
        'url': url,
        'name': title,
        'isPartOf': {'@type': 'WebSite', '@id': ORIGIN + '/#website', 'url': ORIGIN + '/', 'name': 'Renew India'},
    }
    if description:
        graph['description'] = description
    safe = lambda value: escape(value, quote=True)
    tags = [
        '<link rel="canonical" href="' + safe(url) + '">',
        '<meta property="og:url" content="' + safe(url) + '">',
        '<meta property="og:title" content="' + safe(title) + '">',
        '<meta property="og:type" content="' + ('article' if route.startswith('/news/') and route != '/news/' else 'website') + '">',
        '<meta property="og:site_name" content="Renew India">',
        '<meta property="og:image" content="' + safe(ORIGIN + image) + '">',
    ]
    if description:
        tags.append('<meta property="og:description" content="' + safe(description) + '">')
    tags.append('<script type="application/ld+json">' + json.dumps(graph, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + '</script>')
    new_head = clear_managed_head(head[0]).replace('</head>', '<!-- renew-seo:start -->' + ''.join(tags) + '<!-- renew-seo:end --></head>')
    return html[:head.start()] + new_head + html[head.end():]


def sync_seo(dist=DIST, root=ROOT):
    """Refresh canonical/share metadata for every actual route, and robots/sitemap."""
    pages = sorted(dist.rglob('index.html'), key=lambda p: page_route(p, dist))
    routes = []
    for page in pages:
        route = page_route(page, dist)
        old = page.read_text()
        new = with_seo(old, route, dist)
        if new != old:
            page.write_text(new)
        if route not in LEGACY_REDIRECTS:
            routes.append(route)

    ET.register_namespace('', NS)
    sitemap = ET.Element(f'{{{NS}}}urlset')
    for route in routes:
        ET.SubElement(ET.SubElement(sitemap, f'{{{NS}}}url'), f'{{{NS}}}loc').text = ORIGIN + route
    ET.ElementTree(sitemap).write(dist / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    robots = 'User-agent: *\nAllow: /\n\nSitemap: ' + ORIGIN + '/sitemap.xml\n'
    for path in (dist / 'robots.txt', root / 'robots.txt', root / 'public/robots.txt'):
        path.write_text(robots)
    return len(routes)


if __name__ == '__main__':
    print('Generated SEO metadata and sitemap for', sync_seo(), 'routes.')
