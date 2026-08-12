#!/usr/bin/env python3
"""Build the REN Water SKU + Claims intake workbook.

Columns map 1:1 to data/catalog.json so the returned sheet converts straight
into the live site with no re-keying.
"""
import pathlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

OUT = pathlib.Path("/mnt/user-data/outputs/REN_Water_SKU_Intake_v1.xlsx")
OUT.parent.mkdir(parents=True, exist_ok=True)

NAVY = "0A2540"
BLUE = "1273D4"
SKY = "EAF3FB"
YELLOW = "FFFF00"
GREY = "F2F4F7"

F = "Arial"
h1 = Font(name=F, size=16, bold=True, color=NAVY)
h2 = Font(name=F, size=11, bold=True, color="FFFFFF")
body = Font(name=F, size=10)
bodyb = Font(name=F, size=10, bold=True)
note = Font(name=F, size=9, italic=True, color="5B7085")
ex = Font(name=F, size=10, italic=True, color="7A8A99")

hdr_fill = PatternFill("solid", fgColor=NAVY)
sky_fill = PatternFill("solid", fgColor=SKY)
yel_fill = PatternFill("solid", fgColor=YELLOW)
grey_fill = PatternFill("solid", fgColor=GREY)

thin = Side(style="thin", color="D0D8E0")
box = Border(left=thin, right=thin, top=thin, bottom=thin)

wb = Workbook()

# =========================================================================
# 1. START HERE
# =========================================================================
ws = wb.active
ws.title = "START HERE"
ws.sheet_view.showGridLines = False

rows = [
    ("REN Water — Product & Claims Intake", h1, None),
    ("Prepared by First Deploy AI  ·  a AgentHive Inc. company  ·  August 5, 2026", note, None),
    ("", None, None),
    ("What this is", bodyb, None),
    ("Your rebuilt site is built and running. Every product on it now reads from a single data file.", body, None),
    ("Fill in the two yellow tabs below and we load them straight into the live site — no re-typing,", body, None),
    ("no back-and-forth, no risk of a typo landing on your storefront.", body, None),
    ("", None, None),
    ("What we need from you", bodyb, None),
    ("1.  Products tab — every SKU you sell, with real prices and specs.", body, None),
    ("     Three categories are already built and waiting for data: Well Water Systems,", body, None),
    ("     Replacement Filters & Media, and Water Test Kits. Those sections are live on the site", body, None),
    ("     right now showing a 'coming soon' state — they fill in the moment you send SKUs.", body, None),
    ("", None, None),
    ("2.  Claims & Approvals tab — this one matters. We removed several claims from the site", body, None),
    ("     that we could not verify, including financing, NSF certification, and warranty wording.", body, None),
    ("     Nothing goes back on your site until you confirm it in writing here.", body, None),
    ("", None, None),
    ("How to fill it in", bodyb, None),
    ("•  Yellow cells are yours to fill. Everything else is ours.", body, None),
    ("•  Row 4 on each tab is a greyed-out EXAMPLE showing the format. Don't edit or delete it —", body, None),
    ("   just start typing on row 5.", body, None),
    ("•  Leave a cell blank if you genuinely don't have the number. Blank is fine. A guess is not —", body, None),
    ("   we'd rather show nothing than something we can't stand behind.", body, None),
    ("•  Prices: numbers only, no dollar signs (1899, not $1,899).", body, None),
    ("", None, None),
    ("Turnaround", bodyb, None),
    ("Send this back and your SKUs are live on the preview site the same day.", body, None),
    ("", None, None),
    ("Questions on any row — reply to this email and we'll sort it out.", note, None),
]
for i, (text, font, fill) in enumerate(rows, start=1):
    c = ws.cell(row=i, column=1, value=text)
    if font:
        c.font = font
    if fill:
        c.fill = fill
ws.column_dimensions["A"].width = 108


