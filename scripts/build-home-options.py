"""Preview only: four home page designs under /home-options/. Remove this script and that folder once one is chosen."""
from html import escape
from pathlib import Path
import json, re, sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dist/home-options'
sys.path.insert(0, str(ROOT / 'scripts'))
from components import split_price
from version_styles import version_styles
e = lambda x: escape(str(x), quote=True)
models = {v['slug']: v for v in json.loads((ROOT / 'vehicle-catalogue.json').read_text())}
news = json.loads((ROOT / 'news-content.json').read_text())['stories']
CARS = ['tata-punch-ev', 'mahindra-xev-9s', 'mg-windsor-ev', 'tata-nexon-ev']
SCOOTERS = ['tvs-iqube', 'bajaj-chetak', 'ather-rizta', 'vida-vx2']
BASIS = ('<p class="basis">Cars: India’s four highest-selling electric cars in October 2026, by dispatches to dealers '
         '(<a href="https://www.autopunditz.com/post/electric-car-sales-october-2026-india">Autopunditz</a>). Scooters: one model from each of the four brands that sold '
         'most electric two-wheelers in November 2026 (<a href="https://bikeadvice.in/electric-two-wheeler-sales-nov-2026-tvs-bajaj-ather-vida-ola/">BikeAdvice</a>). Ex-showroom prices.</p>')
PAGES = [('/', 'Home'), ('/explore-evs/', 'Explore EVs'), ('/ev-charging/', 'EV Charging'), ('/solar/', 'Solar'), ('/news/', 'News'), ('/about/', 'About Us')]
LOGO = '<a class="logo" href="/" target="_self" aria-label="Renew India, home"><span class="brandmark" aria-hidden="true"></span><span class="wordmark">renew<b>india</b></span></a>'
TOOLS = [('/explore-evs/#running-cost', 'EV running costs', 'Compare electricity and petrol for your driving.'), ('/explore-evs/#price', 'On-road price', 'Add road tax and fees for your city.'),
         ('/solar/#solar-calculator', 'Solar savings', 'Estimate generation, bills and payback.'), ('/solar/#farming', 'Solar farming', 'Solar pumps, irrigation and selling power.'),
         ('/explore-evs/#schemes', 'Government support for EVs', 'Eligibility, dates and official links.'), ('/solar/#schemes', 'Government support for solar', 'PM Surya Ghar and PM-KUSUM.')]
GUIDES = [('/explore-evs/', 'Electric vehicles', 'Prices, range and battery details for 174 cars, scooters, motorcycles and autos.'),
          ('/ev-charging/', 'EV charging', 'Home and public chargers, connector types, and how long a charge takes.'),
          ('/solar/', 'Rooftop solar', 'How a system works, the roof space it needs and the subsidy you may get.')]
assert len(models) == 174
KERALA = 'Kerala. <a href="https://commons.wikimedia.org/wiki/File:Rooftop_Solar_Panels_3KW.jpg">Dr. Chinchu C.</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, resized'
MEHSANA = 'Mehsana, Gujarat. <a href="https://commons.wikimedia.org/wiki/File:Rooftop_Solar_panels_on_homes_in_Mehsana,_Gujarat,_India.jpg">Nizil Shah</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>, resized'


def link(url, body, cls=''): return f'<a href="{url}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} target="_self">{body}</a>'
def name(s): return e(models[s]['brand'] + ' ' + models[s]['name'])
def price(s): return e(split_price(models[s]['price'])[0])
def reach(s): return max(int(x) for x in re.findall(r'\d+', models[s]['range'].split('km')[0])) if 'km' in models[s]['range'] else None
def img(s, backdrop='studio', lazy=True):
    i = next((i for i in models[s]['images'] if i.get('backdrop') == backdrop), models[s]['images'][0])
    return f'<img src="{e(i["path"])}" alt="{e(i["alt"])}" data-backdrop="{i.get("backdrop")}"{" loading=lazy" if lazy else ""}>'
def date(d): return f'{int(d[8:])} {["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][int(d[5:7]) - 1]} {d[:4]}'
def story(n): return link(f'/news/{n["id"]}/', e(n['title']))


