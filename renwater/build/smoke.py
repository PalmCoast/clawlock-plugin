#!/usr/bin/env python3
"""Render smoke test — drives a real browser against the served site."""
from playwright.sync_api import sync_playwright
import sys

BASE = "http://127.0.0.1:8099"
fails = []

with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page()
    errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append(str(e)))

    # --- homepage ---
    pg.goto(BASE + "/", wait_until="networkidle")
    tiers = pg.query_selector_all("[data-tiers] .tier")
    print(f"  tiers rendered: {len(tiers)}")
    if len(tiers) != 3: fails.append(f"expected 3 tier cards, got {len(tiers)}")

    for sec in ["well", "replacements", "test-kits"]:
        cards = pg.query_selector_all(f'[data-sku-section="{sec}"] .card')
        pend = pg.query_selector_all(f'[data-sku-section="{sec}"] .card-pending')
        print(f"  section '{sec}': {len(cards)} card(s), {len(pend)} pending")
        if len(cards) == 0: fails.append(f"section {sec} rendered nothing")

    # financing must NOT appear anywhere
    body = pg.inner_text("body")
    for bad in ["0% APR", "financing available", "Verified buyer", "4.8"]:
        if bad in body: fails.append(f"GATE LEAK on homepage: '{bad}' is visible")
    print(f"  financing/testimonial leak check: {'FAIL' if fails else 'clean'}")

    # reviews empty state
    if not pg.query_selector("[data-reviews] .rev-empty"):
        fails.append("reviews empty state did not render")
    else:
        print("  reviews: empty state rendered")

    # --- collection ---
    pg.goto(BASE + "/pages/collection.html", wait_until="networkidle")
    grid = pg.query_selector_all("[data-prod-grid] .card")
    print(f"  collection grid: {len(grid)} card(s)")
    if len(grid) != 6: fails.append(f"expected 6 grid cards, got {len(grid)}")
    cbody = pg.inner_text("body")
    if "0% APR" in cbody: fails.append("GATE LEAK on collection: '0% APR' visible")

    # --- product ---
    pg.goto(BASE + "/pages/product.html", wait_until="networkidle")
    pbody = pg.inner_text("body")
    for bad in ["0% APR", "Verified buyer", "1,420"]:
        if bad in pbody: fails.append(f"GATE LEAK on PDP: '{bad}' visible")
    print("  PDP gate check: done")

    # --- audit mode ---
    pg.goto(BASE + "/?audit=1", wait_until="networkidle")
    if not pg.query_selector(".audit-flag") and not pg.query_selector(".audit-note"):
        fails.append("audit mode showed no flags (expected placeholder warnings)")
    else:
        print("  audit mode: flags rendering")

    if errs:
        fails.append("JS console errors: " + "; ".join(errs[:3]))
    b.close()

print()
if fails:
    for f in fails: print("  FAIL:", f)
    sys.exit(1)
print("SMOKE TEST PASS — catalog renders, all gates hold.")
