"""Configuration (user-edited TOML) and state (last-used choices, written by the app)."""

from __future__ import annotations

import copy
import json
import os
import sys
import threading
from dataclasses import asdict, dataclass
from pathlib import Path

import platformdirs

if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover
    import tomli as tomllib

APP = "selectspeak"

DEFAULT_CONFIG_TOML = """\
# selectspeak configuration.
# Every key is optional; anything you delete falls back to the built-in default.
# Docs: https://github.com/kod0r/selectspeak#configuration

[server]
host = "127.0.0.1"
port = 5111

# Used until you pick something in the panel (your last choice is remembered after that).
[defaults]
engine = "kokoro"
voice = "af_heart"
speed = 1.5

# Global hotkeys, in pynput format: https://pynput.readthedocs.io/en/latest/keyboard.html#global-hotkeys
[hotkeys]
read = "<ctrl>+<alt>+r"
stop = "<ctrl>+<alt>+s"
toggle_auto = "<ctrl>+<alt>+a"
faster = "<ctrl>+<alt>+<up>"
slower = "<ctrl>+<alt>+<down>"
panel = "<ctrl>+<alt>+p"

[engines.kokoro]
enabled = true
# model = "/path/to/kokoro-v1.0.onnx"      # default: the file `selectspeak download kokoro` fetches
# voices_file = "/path/to/voices-v1.0.bin"
# Which voices to list, as glob patterns. "a" = US English, "b" = UK English; ["*"] shows every language.
voices = ["a?_*", "b?_*"]

# Custom voices made by blending built-in ones. Weights are normalised automatically.
[engines.kokoro.blends]
# warm_narrator = { af_heart = 0.6, bf_emma = 0.4 }

[engines.piper]
enabled = true
# Drop <name>.onnx + <name>.onnx.json files here, or run `selectspeak download piper <name>`.
# voices_dir = "/path/to/piper-voices"      # default: <data dir>/piper

[engines.system]
enabled = true
# macOS uses `say`, Linux uses `espeak-ng` (or `espeak`), Windows uses SAPI via PowerShell.

# Cloud providers. Built-in ones (`selectspeak providers` lists them) switch on by themselves once
# you store a key with `selectspeak key set <provider>`. Keys go to the OS keychain, never here.
# Override a built-in, e.g. pick another model:
# [providers.openai]
# vars = { model = "gpt-4o-mini-tts" }
#
# Reuse a preset for any compatible service, e.g. a self-hosted OpenAI-compatible server:
# [providers.local-openai]
# preset = "openai"
# label = "My server"
# url = "http://localhost:8880/v1/audio/speech"
# needs_key = false
#
# Or describe a provider from scratch (docs/providers.md explains every key):
# [providers.mytts]
# label = "My TTS"
# url = "https://api.example.com/v1/speak"
# headers = { Authorization = "Bearer {api_key}" }
# body = { text = "{text}", voice = "{voice}", format = "wav" }
# audio_format = "wav"
# voices = ["narrator", "calm"]
# api_key_env = "MYTTS_API_KEY"
"""

SPEEDS = [0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5, 2.75, 3.0, 3.5, 4.0]


def config_dir() -> Path:
    return Path(os.environ.get("SELECTSPEAK_CONFIG_DIR") or platformdirs.user_config_dir(APP))


def data_dir() -> Path:
    return Path(os.environ.get("SELECTSPEAK_DATA_DIR") or platformdirs.user_data_dir(APP))


def config_path() -> Path:
    return config_dir() / "config.toml"


def state_path() -> Path:
    return data_dir() / "state.json"


def _merge(base: dict, override: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in override.items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


DEFAULTS = tomllib.loads(DEFAULT_CONFIG_TOML)


def load_config(path: Path | None = None) -> dict:
    """Built-in defaults overlaid with the user's config file, if it exists."""
    path = path or config_path()
    if not path.exists():
        return copy.deepcopy(DEFAULTS)
    with open(path, "rb") as f:
        return _merge(DEFAULTS, tomllib.load(f))


def init_config(path: Path | None = None) -> Path:
    path = path or config_path()
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(DEFAULT_CONFIG_TOML, encoding="utf-8")
    return path


@dataclass
class State:
    engine: str
    voice: str
    speed: float
    auto_read: bool = False
    square_corners: bool = False

    _lock = threading.Lock()

    @classmethod
    def load(cls, config: dict, path: Path | None = None) -> State:
        d = config["defaults"]
        state = cls(engine=d["engine"], voice=d["voice"], speed=float(d["speed"]))
        path = path or state_path()
        try:
            saved = json.loads(path.read_text(encoding="utf-8"))
            for k in ("engine", "voice", "speed", "auto_read"):
                if k in saved:
                    setattr(state, k, saved[k])
            state.square_corners = bool(saved.get("square_corners", False))
        except (OSError, ValueError):
            pass
        state.speed = clamp_speed(state.speed)
        return state

    def save(self, path: Path | None = None) -> None:
        path = path or state_path()
        with self._lock:
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")
            os.replace(tmp, path)


def clamp_speed(speed: float) -> float:
    return round(min(max(float(speed), SPEEDS[0]), SPEEDS[-1]), 2)


def step_speed(speed: float, direction: int) -> float:
    """Move to the next preset speed up (direction=1) or down (-1)."""
    idx = min(range(len(SPEEDS)), key=lambda i: abs(SPEEDS[i] - speed))
    return SPEEDS[max(0, min(len(SPEEDS) - 1, idx + direction))]
