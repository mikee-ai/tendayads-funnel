"""Knowledge-base search tool. Exposed to every subagent."""
from __future__ import annotations

from typing import Any

from src.rag.query import format_hits, search

TOOL_SCHEMA: dict[str, Any] = {
    "name": "kb_search",
    "description": (
        "Search Satya Jaganathan's $10/Day Ads and PMF course materials. "
        "Returns up to k relevant passages from verbatim video transcripts "
        "and supporting documents. Use this before answering any question "
        "where Satya's own teaching matters."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "Natural-language query."},
            "k": {"type": "integer", "default": 6, "description": "How many passages to return."},
            "kind": {
                "type": "string",
                "enum": ["transcript", "doc"],
                "description": "Restrict to video transcripts or written docs.",
            },
            "module_contains": {
                "type": "string",
                "description": (
                    "Restrict to passages whose module name contains this substring "
                    "(e.g. '10Day_Ads_System', 'PROFIT_MULTIPLIER', 'MAXIMIZE_YOUR_PROFITS')."
                ),
            },
        },
        "required": ["query"],
    },
}


def run(query: str, k: int = 6, kind: str | None = None, module_contains: str | None = None) -> str:
    hits = search(query, k=k, kind=kind, module_contains=module_contains)
    return format_hits(hits)
