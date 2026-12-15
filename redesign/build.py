#!/usr/bin/env python3
"""Build the redesigned TransContinental site.

Content comes from redesign/content/pages/*.md (the text of every page of the
original site, word for word); layout, photos and styling are new.

    python3 -I redesign/build.py            # writes redesign/dist/
    python3 -I redesign/build.py --base /transcontinental-int.com   # for a sub-path preview
"""
import html, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(HERE, "content", "pages")
OUT = os.path.join(HERE, "dist")
BASE = ""
if "--base" in sys.argv:
    BASE = sys.argv[sys.argv.index("--base") + 1].rstrip("/")
if "--out" in sys.argv:
    OUT = os.path.abspath(sys.argv[sys.argv.index("--out") + 1])

SITE = "TransContinental"
TITLE_NAME = "Transcontinental"  # the original sites' browser-tab name
LEGAL = "TransContinental Group International Limited"
EMAIL = "tcl@transcontinental-int.com"
PHONES = [("+85251401536", "+852 5140 1536", "Hong Kong"), ("+19179305172", "+1 917-930-5172", "USA")]
ADDRESS = "Room 1006, 10/F, Po Yip Building 23 Hing Yip Street, Kwun Tong Kowloon, Hong Kong"
MAP_Q = "23 Hing Yip St Kwun Tong Kowloon Hong Kong"
DOMAIN = "https://transcontinental-int.com"

e = lambda s: html.escape(s or "", quote=True)


def u(path):
    return BASE + path


def read(name):
    with open(os.path.join(PAGES, name + ".md"), encoding="utf-8") as f:
        return [l.rstrip() for l in f.read().split("\n")]


def inline(text):
    """Escape text and turn '[mailto:..] label' / '[tel:..] label' into links."""
    out, pos = [], 0
    for m in re.finditer(r"\[((?:mailto|tel):[^\]]+)\]\s*([^\[]+?)(?=\s*\[|$)", text):
        out.append(e(text[pos:m.start()]))
        out.append(f'<a href="{e(m.group(1))}">{e(m.group(2).strip())}</a>')
        pos = m.end()
    out.append(e(text[pos:]))
    s = "".join(out)
    s = re.sub(r"^([A-Z][A-Za-z ()/&\-]{1,40}):\s", r"<strong>\1:</strong> ", s)
    return s


def is_link(l):
    return l.startswith("[https://transcontinental-int.com")


def link_of(l):
    m = re.match(r"\[https://transcontinental-int\.com(/[^\]]*)\]\s*(.*)", l)
    return (m.group(1) or "/", m.group(2).strip()) if m else (None, None)


def clean(lines):
    return [l for l in lines if l and not l.startswith("[img:") and l != "-"]


# ------------------------------------------------------------------ icons
ICONS = {
    "arrow": '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
    "chev": '<path d="m6 9 6 6 6-6"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "x": '<path d="M18 6 6 18M6 6l12 12"/>',
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>',
    "pin": '<path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "check": '<circle cx="12" cy="12" r="10"/><path d="m8 12 3 3 5-6"/>',
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/>',
    "ext": '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
    "down": '<path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 21h14"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15 15 0 0 1 0 20 15 15 0 0 1 0-20z"/>',
    "tag": '<path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z"/><circle cx="7.5" cy="7.5" r="1.5"/>',
    "badge": '<circle cx="12" cy="8" r="6"/><path d="M15.5 13 17 22l-5-3-5 3 1.5-9"/>',
    "a11y": '<circle cx="12" cy="4.5" r="2"/><path d="M4 8.5 12 10l8-1.5"/><path d="M12 10v5l-3.5 6.5M12 15l3.5 6.5"/>',
    "package": '<path d="M21 8 12 3 3 8v8l9 5 9-5z"/><path d="m3 8 9 5 9-5"/><path d="M12 13v8"/>',
}


