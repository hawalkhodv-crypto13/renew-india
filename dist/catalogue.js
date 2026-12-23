(() => {
  const grid=document.querySelector('#ev-grid');
  if(!grid)return;
  const cards=[...grid.querySelectorAll('.ev-card')], search=document.querySelector('#ev-search'), brand=document.querySelector('#ev-brand');
  const tabs=[...document.querySelectorAll('[data-ev-type]')], selected=new Set();
  const models=new Map(window.evCatalogue.map(v=>[v.slug,v]));
  const budget=document.querySelector('#ev-budget');
  const body=document.querySelector('#ev-body');
  let type='all';
  const params=new URLSearchParams(location.search);
  if(['car','two-wheeler','three-wheeler'].includes(params.get('type')))type=params.get('type');
  search.value=params.get('q')||'';
  if([...budget.options].some(x=>x.value===params.get('budget')))budget.value=params.get('budget');
  if([...brand.options].some(x=>x.value===params.get('brand')))brand.value=params.get('brand');
  if([...body.options].some(x=>x.value===params.get('body'))){body.value=params.get('body');if(body.value!=='all')type='car';}
  const normalize=s=>String(s||'').normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f]/g,'').replace(/([a-z])([0-9])/g,'$1 $2').replace(/([0-9])([a-z])/g,'$1 $2').replace(/[^a-z0-9]+/g,' ').trim().replace(/\s+/g,' ');
  const words=s=>normalize(s).split(' ').filter(Boolean).map(w=>['ev','electric','bev'].includes(w)?'electric':w);
  function category(v){
    if(v.type!=='car')return [];
    const b=normalize(v.body), c=[];
    if(/suv|crossover/.test(b))c.push('suv');
    if(/hatchback|compact sedan|compact car/.test(b))c.push('compact');
    if(/sedan/.test(b))c.push('sedan');
    if(/mpv|muv/.test(b))c.push('mpv');
    if(/shooting brake|roadster|\bgt\b/.test(b))c.push('sport');
    return c.length?c:['other'];
  }
  function rank(card,q){
    if(!q.length)return {score:0,strong:true};
    const v=models.get(card.dataset.slug), name=words(v.brand+' '+v.name), whole=name.join(' ');
    const significant=q.filter(w=>w!=='electric');
    const pool=[...name,...words(v.body),...words(v.slug)];
    const matched=significant.filter(w=>pool.includes(w)||w.length>=3&&pool.some(x=>x.startsWith(w)));
    const generic=q.includes('electric');
    if(!significant.length)return {score:name.includes('electric')?10:1,strong:true};
    if(!matched.length)return {score:generic&&name.includes('electric')?1:-1,strong:false};
    const full=significant.length===matched.length;
    const phrase=whole.includes(q.join(' '));
    return {score:(full?1000:0)+(phrase?2000:0)+matched.length*100+matched.filter(w=>name.includes(w)).length*20+(generic&&name.includes('electric')?5:0),strong:full};
  }
  let order=cards;
  function filter(){
    const q=words(search.value), eligible=[];
    cards.forEach((card,index)=>{
      const d=card.dataset,v=models.get(d.slug), r=rank(card,q);
      const match=(type==='all'||(type==='two-wheeler'?['scooter','motorcycle'].includes(d.type):d.type===type))&&(brand.value==='all'||d.brand===brand.value)&&(budget.value==='all'||(Number(d.price)>0&&Number(d.price)<=Number(budget.value)))&&(body.value==='all'||category(v).includes(body.value));
      if(match&&r.score>=0)eligible.push({card,index,...r});
      card.hidden=true;
    });
    const hasModel=eligible.some(x=>x.score>1);
    const visible=eligible.filter(x=>!hasModel||x.score>1).sort((a,b)=>b.score-a.score||a.index-b.index);
    const shown=new Set(visible.map(x=>x.card));
    const next=[...visible.map(x=>x.card),...cards.filter(c=>!shown.has(c))];
    if(next.some((c,i)=>c!==order[i]))next.forEach(c=>grid.append(c));
    order=next;
    visible.forEach(x=>x.card.hidden=false);
    const count=visible.length;
    const partial=q.length&&count&&!visible.some(x=>x.strong);
    document.querySelector('#ev-count').textContent=`${count} of ${cards.length} models${partial?' · Related matches':''}`;
    document.querySelector('#ev-empty').hidden=count!==0;
    tabs.forEach(tab=>{const active=tab.dataset.evType===type;tab.classList.toggle('active',active);tab.setAttribute('aria-pressed',String(active));});
    body.disabled=['two-wheeler','three-wheeler'].includes(type);
    const url=new URL(location.href);['type','brand','q','budget','body'].forEach(k=>url.searchParams.delete(k));
    if(type!=='all')url.searchParams.set('type',type);if(brand.value!=='all')url.searchParams.set('brand',brand.value);if(q.length)url.searchParams.set('q',search.value.trim());
    if(budget.value!=='all')url.searchParams.set('budget',budget.value);if(body.value!=='all')url.searchParams.set('body',body.value);
    history.replaceState(null,'',url);
  }
  tabs.forEach(t=>t.addEventListener('click',()=>{type=t.dataset.evType;if(type!=='car'&&type!=='all')body.value='all';filter();}));search.addEventListener('input',filter);brand.addEventListener('change',filter);budget.addEventListener('change',filter);
  body.addEventListener('change',()=>{if(body.value!=='all')type='car';filter();});
  document.querySelector('#ev-reset').addEventListener('click',()=>{type='all';brand.value='all';budget.value='all';body.value='all';search.value='';filter();});
  function cell(tag,text){const el=document.createElement(tag);el.textContent=text;return el;}
  function compare(){
    const panel=document.querySelector('#ev-comparison'), target=document.querySelector('#ev-compare-table');panel.hidden=selected.size===0;target.replaceChildren();
    if(!selected.size)return;
    const rows=[...selected].map(s=>models.get(s)),table=document.createElement('table'),thead=document.createElement('thead'),head=document.createElement('tr');head.append(cell('th','Model'));
    rows.forEach(v=>{const th=cell('th',''),a=document.createElement('a');a.href='/explore-evs/'+v.slug+'/';a.target='_self';a.textContent=v.brand+' '+v.name;th.append(a);head.append(th);});thead.append(head);table.append(thead);
    const body=document.createElement('tbody');[['Claimed range','range'],['Battery capacity','battery'],['Listed ex-showroom price','price']].forEach(([label,key])=>{const tr=document.createElement('tr');tr.append(cell('th',label));rows.forEach(v=>tr.append(cell('td',v[key])));body.append(tr);});table.append(body);target.append(table);
  }
  document.querySelectorAll('[data-compare]').forEach(input=>input.addEventListener('change',()=>{const message=document.querySelector('#ev-compare-message');if(input.checked&&selected.size===3){input.checked=false;message.textContent='Choose up to three models. Remove one to add another.';return;}message.textContent='';if(input.checked)selected.add(input.dataset.compare);else selected.delete(input.dataset.compare);compare();}));
  document.querySelector('#ev-clear-compare').addEventListener('click',()=>{selected.clear();document.querySelectorAll('[data-compare]').forEach(x=>x.checked=false);document.querySelector('#ev-compare-message').textContent='';compare();});
  filter();
})();
