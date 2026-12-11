(function () {
  "use strict";

  // Header shadow on scroll
  var header = document.querySelector(".site-header");
  var onScroll = function () { if (header) header.classList.toggle("scrolled", window.scrollY > 8); };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // Mobile navigation
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("main-nav");
  if (toggle && nav) {
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      toggle.querySelector(".i-open").hidden = open;
      toggle.querySelector(".i-close").hidden = !open;
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) toggle.click();
    });
  }

  // Reveal on scroll
  var els = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
    els.forEach(function (el) { io.observe(el); });
  } else {
    els.forEach(function (el) { el.classList.add("in"); });
  }

  // Flash messages: dismiss + auto-hide
  document.querySelectorAll(".flash").forEach(function (f) {
    var close = function () { f.style.transition = "opacity .3s"; f.style.opacity = "0"; setTimeout(function () { f.remove(); }, 300); };
    var btn = f.querySelector("button");
    if (btn) btn.addEventListener("click", close);
    setTimeout(close, 7000);
  });

  // USSD phone demo: cycles through screens defined in data-screens (JSON)
  document.querySelectorAll("[data-ussd]").forEach(function (screen) {
    var screens;
    try { screens = JSON.parse(screen.getAttribute("data-ussd")); } catch (e) { return; }
    if (!screens || !screens.length) return;
    var i = 0;
    var render = function () {
      var s = screens[i % screens.length];
      screen.innerHTML = "";
      var t = document.createElement("div"); t.className = "ps-title"; t.textContent = s.title; screen.appendChild(t);
      (s.lines || []).forEach(function (line, idx) {
        var d = document.createElement("div"); d.className = "ps-line"; d.textContent = line;
        d.style.animationDelay = (idx * 0.18) + "s"; screen.appendChild(d);
      });
      var c = document.createElement("span"); c.className = "ps-cursor"; screen.appendChild(c);
      i++;
    };
    render();
    if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) setInterval(render, 3600);
  });

  // FAQ category tabs
  var tabs = document.querySelectorAll("[data-faq-tab]");
  tabs.forEach(function (tab) {
    tab.addEventListener("click", function () {
      var cat = tab.getAttribute("data-faq-tab");
      tabs.forEach(function (t) { t.classList.toggle("active", t === tab); t.setAttribute("aria-selected", t === tab); });
      document.querySelectorAll("[data-faq-cat]").forEach(function (item) {
        item.hidden = !(cat === "all" || item.getAttribute("data-faq-cat") === cat);
      });
    });
  });
})();