NAV = '<nav aria-label="Main navigation">' + ''.join(f'<a href="{u}"{" aria-current=page" if u == "/" else ""} target="_self">{t}</a>' for u, t in PAGES) + '</nav>'
HEADER = f'<header class="top"><div class="wrap">{LOGO}{NAV}</div></header>'
FOOTER = (f'<footer class="foot"><div class="wrap">{LOGO}<p>Independent guides to electric vehicles and solar in India.</p><nav aria-label="Footer navigation">'
          + ''.join(link(u, t) for u, t in PAGES) + link('/explore-evs/#running-cost', 'EV savings') + link('/solar/#solar-calculator', 'Solar savings')
          + '</nav><small>Independent education. Content reviewed 8 October 2026.</small></div></footer>')
SLIDER = '<label class="units"><span>We use <output id="home-units-value" for="home-units">240</output> units a month</span><input id="home-units" type="range" min="120" max="600" step="60" value="240"></label>'
ANSWER = '<dl class="answer"><div><dt>System size</dt><dd id="home-kw">2 kW</dd></div><div><dt>Cost before subsidy</dt><dd id="home-cost">₹1.30 lakh</dd></div><div><dt>Saving a year</dt><dd id="home-saving">₹10,380</dd></div></dl>'
SMALL = '<p class="fine">A planning estimate at ₹8 a unit, with half the output used at home and nothing earned for exports.</p>'
STAY = ('<dl class="stay"><div><dt>Scooter, 3 kWh <span>on a 0.75 kW charger</span></dt><dd>2 hr 40 min</dd></div><div><dt>Car, 40 kWh <span>on a 7.2 kW home charger</span></dt><dd>3 hr 42 min</dd></div>'
        '<div><dt>Car, 60 kWh <span>on a 50 kW fast charger</span></dt><dd>48 min</dd></div></dl><p class="fine">From 20% to 80%, assuming steady power and 90% efficiency. Charging slows as a battery fills.</p>')
ABOUT = 'An independent educational project built in Bengaluru. We link to original sources and show the assumptions behind our estimates.'
def tools(cls='tools'): return f'<ul class="{cls}">' + ''.join(f'<li>{link(u, t)}<p>{d}</p></li>' for u, t, d in TOOLS) + '</ul>'
def item(s, backdrop='studio', lazy=True):
    r = reach(s)
    return f'<li><a href="/explore-evs/{s}/" target="_self">{img(s, backdrop, lazy)}<h3>{name(s)}</h3><p class="price">{price(s)}</p>' + (f'<p class="reach">Up to {r} km claimed range</p>' if r else '') + '</a></li>'


def showroom():
    return f'''<main id="main"><section class="hero"><div class="wrap"><h1>Electric vehicles and solar, explained for India</h1><p>Compare 174 vehicles, work out what solar would save you, and follow the links to our sources.</p><h2>Popular electric cars</h2></div>
<ul class="line wrap" aria-label="Popular electric cars">{''.join(item(s, lazy=False) for s in CARS)}</ul><p class="wrap all">{link('/explore-evs/', 'See all electric vehicles', 'btn')}</p></section>
<section class="wrap block"><h2>Popular electric scooters</h2><ul class="line scooters">{''.join(item(s) for s in SCOOTERS)}</ul>{BASIS}</section>
<section class="solar"><figure><img src="/assets/editorial/rooftop-kerala.jpg" alt="Rooftop solar panels on a building in Kerala" loading="lazy"><figcaption>{KERALA}</figcaption></figure><div><h2>What would rooftop solar save you?</h2>{SLIDER}{ANSWER}{SMALL}<p>{link('/solar/#solar-calculator', 'Open the full calculator', 'btn')} {link('/solar/', 'Read the solar guide', 'more')}</p></div></section>
<section class="wrap block two"><div><h2>Charging times</h2>{STAY}<p>{link('/ev-charging/', 'Read the charging guide', 'more')}</p></div><div><h2>Latest news</h2><ul class="heads">{''.join(f'<li><time datetime="{n["date"]}">{date(n["date"])}</time>{story(n)}</li>' for n in news[:4])}</ul><p>{link('/news/', 'All news', 'more')}</p></div></section>
<section class="wrap block"><h2>Calculators and guidance</h2>{tools()}</section>
<section class="wrap block about"><h2>About Renew India</h2><p>{ABOUT} {link('/about/', 'About the project', 'more')}</p></section></main>'''


