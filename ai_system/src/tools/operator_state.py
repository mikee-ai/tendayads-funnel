"""Read/write the user's MOAT.md — the source of truth for every subagent."""
from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from src.config import MOAT_FILE

TEMPLATE = """# MOAT — Master Operator Action Truth

> Edit by hand or via the PMF Coach. Every subagent reads from this.
> Last updated: never

## Niche

## Signature Package — TBD

## Introductory Package — TBD

## Retainer — TBD

## Revenue plan

## 5 Profit Levers — applied

## Existing clients

## Ads — currently running
"""


READ_SCHEMA: dict[str, Any] = {
    "name": "operator_state_read",
    "description": "Return the user's MOAT.md (or a single section of it).",
    "input_schema": {
        "type": "object",
        "properties": {
            "section": {
                "type": "string",
                "description": (
                    "Optional section header to return (e.g. 'Signature Package'). "
                    "Omit to return the whole file."
                ),
            }
        },
    },
}

UPDATE_SCHEMA: dict[str, Any] = {
    "name": "operator_state_update_section",
    "description": (
        "Replace the body of one section in MOAT.md. Creates the section if "
        "absent. Section headers are matched on substring, case-insensitive."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "section": {"type": "string", "description": "Section header (e.g. 'Niche')."},
            "body": {"type": "string", "description": "New markdown body for that section."},
        },
        "required": ["section", "body"],
    },
}


def _load() -> str:
    if not MOAT_FILE.exists():
        MOAT_FILE.parent.mkdir(parents=True, exist_ok=True)
        MOAT_FILE.write_text(TEMPLATE, encoding="utf-8")
    return MOAT_FILE.read_text(encoding="utf-8")


def _save(text: str) -> None:
    stamped = re.sub(
        r"Last updated:.*",
        f"Last updated: {datetime.utcnow().isoformat(timespec='seconds')}Z",
        text,
    )
    MOAT_FILE.write_text(stamped, encoding="utf-8")


def read(section: str | None = None) -> str:
    text = _load()
    if not section:
        return text
    pattern = re.compile(rf"(?ms)^##\s+.*{re.escape(section)}.*$\n(.*?)(?=^##\s+|\Z)", re.I)
    m = pattern.search(text)
    return m.group(1).strip() if m else f"(section '{section}' not found)"


def update_section(section: str, body: str) -> str:
    text = _load()
    pattern = re.compile(rf"(?ms)(^##\s+.*{re.escape(section)}.*$\n)(.*?)(?=^##\s+|\Z)", re.I)
    body = body.rstrip() + "\n\n"
    if pattern.search(text):
        text = pattern.sub(lambda m: m.group(1) + body, text)
    else:
        text = text.rstrip() + f"\n\n## {section}\n\n{body}"
    _save(text)
    return f"updated section '{section}' ({len(body)} chars)"
