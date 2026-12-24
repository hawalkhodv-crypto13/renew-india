"""Version local CSS and JavaScript URLs by file content, avoiding stale custom-domain cache entries."""
from hashlib import sha256
from pathlib import Path
import re

DIST = Path(__file__).resolve().parents[1] / 'dist'
CSS_HREF = re.compile(r'(<link\b[^>]*\bhref=")(/[^"?#]+\.css)(?:\?[^"#]*)?(")')
JS_SRC = re.compile(r'(<script\b[^>]*\bsrc=")(/[^"?#]+\.js)(?:\?[^"#]*)?(")')


def version_styles(dist=DIST):
    versions = {}

    def replace(match):
        url = match[2]
        if url not in versions:
            versions[url] = sha256((dist / url.lstrip('/')).read_bytes()).hexdigest()[:12]
        return match[1] + url + '?v=' + versions[url] + match[3]

    changed = 0
    for page in dist.rglob('*.html'):
        old = page.read_text()
        new = JS_SRC.sub(replace, CSS_HREF.sub(replace, old))
        if new != old:
            page.write_text(new)
            changed += 1
    return changed


if __name__ == '__main__':
    print('Versioned stylesheets and scripts in', version_styles(), 'pages.')
