#!/usr/bin/env python3
"""Build the static TransContinental site from rendered page snapshots.

Usage: python3 -I build.py <capture_dir> <out_dir>

Each snapshot in <capture_dir> is the rendered HTML of one live page of
https://transcontinental-int.com (a Base44 app). The build keeps each page's
markup and text as rendered, strips the Base44 runtime, points every image and
PDF at a self-hosted copy, and adds /assets/site.js for the parts that were
interactive (menus, search, cookie notice, accessibility panel, Home slider and
tabs, quote steps, forms). Text that the live site only shows after a click
(other Home tabs, hero slides, quote steps 2-3, cookie policy details, search
index) is read from the original compiled bundle (app.js) so it stays word for
word the same.
"""
import copy, html, json, re, sys
from pathlib import Path
from bs4 import BeautifulSoup, Comment, NavigableString

sys.path.insert(0, str(Path(__file__).parent))
from jslit import Parser, literal_after, to_html, to_json  # noqa: E402

SRC = Path(sys.argv[1])
OUT = Path(sys.argv[2])
ORIGIN = "https://transcontinental-int.com"
MAIL = "tcl@transcontinental-int.com"
BUNDLE = (SRC / "app.js").read_text(encoding="utf-8")

# snapshot stem -> route (Root is "/", Home is "/Home"; both exist live)
STEMS = ["Accessibility", "AirFreight", "Blog", "CEOMessage", "CarbonNeutral", "Company", "Contact",
         "CookiesPolicy", "CustomsClearance", "DocumentAML", "DocumentAudit2023", "DocumentAudit2024",
         "DocumentAudit2025", "DocumentCompliance", "DocumentProhibited", "DocumentRisk", "DocumentSanctions",
         "Documents", "DomesticShipping", "FourPL", "GetQuote", "GlobalNetwork", "Home", "MetalsTrading",
         "PrivacyPolicy", "ProjectLogistics", "RailFreight", "RoadFreight", "SeaFreight", "Services",
         "TermsConditions", "Testimonials", "TrackOrder", "Warehousing", "WoodTrading"]
PAGES = {"Root": "/"}
PAGES.update({s: "/" + s for s in STEMS})
PAGES["BlogPostPage"] = "/BlogPostPage"  # built from BlogPostPage + BlogPostPage__id-s1..s9

ASSETS = {}  # local path -> source URL (written to assets-manifest.json)
FAVICON = "/images/favicon.png"
FAVICON_SRC = ("https://qtrypzzcjebvfcihiynt.supabase.co/storage/v1/object/public/base44-prod/public/"
               "6999ba31bb554c0d4cf500cc/e38757829_Screenshot2026-02-24at50143PM.png")
ASSETS[FAVICON] = FAVICON_SRC

NI = literal_after(BUNDLE, "const Ni=")
TL = literal_after(BUNDLE, "const tl=")
S7 = to_json(literal_after(BUNDLE, "const s7="))
CV = to_json(literal_after(BUNDLE, "cV="))
Q1 = to_json(literal_after(BUNDLE, "const Q1="))
DF = literal_after(BUNDLE, "DF=")


def cookie_details_html():
    i = BUNDLE.index("function u7(")
    k = BUNDLE.index('c.jsxs("div",{className:"text-xs text-gray-400 leading-relaxed bg-white/5', i)
    return to_html(Parser(BUNDLE, k + len("c.jsxs")).element())


def local_image(url):
    u = html.unescape(url)
    m = re.match(r"https://images\.unsplash\.com/(photo-[0-9a-zA-Z-]+)\?w=(\d+)", u)
    if m:
        path = f"/images/photos/{m.group(1)}.jpg"
        w = int(m.group(2))
        prev = ASSETS.get(path)
        prev_w = int(re.search(r"w=(\d+)", prev).group(1)) if prev else 0
        if w > prev_w:
            ASSETS[path] = f"https://images.unsplash.com/{m.group(1)}?w={w}&q=80"
        return path
    m = re.match(r"https://media\.base44\.com/images/public/[0-9a-f]+/[0-9a-f]+_(.+)$", u)
    if m:
        path = "/images/" + m.group(1)
        ASSETS[path] = u
        return path
    if "e38757829_Screenshot2026-02-24at50143PM.png" in u:
        return FAVICON
    return url


