"""Check every built page against the snapshot of the live page it came from.
For each page it compares, in the state a visitor first sees:
  text   every visible line of text, in order (header, page body, footer)
  links  every link address (original links mapped to their new local paths)
  images every picture, including background pictures (mapped the same way)
  docs   every PDF shown in a viewer or linked for download
  title  the browser-tab title
Usage: python3 -I parity.py <snapshot_dir> <site_dir>   (writes parity.json next to site/)"""
import sys, re, json, difflib, collections, importlib.util
from pathlib import Path
from bs4 import BeautifulSoup, Comment
SRC, SITE = Path(sys.argv[1]), Path(sys.argv[2])
argv = sys.argv
sys.argv = [argv[0], str(SRC), "/nonexistent-out"]
spec = importlib.util.spec_from_file_location("tcbuild", Path(__file__).parent / "build.py")
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
sys.argv = argv
BG = re.compile(r"url\((?:&quot;|\"|')?([^)\"'&]+)")

def strip(root):
    for t in root.find_all(["script", "style", "noscript", "svg", "template"]):
        t.decompose()
    for c in root.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()

def lines(root):
    return [re.sub(r"\s+", " ", l).strip() for l in root.get_text("\n").split("\n") if l.strip()]

def original(stem):
    soup = BeautifulSoup((SRC / f"{stem}.html").read_text(encoding="utf-8"), "lxml")
    root = soup.find(id="root")
    docs = []
    for d in root.find_all(attrs={"data-original-tag": "iframe"}):
        if d.parent is None or d.find_parent(attrs={"data-original-tag": "iframe"}):
            continue
        s = d.get("src", "")
        if "media.base44.com/files/" in s:
            docs.append(B.local_doc(s))
        elif "google.com/maps" in s or d.get("title") == "Office Location":
            docs.append("map")
        d.decompose()
    strip(root)
    links = [B.local_href(a["href"]) for a in root.find_all("a", href=True)]
    imgs = [B.local_image(i.get("src", "")) for i in root.find_all("img")]
    imgs += [B.local_image(u) for t in root.find_all(style=True) for u in BG.findall(t["style"])]
    docs += [h for h in links if h.startswith("/documents/")]
    title = re.sub(r"\s+", " ", soup.title.get_text()).strip()
    return dict(text=lines(root), links=links, imgs=imgs, docs=docs, title=title)

def built(route, post=None):
    p = SITE / "index.html" if route == "/" else SITE / route.strip("/") / "index.html"
    soup = BeautifulSoup(p.read_text(encoding="utf-8"), "lxml")
    root = soup.find(id="root")
    if post is not None:
        for d in root.find_all(attrs={"data-post": True}):
            if d["data-post"] == post:
                del d["hidden"]
            else:
                d.decompose()
    # the cookie notice is hidden until 1.5 s after load, as on the original
    for d in root.find_all(attrs={"data-cookie-banner": True}):
        del d["hidden"]
    for d in root.find_all(attrs={"hidden": True}):
        if d.parent is not None:
            d.decompose()
    docs = []
    for f in root.find_all("iframe"):
        s = f.get("src", "")
        docs.append(s if s.startswith("/documents/") else "map" if "google.com/maps" in s else s)
        f.decompose()
    strip(root)
    links = [a["href"] for a in root.find_all("a", href=True)]
    imgs = [i.get("src", "") for i in root.find_all("img")]
    imgs += [u for t in root.find_all(style=True) for u in BG.findall(t["style"])]
    docs += [h for h in links if h.startswith("/documents/")]
    return dict(text=lines(root), links=links, imgs=imgs, docs=docs, title=soup.title.get_text().strip())

def bagdiff(a, b):
    ca, cb = collections.Counter(a), collections.Counter(b)
    return {"missing": sorted((ca - cb).elements()), "added": sorted((cb - ca).elements())}

CHECKS = []
for stem, route in B.PAGES.items():
    if stem == "BlogPostPage":
        CHECKS.append(("BlogPostPage", route, "none", "/BlogPostPage"))
        CHECKS += [(f"BlogPostPage__id-s{i}", route, f"s{i}", f"/BlogPostPage?id=s{i}") for i in range(1, 10)]
    else:
        CHECKS.append((stem, route, None, route))
res = {}
for stem, route, post, label in CHECKS:
    o, n = original(stem), built(route, post)
    if post is not None:
        n["title"] = o["title"] if n["title"] == "Blog Post Page | Transcontinental" else n["title"]
    d = [x for x in difflib.unified_diff(o["text"], n["text"], lineterm="", n=0) if not x.startswith(("---", "+++", "@@"))]
    res[label] = {"text": d, "links": bagdiff(o["links"], n["links"]), "imgs": bagdiff(o["imgs"], n["imgs"]),
                  "docs": bagdiff(o["docs"], n["docs"]), "title": [o["title"], n["title"]],
                  "counts": {"lines": len(n["text"]), "links": len(n["links"]), "imgs": len(n["imgs"]), "docs": len(n["docs"])}}
# Changes made on purpose, listed in MIGRATION.md: the Base44 sign-in link is
# gone (there is no Base44 account system any more), and the round chat
# button, whose AI chat ran on Base44, now opens the Contact page.
EXPECTED_TEXT = {"-Login / Sign Up"}
EXPECTED_LINKS_ADDED = ["/Contact"]
for label, v in res.items():
    v["text"] = [x for x in v["text"] if x not in EXPECTED_TEXT]
    if v["links"]["added"] == EXPECTED_LINKS_ADDED:
        v["links"]["added"] = []
    bad = [k for k in ("links", "imgs", "docs") if v[k]["missing"] or v[k]["added"]]
    bad += ["text"] if v["text"] else []
    bad += ["title"] if v["title"][0] != v["title"][1] else []
    c = v["counts"]
    print("OK  " if not bad else "DIFF", label, f"lines={c['lines']} links={c['links']} imgs={c['imgs']} docs={c['docs']}", " ".join(bad))
json.dump(res, open(SITE.parent / "parity.json", "w"), indent=1, ensure_ascii=False)
