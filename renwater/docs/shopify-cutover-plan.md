# Shopify Checkout-Continuity & Domain Cutover Plan

**Week-one deliverable per the proposal:** *"nothing about your current Shopify
checkout has to break during the transition; we scope that in week one."*

renwater.com currently runs on **Shopify** (URLs use `/collections/*`, `/products/*`,
`/cart`). The v2 rebuild is a static, data-driven storefront. This plan keeps the
cart/checkout/payments **exactly as they are today** and only replaces the marketing
front end — so nothing that already takes money breaks.

## Decision needed from REN (one call)
**Option A — Shopify theme (recommended).** Port the v2 layout into a Shopify theme
(Liquid). Catalog, cart, checkout, discounts, Shop Pay/Affirm stay native. Lowest risk;
nothing about payments changes. `data/catalog.json` maps 1:1 to Shopify products.

**Option B — Headless front end.** v2 stays static; product/cart calls go to Shopify via
the Storefront API; checkout hands off to Shopify's hosted checkout. More flexible, more
moving parts. Only worth it if they want the fully custom front end long-term.

Either way **checkout itself remains Shopify-hosted** — PCI scope, saved payment methods,
Affirm, taxes, and order flow are untouched.

## Cutover sequence (same-day, reversible)
1. **Freeze & snapshot.** Duplicate the current live Shopify theme ("REN — pre-sprint
   backup"). Instant rollback if needed.
2. **Stage.** Build the v2 theme (Option A) or point a staging subdomain
   (`new.renwater.com`) at the headless build (Option B). QA against `verify_claims.py`
   — must PASS before anything goes near the live domain.
3. **Map URLs / redirects.** Preserve existing `/collections/*` and `/products/*` handles
   so no SEO equity or existing links break; add redirects for any renamed paths.
4. **Preview password.** Share the staged storefront with REN behind Shopify's preview
   link — never the internal `?audit=1` link.
5. **Publish.** Flip the theme live (Option A) or move the DNS/`new.` alias to root
   (Option B). Checkout URL never changes.
6. **Smoke-test live:** add-to-cart → cart → checkout → Affirm option present →
   test order. Confirm analytics + conversion tracking still fire.
7. **Watch 48h.** Monitor Shopify orders + error rates. Rollback = republish the backup
   theme (Option A) or repoint DNS (Option B).

## Guardrails
- **Do not** touch payment settings, checkout.liquid, or the Affirm app config during cutover.
- **Do not** delete the pre-sprint theme for at least 30 days.
- `verify_claims.py` must PASS on the exact build being published — no unverified claim ships.
- Keep the current product URLs alive (301 only when a handle genuinely changes).

## Open items
- REN picks Option A or B.
- Confirm the Affirm app is installed in Shopify (financing UI already assumes it).
- Confirm analytics IDs (GA4 / Meta pixel) to carry over.
