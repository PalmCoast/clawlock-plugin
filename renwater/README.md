# REN Water — Site Redesign (v1)

A conversion-optimized, "machine-like" storefront redesign for **renwater.com**,
built to be structurally interchangeable with the leading whole-home water
filtration brands (SpringWell, Aquasana). Every graphic is original (CSS +
inline SVG) — no third-party imagery or copied assets.

> Iteration 1. Client sends content/feature updates over the 60-day build window.
> This is a static prototype for review; it maps cleanly onto the current
> Shopify catalog (collections → tiers → products) when we port the theme.

## What's here

| File | Purpose |
|---|---|
| `index.html` | Homepage — the full template (hero, category grid, system selector, tier pricing, value props, contaminant panel, reviews, guarantees, FAQ, CTA, footer) |
| `pages/collection.html` | Category/collection listing template (filter sidebar + product grid) |
| `pages/product.html` | Product-detail template (gallery, configurable buy box, specs, reviews) |
| `assets/styles.css` | Design system — tokens, components, responsive layout |
| `assets/app.js` | Progressive-enhancement JS (mobile nav, reveal-on-scroll, variant + cart demo) |
| `netlify.toml` | Deploy config |

## The interchangeable model

The segment shares one high-converting structure. This build encodes it so REN,
SpringWell, and Aquasana-style catalogs slot into the same components:

- **Categories:** Whole-House · Reverse Osmosis · Salt-Free Softeners · PFAS · Well Water · Replacements
- **Tiers:** Essential → Premium → Ultimate (with optional UV / PFAS add-ons)
- **Trust system:** NSF/ANSI certified · Made in America · 120-day guarantee · lifetime warranty · 0% APR financing

## Brand tokens (edit in `assets/styles.css`)

- Navy `#0A2540` · Primary blue `#1273D4` · Aqua accent `#14B8C4` · Sky tint `#EAF3FB`
- Type: Inter (Google Fonts) with a system fallback stack

## Preview locally

```bash
cd renwater
python3 -m http.server 8080   # then open http://localhost:8080
```

## Deploy (AgentHive workflow)

Static site — deploy the `renwater/` directory to Netlify:

```bash
netlify deploy --dir=renwater --prod --site=<SITE_ID>
```

## Open questions for the client (v2 inputs)

- Final brand palette, logo, and any real photography they want swapped in
- Real product names, SKUs, prices, and specs from the Shopify catalog
- Whether v-final ships as a Shopify theme (Liquid) or headless front end
- Copy for About, reviews source (Trustpilot/Judge.me), and financing partner