def portal():
    rows = lambda group: ''.join(f'<tr><td>{img(s)}</td><th scope="row">{link(f"/explore-evs/{s}/", name(s))}</th><td>{price(s)}</td><td>{f"Up to {reach(s)} km" if reach(s) else "Not listed"}</td></tr>' for s in group)
    return f'''<main id="main"><section class="hero"><div class="wrap"><div><h1>Electric vehicle and solar information for India</h1><p>Prices, running costs, charging and government support, with links to official sources.</p><ul class="tasks">{''.join(f'<li>{link(u, t)}<p>{d}</p></li>' for u, t, d in GUIDES)}</ul></div>
<aside><h2>Latest updates</h2><ul class="heads">{''.join(f'<li><time datetime="{n["date"]}">{date(n["date"])}</time>{story(n)}</li>' for n in news[:4])}</ul>{link('/news/', 'All news', 'more')}</aside></div></section>
<section class="wrap block"><h2>Popular electric vehicles</h2><div class="tables"><table><caption>Cars</caption><thead><tr><th></th><th scope="col">Model</th><th scope="col">Price</th><th scope="col">Claimed range</th></tr></thead><tbody>{rows(CARS)}</tbody></table>
<table><caption>Scooters</caption><thead><tr><th></th><th scope="col">Model</th><th scope="col">Price</th><th scope="col">Claimed range</th></tr></thead><tbody>{rows(SCOOTERS)}</tbody></table></div>{BASIS}<p>{link('/explore-evs/', 'See all 174 vehicles', 'btn')}</p></section>
<section class="band"><div class="wrap"><h2>Calculators and government support</h2>{tools()}</div></section>
<section class="wrap block two"><div><h2>Estimate rooftop solar for your home</h2>{SLIDER}{ANSWER}{SMALL}<p>{link('/solar/#solar-calculator', 'Open the full calculator', 'btn')}</p></div><figure><img src="/assets/editorial/rooftop-kerala.jpg" alt="Rooftop solar panels on a building in Kerala" loading="lazy"><figcaption>{KERALA}</figcaption></figure></section>
<section class="wrap block two rule"><div><h2>How long charging takes</h2>{STAY}<p>{link('/ev-charging/', 'Read the charging guide', 'more')}</p></div><div><h2>About Renew India</h2><p>{ABOUT}</p><p>{link('/about/', 'About the project', 'more')}</p></div></section></main>'''


def journal():
    lead = next(n for n in news if n['id'].startswith('pm-surya-ghar-january'))
    rest = [n for n in news if n is not lead and n.get('featured')][:4]
    entry = lambda s: f'<li><a href="/explore-evs/{s}/" target="_self">{img(s)}<span><b>{name(s)}</b><span>{price(s)}</span></span></a></li>'
    return f'''<main id="main" class="wrap"><h1>Electric vehicles and solar in India</h1><div class="front"><article class="lead"><figure><img src="/assets/editorial/rooftop-kerala.jpg" alt="{e(lead["photo"]["alt"])}"><figcaption>Illustrative photograph: {KERALA}</figcaption></figure><h2>{story(lead)}</h2><p>{e(lead["summary"])}</p><p class="by"><time datetime="{lead["date"]}">{date(lead["date"])}</time>, {e(lead["source"])}</p></article>
<div class="col">{''.join(f'<article><h3>{story(n)}</h3><p>{e(n["summary"])}</p><p class="by"><time datetime="{n["date"]}">{date(n["date"])}</time></p></article>' for n in rest[:3])}<p>{link('/news/', 'All news', 'more')}</p></div>
<aside><h2>Popular electric cars</h2><ul class="pop">{''.join(entry(s) for s in CARS)}</ul><h2>Popular scooters</h2><ul class="pop">{''.join(entry(s) for s in SCOOTERS)}</ul>{BASIS}<p>{link('/explore-evs/', 'All 174 vehicle guides', 'more')}</p></aside></div>
<section class="solar"><div><h2>What size of rooftop solar does your home need?</h2>{SLIDER}{SMALL}</div><div>{ANSWER}<p>{link('/solar/#solar-calculator', 'Open the full calculator', 'btn')} {link('/solar/', 'Read the solar guide', 'more')}</p></div></section>
<section class="three"><div><h2>Charging times</h2>{STAY}<p>{link('/ev-charging/', 'Read the charging guide', 'more')}</p></div><div class="wide"><h2>Calculators and guidance</h2>{tools()}</div></section>
<section class="about"><h2>About Renew India</h2><p>{ABOUT} {link('/about/', 'About the project', 'more')}</p></section></main>'''


