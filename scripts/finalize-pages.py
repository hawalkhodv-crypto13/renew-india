from pathlib import Path
import re
r=Path(__file__).resolve().parents[1];dist=r/'dist'
# Existing saved/bookmarked calculator URLs stay useful, without duplicate calculators.
p=dist/'savings/index.html';s=p.read_text();s=re.sub(r'<main[^>]*>.*?</main>','<main id="main"><section class="section"><h1 class="section-title">Calculators</h1><p>The rooftop calculator now lives on Solar. EV running costs live on Explore EVs.</p><nav class="section-links"><a href="/explore-evs/#running-cost">EV running costs</a><a href="/solar/#solar-calculator">Rooftop solar savings</a></nav></section></main>',s,flags=re.S)
s=re.sub(r'<script src="/calculator-redirect.js[^\"]*"></script>','',s);s=s.replace('</body>','<script src="/calculator-redirect.js?v=6"></script></body>');p.write_text(s)
for p in dist.rglob('*.html'):
 s=p.read_text();s=re.sub(r'<script src="/navigation.js[^\"]*"></script>','',s);s=s.replace('<head>','<head><script src="/navigation.js?v=6"></script>',1)
 s=re.sub(r'<script src="/app.js[^\"]*"></script>','',s)
 s=s.replace('href="/solar/#solar"','href="/solar/#rooftop"')
 s=s.replace('/savings/?mode=solar#calculator','/solar/#solar-calculator').replace('/savings/?mode=ev#calculator','/explore-evs/#running-cost').replace('/savings/#calculator','/explore-evs/#running-cost')
 s=s.replace('href="/savings/"','href="/explore-evs/#running-cost"')
 # An explicit target protects the no-JavaScript fallback too.
 s=re.sub(r'<a\b([^>]*\bhref="(?:/|#)[^"]*"[^>]*)>',lambda m:'<a'+re.sub(r'\s+target="[^"]*"','',m[1])+' target="_self">',s)
 p.write_text(s)
# The header, footer and shared font hints come from one place.
from site_chrome import apply_chrome
apply_chrome()
print('Finalized navigation and legacy calculator links.')

# Revalidate stylesheet URLs after generating pages.
from version_styles import version_styles
version_styles()

# Keep the public origin and sitemap synchronized with generated pages.
from site_seo import sync_seo
sync_seo()
