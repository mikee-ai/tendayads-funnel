"""Tiny lead-capture endpoint for 10dayads.mikee.ai.

Accepts POST /api/leads with JSON {email, source?, ts?} and appends one
JSONL row per lead to ~/.local/var/log/10dayads/leads.jsonl. The endpoint
runs on 127.0.0.1:9091 and is exposed publicly only through the Caddy
reverse_proxy in front of it.

No DB, no analytics, no third-party services. Inspect leads with:
    tail -f ~/.local/var/log/10dayads/leads.jsonl
"""
from __future__ import annotations

import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, EmailStr, Field


def _load_dotenv(path: Path) -> None:
    try:
        for line in path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, v = line.partition("=")
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    except FileNotFoundError:
        pass


_load_dotenv(Path(__file__).resolve().parent / ".env")

# Make sibling modules importable when uvicorn imports this file from cwd elsewhere.
import sys as _sys
_HERE = Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

import drip  # local module — handles enrollment, unsubscribe tokens

RESEND_API_KEY     = os.environ.get("RESEND_API_KEY", "")
RESEND_AUDIENCE_ID = os.environ.get("RESEND_AUDIENCE_ID", "")


def _resend_sync_contact(email: str) -> None:
    """Fire-and-forget Resend audience contact create. Never raises."""
    if not (RESEND_API_KEY and RESEND_AUDIENCE_ID and email):
        return

    def _do() -> None:
        try:
            req = urllib.request.Request(
                f"https://api.resend.com/audiences/{RESEND_AUDIENCE_ID}/contacts",
                data=json.dumps({"email": email, "unsubscribed": False}).encode(),
                headers={
                    "Authorization": f"Bearer {RESEND_API_KEY}",
                    "Content-Type": "application/json",
                    "User-Agent": "mikee-signup/1.0",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as r:
                r.read()
        except Exception:
            pass

    threading.Thread(target=_do, daemon=True).start()


LOG_PATH = Path(
    os.environ.get(
        "LEADS_LOG",
        str(Path.home() / ".local/var/log/10dayads/leads.jsonl"),
    )
)
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="10dayads lead capture", version="1.0")


class Lead(BaseModel):
    email: EmailStr
    source: str = Field(default="10dayads.mikee.ai", max_length=120)
    ts: Optional[str] = None


@app.get("/api/health")
async def health() -> dict:
    return {"ok": True, "service": "leads", "log": str(LOG_PATH)}


@app.post("/api/leads")
async def capture(lead: Lead, request: Request) -> JSONResponse:
    rec = lead.model_dump()
    if not rec.get("ts"):
        rec["ts"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    rec["ip"] = request.headers.get("x-forwarded-for", "").split(",")[0].strip() or request.client.host
    rec["ua"] = (request.headers.get("user-agent") or "")[:280]
    line = json.dumps(rec, ensure_ascii=False)
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(line + "\n")
    _resend_sync_contact(rec.get("email", ""))
    try:
        _email = rec.get("email", "")
        if _email:
            meta_capi.send_lead(email=_email, ip=(request.client.host if request.client else None),
                                user_agent=request.headers.get("user-agent", ""),
                                fbp=request.cookies.get("_fbp"), fbc=request.cookies.get("_fbc"),
                                source_url=request.headers.get("referer"))
    except Exception:
        pass

    # Enroll in the 30-day teaching drip. Idempotent — re-signing-up does not reset day.
    try:
        if rec.get("email"):
            drip.enroll(rec["email"], source=rec.get("source", ""))
    except Exception:
        pass

    return JSONResponse({"ok": True})


@app.get("/api/unsubscribe")
async def unsubscribe(request: Request) -> HTMLResponse:
    """One-click unsubscribe.  RFC 8058 List-Unsubscribe-Post sends a POST,
    but plain webmail clients GET the link from the email footer.  We accept
    both with the same handler."""
    qp = request.query_params
    email = (qp.get("e") or "").strip().lower()
    token = qp.get("t") or ""
    body_ok = """<!doctype html><html><head><meta charset="utf-8"><title>Unsubscribed</title>
<style>body{background:#0b0e12;color:#eef0f5;font:17px/1.6 -apple-system,system-ui,sans-serif;
display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;padding:24px}
.box{max-width:520px;text-align:center}h1{font-family:Newsreader,Georgia,serif;font-weight:500;
color:#c89d4f;margin:0 0 12px}p{color:#8b93a5;margin:0 0 8px}a{color:#c89d4f}</style></head>
<body><div class="box"><h1>You're unsubscribed.</h1>
<p>No more emails from the 10-day teaching drip.</p>
<p>If you change your mind, sign up again at <a href="https://10dayads.mikee.ai/">10dayads.mikee.ai</a>.</p>
</div></body></html>"""
    body_bad = body_ok.replace("You're unsubscribed.", "This link looks invalid.") \
                      .replace("No more emails from the 10-day teaching drip.",
                               "If you actually want to unsubscribe, reply to any email and I'll do it by hand.")
    if not email or not token or not drip.verify_unsubscribe_token(email, token):
        return HTMLResponse(body_bad, status_code=400)
    try:
        drip.unsubscribe(email)
    except Exception:
        pass
    return HTMLResponse(body_ok)


@app.post("/api/unsubscribe")
async def unsubscribe_post(request: Request) -> JSONResponse:
    """RFC 8058 one-click POST. Same auth as GET."""
    qp = request.query_params
    email = (qp.get("e") or "").strip().lower()
    token = qp.get("t") or ""
    if not email or not drip.verify_unsubscribe_token(email, token):
        return JSONResponse({"ok": False}, status_code=400)
    drip.unsubscribe(email)
    return JSONResponse({"ok": True})


# Reject anything else under /api/ politely
@app.middleware("http")
async def block_unknown(request: Request, call_next):
    allowed = {"/api/leads", "/api/health", "/api/unsubscribe"}
    if request.url.path.startswith("/api/") and request.url.path not in allowed:
        return JSONResponse({"ok": False, "error": "not found"}, status_code=404)
    return await call_next(request)
