"""Fetch a specific lesson verbatim (transcript + doc) by name."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from src.config import EXTRACTED_DIR, TRANSCRIPTS_DIR

TOOL_SCHEMA: dict[str, Any] = {
    "name": "kb_lesson",
    "description": (
        "Return the full text of a specific lesson, by matching a substring of "
        "its title (e.g. 'Troubleshooting', 'Strategy Overview', 'Engagement Lever'). "
        "Returns both the supporting doc and the video transcript if both exist."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "title_contains": {
                "type": "string",
                "description": "Substring of the lesson title (case-insensitive).",
            }
        },
        "required": ["title_contains"],
    },
}


def _match(path: Path, needle: str) -> bool:
    return needle.lower() in path.stem.lower()


def run(title_contains: str) -> str:
    parts: list[str] = []
    for d, label in ((EXTRACTED_DIR, "DOC"), (TRANSCRIPTS_DIR, "TRANSCRIPT")):
        for p in sorted(d.glob("*.md" if d == EXTRACTED_DIR else "*.txt")):
            if _match(p, title_contains):
                parts.append(f"# {label}: {p.name}\n\n{p.read_text(encoding='utf-8')}")
    return "\n\n---\n\n".join(parts) or f"(no lesson matched '{title_contains}')"