def local_doc(url):
    u = html.unescape(url)
    m = re.match(r"https://media\.base44\.com/files/public/[0-9a-f]+/[0-9a-f]+_(.+\.pdf)$", u)
    if m:
        path = "/documents/" + m.group(1)
        ASSETS[path] = u
        return path
    return url


def local_href(href):
    h = local_doc(href)
    if h != href:
        return h
    if href.startswith(ORIGIN):
        return href[len(ORIGIN):] or "/"
    return href


def clean_style(tag):
    st = tag.get("style")
    if not st:
        return
    decls = [d.strip() for d in st.split(";") if d.strip()]
    keep = [d for d in decls if not re.match(r"(opacity|transform)\s*:", d)]
    if keep:
        tag["style"] = "; ".join(keep) + ";"
    else:
        del tag["style"]


def frag(soup, markup):
    """Parse an HTML fragment into tags owned by `soup`."""
    f = BeautifulSoup(f"<div>{markup}</div>", "lxml").div
    out = []
    for ch in list(f.contents):
        out.append(ch.extract())
    return out


def page_of(route):
    return "Home" if route in ("/", "/Home") else route.strip("/")


# ---------------------------------------------------------------- header
def build_nav(soup, root, route):
    k = page_of(route)
    nav = root.find("nav")
    bar = nav.find("div", class_="lg:flex", recursive=True)
    # desktop items
    for wrap in bar.find_all("div", class_="relative", recursive=False):
        a = wrap.find(["a", "button"], recursive=False)
        label = a.get_text(strip=True)
        item = next((x for x in Q1 if x["label"] == label), None)
        if not item or not item.get("children"):
            continue
        wrap["data-dropdown"] = label
        if a.name == "button":
            a["type"] = "button"
            a["aria-haspopup"] = "true"
            a["aria-expanded"] = "false"
        rows = []
        for ch in item["children"]:
            if ch.get("divider"):
                rows.append('<div class="px-4 py-1.5 text-[10px] font-bold text-gray-500 uppercase tracking-widest '
                            'border-t border-gray-700/50 mt-1">%s</div>' % html.escape(ch["label"].replace("─", "").strip()))
            else:
                cls = ("text-cyan-400 bg-white/5" if k == ch["page"]
                       else "text-gray-300 hover:text-cyan-400 hover:bg-white/5")
                rows.append(f'<a class="block px-4 py-2.5 text-sm transition-colors {cls}" href="/{ch["page"]}">'
                            f'{html.escape(ch["label"])}</a>')
        menu = ('<div class="absolute top-full left-0 mt-0 w-56 bg-[#1a2540] border border-gray-700/50 rounded-xl '
                f'shadow-2xl overflow-hidden py-1.5 z-10" data-dropdown-menu hidden>{"".join(rows)}</div>')
        for n in frag(soup, menu):
            wrap.append(n)
    # search, login, mobile toggle
    for b in nav.find_all("button"):
        t = b.get_text(strip=True)
        if b.get("title") == "Search":
            b["data-search-toggle"] = ""
            b["type"] = "button"
        elif t == "Login / Sign Up":
            # Base44 account login: no static equivalent (see MIGRATION.md)
            b.find_parent("div", class_="lg:flex").decompose()
        elif "lg:hidden" in (b.get("class") or []):
            b["data-mobile-toggle"] = ""
            b["type"] = "button"
            b["aria-label"] = "Open menu"
            b["aria-expanded"] = "false"
    # mobile menu, same markup as the original app
    act = lambda R: R["page"] == k or any(c.get("page") == k for c in R.get("children", []))  # noqa: E731
    rows = []
    for R in Q1:
        if R.get("page"):
            cls = "text-cyan-400 bg-cyan-400/10" if act(R) else "text-gray-300 hover:text-white hover:bg-white/5"
            head = f'<a class="block px-4 py-3 rounded-lg text-sm font-medium {cls}" href="/{R["page"]}">{html.escape(R["label"])}</a>'
        else:
            head = f'<div class="px-4 py-2 text-xs font-bold text-gray-500 uppercase tracking-widest mt-3">{html.escape(R["label"])}</div>'
        sub = ""
        if R.get("children"):
            sub = '<div class="ml-4 space-y-1 mt-1">' + "".join(
                f'<a class="block px-4 py-2 rounded-lg text-sm text-gray-400 hover:text-cyan-400 hover:bg-white/5" '
                f'href="/{c["page"]}">{html.escape(c["label"])}</a>' for c in R["children"] if not c.get("divider")) + "</div>"
        rows.append(f"<div>{head}{sub}</div>")
    mm = ('<div class="lg:hidden bg-[#111827] border-t border-gray-800 overflow-auto max-h-[80vh]" data-mobile-menu hidden>'
          f'<div class="px-4 py-4 space-y-1">{"".join(rows)}</div></div>')
    for n in frag(soup, mm):
        nav.append(n)


