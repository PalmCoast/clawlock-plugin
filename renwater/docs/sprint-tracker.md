# REN Water Growth Sprint — Status Tracker

**Engagement:** REN Water Growth Sprint · 90 days · **$5,000** (proposal 2026-07-21)
**Paid:** $2,500 deposit · **Outstanding:** $2,500
**Delivery:** First Deploy AI (AgentHive Inc.)
**Last updated:** 2026-08-12

Legend: ✅ done · 🟡 in progress / built-and-waiting · ⛔ blocked on client · ⬜ not started

---

## The one thing blocking cutover
**REN owes us the filled `REN_Water_SKU_Intake_v1.xlsx`** (3 SKUs + prices/specs) and the
**Claims & Approvals** signatures. Nader is intentionally slow-walking — no push needed.
Everything below that does *not* depend on the SKUs is being finished now so cutover is drop-in.

---

## Phase 1 — Foundation (Days 1–30)
| Item | Status | Notes |
|---|---|---|
| Rebuilt site (data-driven) | ✅ | v2 in repo, renders from `data/catalog.json` |
| Fabricated reviews/claims removed | ✅ | v2 |
| **Claim-gate leak fixed + verifier hardened** | ✅ | v2.1 (2026-08-12) — see README changelog |
| Schema markup (Organization + WebSite) | ✅ | JSON-LD emitted from catalog.js |
| Schema — LocalBusiness (NAP) | 🟡 | Emits automatically once `site.nap.verified=true` |
| Schema — Product | 🟡 | Emits for verified SKUs only; none yet (placeholders) |
| Unique meta descriptions per page | ✅ | Claim-free; canonical + OG tags added |
| Google Business Profile claim/optimize | ⛔ | Needs GBP manager access from REN — **slow mail-verify, start ASAP** |
| Trustpilot set up | ⬜ | Playbook in `docs/reputation-and-seo.md`; needs REN business details |
| Real review collection launched | ⛔ | Empty state live on site; turns on when a source connects |
| Domain cutover | ⬜ | Blocked on SKUs + Shopify plan sign-off |
| Shopify checkout continuity plan | ✅ | `docs/shopify-cutover-plan.md` (week-one deliverable) |
| Real SKUs / prices / specs | ⛔ | Intake sheet blank |
| Claim approvals (NSF#, MIU, warranty, 120-day) | ⛔ | Claims & Approvals tab unsigned |

## Phase 2 — Conversion (Days 31–60)
| Item | Status | Notes |
|---|---|---|
| Financing at PDP + cart (Affirm) | ✅ | Wired, rate-free until REN confirms 0% |
| Sizing quiz | ✅ | Built into homepage |
| Tier comparison | ✅ | Built |
| Live chat | ⬜ | Pick provider (Tidio/Crisp/Shopify Inbox) |
| Digital-PR outreach (roundup inclusion) | ⬜ | Target list TBD |

## Phase 3 — Growth (Days 61–90)
| Item | Status | Notes |
|---|---|---|
| 2 topic-cluster blog posts (PFAS, hard water) | ⬜ | Can draft now — no SKUs needed |
| YouTube channel | ⬜ | |
| LinkedIn company page | ⬜ | AgentHive has a LinkedIn refresh skill/flow to reuse |
| Social calendar (FB/IG) | ⬜ | |
| Before/after metrics report | ⬜ | Baseline once cutover lands |

---

## What we can still knock out WITHOUT the SKUs (recommended next internal work)
1. Draft the 2 blog posts (PFAS + Florida hard water) — pure content, no client data.
2. Stand up the LinkedIn company page + a starter social calendar.
3. Pre-build the Trustpilot + Google review-request email/SMS templates.
4. Prepare the digital-PR target list + pitch template for "best whole-house filter" roundups.

## What only REN can unblock (single consolidated ask — see draft email)
- Filled intake sheet (3 SKUs, prices, specs) + Variants tab
- Claims & Approvals signatures (NSF standard numbers + certs, Made-in-USA, exact 120-day terms, exact *limited* warranty language)
- Google Business Profile manager access (or start verification)
- Real NAP (legal name, street address, phone, hours) → unlocks LocalBusiness schema + GBP
- Logo + brand colors; any real photography
- Confirm whether Affirm program is specifically 0% APR
- Shopify-theme-vs-headless decision + checkout continuity sign-off
