"""Refresh the home page counts and vehicle finder from the published catalogue and news data."""
from pathlib import Path
from html import escape
import json,re
from components import split_price
root=Path(__file__).resolve().parents[1]
p=root/'dist/index.html';s=p.read_text()
models=json.loads((root/'vehicle-catalogue.json').read_text())
priority={'Tata':0,'Mahindra':1,'Maruti Suzuki':2,'MG':3,'Hyundai':4}
models.sort(key=lambda v:(priority.get(v['brand'],10),v['brand'].lower(),v['priceMin'] or 1e10,v['name'].lower()))
values={'catalogue-count':len(models),'news-article-count':len(json.loads((root/'news-content.json').read_text())['stories'])}
for name,value in values.items():
 s,n=re.subn(r'(<strong id="'+name+r'">)\d+(</strong>)',lambda m:m[1]+str(value)+m[2],s)
 if n!=1:raise ValueError('Missing home stat '+name)
# Compact data for dist/home.js.
kinds={'car':'car','scooter':'two-wheeler','motorcycle':'two-wheeler','three-wheeler':'three-wheeler'}
data=[{'slug':v['slug'],'brand':v['brand'],'name':v['name'],'type':kinds[v['type']],'price':split_price(v['price'])[0],'note':split_price(v['price'])[1],'min':v['priceMin'] or 0,
       'image':v['images'][0]['path'],'backdrop':v['images'][0].get('backdrop','photo')} for v in models]
(root/'dist/finder-data.js').write_text('window.finderModels='+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';')
# Render the finder's starting answer (cars under ₹15 lakh) so it works before scripts load.
# Keep this order in step with pick() in dist/home.js: one per brand first, clean photos first.
def pick(kind,limit):
 matches=[v for v in data if v['type']==kind and 0<v['min']<=limit]
 seen={}
 for v in matches:
  v['turn']=seen.get(v['brand'],0);seen[v['brand']]=v['turn']+1
 return matches,sorted(matches,key=lambda v:(v['turn'],v['backdrop']=='photo'))[:10]
matches,shown=pick('car',1500000)
e=lambda x:escape(str(x),quote=True)
shelf=''.join('<li><a href="/explore-evs/'+e(v['slug'])+'/" target="_self"><img src="'+e(v['image'])+'" alt="" width="664" height="415" data-backdrop="'+e(v['backdrop'])+'"><h2>'+e(v['brand']+' '+v['name'])+'</h2><span class="plate">'+e(v['price'])+'</span>'+('<span class="plate-note">'+e(v['note'])+'</span>' if v['note'] else '')+'</a></li>' for v in shown)
s,n=re.subn(r'(<ul id="finder-shelf"[^>]*>).*?(</ul>)',lambda m:m[1]+shelf+m[2],s,flags=re.S)
if n!=1:raise ValueError('Missing home finder')
s=re.sub(r'(<button class="button" id="finder-go"[^>]*>).*?(</button>)',lambda m:m[1]+f'See all {len(matches)} cars'+m[2],s)
p.write_text(s)
print('Refreshed home catalogue/news counts and finder.')

# Revalidate stylesheet URLs after generating pages.
from version_styles import version_styles
version_styles()