# ---------------------------------------------------------------- fixed widgets
def build_widgets(soup, root):
    shell = root.find("div", class_="min-h-screen")
    for d in shell.find_all("div", recursive=False):
        cls = " ".join(d.get("class") or [])
        if "z-[200]" in cls and "Cookie Policy" in d.get_text():
            d["data-cookie-banner"] = ""
            d["hidden"] = ""
            for b in d.find_all("button"):
                t = b.get_text(strip=True)
                b["type"] = "button"
                if t == "Accept All Cookies":
                    b["data-cookie-choice"] = "accepted"
                elif t in ("Decline Non-Essential", ""):
                    b["data-cookie-choice"] = "declined"
                    if not t:
                        b["aria-label"] = "Close"
                elif t == "Read full cookie policy":
                    b["data-cookie-more"] = ""
                    b["aria-expanded"] = "false"
                    chev_up = ('<svg class="lucide lucide-chevron-up w-3 h-3" xmlns="http://www.w3.org/2000/svg" width="24" height="24" '
                               'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
                               'stroke-linejoin="round"><path d="m18 15-6-6-6 6"></path></svg>')
                    for sv in b.find_all("svg"):
                        sv["data-when"] = "closed"
                    for n in frag(soup, chev_up.replace("<svg ", '<svg data-when="open" hidden ')):
                        b.insert(0, n)
                    for s in b.find_all(string=True):
                        if s.strip() == "Read full cookie policy":
                            sp = soup.new_tag("span", attrs={"data-cookie-more-label": ""})
                            sp.string = "Read full cookie policy"
                            s.replace_with(sp)
                    det = f'<div class="overflow-hidden" data-cookie-details hidden>{cookie_details_html()}</div>'
                    for n in reversed(frag(soup, det)):
                        b.insert_after(n)
        elif d.find("button", class_="tc-fab"):
            # The Base44 AI chat assistant cannot run on a static site: link to Contact.
            b = d.find("button", class_="tc-fab")
            a = soup.new_tag("a", href="/Contact", attrs={"class": "tc-fab", "aria-label": "Open AI Assistant",
                                                         "title": "Contact us", "style": b.get("style", "")})
            for ch in list(b.contents):
                a.append(ch)
            b.replace_with(a)
    btn = shell.find("button", attrs={"aria-label": "Accessibility settings"}, recursive=False)
    if btn:
        btn["data-a11y-toggle"] = ""
        btn["type"] = "button"
        btn["aria-expanded"] = "false"


