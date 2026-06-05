#!/usr/bin/env python3
"""Audit the static site for broken internal links + missing assets."""
from __future__ import annotations

import re
import sys
from pathlib import Path

SITE = Path("/media/mikeeshattuk/AI_STORE/Satya Jaganathan - 10 a Day Ads System/build/site")

href_re = re.compile(r'(?:href|src)\s*=\s*["\']([^"\']+)["\']', re.I)
url_re = re.compile(r'url\(([^)]+)\)', re.I)

issues: list[str] = []
ok = 0
total_links = 0


def check_target(target: str, source: Path) -> None:
    global ok, total_links
    if target.startswith(("#", "mailto:", "tel:", "javascript:", "data:")):
        return
    if target.startswith(("http://", "https://", "//")):
        return  # external — skip
    # Strip query / fragment
    target_clean = target.split("?", 1)[0].split("#", 1)[0].strip().strip("'\"")
    if not target_clean:
        return
    total_links += 1
    if target_clean.startswith("/"):
        path = SITE / target_clean.lstrip("/")
    else:
        path = (source.parent / target_clean).resolve()
    if path.is_dir():
        # Directory link — expect index.html
        if (path / "index.html").exists():
            ok += 1
        else:
            issues.append(f"  [DIR no-index] {source.relative_to(SITE)} → {target_clean}")
    elif path.exists():
        ok += 1
    elif (path.parent / (path.name + "index.html")).exists():
        ok += 1
    elif path.suffix == "" and (Path(str(path) + "/index.html")).exists():
        ok += 1
    else:
        issues.append(f"  [MISSING] {source.relative_to(SITE)} → {target_clean}  (looked at {path})")


def main() -> int:
    html_files = sorted(SITE.rglob("*.html"))
    print(f"Auditing {len(html_files)} HTML files...")
    for p in html_files:
        text = p.read_text(encoding="utf-8", errors="replace")
        # href/src
        for m in href_re.finditer(text):
            check_target(m.group(1), p)
        # url() inside <style> blocks
        for m in url_re.finditer(text):
            check_target(m.group(1).strip("'\""), p)

    # Also scan CSS files
    css_files = sorted(SITE.rglob("*.css"))
    for p in css_files:
        text = p.read_text(encoding="utf-8", errors="replace")
        for m in url_re.finditer(text):
            check_target(m.group(1).strip("'\""), p)

    print(f"\n{ok}/{total_links} internal links OK")
    if issues:
        print(f"\n{len(issues)} issues:")
        for it in issues:
            print(it)
        return 1
    print("All links resolve.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