def icon(name, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


# The company's own logo, unchanged (white T, sky-blue C), on a dark tile so it reads on light backgrounds.
LOGO = ('<svg viewBox="-6 -6 60 60" aria-hidden="true"><rect x="-6" y="-6" width="60" height="60" rx="13" fill="#111827"/>'
        '<rect fill="white" height="6" rx="1" width="22" x="2" y="4"/><rect fill="white" height="26" rx="1" width="6" x="9" y="4"/>'
        '<path d="M34 8 C28 8 23 13 23 20 C23 27 28 32 34 32 C38 32 41 30 43 27 L43 33 C40.5 36 37 38 34 38 C24 38 16 30 16 20 C16 10 24 2 34 2 C37 2 40.5 4 43 7 L43 13 C41 10 38 8 34 8 Z" fill="#38bdf8"/></svg>')

# ------------------------------------------------------------------ site map
FREIGHT = [
    ("SeaFreight", "Sea Freight", "sea", "FCL, LCL and project cargo"),
    ("AirFreight", "Air Freight", "air-b", "Time-critical cargo"),
    ("RoadFreight", "Road Freight", "trucks2", "FTL and LTL"),
    ("RailFreight", "Rail Freight", "rail-b", "Europe–Asia corridor"),
    ("Warehousing", "Warehousing", "warehouse", "Storage and distribution"),
    ("FourPL", "4PL Logistics", "fourpl", "Supply chain management"),
    ("ProjectLogistics", "Project Logistics", "project", "Heavy lift and OOG"),
    ("DomesticShipping", "Domestic & Coastal", "coastal", "Coastal and inland"),
    ("CustomsClearance", "Customs Clearance", "customs", "Border compliance"),
    ("CarbonNeutral", "Carbon Neutral", "carbon", "Certified offsets"),
]
TRADING = [
    ("WoodTrading", "Wood Trading", "wood", "Timber and wood products"),
    ("MetalsTrading", "Metals Trading", "metals", "Ferrous and non-ferrous"),
]
COMPANY = [("Company", "About Us"), ("GlobalNetwork", "Global Network"), ("CEOMessage", "Message from COO"),
           ("Blog", "Blog"), ("Testimonials", "Testimonials")]
DOCS = [
    # route, title, short, group, pdf file, pages
    ("DocumentAudit2023", "2022-2023 Audit", "2022-2023 year audit report", "Audits", "HK_Audit_2023.pdf"),
    ("DocumentAudit2024", "2024 Audit", "2024-2025 year audit report", "Audits", "HK_Audit_2024.pdf"),
    ("DocumentAudit2025", "2025 Audit", "2025-2026 year audit report", "Audits", "HK_Audit_2025.pdf"),
    ("DocumentCompliance", "Compliance Policy", "International trade laws, regulations, and ethical business standards", "Compliance", None),
    ("DocumentAML", "AML Policy", "Anti-money laundering policy", "Compliance", "AMLPolicy.pdf"),
    ("DocumentProhibited", "Prohibited Cargo Policy", "List of restricted and prohibited materials", "Risk & Safety", "ProhibitedCargoPolicy.pdf"),
    ("DocumentRisk", "Risk Assessment Policy", "Comprehensive risk evaluation framework", "Risk & Safety", "RiskAssessmentPolicy.pdf"),
    ("DocumentSanctions", "Sanctions Compliance Policy", "International sanctions adherence", "Risk & Safety", "SanctionsCompliancePolicy.pdf"),
    ("TermsConditions", "Terms & Conditions", "Terms governing use of our website and services", "Legal", None),
    ("PrivacyPolicy", "Privacy Policy", "How we collect and use your personal data", "Legal", None),
    ("CookiesPolicy", "Cookies Policy", "How we use cookies and tracking technologies", "Legal", None),
]
PDF_PAGES = {"HK_Audit_2023.pdf": 19}

search_index = []
written = []


def img(name, alt, sizes="100vw", cls="", eager=False):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    return (f'<img{c} src="{u("/img/" + name + ".jpg")}" srcset="{u("/img/" + name + "-sm.jpg")} 900w, {u("/img/" + name + ".jpg")} 1800w" '
            f'sizes="{sizes}" alt="{e(alt)}" {load} decoding="async">')


# ------------------------------------------------------------------ chrome
def header(active):
    def cur(r):
        return ' aria-current="page"' if r == active else ""
    freight = "".join(f'<a href="{u("/" + r)}"{cur(r)}>{e(t)}<span>{e(s)}</span></a>' for r, t, _, s in FREIGHT)
    trading = "".join(f'<a href="{u("/" + r)}"{cur(r)}>{e(t)}<span>{e(s)}</span></a>' for r, t, _, s in TRADING)
    company = "".join(f'<a href="{u("/" + r)}"{cur(r)}>{e(t)}</a>' for r, t in COMPANY)
    groups = {}
    for d in DOCS:
        groups.setdefault(d[3], []).append(d)
    docs = f'<a href="{u("/Documents")}">All Documents</a>' + "".join(
        f'<h5>{e(g)}</h5>' + "".join(f'<a href="{u("/" + d[0])}"{cur(d[0])}>{e(d[1])}</a>' for d in ds) for g, ds in groups.items())
    more = "".join(f'<a href="{u("/" + r)}"{cur(r)}>{e(t)}</a>' for r, t in [("TrackOrder", "Track Order"), ("GetQuote", "Get A Quote"), ("Contact", "Contact Us"), ("Accessibility", "Accessibility")])
    drawer_groups = [
        ("Freight", [(r, t) for r, t, _, _ in FREIGHT]),
        ("Trading", [(r, t) for r, t, _, _ in TRADING]),
        ("Company", COMPANY),
        ("Documents", [("Documents", "All Documents")] + [(d[0], d[1]) for d in DOCS]),
    ]
    drawer = "".join(f'<details><summary>{e(g)}</summary>' + "".join(f'<a href="{u("/" + r)}">{e(t)}</a>' for r, t in items) + "</details>" for g, items in drawer_groups)
    phones = "".join(f'<a href="tel:{p}">{e(d)} <span class="tb-hide">({e(c)})</span></a>' for p, d, c in PHONES)
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap">
  <div class="tb-group"><span class="mono tb-hide">HKG · NYC · 24/7</span>{phones}</div>
  <div class="tb-group"><a href="mailto:{EMAIL}">{EMAIL}</a><a href="{u("/TrackOrder")}">Track order</a></div>
</div></div>
<header class="site-header"><div class="wrap">
  <a class="brand" href="{u("/")}" aria-label="{e(LEGAL)} home">{LOGO}<span><b>TransContinental</b><small>Group International Limited</small></span></a>
  <nav aria-label="Main"><ul class="nav">
    <li><a class="nav-link" href="{u("/")}"{cur("Home")}>Home</a></li>
    <li><button class="nav-link" aria-expanded="false" aria-controls="m-svc">Services {icon("chev")}</button>
      <div class="menu mega" id="m-svc"><div><h5>Freight</h5><div class="cols-2">{freight}</div></div>
      <div><h5>Trading</h5>{trading}<h5 style="margin-top:1rem">Overview</h5><a href="{u("/Services")}"{cur("Services")}>All services &amp; trading<span>Everything we do, on one page</span></a></div></div></li>
    <li><button class="nav-link" aria-expanded="false" aria-controls="m-co">Company {icon("chev")}</button><div class="menu" id="m-co">{company}</div></li>
    <li><button class="nav-link" aria-expanded="false" aria-controls="m-doc">Documents {icon("chev")}</button><div class="menu" id="m-doc">{docs}</div></li>
    <li><button class="nav-link" aria-expanded="false" aria-controls="m-more">More {icon("chev")}</button><div class="menu" id="m-more">{more}</div></li>
  </ul></nav>
  <div class="header-actions">
    <button class="icon-btn search-trigger" type="button" data-search aria-label="Search the site">{icon("search")}</button>
    <a class="btn" href="{u("/GetQuote")}">Get a quote</a>
    <button class="icon-btn menu-toggle" type="button" aria-label="Open menu" aria-expanded="false">{icon("menu")}</button>
  </div>
</div></header>
<div class="drawer" role="dialog" aria-modal="true" aria-label="Menu"><div class="drawer-bg"></div><div class="drawer-panel">
  <div class="drawer-top"><a class="brand" href="{u("/")}">{LOGO}<span><b>TransContinental</b></span></a><button class="icon-btn drawer-close" type="button" aria-label="Close menu">{icon("x")}</button></div>
  <a class="solo" href="{u("/")}">Home</a><a class="solo" href="{u("/Services")}">Services &amp; Trading</a>{drawer}
  <a class="solo" href="{u("/TrackOrder")}">Track Order</a><a class="solo" href="{u("/Contact")}">Contact Us</a><a class="solo" href="{u("/Accessibility")}">Accessibility</a>
  <button class="solo" type="button" data-search style="background:none;border:0;border-bottom:1px solid var(--line);width:100%;text-align:left;font:inherit;font-weight:600;cursor:pointer;color:inherit">Search</button>
  <a class="btn" href="{u("/GetQuote")}">Get A Quote</a>
</div></div>'''


def footer():
    info = [("Company", "About Us"), ("Services", "Our Services"), ("Documents", "Documents"), ("GetQuote", "Get a Quote"), ("Contact", "Contact"), ("Accessibility", "Accessibility")]
    svc = [(r, t) for r, t, _, _ in FREIGHT[:5]] + [(r, t) for r, t, _, _ in TRADING]
    li = lambda items: "".join(f'<li><a href="{u("/" + r)}">{e(t)}</a></li>' for r, t in items)
    phones = "".join(f'<li><a href="tel:{p}">{e(d)}</a></li>' for p, d, _ in PHONES)
    return f'''<footer class="site-footer"><div class="wrap">
  <div class="foot-top">
    <div><a class="brand" href="{u("/")}">{LOGO}<span><b>TransContinental</b><small>Group International Limited</small></span></a>
      <p>Bridging continents and delivering opportunities through cost-efficient multimodal logistics solutions worldwide.</p></div>
    <div><h5>Our Info</h5><ul>{li(info)}</ul></div>
    <div><h5>Services</h5><ul>{li(svc)}</ul></div>
    <div><h5>Support Center</h5><ul>{phones}<li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
      <li>{e(ADDRESS)}</li><li><a href="https://maps.google.com/?q={e(MAP_Q.replace(" ", "+"))}" rel="noopener" target="_blank">Find Us</a></li></ul></div>
  </div>
  <div class="foot-bottom"><span>© <span data-year>2026</span> {e(LEGAL)}. All rights reserved.</span>
    <span><a href="{u("/PrivacyPolicy")}">Privacy</a> · <a href="{u("/CookiesPolicy")}">Cookies</a> · <a href="{u("/TermsConditions")}">Terms</a> · <a href="{u("/Accessibility")}">Accessibility Statement</a></span></div>
  <div class="foot-big" aria-hidden="true">TransContinental</div>
</div></footer>
<dialog id="search" aria-label="Search the site"><div class="search-head">{icon("search")}<input type="search" placeholder="Search..." aria-label="Search"><kbd>Esc</kbd></div><ul class="search-results"></ul></dialog>
<button class="a11y-btn" type="button" aria-label="Accessibility settings" aria-expanded="false">{icon("a11y")}</button>
<div class="a11y-panel" hidden role="region" aria-label="Accessibility settings"><h2>Accessibility</h2>
  <div class="opt"><span>Text size</span><span class="seg"><button data-size="s" aria-label="Small text">A−</button><button data-size="m" aria-label="Normal text">A</button><button data-size="l" aria-label="Large text">A+</button><button data-size="xl" aria-label="Largest text">A++</button></span></div>
  <div class="opt"><span>High contrast</span><button class="toggle" data-opt="contrast">On/Off</button></div>
  <div class="opt"><span>Underline links</span><button class="toggle" data-opt="links">On/Off</button></div>
  <div class="opt"><span>Readable spacing</span><button class="toggle" data-opt="spacing">On/Off</button></div>
  <div class="opt"><span>Stop animations</span><button class="toggle" data-opt="motion">On/Off</button></div>
  <button class="reset" type="button">Reset all settings</button></div>'''


def page(route, title, desc, body, active=None, keywords="", featured=False, og_image="hero-a"):
    full = f"{title} | {TITLE_NAME}" if title != SITE else TITLE_NAME
    canonical = DOMAIN + ("/" if route in ("", "/") else "/" + route)
    doc = f'''<!DOCTYPE html>
<html lang="en" data-base="{e(BASE)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canonical)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{e(LEGAL)}">
<meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{DOMAIN}/img/{og_image}.jpg"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0c1a29">
<link rel="icon" href="{u("/img/favicon.png")}" type="image/png">
<link rel="preload" href="{u("/fonts/archivo.woff2")}" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{u("/fonts/inter.woff2")}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{u("/css/site.css")}">
<script>try{{var s=JSON.parse(localStorage.getItem("tc_a11y"))||{{}};var r=document.documentElement;r.style.setProperty("--scale",{{s:.9,m:1,l:1.15,xl:1.3}}[s.size||"m"]);["contrast","links","spacing","motion"].forEach(function(k){{if(s[k])r.classList.add("a11y-"+k)}})}}catch(e){{}}</script>
</head>
<body>
{header(active or route)}
<main id="main">
{body}
</main>
{footer()}
<script src="{u("/js/site.js")}" defer></script>
</body>
</html>
'''
    routes = [route] if route else [""]
    for r in routes:
        d = os.path.join(OUT, r) if r else OUT
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(doc)
    written.append(route)
    search_index.append({"t": title if title != SITE else "Home", "d": desc, "u": "/" + route if route else "/", "k": keywords, "f": featured})
    return doc


def page_hero(title, lead, photo=None, alt="", crumbs=None, extra=""):
    cr = ""
    if crumbs:
        cr = '<nav class="crumbs" aria-label="Breadcrumb">' + " <span>/</span> ".join(
            f'<a href="{u(h)}">{e(t)}</a>' if h else f"<span>{e(t)}</span>" for t, h in crumbs) + "</nav>"
    bg = img(photo, alt, eager=True) if photo else ""
    cls = "page-hero" + ("" if photo else " plain")
    return f'<section class="{cls}">{bg}<div class="wrap">{cr}<h1>{e(title)}</h1><p>{e(lead)}</p>{extra}</div></section>'


def cta_band(h, p, links):
    btns = "".join(f'<a class="btn{" ghost" if i else ""}" href="{u(href)}">{e(label)} {icon("arrow") if not i else ""}</a>' for i, (href, label) in enumerate(links))
    return f'<section class="section tight"><div class="wrap"><div class="cta rv"><div><h2>{e(h)}</h2><p>{e(p)}</p></div><div class="btn-row">{btns}</div></div></div></section>'


def stats_html(stats, cls="stats"):
    return f'<div class="{cls}">' + "".join(f"<div><b>{e(v)}</b><span>{e(l)}</span></div>" for v, l in stats) + "</div>"


def checks(items, cols=False):
    return f'<ul class="checks{" cols" if cols else ""}">' + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>"


# ------------------------------------------------------------------ parsers
def parse_service(name):
    L = clean(read(name))
    d = {"title": L[0][2:], "lead": L[1], "eyebrow": "", "h2": "", "paras": [], "bullets": [], "stats": [], "cards": [], "groups": [], "cta": None}
    i = 2
    while i < len(L) and not L[i].startswith("## "):
        d["eyebrow"] = L[i]; i += 1
    d["h2"] = L[i][3:]; i += 1
    while i < len(L) and not L[i].startswith(("- ", "#")):
        d["paras"].append(L[i]); i += 1
    while i < len(L) and L[i].startswith("- "):
        d["bullets"].append(L[i][2:]); i += 1
    blocks, loose = [], []
    while i < len(L):
        l = L[i]
        if l.startswith("#"):
            lvl = len(l) - len(l.lstrip("#"))
            blocks.append({"lvl": lvl, "h": l[lvl + 1:], "lines": [], "link": None})
        elif is_link(l):
            (blocks[-1] if blocks else {"link": None})["link"] = link_of(l)
        elif blocks:
            blocks[-1]["lines"].append(l)
        else:
            loose.append(l)
        i += 1
    d["stats"] = [(loose[j], loose[j + 1]) for j in range(0, len(loose) - 1, 2)]
    if blocks and blocks[-1]["link"]:
        b = blocks.pop()
        d["cta"] = {"h": b["h"], "p": " ".join(b["lines"]), "href": b["link"][0], "label": b["link"][1]}
    group = None
    for b in blocks:
        if b["lvl"] == 3 and not b["lines"]:
            group = {"h": b["h"], "items": []}; d["groups"].append(group); continue
        if b["lvl"] == 4 and group is not None:
            group["items"].append(b); continue
        d["cards"].append(b)
    return d


# ------------------------------------------------------------------ pages
ALL_SVC = FREIGHT + TRADING
SVC_PHOTO2 = {"SeaFreight": "containers", "AirFreight": "air", "RoadFreight": "road-valley", "RailFreight": "rail", "Warehousing": "containers",
              "FourPL": "team", "ProjectLogistics": "customs", "DomesticShipping": "sea", "CustomsClearance": "docs",
              "CarbonNeutral": "mangrove", "WoodTrading": "wood", "MetalsTrading": "copper"}


def build_service(route, nav_title, photo):
    d = parse_service(route)
    trading = route in ("WoodTrading", "MetalsTrading")
    crumbs = [("Home", "/"), ("Trading" if trading else "Services", "/Services"), (d["title"], None)]
    body = page_hero(d["title"], d["lead"], photo, f'{d["title"]} — TransContinental', crumbs)
    paras = "".join(f"<p>{inline(p)}</p>" for p in d["paras"])
    second = SVC_PHOTO2.get(route, "containers")
    body += f'''<section class="section"><div class="wrap split">
  <div class="rv"><span class="label">{e(d["eyebrow"])}</span><h2>{e(d["h2"])}</h2><div class="lead-block">{paras}</div>
    <a class="btn" href="{u(d["cta"]["href"] if d["cta"] else "/GetQuote")}" style="margin-top:.6rem">{e(d["cta"]["label"] if d["cta"] else "Get A Quote")} {icon("arrow")}</a></div>
  <div class="rv"><div class="card"><span class="idx">WHAT'S INCLUDED</span>{checks(d["bullets"])}</div></div>
</div></section>'''
    if d["stats"]:
        body += f'<section class="section tight dark"><div class="wrap">{stats_html(d["stats"])}</div></section>'
    if d["cards"]:
        cards = "".join(f'<div class="card rv"><span class="idx">{i + 1:02d}</span><h3>{e(c["h"])}</h3><p>{inline(" ".join(c["lines"]))}</p></div>' for i, c in enumerate(d["cards"]))
        n = len(d["cards"])
        cols = "g3" if n % 3 == 0 else "g4" if n == 4 else "g2"
        head = "Product Range" if trading else "How We Help"
        body += f'''<section class="section alt"><div class="wrap split" style="align-items:start;grid-template-columns:minmax(0,.8fr) minmax(0,1.6fr)">
  <div class="rv"><span class="label">{e(head)}</span><div class="photo tall">{img(second, d["h2"], "(max-width: 860px) 100vw, 33vw")}</div></div>
  <div class="grid {"g2" if cols != "g3" else "g2"}">{cards}</div></div></section>'''
    else:
        body += f'<section class="section alt"><div class="wrap"><div class="photo rv" style="max-height:30rem">{img(second, d["h2"])}</div></div></section>'
    for g in d["groups"]:
        items = "".join(f'<div class="card rv"><span class="idx">{e(it["lines"][1] if len(it["lines"]) > 1 else "")}</span><h3>{e(it["h"])}</h3><p>{icon("pin", "")} {e(it["lines"][0] if it["lines"] else "")}</p></div>'.replace(f'<p>{icon("pin", "")}', '<p style="display:flex;gap:.4rem;align-items:center"><svg style="width:1rem;height:1rem" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">' + ICONS["pin"] + '</svg>') for it in g["items"])
        body += f'<section class="section"><div class="wrap"><div class="section-head"><h2>{e(g["h"])}</h2></div><div class="grid g4">{items}</div></div></section>'
    others = [s for s in ALL_SVC if s[0] != route][:4] if not trading else [s for s in TRADING if s[0] != route] + FREIGHT[:3]
    oc = "".join(svc_card(r, t, p, s, i) for i, (r, t, p, s) in enumerate(others))
    if d["cta"]:
        body += cta_band(d["cta"]["h"], d["cta"]["p"], [(d["cta"]["href"], d["cta"]["label"]), ("/Contact", "Contact Us")])
    body += f'<section class="section"><div class="wrap"><div class="section-head"><h2>Explore more</h2><p><a class="arrow-link" href="{u("/Services")}">All services &amp; trading {icon("arrow")}</a></p></div><div class="grid g4">{oc}</div></div></section>'
    page(route, d["title"], d["lead"], body, keywords=" ".join(d["bullets"]) + " " + d["eyebrow"], featured=route in ("SeaFreight", "AirFreight"), og_image=photo)
    return d


SVC_SHORT = {}


def svc_card(route, title, photo, sub, i=0):
    desc = SVC_SHORT.get(route, sub)
    return (f'<a class="svc rv" href="{u("/" + route)}"><figure>{img(photo, title, "(max-width: 600px) 100vw, (max-width: 1080px) 50vw, 25vw")}</figure>'
            f'<div class="body"><span class="idx">{e(sub)}</span><h3>{e(title)}</h3><p>{e(desc)}</p><span class="arrow-link">Learn more {icon("arrow")}</span></div></a>')


def build_services():
    L = clean(read("Services"))
    # service cards: "### Name" followed by description
    for j, l in enumerate(L):
        if l.startswith("### ") and j + 1 < len(L):
            name = l[4:]
            for r, t, _, _ in ALL_SVC:
                if t.replace("Domestic & Coastal", "Domestic & Coastal Shipping").replace("Carbon Neutral", "Carbon Neutral Shipping") == name or t == name:
                    SVC_SHORT[r] = L[j + 1]
    intro_h, intro_p = L[2][3:], L[3]
    i = L.index("## Your Global Freight Forwarding Partner")
    net_p = L[i + 1]
    st = [(L[i + 2 + k * 2], L[i + 3 + k * 2]) for k in range(4)]
    cards = "".join(svc_card(r, t, p, s) for r, t, p, s in FREIGHT)
    tcards = "".join(svc_card(r, t, p, s) for r, t, p, s in TRADING)
    body = page_hero("Our Services", L[1], "containers", "Stacked shipping containers", [("Home", "/"), ("Services", None)])
    body += f'''<section class="section"><div class="wrap split">
  <div class="rv"><span class="label">Commercial Cargo</span><h2>{e(intro_h)}</h2><p class="lead">{e(intro_p)}</p></div>
  <div class="photo rv">{img("sea", "Container terminal with cranes", "(max-width: 860px) 100vw, 50vw")}<span class="tag">Sea · Air · Road · Rail</span></div>
</div></section>
<section class="section alt"><div class="wrap"><div class="section-head"><div><span class="label">Services &amp; Solutions</span><h2>Everything You Need</h2></div>
  <p>From freight forwarding to commodity trading, we provide comprehensive solutions for global trade.</p></div>
  <div class="grid g4">{cards}</div>
  <div class="section-head" style="margin-top:4.5rem"><div><span class="label">Commodity Trading</span><h2>Wood &amp; Metals</h2></div><p></p></div>
  <div class="grid g2">{tcards}</div></div></section>
<section class="section dark"><div class="wrap"><div class="section-head"><h2>Your Global Freight Forwarding Partner</h2><p>{e(net_p)}</p></div>{stats_html(st)}</div></section>'''
    body += cta_band("Ready to Ship?", "Get a personalized quote for your freight needs today.", [("/GetQuote", "Get A Quote"), ("/Contact", "Contact Us")])
    page("Services", "Services", L[1], body, keywords="services trading freight forwarding", featured=True, og_image="containers")


def build_home():
    L = clean(read("Home") if os.path.exists(os.path.join(PAGES, "Home.md")) else read("Services"))
    hero_stats = [("5,000+", "containers shipped"), ("25,000", "km routes"), ("350K+", "tons delivered"), ("Global", "network")]
    route = "".join(f"<span><b>{a}</b><i>→</i>{b}</span>" for a, b in [("HONG KONG", "ROTTERDAM"), ("SHANGHAI", "HAMBURG"), ("NEW YORK", "FELIXSTOWE"), ("DUBAI", "MOMBASA"), ("SINGAPORE", "LOS ANGELES"), ("CHONGQING", "DUISBURG"), ("LAGOS", "YANTIAN"), ("WARSAW", "XI'AN")]) * 2
    feat = [s for s in ALL_SVC if s[0] in ("AirFreight", "RoadFreight", "RailFreight", "Warehousing", "ProjectLogistics", "CustomsClearance", "FourPL", "CarbonNeutral")]
    cards = "".join(svc_card(r, t, p, s) for r, t, p, s in feat)
    body = f'''<section class="hero">{img("hero-a", "Container cranes at a port at dusk", eager=True)}<div class="wrap">
  <span class="label">Multimodal logistics · since establishment</span>
  <h1>Bridge continents. <em>Deliver opportunities.</em></h1>
  <p class="lead">Cost-efficient container shipping with reliable routes and worldwide partners.</p>
  <div class="btn-row"><a class="btn" href="{u("/GetQuote")}">Get A Quote {icon("arrow")}</a><a class="btn ghost" href="{u("/Services")}">Our Services</a></div>
  {stats_html(hero_stats, "hero-stats")}
</div></section>
<div class="route" aria-hidden="true"><div class="track">{route}</div></div>

<section class="section"><div class="wrap">
  <div class="section-head"><div><span class="label">What We Do</span><h2>Comprehensive Logistics Solutions</h2></div>
  <p>From sea to sky, road to rail — we deliver your cargo with precision across every major trade route worldwide.</p></div>
  <div class="split" style="margin-bottom:3.5rem">
    <div class="photo-pair rv"><div class="photo">{img("sea", "Container ship being loaded at a terminal", "(max-width: 860px) 100vw, 30vw")}</div><div class="photo">{img("containers", "Stacked shipping containers", "(max-width: 860px) 100vw, 22vw")}</div></div>
    <div class="rv"><span class="label">01 · Sea Freight</span><h3 style="font-size:clamp(1.6rem,2.6vw,2.2rem)">Container shipping is at the core of what we do.</h3>
      <p class="lead" style="font-size:1.05rem">We work with the world's largest international carriers to provide robust and efficient sea freight services. We specialize in delivering tailored services at the best available freight forwarding rates, combined with dependable sailing schedules from and to most major ports.</p>
      <a class="arrow-link" href="{u("/SeaFreight")}">Learn more about Sea Freight {icon("arrow")}</a></div>
  </div>
  <div class="grid g4">{cards}</div>
</div></section>

<section class="section alt"><div class="wrap">
  <div class="section-head"><div><span class="label">Commodity Trading</span><h2>Wood &amp; Metals Trading</h2></div>
  <p>Leveraging our global logistics network, we facilitate international commodity trading with end-to-end supply chain management.</p></div>
  <div class="grid g2">
    <article class="trade rv"><figure>{img("wood", "Stacked timber logs", "(max-width: 860px) 100vw, 50vw")}</figure><div class="body"><h3>Wood Trading</h3>
      <p>We source and trade premium timber and lumber across global markets. From raw logs to processed wood products, we connect buyers and suppliers with reliable logistics.</p>
      <ul class="chips"><li>Raw Timber &amp; Logs</li><li>Processed Lumber</li><li>Plywood &amp; Veneers</li><li>Specialty Hardwoods</li></ul>
      <a class="arrow-link" href="{u("/WoodTrading")}">Learn more {icon("arrow")}</a></div></article>
    <article class="trade rv"><figure>{img("metals", "Rolls of steel coil in a warehouse", "(max-width: 860px) 100vw, 50vw")}</figure><div class="body"><h3>Metals Trading</h3>
      <p>Our metals trading division handles ferrous and non-ferrous metals worldwide. We ensure quality sourcing, secure transport, and compliance with international standards.</p>
      <ul class="chips"><li>Steel &amp; Iron</li><li>Aluminum &amp; Copper</li><li>Zinc &amp; Nickel</li><li>Rare Earth Elements</li></ul>
      <a class="arrow-link" href="{u("/MetalsTrading")}">Learn more {icon("arrow")}</a></div></article>
  </div>
  <div class="pillars">
    <div>{icon("shield")} Verified Sources</div><div>{icon("globe")} Global Network</div><div>{icon("tag")} Competitive Pricing</div><div>{icon("badge")} Quality Assured</div>
  </div>
</div></section>

<section class="section tight"><div class="wrap"><div class="cta rv"><div><span class="label">Fast response</span><h2>Get a Quick Quote</h2>
  <p>Getting a delivery quote is simple. Fill out our form with the service you need, your cargo details, and we'll get back to you with an approximate price.</p></div>
  <div class="btn-row"><a class="btn" href="{u("/GetQuote")}">Get A Quote {icon("arrow")}</a></div></div></div></section>

<section class="section"><div class="wrap quote-block rv">
  <div class="portrait"><img src="{u("/img/nikolai-belov.png")}" alt="Nikolai Belov" loading="lazy"></div>
  <div><blockquote>We don't just move cargo; we move businesses forward.</blockquote>
  <div class="who"><b>Nikolai Belov</b><span>Chief Operating Officer (COO)</span></div>
  <a class="arrow-link" style="margin-top:1.2rem" href="{u("/CEOMessage")}">Read the message from our COO {icon("arrow")}</a></div>
</div></section>

<section class="section dark"><div class="wrap">
  <div class="split">
    <div class="rv"><span class="label">Domestic &amp; Coastal</span><h2>Comprehensive domestic and coastal freight options</h2>
      <p class="lead">Our domestic and coastal freight services interlink with core freight offerings to optimize delivery costs and timings. These services encompass coastal sea freight options coupled with land-based services such as road or rail.</p>
      <a class="arrow-link" href="{u("/DomesticShipping")}">View more about Domestic &amp; Coastal Shipping {icon("arrow")}</a></div>
    <div class="photo rv">{img("coastal", "Cargo ship sailing along the coast", "(max-width: 860px) 100vw, 50vw")}</div>
  </div>
  <div class="split flip" style="margin-top:5rem">
    <div class="rv"><span class="label">Road Freight</span><h2>Your trusted partner for fast, safe, and efficient road shipping</h2>
      <p class="lead">More than just a carrier — we are your strategic ally on the road, offering customized solutions and dedicated support to keep your supply chain moving.</p>
      <a class="btn" href="{u("/Services")}">Discover Our Services {icon("arrow")}</a></div>
    <div class="photo rv">{img("trucks2", "Trucks on a highway", "(max-width: 860px) 100vw, 50vw")}</div>
  </div>
</div></section>'''
    page("", SITE, "Cost-efficient container shipping with reliable routes and worldwide partners. Sea, air, road and rail freight, warehousing, customs and commodity trading.", body, active="Home", featured=True)
    # /Home keeps working
    shutil.copy(os.path.join(OUT, "index.html"), os.path.join(OUT, "_home.tmp"))
    os.makedirs(os.path.join(OUT, "Home"), exist_ok=True)
    shutil.move(os.path.join(OUT, "_home.tmp"), os.path.join(OUT, "Home", "index.html"))


def build_company():
    L = clean(read("Company"))
    paras = [L[3], L[4]]
    vals, i = [], L.index("## Why TransContinental") + 1
    while L[i].startswith("### "):
        vals.append((L[i][4:], L[i + 1])); i += 2
    core, i = [], L.index("## Our Core Services") + 1
    while L[i].startswith("#### "):
        core.append((L[i][5:], L[i + 1])); i += 2
    route_of = {t: r for r, t, _, _ in ALL_SVC}
    vcards = "".join(f'<div class="card rv"><span class="idx">{k + 1:02d}</span><h3>{e(h)}</h3><p>{e(p)}</p></div>' for k, (h, p) in enumerate(vals))
    ccards = "".join(f'<a class="doc rv" href="{u("/" + route_of.get(h, "Services"))}"><span class="ico web">{k + 1:02d}</span><span><b>{e(h)}</b><span>{e(p)}</span></span>{icon("arrow")}</a>' for k, (h, p) in enumerate(core))
    body = page_hero("About Us", L[1], "hongkong", "Hong Kong skyline across Victoria Harbour", [("Home", "/"), ("Company", None)])
    body += f'''<section class="section"><div class="wrap split">
  <div class="rv"><span class="label">Our Company</span><h2>{e(LEGAL)}</h2><p class="lead">{e(paras[0])}</p><p>{e(paras[1])}</p></div>
  <div class="photo tall rv">{img("team", "Team meeting around a table", "(max-width: 860px) 100vw, 50vw")}</div>
</div></section>
<section class="section alt"><div class="wrap"><div class="section-head"><div><span class="label">Our Values</span><h2>Why TransContinental</h2></div><p></p></div><div class="grid g4">{vcards}</div></div></section>
<section class="section"><div class="wrap doc-group" style="border:0;padding:0"><div><span class="label">What We Provide</span><h2>Our Core Services</h2></div><div class="doc-list">{ccards}</div></div></section>
<section class="section dark"><div class="wrap quote-block rv">
  <div class="portrait"><img src="{u("/img/nikolai-belov.png")}" alt="Nikolai Belov" loading="lazy"></div>
  <div><blockquote>We don't just move cargo; we move businesses forward.</blockquote><div class="who"><b>Nikolai Belov</b><span>Chief Operating Officer (COO)</span></div></div>
</div></section>'''
    body += cta_band("We have all your needs covered", "Independent advice and the right fit for you.", [("/Services", "View Our Services"), ("/GlobalNetwork", "Global Network")])
    page("Company", "About Us", L[1], body, keywords="about company values", featured=True, og_image="hongkong")


def build_coo():
    L = clean(read("CEOMessage"))
    start = L.index("Dear Partners, Clients, and Friends,")
    end = L.index("Warm regards,")
    letter = "".join(f"<p>{e(p)}</p>" for p in L[start:end])
    body = page_hero("Message from Our COO", L[1], None, "", [("Home", "/"), ("Company", "/Company"), ("Message from COO", None)])
    body += f'''<section class="section"><div class="wrap split" style="align-items:start;grid-template-columns:minmax(0,22rem) minmax(0,1fr)">
  <aside class="rv" style="position:sticky;top:6rem"><div class="quote-block" style="grid-template-columns:1fr"><div class="portrait"><img src="{u("/img/nikolai-belov.png")}" alt="Nikolai Belov" loading="lazy"></div></div>
    <p style="margin-top:1.2rem"><b>Nikolai Belov</b><br><span style="color:var(--muted)">Chief Operating Officer (COO), TransContinental Group International</span></p></aside>
  <div class="prose rv"><p style="font-family:var(--display);font-weight:700;font-size:clamp(1.5rem,2.6vw,2.1rem);line-height:1.2;color:var(--ink);letter-spacing:-.02em">“We don't just move cargo; we move businesses forward.”</p>
    <p><strong>{e(L[start])}</strong></p>{letter.replace(f"<p>{e(L[start])}</p>", "", 1)}
    <p>Warm regards,</p><p><strong>Nikolai Belov</strong><br>Chief Operating Officer (COO)<br>{e(LEGAL)}<br>Hong Kong</p></div>
</div></section>'''
    body += cta_band("Ready to Work with Us?", "Contact our team or request a quote to get started with TransContinental.", [("/GetQuote", "Get A Quote"), ("/Contact", "Contact Us")])
    page("CEOMessage", "Message from Our COO", L[1], body, active="CEOMessage", keywords="COO Nikolai Belov letter")


REGIONS = [
    ("Asia Pacific", "Hong Kong SAR", "hongkong", ["Hong Kong", "Shanghai", "Singapore", "Tokyo"]),
    ("North America", "New York, USA", "newyork", ["New York", "Los Angeles", "Chicago"]),
    ("Europe", "London, UK", "london", ["London", "Amsterdam", "Frankfurt", "Warsaw"]),
    ("Middle East & Africa", "Dubai, UAE", "dubai", ["Dubai", "Nairobi", "Johannesburg"]),
]


def build_network():
    L = clean(read("GlobalNetwork"))
    i = L.index("## A Truly Global Footprint")
    p = L[i + 1]
    st = [(L[i + 2 + k * 2], L[i + 3 + k * 2]) for k in range(4)]
    regs = ""
    for name, hq, ph, cities in REGIONS:
        j = L.index("### " + name)
        desc = L[j + 2]
        chips = "".join(f'<li class="chip">{e(c)}</li>' for c in cities)
        regs += f'<article class="region rv"><figure>{img(ph, name, "(max-width: 860px) 100vw, 25vw")}</figure><div class="body"><span class="hq">HQ · {e(hq)}</span><h3>{e(name)}</h3><p>{e(desc)}</p><ul class="chips">{chips}</ul></div></article>'
    k = L.index("### Partner With Us Globally")
    body = page_hero("Global Network", L[1], "london", "London and the River Thames from above", [("Home", "/"), ("Company", "/Company"), ("Global Network", None)])
    body += f'''<section class="section"><div class="wrap"><div class="section-head"><div><span class="label">Our Reach</span><h2>A Truly Global Footprint</h2></div><p>{e(p)}</p></div>{stats_html(st)}</div></section>
<section class="section alt"><div class="wrap grid g2">{regs}</div></section>'''
    body += cta_band("Partner With Us Globally", L[k + 1], [("/GetQuote", "Get A Quote"), ("/Contact", "Contact Us")])
    page("GlobalNetwork", "Global Network", L[1], body, keywords="offices regions hong kong new york london dubai", og_image="london")


def build_testimonials():
    L = clean(read("Testimonials"))
    st = [(L[2], L[3]), (L[4], L[5]), (L[6], L[7])]
    items, i = [], 8
    while i < len(L) and not L[i].startswith("### "):
        svc, q, ini, name, role, place = L[i:i + 6]
        items.append((svc, q.strip('"“”'), ini, name, role, place)); i += 6
    cta_h, cta_p = L[i][4:], L[i + 1]
    services = []
    for it in items:
        if it[0] not in services:
            services.append(it[0])
    slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    btns = '<button type="button" data-filter="all" aria-pressed="true">All</button>' + "".join(f'<button type="button" data-filter="{slug(s)}" aria-pressed="false">{e(s)}</button>' for s in services)
    cards = "".join(f'''<figure class="tcard" data-service="{slug(s)}"><span class="service">{e(s)}</span><blockquote>“{e(q)}”</blockquote>
  <figcaption class="person"><span class="avatar" aria-hidden="true">{e(ini)}</span><span><b>{e(n)}</b><span>{e(r)}</span><span>{e(pl)}</span></span></figcaption></figure>''' for s, q, ini, n, r, pl in items)
    body = page_hero("Client Testimonials", L[1], None, "", [("Home", "/"), ("Company", "/Company"), ("Testimonials", None)],
                     extra=f'<div style="margin-top:2.4rem;max-width:40rem">{stats_html(st, "hero-stats")}</div>'.replace('class="hero-stats"', 'class="hero-stats" style="grid-template-columns:repeat(3,1fr);margin-top:0"'))
    body += f'<section class="section"><div class="wrap"><div class="filters" role="group" aria-label="Filter by service">{btns}</div><div class="masonry">{cards}</div></div></section>'
    body += cta_band(cta_h, cta_p, [("/GetQuote", "Get A Quote"), ("/Contact", "Contact Us")])
    page("Testimonials", "Testimonials", L[1], body, keywords="reviews clients " + " ".join(n for _, _, _, n, _, _ in items))


# ---------------- blog
BLOG_PHOTO = {"Sea Freight": "sea", "Rail Freight": "rail", "Customs & Trade": "docs", "Sustainability": "carbon", "Trading": "metals",
              "Air Freight": "air", "Project Logistics": "project", "Supply Chain": "fourpl", "Domestic Logistics": "coastal"}


def slugify(t):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", t.lower().replace("&", "and"))).strip("-")[:70].rstrip("-")


def md_body(lines):
    out, ul = [], False
    for l in lines:
        if l.startswith("- "):
            if not ul:
                out.append("<ul>"); ul = True
            out.append(f"<li>{inline(l[2:])}</li>"); continue
        if ul:
            out.append("</ul>"); ul = False
        if l.startswith("#### "):
            out.append(f"<h4>{inline(l[5:])}</h4>")
        elif l.startswith("### "):
            out.append(f'<h3 id="{slugify(l[4:])}">{inline(l[4:])}</h3>')
        elif l.startswith("## "):
            out.append(f'<h2 id="{slugify(l[3:])}">{inline(l[3:])}</h2>')
        elif l.startswith("> "):
            out.append(f"<blockquote>{inline(l[2:])}</blockquote>")
        else:
            out.append(f"<p>{inline(l)}</p>")
    if ul:
        out.append("</ul>")
    return "\n".join(out)


def build_blog():
    posts = []
    for n in range(1, 10):
        L = clean(read(f"BlogPostPage__id-s{n}"))
        title = L[0][2:]
        cat, date, mins = [x.strip() for x in L[1].split("•")]
        body_lines = [l for l in L[3:] if not l.startswith(cat + date)]
        if body_lines and re.search(r"\.\d+$", body_lines[-1]):
            body_lines[-1] = re.sub(r"(\.)\d+$", r"\1", body_lines[-1])
        first_p = next(l for l in body_lines if not l.startswith("#"))
        posts.append({"id": f"s{n}", "title": title, "cat": cat, "date": date, "mins": mins, "lines": body_lines, "excerpt": first_p, "slug": slugify(title), "photo": BLOG_PHOTO.get(cat, "containers")})
    blog = clean(read("Blog"))
    order = [l[2:].lstrip("# ") for l in blog if l.startswith(("## ", "### "))]
    posts.sort(key=lambda p: order.index(p["title"]) if p["title"] in order else 99)
    for k, p in enumerate(posts):
        nxt = posts[(k + 1) % len(posts)]
        meta = f'<div class="post-meta"><span class="cat">{e(p["cat"])}</span><span>{e(p["date"])}</span><span>{e(p["mins"])}</span><span>by TransContinental Editorial</span></div>'
        toc = "".join(f'<a href="#{slugify(l[3:])}">{e(l[3:])}</a>' for l in p["lines"] if l.startswith("## "))
        body = f'''<section class="page-hero plain"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="{u("/")}">Home</a> <span>/</span> <a href="{u("/Blog")}">Blog</a> <span>/</span> <span>{e(p["cat"])}</span></nav>
  <div class="article-hero">{meta.replace('class="post-meta"', 'class="post-meta" style="color:var(--muted-dark)"')}<h1 style="font-size:clamp(2rem,4.4vw,3.6rem)">{e(p["title"])}</h1></div><div style="height:3rem"></div></div></section>
<div class="wrap"><div class="article-cover">{img(p["photo"], p["title"], "(max-width: 1000px) 100vw, 1000px", eager=True)}</div>
<div class="with-toc article-body" style="max-width:66rem"><nav class="toc" aria-label="In this article"><b>In this article</b>{toc}</nav><article class="prose">{md_body(p["lines"])}</article></div></div>
<section class="section"><div class="wrap"><div class="section-head"><h2>Keep reading</h2><p><a class="arrow-link" href="{u("/Blog")}">All articles {icon("arrow")}</a></p></div>
  <a class="post-feature rv" href="{u("/Blog/" + nxt["slug"])}"><figure>{img(nxt["photo"], nxt["title"], "(max-width: 860px) 100vw, 55vw")}</figure><div class="body"><div class="post-meta"><span class="cat">{e(nxt["cat"])}</span><span>{e(nxt["date"])}</span></div><h2>{e(nxt["title"])}</h2><p>{e(nxt["excerpt"])}</p><span class="arrow-link">Read article {icon("arrow")}</span></div></a></div></section>'''
        page("Blog/" + p["slug"], p["title"], p["excerpt"][:180], body, active="Blog", keywords=p["cat"] + " blog article", og_image=p["photo"])
    f = posts[0]
    rest = "".join(f'''<a class="post-card rv" href="{u("/Blog/" + p["slug"])}"><figure>{img(p["photo"], p["title"], "(max-width: 600px) 100vw, 33vw")}</figure>
<div class="post-meta"><span class="cat">{e(p["cat"])}</span><span>{e(p["date"])}</span><span>{e(p["mins"])}</span></div><h3>{e(p["title"])}</h3></a>''' for p in posts[1:])
    body = page_hero("Industry Blog", blog[1], None, "", [("Home", "/"), ("Blog", None)])
    body += f'''<section class="section"><div class="wrap">
<a class="post-feature rv" href="{u("/Blog/" + f["slug"])}"><figure>{img(f["photo"], f["title"], "(max-width: 860px) 100vw, 55vw")}</figure><div class="body"><div class="post-meta"><span class="cat">{e(f["cat"])}</span><span>{e(f["date"])}</span><span>{e(f["mins"])}</span></div><h2>{e(f["title"])}</h2><p>{e(f["excerpt"])}</p><span class="arrow-link">Read Full Article {icon("arrow")}</span></div></a>
<div class="grid g3" style="row-gap:3rem">{rest}</div></div></section>'''
    page("Blog", "Industry Blog", blog[1], body, keywords="blog news articles insights", featured=True)
    # Old addresses /BlogPostPage?id=sN go to the new article address.
    m = {p["id"]: "/Blog/" + p["slug"] for p in posts}
    links = "".join(f'<li><a href="{u(v)}">{e(next(p["title"] for p in posts if p["id"] == k))}</a></li>' for k, v in m.items())
    redirect = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex"><title>Blog | {TITLE_NAME}</title>
<script>var m={json.dumps(m)};var id=new URLSearchParams(location.search).get("id");location.replace("{BASE}"+(m[id]||"/Blog"));</script></head>
<body><p>Moving to the blog…</p><ul>{links}</ul></body></html>'''
    os.makedirs(os.path.join(OUT, "BlogPostPage"), exist_ok=True)
    with open(os.path.join(OUT, "BlogPostPage", "index.html"), "w", encoding="utf-8") as fh:
        fh.write(redirect)
    return posts


# ---------------- documents
def build_documents():
    L = clean(read("Documents"))
    intros = {}
    for g in ("Audits", "Compliance", "Risk & Safety", "Legal"):
        j = L.index("## " + g)
        intros[g] = L[j + 1]
    groups = {}
    for d in DOCS:
        groups.setdefault(d[3], []).append(d)
    blocks = ""
    for g, ds in groups.items():
        items = "".join(f'<a class="doc" href="{u("/" + r)}"><span class="ico{"" if pdf else " web"}">{"PDF" if pdf else "PAGE"}</span><span><b>{e(t)}</b><span>{e(s)}</span></span>{icon("arrow")}</a>' for r, t, s, _, pdf in ds)
        blocks += f'<div class="doc-group rv"><div><span class="label">{len(ds):02d} documents</span><h2>{e(g)}</h2><p>{e(intros[g])}</p></div><div class="doc-list">{items}</div></div>'
    body = page_hero("Documents", L[1], "docs", "Signing paperwork at a desk", [("Home", "/"), ("Documents", None)])
    body += f'<section class="section"><div class="wrap">{blocks}</div></section>'
    page("Documents", "Documents", L[1], body, keywords="audit compliance policy pdf AML sanctions", featured=True, og_image="docs")
    for r, t, s, g, pdf in DOCS:
        D = clean(read(r))
        title, lead = D[0][2:], D[1]
        crumbs = [("Home", "/"), ("Documents", "/Documents"), (title, None)]
        if pdf:
            pages = PDF_PAGES.get(pdf) or next((int(x[2:]) for x in D if re.fullmatch(r"/ \d+", x)), None)
            src = u("/documents/" + pdf)
            body = page_hero(title, lead, None, "", crumbs)
            body += f'''<section class="section"><div class="wrap viewer">
  <iframe src="{src}#view=FitH" title="{e(title)} (PDF)" loading="lazy"></iframe>
  <aside class="card"><span class="idx">OFFICIAL TRANSCONTINENTAL DOCUMENT</span><h3>{e(title)}</h3>
    <ul class="meta-list"><li><span>Section</span><span>{e(g)}</span></li><li><span>Format</span><span>PDF</span></li>{f"<li><span>Pages</span><span>{pages}</span></li>" if pages else ""}<li><span>File</span><span>{e(pdf)}</span></li></ul>
    <div class="stack"><a class="btn" href="{src}" target="_blank" rel="noopener">Open PDF {icon("ext")}</a><a class="btn line" href="{src}" download>Download PDF {icon("down")}</a>
    <a class="arrow-link" href="{u("/Documents")}" style="justify-content:center;margin-top:.4rem">Back to All Documents</a></div></aside>
</div></section>'''
            page(r, title, lead, body, active=r, keywords=g + " pdf document " + s)
        else:
            start = next(k for k, x in enumerate(D) if x.startswith("### ") or x.startswith("## "))
            content = D[start:]
            toc = "".join(f'<a href="#{slugify(x.lstrip("# "))}">{e(x.lstrip("# "))}</a>' for x in content if x.startswith(("### ", "## ")))
            body = page_hero(title, lead, None, "", crumbs)
            body += f'''<section class="section"><div class="wrap with-toc"><nav class="toc" aria-label="Contents"><b>Contents</b>{toc}<a class="arrow-link" href="{u("/Documents")}" style="margin-top:1rem">All documents</a></nav>
<article class="prose"><p class="label">Official TransContinental Document</p>{md_body(content)}</article></div></section>'''
            page(r, title, lead, body, active=r, keywords=g + " policy " + s)


def build_accessibility():
    L = clean(read("Accessibility"))
    j = L.index("## Accessibility Statement")
    stmt = L[j + 1]
    feats, k = [], j + 2
    while k < len(L) and L[k].startswith("### ") and not L[k].startswith("### Customize"):
        feats.append((L[k][4:], L[k + 1])); k += 2
    cz = L.index("### Customize Your Experience Right Now")
    fb = L.index("### Feedback")
    fcards = "".join(f'<div class="card rv"><span class="idx">{n + 1:02d}</span><h3>{e(h)}</h3><p>{e(p)}</p></div>' for n, (h, p) in enumerate(feats))
    contact = "".join(f"<li>{inline(x[2:])}</li>" for x in L[fb + 2:] if x.startswith("- "))
    body = page_hero("Accessibility", L[1], None, "", [("Home", "/"), ("Accessibility", None)])
    body += f'''<section class="section"><div class="wrap"><div class="section-head"><div><span class="label">Statement</span><h2>Accessibility Statement</h2></div><p>{e(stmt)}</p></div><div class="grid g3">{fcards}</div></div></section>
<section class="section tight"><div class="wrap"><div class="cta"><div><h2>Customize Your Experience Right Now</h2><p>{e(L[cz + 1])}</p></div><div class="btn-row"><button class="btn" type="button" data-a11y-open>Open accessibility settings</button></div></div></div></section>
<section class="section"><div class="wrap split" style="align-items:start"><div><span class="label">Feedback</span><h2>Feedback</h2><p class="lead">{e(L[fb + 1])}</p></div><div class="card"><ul class="checks">{contact}</ul></div></div></section>'''
    page("Accessibility", "Accessibility", L[1], body, keywords="accessibility wcag screen reader text size contrast")


def build_contact():
    L = clean(read("Contact"))
    phones = "<br>".join(f'<a href="tel:{p}">{e(d)}</a> <span style="color:var(--muted)">({e(c)})</span>' for p, d, c in PHONES)
    items = [("phone", "Phone", phones), ("mail", "Email", f'<a href="mailto:{EMAIL}">{EMAIL}</a>'), ("pin", "Address", e(ADDRESS)), ("clock", "Support", "24/7 Available")]
    ci = "".join(f'<div class="contact-item"><span class="ic">{icon(i)}</span><div><b>{t}</b>{v}</div></div>' for i, t, v in items)
    body = page_hero("Contact Us", L[1], "hongkong", "Hong Kong skyline across Victoria Harbour", [("Home", "/"), ("Contact", None)])
    body += f'''<section class="section"><div class="wrap split" style="align-items:start">
  <div><span class="label">Get In Touch</span><h2>Get In Touch</h2><div class="contact-list">{ci}</div>
    <div class="map"><iframe title="Map: {e(ADDRESS)}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q={e(MAP_Q.replace(" ", "%20"))}&amp;z=15&amp;output=embed"></iframe></div>
    <p style="margin-top:.8rem"><a class="arrow-link" href="https://maps.google.com/maps?ll=22.309081,114.225667&amp;z=15&amp;q={e(MAP_Q.replace(" ", "%20"))}" target="_blank" rel="noopener">Open in Maps {icon("ext")}</a></p></div>
  <div class="form-card"><div class="form-body"><h3 style="font-size:1.6rem">Send Us a Message</h3>
    <form id="contact-form" novalidate>
      <div class="row2"><div class="field"><label for="c-name">Name <i>*</i></label><input id="c-name" name="name" placeholder="Your name" required autocomplete="name"></div>
      <div class="field"><label for="c-email">Email <i>*</i></label><input id="c-email" name="email" type="email" placeholder="your@email.com" required autocomplete="email"></div></div>
      <div class="field"><label for="c-subject">Subject</label><input id="c-subject" name="subject" placeholder="How can we help?"></div>
      <div class="field"><label for="c-msg">Message <i>*</i></label><textarea id="c-msg" name="message" placeholder="Tell us about your needs..." required></textarea></div>
      <button class="btn" type="submit">Send Message {icon("arrow")}</button>
      <p class="form-note">Sending opens your email program with your message addressed to {EMAIL}.</p>
    </form></div>
    <div class="form-done" role="status">{icon("check")}<h3>Message Sent!</h3><p>Thank you for reaching out. Our team will get back to you shortly.</p></div></div>
</div></section>'''
    page("Contact", "Contact Us", L[1], body, keywords="contact phone email address hong kong usa", featured=True, og_image="hongkong")


def build_quote():
    opts = ["Sea Freight", "Air Freight", "Road Freight", "Rail Freight", "Warehousing", "Wood Trading", "Metals Trading", "Customs Clearance", "Project Logistics", "Other"]
    options = '<option value="">Select a service</option>' + "".join(f"<option>{e(o)}</option>" for o in opts)
    f = lambda id_, label, name, ph="", req=False, typ="text", auto="": f'<div class="field"><label for="{id_}">{label}{" <i>*</i>" if req else ""}</label><input id="{id_}" name="{name}" type="{typ}" placeholder="{e(ph)}"{" required" if req else ""}{f" autocomplete={chr(34)}{auto}{chr(34)}" if auto else ""}></div>'
    body = page_hero("Get a Quote", "Fill in the details below and we'll provide you with a competitive quote.", "customs", "Container stacks with a crane", [("Home", "/"), ("Get a Quote", None)])
    body += f'''<section class="section"><div class="wrap split" style="align-items:start;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr)">
  <div class="form-card"><div class="form-body"><p class="label" data-step-title>Step 1 of 3</p>
    <ol class="steps"><li class="on">General Information</li><li>Shipment Details</li><li>Additional Details</li></ol>
    <form id="quote-form" novalidate>
      <fieldset class="step" style="border:0;padding:0;margin:0"><legend class="sr-only">General Information</legend><h3>General Information</h3>
        <div class="row2">{f("q-first", "First Name", "first", "First Name", True, auto="given-name")}{f("q-last", "Last Name", "last", "Last Name", auto="family-name")}</div>
        <div class="row2">{f("q-company", "Company", "company", "Your company", auto="organization")}{f("q-phone", "Phone", "phone", "Phone number", typ="tel", auto="tel")}</div>
        {f("q-email", "Email", "email", "your@email.com", True, "email", "email")}
        <div class="step-actions"><span></span><button class="btn" type="button" data-go="2">Next Step {icon("arrow")}</button></div></fieldset>
      <fieldset class="step" hidden style="border:0;padding:0;margin:0"><legend class="sr-only">Shipment Details</legend><h3>Shipment Details</h3>
        <div class="field"><label for="q-service">Service Type <i>*</i></label><select id="q-service" name="service" required>{options}</select></div>
        <div class="row2">{f("q-origin", "Origin", "origin", "City / Port")}{f("q-dest", "Destination", "destination", "City / Port")}</div>
        <div class="field"><label for="q-cargo">Cargo Description</label><textarea id="q-cargo" name="cargo" placeholder="Describe your cargo..."></textarea></div>
        <div class="step-actions"><button class="btn line" type="button" data-go="1">Back</button><button class="btn" type="button" data-go="3">Next Step {icon("arrow")}</button></div></fieldset>
      <fieldset class="step" hidden style="border:0;padding:0;margin:0"><legend class="sr-only">Additional Details</legend><h3>Additional Details</h3>
        <div class="row2">{f("q-weight", "Weight (kg)", "weight", "Approximate weight", typ="number")}{f("q-dims", "Dimensions", "dims", "L x W x H (cm)")}</div>
        <div class="field"><label for="q-notes">Additional Notes</label><textarea id="q-notes" name="notes" placeholder="Any special requirements..."></textarea></div>
        <div class="step-actions"><button class="btn line" type="button" data-go="2">Back</button><button class="btn" type="submit">Submit Quote Request {icon("arrow")}</button></div></fieldset>
    </form><p class="form-note">Submitting opens your email program with your request addressed to {EMAIL}.</p></div>
    <div class="form-done" role="status">{icon("check")}<h3>Quote Submitted</h3><p>Thank you! Our team will review your request and get back to you with a competitive quote.</p><button class="btn line" type="button" data-again>Submit Another Quote</button></div></div>
  <aside><div class="card"><span class="idx">HOW IT WORKS</span><ul class="checks"><li>Tell us who you are and how to reach you.</li><li>Choose the service and the route.</li><li>Add weight, size and any special requirements.</li></ul></div>
    <div class="card" style="margin-top:1rem"><span class="idx">PREFER TO TALK?</span>{"".join(f'<p style="margin:.2rem 0"><a href="tel:{p}" style="font-weight:600;text-decoration:none">{e(d)}</a> ({e(c)})</p>' for p, d, c in PHONES)}<p style="margin:.2rem 0"><a href="mailto:{EMAIL}">{EMAIL}</a></p></div></aside>
</div></section>'''
    page("GetQuote", "Get a Quote", "Fill in the details below and we'll provide you with a competitive quote.", body, keywords="quote price request freight rate", featured=True, og_image="customs")


def build_track():
    body = page_hero("Track Your Order", "Enter your tracking number to get real-time updates on your shipment.", "containers", "Shipping containers", [("Home", "/"), ("Track Order", None)])
    body += f'''<section class="section"><div class="wrap">
  <form id="track-form" class="track-box" role="search" novalidate><label class="sr-only" for="t-num">Tracking number</label><input id="t-num" name="tracking" placeholder="Enter tracking number..." required><button class="btn" type="submit">{icon("package")} Track</button></form>
  <div class="notice" id="track-result" hidden role="status"><b>Tracking In Progress</b>Please contact our support team at <a href="mailto:{EMAIL}">{EMAIL}</a> or call <a href="tel:+19179305172">+1 917-930-5172</a> for real-time tracking updates.</div>
</div></section>'''
    page("TrackOrder", "Track Order", "Enter your tracking number to get real-time updates on your shipment.", body, keywords="track tracking shipment order", featured=True)


def build_404(routes):
    canon = {}
    for r in routes:
        if not r:
            continue
        canon[r.lower()] = "/" + r
        kebab = re.sub(r"(?<!^)(?=[A-Z])", "-", r.split("/")[-1]).lower()
        if "/" not in r:
            canon[kebab] = "/" + r
    canon["home"] = "/"
    body = f'''<section class="page-hero plain"><div class="wrap"><span class="label">Error 404</span><h1>Page Not Found</h1><p>The page you are looking for doesn't exist or has been moved.</p>
<div class="btn-row" style="margin-top:2rem"><a class="btn" href="{u("/")}">Go Home</a><a class="btn ghost" href="{u("/Services")}">Our Services</a></div></div></section>'''
    doc = page("__404", "Page Not Found", "Page not found", body)
    search_index.pop(); written.pop()
    shutil.rmtree(os.path.join(OUT, "__404"))
    fix = f'''<script>(function(){{var m={json.dumps(canon)};var b="{BASE}";var p=location.pathname;if(b&&p.indexOf(b)===0)p=p.slice(b.length);p=p.replace(/^\\/+|\\/+$/g,"").toLowerCase();if(m[p]&&m[p]!=="/"+p)location.replace(b+m[p]+location.search+location.hash);}})();</script>'''
    doc = doc.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">\n' + fix, 1)
    with open(os.path.join(OUT, "404.html"), "w", encoding="utf-8") as fh:
        fh.write(doc)


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    for sub in ("css", "js", "fonts", "img", "documents"):
        shutil.copytree(os.path.join(HERE, "static", sub), os.path.join(OUT, sub))
    build_services()  # first: fills the short service descriptions used on cards
    build_home()
    for r, t, p, _ in ALL_SVC:
        build_service(r, t, p)
    build_company(); build_coo(); build_network(); build_testimonials()
    build_blog(); build_documents(); build_accessibility()
    build_contact(); build_quote(); build_track()
    build_404(written + ["Home"])
    with open(os.path.join(OUT, "search-index.json"), "w") as fh:
        json.dump(search_index, fh, separators=(",", ":"))
    urls = "".join(f"<url><loc>{DOMAIN}/{r}</loc></url>" for r in written)
    with open(os.path.join(OUT, "sitemap.xml"), "w") as fh:
        fh.write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    with open(os.path.join(OUT, "robots.txt"), "w") as fh:
        fh.write(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    print(f"Built {len(written)} pages into {OUT}")


if __name__ == "__main__":
    main()
