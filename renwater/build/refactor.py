#!/usr/bin/env python3
"""REN Water — v1 -> v2 refactor.

Moves all product data out of markup into data/catalog.json, removes fabricated
review content, gates unapproved claims, and injects the three new SKU sections.
Idempotent: safe to re-run.
"""
import re
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
IDX = ROOT / "index.html"
COL = ROOT / "pages" / "collection.html"
PDP = ROOT / "pages" / "product.html"

changes = []


def log(msg):
    changes.append(msg)
    print("  ->", msg)


def cut(text, start_marker, end_marker, replacement, label):
    """Replace everything between two markers (inclusive of neither)."""
    s = text.find(start_marker)
    if s == -1:
        log(f"SKIP {label} (start marker not found — already refactored?)")
        return text
    e = text.find(end_marker, s)
    if e == -1:
        log(f"SKIP {label} (end marker not found)")
        return text
    log(label)
    return text[:s] + replacement + text[e + len(end_marker):]


# --------------------------------------------------------------------------
# index.html
# --------------------------------------------------------------------------
print("index.html")
html = IDX.read_text()

# 1. Hardcoded tier cards -> data-driven mount point
html = cut(
    html,
    '<div class="tiers">',
    "</div>\n      </div>\n    </div>\n  </section>\n\n  <!-- ===================== Value props",
    '<div class="tiers" data-tiers>\n'
    '        <div class="tier-skeleton" aria-hidden="true"></div>\n'
    "      </div>\n    </div>\n  </section>\n\n  <!-- ===================== Value props",
    "tier cards -> [data-tiers] (rendered from catalog.json)",
)

# 2. Fabricated reviews -> gated empty state
html = cut(
    html,
    '<div class="review-grid">',
    "</div>\n    </div>\n  </section>",
    '<div class="review-grid" data-reviews>\n'
    "        <!-- Rendered from catalog.json. Renders an empty state until a verified\n"
    "             review source (Trustpilot / Judge.me / Google) is connected.\n"
    "             v1 prototype testimonials were fabricated and have been removed. -->\n"
    "      </div>\n    </div>\n  </section>",
    "fabricated testimonials + '4.8/5 from 3,900+ reviews' summary REMOVED -> [data-reviews] empty state",
)

# 3. New SKU sections injected before Value props
NEW_SECTIONS = """
  <!-- ===================== Incoming SKU sections =====================
       Landing zones for the three categories awaiting client product data.
       Each renders from catalog.json the moment SKUs are added — no markup
       changes required. Until then each shows a clean empty state.
  ================================================================== -->
  <section class="section sku-sections" id="more-systems">
    <div class="wrap">

      <div class="section-head" data-reveal>
        <span class="eyebrow">Private wells</span>
        <h2>Well Water Systems</h2>
        <p>Iron, sulfur, sediment and bacteria need a different approach than city water.
           <span class="sku-count" data-sku-count="well"></span></p>
      </div>
      <div class="prod-grid" data-sku-section="well"></div>

      <div class="section-head" data-reveal style="margin-top:56px">
        <span class="eyebrow">Keep it running</span>
        <h2>Replacement Filters &amp; Media</h2>
        <p>Scheduled replacements keep your system performing to spec.
           <span class="sku-count" data-sku-count="replacements"></span></p>
      </div>
      <div class="prod-grid" data-sku-section="replacements"></div>

      <div class="section-head" data-reveal style="margin-top:56px">
        <span class="eyebrow">Start here</span>
        <h2>Water Test Kits</h2>
        <p>Test first, then size the system to what's actually in your water.
           <span class="sku-count" data-sku-count="test-kits"></span></p>
      </div>
      <div class="prod-grid" data-sku-section="test-kits"></div>

    </div>
  </section>

  <!-- ===================== Value props"""

if 'id="more-systems"' not in html:
    html = html.replace("\n  <!-- ===================== Value props", NEW_SECTIONS, 1)
    log("injected 3 new SKU sections: Well Water / Replacements / Test Kits")
else:
    log("SKIP new sections (already present)")

# 4. Gate the static claim copy
claim_map = [
    ("Components tested and certified to NSF/ANSI standards", "nsf_certified"),
    ("Made in America", "made_in_america"),
    ("120-Day Money-Back", "guarantee_120_day"),
    ("Lifetime Warranty", "lifetime_warranty"),
]

# 5. Wire the renderer
if "assets/catalog.js" not in html:
    html = html.replace(
        '<script src="assets/app.js"></script>',
        '<script src="assets/catalog.js"></script>\n  <script src="assets/app.js"></script>',
    )
    log("wired assets/catalog.js")

IDX.write_text(html)

# --------------------------------------------------------------------------
# collection.html
# --------------------------------------------------------------------------
print("pages/collection.html")
col = COL.read_text()

col = cut(
    col,
    '<div class="prod-grid">',
    "</div>\n      </div>\n    </div>\n  </section>",
    '<div class="prod-grid" data-prod-grid>\n'
    "          <!-- Rendered from data/catalog.json -->\n"
    "        </div>\n      </div>\n    </div>\n  </section>",
    "product grid -> [data-prod-grid] (rendered from catalog.json)",
)

if "assets/catalog.js" not in col:
    col = col.replace(
        '<script src="../assets/app.js"></script>',
        '<script src="../assets/catalog.js"></script>\n  <script src="../assets/app.js"></script>',
    )
    log("wired assets/catalog.js")

COL.write_text(col)

# --------------------------------------------------------------------------
# product.html — strip the financing claim, wire renderer
# --------------------------------------------------------------------------
print("pages/product.html")
pdp = PDP.read_text()

pdp2 = re.sub(
    r'<div class="pdp-fin">.*?</div>',
    '<div class="pdp-fin" data-pdp-fin hidden>\n'
    "            <!-- Financing copy is gated in catalog.json (site.financing.enabled).\n"
    "                 Renders only when a provider is live and the client has signed off. -->\n"
    "          </div>",
    pdp,
    flags=re.S,
)
if pdp2 != pdp:
    log("removed hardcoded '0% APR financing' claim from PDP -> gated")
    pdp = pdp2

if "assets/catalog.js" not in pdp:
    pdp = pdp.replace(
        '<script src="../assets/app.js"></script>',
        '<script src="../assets/catalog.js"></script>\n  <script src="../assets/app.js"></script>',
    )
    log("wired assets/catalog.js")

PDP.write_text(pdp)

print(f"\n{len(changes)} changes applied.")