def build_sheet(ws, title, headers, widths, example, notes_row):
    ws.sheet_view.showGridLines = False
    c = ws.cell(row=1, column=1, value=title)
    c.font = h1
    ws.cell(row=2, column=1, value=notes_row).font = note

    for j, htext in enumerate(headers, start=1):
        cell = ws.cell(row=3, column=j, value=htext)
        cell.font = h2
        cell.fill = hdr_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = box
        ws.column_dimensions[get_column_letter(j)].width = widths[j - 1]
    ws.row_dimensions[3].height = 32

    # example row (greyed, italic — do not treat as data)
    for j, val in enumerate(example, start=1):
        cell = ws.cell(row=4, column=j, value=val)
        cell.font = ex
        cell.fill = grey_fill
        cell.border = box
        cell.alignment = Alignment(vertical="top", wrap_text=True)

    # 60 blank input rows, yellow
    for r in range(5, 65):
        for j in range(1, len(headers) + 1):
            cell = ws.cell(row=r, column=j)
            cell.fill = yel_fill
            cell.border = box
            cell.font = body
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    ws.freeze_panes = "A4"


# =========================================================================
# 2. Products
# =========================================================================
ws = wb.create_sheet("Products")
headers = [
    "SKU *", "Product Name *", "Category *", "Tier", "Price (USD) *",
    "Compare-at Price", "Short Tagline", "Badge / Label",
    "Key Features (one per line)", "Capacity (gallons)", "Flow Rate (GPM)",
    "Bathrooms Served", "Dimensions", "Weight (lbs)", "Status *",
]
widths = [18, 26, 16, 12, 13, 15, 30, 16, 40, 16, 13, 15, 18, 12, 11]
example = [
    "REN-WH-PRM-01", "Premium Whole-House", "whole-house", "Premium", 1899,
    2149, "Advanced multi-stage filtration", "Most popular",
    "Dedicated lead & heavy-metal stage\nSalt-free scale protection\nOptional UV",
    1000000, 12, "3-5", '52" H x 12" W', 145, "live",
]
build_sheet(
    ws, "Products — every SKU you sell", headers, widths, example,
    "Row 4 is an example. Start typing on row 5. * = required. Prices as plain numbers.",
)

cat_dv = DataValidation(
    type="list",
    formula1='"whole-house,ro,softener,pfas,well,replacements,test-kits"',
    allow_blank=True,
    showDropDown=False,
)
cat_dv.error = "Pick one of the listed categories."
cat_dv.errorTitle = "Invalid category"
ws.add_data_validation(cat_dv)
cat_dv.add(f"C5:C64")

st_dv = DataValidation(type="list", formula1='"live,draft,discontinued"', allow_blank=True, showDropDown=False)
ws.add_data_validation(st_dv)
st_dv.add(f"O5:O64")

r = 66
ws.cell(row=r, column=1, value="Category codes:").font = bodyb
for i, (code, label) in enumerate([
    ("whole-house", "Whole-House Systems"), ("ro", "Reverse Osmosis"),
    ("softener", "Salt-Free Softeners"), ("pfas", "PFAS Systems"),
    ("well", "Well Water Systems  ← section built, awaiting your SKUs"),
    ("replacements", "Replacement Filters & Media  ← section built, awaiting your SKUs"),
    ("test-kits", "Water Test Kits  ← section built, awaiting your SKUs"),
]):
    ws.cell(row=r + 1 + i, column=1, value=code).font = body
    ws.cell(row=r + 1 + i, column=2, value=label).font = body

# =========================================================================
# 3. Variants
# =========================================================================
ws = wb.create_sheet("Variants")
headers = ["Parent SKU *", "Variant SKU *", "Option Label *", "Sub-label", "Price (USD) *"]
widths = [20, 22, 26, 30, 14]
example = ["REN-WH-PRM-01", "REN-WH-PRM-01-UV", "+ UV Purification", "Bacteria protection", 2199]
build_sheet(
    ws, "Variants — configurable options", headers, widths, example,
    "Only if a product has selectable options (e.g. +UV, +PFAS stage). Skip this tab otherwise.",
)

