"""Download every image and document listed in site/assets-manifest.json into
site/. Only fetches from the hosts the original site used. Skips files that
already exist. Usage: python3 -I fetch_assets.py <site_dir>"""
import json, sys, urllib.error, urllib.request
from pathlib import Path
from urllib.parse import urlparse
ALLOWED = {"media.base44.com", "images.unsplash.com", "qtrypzzcjebvfcihiynt.supabase.co"}
site = Path(sys.argv[1])
manifest = json.loads((site / "assets-manifest.json").read_text())
failed, gone = [], []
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
    except urllib.error.HTTPError as e:
        if e.code == 404:
            # The host no longer has this picture, so the live site shows it as
            # missing too (its pages hide broken pictures). Nothing to copy.
            gone.append(local); print("GONE at source", local)
        else:
            failed.append(local); print("FAIL", local, e)
    except Exception as e:  # noqa: BLE001
        failed.append(local); print("FAIL", local, e)
print(f"{len(manifest) - len(failed) - len(gone)} copied or already here, {len(gone)} gone at source, {len(failed)} failed")
sys.exit(1 if failed else 0)
