// Home page: the vehicle finder and the rooftop estimate.
(() => {
  const $ = s => document.querySelector(s);
  const form = $('#finder');
  if (form && window.finderModels) {
    const type = form.elements.type, budget = form.elements.budget, shelf = $('#finder-shelf'), go = $('#finder-go');
    // Values match the "Maximum budget" filter on Explore EVs.
    const budgets = {
      'car': [1000000, 1500000, 2000000, 3000000, 5000000],
      'two-wheeler': [100000, 200000, 500000],
      'three-wheeler': [500000]
    };
    const nouns = {'car': ['car', 'cars'], 'two-wheeler': ['two-wheeler', 'two-wheelers'], 'three-wheeler': ['auto', 'autos']};
    const matches = () => window.finderModels.filter(v => v.type === type.value && (budget.value === 'all' || (v.min > 0 && v.min <= +budget.value)));
    // One per brand first, clean studio photos first, so the shelf shows variety.
    function pick(list) {
      const seen = {};
      return list.map(v => ({v, turn: seen[v.brand] = (seen[v.brand] ?? -1) + 1}))
        .sort((a, b) => a.turn - b.turn || (a.v.backdrop === 'photo') - (b.v.backdrop === 'photo')).slice(0, 10).map(x => x.v);
    }
    function setBudgets(preferred) {
      const list = budgets[type.value];
      budget.replaceChildren(...list.map(n => new Option('under ₹' + n / 100000 + ' lakh', n)), new Option('at any price', 'all'));
      budget.value = list.includes(+preferred) ? preferred : type.value === 'three-wheeler' ? 'all' : list[1];
    }
    // Selects are as wide as their longest option unless the browser supports field-sizing.
    const ruler = document.createElement('span');
    ruler.style.cssText = 'position:absolute;visibility:hidden;white-space:nowrap;font:inherit;letter-spacing:inherit';
    function fit() {
      if (CSS.supports('field-sizing', 'content')) return;
      for (const select of [type, budget]) {
        ruler.textContent = select.selectedOptions[0].text;
        select.parentNode.append(ruler);
        select.style.width = 'calc(' + Math.ceil(ruler.getBoundingClientRect().width) + 'px + .66em)';
      }
      ruler.remove();
    }
    function render() {
      const found = matches(), [one, many] = nouns[type.value];
      go.textContent = found.length === 1 ? 'See 1 ' + one : 'See all ' + found.length + ' ' + many;
      shelf.replaceChildren(...pick(found).map(v => {
        const li = document.createElement('li'), a = document.createElement('a'), img = document.createElement('img'),
          name = document.createElement('h2'), plate = document.createElement('span');
        a.href = '/explore-evs/' + v.slug + '/'; a.target = '_self';
        img.src = v.image; img.alt = ''; img.width = 664; img.height = 415; img.dataset.backdrop = v.backdrop;
        name.textContent = v.brand + ' ' + v.name;
        plate.className = 'plate' + (v.type === 'three-wheeler' ? ' commercial' : '');
        plate.textContent = v.price;
        a.append(img, name, plate);
        if (v.note) {
          const note = document.createElement('span');
          note.className = 'plate-note'; note.textContent = v.note;
          a.append(note);
        }
        li.append(a);
        return li;
      }));
      shelf.scrollLeft = 0;
      fit();
    }
    type.addEventListener('change', () => { setBudgets(); render(); });
    budget.addEventListener('change', render);
    // The browser may restore earlier choices when someone comes back to the page.
    if (type.value !== 'car' || budget.value !== '1500000') { setBudgets(budget.value); render(); }
    fit();
    document.fonts?.ready.then(fit);
    addEventListener('resize', fit);
  }

  const units = $('#home-units');
  if (units && window.RenewCalc) {
    const lakh = n => n >= 100000 ? '₹' + (n / 100000).toFixed(2) + ' lakh' : '₹' + Math.round(n).toLocaleString('en-IN');
    function estimate() {
      // Same planning defaults as the full calculator on the Solar page.
      const kw = +units.value / 120;
      const r = window.RenewCalc.solar({roof: kw * 100, kw, units: +units.value, tariff: 8, cost: kw * 65000, sun: 5, performance: 80, self: 50, exportRate: 0, maintenance: kw * 650});
      $('#home-units-value').textContent = units.value;
      $('#home-kw').textContent = kw + ' kW';
      $('#home-cost').textContent = lakh(kw * 65000);
      $('#home-saving').textContent = '₹' + Math.round(r.netSaving).toLocaleString('en-IN');
    }
    units.addEventListener('input', estimate);
    estimate();
  }
})();
