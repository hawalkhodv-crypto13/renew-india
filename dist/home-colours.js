// Preview only: compare colours on the home page. ?colours=evergreen or navy links to one directly.
(() => {
  const options = [['evergreen', 'Evergreen', '#174536'], ['navy', 'Navy', '#143352']];
  const bar = document.createElement('div');
  bar.className = 'colour-switch';
  bar.setAttribute('role', 'group');
  bar.setAttribute('aria-label', 'Try home page colours');
  function show(key, save) {
    document.documentElement.dataset.colours = key;
    document.querySelector('.skyline img').src = '/assets/illustrations/street-' + key + '.svg';
    bar.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.value === key));
    if (save) { const url = new URL(location); url.searchParams.set('colours', key); history.replaceState(null, '', url); }
  }
  for (const [key, label, colour] of options) {
    const button = document.createElement('button'), dot = document.createElement('i');
    button.type = 'button'; button.value = key; dot.style.background = colour;
    button.append(dot, label);
    button.addEventListener('click', () => show(key, true));
    bar.append(button);
  }
  document.body.append(bar);
  const asked = new URLSearchParams(location.search).get('colours');
  show(options.some(o => o[0] === asked) ? asked : 'evergreen');
})();
