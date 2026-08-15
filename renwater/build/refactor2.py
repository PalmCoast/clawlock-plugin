#!/usr/bin/env python3
"""REN Water — pass 2: sitewide claim gating.

Pass 1 handled product data. This pass catches every remaining hardcoded
financing claim (announce bar, cert strip, guarantee cards, footer, payment
strip) and the second set of fabricated testimonials on the PDP.

Claims are WRAPPED in data-claim, not deleted — catalog.js removes them at
render time while the gate is closed, and restores them the moment the client
signs off and the flag flips. Nothing has to be rewritten later.
"""
import re
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = [ROOT / "index.html", ROOT / "pages" / "collection.html", ROOT / "pages" / "product.html"]

changes = []


def log(f, msg):
    changes.append(msg)
    print(f"  [{f.name}] {msg}")


for f in FILES:
    src = f.read_text()
    out = src

    # --- announce bar financing item -------------------------------------
    out = re.sub(
        r'<span class="item"><b>0% APR</b> financing available</span>',
        '<span class="item" data-claim="financing"><b>0% APR</b> financing available</span>',
        out,
    )

    # --- cert strip badge -------------------------------------------------
    out = re.sub(
        r'(<span class="cert">(?:(?!</span>).)*?0% APR Financing</span>)',
        lambda m: m.group(1).replace('<span class="cert">', '<span class="cert" data-claim="financing">', 1),
        out,
        flags=re.S,
    )

    # --- guarantee / value cards mentioning financing ---------------------
    out = re.sub(
        r'<div class="g-card"><span class="gi">((?:(?!</div></div>).)*?0% APR Financing(?:(?!</div></div>).)*?)</div></div>',
        lambda m: '<div class="g-card" data-claim="financing"><span class="gi">' + m.group(1) + "</div></div>",
        out,
        flags=re.S,
    )
    out = re.sub(
        r'<div class="value" data-reveal>((?:(?!</div>\s*<div class="value"|</div>\s*</div>).)*?0% APR Financing(?:(?!</div>\s*<div class="value"|</div>\s*</div>).)*?)</div>',
        lambda m: '<div class="value" data-claim="financing" data-reveal>' + m.group(1) + "</div>",
        out,
        flags=re.S,
    )

    # --- footer payment strip --------------------------------------------
    out = out.replace(
        '<span>PAYPAL</span><span>0% APR</span>',
        '<span>PAYPAL</span><span data-claim="financing">0% APR</span>',
    )

    # --- footer nav link --------------------------------------------------
    out = re.sub(
        r'<a href="(collection\.html|pages/collection\.html)">Financing</a>',
        r'<a href="\1" data-claim="financing">Financing</a>',
        out,
    )

    # --- claim badges: NSF / Made in America / guarantee / warranty --------
    for needle, key in [
        ("NSF/ANSI Certified", "nsf_certified"),
        ("Made in America", "made_in_america"),
        ("120-Day Money-Back", "guarantee_120_day"),
        ("120-Day Guarantee", "guarantee_120_day"),
        ("Lifetime Warranty", "lifetime_warranty"),
    ]:
        out = re.sub(
            r'<span class="cert">((?:(?!</span>).)*?' + re.escape(needle) + r'(?:(?!</span>).)*?)</span>',
            lambda m, k=key: f'<span class="cert" data-claim="{k}">' + m.group(1) + "</span>",
            out,
            flags=re.S,
        )

    # --- PDP fabricated testimonials -------------------------------------
    if f.name == "product.html":
        before = out
        out = re.sub(
            r'(<div class="review"><span class="stars">.*?</div></div></div>\s*)+',
            "<!-- v1 prototype testimonials were fabricated and have been removed.\n"
            "             Real reviews render here from catalog.json once a verified\n"
            "             source (Trustpilot / Judge.me / Google) is connected. -->\n"
            "        ",
            out,
            flags=re.S,
        )
        if out != before:
            log(f, "removed 3 fabricated 'Verified buyer' testimonials")

        # strike-through comparison price on an unverified placeholder
        out = re.sub(r'<span class="was">\$[\d,]+</span>', '<span class="was" data-claim="compare_price"></span>', out)

    # --- heading that asserts a rating ------------------------------------
    out = out.replace(
        '<span class="eyebrow">Rated excellent by homeowners</span>',
        '<span class="eyebrow">Customer reviews</span>',
    )
    out = out.replace(
        "<h2>Water you can taste the difference in</h2>",
        "<h2>What REN Water customers say</h2>",
    )

    if out != src:
        n = out.count('data-claim="financing"')
        if n:
            log(f, f"gated {n} financing claim(s)")
        for k in ["nsf_certified", "made_in_america", "guarantee_120_day", "lifetime_warranty"]:
            c = out.count(f'data-claim="{k}"')
            if c:
                log(f, f"gated {c} × {k}")
        f.write_text(out)
    else:
        print(f"  [{f.name}] no changes")

print(f"\n{len(changes)} gating changes applied.")
