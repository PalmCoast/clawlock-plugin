#!/usr/bin/env python3
"""Claim-gate verifier.

Walks the rendered DOM of each page and asserts that every unverifiable marketing
claim sits inside an element carrying data-claim. Anything ungated is reported
as a CUTOVER BLOCKER — it would go live on the client's domain unreviewed.

Run before every deploy:  python3 build/verify_claims.py
Exit code 1 if any blocker is found.
"""
import pathlib
import sys
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent

CLAIM_STRINGS = [
    "0% APR", "Financing", "financing",
    "Lifetime Warranty", "backed for life",
    "120-Day", "Money-Back",
    "Made in America", "engineered in America",
    "NSF", "Certified performance",
    "Verified buyer", "verified homeowner",
    "4.8", "1,420", "3,900",
]

# Substrings that are fine — nav labels, gate comments, our own machinery.
ALLOW = ["data-claim", "catalog.json", "site.financing", "prototype", "suppressed"]
ALLOW_LC = [a.lower() for a in ALLOW]
CLAIM_LC = [c.lower() for c in CLAIM_STRINGS]

# Meta/OG attributes that ship to search engines and social cards. They are
# never inside a gated element, so any claim here would go live unreviewed.
META_KEYS = {"description", "og:description", "twitter:description",
             "og:title", "twitter:title", "keywords"}


class Walker(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []          # depth-tracked: True if inside a gated element
        self.gated_depth = 0
        self.findings = []

    VOID = {"br", "img", "meta", "link", "input", "hr", "path", "circle",
            "rect", "line", "polyline", "polygon", "ellipse", "use", "stop"}

    def _scan(self, text, gated, where=""):
        text = (text or "").strip()
        if not text or gated:
            return
        low = text.lower()
        if any(a in low for a in ALLOW_LC):
            return
        for i, c in enumerate(CLAIM_LC):          # case-insensitive match
            if c in low:
                self.findings.append((CLAIM_STRINGS[i], (where + text)[:90]))

    def _meta(self, attrs):
        d = {k: (v or "") for k, v in attrs}
        key = (d.get("name") or d.get("property") or "").lower()
        if key in META_KEYS:
            self._scan(d.get("content", ""), gated=False, where="<meta " + key + "> ")

    # Metas are usually self-closing (<meta ... />) → handle_startendtag; but a
    # bare <meta> lands in handle_starttag. Cover both.
    def handle_startendtag(self, tag, attrs):
        if tag == "meta":
            self._meta(attrs)
        return

    def handle_starttag(self, tag, attrs):
        if tag == "meta":
            self._meta(attrs)
        if tag in self.VOID:
            return
        gated = any(a[0] == "data-claim" for a in attrs)
        if gated:
            self.gated_depth += 1
        self.stack.append(gated)

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if self.stack:
            if self.stack.pop():
                self.gated_depth -= 1

    def handle_data(self, data):
        self._scan(data, gated=self.gated_depth > 0)


blockers = 0
for page in ["index.html", "pages/collection.html", "pages/product.html"]:
    p = ROOT / page
    w = Walker()
    w.feed(p.read_text())
    if w.findings:
        print(f"\n  BLOCKER  {page}")
        seen = set()
        for claim, snippet in w.findings:
            if snippet in seen:
                continue
            seen.add(snippet)
            blockers += 1
            print(f'     [{claim}] "{snippet}"')
    else:
        print(f"  ok       {page} — all claims gated")

print()
if blockers:
    print(f"{blockers} UNGATED CLAIM(S) — do not cut over to renwater.com until resolved.")
    sys.exit(1)
print("PASS — every marketing claim on the site is gated behind catalog.json sign-off.")
