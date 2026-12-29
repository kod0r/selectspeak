from selectspeak import config
from selectspeak.engines.piper import voice_urls
from selectspeak.text import chunks


def test_chunks_group_short_sentences_and_keep_all_words():
    text = "Hi. This is a test of the chunker. It groups short sentences together! Does it? Yes."
    out = list(chunks(text))
    assert all(len(c) >= 40 for c in out[:-1])
    assert " ".join(out).split() == text.split()


def test_chunks_split_overlong_sentences():
    text = ("word " * 200).strip()
    out = list(chunks(text, max_len=100))
    assert all(len(c) <= 100 for c in out)
    assert " ".join(out).split() == text.split()


def test_chunks_rejoin_hyphenated_line_breaks():
    assert list(chunks("an extra-\nordinary result")) == ["an extraordinary result"]


def test_chunks_empty():
    assert list(chunks("   \n ")) == []


def test_default_config_parses_and_user_file_overrides(tmp_path):
    p = tmp_path / "c.toml"
    p.write_text('[server]\nport = 6000\n[engines.kokoro]\nvoices = ["*"]\n')
    cfg = config.load_config(p)
    assert cfg["server"] == {"host": "127.0.0.1", "port": 6000}
    assert cfg["engines"]["kokoro"]["voices"] == ["*"]
    assert cfg["hotkeys"]["read"] == "<ctrl>+<alt>+r"


def test_init_config_writes_once():
    path = config.init_config()
    path.write_text("# mine\n")
    config.init_config()
    assert path.read_text() == "# mine\n"


def test_state_round_trip_and_clamp():
    cfg = config.load_config()
    s = config.State.load(cfg)
    assert (s.engine, s.voice, s.speed) == ("kokoro", "af_heart", 1.5)
    s.speed, s.auto_read = 9, True
    s.save()
    s2 = config.State.load(cfg)
    assert s2.speed == config.SPEEDS[-1] and s2.auto_read is True
    s.square_corners = True
    s.save()
    s3 = config.State.load(cfg)
    assert s3.square_corners is True


def test_step_speed():
    assert config.step_speed(2.0, 1) == 2.25
    assert config.step_speed(2.1, -1) == 1.75
    assert config.step_speed(config.SPEEDS[-1], 1) == config.SPEEDS[-1]


def test_piper_voice_urls():
    onnx, js = voice_urls("en_US-lessac-medium")
    assert onnx.endswith("/en/en_US/lessac/medium/en_US-lessac-medium.onnx")
    assert js == onnx + ".json"


def test_clean_strips_markdown_emphasis():
    from selectspeak.text import clean

    assert clean("**bold** and *italic* and __underline__ and _em_") == "bold and italic and underline and em"
