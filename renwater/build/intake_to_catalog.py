#!/usr/bin/env python3
"""Convert the returned client intake workbook into data/catalog.json.

    python3 build/intake_to_catalog.py REN_Water_SKU_Intake_v1.xlsx

Reads the Products, Variants and "Claims & Approvals" tabs, validates them,
and writes data/catalog.json. Existing placeholder products are dropped —
whatever the client sends becomes the catalog.

Refuses to write if validation fails. Prints a diff summary so you can see
exactly what changes before it goes near the live site.
"""
import json
import pathlib
import sys
from openpyxl import load_workbook

ROOT = pathlib.Path(__file__).resolve().parent.parent
CATALOG = ROOT / "data" / "catalog.json"

VALID_CATEGORIES = {"whole-house", "ro", "softener", "pfas", "well", "replacements", "test-kits"}
EXAMPLE_ROW = 4          # greyed example — never treated as data
FIRST_DATA_ROW = 5
LAST_DATA_ROW = 64       # end of the yellow input range; legend/notes live below

CLAIM_KEYS = {
    "0% APR Financing": "financing",
    "NSF/ANSI Certification": "nsf_certified",
    "Made in America": "made_in_america",
    "120-Day Money-Back": "guarantee_120_day",
    "Limited Lifetime Warranty": "lifetime_warranty",
    "Customer Reviews": "reviews",
}

errors, warnings = [], []


def s(v):
    return str(v).strip() if v is not None and str(v).strip() else None


def num(v, where, field, required=False):
    if v is None or str(v).strip() == "":
        if required:
            errors.append(f"{where}: {field} is required")
        return None
    try:
        return float(str(v).replace("$", "").replace(",", "").strip())
    except ValueError:
        errors.append(f"{where}: {field} '{v}' is not a number")
        return None


def read_products(wb):
    if "Products" not in wb.sheetnames:
        errors.append("workbook has no 'Products' tab")
        return []
    ws = wb["Products"]
    out, seen = [], set()

    for r in range(FIRST_DATA_ROW, min(ws.max_row, LAST_DATA_ROW) + 1):
        sku = s(ws.cell(r, 1).value)
        name = s(ws.cell(r, 2).value)
        if not sku and not name:
            continue
        where = f"Products!row {r}"

        if not sku:
            errors.append(f"{where}: SKU is required (name '{name}')")
            continue
        if not name:
            errors.append(f"{where}: Product Name is required (SKU '{sku}')")
            continue
        if sku in seen:
            errors.append(f"{where}: duplicate SKU '{sku}'")
            continue
        seen.add(sku)

        cat = (s(ws.cell(r, 3).value) or "").lower()
        if cat not in VALID_CATEGORIES:
            errors.append(f"{where}: category '{cat}' not one of {sorted(VALID_CATEGORIES)}")
            continue

        price = num(ws.cell(r, 5).value, where, "Price", required=True)
        feats_raw = s(ws.cell(r, 9).value) or ""
        features = [f.strip(" -•\t") for f in feats_raw.splitlines() if f.strip()]

        status = (s(ws.cell(r, 15).value) or "live").lower()
        if status not in {"live", "draft", "discontinued"}:
            warnings.append(f"{where}: status '{status}' unrecognised — defaulting to 'draft'")
            status = "draft"

        out.append({
            "sku": sku,
            "verified": True,
            "status": status,
            "category": cat,
            "tier": s(ws.cell(r, 4).value),
            "name": name,
            "tagline": s(ws.cell(r, 7).value),
            "badge": s(ws.cell(r, 8).value),
            "price": price,
            "compare_at_price": num(ws.cell(r, 6).value, where, "Compare-at Price"),
            "features": features,
            "specs": {
                "capacity_gallons": num(ws.cell(r, 10).value, where, "Capacity"),
                "flow_rate_gpm": num(ws.cell(r, 11).value, where, "Flow Rate"),
                "bathrooms": s(ws.cell(r, 12).value),
                "dimensions": s(ws.cell(r, 13).value),
                "weight_lbs": num(ws.cell(r, 14).value, where, "Weight"),
            },
            "variants": [],
            "featured": False,
        })
    return out


