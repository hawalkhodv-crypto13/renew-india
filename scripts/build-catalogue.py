"""Build static EV listings and model pages from the verified catalogue."""
from pathlib import Path
from html import escape as esc
import json,re,hashlib
from datetime import date
from components import road_widget,running_widget,subsidy,split_price
root=Path(__file__).resolve().parents[1];dist=root/'dist'
models=json.loads((root/'vehicle-catalogue.json').read_text())
# Retain distinct photographs even when a source exposes the same file at two URLs.
for model in models:
 seen=set();photos=[]
 for photo in model['images']:
  digest=hashlib.sha256((dist/photo['path'].lstrip('/')).read_bytes()).hexdigest()
  if digest not in seen:photos.append(photo);seen.add(digest)
 model['images']=photos
 if len(photos)<2:raise ValueError('At least two distinct photos required: '+model['slug'])
(root/'vehicle-catalogue.json').write_text(json.dumps(models,ensure_ascii=False,indent=2))
e=lambda x:esc(str(x),quote=True)
priority={'Tata':0,'Mahindra':1,'Maruti Suzuki':2,'MG':3,'Hyundai':4}
models.sort(key=lambda v:(v['type']!='car',priority.get(v['brand'],10),v['brand'].lower(),v['priceMin'] or 1e10,v['name'].lower()))
base=(dist/'explore-evs/index.html').read_text()
header=re.search(r'<header>.*?</header>',base,re.S).group()
footer=re.search(r'<footer>.*?</footer>',base,re.S).group()
price=road_widget()
schemes=re.search(r'<section id="schemes".*?</section>',base,re.S).group()
def shell(title,description,body,extra=''):
 return '<!doctype html><html lang="en"><head><script src="/navigation.js?v=6"></script><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+e(title)+' — Renew India</title><meta name="description" content="'+e(description)+'"><link rel="stylesheet" href="/style.css"><link rel="stylesheet" href="/catalogue.css"></head><body><a class="skip" href="#main" target="_self">Skip to content</a>'+header+'<main id="main">'+body+'</main>'+footer+extra+'</body></html>'
def link(url,text,cls=''):return '<a target="_self" href="'+e(url)+'"'+(' class="'+cls+'"' if cls else '')+'>'+text+'</a>'
def type_name(v):return {'car':'Electric car','scooter':'Electric scooter','motorcycle':'Electric motorcycle','three-wheeler':'Electric auto-rickshaw'}[v['type']]
def photo(img,**attrs):
 # The backdrop tells the stylesheet how to seat a photo on the page: "studio"
 # already matches, "white" is blended in, and a location "photo" fills its frame.
 extra=''.join(' '+k+'="'+e(x)+'"' for k,x in attrs.items())
 return '<img src="'+e(img['path'])+'" alt="'+e(img['alt'])+'" data-backdrop="'+e(img.get('backdrop','photo'))+'"'+extra+'>'
def price_line(v,cls=''):
 return '<p class="price'+(' '+cls if cls else '')+'">'+e(split_price(v['price'])[0])+'</p>'
def price_note(v):
 note=split_price(v['price'])[1]
 return '<p class="price-note">'+e(note)+'</p>' if note else ''
def card(v):
 url='/explore-evs/'+v['slug']+'/'
 return '<article class="ev-card" data-price="'+e(v.get('priceMin') or '')+'" data-slug="'+e(v['slug'])+'" data-type="'+e(v['type'])+'" data-body="'+e(v.get('body',''))+'" data-brand="'+e(v['brand'])+'" data-name="'+e(v['name'])+'"><a class="ev-card-link" href="'+url+'" target="_self"><div class="ev-card-photo">'+photo(v['images'][0],loading='lazy',width=720,height=450)+'</div>'+'<div class="ev-card-body"><h2><span class="maker">'+e(v['brand'])+'</span> '+e(v['name'])+'</h2><span class="ev-card-style">'+e(v.get('body',type_name(v)))+'</span>'+price_line(v)+price_note(v)+'<dl class="ev-card-specs"><div><dt>Claimed range</dt><dd>'+e(v['range'])+'</dd></div><div><dt>Battery</dt><dd>'+e(v['battery'])+'</dd></div></dl><p class="ev-price-note">'+e(v.get('priceNote','Ex-showroom estimate; confirm local quote.'))+'</p></div></a><label class="ev-compare"><input type="checkbox" data-compare="'+e(v['slug'])+'"> Add to comparison</label></article>'

