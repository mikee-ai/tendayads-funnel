#!/usr/bin/env python3
"""Build the missing download artifacts:
  - leads-tracker.xlsx + .csv
  - ads-tracker.xlsx + .csv
  - support-kit.zip  (printable HTML of all 6 support cards + the templates)
"""
from __future__ import annotations

import csv
import shutil
import zipfile
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path("/media/mikeeshattuk/AI_STORE/Satya Jaganathan - 10 a Day Ads System/build/site")
OUT = ROOT / "downloads"
SUPPORT = ROOT / "support"
OUT.mkdir(parents=True, exist_ok=True)


LEADS_COLS = [
    "first_name", "last_name", "email", "social_link",
    "date_added", "date_first_replied",
    "main_problem", "main_goal",
    "call_booked", "call_status",
    "follow_up_date", "sales_value",
    "source_campaign", "tag", "notes",
]

ADS_DAILY_COLS = [
    "date", "campaign_name", "ad_set", "ad",
    "spend_usd", "impressions",
    "cpm", "ctr", "link_clicks", "cpc",
    "conversions", "cpl", "notes",
]

ADS_CAMPAIGNS_COLS = [
    "campaign_name", "objective", "conversion_location",
    "daily_budget_usd", "lifetime_cap_usd",
    "audience_summary", "start_date", "status", "notes",
]

ADS_CREATIVES_COLS = [
    "ad", "video_file", "hook_angle",
    "ctr", "cpl", "status", "notes",  # status: scale|kill|wait
]


def _header_row(ws, cols):
    fill = PatternFill("solid", fgColor="FF8A3D")
    font = Font(bold=True, color="1A0E02", size=11)
    align = Alignment(vertical="center")
    for i, name in enumerate(cols, 1):
        c = ws.cell(row=1, column=i, value=name)
        c.fill = fill
        c.font = font
        c.alignment = align
        ws.column_dimensions[c.column_letter].width = max(12, len(name) + 4)
    ws.freeze_panes = "A2"


def build_leads_xlsx():
    wb = Workbook()
    ws = wb.active
    ws.title = "leads"
    _header_row(ws, LEADS_COLS)
    # Add a few sample rows so people see the shape
    samples = [
        ["Alex", "Rivera", "alex@example.com", "instagram.com/alexrivera",
         "2026-05-15", "2026-05-15", "Email flow revenue flat", "Double flow revenue in 60 days",
         "Y", "call_scheduled", "2026-05-22", "", "Cycle-1 Day 5 — Variant 1", "warm", "Wants async first"],
        ["Sam", "Tan", "sam@example.com", "linkedin.com/in/samtan",
         "2026-05-16", "2026-05-16", "Launch ROI", "10x launch revenue",
         "N", "client_not_booked", "2026-08-16", "0", "Cycle-1 Day 5 — Variant 2", "cold", "Budget mismatch"],
    ]
    for r, row in enumerate(samples, 2):
        for i, v in enumerate(row, 1):
            ws.cell(row=r, column=i, value=v)
    wb.save(OUT / "leads-tracker.xlsx")


def build_leads_csv():
    with (OUT / "leads-tracker.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(LEADS_COLS)


def build_ads_xlsx():
    wb = Workbook()
    ws1 = wb.active
    ws1.title = "daily"
    _header_row(ws1, ADS_DAILY_COLS)
    samples = [
        ["2026-05-15", "Cycle-1 Day 5", "open-tier1", "Variant 1",
         10.04, 1200, 8.37, 0.0125, 15, 0.67, 2, 5.02, ""],
        ["2026-05-15", "Cycle-1 Day 5", "open-tier1", "Variant 2",
         10.01, 980, 10.21, 0.0061, 6, 1.67, 0, None, "Below CTR threshold"],
    ]
    for r, row in enumerate(samples, 2):
        for i, v in enumerate(row, 1):
            ws1.cell(row=r, column=i, value=v)

    ws2 = wb.create_sheet("campaigns")
    _header_row(ws2, ADS_CAMPAIGNS_COLS)
    ws2.append(["Cycle-1 Day 5", "Engagement", "WhatsApp",
                10, 100, "Tier-1 EN, open targeting, age 28-55",
                "2026-05-16", "active", ""])

    ws3 = wb.create_sheet("creatives")
    _header_row(ws3, ADS_CREATIVES_COLS)
    ws3.append(["Variant 1", "./creatives/v1.mp4", "case study + 40% lift",
                0.0125, 5.02, "wait", "in learning"])
    ws3.append(["Variant 2", "./creatives/v2.mp4", "contrarian opener",
                0.0061, None, "kill", "weak hook"])
    ws3.append(["Variant 3", "./creatives/v3.mp4", "behind-the-scenes",
                None, None, "wait", "not enough data"])

    wb.save(OUT / "ads-tracker.xlsx")


def build_ads_csv():
    with (OUT / "ads-tracker.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(ADS_DAILY_COLS)


def build_support_kit():
    """A zip of the 6 printable support cards + both tracker templates +
    a short README."""
    zip_path = OUT / "support-kit.zip"
    cards = [
        "troubleshooting-flowchart.html",
        "whatsapp-6-step-card.html",
        "policy-lint-checklist.html",
        "prompt-packs.html",
        "dashboard-templates.html",
        "pricing-calculator.html",
    ]
    readme = """# Support kit

Six printable HTML cards + two spreadsheet templates for the 10dayads
freelancer ad system.

Cards (open in any browser, Cmd/Ctrl-P to print):
  troubleshooting-flowchart.html  — the CPM/CTR/CPC/CPL ladder
  whatsapp-6-step-card.html       — the lead qualification script
  policy-lint-checklist.html      — what to scrub from every ad
  prompt-packs.html               — paste-ready AI prompts
  dashboard-templates.html        — column schemas + setup
  pricing-calculator.html         — interactive (needs a browser)

Templates (open in Sheets or Excel):
  leads-tracker.xlsx              — lead funnel tracker
  ads-tracker.xlsx                — per-campaign metrics + creatives status

These pair with the free course at https://10dayads.mikee.ai/
"""
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for c in cards:
            src = SUPPORT / c
            if src.exists():
                z.write(src, arcname=f"support-kit/cards/{c}")
        for asset in ("leads-tracker.xlsx", "ads-tracker.xlsx"):
            p = OUT / asset
            if p.exists():
                z.write(p, arcname=f"support-kit/{asset}")
        z.writestr("support-kit/README.txt", readme)
    print(f"  -> {zip_path.name}")


def main():
    print("Building download artifacts...")
    build_leads_xlsx(); print("  -> leads-tracker.xlsx")
    build_leads_csv();  print("  -> leads-tracker.csv")
    build_ads_xlsx();   print("  -> ads-tracker.xlsx")
    build_ads_csv();    print("  -> ads-tracker.csv")
    build_support_kit()


if __name__ == "__main__":
    main()
