# Contributing to selectspeak

Thanks for helping. Bug reports, platform fixes, new voices and new engines are all welcome.

## Ways to help

- **Report a bug**: open an issue with the bug template. Include the output of `selectspeak doctor`, your OS and version, and what you selected when it went wrong.
- **Test on your platform**: Linux desktops and Windows setups vary a lot. Reports of what works, and what doesn't, are valuable on their own.
- **Share a voice blend**: see [docs/voices.md](docs/voices.md).
- **Write an engine**: see [docs/engines.md](docs/engines.md).
- **Add a cloud provider preset**: add a spec to `presets.py`, built from the provider's official API reference. The preset test in `tests/test_cloud.py` checks it automatically. Say in the PR whether you tested it against the live API.
- **Fix or improve something**: look for issues labelled `good first issue` or `help wanted`.

For anything bigger than a small fix, open an issue first so we can agree on the approach before you spend time on it.

## Development setup

```bash
git clone https://github.com/kod0r/selectspeak
cd selectspeak
uv venv && uv pip install -e ".[dev,piper]"    # or: python -m venv .venv && pip install -e ".[dev,piper]"
.venv/bin/selectspeak download kokoro
.venv/bin/selectspeak run -v
```

On Linux, also install `libportaudio2`, `xclip` (or `wl-clipboard`) and `espeak-ng`.

Use a separate config and data directory while developing, so you don't touch your everyday setup:

```bash
export SELECTSPEAK_CONFIG_DIR=/tmp/ss-config SELECTSPEAK_DATA_DIR=/tmp/ss-data
```

## Checks

```bash
.venv/bin/ruff check . && .venv/bin/ruff format --check .
.venv/bin/pytest
```

CI runs both on macOS, Windows and Linux. Tests must not need a display, an audio device, or network access. Use the fake engine and fake audio output in `tests/conftest.py`. Tests for real engines skip themselves when the engine is not installed.

## Project layout

| Path | What it does |
|---|---|
| `src/selectspeak/cli.py` | Command-line entry point |
| `src/selectspeak/config.py` | Config file, defaults and saved state |
| `src/selectspeak/engines/` | Engine interface, plugin loading, and the Kokoro, Piper and system engines |
| `src/selectspeak/engines/cloud.py`, `presets.py` | Cloud providers driven by specs, and the built-in specs |
| `src/selectspeak/keys.py` | API keys in the OS keychain |
| `src/selectspeak/player.py` | Sentence-by-sentence synthesis and playback with instant stop |
| `src/selectspeak/audio.py` | Pitch-preserving time stretch |
| `src/selectspeak/server.py` | Local HTTP API used by the panel and CLI |
| `src/selectspeak/desktop.py` | Hotkeys, auto-read and tray icon |
| `src/selectspeak/selection.py` | Reading the selected text on each OS |
| `src/selectspeak/panel.html` | The control panel |

## Pull requests

- Keep each PR focused on one change, and add or update tests for behaviour changes.
- Update `README.md` or `docs/` when you change something users see, and add a line to `CHANGELOG.md` under "Unreleased".
- Make sure the checks pass.
- Don't commit model files, voices, or anything from your own config directory.
- Contributions are accepted under the project's MIT license.

## Code of conduct

Everyone taking part is expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md).
