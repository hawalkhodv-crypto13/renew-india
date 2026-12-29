"""Build the home page from the catalogue and news data. The header and footer come from site_chrome.py."""
from html import escape
from pathlib import Path
import json, re
from components import split_price
from site_chrome import PRELOAD, header, footer
from version_styles import version_styles

ROOT = Path(__file__).resolve().parents[1]
e = lambda x: escape(str(x), quote=True)
models = {v['slug']: v for v in json.loads((ROOT / 'vehicle-catalogue.json').read_text())}
content = json.loads((ROOT / 'news-content.json').read_text())
updated = content['updated']
news = sorted(content['stories'], key=lambda n: n['date'], reverse=True)
featured = [n for n in news if n['featured']][:3]

# Popular vehicles. When new sales figures come out, update the slugs and the basis text together.
CARS = ['mahindra-xev-9s', 'tata-punch-ev', 'tata-nexon-ev', 'mg-windsor-ev']
SCOOTERS = ['tvs-iqube', 'bajaj-chetak', 'ather-rizta', 'vida-vx2']
BASIS = ('Cars: top four in ElecTree’s November 2026 registration snapshot (includes some resales) '
         '(<a href="https://evelectree.com/public/article/top-3-best-selling-evs-in-november-2026-xev-9s-overtakes-punch-ev-1420" target="_self">Top three</a> and <a href="https://evelectree.com/article/jsw-mgs-november-2026-retail-sales-tomahawk-has-not-lifted-total-sales-1433" target="_self">Windsor</a>). Scooters: one model from each of the four brands that sold '
         'most electric two-wheelers in November 2026 (<a href="https://bikeadvice.in/electric-two-wheeler-sales-nov-2026-tvs-bajaj-ather-vida-ola/" target="_self">BikeAdvice</a>). Ex-showroom prices.')
TOOLS = [('/explore-evs/#running-cost', 'EV running costs', 'Compare electricity and petrol for your driving.'), ('/explore-evs/#price', 'On-road price', 'Add road tax and fees for your city.'),
         ('/solar/#solar-calculator', 'Solar savings', 'Estimate generation, bills and payback.'), ('/solar/#farming', 'Solar farming', 'Solar pumps, irrigation and selling power.'),
         ('/explore-evs/#schemes', 'Government support for EVs', 'Eligibility, dates and official links.'), ('/solar/#schemes', 'Government support for solar', 'PM Surya Ghar and PM-KUSUM.')]

MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def link(url, body, cls=''):
    return f'<a href="{url}"' + (f' class="{cls}"' if cls else '') + f' target="_self">{body}</a>'


def date(d):
    return f'{int(d[8:])} {MONTHS[int(d[5:7]) - 1]} {d[:4]}'


def vehicle(slug, lazy=True):
    v = models[slug]
    photo = next((i for i in v['images'] if i.get('backdrop') == 'studio'), v['images'][0])
    km = [int(x) for x in re.findall(r'\d+', v['range'].split('km')[0])] if 'km' in v['range'] else []
    return (f'<li><a href="/explore-evs/{slug}/" target="_self"><img src="{e(photo["path"])}" alt="" width="664" height="415" data-backdrop="{e(photo.get("backdrop", "photo"))}"' + (' loading="lazy"' if lazy else '')
            + f'><h3>{e(v["brand"] + " " + v["name"])}</h3><p class="price">{e(split_price(v["price"])[0])}</p>' + (f'<p class="reach">Up to {max(km)} km claimed range</p>' if km else '') + '</a></li>')



def story(n):
    p = n.get('photo')
    figure = (f'<figure><img src="{e(p["path"])}" alt="{e(p["alt"])}" loading="lazy"><figcaption>{e(p["caption"])} {e(p["author"])}, {e(p["license"])}</figcaption></figure>') if p else ''
    return (f'<article>{figure}<p class="when"><span>{e(", ".join(n["categories"]))}</span> Source date: <time datetime="{n["date"]}">{date(n["date"])}</time></p><h3>{link("/news/" + n["id"] + "/", e(n["title"]))}</h3>'
            f'<p>{e(n["summary"])}</p><p class="from"><span>{e(n["source"])}</span><span class="read" aria-hidden="true">Read article</span></p></article>')


