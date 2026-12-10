"""Download every image and document listed in site/assets-manifest.json into
site/. Only fetches from the hosts the original site used. Skips files that
already exist. Usage: python3 -I fetch_assets.py <site_dir>"""
import json, sys, urllib.request
from pathlib import Path
from urllib.parse import urlparse
ALLOWED = {"media.base44.com", "images.unsplash.com", "qtrypzzcjebvfcihiynt.supabase.co"}
site = Path(sys.argv[1])
manifest = json.loads((site / "assets-manifest.json").read_text())
failed = []
for local, url in manifest.items():
    dest = site / local.lstrip("/")
    if dest.exists() and dest.stat().st_size > 0:
        print("have", local); continue
    if urlparse(url).hostname not in ALLOWED:
        failed.append(local); print("skip (host)", url); continue
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "transcontinental-site-migration"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
        dest.write_bytes(data)
        print("got", local, len(data), "bytes")
    except Exception as e:  # noqa: BLE001
        failed.append(local); print("FAIL", local, e)
sys.exit(1 if failed else 0)
