/* TransContinental static site: re-creates the interactive parts of the
   original Base44 app (menus, search, cookie notice, accessibility panel,
   Home slider and tabs, quote steps, slide-to-verify, forms by email). */
(function () {
  "use strict";
  var B = document.documentElement.getAttribute("data-base") || "";
  var MAIL = "tcl@transcontinental-int.com";
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function swap(el, from, to) {
    from.split(" ").forEach(function (c) { if (c) el.classList.remove(c); });
    to.split(" ").forEach(function (c) { if (c) el.classList.add(c); });
  }
  function el(tag, attrs, kids) {
    var e = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      if (k === "style" && typeof attrs[k] === "object") Object.assign(e.style, attrs[k]);
      else if (k === "text") e.textContent = attrs[k];
      else if (k === "html") e.innerHTML = attrs[k];
      else if (k.slice(0, 2) === "on") e.addEventListener(k.slice(2), attrs[k]);
      else e.setAttribute(k, attrs[k]);
    });
    (kids || []).forEach(function (c) { if (c) e.appendChild(typeof c === "string" ? document.createTextNode(c) : c); });
    return e;
  }
  var ICON = {
    search: '<path d="m21 21-4.34-4.34"></path><circle cx="11" cy="11" r="8"></circle>',
    x: '<path d="M18 6 6 18"></path><path d="m6 6 12 12"></path>',
    menu: '<line x1="4" x2="20" y1="12" y2="12"></line><line x1="4" x2="20" y1="6" y2="6"></line><line x1="4" x2="20" y1="18" y2="18"></line>',
    eye: '<path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0"></path><circle cx="12" cy="12" r="3"></circle>',
    reset: '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"></path><path d="M3 3v5h5"></path>'
  };
  function svg(name, cls, style) {
    return '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-' +
      name + (cls ? " " + cls : "") + '"' + (style ? ' style="' + style + '"' : "") + ">" + ICON[name] + "</svg>";
  }

  // Broken images are hidden, as on the original site.
  document.addEventListener("error", function (e) {
    if (e.target && e.target.tagName === "IMG") e.target.setAttribute("data-broken", "true");
  }, true);

  function ready(fn) { if (document.readyState !== "loading") fn(); else document.addEventListener("DOMContentLoaded", fn); }

  ready(function () {
    // ------------------------------------------------ header
    var nav = $("nav");
    if (nav) {
      var onScroll = function () {
        if (window.scrollY > 20) swap(nav, "bg-[#111827]", "bg-[#0d1321]/98 backdrop-blur-md shadow-xl");
        else swap(nav, "bg-[#0d1321]/98 backdrop-blur-md shadow-xl", "bg-[#111827]");
      };
      window.addEventListener("scroll", onScroll, { passive: true });
      onScroll();
      // active underline
      var bar = $("div.lg\\:flex.relative", nav), act = bar && $('[data-active="true"]', bar), line = bar && $("div.absolute.bottom-0", bar);
      if (line) {
        var place = function () {
          if (!act) { line.style.opacity = "0"; return; }
          var a = bar.getBoundingClientRect(), b = act.getBoundingClientRect();
          line.style.left = (b.left - a.left) + "px"; line.style.width = b.width + "px"; line.style.opacity = "1";
        };
        place(); window.addEventListener("resize", place);
      }
    }
    $$("[data-dropdown]").forEach(function (w) {
      var menu = $("[data-dropdown-menu]", w), btn = w.querySelector("button"), t;
      function open() { clearTimeout(t); $$("[data-dropdown-menu]").forEach(function (m) { if (m !== menu) m.hidden = true; }); menu.hidden = false; if (btn) btn.setAttribute("aria-expanded", "true"); }
      function close() { t = setTimeout(function () { menu.hidden = true; if (btn) btn.setAttribute("aria-expanded", "false"); }, 100); }
      w.addEventListener("mouseenter", open);
      w.addEventListener("mouseleave", close);
      w.addEventListener("focusin", open);
      w.addEventListener("focusout", function (e) { if (!w.contains(e.relatedTarget)) close(); });
      if (btn) btn.addEventListener("click", function () { if (menu.hidden) open(); else { menu.hidden = true; btn.setAttribute("aria-expanded", "false"); } });
    });
    var mt = $("[data-mobile-toggle]"), mm = $("[data-mobile-menu]");
    if (mt && mm) mt.addEventListener("click", function () {
      mm.hidden = !mm.hidden;
      mt.setAttribute("aria-expanded", String(!mm.hidden));
      mt.innerHTML = svg(mm.hidden ? "menu" : "x", "w-6 h-6");
    });

    // ------------------------------------------------ search (same list as the original)
    var sb = $("[data-search-toggle]");
    if (sb) {
      var modal, input, list;
      var go = function (page) { location.href = B + "/" + page; };
      var results = function () {
        var q = input.value, n = q.trim().length > 1 ? (window.TC_SEARCH || []).filter(function (h) {
          return h.label.toLowerCase().indexOf(q.toLowerCase()) > -1 || h.keywords.toLowerCase().indexOf(q.toLowerCase()) > -1;
        }).slice(0, 8) : [];
        list.innerHTML = "";
        if (q.trim().length < 2) list.appendChild(el("div", { "class": "px-4 py-6 text-center text-sm text-gray-400", text: "Type at least 2 characters to search all pages and services" }));
        else if (!n.length) list.appendChild(el("div", { "class": "px-4 py-6 text-center text-sm text-gray-400", text: 'No results for "' + q + '"' }));
        else {
          var ul = el("ul", { "class": "py-2 max-h-80 overflow-y-auto" });
          n.forEach(function (h) {
            ul.appendChild(el("li", null, [el("button", { type: "button", "class": "w-full flex items-center gap-3 px-4 py-3 hover:bg-cyan-50 transition-colors text-left group", onclick: function () { go(h.page); } }, [
              el("div", { "class": "w-8 h-8 rounded-lg bg-cyan-50 group-hover:bg-cyan-100 flex items-center justify-center flex-shrink-0 transition-colors", html: svg("search", "w-3.5 h-3.5 text-cyan-500") }),
              el("div", null, [el("p", { "class": "text-sm font-medium text-gray-900", text: h.label })])])]));
          });
          list.appendChild(ul);
        }
        return n;
      };
      var close = function () { if (modal) { modal.remove(); modal = null; } };
      sb.addEventListener("click", function () {
        input = el("input", { placeholder: "Search pages, services, documents...", "class": "flex-1 text-sm outline-none text-gray-900 placeholder-gray-400", "aria-label": "Search" });
        list = el("div");
        var box = el("div", { "class": "relative w-full max-w-xl bg-white rounded-2xl shadow-2xl overflow-hidden", onclick: function (e) { e.stopPropagation(); } }, [
          el("div", { "class": "flex items-center gap-3 px-4 py-3.5 border-b border-gray-100" }, [
            el("span", { html: svg("search", "w-5 h-5 text-gray-400 flex-shrink-0") }), input,
            el("button", { type: "button", "class": "text-gray-400 hover:text-gray-600", "aria-label": "Close", html: svg("x", "w-4 h-4"), onclick: close })]),
          list,
          el("div", { "class": "px-4 py-2.5 border-t border-gray-100 bg-gray-50 text-xs text-gray-400 flex items-center gap-2" }, [
            el("kbd", { "class": "px-1.5 py-0.5 bg-white border border-gray-200 rounded text-xs", text: "↵" }), " to go",
            el("kbd", { "class": "px-1.5 py-0.5 bg-white border border-gray-200 rounded text-xs ml-2", text: "Esc" }), " to close"])]);
        modal = el("div", { "class": "fixed inset-0 z-[200] flex items-start justify-center pt-20 px-4", onclick: close }, [el("div", { "class": "absolute inset-0 bg-black/60 backdrop-blur-sm" }), box]);
        document.body.appendChild(modal);
        input.addEventListener("input", results);
        input.addEventListener("keydown", function (e) { if (e.key === "Enter") { var r = results(); if (r[0]) go(r[0].page); } });
        results();
        setTimeout(function () { input.focus(); }, 50);
      });
      window.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
    }

    // ------------------------------------------------ cookie notice
    var cb = $("[data-cookie-banner]");
    if (cb) {
      var stored = null;
      try { stored = localStorage.getItem("tc_cookie_consent"); } catch (e) { /* storage blocked */ }
      if (!stored) setTimeout(function () { cb.hidden = false; }, 1500);
      $$("[data-cookie-choice]", cb).forEach(function (b) {
        b.addEventListener("click", function () {
          try { localStorage.setItem("tc_cookie_consent", b.getAttribute("data-cookie-choice")); } catch (e) { /* ignore */ }
          cb.hidden = true;
        });
      });
      var more = $("[data-cookie-more]", cb), det = $("[data-cookie-details]", cb);
      if (more && det) more.addEventListener("click", function () {
        det.hidden = !det.hidden;
        more.setAttribute("aria-expanded", String(!det.hidden));
        $("[data-cookie-more-label]", more).textContent = det.hidden ? "Read full cookie policy" : "Hide details";
        $$("svg", more).forEach(function (s) { s.hidden = (s.getAttribute("data-when") === "open") === det.hidden; });
      });
    }

    // ------------------------------------------------ accessibility panel
    setupA11y();

    // ------------------------------------------------ Home hero slider
    var slides = $$("[data-hero-slide]");
    if (slides.length) {
      var texts = $$("[data-hero-text]"), dots = $$("[data-hero-dot]"), cur = 0, timer;
      var show = function (i) {
        cur = i;
        slides.forEach(function (s, j) { s.hidden = j !== i; });
        texts.forEach(function (s, j) { s.hidden = j !== i; });
        dots.forEach(function (d, j) { if (j === i) swap(d, "w-4 bg-white/30 hover:bg-white/50", "w-10 bg-cyan-400"); else swap(d, "w-10 bg-cyan-400", "w-4 bg-white/30 hover:bg-white/50"); });
      };
      var start = function () { clearInterval(timer); timer = setInterval(function () { show((cur + 1) % slides.length); }, 6000); };
      dots.forEach(function (d, j) { d.addEventListener("click", function () { show(j); start(); }); });
      start();
    }
    // Home service tabs
    var tabs = $$("[data-tab]");
    if (tabs.length) {
      var panels = $$("[data-tab-panel]");
      tabs.forEach(function (t, i) {
        t.addEventListener("click", function () {
          tabs.forEach(function (x, j) {
            if (j === i) swap(x, "bg-gray-100 text-gray-600 hover:bg-gray-200", "bg-[#111827] text-white shadow-lg");
            else swap(x, "bg-[#111827] text-white shadow-lg", "bg-gray-100 text-gray-600 hover:bg-gray-200");
          });
          panels.forEach(function (p, j) { p.hidden = j !== i; });
        });
      });
    }

    // ------------------------------------------------ slide to verify
    $$("[data-verify]").forEach(setupVerify);

    // ------------------------------------------------ Get a Quote steps
    var steps = $$("[data-step]");
    if (steps.length) {
      var h1 = $("[data-step-title]"), sub = h1 && h1.parentNode.querySelector("p");
      var setStep = function (n) {
        steps.forEach(function (s) { s.hidden = s.getAttribute("data-step") !== String(n); });
        if (h1) h1.textContent = "Get a Quote (Step " + n + "/3)";
        $$("[data-step-dot]").forEach(function (d) {
          if (+d.getAttribute("data-step-dot") <= n) swap(d, "bg-gray-100 text-gray-400", "bg-cyan-500 text-white");
          else swap(d, "bg-cyan-500 text-white", "bg-gray-100 text-gray-400");
        });
        $$("[data-step-line]").forEach(function (d) {
          if (+d.getAttribute("data-step-line") < n) swap(d, "bg-gray-200", "bg-cyan-500"); else swap(d, "bg-cyan-500", "bg-gray-200");
        });
        window.scrollTo(0, Math.min(window.scrollY, (h1 ? h1.getBoundingClientRect().top + window.scrollY : 0)));
      };
      $$("[data-step-go]").forEach(function (b) { b.addEventListener("click", function () { setStep(+b.getAttribute("data-step-go")); }); });
      var again = $("[data-quote-again]");
      if (again) again.addEventListener("click", function () {
        var f = steps[0].closest("form"); f.reset(); resetVerify(f);
        $("[data-quote-done]").hidden = true; f.closest("section").hidden = false;
        if (sub) sub.hidden = false;
        setStep(1);
      });
    }

    // ------------------------------------------------ forms open an email
    $$("form[data-mail-form]").forEach(function (f) {
      f.addEventListener("submit", function (e) {
        e.preventDefault();
        if (f.querySelector("[data-verify]") && !f.querySelector("[data-verify].is-verified")) return;
        var kind = f.getAttribute("data-mail-form"), lines = [], subject;
        $$("input[name], textarea[name], select[name]", f).forEach(function (x) {
          var v = x.tagName === "SELECT" && x.selectedIndex > 0 ? x.options[x.selectedIndex].text : x.value;
          if (v) lines.push(x.name + ": " + v);
        });
        if (kind === "GetQuote") subject = "Quote request";
        else { var s = f.querySelector('[name="Subject"]'); subject = (s && s.value) || "Website message"; }
        location.href = "mailto:" + MAIL + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(lines.join("\n"));
        if (kind === "GetQuote") {
          f.closest("section").hidden = true;
          $("[data-quote-done]").hidden = false;
          var h = $("[data-step-title]"); if (h) { h.textContent = "Quote Submitted"; var p = h.parentNode.querySelector("p"); if (p) p.hidden = true; }
          window.scrollTo(0, 0);
        } else if (kind === "Contact") {
          f.hidden = true; $("[data-contact-done]").hidden = false;
        }
      });
    });
    var ca = $("[data-contact-again]");
    if (ca) ca.addEventListener("click", function () {
      var f = $("form[data-mail-form]"); f.reset(); resetVerify(f); f.hidden = false; $("[data-contact-done]").hidden = true;
    });

    // ------------------------------------------------ Track order
    var tf = $("[data-track-form]");
    if (tf) tf.addEventListener("submit", function (e) { e.preventDefault(); $("[data-track-result]").hidden = false; });

    // ------------------------------------------------ Blog cards and posts
    $$("[data-href]").forEach(function (c) {
      var go = function () { location.href = c.getAttribute("data-href"); };
      c.addEventListener("click", go);
      c.addEventListener("keydown", function (e) { if (e.key === "Enter") go(); });
    });
    var posts = $$("[data-post]");
    if (posts.length) {
      var id = new URLSearchParams(location.search).get("id");
      var hit = posts.filter(function (p) { return p.getAttribute("data-post") === id; })[0] || posts.filter(function (p) { return p.getAttribute("data-post") === "none"; })[0];
      posts.forEach(function (p) { p.hidden = p !== hit; });
    }

    // ------------------------------------------------ footer year (the original showed the current year)
    $$("footer p").forEach(function (p) {
      if (/^© \d{4} /.test(p.textContent)) p.textContent = p.textContent.replace(/^© \d{4}/, "© " + new Date().getFullYear());
    });
  });

  // ================================================= slide to verify
  var W = 260, H = 44;
  var CHEV = '<svg fill="none" height="16" stroke="#94a3b8" stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" viewBox="0 0 24 24" width="16"><polyline points="9 18 15 12 9 6"></polyline></svg>';
  function setupVerify(box) {
    var fill = $("[data-verify-fill]", box), label = $("[data-verify-label]", box), knob = $("[data-verify-knob]", box);
    var max = W - H, x = 0, drag = false, sx = 0, s0 = 0, done = false;
    function draw(anim) {
      fill.style.transition = knob.style.transition = anim ? "" : "none";
      if (anim) { fill.style.transition = "width 0.3s ease"; knob.style.transition = "left 0.3s ease, background 0.3s ease, box-shadow 0.2s"; }
      fill.style.width = x + H / 2 + "px"; knob.style.left = x + "px";
      label.style.color = x / max > 0.4 ? "white" : "#94a3b8";
      knob.setAttribute("aria-valuenow", String(Math.round(x / max * 100)));
    }
    function finish() {
      done = true; x = max; draw(true);
      box.classList.add("is-verified");
      fill.style.background = "linear-gradient(90deg,#22c55e,#16a34a)";
      knob.style.background = "#16a34a"; knob.style.border = "none"; knob.style.cursor = "default";
      knob.innerHTML = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>';
      label.textContent = "Access granted";
      $("[data-verify-ok]", box).hidden = false; $("[data-verify-reset]", box).hidden = true;
      var ic = $("[data-verify-icon]", box); ic.classList.remove("text-gray-400"); ic.classList.add("text-green-500");
      var f = box.closest("form"); if (f) $$('[type="submit"]', f).forEach(function (b) { b.disabled = false; });
    }
    box._reset = function () {
      done = false; x = 0; box.classList.remove("is-verified");
      fill.style.background = "linear-gradient(90deg,#06b6d4,#0ea5e9)";
      knob.style.background = "white"; knob.style.border = "2px solid rgb(226, 232, 240)"; knob.style.cursor = "grab";
      knob.innerHTML = CHEV;
      label.textContent = "Slide to verify →";
      $("[data-verify-ok]", box).hidden = true; $("[data-verify-reset]", box).hidden = false;
      var ic = $("[data-verify-icon]", box); ic.classList.add("text-gray-400"); ic.classList.remove("text-green-500");
      var f = box.closest("form"); if (f) $$('[type="submit"]', f).forEach(function (b) { b.disabled = true; });
      draw(true);
    };
    knob.addEventListener("pointerdown", function (e) { if (done) return; knob.setPointerCapture(e.pointerId); drag = true; sx = e.clientX; s0 = x; knob.style.boxShadow = "0 4px 16px rgba(6,182,212,0.4)"; });
    knob.addEventListener("pointermove", function (e) { if (!drag || done) return; x = Math.min(max, Math.max(0, s0 + e.clientX - sx)); draw(false); if (x >= max - 4) { drag = false; finish(); } });
    var up = function () { if (!drag) return; drag = false; knob.style.boxShadow = "0 2px 8px rgba(0,0,0,0.15)"; if (!done) { x = 0; draw(true); } };
    knob.addEventListener("pointerup", up); knob.addEventListener("pointercancel", up);
    knob.addEventListener("keydown", function (e) { if (!done && (e.key === "ArrowRight" || e.key === "End")) { x = Math.min(max, x + (e.key === "End" ? max : 40)); draw(true); if (x >= max - 4) finish(); } });
    $("[data-verify-reset]", box).addEventListener("click", box._reset);
    var f = box.closest("form"); if (f) $$('[type="submit"]', f).forEach(function (b) { b.disabled = true; });
  }
  function resetVerify(f) { $$("[data-verify]", f).forEach(function (b) { if (b._reset) b._reset(); }); }

  // ================================================= accessibility panel (same options as the original)
  function setupA11y() {
    var D = { fontSize: 100, fontFamily: "default", bold: false, italic: false, underlineLinks: false, lineHeight: 1, letterSpacing: 0, wordSpacing: 0, highContrast: false, invertColors: false, darkMode: false, colorBlind: "none", grayscale: false, saturation: 100, highlightLinks: false, highlightFocus: false, readingMask: false, readingGuide: false, bigCursor: false, hideImages: false, stopAnimations: false, dyslexiaFont: false, textAlign: "default", muted: false, zoom: 100, pageStructure: false };
    var CB = { none: "", protanopia: "url(#protanopia)", deuteranopia: "url(#deuteranopia)", tritanopia: "url(#tritanopia)", achromatopsia: "grayscale(100%)" };
    var st;
    try { st = Object.assign({}, D, JSON.parse(localStorage.getItem("a11y_prefs_v2") || "{}")); } catch (e) { st = Object.assign({}, D); }
    function apply() {
      var t = document.documentElement, n = document.body, e = st;
      t.style.fontSize = e.fontSize !== 100 ? e.fontSize + "%" : "";
      n.style.fontFamily = e.dyslexiaFont ? "'Comic Sans MS', sans-serif" : (e.fontFamily !== "default" ? "'" + e.fontFamily + "', sans-serif" : "");
      n.style.fontWeight = e.bold ? "bold" : ""; n.style.fontStyle = e.italic ? "italic" : "";
      n.style.lineHeight = e.lineHeight !== 1 ? String(1.5 + e.lineHeight * 0.5) : "";
      n.style.letterSpacing = e.letterSpacing !== 0 ? e.letterSpacing + "px" : "";
      n.style.wordSpacing = e.wordSpacing !== 0 ? e.wordSpacing + "px" : "";
      n.style.textAlign = e.textAlign !== "default" ? e.textAlign : "";
      n.style.zoom = e.zoom !== 100 ? e.zoom + "%" : "";
      var r = [];
      if (e.grayscale) r.push("grayscale(100%)");
      if (e.invertColors) r.push("invert(100%)");
      if (e.saturation !== 100) r.push("saturate(" + e.saturation + "%)");
      if (e.colorBlind !== "none" && CB[e.colorBlind]) r.push(CB[e.colorBlind]);
      n.style.filter = r.join(" ");
      var map = { highContrast: "high-contrast-mode", darkMode: "dark-mode-a11y", highlightLinks: "highlight-links-mode", highlightFocus: "highlight-focus-mode", bigCursor: "big-cursor-mode", hideImages: "hide-images-mode", stopAnimations: "stop-animations-mode", underlineLinks: "underline-links-mode" };
      Object.keys(map).forEach(function (k) { n.classList.toggle(map[k], !!e[k]); });
      try { localStorage.setItem("a11y_prefs_v2", JSON.stringify(st)); } catch (x) { /* ignore */ }
    }
    apply();
    var btn = $("[data-a11y-toggle]"), panel = null;
    if (!btn) return;
    var H = { fontSize: "10px", fontWeight: "800", color: "#94a3b8", textTransform: "uppercase", letterSpacing: "0.08em", marginBottom: "8px" };
    function set(k, v) { st[k] = v; apply(); render(); }
    function tog(k) { set(k, !st[k]); }
    function chip(label, active, onclick, color) {
      color = color || "#06b6d4";
      return el("button", { type: "button", onclick: onclick, "aria-pressed": String(!!active), style: { padding: "7px 10px", borderRadius: "8px", fontSize: "11px", fontWeight: "600", cursor: "pointer", border: "1.5px solid " + (active ? color : "#e2e8f0"), background: active ? color + "18" : "white", color: active ? color : "#64748b", transition: "all 0.15s", textAlign: "left", lineHeight: "1.3" }, text: label });
    }
    function range(label, k, min, max, step, disp) {
      var inp = el("input", { type: "range", min: min, max: max, step: step, value: st[k], "aria-label": label, style: { width: "100%", accentColor: "#06b6d4", cursor: "pointer" } });
      inp.addEventListener("input", function () { set(k, Number(inp.value)); });
      return el("div", { style: { marginBottom: "10px" } }, [
        el("div", { style: { display: "flex", justifyContent: "space-between", marginBottom: "4px" } }, [
          el("span", { style: { fontSize: "11px", color: "#64748b", fontWeight: "600" }, text: label }),
          el("span", { style: { fontSize: "11px", color: "#0ea5e9", fontWeight: "700" }, text: disp })]), inp]);
    }
    function group(title, kids) { return el("div", null, [el("p", { style: H, text: title })].concat(kids)); }
    function grid(cols, kids, mb) { return el("div", { style: { display: "grid", gridTemplateColumns: cols, gap: cols.split(" ").length > 2 ? "5px" : "6px", marginBottom: mb || "0" } }, kids); }
    function render() {
      if (!panel) return;
      var top = panel.scrollTop;
      panel.innerHTML = "";
      var hb = { background: "rgba(255,255,255,0.1)", border: "none", cursor: "pointer", padding: "5px", borderRadius: "6px", display: "flex", color: "#94a3b8" };
      panel.appendChild(el("div", { style: { background: "linear-gradient(135deg,#0f172a,#1e3a5f)", padding: "14px 16px", display: "flex", alignItems: "center", justifyContent: "space-between", flexShrink: "0", borderRadius: "14px 0 0 0" } }, [
        el("div", { style: { display: "flex", alignItems: "center", gap: "8px" } }, [el("span", { html: svg("eye", "", "width:16px;height:16px;color:#22d3ee"), style: { display: "flex" } }), el("span", { style: { color: "white", fontSize: "14px", fontWeight: "700" }, text: "Accessibility" })]),
        el("div", { style: { display: "flex", gap: "6px" } }, [
          el("button", { type: "button", title: "Reset all", style: hb, html: svg("reset", "", "width:13px;height:13px"), onclick: function () { st = Object.assign({}, D); apply(); render(); } }),
          el("button", { type: "button", "aria-label": "Close", style: hb, html: svg("x", "", "width:13px;height:13px"), onclick: closeP })])]));
      var fam = el("select", { "aria-label": "Font Family", style: { width: "100%", padding: "7px 10px", borderRadius: "8px", border: "1.5px solid #e2e8f0", fontSize: "12px", color: "#1e293b", background: "white", cursor: "pointer" } },
        [el("option", { value: "default", text: "Default" })].concat(["Arial", "Georgia", "Verdana", "Tahoma", "Comic Sans MS", "Courier New"].map(function (f) { return el("option", { value: f, text: f }); })).concat([el("option", { value: "dyslexia", text: "Dyslexia Friendly" })]));
      fam.value = st.dyslexiaFont ? "dyslexia" : st.fontFamily;
      fam.addEventListener("change", function () { if (fam.value === "dyslexia") { st.dyslexiaFont = true; st.fontFamily = "default"; } else { st.dyslexiaFont = false; st.fontFamily = fam.value; } apply(); render(); });
      var body = el("div", { style: { padding: "14px 14px", display: "flex", flexDirection: "column", gap: "16px" } }, [
        group("Text & Display", [
          range("Font Size", "fontSize", 75, 175, 5, st.fontSize + "%"),
          range("Zoom", "zoom", 75, 150, 5, st.zoom + "%"),
          range("Line Height", "lineHeight", 0, 4, 1, ["Default", "1.5×", "2×", "2.5×", "3×"][st.lineHeight]),
          range("Letter Spacing", "letterSpacing", 0, 5, 1, st.letterSpacing === 0 ? "Default" : "+" + st.letterSpacing + "px"),
          range("Word Spacing", "wordSpacing", 0, 10, 1, st.wordSpacing === 0 ? "Default" : "+" + st.wordSpacing + "px")]),
        group("Font Family", [fam]),
        group("Text Alignment", [grid("1fr 1fr 1fr 1fr", ["default", "left", "center", "right"].map(function (f) {
          var a = st.textAlign === f;
          return el("button", { type: "button", onclick: function () { set("textAlign", f); }, style: { padding: "6px", borderRadius: "7px", fontSize: "11px", fontWeight: "600", cursor: "pointer", border: "1.5px solid " + (a ? "#06b6d4" : "#e2e8f0"), background: a ? "#06b6d418" : "white", color: a ? "#06b6d4" : "#64748b" }, text: f === "default" ? "Auto" : f.charAt(0).toUpperCase() + f.slice(1) });
        }))]),
        group("Text Style", [grid("1fr 1fr", [
          chip("Bold Text", st.bold, function () { tog("bold"); }), chip("Italic Text", st.italic, function () { tog("italic"); }),
          chip("Underline Links", st.underlineLinks, function () { tog("underlineLinks"); }), chip("Highlight Links", st.highlightLinks, function () { tog("highlightLinks"); }, "#f59e0b")])]),
        group("Color & Contrast", [grid("1fr 1fr", [
          chip("High Contrast", st.highContrast, function () { tog("highContrast"); }, "#6366f1"), chip("Dark Mode", st.darkMode, function () { tog("darkMode"); }, "#8b5cf6"),
          chip("Invert Colors", st.invertColors, function () { tog("invertColors"); }, "#ec4899"), chip("Grayscale", st.grayscale, function () { tog("grayscale"); }, "#64748b")], "8px"),
          range("Saturation", "saturation", 0, 200, 10, st.saturation + "%")]),
        group("Color Blind Mode", [el("div", { style: { display: "flex", flexDirection: "column", gap: "5px" } }, [["none", "None"], ["protanopia", "Protanopia"], ["deuteranopia", "Deuteranopia"], ["tritanopia", "Tritanopia"], ["achromatopsia", "Achromatopsia"]].map(function (o) {
          var a = st.colorBlind === o[0];
          return el("button", { type: "button", onclick: function () { set("colorBlind", o[0]); }, style: { padding: "7px 10px", borderRadius: "8px", fontSize: "11px", fontWeight: "600", cursor: "pointer", textAlign: "left", border: "1.5px solid " + (a ? "#06b6d4" : "#e2e8f0"), background: a ? "#06b6d418" : "white", color: a ? "#06b6d4" : "#64748b" }, text: o[1] });
        }))]),
        group("Navigation & Interaction", [grid("1fr 1fr", [
          chip("Big Cursor", st.bigCursor, function () { tog("bigCursor"); }, "#f97316"), chip("Focus Highlight", st.highlightFocus, function () { tog("highlightFocus"); }, "#f97316"),
          chip("Stop Animations", st.stopAnimations, function () { tog("stopAnimations"); }, "#64748b"), chip("Hide Images", st.hideImages, function () { tog("hideImages"); }, "#64748b")])])]);
      panel.appendChild(body);
      panel.appendChild(el("div", { style: { padding: "10px 14px 14px", borderTop: "1px solid #f1f5f9", marginTop: "auto", flexShrink: "0" } }, [
        el("button", { type: "button", onclick: function () { st = Object.assign({}, D); apply(); render(); }, style: { width: "100%", padding: "8px", borderRadius: "8px", fontSize: "12px", fontWeight: "600", cursor: "pointer", border: "1.5px solid #e2e8f0", background: "white", color: "#64748b", display: "flex", alignItems: "center", justifyContent: "center", gap: "6px" }, html: svg("reset", "", "width:12px;height:12px") + " Reset All Settings" })]));
      panel.scrollTop = top;
    }
    function openP() {
      if (panel) return;
      panel = el("div", { "class": "a11y-panel", role: "dialog", "aria-label": "Accessibility", style: { position: "fixed", top: "140px", right: "42px", zIndex: "99997", width: "300px", maxHeight: "calc(100vh - 170px)", background: "white", borderRadius: "14px 0 0 14px", boxShadow: "-8px 4px 40px rgba(0,0,0,0.18), 0 0 0 1px rgba(0,0,0,0.06)", overflowY: "auto", display: "flex", flexDirection: "column" } });
      btn.parentNode.insertBefore(panel, btn.nextSibling);
      btn.style.background = "#0f172a"; btn.setAttribute("aria-expanded", "true");
      render();
    }
    function closeP() {
      if (!panel) return;
      panel.remove(); panel = null;
      btn.style.background = "linear-gradient(135deg,#0ea5e9,#06b6d4)"; btn.setAttribute("aria-expanded", "false");
    }
    btn.addEventListener("click", function () { if (panel) closeP(); else openP(); });
    window.addEventListener("openAccessibility", openP);
    $$("[data-a11y-open]").forEach(function (b) { b.addEventListener("click", function () { window.dispatchEvent(new Event("openAccessibility")); }); });
  }
})();