# ---------------------------------------------------------------- page specific
def build_home(soup, main):
    hero = main.find("div", class_="h-[90vh]")
    imgwrap = hero.find("div", recursive=False)
    textwrap = hero.find("h1").parent
    dots = hero.find("div", class_="mt-10", string=None)
    dots = [d for d in hero.find_all("div") if d.find("button") and "gap-2" in (d.get("class") or [])][0]
    imgwrap["data-hero-slide"] = "0"
    textwrap["data-hero-text"] = "0"
    prev_i, prev_t = imgwrap, textwrap
    for i, sl in enumerate(TL[1:], start=1):
        ni = copy.copy(imgwrap)
        ni["data-hero-slide"] = str(i)
        ni["hidden"] = ""
        ni.img["src"] = local_image(sl["image"])
        prev_i.insert_after(ni)
        prev_i = ni
        nt = copy.copy(textwrap)
        nt["data-hero-text"] = str(i)
        nt["hidden"] = ""
        nt.h1.string = sl["title"]
        nt.p.string = sl["subtitle"]
        prev_t.insert_after(nt)
        prev_t = nt
    for i, b in enumerate(dots.find_all("button")):
        b["data-hero-dot"] = str(i)
        b["type"] = "button"
        b["aria-label"] = f"Slide {i + 1}"
    # service tabs
    sec = main.find("section")
    tabs = sec.find("div", class_="flex-wrap").find_all("button", recursive=False)
    panel = sec.find("div", class_="md:grid-cols-2")
    for i, b in enumerate(tabs):
        b["data-tab"] = str(i)
        b["type"] = "button"
    panel["data-tab-panel"] = "0"
    prev = panel
    for i, t in enumerate(NI[1:], start=1):
        p = copy.copy(panel)
        p["data-tab-panel"] = str(i)
        p["hidden"] = ""
        p.img["src"] = local_image(t["fallback"])
        p.img["alt"] = t["label"]
        p.h3.string = t["title"]
        p.find("p").string = t["desc"]
        a = p.find("a")
        a["href"] = "/" + t["page"]
        a.string = "Learn more about " + t["label"] + " →"
        prev.insert_after(p)
        prev = p
    # check the captured first panel matches the bundle
    assert panel.h3.get_text() == NI[0]["title"], "Home tab 1 text differs from bundle"


def field_html(label, ctrl):
    return ('<div><label class="text-xs font-medium text-gray-500 uppercase tracking-wider mb-1.5 block">'
            f'{label}</label>{ctrl}</div>')


