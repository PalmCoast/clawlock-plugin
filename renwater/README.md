# REN Water — Site Rebuild (v2, data-driven)

Conversion-optimized storefront rebuild for **renwater.com**.
Built by First Deploy AI (AgentHive Inc.) — REN Water Growth Sprint, Phase 1.

> **v2 change:** all product data moved out of markup into `data/catalog.json`,
> and every unverifiable marketing claim is now gated behind explicit client
> sign-off. See "Claim gating" below — this is a cutover requirement, not a preference.

> **v2.1 — 2026-08-12 (hardening + SEO):**
> - **Closed a claim-gate leak.** "120-day money-back guarantee" and "Lifetime warranty"
>   were still rendering ungated in the announcement bar, hero chips, product assurance
>   row, collection banner, and FAQ; the collection/product `<meta>` descriptions still
>   said "NSF-certified." All are now gated or reworded. If this had cut over, unverified
>   claims would have shipped.
> - **Hardened `verify_claims.py`** — it now matches **case-insensitively** and scans
>   `<meta>`/OG tags (including self-closing), which is why it passed before despite the leak.
> - **Schema + SEO (Phase 1):** JSON-LD (`Organization`+`WebSite` always; `LocalBusiness`
>   when `site.nap.verified`; `Product` per verified SKU) emitted from `catalog.js`; unique
>   claim-free meta descriptions, canonical + OG tags on every page.
> - **`site.nap`** added to `catalog.json` as a hard gate for LocalBusiness schema + GBP.
> - See `docs/` for the sprint tracker, Shopify cutover plan, and reputation/SEO playbook.

## What's here

| File | Purpose |
|---|---|
| `data/catalog.json` | **Single source of truth.** Every product, price, spec and claim gate. |
| `index.html` | Homepage — tiers + 3 new SKU sections render from catalog.json |
| `pages/collection.html` | Collection grid — renders from catalog.json |
| `pages/product.html` | Product detail template |
| `assets/catalog.js` | Renderer + claim gate enforcement |
| `assets/styles.css` | Design system + v2 pending/empty/audit states |
| `assets/app.js` | Nav, scroll reveal, variant + cart interactions |
| `build/intake_to_catalog.py` | Converts the client's filled intake sheet → catalog.json |
| `build/verify_claims.py` | **Pre-deploy gate.** Fails if any ungated claim would ship. |
| `build/smoke.py` | Browser render test |
| `build/refactor.py`, `refactor2.py` | One-time v1→v2 migration (kept for audit trail) |

## Loading client SKUs

1. Client returns `REN_Water_SKU_Intake_v1.xlsx`.
2. `python3 build/intake_to_catalog.py path/to/returned.xlsx`
3. `python3 build/verify_claims.py` — must PASS.
4. Deploy.

The converter validates as it goes and **refuses to write** on bad data:
missing SKUs or prices, duplicate SKUs, unknown categories, orphan variants, or a
claim marked YES with no named approver.

## The three new SKU sections

`Well Water Systems`, `Replacement Filters & Media`, and `Water Test Kits` are
built and live on the homepage now. With no SKUs in `catalog.json` they render a
clean "coming soon" empty state. Add products with those category codes and the
sections populate automatically — no markup changes.

Replacements and Test Kits exist because the proposal names them as cart upsells
at the highest-intent moment. They are revenue surface, not filler.

## Claim gating — read before deploying

The v1 prototype contained content that **must not** reach the client's live domain:

- **Fabricated testimonials** — six "Verified buyer" reviews across the homepage
  and PDP, plus an invented "4.8 / 5 from 3,900+ reviews" rating summary and a
  "4.8 · 1,420 reviews" PDP rating. All removed. REN Water has zero real reviews
  today; that is the problem this engagement exists to solve.
- **0% APR financing** — asserted in 12 places sitewide. **Resolved 2026-08-05:**
  REN Water runs their own Affirm merchant account, so financing is real and the gate
  is now open. The *rate* claim is not: all "0% APR" copy was replaced with provider
  wording ("Pay over time with Affirm"). Affirm merchant programs commonly run 0-36%
  APR and an advertised rate must match the program actually offered (TILA / Reg Z).
  If REN's program is genuinely 0% APR, set `apr_text` in catalog.json and keep the
  written confirmation on file.
- **NSF/ANSI certification, Made in America, 120-day guarantee, lifetime warranty** —
  all unverified. Note the proposal specifies a *limited* lifetime warranty; v1 said
  "Lifetime Warranty" unqualified.

Every one of these is now wrapped in `data-claim="<key>"` and switched **off** in
`catalog.json`. `catalog.js` strips them at render time. They come back only when
the corresponding flag is flipped, which the converter does only from a YES plus a
named approver on the Claims & Approvals tab.

**`build/verify_claims.py` must pass before any deploy to renwater.com.** It walks
the DOM and fails the build if any claim string sits outside a gated element.

## Audit mode

Append `?audit=1` to any URL. Placeholder data and suppressed claims are flagged
in orange. Internal QA only — never share an audit link with the client.

## Preview locally

```bash
python3 -m http.server 8080   # http://localhost:8080
```

`catalog.json` is loaded via `fetch`, so `file://` will not work — use the server.

## Still outstanding for cutover

- Real SKUs, prices, and specs (intake sheet sent 8/5)
- Written claim approvals (Claims & Approvals tab)
- Verified review source connected (Trustpilot / Judge.me / Google)
- Final brand palette, logo, and any real photography
- Decision: Shopify theme (Liquid) vs headless front end
- Shopify checkout continuity plan — scoped in week one
