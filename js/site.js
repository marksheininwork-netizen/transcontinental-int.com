/* Hosted-copy first visit terms. Policy receipt is browser-only; contact consent stays explicit. */
(function () {
  "use strict";
  var base = document.documentElement.getAttribute("data-base") || "/transcontinental-int.com";
  var key = "ww:transcontinental-int.com:site-terms";
  var version = "2026-12-24-v2";
  var route = location.pathname.slice(base.length).replace(/\/index\.html$/i,"/").replace(/\/+$/,"").toLowerCase();
  var policyRoute = ["/termsconditions", "/privacypolicy", "/cookiespolicy", "/accessibility"].indexOf(route) !== -1;
  function accepted() {
    try { if (localStorage.getItem(key) === version) return true; } catch (_) {}
    try { return sessionStorage.getItem(key) === version; } catch (_) { return false; }
  }
  function remember() {
    try { localStorage.setItem(key, version); return; } catch (_) {}
    try { sessionStorage.setItem(key, version); } catch (_) {}
  }
  var reset = document.querySelector("[data-copy-terms-reset]");
  if (reset) reset.addEventListener("click",function () {
    try { localStorage.removeItem(key); } catch (_) {}
    try { sessionStorage.removeItem(key); } catch (_) {}
    reset.textContent="Acceptance cleared";
    reset.disabled=true;
  });
  if (policyRoute || accepted()) return;
  var d = document.createElement("dialog");
  d.className = "copy-terms";
  d.setAttribute("aria-labelledby","copy-terms-title");
  d.setAttribute("aria-describedby","copy-terms-intro");
  d.innerHTML =
    '<div class="copy-terms-body">'+
    '<span class="label">TransContinental</span>'+
    '<h2 id="copy-terms-title" tabindex="-1">Before you continue</h2>'+
    '<p id="copy-terms-intro">Please review the website terms and privacy notice. Acceptance governs the use of this website and does not create a commodity purchase or sale contract.</p>'+
    '<p>Read the <a href="'+base+'/TermsConditions/#hosted-copy-terms" target="_blank" rel="noopener noreferrer">Terms &amp; Conditions</a> and <a href="'+base+'/PrivacyPolicy/#hosted-copy-privacy" target="_blank" rel="noopener noreferrer">Privacy Notice</a> (opens new tabs). Contact-form submissions are received and handled by Wholewren, the website operator. Accepting the site terms does not opt you in to marketing or optional data use.</p>'+
    '<div class="copy-terms-actions"><button type="button" class="btn" data-accept-copy-terms>Accept terms &amp; continue</button><a class="btn line" href="https://transcontinental-int.com/">Decline &amp; leave</a></div>'+
    '<p class="copy-terms-small">Your choice is remembered on this browser for this site only.</p></div>';
  document.body.appendChild(d);
  var prevOverflow = document.body.style.overflow;
  document.body.style.overflow="hidden";
  d.addEventListener("cancel",function(e){e.preventDefault();});
  function preventSearch(e) {
    if ((e.key==="k"&&(e.metaKey||e.ctrlKey)) || e.key==="/") {e.preventDefault();e.stopImmediatePropagation();}
  }
  document.addEventListener("keydown",preventSearch,true);
  var siblings = [];
  if (typeof d.showModal === "function") {d.showModal();}
  else {
    d.setAttribute("open","");
    d.classList.add("copy-terms-fallback");
    d.setAttribute("aria-modal","true");
    Array.prototype.forEach.call(document.body.children,function(el){
      if(el!==d && !el.inert && !/SCRIPT|STYLE/.test(el.tagName)){el.inert=true;siblings.push(el);}
    });
  }
  d.querySelector("#copy-terms-title").focus();
  d.querySelector("[data-accept-copy-terms]").addEventListener("click",function(){
    remember();
    document.removeEventListener("keydown",preventSearch,true);
    if(typeof d.close==="function") d.close();
    d.remove();
    siblings.forEach(function(el){el.inert=false;});
    document.body.style.overflow=prevOverflow;
    var main=document.querySelector("main");
    if(main){main.setAttribute("tabindex","-1");main.focus({preventScroll:true});}
  });
})();

