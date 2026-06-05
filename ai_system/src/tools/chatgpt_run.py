"""Drive a ChatGPT browser session via Computer Use.

This is a thin wrapper exposed as a tool — the actual clicking is delegated
to the Computer Use loop in the calling subagent. The tool here just packages
the prompt + retrieval of Satya's Google Doc prompts.
"""
from __future__ import annotations

import urllib.request
from typing import Any

SATYA_PROMPT_DOCS = {
    "video_scripts": "https://docs.google.com/document/d/1gej9uSDnFFB8hJIOgPNyY6WEk2gklhQVGd4CWZGGs7Q/copy",
    "ad_copy": "https://docs.google.com/document/d/1eCExOuyYdxBXItpKsIV2fZ9UGQkVfdZuIKe0tryCARU/copy",
    "targeting": "https://docs.google.com/document/d/1ITlC-XCCbl-0c6JUfzWcOz5QSEsGXkJQv5YiBN9_nx8/copy",
}

TOOL_SCHEMA: dict[str, Any] = {
    "name": "chatgpt_prompt_pack",
    "description": (
        "Return one of Satya's curated ChatGPT prompt packs as plain text "
        "(video scripts, ad copy, or targeting checklist). The calling agent "
        "can then paste this into a ChatGPT session via the computer tool, "
        "OR adapt it directly without going through ChatGPT at all."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "pack": {"type": "string", "enum": ["video_scripts", "ad_copy", "targeting"]},
        },
        "required": ["pack"],
    },
}


def run(pack: str) -> str:
    # Satya's docs are share-link Google Docs; without OAuth we can only
    # link out. Return the URL + a brief reminder of the pack's purpose.
    url = SATYA_PROMPT_DOCS.get(pack)
    if not url:
        return f"(unknown pack: {pack})"
    purpose = {
        "video_scripts": "30-90 sec talking-head scripts, hook-first, captioned.",
        "ad_copy": "Primary text + 5 headlines + 3 descriptions, keyword-loaded.",
        "targeting": "Open-targeting checklist for tier-1 countries on small budgets.",
    }[pack]
    return f"PROMPT PACK: {pack}\nURL (user must visit + copy): {url}\nPURPOSE: {purpose}"