def variant_table(v):
 variants=v.get('variants',[])
 if not variants:return ''
 return '<section class="model-variants"><details><summary>Compare battery and range by variant ('+str(len(variants))+')</summary><p class="micro">Source-listed specifications. Range cycles may differ; this is not a real-world range test.</p><div class="variant-table-wrap"><table><thead><tr><th>Variant</th><th>Battery</th><th>Listed range</th></tr></thead><tbody>'+''.join('<tr><th>'+e(x['name'])+'</th><td>'+e(x['battery'])+'</td><td>'+e(x['range'])+'</td></tr>' for x in variants)+'</tbody></table></div></details></section>'

brands=sorted(set(v['brand'] for v in models))
intro='<div class="breadcrumbs">'+link('/','Home')+'<span>/</span><span>Explore EVs</span></div><section id="explore" class="section ev-catalogue"><div class="section-head"><div><h1 class="section-title">Electric vehicles in India</h1></div><p>Browse cars, scooters, motorcycles and electric autos. Compare prices and specifications.</p></div><nav class="section-links"><a href="#running-cost" target="_self">Running costs</a><a href="#price" target="_self">On-road price</a><a href="#schemes" target="_self">Government support</a></nav><div class="ev-toolbar"><div class="tabs" aria-label="Vehicle category"><button type="button" data-ev-type="all" class="active" aria-pressed="true">All vehicles</button><button type="button" data-ev-type="car" aria-pressed="false">Electric cars</button><button type="button" data-ev-type="two-wheeler" aria-pressed="false">Two-wheelers</button><button type="button" data-ev-type="three-wheeler" aria-pressed="false">Electric autos</button></div><label class="search"><span aria-hidden="true">⌕</span><input id="ev-search" type="search" placeholder="Search brand, model or body style" aria-label="Search vehicles"></label><label class="ev-brand-label">Brand <select id="ev-brand"><option value="all">All brands</option>'+''.join('<option>'+e(b)+'</option>' for b in brands)+'</select></label><label class="ev-brand-label">Body style <select id="ev-body"><option value="all">All body styles</option><option value="suv">SUV / crossover</option><option value="compact">Compact car / hatchback</option><option value="sedan">Sedan</option><option value="mpv">MPV / MUV</option><option value="sport">GT / shooting brake / roadster</option><option value="other">Other / unspecified</option></select></label><label class="ev-budget-label">Maximum budget <select id="ev-budget"><option value="all">Any budget</option><option value="100000">Up to ₹1 lakh</option><option value="200000">Up to ₹2 lakh</option><option value="500000">Up to ₹5 lakh</option><option value="1000000">Up to ₹10 lakh</option><option value="1500000">Up to ₹15 lakh</option><option value="2000000">Up to ₹20 lakh</option><option value="3000000">Up to ₹30 lakh</option><option value="5000000">Up to ₹50 lakh</option></select></label><button type="button" class="ev-reset" id="ev-reset">Reset filters</button></div><div class="ev-catalogue-meta"><p id="ev-count" role="status" aria-live="polite">'+str(len(models))+' models</p><span>Manufacturer, CarWale and BikeWale listings; see individual price checks</span></div><p class="micro ev-range-note">Budget filters use the lowest listed ex-showroom variant price, not an on-road total. Battery-rental and subsidy conditions may apply; read each price note. Ranges reported by the source are not guaranteed real-world distance; test cycles can differ. Battery, features and price depend on the variant; confirm current availability with the seller.</p><div id="ev-grid" class="ev-grid">'+''.join(card(v) for v in models)+'</div><div id="ev-empty" class="ev-empty" hidden><h2>No matching vehicles</h2><p>Try another model, brand or category.</p></div><aside class="compare-tray" id="ev-compare-tray" aria-label="Selected vehicles" hidden><div class="compare-tray-summary"><strong id="ev-compare-count" aria-live="polite">0 of 3 selected</strong><div id="ev-compare-chips" class="compare-chips"></div><p id="ev-compare-message" role="status"></p></div><div class="compare-tray-actions"><button type="button" id="ev-clear-compare" class="compare-text-button">Clear</button><button type="button" id="ev-open-compare" class="compare-primary" disabled>Compare vehicles</button></div></aside><dialog id="ev-comparison" class="compare-dialog" aria-labelledby="ev-compare-title" hidden><div class="compare-dialog-header"><div><h2 id="ev-compare-title">Compare vehicles</h2><p id="ev-compare-subtitle">Review your shortlist at a glance.</p></div><button type="button" id="ev-close-compare" class="compare-close" aria-label="Close comparison">Close ✕</button></div><p class="compare-guide">Compare the same variant and test cycle. Listed range is not real-world distance; price and battery conditions can differ. See each model guide for sources and exact details.</p><div class="compare-scroll" id="ev-compare-table" tabindex="0" role="region" aria-label="Side-by-side specifications"></div><p class="compare-scroll-hint">Swipe or scroll across to see every selected vehicle.</p><div class="compare-dialog-footer"><button type="button" id="ev-back-compare" class="compare-text-button">Back to browsing</button></div></dialog><div class="info-line"><b>What is the on-road price?</b><span>Ask for an itemised quote for your exact variant and city, including battery ownership, insurance and registration.</span>'+link('#price','Estimate it')+'</div></section>'
(dist/'explore-evs/index.html').write_text(shell('Electric Vehicles in India: Prices, Range & Comparison','Compare electric cars, scooters, motorcycles and autos by price, claimed range and battery. Filter by budget, estimate on-road and running costs, and check price conditions.',intro+price+running_widget()+schemes,'<script src="/catalogue-data.js?v=2"></script><script src="/catalogue.js?v=3"></script><script src="/calculations.js?v=6"></script><script src="/road-rules.js?v=6"></script><script src="/calculators.js?v=7"></script>').replace('href="/catalogue.css"','href="/catalogue.css?v=2"'))
for v in models:
 url='/explore-evs/'+v['slug']+'/'
 name=v['brand']+' '+v['name'];imgs=v['images'];first=imgs[0]
 specs=[('Claimed range',v['range']),('Battery',v['battery'])]+([('Charging',v['charging'])] if v.get('charging') else [])
 body='<div class="breadcrumbs">'+link('/','Home')+'<span>/</span>'+link('/explore-evs/','Explore EVs')+'<span>/</span><span>'+e(name)+'</span></div><div class="model-page"><section class="model-stage"><div class="model-gallery"><figure><button class="gallery-main-button" id="gallery-expand" type="button" aria-label="Open larger vehicle photo">'+photo(first,id='gallery-main',width=1200,height=800)+'<span class="gallery-expand-label">View larger</span></button><figcaption id="gallery-caption">'+e(first['alt'])+'</figcaption></figure><div class="gallery-controls"><button type="button" id="gallery-prev" aria-label="Previous photo">←</button><span id="gallery-count" role="status">1 / '+str(len(imgs))+'</span><button type="button" id="gallery-next" aria-label="Next photo">→</button></div><div class="gallery-thumbnails" aria-label="Choose a vehicle photo">'
 for i,img in enumerate(imgs):body+='<button type="button" data-photo="'+str(i)+'" aria-label="Show photo '+str(i+1)+': '+e(img['alt'])+'" aria-pressed="'+str(i==0).lower()+'"><img src="'+e(img['path'])+'" alt="" width="150" height="100" loading="lazy"></button>'
 body+='</div><p class="photo-note">Images of this model from the sources listed below. Colour, equipment and market specification may differ from the variant you choose.</p></div><div class="model-summary"><h1><span class="maker">'+e(v['brand'])+'</span> '+e(v['name'])+'</h1><p class="model-kind">'+e(type_name(v))+(', '+e(v['body']) if v.get('body') else '')+'</p>'+price_line(v,'model-price')+price_note(v)+'<p class="micro">'+e(v.get('priceNote',''))+'</p><dl class="model-specs">'
 for key,val in specs:body+='<div><dt>'+e(key)+'</dt><dd>'+e(val)+'</dd></div>'
 body+='</dl><div class="actions">'+link('#price','Work out the on-road price','button')+link('/explore-evs/?compare='+v['slug'],'Add to comparison','button button-secondary')+'</div></div></section><nav class="model-section-nav" aria-label="Model sections">'+link('#highlights','Features')+link('#price','On-road price')+link('#ownership','Before you buy')+link('#sources','Sources and photos')+link('/explore-evs/#running-cost','Running costs')+link('/explore-evs/','All EVs')+'</nav>'
 if v.get('benefits'):body+='<section id="highlights" class="model-details"><h2>Features</h2><ul class="model-benefits">'+''.join('<li>'+e(b)+'</li>' for b in v['benefits'])+'</ul></section>'
 else:body+='<span id="highlights"></span>'
 body+=variant_table(v)+road_widget(v).replace('<form class="road-form"',subsidy(v)+'<form class="road-form"',1)+'<section id="ownership" class="model-details"><h2>Before you buy</h2><div class="model-facts">'+''.join('<p>'+e(f)+'</p>' for f in v.get('facts',[]))+('<p>Compare boot space, charger inclusion and the exact grade in your quote: '+link('/explore-evs/?compare=ather-konarc%2Cather-rizta','Compare Ather Konarc and Rizta')+'.</p>' if v['slug'] in {'ather-konarc','ather-rizta'} else '')+'<details><summary>Plan your charging</summary><p>Check parking access, the required charger, installation costs and the charging options along your usual routes. Use the manufacturer’s charging guidance for this model. Estimate a top-up with the <a href="/ev-charging/#calculators" target="_self">EV charging cost and time calculators</a>.</p></details><details><summary>Compare the exact variant</summary><p>Confirm battery size, test-cycle range, warranty terms, local service coverage and what is included in the written quote. A starting price and the longest claimed range can refer to different variants.</p></details>'+link('/explore-evs/#schemes','Government support for EVs')+'</div></section><section id="sources" class="model-sources"><h2>Sources and photo credits</h2><p>Source: '+e(v.get('sourceLabel','Manufacturer'))+'. Prices vary by location and battery ownership plan. '+e(v.get('availabilityNote','Listed in the manufacturer’s India range. Confirm your chosen variant and delivery availability locally.'))+'</p><p>'+('Price reference checked '+e(v['priceChecked'])+'. ' if v.get('priceChecked') else '')+(''+e(v['reviewScope'])+' checked '+e(date.fromisoformat(v['reviewedOn']).strftime('%d %B %Y').lstrip('0'))+'. ' if v.get('reviewScope') and v.get('reviewedOn') else '')+'Specifications and photo credits link to the named model sources.</p><ul>'
 sources=list(dict.fromkeys([v['officialUrl']]+[x if isinstance(x,str) else x.get('url','') for x in v.get('sources',[])]))
 for i,u in enumerate(sources):
  if u:body+='<li>'+link(u,('Model specifications' if i==0 else 'Additional model information')+' ↗')+'</li>'
 body+='</ul><details><summary>Photo sources ('+str(len(imgs))+')</summary><ol>'
 for img in imgs:
  credit=img.get('credit')
  attribution=(' · '+e(credit['author'])+' · '+link(credit['licenseUrl'],e(credit['license']))+' · '+e(credit['changes'])) if credit else ''
  body+='<li>'+link(img.get('sourceUrl') or img.get('url'),e(img['alt'])+' ↗')+attribution+'</li>'
 body+='</ol></details></section></div><dialog id="photo-dialog" class="photo-dialog"><div class="photo-dialog-toolbar"><span id="dialog-count"></span><button type="button" id="dialog-close" aria-label="Close photo gallery">Close ✕</button></div><img id="dialog-image" alt=""><div class="photo-dialog-controls"><button type="button" id="dialog-prev" aria-label="Previous photo">← Previous</button><span id="dialog-caption"></span><button type="button" id="dialog-next" aria-label="Next photo">Next →</button></div></dialog>'
 path=dist/'explore-evs'/v['slug']/'index.html';path.parent.mkdir(parents=True,exist_ok=True)
 image_json=json.dumps([{'src':x['path'],'alt':x['alt'],'backdrop':x.get('backdrop','photo')} for x in imgs],ensure_ascii=False).replace('<','\\u003c')
 meta_title = name + (' Price, Range & Specs in India' if v.get('priceMin') else ' Range, Battery & Photos')
 range_hint = v["range"].removesuffix(" (listed; varies by variant)")
 meta_description = (f"{name}: claimed range {range_hint}, battery {v['battery']}. "
                     + ('See ex-showroom price conditions, variants and on-road cost estimates.' if v.get('priceMin')
                        else 'Historical model guide with photos and specifications; no current list price.'))
 path.write_text(shell(meta_title,meta_description,body,'<script type="application/json" id="gallery-data">'+image_json+'</script><script src="/gallery.js?v=2"></script><script src="/calculations.js?v=6"></script><script src="/road-rules.js?v=6"></script><script src="/calculators.js?v=7"></script>'))
# The listing is server-rendered; only comparison needs the compact data payload.
compact=[{**{k:v[k] for k in ['slug','brand','name','type','body','range','battery','price','priceMin','priceNote','availabilityNote','variants']}, 'charging':v.get('charging'), 'image':{'path':v['images'][0]['path'],'alt':v['images'][0]['alt']}} for v in models]
(dist/'catalogue-data.js').write_text('window.evCatalogue='+json.dumps(compact,ensure_ascii=False).replace('<','\\u003c')+';')
print('Built',len(models),'model pages with',sum(len(v['images']) for v in models),'photos')

# The home page shows prices from the same catalogue.
import runpy
runpy.run_path(str(root/'scripts/build-home.py'))

# Revalidate stylesheet URLs after generating pages.
from version_styles import version_styles
version_styles()

# Keep the public origin and sitemap synchronized with generated pages.
from site_seo import sync_seo
sync_seo()
