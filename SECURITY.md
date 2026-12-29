# Security Policy

## Supported versions

Security fixes go into the latest release only.

## Reporting a vulnerability

Please do not open a public issue. Report it privately through [GitHub's private vulnerability reporting](https://github.com/kod0r/selectspeak/security/advisories/new). Include steps to reproduce and the version you tested (`selectspeak --version`).

Expect an acknowledgement within 7 days. Once a fix is released, the advisory is published with credit to you, unless you would rather stay anonymous.

## Security model

With local engines, selectspeak sends nothing over the internet, except when you run `selectspeak download`. With a cloud provider selected, the text you read is sent to that provider over HTTPS and is subject to its privacy policy. Downloads come over HTTPS, and the Kokoro model files are checked against pinned SHA-256 hashes.

The app runs a small HTTP server so the panel and CLI can control it. The server:

- listens on `127.0.0.1` only, unless you change `host` in the config;
- rejects any request whose `Host` header is not the local address, which blocks DNS-rebinding attacks;
- requires a custom `X-SelectSpeak` header on every request that changes something. Web pages cannot send that header to another origin without a CORS preflight, which the server never approves;
- does not authenticate local processes. Any program already running as your user can make it speak, stop or change voice. It cannot read files or run commands.

API keys for cloud providers are stored in the operating system's credential store via `keyring`, or read from environment variables. They are never written to the config file, the state file or logs. Error messages have the key removed before they are shown.

Hotkeys and auto-read need permission to watch your keyboard and mouse. selectspeak only checks key presses against your configured hotkeys and mouse releases for text selection. It does not record or store input.

Reading a selection on macOS and Windows goes through the clipboard. Your previous clipboard text is restored straight after, but clipboard history tools may record the selected text.
