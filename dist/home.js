// Home page: the vehicle finder and the rooftop estimate.
(() => {
  const $ = s => document.querySelector(s);
  const form = $('#finder');
  if (form && window.finderModels) {
    const type = form.elements.type, budget = form.elements.budget, shelf = $('#finder-shelf'), go = $('#finder-go'), title = $('#shelf-title');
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
        .sort((a, b) => a.turn - b.turn || (a.v.backdrop === 'photo') - (b.v.backdrop === 'photo')).slice(0, 8).map(x => x.v);
    }
    function setBudgets(preferred) {
      const list = budgets[type.value];
      budget.replaceChildren(...list.map(n => new Option('Under ₹' + n / 100000 + ' lakh', n)), new Option('Any price', 'all'));
      budget.value = list.includes(+preferred) ? preferred : type.value === 'three-wheeler' ? 'all' : list[1];
    }
    function render() {
      const found = matches(), [one, many] = nouns[type.value];
      go.textContent = found.length === 1 ? 'See 1 ' + one : 'See all ' + found.length + ' ' + many;
      title.textContent = 'Electric ' + many + (budget.value === 'all' ? '' : ' under ₹' + budget.value / 100000 + ' lakh');
      shelf.replaceChildren(...pick(found).map(v => {
        const li = document.createElement('li'), a = document.createElement('a'), img = document.createElement('img'),
          name = document.createElement('h3'), plate = document.createElement('span');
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
    }
    form.addEventListener('change', e => { if (e.target.name === 'type') setBudgets(); render(); });
    // The browser may restore earlier choices when someone comes back to the page.
    if (type.value !== 'car' || budget.value !== '1500000') { setBudgets(budget.value); render(); }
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
