// Preview only: compare colours on the home page. ?colours=green, marigold or blue links to one directly.
(() => {
  const options = [['green', 'Current green', '#0b7341'], ['marigold', 'Marigold', '#ffc748'], ['blue', 'Solar blue', '#14507f']];
  const bar = document.createElement('div');
  bar.className = 'colour-switch';
  bar.setAttribute('role', 'group');
  bar.setAttribute('aria-label', 'Try home page colours');
  function show(key, save) {
    document.documentElement.dataset.colours = key;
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
  show(options.some(o => o[0] === asked) ? asked : 'green');
})();
