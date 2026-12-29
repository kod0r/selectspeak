# selectspeak

**Select text anywhere on your desktop and hear it read aloud, fast, with natural voices that run entirely on your computer.**

Forked from [SandyDRawat/selectspeak](https://github.com/SandyDRawat/selectspeak) — original desktop TTS app by SandyDRawat. All fixes and changes here are maintained under this fork.

Highlight a paragraph in a browser, PDF, e-book, editor or terminal, press a hotkey (or just select it with auto-read on), and it starts reading. Turn the speed up to 2x, 2.5x or 3x to get through your reading list faster. No cloud, no account, no per-character fees.

[![CI](https://github.com/kod0r/selectspeak/actions/workflows/ci.yml/badge.svg)](https://github.com/kod0r/selectspeak/actions/workflows/ci.yml)
![Platforms](https://img.shields.io/badge/platforms-macOS%20%7C%20Windows%20%7C%20Linux-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## Features

- **Read any selection**: one hotkey reads highlighted text from any app.
- **Auto-read mode**: turn it on and whatever you select is read immediately.
- **Natural local voices**: [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) by default (28 English voices, US and UK). Runs faster than real time on an ordinary laptop CPU.
- **Speed from 0.75x to 4x**, adjustable from the panel or with hotkeys.
- **Three local engines, more by plugin**: Kokoro, [Piper](https://github.com/OHF-Voice/piper1-gpl) (hundreds of voices in 40+ languages), and your operating system's own voices.
- **Cloud voices with your own API key**: Azure, Google Cloud, Gemini, ElevenLabs, Cartesia, Deepgram and OpenAI are built in. Any other HTTP text-to-speech API can be added in the config file without code. Keys live in your OS keychain.
- **Add voices without code**: blend Kokoro voices into new ones, or drop Piper voice files into a folder.
- **Control panel and tray icon**: pick engine, voice and speed, stop playback, toggle auto-read.
- **Starts quickly, stops instantly**: text is spoken sentence by sentence while the next sentence is prepared, and Stop takes effect within 0.1 seconds.
- **Private by default**: local engines never touch the network. The control server listens on `127.0.0.1` only and rejects requests from web pages.

## Install

You need Python 3.10 or newer. The cleanest way is [uv](https://docs.astral.sh/uv/) or [pipx](https://pipx.pypa.io/), which install command-line apps in their own environment.

```bash
uv tool install git+https://github.com/kod0r/selectspeak
# or: pipx install git+https://github.com/kod0r/selectspeak

selectspeak download kokoro      # one-time, about 350 MB, checksum-verified
selectspeak run                  # tray icon + hotkeys + auto-read
```

Optional Piper voices:

```bash
uv tool install "selectspeak[piper] @ git+https://github.com/kod0r/selectspeak"
selectspeak download piper en_US-lessac-medium en_GB-alba-medium
```

Start it at login with `selectspeak autostart on`. Check your setup any time with `selectspeak doctor`.

### Platform notes

| | macOS | Windows | Linux (X11) | Linux (Wayland) |
|---|---|---|---|---|
| Kokoro and Piper | ✅ | ✅ | ✅ | ✅ |
| System voices | `say` | SAPI | `espeak-ng` | `espeak-ng` |
| Global hotkeys and auto-read | ✅ after granting permission | ✅ | ✅ | ⚠️ use a desktop shortcut, see below |
| Tray icon | ✅ | ✅ | ✅ needs AppIndicator support | ✅ needs AppIndicator support |

- **macOS**: the first time you press a hotkey, macOS asks you to allow your terminal (or Python) under System Settings > Privacy & Security > **Accessibility** and **Input Monitoring**. Hotkeys do nothing until you allow both.
- **Linux**: install the audio library and a selection tool: `sudo apt install libportaudio2 xclip` (X11) or `wl-clipboard` (Wayland). For system voices add `espeak-ng`. The panel window uses GTK or Qt through pywebview; if neither is present it opens in your browser.
- **Wayland** does not let apps register global hotkeys. Bind `selectspeak read` and `selectspeak stop` to keyboard shortcuts in your desktop settings instead. They read the highlighted text directly.
- **Windows**: works out of the box. `selectspeak autostart on` adds a launcher to your Startup folder.

## Using it

| Hotkey | Action |
|---|---|
| `Ctrl+Alt+R` | Read the selected text |
| `Ctrl+Alt+S` | Stop |
| `Ctrl+Alt+A` | Toggle auto-read on select |
| `Ctrl+Alt+↑` / `Ctrl+Alt+↓` | Faster / slower |
| `Ctrl+Alt+P` | Open the control panel |

On macOS, `Ctrl+Alt` is `⌃⌥`. All hotkeys are configurable.

The **control panel** (tray icon > Open panel) has the engine, voice and speed controls, a voice preview button, the auto-read switch, a Stop button, a **Square corners** toggle, and a box to paste text into. With the box empty, **Read clipboard** reads whatever you last copied.

From the **command line**:

```bash
selectspeak speak "Any text you like"
pbpaste | selectspeak speak -          # read stdin
selectspeak read                       # read the selection (Linux) or the clipboard
selectspeak stop
selectspeak voices                     # list every voice
selectspeak set --engine kokoro --voice bf_emma --speed 2.5
```

## Configuration

`selectspeak config --edit` creates and opens the config file. It lives at:

- macOS: `~/Library/Application Support/selectspeak/config.toml`
- Windows: `%LOCALAPPDATA%\selectspeak\selectspeak\config.toml`
- Linux: `~/.config/selectspeak/config.toml`

Every key is optional. The file the command creates lists all of them with comments. The main ones:

```toml
[server]
port = 5111

[defaults]            # used until you choose in the panel; your last choice is remembered
engine = "kokoro"
voice = "af_heart"
speed = 1.5

[hotkeys]             # pynput format; set one to "" to disable it
read = "<ctrl>+<alt>+r"
stop = "<ctrl>+<alt>+s"

[engines.kokoro]
voices = ["a?_*", "b?_*"]   # glob patterns; ["*"] also lists Spanish, French, Hindi, Italian, Japanese, Portuguese, Chinese

[engines.piper]
enabled = false             # turn any engine off
```

## Adding voices

See [docs/voices.md](docs/voices.md) for details. In short:

- **Blend Kokoro voices** into a new one in your config:
  ```toml
  [engines.kokoro.blends]
  warm_narrator = { af_heart = 0.6, bf_emma = 0.4 }
  ```
- **Add Piper voices** with `selectspeak download piper <name>`, or copy any `<name>.onnx` plus `<name>.onnx.json` into the Piper voices folder. Browse and listen at [rhasspy.github.io/piper-samples](https://rhasspy.github.io/piper-samples/).
- **Add a whole new engine** as a Python package. It needs one class and one entry point; see [docs/engines.md](docs/engines.md).

## Cloud voices

```bash
selectspeak providers             # what's built in, and which have keys
selectspeak key set azure         # store a key in the OS keychain (prompted, not echoed)
```

The provider then appears in the panel. Approximate prices per million characters (October 2026): Azure Neural ~$15 (0.5M free each month), Google Neural2 ~$16 (1M free), Gemini Flash-Lite TTS ~$10, ElevenLabs Flash ~$40. Each sentence is fetched once and cached, and speed is applied locally, so changing speed doesn't cost more. Text you read with a cloud voice is sent to that provider.

[docs/providers.md](docs/providers.md) covers setup for each provider, a price comparison, and how to add any other service: services that copy OpenAI's API in a few lines, and any HTTP API with a small config block.

## How it works

```
 hotkey / auto-read / CLI / panel
              │
              ▼
   local HTTP API (127.0.0.1)  ──►  Reader ──►  engine.synthesize(sentence)  ──►  speakers
                                        │            (runs ahead by up to 3 sentences)
                                        └── stop: playback halts within 0.1 s
```

`selectspeak run` is a single process. It runs the server, the hotkey and mouse listeners and the tray icon. The panel is a small separate window that talks to the same local API.

## Troubleshooting

- **Hotkeys do nothing on macOS**: grant Accessibility and Input Monitoring permission (see Platform notes), then quit and start `selectspeak run` again.
- **"No engines available"**: run `selectspeak doctor`. Usually the Kokoro model has not been downloaded yet.
- **No sound on Linux**: `sudo apt install libportaudio2`, then check `selectspeak doctor` shows an audio device.
- **Auto-read triggers on window drags**: it only reads when something was actually selected, so nothing is spoken. If it bothers you, use the hotkey instead.
- **Clipboard images disappear on macOS/Windows**: reading a selection goes through the clipboard, and only text is restored afterwards.
- **A cloud provider is missing from the panel**: run `selectspeak providers` to check it has a key, and `selectspeak doctor` for its error.
- **Port 5111 is taken**: set another `port` under `[server]`.

## Contributing

Bug reports, voice packs, engines and fixes are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) to get started, and please follow the [Code of Conduct](CODE_OF_CONDUCT.md). Report security problems privately as described in [SECURITY.md](SECURITY.md).

## License

selectspeak is MIT licensed; see [LICENSE](LICENSE). Model files and optional dependencies have their own licenses, listed in [THIRD_PARTY.md](THIRD_PARTY.md). In particular, the optional Piper engine depends on `piper-tts`, which is GPL-3.0-or-later.
