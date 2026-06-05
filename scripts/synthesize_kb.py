#!/usr/bin/env python3
"""Stitch all extracted docs + transcripts into a single KNOWLEDGE_BASE.md,
organized by module + lesson. Idempotent — rerun as new transcripts land.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path("/media/mikeeshattuk/AI_STORE/Satya Jaganathan - 10 a Day Ads System")
BUILD = ROOT / "build"
EXTRACTED = BUILD / "extracted"
TRANSCRIPTS = BUILD / "transcripts"
OUT = BUILD / "KNOWLEDGE_BASE.md"


MODULE_ORDER = [
    "1._10Day_Ads_System__1._START_HERE_ONBOARDING",
    "1._10Day_Ads_System__2._10Day_Ads_System",
    "1._10Day_Ads_System__3._For_Absolute_Beginners",
    "2._Profit_Multiplier_Formula_Freelancers_Growth_Bundle__1._PROFIT_MULTIPLIER_FORMULA",
    "2._Profit_Multiplier_Formula_Freelancers_Growth_Bundle__2._CREATING_HIGH-TICKET_PACKAGES",
    "2._Profit_Multiplier_Formula_Freelancers_Growth_Bundle__3._ADVANCED_Scale_to_25K_Months_Training",
    "2._Profit_Multiplier_Formula_Freelancers_Growth_Bundle__4._PRICING_YOUR_HIGH-TICKET_PACKAGES",
    "2._Profit_Multiplier_Formula_Freelancers_Growth_Bundle__5._MAXIMIZE_YOUR_PROFITS",
    "2._Profit_Multiplier_Formula_Freelancers_Growth_Bundle__6._BONUSES",
    "2._Profit_Multiplier_Formula_Freelancers_Growth_Bundle__7._Freelancers_Growth_Bundle",
    "2._Profit_Multiplier_Formula_Freelancers_Growth_Bundle__8._NEXT_STEPS",
]


def _pretty_module(slug: str) -> str:
    parts = slug.split("__")
    return " / ".join(p.replace("_", " ").strip() for p in parts)


def _pretty_lesson(slug: str, module: str) -> str:
    rest = slug[len(module) + 2:]
    return rest.replace("_", " ").strip() if rest else "(module file)"


def _file_module(stem: str) -> str:
    for m in MODULE_ORDER:
        if stem.startswith(m):
            return m
    return stem.split("__")[0]


def _read(p: Path) -> str:
    if not p.exists():
        return ""
    return p.read_text(encoding="utf-8")


def _strip_header(text: str) -> str:
    # extracted files prepend `# path/...\nSource: ...\n---\n\n`
    return re.sub(r"^# .*?\n+Source:.*?\nKind:.*?\n+---\n+", "", text, count=1, flags=re.S)


def main() -> None:
    docs: dict[str, list[Path]] = {m: [] for m in MODULE_ORDER}
    transcripts: dict[str, list[Path]] = {m: [] for m in MODULE_ORDER}
    for p in sorted(EXTRACTED.glob("*.md")):
        docs.setdefault(_file_module(p.stem), []).append(p)
    for p in sorted(TRANSCRIPTS.glob("*.txt")):
        transcripts.setdefault(_file_module(p.stem), []).append(p)

    out: list[str] = [
        "# KNOWLEDGE BASE — Satya Jaganathan's $10/Day Ads & PMF Courses",
        "",
        "Stitched from extracted docs + verbatim Whisper transcripts.",
        "Each lesson shows the supporting doc (if any) followed by the full ",
        "verbatim transcript of its companion video.",
        "",
        "## Table of contents",
        "",
    ]
    for m in MODULE_ORDER:
        if not (docs.get(m) or transcripts.get(m)):
            continue
        out.append(f"- [{_pretty_module(m)}](#{re.sub(r'[^a-z0-9]+', '-', m.lower())})")
    out.append("")

    for m in MODULE_ORDER:
        if not (docs.get(m) or transcripts.get(m)):
            continue
        anchor = re.sub(r"[^a-z0-9]+", "-", m.lower())
        out.append(f"\n## {_pretty_module(m)}")
        out.append(f"<a id=\"{anchor}\"></a>\n")

        lessons: dict[str, dict[str, Path]] = {}
        for p in docs[m]:
            lesson = _pretty_lesson(p.stem, m)
            lessons.setdefault(lesson, {})["doc"] = p
        for p in transcripts[m]:
            lesson = _pretty_lesson(p.stem, m)
            lessons.setdefault(lesson, {})["transcript"] = p

        for lesson in sorted(lessons.keys()):
            files = lessons[lesson]
            out.append(f"\n### {lesson}\n")
            if "doc" in files:
                out.append(f"#### Supporting document\n")
                out.append(_strip_header(_read(files["doc"])).strip())
                out.append("")
            if "transcript" in files:
                out.append(f"#### Video transcript (verbatim)\n")
                out.append(_strip_header(_read(files["transcript"])).strip())
                out.append("")

    OUT.write_text("\n".join(out), encoding="utf-8")
    print(f"wrote {OUT}  ({OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