/* TransContinental — site behaviour. Plain JavaScript, no outside calls. */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var BASE = document.documentElement.getAttribute("data-base") || "";
  var EMAIL = "tcl@transcontinental-int.com";

  // ---------------------------------------------------------------- desktop menus
  var openBtn = null;
  function closeMenus() {
    $$(".nav-link[aria-expanded]").forEach(function (b) { b.setAttribute("aria-expanded", "false"); });
    $$(".menu.open").forEach(function (m) { m.classList.remove("open"); });
    openBtn = null;
  }
  $$(".nav-link[aria-controls]").forEach(function (btn) {
    var menu = document.getElementById(btn.getAttribute("aria-controls"));
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      var was = btn === openBtn;
      closeMenus();
      if (!was) { btn.setAttribute("aria-expanded", "true"); menu.classList.add("open"); openBtn = btn; }
    });
    menu.addEventListener("click", function (e) { e.stopPropagation(); });
  });
  document.addEventListener("click", closeMenus);
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { if (openBtn) { var b = openBtn; closeMenus(); b.focus(); } closeDrawer(); }
  });

  // ---------------------------------------------------------------- mobile drawer
  var drawer = $(".drawer"), toggle = $(".menu-toggle");
  function closeDrawer() { if (drawer && drawer.classList.contains("open")) { drawer.classList.remove("open"); toggle.setAttribute("aria-expanded", "false"); document.body.style.overflow = ""; toggle.focus(); } }
  if (toggle) toggle.addEventListener("click", function () {
    drawer.classList.add("open"); toggle.setAttribute("aria-expanded", "true"); document.body.style.overflow = "hidden";
    var c = $(".drawer-close", drawer); if (c) c.focus();
  });
  $$(".drawer-close, .drawer-bg").forEach(function (el) { el.addEventListener("click", closeDrawer); });

  // ---------------------------------------------------------------- search
  var dlg = $("#search"), input = dlg && $("input", dlg), list = dlg && $(".search-results", dlg), index = null;
  function loadIndex(cb) {
    if (index) return cb();
    fetch(BASE + "/search-index.json?v=20261226-carousel").then(function (r) { return r.json(); }).then(function (d) { index = d; cb(); }).catch(function () { index = []; cb(); });
  }
  function render(q) {
    q = (q || "").trim().toLowerCase();
    var words = q.split(/\s+/).filter(Boolean);
    var hits = (index || []).map(function (p) {
      var hay = (p.t + " " + p.d + " " + p.k).toLowerCase(), s = 0;
      for (var i = 0; i < words.length; i++) { if (hay.indexOf(words[i]) < 0) return null; s += p.t.toLowerCase().indexOf(words[i]) >= 0 ? 3 : 1; }
      return { p: p, s: s };
    }).filter(Boolean).sort(function (a, b) { return b.s - a.s; }).slice(0, 12);
    if (!words.length) hits = (index || []).filter(function (p) { return p.f; }).map(function (p) { return { p: p }; });
    list.innerHTML = hits.length ? hits.map(function (h) {
      return '<li><a href="' + BASE + h.p.u + '"><b>' + esc(h.p.t) + "</b><span>" + esc(h.p.d) + "</span></a></li>";
    }).join("") : '<li class="search-empty">No pages match “' + esc(q) + '”.</li>';
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function openSearch() { if (!dlg) return; dlg.showModal(); input.value = ""; loadIndex(function () { render(input.value); }); input.focus(); }
  $$("[data-search]").forEach(function (b) { b.addEventListener("click", function () { closeDrawer(); openSearch(); }); });
  if (dlg) {
    input.addEventListener("input", function () { render(input.value); });
    dlg.addEventListener("keydown", function(e){if(e.key==="Escape"){e.preventDefault();e.stopPropagation();dlg.close();}});
    dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
    input.addEventListener("keydown", function (e) { if (e.key === "ArrowDown") { var a = $("a", list); if (a) { e.preventDefault(); a.focus(); } } });
    list.addEventListener("keydown", function (e) {
      var links = $$("a", list), i = links.indexOf(document.activeElement);
      if (e.key === "ArrowDown" && i < links.length - 1) { e.preventDefault(); links[i + 1].focus(); }
      if (e.key === "ArrowUp") { e.preventDefault(); (i > 0 ? links[i - 1] : input).focus(); }
    });
  }
  document.addEventListener("keydown", function (e) {
    if ((e.key === "k" && (e.metaKey || e.ctrlKey)) || (e.key === "/" && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName))) { e.preventDefault(); openSearch(); }
  });

  // ---------------------------------------------------------------- reveal on scroll
  var rv = $$(".rv");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }); }, { rootMargin: "0px 0px -8% 0px" });
    rv.forEach(function (el) { io.observe(el); });
  } else rv.forEach(function (el) { el.classList.add("in"); });

  // ---------------------------------------------------------------- forms → visitor's email program
  function mailto(subject, lines) {
    var body = lines.filter(function (l) { return l[1]; }).map(function (l) { return l[0] + ": " + l[1]; }).join("\n");
    window.location.href = "mailto:" + EMAIL + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
  }
  function val(f, n) { var el = f.elements[n]; return el ? el.value.trim() : ""; }

  var contact = $("#contact-form");
  if (contact && !contact.hasAttribute("data-wholewren-contact")) contact.addEventListener("submit", function (e) {
    e.preventDefault();
    if (!contact.reportValidity()) return;
    mailto(val(contact, "subject") || "Website enquiry", [["Name", val(contact, "name")], ["Email", val(contact, "email")], ["Subject", val(contact, "subject")], ["Message", val(contact, "message")]]);
    contact.closest(".form-card").classList.add("sent");
  });

  var quote = $("#quote-form");
  if (quote) {
    var steps = $$(".step", quote), dots = $$(".steps li"), title = $("[data-step-title]");
    var show = function (n) {
      steps.forEach(function (s, i) { s.hidden = i !== n - 1; });
      dots.forEach(function (d, i) { d.classList.toggle("on", i < n); });
      if (title) title.textContent = "Step " + n + " of 3";
      var first = $("input, select, textarea", steps[n - 1]); if (first) first.focus();
    };
    $$("[data-go]", quote).forEach(function (b) {
      b.addEventListener("click", function () {
        var to = +b.getAttribute("data-go"), cur = steps.filter(function (s) { return !s.hidden; })[0];
        if (to > steps.indexOf(cur) + 1) { var bad = $$("input, select, textarea", cur).filter(function (el) { return !el.checkValidity(); })[0]; if (bad) { bad.reportValidity(); return; } }
        show(to);
      });
    });
    if(!quote.hasAttribute("data-live-quote")) quote.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!quote.reportValidity()) return;
      mailto("Quote request: " + (val(quote, "service") || "wood or metals"), [
        ["First name", val(quote, "first")], ["Last name", val(quote, "last")], ["Company", val(quote, "company")], ["Phone", val(quote, "phone")], ["Email", val(quote, "email")],
        ["Product type", val(quote, "service")], ["Preferred sourcing region", val(quote, "origin")], ["Market / country", val(quote, "destination")], ["Product", val(quote, "product")],
        ["Quantity", val(quote, "quantity")], ["Grade / dimensions", val(quote, "specifications")], ["Notes", val(quote, "notes")]]);
      quote.closest(".form-card").classList.add("sent");
      if (title) title.textContent = "Quote request ready";
    });
    $$("[data-again]").forEach(function (b) { b.addEventListener("click", function () { quote.reset(); quote.closest(".form-card").classList.remove("sent"); show(1); }); });
  }

  // ---------------------------------------------------------------- accessibility panel
  var KEY = "tc_a11y", root = document.documentElement, st = {};
  try { st = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { st = {}; }
  function apply() {
    root.style.setProperty("--scale", { s: 0.9, m: 1, l: 1.15, xl: 1.3 }[st.size || "m"]);
    ["contrast", "links", "spacing", "motion"].forEach(function (k) { root.classList.toggle("a11y-" + k, !!st[k]); });
    $$(".a11y-panel [data-size]").forEach(function (b) { b.setAttribute("aria-pressed", String((st.size || "m") === b.getAttribute("data-size"))); });
    $$(".a11y-panel [data-opt]").forEach(function (b) { b.setAttribute("aria-pressed", String(!!st[b.getAttribute("data-opt")])); });
    try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {}
  }
  apply();
  var ab = $(".a11y-btn"), ap = $(".a11y-panel");
  if (ab) {
    ab.addEventListener("click", function () { var o = ap.hidden; ap.hidden = !o; ab.setAttribute("aria-expanded", String(o)); if (o) $("button", ap).focus(); });
    $$("[data-a11y-open]").forEach(function (b) { b.addEventListener("click", function () { ap.hidden = false; ab.setAttribute("aria-expanded", "true"); $("button", ap).focus(); }); });
    $$("[data-size]", ap).forEach(function (b) { b.addEventListener("click", function () { st.size = b.getAttribute("data-size"); apply(); }); });
    $$("[data-opt]", ap).forEach(function (b) { b.addEventListener("click", function () { var k = b.getAttribute("data-opt"); st[k] = !st[k]; apply(); }); });
    $(".reset", ap).addEventListener("click", function () { st = {}; apply(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !ap.hidden) { ap.hidden = true; ab.setAttribute("aria-expanded", "false"); ab.focus(); } });
  }

  // ---------------------------------------------------------------- footer year
  $$("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });
})();

