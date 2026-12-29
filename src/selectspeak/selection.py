"""Get the text the user has selected in whatever app is in front.

Linux reads the X11/Wayland PRIMARY selection directly, which needs no keypress. macOS and Windows
send the copy shortcut and restore the clipboard afterwards. Only text clipboard contents survive
the round trip; an image on the clipboard is replaced.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
import uuid

import pyperclip


def primary_selection() -> str | None:
    """Linux only: the highlighted text, without touching the clipboard."""
    if sys.platform != "linux":
        return None
    if os.environ.get("WAYLAND_DISPLAY") and shutil.which("wl-paste"):
        cmd = ["wl-paste", "--primary", "--no-newline"]
    elif shutil.which("xclip"):
        cmd = ["xclip", "-o", "-selection", "primary"]
    elif shutil.which("xsel"):
        cmd = ["xsel", "--primary", "--output"]
    else:
        return None
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=2).stdout or None
    except (OSError, subprocess.SubprocessError):
        return None


def _send_copy() -> None:
    from pynput.keyboard import Controller, Key

    kb = Controller()
    mod = Key.cmd if sys.platform == "darwin" else Key.ctrl
    with kb.pressed(mod):
        kb.tap("c")


def copy_selection(timeout: float = 0.6) -> str | None:
    """Press the copy shortcut and return what it copied, leaving the old clipboard text in place."""
    try:
        previous = pyperclip.paste()
        had_clipboard = True
    except pyperclip.PyperclipException:
        previous = None
        had_clipboard = False
    sentinel = f"selectspeak-{uuid.uuid4()}"
    pyperclip.copy(sentinel)
    _send_copy()
    deadline = time.monotonic() + timeout
    text = sentinel
    while time.monotonic() < deadline:
        time.sleep(0.03)
        text = pyperclip.paste()
        if text != sentinel:
            break
    if had_clipboard:
        pyperclip.copy(previous)
    return None if text == sentinel else text


def selected_text() -> str | None:
    return primary_selection() or (None if sys.platform == "linux" and _has_primary_tool() else copy_selection())


def _has_primary_tool() -> bool:
    return any(shutil.which(t) for t in ("wl-paste", "xclip", "xsel"))
