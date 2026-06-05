"""`pmf` CLI — the user-facing entry point."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Annotated, Optional

import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from src.agents import loop, registry
from src.browser import session as browser_session
from src.config import ACCOUNTS, MOAT_FILE, SETTINGS

app = typer.Typer(no_args_is_help=True, add_completion=False)
console = Console()


def _check_key() -> None:
    if not ACCOUNTS.anthropic_api_key:
        console.print("[red]ANTHROPIC_API_KEY missing.[/red] Set it in env or in config/accounts.yaml")
        raise typer.Exit(1)


@app.command()
def init() -> None:
    """One-time setup: build the RAG index and create a blank MOAT.md."""
    from src.rag import index as rag_index
    rag_index.rebuild(force=False)
    MOAT_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not MOAT_FILE.exists():
        from src.tools.operator_state import _load
        _load()
    console.print(f"[green]✓[/green] RAG index built, MOAT.md ready at {MOAT_FILE}")


@app.command()
def coach() -> None:
    """Run the PMF Coach interactively."""
    _check_key()
    console.print(Panel.fit("PMF Coach — let's get your packages dialed in.", style="cyan"))
    while True:
        user = typer.prompt("\nyou", default="", show_default=False)
        if not user.strip():
            continue
        if user.strip().lower() in {"/quit", "/q", "exit"}:
            break
        reply = loop.run(registry.OFFER_COACH, user)
        console.print(Markdown(reply))


@app.command("write-ads")
def write_ads(
    n: int = typer.Option(3, help="How many variants to produce."),
    style: str = typer.Option("talking-head", help="talking-head|case-study|tutorial|behind-the-scenes"),
    out: Path = typer.Option(Path("data/artifacts/ads_draft.md"), help="Output file."),
) -> None:
    """Generate ad creative + copy from MOAT.md."""
    _check_key()
    moat = MOAT_FILE.read_text(encoding="utf-8") if MOAT_FILE.exists() else "(empty)"
    prompt = (
        f"Generate {n} ad variants in `{style}` style for the offer described "
        f"in this MOAT.md. Use the doctrine + my offer; do not invent details "
        f"not in MOAT.\n\n---\n\n{moat}"
    )
    reply = loop.run(registry.AD_WRITER, prompt)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(reply, encoding="utf-8")
    console.print(Markdown(reply))
    console.print(f"\n[green]✓[/green] saved → {out}")


@app.command()
def launch(
    creative: Path = typer.Option(..., help="Path to your video creative."),
    budget: float = typer.Option(10.0, help="Daily budget USD."),
    name: str = typer.Option("PMF-Agent Campaign", help="Campaign name."),
    ad_account: Optional[str] = typer.Option(None, help="Meta ad account id (act_...)."),
) -> None:
    """Open a real Chromium and launch a campaign in Meta Ads Manager."""
    _check_key()
    if budget > SETTINGS.spend_cap_daily_usd:
        console.print(f"[red]Refused:[/red] budget ${budget} exceeds spend cap ${SETTINGS.spend_cap_daily_usd}")
        raise typer.Exit(1)

    moat = MOAT_FILE.read_text(encoding="utf-8") if MOAT_FILE.exists() else "(empty)"
    ad_acc = ad_account or (ACCOUNTS.meta_ad_account_ids[0] if ACCOUNTS.meta_ad_account_ids else "")
    if not ad_acc:
        console.print("[red]No Meta ad account configured.[/red] Add one in config/accounts.yaml")
        raise typer.Exit(1)
    if not creative.exists():
        console.print(f"[red]Creative not found:[/red] {creative}")
        raise typer.Exit(1)

    payload = {
        "creative_path": str(creative.resolve()),
        "daily_budget_usd": budget,
        "campaign_name": name,
        "ad_account_id": ad_acc,
        "page_id": ACCOUNTS.meta_page_id,
        "whatsapp_number": ACCOUNTS.whatsapp_number,
        "conversion": "whatsapp",
    }
    msg = (
        "Launch this campaign in Meta Ads Manager. Follow the WhatsApp-conversion "
        f"flow exactly. Here is the launch payload:\n\n```json\n{json.dumps(payload, indent=2)}\n```\n\n"
        f"Refer to my offer + niche below when fields like 'campaign name fallback' or 'ad set name' need disambiguation.\n\n---\n\n{moat}"
    )

    with browser_session.launch(ACCOUNTS.meta_profile_dir, "https://adsmanager.facebook.com",
                                 title="PMF-Agent-Meta") as sess:
        sess.focus()
        reply = loop.run(registry.CAMPAIGN_LAUNCHER, msg)
        console.print(Markdown(reply))


@app.command()
def leads(
    inbox: str = typer.Option("whatsapp", help="whatsapp | instant_form"),
) -> None:
    """Triage new leads through Satya's 6-step script."""
    _check_key()
    msg = f"Process new {inbox} leads using Satya's 6-step script. Show me each draft reply before sending."
    with browser_session.launch(ACCOUNTS.whatsapp_profile_dir, "https://web.whatsapp.com",
                                 title="PMF-Agent-WA") as sess:
        sess.focus()
        reply = loop.run(registry.LEAD_RESPONDER, msg)
        console.print(Markdown(reply))


@app.command()
def monitor(
    daemon: bool = typer.Option(False, help="Loop forever, run once per morning."),
) -> None:
    """Read the ads dashboard and produce today's report."""
    _check_key()
    import time as _t
    while True:
        reply = loop.run(registry.DASHBOARD_ANALYST,
                         "Read the dashboard and produce today's report. Apply auto-mode fixes if enabled.")
        console.print(Markdown(reply))
        if not daemon:
            break
        _t.sleep(60 * 60 * 6)        # check every 6h


@app.command()
def chat() -> None:
    """Free-form chat with the orchestrator (the knowledge brain)."""
    _check_key()
    console.print(Panel.fit("PMF Operator — ask me anything about Satya's courses or your business.", style="cyan"))
    while True:
        user = typer.prompt("\nyou", default="", show_default=False)
        if not user.strip():
            continue
        if user.strip().lower() in {"/quit", "/q", "exit"}:
            break
        reply = loop.run(registry.ORCHESTRATOR, user)
        console.print(Markdown(reply))


if __name__ == "__main__":
    app()
