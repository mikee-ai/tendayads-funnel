#!/usr/bin/env python3
"""Transcribe every .mp4 in the course tree with openai-whisper large-v3 on GPU.

Outputs per-video:
  build/transcripts/<slug>.txt   plain text
  build/transcripts/<slug>.vtt   WebVTT with timestamps
  build/transcripts/<slug>.json  full segments + words
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

import torch
import whisper

ROOT = Path("/media/mikeeshattuk/AI_STORE/Satya Jaganathan - 10 a Day Ads System")
OUT = ROOT / "build" / "transcripts"
OUT.mkdir(parents=True, exist_ok=True)

MODEL_NAME = "large-v3"


def slugify(p: Path) -> str:
    rel = p.relative_to(ROOT).with_suffix("")
    s = str(rel).replace("/", "__")
    s = re.sub(r"\s+", "_", s)
    s = re.sub(r"[^\w\-_.]", "", s)
    return s


def ts(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}"


def write_vtt(segments: list[dict], path: Path) -> None:
    lines = ["WEBVTT", ""]
    for seg in segments:
        lines.append(f"{ts(seg['start'])} --> {ts(seg['end'])}")
        lines.append(seg["text"].strip())
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    videos = sorted(p for p in ROOT.rglob("*.mp4") if "/build/" not in str(p))
    print(f"Found {len(videos)} videos. Loading {MODEL_NAME}...")
    t0 = time.time()
    model = whisper.load_model(MODEL_NAME, device="cuda")
    print(f"Model loaded in {time.time() - t0:.1f}s")

    done = 0
    for v in videos:
        slug = slugify(v)
        txt_p = OUT / f"{slug}.txt"
        if txt_p.exists() and txt_p.stat().st_size > 0:
            print(f"[skip] {slug} (already transcribed)")
            done += 1
            continue
        print(f"\n[{done + 1}/{len(videos)}] {v.relative_to(ROOT)}")
        t1 = time.time()
        try:
            result = model.transcribe(
                str(v),
                language="en",
                fp16=True,
                verbose=False,
                word_timestamps=True,
                condition_on_previous_text=False,
            )
        except Exception as e:  # noqa: BLE001
            print(f"  !! error: {e}")
            continue
        dur = time.time() - t1
        text = result["text"].strip()
        txt_p.write_text(
            f"# {v.relative_to(ROOT)}\n\n{text}\n",
            encoding="utf-8",
        )
        write_vtt(result["segments"], OUT / f"{slug}.vtt")
        (OUT / f"{slug}.json").write_text(
            json.dumps(
                {
                    "source": str(v.relative_to(ROOT)),
                    "language": result.get("language"),
                    "segments": result["segments"],
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        print(f"  done in {dur:.1f}s  ({len(text)} chars)")
        done += 1

    print(f"\nAll done. {done}/{len(videos)} transcribed in {time.time() - t0:.1f}s total")
    return 0


if __name__ == "__main__":
    sys.exit(main())