# =========================================================================
# 4. Claims & Approvals
# =========================================================================
ws = wb.create_sheet("Claims & Approvals")
ws.sheet_view.showGridLines = False
ws.cell(row=1, column=1, value="Claims & Approvals — written sign-off required").font = h1
ws.cell(row=2, column=1,
        value="These claims were on the v1 site. We have switched every one of them OFF until you confirm it. "
              "Nothing here goes live on renwater.com without your yes.").font = note
ws.merge_cells("A2:F2")

heads = ["Claim", "What the site would say", "Approve? (YES/NO)", "Your exact wording (if different)",
         "Supporting doc / provider", "Approved by (name & date)"]
w = [26, 44, 17, 40, 28, 26]
for j, htext in enumerate(heads, start=1):
    cell = ws.cell(row=4, column=j, value=htext)
    cell.font = h2
    cell.fill = hdr_fill
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = box
    ws.column_dimensions[get_column_letter(j)].width = w[j - 1]
ws.row_dimensions[4].height = 32

claims = [
    ("NSF/ANSI Certification", "Components tested and certified to NSF/ANSI standards.",
     "Need the actual standard numbers (e.g. 42, 53, 401) and certificates. Competitors cite specifics — we should too."),
    ("Made in America", "Engineered and assembled in the U.S.",
     "FTC requires 'all or virtually all' domestic content for this claim. Please confirm."),
    ("120-Day Money-Back", "Full refund within 120 days of delivery.",
     "Confirm the exact window and any conditions."),
    ("Limited Lifetime Warranty", "Tanks and valves covered against defects for as long as you own the system.",
     "Your proposal says LIMITED lifetime. v1 site said 'Lifetime Warranty' unqualified. Send exact warranty language."),
    ("Customer Reviews", "Star ratings and customer testimonials.",
     "v1 contained placeholder testimonials — all removed. Real reviews only, from Trustpilot / Judge.me / Google."),
    ("Aggregate Rating", "e.g. '4.8 / 5 from X reviews'",
     "Renders automatically once a verified review source is connected. Cannot be entered manually."),
]
r = 5
for name, says, why in claims:
    ws.cell(row=r, column=1, value=name).font = bodyb
    ws.cell(row=r, column=2, value=says).font = body
    for j in range(1, 7):
        cell = ws.cell(row=r, column=j)
        cell.border = box
        cell.alignment = Alignment(vertical="top", wrap_text=True)
        if j >= 3:
            cell.fill = yel_fill
            cell.font = body
    ws.row_dimensions[r].height = 34
    r += 1
    ws.cell(row=r, column=2, value="↳ " + why).font = note
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=6)
    ws.cell(row=r, column=2).alignment = Alignment(vertical="top", wrap_text=True)
    ws.row_dimensions[r].height = 26
    r += 1

yn = DataValidation(type="list", formula1='"YES,NO"', allow_blank=True, showDropDown=False)
ws.add_data_validation(yn)
yn.add(f"C5:C{r}")

ws.cell(row=r + 1, column=1,
        value="Every claim left blank or marked NO stays off the site. That is the safe default and costs you nothing.").font = note
ws.merge_cells(start_row=r + 1, start_column=1, end_row=r + 1, end_column=6)
ws.cell(row=r + 3, column=1, value="Already settled — no action needed").font = bodyb
ws.cell(row=r + 4, column=1,
        value="Financing: confirmed you run your own Affirm merchant account. Affirm is live on the site now. "
              "One open item — if your Affirm program is specifically 0% APR, send us that confirmation and we "
              "will say so on the page. Until then the site says 'Pay over time with Affirm' and states no rate.").font = note
ws.merge_cells(start_row=r + 4, start_column=1, end_row=r + 6, end_column=6)
ws.cell(row=r + 4, column=1).alignment = Alignment(vertical="top", wrap_text=True)
ws.merge_cells(start_row=r + 1, start_column=1, end_row=r + 1, end_column=6)

wb.save(OUT)
print(f"wrote {OUT}")