// The embedded map is optional; do not contact Google until it is requested.
(function () {
  "use strict";
  var button=document.querySelector("[data-load-optional-map]");
  if(!button)return;
  button.addEventListener("click",function(){
    var frame=button.parentElement.querySelector("iframe[data-src]");
    if(!frame)return;
    frame.src=frame.getAttribute("data-src");
    frame.removeAttribute("data-src");
    frame.hidden=false;
    button.parentElement.querySelector("[data-map-notice]").hidden=true;
    frame.setAttribute("tabindex","0");
    frame.focus();
    button.hidden=true;
  },{once:true});
})();

// Homepage photography carousel; preserve text and navigation across slides.
(function () {
  "use strict";
  var root=document.querySelector("[data-hero-carousel]");
  if(!root)return;
  var slides=Array.from(root.querySelectorAll("[data-hero-photo]"));
  var tabs=Array.from(root.querySelectorAll("[data-hero-to]"));
  var controls=root.querySelector(".hero-controls");
  var toggle=root.querySelector("[data-hero-toggle]");
  var reduce=window.matchMedia("(prefers-reduced-motion: reduce)");
  var index=0, timer=null, hovering=false, userPaused=false;
  function motionOff(){return reduce.matches||document.documentElement.classList.contains("a11y-motion");}
  function show(n){
    index=(n+slides.length)%slides.length;
    slides.forEach(function(slide,i){slide.classList.toggle("is-active",i===index);});
    tabs.forEach(function(tab,i){tab.setAttribute("aria-pressed",String(i===index));});
  }
  function stop(){if(timer!==null){clearInterval(timer);timer=null;}}
  function refresh(){
    stop();
    var paused=userPaused||motionOff();
    toggle.textContent=paused?"Play":"Pause";
    toggle.setAttribute("aria-label",paused?"Play slideshow":"Pause slideshow");
    toggle.disabled=motionOff();
    if(!paused&&!hovering&&!document.hidden)timer=setInterval(function(){show(index+1);},5500);
  }
  function select(n){userPaused=true;show(n);refresh();}
  tabs.forEach(function(tab,i){tab.addEventListener("click",function(){select(i);});});
  root.querySelector("[data-hero-prev]").addEventListener("click",function(){select(index-1);});
  root.querySelector("[data-hero-next]").addEventListener("click",function(){select(index+1);});
  toggle.addEventListener("click",function(){userPaused=!userPaused;refresh();});
  root.addEventListener("pointerenter",function(e){if(e.pointerType==="mouse"){hovering=true;refresh();}});
  root.addEventListener("pointerleave",function(e){if(e.pointerType==="mouse"){hovering=false;refresh();}});
  root.addEventListener("focusin",function(e){if(controls.contains(e.target)&&e.target!==toggle){userPaused=true;refresh();}});
  document.addEventListener("visibilitychange",refresh);
  if(reduce.addEventListener)reduce.addEventListener("change",refresh);
  new MutationObserver(refresh).observe(document.documentElement,{attributes:true,attributeFilter:["class"]});
  show(0);controls.hidden=false;refresh();
})();
