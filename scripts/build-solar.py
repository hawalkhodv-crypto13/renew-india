from pathlib import Path
import re
from components import solar_widget
r=Path(__file__).resolve().parents[1];p=r/'dist/solar/index.html';s=p.read_text();content=(r/'scripts/solar-content.html').read_text().replace('<!-- SOLAR_CALCULATOR -->',solar_widget())
s=re.sub(r'<main[^>]*>.*?</main>','<main id="main">'+content+'</main>',s,flags=re.S)
s=re.sub(r'<script src="/(?:app|calculators|calculations|road-rules)\.js[^\"]*"></script>','',s)
s=s.replace('</body>','<script src="/calculations.js?v=6"></script><script src="/calculators.js?v=7"></script></body>');p.write_text(s)

# Revalidate stylesheet URLs after generating pages.
from version_styles import version_styles
version_styles()

# Keep the public origin and sitemap synchronized with generated pages.
from site_seo import sync_seo
sync_seo()