def attach_variants(wb, products):
    if "Variants" not in wb.sheetnames:
        return
    ws = wb["Variants"]
    index = {p["sku"]: p for p in products}
    for r in range(FIRST_DATA_ROW, min(ws.max_row, LAST_DATA_ROW) + 1):
        parent = s(ws.cell(r, 1).value)
        vsku = s(ws.cell(r, 2).value)
        if not parent and not vsku:
            continue
        where = f"Variants!row {r}"
        if parent not in index:
            errors.append(f"{where}: parent SKU '{parent}' not found in Products tab")
            continue
        if not vsku:
            errors.append(f"{where}: Variant SKU is required")
            continue
        index[parent]["variants"].append({
            "sku": vsku,
            "label": s(ws.cell(r, 3).value) or vsku,
            "sublabel": s(ws.cell(r, 4).value),
            "price": num(ws.cell(r, 5).value, where, "Price", required=True),
            "verified": True,
        })


def read_claims(wb, site):
    if "Claims & Approvals" not in wb.sheetnames:
        warnings.append("no 'Claims & Approvals' tab — all claims stay OFF")
        return
    ws = wb["Claims & Approvals"]
    for r in range(5, ws.max_row + 1):
        label = s(ws.cell(r, 1).value)
        if not label or label not in CLAIM_KEYS:
            continue
        key = CLAIM_KEYS[label]
        approved = (s(ws.cell(r, 3).value) or "").upper() == "YES"
        wording = s(ws.cell(r, 4).value)
        support = s(ws.cell(r, 5).value)
        who = s(ws.cell(r, 6).value)

        if approved and not who:
            errors.append(
                f"Claims!row {r}: '{label}' marked YES but 'Approved by' is blank. "
                "A claim without a named approver does not go live."
            )
            continue

        if key == "financing":
            site["financing"]["enabled"] = approved
            site["financing"]["approved_by"] = who
            site["financing"]["provider"] = support
            if wording:
                site["financing"]["apr_text"] = wording
            if approved and not support:
                errors.append(f"Claims!row {r}: financing approved but no provider named")
        elif key == "reviews":
            site["reviews"]["enabled"] = approved
            site["reviews"]["source"] = support
            if approved and not support:
                errors.append(f"Claims!row {r}: reviews approved but no source named")
        else:
            c = site["claims"][key]
            c["enabled"] = approved
            c["approved_by"] = who
            if wording:
                c["text"] = wording


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    src = pathlib.Path(sys.argv[1])
    if not src.exists():
        print(f"not found: {src}")
        sys.exit(2)

    wb = load_workbook(src, data_only=True)
    catalog = json.loads(CATALOG.read_text())
    old = catalog["products"]

    products = read_products(wb)
    attach_variants(wb, products)
    read_claims(wb, catalog["site"])

    if not products:
        errors.append("no products found — nothing to write")

    if warnings:
        print("\nWARNINGS")
        for w in warnings:
            print("  -", w)

    if errors:
        print("\nVALIDATION FAILED — catalog.json NOT written")
        for e in errors:
            print("  -", e)
        sys.exit(1)

    # mark the first whole-house 'Premium' tier featured, if present
    for p in products:
        if (p.get("tier") or "").lower() == "premium" and p["category"] == "whole-house":
            p["featured"] = True
            break

    catalog["products"] = products
    catalog["_meta"]["generated"] = __import__("datetime").date.today().isoformat()
    catalog["_meta"]["source"] = src.name

    CATALOG.write_text(json.dumps(catalog, indent=2) + "\n")

    print("\nWROTE data/catalog.json")
    print(f"  products: {len(old)} placeholder -> {len(products)} client SKUs")
    by_cat = {}
    for p in products:
        by_cat[p["category"]] = by_cat.get(p["category"], 0) + 1
    for c in sorted(by_cat):
        new = c in {"well", "replacements", "test-kits"}
        print(f"    {c:<14} {by_cat[c]:>3}" + ("   <- new section now populated" if new else ""))
    print(f"  variants: {sum(len(p['variants']) for p in products)}")

    st = catalog["site"]
    on = [k for k, v in st["claims"].items() if v["enabled"]]
    print(f"  financing: {'ON' if st['financing']['enabled'] else 'OFF'}"
          f"   reviews: {'ON' if st['reviews']['enabled'] else 'OFF'}")
    print(f"  claims enabled: {', '.join(on) if on else 'none'}")
    print("\nNext: python3 build/verify_claims.py  then deploy.")


if __name__ == "__main__":
    main()
