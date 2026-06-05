"""Persistent Chromium browser session per account.

We launch a real Chromium with a user-data-dir so cookies / logged-in
sessions / 2FA stick across runs. Computer Use takes screenshots of
this window and dispatches xdotool events to it.
"""
from __future__ import annotations

import shutil
import subprocess
import time
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

CHROMIUM_BIN = shutil.which("chromium") or shutil.which("google-chrome") or "chromium-browser"


@dataclass
class BrowserSession:
    profile_dir: Path
    window_title: str
    pid: int
    width: int = 1280
    height: int = 800

    def focus(self) -> None:
        # Bring our specific window to the front so xdotool keystrokes hit it.
        subprocess.run(
            ["xdotool", "search", "--name", self.window_title, "windowactivate"],
            check=False,
        )

    def close(self) -> None:
        subprocess.run(["kill", str(self.pid)], check=False)


@contextmanager
def launch(profile_dir: Path, start_url: str, *, title: str = "PMF-Agent"):
    profile_dir.mkdir(parents=True, exist_ok=True)
    args = [
        CHROMIUM_BIN,
        f"--user-data-dir={profile_dir}",
        "--no-first-run",
        "--no-default-browser-check",
        f"--window-name={title}",
        "--window-size=1280,800",
        "--disable-features=ChromeWhatsNewUI,InterestFeedV2",
        start_url,
    ]
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2.5)  # let it paint
    sess = BrowserSession(profile_dir=profile_dir, window_title=title, pid=proc.pid)
    try:
        yield sess
    finally:
        sess.close()
