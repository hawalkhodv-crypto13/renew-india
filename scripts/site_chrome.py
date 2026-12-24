"""One source for the header, footer and shared head tags on every page."""
from pathlib import Path
import re

DIST = Path(__file__).resolve().parents[1] / 'dist'
PAGES = [('/', 'Home'), ('/explore-evs/', 'Explore EVs'), ('/ev-charging/', 'EV Charging'),
         ('/solar/', 'Solar'), ('/news/', 'News'), ('/about/', 'About Us')]
# The arrow in the square is drawn in CSS; the wordmark uses a six-letter cut of Manrope.
LOGO = ('<a class="logo" href="/" target="_self" aria-label="Renew India, home"><span class="brandmark" aria-hidden="true"></span>'
        '<span class="wordmark">renew<b>india</b></span></a>')
PRELOAD = '<link rel="preload" href="/assets/fonts/albert-sans.woff2" as="font" type="font/woff2" crossorigin>'

# The logo mark, drawn slightly heavier so it stays clear at browser-tab size.
ICONS = ('<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/favicon.svg" type="image/svg+xml">'
         '<link rel="apple-touch-icon" href="/apple-touch-icon.png">')


def header(route):
    links = ''.join(
        f'<a href="{url}"' + (' aria-current="page"' if (route == url if url == '/' else route.startswith(url)) else '')
        + f' target="_self">{label}</a>' for url, label in PAGES)
    return f'<header>{LOGO}<nav aria-label="Main navigation">{links}</nav></header>'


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
        new = re.sub(r'<link rel="preload"[^>]*as="font"[^>]*>', '', new)
        new = re.sub(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>', '', new)
        new = new.replace('</title>', '</title>' + ICONS, 1)
        if PRELOAD not in new:
            new = new.replace('<link rel="stylesheet"', PRELOAD + '<link rel="stylesheet"', 1)
        if new != old:
            page.write_text(new)
