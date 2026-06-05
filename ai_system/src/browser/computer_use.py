"""Implementation of Anthropic's `computer_20250124` tool, backed by xdotool +
scrot on an X11 display. Adds human-like input timing to evade Meta's bot
fingerprinting.

Reference: https://docs.anthropic.com/en/docs/agents/computer-use

The tool definition itself is dictated by Anthropic; we only implement the
host side that turns each {action: ..., coordinate: ...} block into an actual
mouse/keyboard event and returns a screenshot.
"""
from __future__ import annotations

import base64
import io
import math
import random
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image

from src.browser.session import BrowserSession
from src.config import SCREENSHOTS_DIR, SETTINGS


@dataclass
class ComputerResult:
    output: str | None = None
    error: str | None = None
    base64_image: str | None = None        # PNG, base64
    system: str | None = None


COMPUTER_TOOL_DEFINITION: dict[str, Any] = {
    "type": "computer_20250124",
    "name": "computer",
    "display_width_px": 1280,
    "display_height_px": 800,
    "display_number": 1,
}


def _scrot_png() -> bytes:
    """Capture the active display to a PNG in-memory."""
    tmp = SCREENSHOTS_DIR / f"frame_{int(time.time() * 1000)}.png"
    subprocess.run(["scrot", "-o", str(tmp)], check=True)
    data = tmp.read_bytes()
    return data


def _downscale_png(png: bytes, max_w: int = 1280) -> bytes:
    img = Image.open(io.BytesIO(png))
    if img.width <= max_w:
        return png
    ratio = max_w / img.width
    img = img.resize((max_w, int(img.height * ratio)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def _bezier_move(x1: int, y1: int, x2: int, y2: int, steps: int = 20) -> None:
    """Move mouse in a curved path with overshoot — defeats straight-line bot detection."""
    cx = (x1 + x2) / 2 + random.randint(-60, 60)
    cy = (y1 + y2) / 2 + random.randint(-60, 60)
    for i in range(steps + 1):
        t = i / steps
        # quadratic bezier
        x = (1 - t) ** 2 * x1 + 2 * (1 - t) * t * cx + t**2 * x2
        y = (1 - t) ** 2 * y1 + 2 * (1 - t) * t * cy + t**2 * y2
        subprocess.run(["xdotool", "mousemove", str(int(x)), str(int(y))], check=False)
        time.sleep(random.uniform(0.005, 0.020))


def _human_type(text: str) -> None:
    """Type a string with randomized inter-keystroke cadence."""
    for ch in text:
        subprocess.run(["xdotool", "type", "--delay", "0", "--", ch], check=False)
        # 60–220 ms cadence, slightly longer after punctuation
        delay = random.uniform(0.06, 0.22)
        if ch in ".,!?;:":
            delay += random.uniform(0.1, 0.25)
        time.sleep(delay)


def _current_mouse() -> tuple[int, int]:
    res = subprocess.run(
        ["xdotool", "getmouselocation", "--shell"],
        capture_output=True, text=True, check=False,
    )
    x = y = 0
    for line in res.stdout.splitlines():
        if line.startswith("X="):
            x = int(line[2:])
        elif line.startswith("Y="):
            y = int(line[2:])
    return x, y


def execute(action: str, **kwargs: Any) -> ComputerResult:
    """Run one tool_use turn from the model."""
    if action == "screenshot":
        png = _downscale_png(_scrot_png())
        return ComputerResult(base64_image=base64.b64encode(png).decode())

    if action == "mouse_move":
        x, y = kwargs["coordinate"]
        cx, cy = _current_mouse()
        _bezier_move(cx, cy, x, y)
        return ComputerResult(output=f"moved to {x},{y}")

    if action in {"left_click", "right_click", "middle_click", "double_click", "triple_click"}:
        coord = kwargs.get("coordinate")
        if coord:
            x, y = coord
            cx, cy = _current_mouse()
            _bezier_move(cx, cy, x, y)
        time.sleep(random.uniform(0.08, 0.18))
        btn = {"left_click": "1", "right_click": "3", "middle_click": "2",
               "double_click": "1", "triple_click": "1"}[action]
        clicks = {"left_click": 1, "right_click": 1, "middle_click": 1,
                  "double_click": 2, "triple_click": 3}[action]
        for _ in range(clicks):
            subprocess.run(["xdotool", "click", btn], check=False)
            time.sleep(random.uniform(0.05, 0.12))
        time.sleep(random.uniform(0.4, 1.2))
        return ComputerResult(output=f"{action} at {coord}")

    if action == "left_mouse_down":
        subprocess.run(["xdotool", "mousedown", "1"], check=False)
        return ComputerResult(output="mousedown")
    if action == "left_mouse_up":
        subprocess.run(["xdotool", "mouseup", "1"], check=False)
        return ComputerResult(output="mouseup")

    if action == "type":
        _human_type(kwargs["text"])
        return ComputerResult(output=f"typed {len(kwargs['text'])} chars")

    if action == "key":
        subprocess.run(["xdotool", "key", kwargs["text"]], check=False)
        return ComputerResult(output=f"key {kwargs['text']}")

    if action == "hold_key":
        subprocess.run(
            ["xdotool", "keydown", kwargs["text"]],
            check=False,
        )
        time.sleep(float(kwargs.get("duration", 1.0)))
        subprocess.run(["xdotool", "keyup", kwargs["text"]], check=False)
        return ComputerResult(output=f"held {kwargs['text']}")

    if action == "scroll":
        coord = kwargs.get("coordinate")
        if coord:
            x, y = coord
            cx, cy = _current_mouse()
            _bezier_move(cx, cy, x, y)
        direction = kwargs.get("scroll_direction", "down")
        amount = int(kwargs.get("scroll_amount", 3))
        button = {"up": "4", "down": "5", "left": "6", "right": "7"}[direction]
        for _ in range(amount):
            subprocess.run(["xdotool", "click", button], check=False)
            time.sleep(random.uniform(0.04, 0.10))
        time.sleep(random.uniform(0.3, 0.8))
        return ComputerResult(output=f"scrolled {direction} {amount}")

    if action == "wait":
        time.sleep(float(kwargs.get("duration", 1.0)))
        return ComputerResult(output="waited")

    if action == "cursor_position":
        x, y = _current_mouse()
        return ComputerResult(output=f"{x},{y}")

    return ComputerResult(error=f"unknown action: {action}")
