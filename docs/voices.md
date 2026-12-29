# Adding voices

selectspeak finds voices in three places. None of them needs code.

## 1. Kokoro: pick, filter and blend

Kokoro v1.0 ships 54 voices across 9 languages. By default only the US (`a…`) and UK (`b…`) English voices are listed. Show more by changing the glob patterns in your config (`selectspeak config --edit`):

```toml
[engines.kokoro]
voices = ["a?_*", "b?_*", "h?_*"]   # add Hindi
# voices = ["*"]                    # everything
```

The first letter of a voice id is its language and the second is its gender:

| Prefix | Language | | Prefix | Language |
|---|---|---|---|---|
| `a` | US English | | `i` | Italian |
| `b` | UK English | | `j` | Japanese |
| `e` | Spanish | | `p` | Brazilian Portuguese |
| `f` | French | | `z` | Mandarin Chinese |
| `h` | Hindi | | | |

### Blended voices

A Kokoro voice is a style vector, so you can mix voices into new ones. Weights are normalised, so `{a = 3, b = 1}` is the same as `{a = 0.75, b = 0.25}`. The first voice in a blend sets the pronunciation language.

```toml
[engines.kokoro.blends]
warm_narrator = { af_heart = 0.6, bf_emma = 0.4 }
deep_reader   = { am_michael = 0.5, bm_george = 0.5 }
```

Blends appear in the panel and in `selectspeak voices` as "custom blend".

### A different Kokoro model

Point at other kokoro-onnx compatible files, such as a quantised model:

```toml
[engines.kokoro]
model = "~/models/kokoro-v1.0.int8.onnx"
voices_file = "~/models/voices-v1.0.bin"
```

## 2. Piper: drop in voice files

Install the extra first: `uv tool install "selectspeak[piper] @ git+https://github.com/kod0r/selectspeak"`.

Then either download by name:

```bash
selectspeak download piper en_US-lessac-medium en_GB-alba-medium en_US-ryan-high
```

or copy files yourself. Every `<name>.onnx` that has a matching `<name>.onnx.json` beside it becomes a voice. Browse and listen to the voices at [rhasspy.github.io/piper-samples](https://rhasspy.github.io/piper-samples/); the files are on [Hugging Face](https://huggingface.co/rhasspy/piper-voices).

The voices folder defaults to `<data dir>/piper`. Run `selectspeak doctor` to see the data dir, or set your own:

```toml
[engines.piper]
voices_dir = "~/piper-voices"
```

Voices you train yourself with Piper work the same way.

## 3. System voices

These are whatever your operating system has installed:

- **macOS**: System Settings > Accessibility > Spoken Content > System voice > Manage Voices. The "Premium" and "Enhanced" downloads sound much better than the defaults.
- **Windows**: Settings > Time & language > Speech > Add voices.
- **Linux**: `espeak-ng` voices. Run `espeak-ng --voices=en` to list them.

Restart selectspeak after adding voices.

## Contributing voices

If you have made a blend you like, open a pull request adding it to the examples above. For a new engine, see [engines.md](engines.md).
