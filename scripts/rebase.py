"""Rewrite root-absolute links in a built copy of the site so it works under
a sub-path, e.g. a GitHub Pages project preview at /transcontinental-int.com/.
The production build keeps root paths. Usage: python3 -I rebase.py <site_dir> </prefix>"""
import re, sys
from pathlib import Path
site, prefix = Path(sys.argv[1]), sys.argv[2].rstrip("/")
if not prefix:
    sys.exit(0)
attr = re.compile(r'((?:href|src|action)=")/(?!/)')
for p in site.rglob("*.html"):
    s = p.read_text(encoding="utf-8")
    s = attr.sub(lambda m: m.group(1) + prefix + "/", s)
    s = s.replace('<html lang="en">', f'<html lang="en" data-base="{prefix}">', 1)
    if p.name == "404.html":
        s = s.replace('var B="";', f'var B="{prefix}";').replace("var p=location.pathname;", f'var p=location.pathname.replace("{prefix}","");')
    p.write_text(s, encoding="utf-8")
