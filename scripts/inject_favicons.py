#!/usr/bin/env python3
"""Inject favicon links into every HTML page (idempotent)."""
from __future__ import annotations

import re
from pathlib import Path

SITE = Path("/media/mikeeshattuk/AI_STORE/Satya Jaganathan - 10 a Day Ads System/build/site")

ICON_BLOCK = """  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
  <link rel="apple-touch-icon" sizes="180x180" href="/favicon-180.png">
"""

# match the existing fonts.googleapis preconnect — inject before it
ANCHOR = '<link rel="preconnect" href="https://fonts.googleapis.com">'

# detection: if any favicon link already present, skip
HAS_FAVICON = re.compile(r'rel=["\']icon["\']', re.I)


def main() -> None:
    touched = 0
    for p in sorted(SITE.rglob("*.html")):
        text = p.read_text(encoding="utf-8")
        if HAS_FAVICON.search(text):
            continue
        if ANCHOR not in text:
            # No anchor — inject before </head>
            new = text.replace("</head>", f"{ICON_BLOCK}</head>", 1)
        else:
            new = text.replace(ANCHOR, ICON_BLOCK + "  " + ANCHOR, 1)
        if new != text:
            p.write_text(new, encoding="utf-8")
            touched += 1
            print(f"  + {p.relative_to(SITE)}")
    print(f"\nupdated {touched} files")


if __name__ == "__main__":
    main()