main = f'''<main id="main" class="home"><section class="hero"><div class="wrap"><h1>Electric vehicles and solar, explained for India</h1><p>Compare <span id="catalogue-count">{len(models)}</span> vehicles, work out what solar would save you, and follow the links to our sources.</p><h2>Popular electric cars</h2>
<ul class="line">{''.join(vehicle(s, lazy=False) for s in CARS)}</ul><p class="all">{link('/explore-evs/', 'See all electric vehicles', 'button')}</p></div></section>
<section class="wrap block"><h2>Popular electric scooters</h2><ul class="line">{''.join(vehicle(s) for s in SCOOTERS)}</ul><p class="micro basis">{BASIS}</p></section>
<section class="roof" id="pathways"><figure><img src="/assets/editorial/rooftop-kerala.jpg" alt="Rooftop solar panels on a building in Kerala" width="1280" height="960" loading="lazy"><figcaption>Kerala. <a href="https://commons.wikimedia.org/wiki/File:Rooftop_Solar_Panels_3KW.jpg" target="_self">Dr. Chinchu C.</a>, <a href="https://creativecommons.org/licenses/by/4.0/" target="_self">CC BY 4.0</a>, resized</figcaption></figure>
<div><h2>What would rooftop solar save you?</h2><label class="units"><span>We use <output id="home-units-value" for="home-units">240</output> units a month</span><input id="home-units" type="range" min="120" max="600" step="60" value="240"></label>
<dl class="roof-answer"><div><dt>System size</dt><dd id="home-kw">2 kW</dd></div><div><dt>Cost before subsidy</dt><dd id="home-cost">₹1.30 lakh</dd></div><div><dt>Saving a year</dt><dd id="home-saving">₹10,380</dd></div></dl>
<p class="micro">A planning estimate at ₹8 a unit, with half the output used at home and nothing earned for exports.</p><div class="actions">{link('/solar/#solar-calculator', 'Open the full calculator', 'button')}{link('/solar/', 'Read the solar guide', 'more')}</div></div></section>
<section class="wrap block" id="daily-renew"><div class="section-head"><h2>Latest news</h2><p class="micro">Last updated {date(updated)} {link('/news/', f'All <span id="news-article-count">{len(news)}</span> articles', 'more')}</p></div><div class="front">{''.join(story(n) for n in featured)}</div></section>
<section class="wrap block ruled two"><div><h2>Charging times</h2><p>How long a charge from 20% to 80% takes depends on the battery and the charger you plug into.</p><p class="all">{link('/ev-charging/', 'Read the charging guide', 'button button-secondary')}</p></div>
<div><dl class="stay"><div><dt>Scooter, 3 kWh <span>on a 0.75 kW charger</span></dt><dd>2 hr 40 min</dd></div><div><dt>Car, 40 kWh <span>on a 7.2 kW home charger</span></dt><dd>3 hr 42 min</dd></div><div><dt>Car, 60 kWh <span>on a 50 kW fast charger</span></dt><dd>48 min</dd></div></dl>
<p class="micro">Assumes steady power and 90% efficiency. Charging slows as a battery fills.</p></div></section>
<section class="wrap block ruled"><h2>Calculators and guidance</h2><ul class="tools">{''.join(f'<li>{link(u, t, "button button-secondary")}<p>{d}</p></li>' for u, t, d in TOOLS)}</ul></section>
<section class="wrap block ruled about"><h2>About Renew India</h2><p>An independent educational project built in Bengaluru. We link to original sources and show the assumptions behind our estimates. {link('/about/', 'About the project', 'more')}</p></section></main>'''

page = ROOT / 'dist/index.html'
head = re.search(r'<head>.*?</head>', page.read_text(), re.S).group()
page.write_text(f'<!doctype html><html lang="en">{head}<body><a class="skip" href="#main" target="_self">Skip to content</a>{header("/")}{main}{footer()}'
                '<script src="/calculations.js?v=6"></script><script src="/home.js?v=3"></script></body></html>')
version_styles()
print('Built the home page.')

# Keep the public origin and sitemap synchronized with generated pages.
from site_seo import sync_seo
sync_seo()
