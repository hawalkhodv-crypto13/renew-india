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
  const panel=document.querySelector('#ev-comparison'), tray=document.querySelector('#ev-compare-tray'), target=document.querySelector('#ev-compare-table');
  const openButton=document.querySelector('#ev-open-compare'), closeButton=document.querySelector('#ev-close-compare'), message=document.querySelector('#ev-compare-message');
  const checks=[...document.querySelectorAll('[data-compare]')];
  (params.get('compare')||'').split(',').filter(s=>models.has(s)).slice(0,3).forEach(s=>selected.add(s));
  const label=v=>[v.brand,v.name].join(' ');
  function cell(tag,text,cls){const el=document.createElement(tag);el.textContent=text||'';if(cls)el.className=cls;return el;}
  function btn(text,cls,action,ariaLabel){const el=cell('button',text,cls);el.type='button';if(ariaLabel)el.setAttribute('aria-label',ariaLabel);el.addEventListener('click',action);return el;}
  function modelLink(v,text){const a=cell('a',text);a.href='/explore-evs/'+v.slug+'/';a.target='_self';return a;}
  function syncSelectionUrl(){const url=new URL(location.href);if(selected.size)url.searchParams.set('compare',[...selected].join(','));else url.searchParams.delete('compare');history.replaceState(null,'',url);}
  function remove(slug){selected.delete(slug);message.textContent='';syncSelectionUrl();compare();if(panel.open)closeButton.focus();else if(selected.size)openButton.focus();else checks.find(x=>x.dataset.compare===slug)?.focus();}
  function close(){if(panel.open)panel.close();}
  function clear(){selected.clear();message.textContent='';syncSelectionUrl();compare();}
  function compare(){
    const rows=[...selected].map(s=>models.get(s));
    checks.forEach(x=>{x.checked=selected.has(x.dataset.compare);});
    tray.hidden=!rows.length;panel.hidden=!rows.length;
    const count=document.querySelector('#ev-compare-count');
    count.textContent=rows.length+' of 3 selected';
    openButton.disabled=rows.length<2;
    openButton.textContent=rows.length===1?'Select one more':'Compare '+rows.length+' vehicles →';
    const chips=document.querySelector('#ev-compare-chips');chips.replaceChildren();
    rows.forEach(v=>chips.append(btn(v.name+' ×','compare-chip',()=>remove(v.slug),'Remove '+label(v)+' from comparison')));
    if(rows.length<2){close();target.replaceChildren();return;}
    const table=document.createElement('table');table.className='compare-spec-table';
    table.setAttribute('aria-label','Specifications for '+rows.map(label).join(', '));
    const cols=document.createElement('colgroup');const first=document.createElement('col');first.className='compare-label-col';cols.append(first);rows.forEach(()=>cols.append(document.createElement('col')));table.append(cols);
    const thead=document.createElement('thead'),head=document.createElement('tr'),corner=cell('th','MODELS','compare-corner');corner.scope='col';head.append(corner);
    rows.forEach(v=>{
      const th=cell('th','','compare-model');th.scope='col';
      const removeButton=btn('×','compare-remove',()=>remove(v.slug),'Remove '+label(v));th.append(removeButton);
      if(v.image){const img=document.createElement('img');img.src=v.image.path;img.alt=v.image.alt;img.width=320;img.height=200;th.append(img);}
      th.append(cell('span',v.brand,'compare-brand'),cell('strong',v.name,'compare-name'),modelLink(v,'Model guide ↗'));head.append(th);
    });thead.append(head);table.append(thead);
    const tbody=document.createElement('tbody');
    const addRow=(label,key,cls='')=>{
      const tr=document.createElement('tr');const th=cell('th',label);th.scope='row';tr.append(th);
      rows.forEach(v=>tr.append(cell('td',v[key]||'Not listed',cls)));tbody.append(tr);
    };
    addRow('Ex-showroom price','price','compare-key');
    addRow('Claimed range','range','compare-key');
    addRow('Battery capacity','battery','compare-key');
    addRow('Body style','body');
    addRow('Charging','charging');
    addRow('Price conditions','priceNote','compare-note');
    const variants=document.createElement('tr'),vth=cell('th','Model variants');vth.scope='row';variants.append(vth);
    rows.forEach(v=>{
      const td=cell('td','');if(!v.variants?.length)td.textContent='Not listed';
      else{
        const details=document.createElement('details');details.append(cell('summary','View '+v.variants.length+' variant'+(v.variants.length===1?'':'s')));
        const list=document.createElement('ul');list.className='compare-variants';v.variants.forEach(item=>{
          const li=document.createElement('li');li.append(cell('strong',item.name),cell('span',[item.battery,item.range].filter(Boolean).join(' · ')));
          list.append(li);
        });details.append(list,modelLink(v,'See full model details ↗'));td.append(details);
      }variants.append(td);
    });tbody.append(variants);
    addRow('Availability','availabilityNote','compare-note');table.append(tbody);target.replaceChildren();target.append(table);
    document.querySelector('#ev-compare-subtitle').textContent=rows.length+' vehicles selected · Compare key specifications and variants';
  }
  checks.forEach(input=>input.addEventListener('change',()=>{
    if(input.checked&&selected.size===3&&!selected.has(input.dataset.compare)){input.checked=false;message.textContent='Maximum 3 vehicles. Remove one to add another.';return;}
    message.textContent='';if(input.checked)selected.add(input.dataset.compare);else selected.delete(input.dataset.compare);syncSelectionUrl();compare();
  }));
  openButton.addEventListener('click',()=>{if(selected.size>=2&&!panel.open){panel.showModal();panel.scrollTop=0;closeButton.focus({preventScroll:true});}});
  closeButton.addEventListener('click',close);
  document.querySelector('#ev-back-compare').addEventListener('click',close);
  panel.addEventListener('close',()=>{if(!openButton.disabled)openButton.focus();});
  document.querySelector('#ev-clear-compare').addEventListener('click',clear);
  filter();compare();
})();