def build_getquote(soup, main):
    form = main.find("form")
    step1 = form.find("div", recursive=False)
    inp = step1.find("input")
    icls = " ".join(inp["class"])
    tcls = icls.replace("flex h-9 w-full", "flex w-full").replace("py-1", "py-2").replace(
        " transition-colors file:border-0 file:bg-transparent file:text-sm file:font-medium file:text-foreground", "")
    nxt = step1.find("button")
    ncls = " ".join(nxt["class"])
    svg_next = str(nxt.find("svg")) if nxt.find("svg") else ""
    bcls = ("inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-medium transition-colors "
            "focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:pointer-events-none "
            "disabled:opacity-50 border border-input bg-background shadow-sm hover:bg-accent hover:text-accent-foreground "
            "h-9 px-4 py-2 gap-2")
    back_svg = ('<svg class="lucide lucide-arrow-left w-4 h-4" xmlns="http://www.w3.org/2000/svg" width="24" height="24" '
                'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
                'stroke-linejoin="round"><path d="m12 19-7-7 7-7"></path><path d="M19 12H5"></path></svg>')
    nxt["data-step-go"] = "2"
    step1["data-step"] = "1"
    opts = "".join(f'<option value="{o["value"]}">{html.escape(o["label"])}</option>' for o in CV)
    sel = (f'<select name="Service Type" required class="{icls}">'
           f'<option value="">Select a service</option>{opts}</select>')
    step2 = (
        '<div class="space-y-5" data-step="2" hidden><h3 class="text-xl font-bold text-gray-900 mb-4">Shipment Details</h3>'
        + field_html("Service Type *", sel)
        + '<div class="grid sm:grid-cols-2 gap-4">'
        + field_html("Origin", f'<input class="{icls}" placeholder="City / Port" value="">')
        + field_html("Destination", f'<input class="{icls}" placeholder="City / Port" value="">') + "</div>"
        + field_html("Cargo Description", f'<textarea class="{tcls} min-h-[100px]" placeholder="Describe your cargo..."></textarea>')
        + f'<div class="flex justify-between pt-4"><button type="button" class="{bcls}" data-step-go="1">{back_svg} Back</button>'
        + f'<button type="button" class="{ncls}" data-step-go="3">Next Step {svg_next}</button></div></div>')
    step3 = (
        '<div class="space-y-5" data-step="3" hidden><h3 class="text-xl font-bold text-gray-900 mb-4">Additional Details</h3>'
        '<div class="grid sm:grid-cols-2 gap-4">'
        + field_html("Weight (kg)", f'<input class="{icls}" type="number" placeholder="Approximate weight" value="">')
        + field_html("Dimensions", f'<input class="{icls}" placeholder="L x W x H (cm)" value="">') + "</div>"
        + field_html("Additional Notes", f'<textarea class="{tcls} min-h-[100px]" placeholder="Any special requirements..."></textarea>')
        + VERIFY_HTML
        + f'<div class="flex justify-between pt-4"><button type="button" class="{bcls}" data-step-go="2">{back_svg} Back</button>'
        + f'<button type="submit" class="{ncls.replace("gap-2", "gap-2")}" disabled data-needs-verify>Submit Quote Request</button></div></div>')
    for n in frag(soup, step2 + step3):
        form.append(n)
    # step dots
    dotrow = main.find("div", class_="justify-center")
    for i, d in enumerate(dotrow.find_all("div", recursive=False)):
        if d.get_text(strip=True):
            d["data-step-dot"] = d.get_text(strip=True)
        else:
            d["data-step-line"] = str((i + 1) // 2)
    h1 = main.find("h1")
    h1["data-step-title"] = ""
    # thank-you state (shown after the email is opened)
    done = ('<div data-quote-done hidden class="py-24 text-center max-w-xl mx-auto px-4">'
            '<div class="inline-block"><svg class="lucide lucide-circle-check-big w-20 h-20 text-green-500 mx-auto" '
            'xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21.801 10A10 10 0 1 1 17 3.335"></path>'
            '<path d="m9 11 3 3L22 4"></path></svg></div>'
            '<h2 class="text-3xl font-bold text-gray-900 mt-6">Thank You!</h2>'
            '<p class="text-gray-500 mt-4 text-lg">We\'ve received your quote request and will get back to you as soon as possible with an approximate price.</p>'
            f'<button type="button" class="{bcls} mt-8" data-quote-again>Submit Another Quote</button></div>')
    sec = form.find_parent("section")
    for n in frag(soup, done):
        sec.insert_after(n)


VERIFY_HTML = (
    '<div class="rounded-xl border border-gray-200 bg-gray-50 p-4" data-verify><div class="flex items-center justify-between mb-3">'
    '<div class="flex items-center gap-2"><svg data-verify-icon class="lucide lucide-shield-check w-4 h-4 text-gray-400" '
    'xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01'
    'C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z">'
    '</path><path d="m9 12 2 2 4-4"></path></svg><span class="text-xs font-semibold text-gray-500 uppercase tracking-wider">'
    'Verification</span></div><button type="button" data-verify-reset class="p-1.5 rounded-lg border border-gray-200 bg-white '
    'hover:bg-gray-100 transition-colors text-gray-400 hover:text-gray-600" title="Reset"><svg class="lucide lucide-refresh-cw '
    'w-3.5 h-3.5" xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 0 1 9-9 9.75 '
    '9.75 0 0 1 6.74 2.74L21 8"></path><path d="M21 3v5h-5"></path><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16">'
    '</path><path d="M8 16H3v5"></path></svg></button><span data-verify-ok hidden class="text-xs font-medium text-green-600 '
    'bg-green-50 border border-green-200 px-2 py-0.5 rounded-full">✓ Verified</span></div>'
    '<div data-verify-track class="rounded-full border border-gray-200 bg-white shadow-inner overflow-hidden mx-auto" '
    'style="width: 260px; height: 44px; position: relative; user-select: none;">'
    '<div data-verify-fill style="position: absolute; left: 0px; top: 0px; bottom: 0px; width: 22px; background: linear-gradient(90deg, rgb(6, 182, 212), rgb(14, 165, 233)); transition: width 0.3s; border-radius: inherit;"></div>'
    '<div style="position: absolute; inset: 0px; display: flex; align-items: center; justify-content: center; pointer-events: none;">'
    '<span data-verify-label style="font-size: 12px; font-weight: 600; letter-spacing: 0.04em; color: rgb(148, 163, 184); transition: color 0.2s;">Slide to verify →</span></div>'
    '<div data-verify-knob role="slider" tabindex="0" aria-label="Slide to verify" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" '
    'style="position: absolute; left: 0px; top: 0px; width: 44px; height: 44px; background: white; border-radius: 50%; box-shadow: rgba(0, 0, 0, 0.15) 0px 2px 8px; cursor: grab; display: flex; align-items: center; justify-content: center; border: 2px solid rgb(226, 232, 240); transition: left 0.3s, background 0.3s, box-shadow 0.2s; z-index: 2; touch-action: none;">'
    '<svg fill="none" height="16" stroke="#94a3b8" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" viewBox="0 0 24 24" width="16"><polyline points="9 18 15 12 9 6"></polyline></svg></div></div>'
    '<p class="text-xs text-gray-400 mt-2 text-center">Drag the slider to the right to continue</p></div>')


def build_trackorder(soup, main):
    form = main.find("form")
    form["data-track-form"] = ""
    res = (f'<div data-track-result hidden class="mt-12 text-center p-12 bg-gray-50 rounded-2xl border border-gray-200">'
           '<svg class="lucide lucide-package w-16 h-16 text-gray-300 mx-auto mb-4" xmlns="http://www.w3.org/2000/svg" '
           'width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
           'stroke-linecap="round" stroke-linejoin="round"><path d="M11 21.73a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73z"></path>'
           '<path d="M12 22V12"></path><path d="m3.3 7 7.703 4.734a2 2 0 0 0 1.994 0L20.7 7"></path><path d="m7.5 4.27 9 5.15"></path></svg>'
           '<h3 class="text-lg font-bold text-gray-900">Tracking In Progress</h3>'
           f'<p class="text-gray-500 mt-2 text-sm">Please contact our support team at <a href="mailto:{MAIL}" '
           f'class="text-cyan-500 hover:underline">{MAIL}</a> or call <a href="tel:+19179305172" '
           'class="text-cyan-500 hover:underline">+1 917-930-5172</a> for real-time tracking updates.</p></div>')
    for n in frag(soup, res):
        form.insert_after(n)
    inp = form.find("input")
    inp["name"] = "tracking"
    inp["aria-label"] = "Tracking number"


def build_blog(soup, main):
    ids = {p["title"]: p["id"] for p in DF}
    for card in main.select("div.cursor-pointer"):
        t = card.find(["h2", "h3"])
        pid = ids.get(t.get_text(strip=True)) if t else None
        if pid:
            card["data-href"] = f"/BlogPostPage?id={pid}"
            card["role"] = "link"
            card["tabindex"] = "0"


def wire_forms(soup, main, route):
    for f in main.find_all("form"):
        if f.has_attr("data-track-form"):
            continue
        f["data-mail-form"] = page_of(route)
        f["action"] = f"mailto:{MAIL}"
        f["method"] = "post"
        f["enctype"] = "text/plain"
        n = 0
        for lab in f.find_all("label"):
            field = lab.find_next(["input", "textarea", "select"])
            if not field or field.find_parent("form") is not f:
                continue
            n += 1
            name = re.sub(r"[^A-Za-z0-9()]+", " ", lab.get_text(" ", strip=True)).replace("*", "").strip() or f"field{n}"
            fid = f"f-{page_of(route).lower()}-{re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')}"
            field["id"] = fid
            field["name"] = name
            lab["for"] = fid
        # existing Base44 slide-to-verify widget (Contact) -> our static version
        for v in f.find_all("div", class_="rounded-xl"):
            if v.find(string=re.compile("Verification")) and not v.has_attr("data-verify"):
                for nn in frag(soup, VERIFY_HTML):
                    v.replace_with(nn)
                break
        for b in f.find_all("button"):
            if b.get("type") == "submit" or b.get_text(strip=True) in ("Send Message",):
                b["type"] = "submit"


def build_document(soup, main):
    for a in main.find_all("a"):
        if a.get("href", "").startswith("/documents/"):
            if "Download" in a.get_text():
                a["download"] = ""


# ---------------------------------------------------------------- main page builder
def head_html(title, desc, canonical):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<link rel="canonical" href="{canonical}">
<link rel="icon" type="image/png" href="{FAVICON}">
<meta property="og:title" content="Transcontinental">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:image" content="{ORIGIN}{FAVICON}">
<meta property="og:url" content="{ORIGIN}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Transcontinental">
<meta name="twitter:title" content="Transcontinental">
<meta name="twitter:description" content="{html.escape(desc, quote=True)}">
<meta name="twitter:image" content="{ORIGIN}{FAVICON}">
<meta name="twitter:card" content="summary_large_image">
<meta name="apple-mobile-web-app-title" content="Transcontinental">
<script type="application/ld+json">{{"@context": "https://schema.org", "@type": "WebSite", "name": "Transcontinental", "url": "{ORIGIN}"}}</script>
<script type="application/ld+json">{{"@context": "https://schema.org", "@type": "Organization", "name": "Transcontinental", "url": "{ORIGIN}", "logo": "{ORIGIN}{FAVICON}"}}</script>
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/extras.css">
<script src="/assets/search-index.js" defer></script>
<script src="/assets/site.js" defer></script>
</head>
<body>
"""


def clean_root(soup, root):
    for t in root.find_all(["script", "style", "noscript"]):
        t.decompose()
    for c in root.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()
    # iframes flattened by the snapshot: maps and PDFs come back as real iframes
    for d in root.find_all(attrs={"data-original-tag": "iframe"}):
        if d.parent is None or d.find_parent(attrs={"data-original-tag": "iframe"}):
            continue
        src = d.get("src", "")
        title = d.get("title", "")
        if "google.com/maps/embed" in src or (title == "Office Location"):
            src = MAP_SRC
        elif "media.base44.com/files/" in src:
            src = local_doc(src)
        else:
            d.decompose()
            continue
        ifr = soup.new_tag("iframe")
        for k_, v_ in d.attrs.items():
            if k_ in ("data-original-tag",):
                continue
            ifr[k_] = v_
        ifr["src"] = src
        d.replace_with(ifr)
    for tag in root.find_all(True):
        clean_style(tag)
        if tag.name == "img" and tag.get("src"):
            tag["src"] = local_image(tag["src"])
            if not tag.has_attr("alt"):
                tag["alt"] = ""
        if tag.name == "a" and tag.get("href"):
            tag["href"] = local_href(tag["href"])
    # Base44 toast container
    for d in soup.find_all("div", class_=lambda c: c and "z-[100]" in c):
        if d.parent is not None and d.find_parent(id="root") is None:
            d.decompose()


MAP_SRC = ("https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3692.5!2d114.2239!3d22.3108!2m3!1f0!2f0!3f0!3m2!1i1024"
           "!2i768!4f13.1!3m3!1m2!1s0x34040150ded4aec9%3A0x1!2s23+Hing+Yip+St%2C+Kwun+Tong%2C+Hong+Kong!5e0!3m2!1sen!2s!4v1700000000001")


def load(stem):
    raw = (SRC / f"{stem}.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(raw, "lxml")
    return soup, soup.find(id="root")


def build_page(stem, route):
    soup, root = load(stem if stem != "BlogPostPage" else "BlogPostPage__id-s1")
    title = re.sub(r"\s+", " ", soup.title.get_text()).strip()
    if stem == "BlogPostPage":
        title = "Blog Post Page | Transcontinental"
    desc_tag = soup.find("meta", attrs={"name": "description"})
    desc = desc_tag["content"] if desc_tag else ""
    clean_root(soup, root)
    build_nav(soup, root, route)
    build_widgets(soup, root)
    main = root.find("main")
    if stem == "BlogPostPage":
        main.clear()
        variants = [("", "BlogPostPage")] + [(f"s{i}", f"BlogPostPage__id-s{i}") for i in range(1, 10)]
        for pid, vstem in variants:
            vs, vr = load(vstem)
            clean_root(vs, vr)
            vm = vr.find("main")
            box = soup.new_tag("div", attrs={"data-post": pid or "none"})
            if pid != "s1":
                box["hidden"] = ""
            for ch in list(vm.contents):
                box.append(ch)
            main.append(box)
    if stem in ("Root", "Home"):
        build_home(soup, main)
    elif stem == "GetQuote":
        build_getquote(soup, main)
    elif stem == "TrackOrder":
        build_trackorder(soup, main)
    elif stem == "Blog":
        build_blog(soup, main)
    elif stem.startswith("Document"):
        build_document(soup, main)
    elif stem == "Contact":
        f = main.find("form")
        bcls = ("inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-medium transition-colors "
                "border border-input bg-background shadow-sm hover:bg-accent hover:text-accent-foreground h-9 px-4 py-2 mt-6")
        done = ('<div data-contact-done hidden class="bg-green-50 border border-green-200 rounded-2xl p-12 text-center">'
                '<svg class="lucide lucide-circle-check-big w-16 h-16 text-green-500 mx-auto mb-4" xmlns="http://www.w3.org/2000/svg" '
                'width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
                'stroke-linecap="round" stroke-linejoin="round"><path d="M21.801 10A10 10 0 1 1 17 3.335"></path>'
                '<path d="m9 11 3 3L22 4"></path></svg><h3 class="text-2xl font-bold text-gray-900">Message Sent!</h3>'
                '<p class="text-gray-500 mt-2">We\'ll get back to you as soon as possible.</p>'
                f'<button type="button" class="{bcls}" data-contact-again>Send Another</button></div>')
        for n in frag(soup, done):
            f.insert_after(n)
    elif stem == "Accessibility":
        for b in main.find_all("button"):
            if "Accessibility" in b.get_text():
                b["data-a11y-open"] = ""
                b["type"] = "button"
    wire_forms(soup, main, route)
    for b in main.find_all("button"):
        if not b.get("type"):
            b["type"] = "button"
    canonical = ORIGIN + ("/" if route == "/" else route)
    out = head_html(title, desc, canonical) + str(root) + "\n</body>\n</html>\n"
    p = OUT / "index.html" if route == "/" else OUT / route.strip("/") / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(out, encoding="utf-8")
    return title


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    import shutil
    static = Path(__file__).resolve().parent.parent / "static"
    if static.exists():
        shutil.copytree(static, OUT, dirs_exist_ok=True)
    titles = {}
    for stem, route in PAGES.items():
        titles[route] = build_page(stem, route)
    (OUT / "assets-manifest.json").write_text(json.dumps(dict(sorted(ASSETS.items())), indent=2) + "\n")
    (OUT / "pages.json").write_text(json.dumps(titles, indent=2) + "\n")
    idx = [{"label": x["label"], "page": x["page"], "keywords": x["keywords"]} for x in S7]
    (OUT / "assets").mkdir(exist_ok=True)
    (OUT / "assets" / "search-index.js").write_text("window.TC_SEARCH=" + json.dumps(idx, ensure_ascii=False) + ";\n")
    print(f"built {len(titles)} pages, {len(ASSETS)} assets")


if __name__ == "__main__":
    main()
