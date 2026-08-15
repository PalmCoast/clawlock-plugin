/* REN WATER — front-end interactions (progressive enhancement, no deps) */
(function () {
  "use strict";

  /* Mobile navigation ---------------------------------------------------- */
  var toggle = document.querySelector("[data-nav-toggle]");
  var mnav = document.querySelector("[data-mobile-nav]");
  function closeNav() { if (mnav) mnav.classList.remove("open"); document.body.style.overflow = ""; }
  if (toggle && mnav) {
    toggle.addEventListener("click", function () {
      mnav.classList.add("open");
      document.body.style.overflow = "hidden";
    });
    mnav.addEventListener("click", function (e) {
      if (e.target === mnav || e.target.closest("[data-nav-close]") || e.target.tagName === "A") closeNav();
    });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeNav(); });
  }

  /* Reveal on scroll ----------------------------------------------------- */
  var reveals = document.querySelectorAll("[data-reveal]");
  if (reveals.length && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
      });
    }, { threshold: 0.12 });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add("in"); });
  }

  /* Product-detail: variant selection ------------------------------------ */
  var opts = document.querySelectorAll("[data-opt]");
  opts.forEach(function (opt) {
    opt.addEventListener("click", function () {
      var group = opt.getAttribute("data-group");
      document.querySelectorAll('[data-opt][data-group="' + group + '"]').forEach(function (o) {
        o.classList.remove("sel");
      });
      opt.classList.add("sel");
      var priceEl = document.querySelector("[data-live-price]");
      var price = opt.getAttribute("data-price");
      if (priceEl && price) priceEl.textContent = price;
    });
  });

  /* Cart badge (demo counter) -------------------------------------------- */
  var badge = document.querySelector("[data-cart-count]");
  document.querySelectorAll("[data-add-cart]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      if (!badge) return;
      badge.textContent = String((parseInt(badge.textContent, 10) || 0) + 1);
      var label = btn.textContent;
      btn.textContent = "Added ✓";
      setTimeout(function () { btn.textContent = label; }, 1400);
    });
  });

  /* Year in footer ------------------------------------------------------- */
  var yr = document.querySelector("[data-year]");
  if (yr) yr.textContent = new Date().getFullYear();
})();
