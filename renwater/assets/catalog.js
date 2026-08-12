/* REN WATER — catalog renderer
 * ---------------------------------------------------------------------------
 * Every product string on this site renders from data/catalog.json.
 * Nothing about products is hardcoded in HTML. When the client's SKU sheet
 * lands, it converts to catalog.json and the whole site updates — no markup edits.
 *
 * Also enforces claim gating: financing, NSF, Made-in-America, warranty and
 * review copy DO NOT RENDER unless explicitly enabled in catalog.json.
 * That gate is deliberate. Do not bypass it by writing claims back into HTML.
 *
 * Audit mode: append ?audit=1 to any URL to highlight every unverified
 * placeholder value and every suppressed claim.
 * ------------------------------------------------------------------------- */
(function () {
  "use strict";

  var AUDIT = /[?&]audit=1/.test(window.location.search);
  var BASE = /\/pages\//.test(window.location.pathname) ? "../" : "";

  /* --- helpers ----------------------------------------------------------- */
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function money(n) {
    if (n == null || isNaN(n)) return null;
    return "$" + Number(n).toLocaleString("en-US");
  }

  function check(label) {
    return '<li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4">' +
           '<path d="M20 6L9 17l-5-5"/></svg> ' + esc(label) + "</li>";
  }

  function flag(reason) {
    return AUDIT ? ' <span class="audit-flag" title="' + esc(reason) + '">⚑</span>' : "";
  }

  /* Financing line — renders ONLY when the gate is open. */
  function financing(site) {
    var f = site.financing || {};
    if (!f.enabled) {
      return AUDIT
        ? '<div class="audit-note">financing suppressed — no provider live, no client sign-off</div>'
        : "";
    }
    if (!f.provider || !f.apr_text || !f.term_months) return "";
    return '<div class="fin">' + esc(f.apr_text) + " with " + esc(f.provider) + "</div>";
  }

  function unverified(p) {
    return p.verified === false;
  }

  /* --- renderers --------------------------------------------------------- */

  function tierCard(p, site) {
    var cls = "tier" + (p.featured ? " featured" : "");
    var price = money(p.price);
    var priceBlock = price
      ? '<div class="price"><span class="amt">' + price + '</span><span class="per">/ system</span>' +
        (unverified(p) ? flag("placeholder price — not confirmed by client") : "") + "</div>"
      : '<div class="price pending"><span class="amt">Pricing pending</span></div>';

    return '<div class="' + cls + '" data-reveal>' +
      (p.tier ? '<span class="name">' + esc(p.tier) + "</span>" : "") +
      "<h3>" + esc(p.name) + (unverified(p) ? flag("placeholder product — awaiting client SKU sheet") : "") + "</h3>" +
      priceBlock +
      financing(site) +
      "<ul>" + (p.features || []).map(check).join("") + "</ul>" +
      '<a class="btn ' + (p.featured ? "btn-primary" : "btn-ghost") + ' btn-block" href="' +
        BASE + 'pages/product.html?sku=' + encodeURIComponent(p.sku) + '">View ' + esc(p.tier || p.name) + "</a>" +
      "</div>";
  }

  function gridCard(p, site) {
    var price = money(p.price);
    var foot = price
      ? '<span class="price">' + price + (unverified(p) ? flag("placeholder price") : "") + "</span>"
      : '<span class="price pending">Pricing pending</span>';

    return '<article class="card" data-reveal>' +
      '<div class="media">' +
        (p.badge ? '<span class="tag">' + esc(p.badge) + "</span>" : "") +
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4">' +
        '<path d="M6 3h12v4l-2 14H8L6 7z"/><path d="M6 7h12"/></svg>' +
      "</div>" +
      '<div class="body">' +
        "<h3>" + esc(p.name) + "</h3>" +
        (p.tagline ? "<p>" + esc(p.tagline) + "</p>" : "") +
        '<div class="foot">' + foot +
          '<span class="btn btn-primary" data-add-cart>Add</span></div>' +
      "</div>" +
    "</article>";
  }

  /* Empty-state card for a category the client hasn't supplied SKUs for yet.
     Renders a clean placeholder instead of breaking the grid. */
  function pendingCard(cat) {
    return '<article class="card card-pending" data-reveal>' +
      '<div class="media pending">' +
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4">' +
        '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>' +
      "</div>" +
      '<div class="body">' +
        "<h3>" + esc(cat.name) + "</h3>" +
        "<p>" + esc(cat.blurb) + "</p>" +
        '<div class="foot"><span class="price pending">Coming soon</span></div>' +
      "</div>" +
    "</article>";
  }

  /* --- structured data (JSON-LD) ----------------------------------------
     Emitted from catalog.json so crawlers see the same source of truth as the
     page. LocalBusiness renders ONLY when nap.verified is true; Product schema
     renders ONLY for verified (non-placeholder) SKUs — we never ship a
     placeholder price as structured data. */
  function emitSchema(data) {
    var site = data.site || {};
    var url = site.url || "";
    var graph = [
      { "@type": "Organization", "name": site.brand || "REN Water", "url": url, "logo": site.logo || undefined },
      { "@type": "WebSite", "name": site.brand || "REN Water", "url": url }
    ];

    var nap = site.nap || {};
    if (nap.verified) {
      var lb = {
        "@type": "LocalBusiness",
        "name": nap.legal_name || site.brand,
        "url": url,
        "telephone": nap.phone || undefined,
        "email": nap.email || undefined,
        "address": {
          "@type": "PostalAddress",
          "streetAddress": nap.street || undefined,
          "addressLocality": nap.city || undefined,
          "addressRegion": nap.region || undefined,
          "postalCode": nap.postal_code || undefined,
          "addressCountry": nap.country || undefined
        },
        "openingHours": nap.hours || undefined
      };
      if (nap.geo && nap.geo.lat != null && nap.geo.lng != null) {
        lb.geo = { "@type": "GeoCoordinates", "latitude": nap.geo.lat, "longitude": nap.geo.lng };
      }
      if (site.social && site.social.length) lb.sameAs = site.social;
      graph.push(lb);
    }

    (data.products || []).forEach(function (p) {
      if (p.verified !== true || p.status !== "live") return;   // no placeholder prices in schema
      var offer = { "@type": "Offer", "priceCurrency": site.currency || "USD", "availability": "https://schema.org/InStock" };
      if (p.price != null) offer.price = p.price;
      graph.push({
        "@type": "Product",
        "name": p.name,
        "sku": p.sku,
        "category": p.category,
        "description": p.tagline || undefined,
        "brand": { "@type": "Brand", "name": site.brand || "REN Water" },
        "offers": offer
      });
    });

    var s = document.createElement("script");
    s.type = "application/ld+json";
    s.setAttribute("data-schema", "catalog");
    s.textContent = JSON.stringify({ "@context": "https://schema.org", "@graph": graph });
    document.head.appendChild(s);
  }

  /* --- mount ------------------------------------------------------------- */

  function mount(data) {
    var site = data.site || {};
    var products = data.products || [];
    var categories = data.categories || [];

    if (AUDIT) document.body.classList.add("audit-mode");

    /* Homepage featured tiers */
    var tiersEl = document.querySelector("[data-tiers]");
    if (tiersEl) {
      var tiers = products.filter(function (p) {
        return p.category === "whole-house" && p.status === "live";
      });
      tiersEl.innerHTML = tiers.map(function (p) { return tierCard(p, site); }).join("");
    }

    /* Collection product grid */
    var gridEl = document.querySelector("[data-prod-grid]");
    if (gridEl) {
      var live = products.filter(function (p) { return p.status === "live"; });
      gridEl.innerHTML = live.map(function (p) { return gridCard(p, site); }).join("");
    }

    /* New SKU sections — render live products if present, empty state if not.
       These are the landing zones for the three incoming categories. */
    document.querySelectorAll("[data-sku-section]").forEach(function (el) {
      var id = el.getAttribute("data-sku-section");
      var cat = categories.filter(function (c) { return c.id === id; })[0];
      if (!cat) return;
      var items = products.filter(function (p) {
        return p.category === id && p.status === "live";
      });
      var countEl = document.querySelector('[data-sku-count="' + id + '"]');
      if (countEl) {
        countEl.textContent = items.length
          ? items.length + (items.length === 1 ? " product" : " products")
          : "Awaiting product data";
      }
      el.innerHTML = items.length
        ? items.map(function (p) { return gridCard(p, site); }).join("")
        : pendingCard(cat);
    });

    /* PDP financing line — text comes from catalog.json, never from markup. */
    var pdpFin = document.querySelector("[data-pdp-fin]");
    if (pdpFin && (site.financing || {}).enabled) {
      var f = site.financing;
      pdpFin.textContent = (f.apr_text || "Financing") + " with " + (f.provider || "our financing partner") +
        " at checkout" + (f.term_months ? " — up to " + f.term_months + " months" : "");
    }

    /* Reviews — hard gate. No source, no reviews. */
    var revEl = document.querySelector("[data-reviews]");
    if (revEl) {
      var r = site.reviews || {};
      if (r.enabled && r.source && (data.reviews || []).length) {
        revEl.innerHTML = data.reviews.map(function (rv) {
          return '<div class="rev" data-reveal><p>' + esc(rv.body) + "</p>" +
            '<div class="who"><span class="av">' + esc((rv.author || "?").slice(0, 2).toUpperCase()) +
            '</span><div><div class="nm">' + esc(rv.author) + "</div>" +
            '<div class="mt">' + esc(rv.meta || "") + "</div></div></div></div>";
        }).join("");
      } else {
        revEl.innerHTML =
          '<div class="rev rev-empty"><p><strong>Customer reviews are being collected.</strong></p>' +
          "<p>We're standing up verified review collection now. Real reviews from real REN Water " +
          "customers will appear here — nothing else will.</p></div>" +
          (AUDIT ? '<div class="audit-note">reviews suppressed — no verified source connected</div>' : "");
      }
    }

    /* Claim badges anywhere on the page: <span data-claim="…">…</span>
       'financing' and 'reviews' live at site.financing / site.reviews, not in
       site.claims — resolve them from the right node or they get stripped even
       when their gate is open. */
    function resolveClaim(key) {
      if (key === "financing") return site.financing || null;
      if (key === "reviews") return site.reviews || null;
      return (site.claims || {})[key] || null;
    }

    document.querySelectorAll("[data-claim]").forEach(function (el) {
      var key = el.getAttribute("data-claim");
      var claim = resolveClaim(key);
      if (!claim || !claim.enabled) {
        if (AUDIT) {
          el.classList.add("audit-suppressed");
          el.setAttribute("title", "claim suppressed — not approved by client");
        } else {
          el.remove();
        }
        return;
      }
      // Only claims carrying replacement copy rewrite their element's text.
      // financing/reviews keep whatever the markup says; the gate governs
      // visibility, not wording.
      if (key !== "financing" && key !== "reviews" && claim.text) {
        el.textContent = claim.text;
      }
    });

    emitSchema(data);

    document.dispatchEvent(new CustomEvent("catalog:ready", { detail: data }));
  }

  function fail(err) {
    console.error("[catalog] failed to load:", err);
    document.querySelectorAll("[data-tiers],[data-prod-grid],[data-sku-section]").forEach(function (el) {
      el.innerHTML = '<p class="load-err">Product data is temporarily unavailable. ' +
        'Please refresh, or call us and we\'ll size a system for you.</p>';
    });
  }

  fetch(BASE + "data/catalog.json", { cache: "no-cache" })
    .then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    })
    .then(mount)
    .catch(fail);
})();
