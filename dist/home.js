// Home page: the rooftop estimate.
(() => {
  const $ = s => document.querySelector(s);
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