def energy():
    def tile(s): return f'<li><a href="/explore-evs/{s}/" target="_self">{img(s, "photo")}<div><h3>{name(s)}</h3><p>{price(s)}</p></div></a></li>'
    return f'''<main id="main"><section class="hero"><img src="/assets/editorial/rooftop-kerala.jpg" alt="Rooftop solar panels on a building in Kerala"><div class="panel"><h1>Cleaner energy for your home and your drive</h1><p>Independent guides to electric vehicles, charging and rooftop solar in India.</p><p>{link('/explore-evs/', 'Explore EVs', 'btn')} {link('/solar/', 'Solar guide', 'btn alt')}</p></div><p class="credit">{KERALA}</p></section>
<section class="wrap block"><h2>Popular electric cars</h2><ul class="tiles">{''.join(tile(s) for s in CARS)}</ul><h2 class="sub">Popular electric scooters</h2><ul class="line">{''.join(item(s) for s in SCOOTERS)}</ul>{BASIS}<p>{link('/explore-evs/', 'See all 174 vehicles', 'btn')}</p></section>
<section class="solar"><div class="wrap"><div><h2>Put your roof to work</h2><p>Look for the units on your electricity bill, then move the slider.</p>{SLIDER}{SMALL}</div><div>{ANSWER}<p>{link('/solar/#solar-calculator', 'Open the full calculator', 'btn')}</p></div></div></section>
<section class="wrap block two"><div><h2>Charge at home or on the road</h2>{STAY}<p>{link('/ev-charging/', 'Read the charging guide', 'btn alt')}</p></div><div><h2>Calculators and guidance</h2>{tools()}</div></section>
<section class="pale"><div class="wrap block"><h2>Latest news</h2><ul class="cards">{''.join(f'<li><time datetime="{n["date"]}">{date(n["date"])}</time><h3>{story(n)}</h3><p>{e(n["summary"])}</p></li>' for n in news[:3])}</ul><p>{link('/news/', 'All news', 'more')}</p></div></section>
<section class="wrap block two about"><h2>About Renew India</h2><p>{ABOUT} {link('/about/', 'About the project', 'more')}</p></section></main>'''


OPTIONS = [('showroom', 'Showroom', 'White and clean, like a car maker’s site. The popular cars are the first thing you see.', showroom),
           ('portal', 'Information portal', 'Navy and white, like an official service. Clear links, tables and dated updates.', portal),
           ('journal', 'News journal', 'A newspaper front page, with serif headlines and popular EVs down the side.', journal),
           ('energy', 'Energy company', 'One big solar photo, sky blue and green, with large pictures of cars on the road.', energy)]


def page(title, css, body, script=''):
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>{title}</title>'
            f'<link rel="stylesheet" href="/home-options/base.css">' + (f'<link rel="stylesheet" href="/home-options/{css}.css">' if css != 'compare' else '') + f'</head><body class="{css}">{body}{script}</body></html>')


for i, (key, label, _, build) in enumerate(OPTIONS):
    bar = ('<nav class="switch" aria-label="Home page designs">' + ''.join(f'<a href="/home-options/{k}/"{" aria-current=page" if k == key else ""} target="_self"><b>{n + 1}</b><span>{l}</span></a>' for n, (k, l, _, _) in enumerate(OPTIONS)) + '</nav>')
    (OUT / key).mkdir(parents=True, exist_ok=True)
    (OUT / key / 'index.html').write_text(page(f'Design {i + 1}: {label}', key, f'<a class="skip" href="#main" target="_self">Skip to content</a>{HEADER}{build()}{FOOTER}{bar}', '<script src="/calculations.js?v=6"></script><script src="/home.js?v=2"></script>'))
(OUT / 'index.html').write_text(page('Renew India: four home page designs', 'compare', f'<main id="main"><header>{LOGO}<h1>Four home page designs</h1><p>Open each one to scroll through it and try it on your phone. Tell me the number you like, or mix parts from different ones.</p></header><ol>'
    + ''.join(f'<li><a href="/home-options/{k}/" target="_self"><h2>{n + 1}. {l}</h2><p>{d}</p><img src="/home-options/{k}.jpg" alt="Design {n + 1}, {l}" width="1000" height="1500"></a></li>' for n, (k, l, d, _) in enumerate(OPTIONS)) + '</ol></main>'))
version_styles()
print('Built', len(OPTIONS), 'home page designs.')
