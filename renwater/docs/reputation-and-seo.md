# Reputation + SEO Playbook (Phase 1)

Covers the proposal's highest-ROI Phase-1 items: Google Business Profile, Trustpilot,
real review collection, and the on-page SEO/schema work. Everything here that doesn't
need the client's SKUs is either done or ready to execute.

---

## 1. Google Business Profile (GBP) — highest ROI, longest lead time
REN Water currently has **zero visible local reviews**. GBP is the single biggest move
and it has a slow mail/postcard verification step — **start it first.**

**Blocked on REN:** manager access to an existing profile, or authority to create/verify one.
Ask REN to add `coltsinsider@gmail.com` as a manager, or start verification themselves.

Once we have access:
- Category: *Water treatment supplier / Water filter supplier*
- Complete NAP (must match the site's NAP exactly — see `data/catalog.json` → `site.nap`)
- Service area: Daytona Beach + surrounding FL counties
- Add services (whole-house, RO, salt-free, PFAS, well water), hours, and photos
- Turn on messaging; seed the Q&A with the site FAQ
- Launch review solicitation (below)

## 2. Trustpilot
Third-party trust for a $1,500+ purchase. **Needs REN business details** (legal name,
domain, contact). Set up the free business profile, verify domain, add the Trustpilot
review-invitation flow, then connect it as the site's review source.

## 3. Real review collection (site is ready)
The site shows an honest "reviews are being collected" empty state. It turns into real
reviews the moment a verified source is connected — **no fake reviews, ever.**
- Pick the source: **Google (via GBP), Trustpilot, or Judge.me** (Judge.me if staying on Shopify).
- To enable on-site: set `site.reviews.enabled=true` + `site.reviews.source` in `catalog.json`
  and feed real review objects into the `reviews` array (or wire the widget).
- Prepare post-purchase **review-request templates** (email + SMS) — can draft now.

## 4. On-page SEO + schema — DONE (no SKUs required)
- ✅ Unique, claim-free `<meta name="description">` on all three page types
- ✅ `<link rel="canonical">` + Open Graph tags
- ✅ **JSON-LD** emitted from `catalog.js` (single source of truth):
  - `Organization` + `WebSite` — always on
  - `LocalBusiness` — auto-emits once `site.nap.verified=true`
  - `Product` — auto-emits per **verified** SKU (never placeholder prices)
- Validate after NAP/SKUs land: Google Rich Results Test + Schema.org validator.

## 5. Still pending (client data)
- NAP (legal name, street, phone, hours) → unlocks LocalBusiness schema **and** GBP
- NSF/ANSI standard numbers + certificates → unlocks the certification claim
- Real SKUs → unlocks Product schema + populates the three "coming soon" sections
- Logo → `site.logo` for Organization schema + social cards
