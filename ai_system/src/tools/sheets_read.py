"""Read Satya's Ads & Leads tracking Google Sheets via gspread.

Both sheets are user-copied templates; the schemas match the originals so
we can address columns by name.
"""
from __future__ import annotations

import json
from typing import Any

from src.config import ACCOUNTS

TOOL_SCHEMA: dict[str, Any] = {
    "name": "sheets_read",
    "description": (
        "Read the user's Google Sheets dashboards. Use `which='ads'` for the "
        "Ads Tracking Dashboard (per-campaign spend/leads/CPL), and "
        "`which='leads'` for the Leads & Sales Tracking Dashboard."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "which": {"type": "string", "enum": ["ads", "leads"]},
            "since_days": {"type": "integer", "default": 7,
                           "description": "Limit rows to the last N days."},
        },
        "required": ["which"],
    },
}


def _client():
    import gspread
    from google.oauth2.service_account import Credentials
    creds = Credentials.from_service_account_file(
        str(ACCOUNTS.google_oauth_creds),
        scopes=[
            "https://www.googleapis.com/auth/spreadsheets.readonly",
            "https://www.googleapis.com/auth/drive.readonly",
        ],
    )
    return gspread.authorize(creds)


def run(which: str, since_days: int = 7) -> str:
    sheet_id = (
        ACCOUNTS.ads_dashboard_sheet_id if which == "ads" else ACCOUNTS.leads_dashboard_sheet_id
    )
    if not sheet_id:
        return f"(no sheet id configured for '{which}' — add it to config/accounts.yaml)"
    gc = _client()
    sh = gc.open_by_key(sheet_id)
    out: dict[str, list[dict[str, Any]]] = {}
    for ws in sh.worksheets():
        records = ws.get_all_records()
        if since_days:
            from datetime import datetime, timedelta
            cutoff = datetime.utcnow() - timedelta(days=since_days)
            def _ok(r: dict[str, Any]) -> bool:
                for key in ("Date Added", "Date", "date"):
                    v = r.get(key)
                    if not v:
                        continue
                    try:
                        return datetime.fromisoformat(str(v)[:19]) >= cutoff
                    except Exception:
                        return True
                return True
            records = [r for r in records if _ok(r)]
        out[ws.title] = records
    return json.dumps(out, default=str, indent=2)
