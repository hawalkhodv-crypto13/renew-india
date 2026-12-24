"""Refresh the home statistics based on the actual published catalogue and news data."""
from pathlib import Path
import json,re
root=Path(__file__).resolve().parents[1]
p=root/'dist/index.html';s=p.read_text()
values={'catalogue-count':len(json.loads((root/'vehicle-catalogue.json').read_text())),'news-article-count':len(json.loads((root/'news-content.json').read_text())['stories'])}
for name,value in values.items():
 s,n=re.subn(r'(<strong id="'+name+r'">)\d+(</strong>)',lambda m:m[1]+str(value)+m[2],s)
 if n!=1:raise ValueError('Missing home stat '+name)
p.write_text(s)
print('Refreshed home catalogue/news counts.')

# Revalidate stylesheet URLs after generating pages.
from version_styles import version_styles
version_styles()
