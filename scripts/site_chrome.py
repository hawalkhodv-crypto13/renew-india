"""One source for the header, footer and shared head tags on every page."""
from pathlib import Path
import re

DIST = Path(__file__).resolve().parents[1] / 'dist'
PAGES = [('/', 'Home'), ('/explore-evs/', 'Explore EVs'), ('/ev-charging/', 'EV Charging'),
         ('/solar/', 'Solar'), ('/news/', 'News'), ('/about/', 'About Us')]
# A sun, sitting where the emblem sits on an Indian number plate.
SUN = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="5.2"/>'
       '<path d="M11 0h2v4.4h-2zM11 19.6h2V24h-2zM0 11h4.4v2H0zM19.6 11H24v2h-4.4zM2.8 4.2l1.4-1.4 3.1 3.1-1.4 1.4z'
       'M16.7 18.1l1.4-1.4 3.1 3.1-1.4 1.4zM2.8 19.8l3.1-3.1 1.4 1.4-3.1 3.1zM16.7 5.9l3.1-3.1 1.4 1.4-3.1 3.1z"/></svg>')
LOGO = '<a class="logo" href="/" target="_self" aria-label="Renew India, home">' + SUN + 'RENEW INDIA</a>'
PRELOAD = '<link rel="preload" href="/assets/fonts/anek-latin.woff2" as="font" type="font/woff2" crossorigin>'


def header(route):
    links = ''.join(
        f'<a href="{url}"' + (' aria-current="page"' if (route == url if url == '/' else route.startswith(url)) else '')
        + f' target="_self">{label}</a>' for url, label in PAGES)
    cta = ('/solar/#solar-calculator', 'Solar savings') if route.startswith('/solar/') else ('/explore-evs/#running-cost', 'EV savings')
    return (f'<header>{LOGO}<nav aria-label="Main navigation">{links}</nav>'
            f'<a class="button small" href="{cta[0]}" target="_self">{cta[1]}</a></header>')


def footer():
    links = ''.join(f'<a href="{url}" target="_self">{label}</a>' for url, label in PAGES)
    return (f'<footer>{LOGO}<p>Independent guides to electric vehicles and solar in India.</p>'
            f'<nav aria-label="Footer navigation">{links}'
            '<a href="/explore-evs/#running-cost" target="_self">EV savings</a>'
            '<a href="/solar/#solar-calculator" target="_self">Solar savings</a></nav>'
            '<small>Independent education. Content reviewed 8 October 2026.</small></footer>')


def apply_chrome(dist=DIST):
    for page in dist.rglob('*.html'):
        old = page.read_text()
        if '<header>' not in old:
            continue
        route = '/' + page.parent.relative_to(dist).as_posix().strip('.') + '/'
        route = route.replace('//', '/')
        new = re.sub(r'<header>.*?</header>', lambda _: header(route), old, flags=re.S)
        new = re.sub(r'<footer>.*?</footer>', lambda _: footer(), new, flags=re.S)
        new = re.sub(r'<link rel="stylesheet" href="/improvements\.css[^"]*">', '', new)
        if PRELOAD not in new:
            new = new.replace('<link rel="stylesheet"', PRELOAD + '<link rel="stylesheet"', 1)
        if new != old:
            page.write_text(new)
