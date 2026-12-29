# Changelog

All notable changes are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- "Square corners / Disable border radius" setting for the control panel.

### Fixed
- Don't wipe clipboard when pyperclip.paste fails.
- Strip markdown emphasis markers before TTS reads text.

## [0.2.0] - 2026-10-21

### Added
- Cloud providers with your own API key: Azure, Google Cloud, Gemini, ElevenLabs, Cartesia, Deepgram and OpenAI presets.
- Custom providers defined in config: reuse a preset for OpenAI-compatible services, or describe any HTTP API (JSON or SSML body, raw/WAV/base64-JSON audio, voice listing).
- `selectspeak key set|delete` stores keys in the OS keychain; environment variables also work.
- `selectspeak providers` lists providers and key status.
- Sentence cache and local speed control for cloud voices, so speed changes and re-reads don't re-bill.
- Compressed audio (mp3, ogg) from custom providers via ffmpeg, when installed.

### Changed
- The panel's engine picker is now a dropdown, to fit many providers.

## [0.1.0] - 2026-10-20

### Added
- Read the selected text in any app with a global hotkey, or automatically on select.
- Kokoro engine with 28 English voices, other languages by config, and custom blended voices.
- Optional Piper engine: download voices by name or drop in voice files.
- System voices engine: `say` on macOS, SAPI on Windows, espeak-ng on Linux.
- Speeds from 0.75x to 4x, with pitch-preserving time stretch past each engine's own limit.
- Control panel window and tray icon.
- CLI: `run`, `serve`, `panel`, `speak`, `read`, `stop`, `voices`, `set`, `download`, `config`, `autostart`, `doctor`.
- Engine plugins through the `selectspeak.engines` entry-point group.
- Start at login on macOS, Windows and Linux.

[Unreleased]: https://github.com/SandyDRawat/selectspeak/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/SandyDRawat/selectspeak/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/SandyDRawat/selectspeak/releases/tag/v0.1.0
