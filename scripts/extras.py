"""Write 404.html, sitemap.xml, robots.txt and .nojekyll into the built site.
The original app matched the first path segment to a page name without regard
to case (so /contact and /CONTACT both opened Contact). The 404 page repeats
that with a redirect, and also sends kebab-case addresses such as /air-freight
to the page they name. Anything else shows the original "Page Not Found" text.
Usage: python3 -I extras.py <site_dir>"""
import json, re, sys
from pathlib import Path
site = Path(sys.argv[1])
pages = json.loads((site / "pages.json").read_text())
routes = sorted(r for r in pages if r != "/")
home = (site / "index.html").read_text(encoding="utf-8")
start, end = home.index('<main class="flex-1">'), home.index("</main>") + 7
house = ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
         'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-house w-4 h-4">'
         '<path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"></path>'
         '<path d="M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path></svg>')
main404 = ('<main class="flex-1"><div class="min-h-[70vh] flex items-center justify-center bg-[#111827] px-4"><div class="text-center">'
           '<h1 class="text-[120px] md:text-[180px] font-black text-transparent bg-clip-text bg-gradient-to-br from-cyan-400 to-blue-600 leading-none">404</h1>'
           '<h2 class="text-2xl md:text-3xl font-bold text-white mt-4">Page Not Found</h2>'
           '<p class="text-gray-400 mt-3 max-w-md mx-auto">The page you are looking for doesn\'t exist. Return to the homepage to find what you\'re looking for.</p>'
           '<a class="inline-flex items-center gap-2 bg-cyan-500 hover:bg-cyan-400 text-white px-6 py-3 rounded-xl font-semibold mt-8 transition-all" href="/Home">'
           + house + ' Back to Home</a></div></div></main>')
redirect = ('<script>(function(){var r=%s;var B="";var p=location.pathname;'
            'var seg=(p.replace(/^\\/+/,"").split("/")[0]||"").toLowerCase().replace(/-/g,"");'
            'var m=r.filter(function(x){return x.slice(1).toLowerCase()===seg})[0];'
            'if(m){location.replace(B+m+location.search+location.hash)}})();</script>') % json.dumps(routes)
out = home[:start] + main404 + home[end:]
out = re.sub(r"<title>[^<]*</title>", "<title>Transcontinental</title>", out, count=1)
out = out.replace("</head>", redirect + '\n<meta name="robots" content="noindex">\n</head>', 1)
out = re.sub(r'<link rel="canonical"[^>]*>\n', "", out)
out = out.replace('data-active="true"', "")
(site / "404.html").write_text(out, encoding="utf-8")
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
sm += [f"  <url><loc>https://transcontinental-int.com{r}</loc></url>" for r in sorted(pages)]
sm.append("</urlset>")
(site / "sitemap.xml").write_text("\n".join(sm) + "\n")
(site / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://transcontinental-int.com/sitemap.xml\n")
(site / ".nojekyll").write_text("")
