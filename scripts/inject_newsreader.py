#!/usr/bin/env python3
"""Add Newsreader to the Google Fonts URL in every HTML head (idempotent)."""
from __future__ import annotations

from pathlib import Path

SITE = Path("/media/mikeeshattuk/AI_STORE/Satya Jaganathan - 10 a Day Ads System/build/site")

OLD = (
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
    'family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap">'
)
NEW = (
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
    'family=Inter:wght@400;500;600;700;800'
    '&family=JetBrains+Mono:wght@400;500'
    '&family=Newsreader:opsz,ital,wght@6..72,0,400..600;6..72,1,400..600'
    '&display=swap">'
)


def main() -> None:
    touched = 0
    skipped = 0
    for p in sorted(SITE.rglob("*.html")):
        text = p.read_text(encoding="utf-8")
        if "family=Newsreader" in text:
            skipped += 1
            continue
        if OLD in text:
            p.write_text(text.replace(OLD, NEW), encoding="utf-8")
            print(f"  + {p.relative_to(SITE)}")
            touched += 1
        else:
            # Best-effort: insert Newsreader into any Google Fonts link present
            import re
            m = re.search(
                r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2\?[^"]+">',
                text,
            )
            if m:
                old = m.group(0)
                if "Newsreader" in old:
                    skipped += 1
                    continue
                new = old.replace(
                    "&display=swap",
                    "&family=Newsreader:opsz,ital,wght@6..72,0,400..600;6..72,1,400..600&display=swap",
                )
                if new == old:
                    print(f"  ? {p.relative_to(SITE)} — could not inject")
                    continue
                p.write_text(text.replace(old, new), encoding="utf-8")
                print(f"  ~ {p.relative_to(SITE)}")
                touched += 1
            else:
                print(f"  ? {p.relative_to(SITE)} — no fonts link found")
    print(f"\nupdated {touched}, skipped {skipped}")


if __name__ == "__main__":
    main()
