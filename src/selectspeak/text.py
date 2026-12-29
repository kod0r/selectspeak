"""Split text into sentence-sized chunks so audio starts quickly and stop is responsive."""

from __future__ import annotations

import re
from collections.abc import Iterator

_SPLIT = re.compile(r"(?<=[.!?;:])\s+|\n\s*\n|\n(?=\s*[-*•\d])")
_SPACE = re.compile(r"\s+")


def clean(text: str) -> str:
    """Join lines, collapse whitespace, strip markdown emphasis markers."""
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)  # re-join hyphenated line breaks
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)  # strip bold markers
    text = re.sub(r"\*(.*?)\*", r"\1", text)  # strip italic markers
    text = re.sub(r"__(.*?)__", r"\1", text)  # strip bold underscore markers
    text = re.sub(r"_(.*?)_", r"\1", text)  # strip italic underscore markers
    return text.strip()


def chunks(text: str, min_len: int = 40, max_len: int = 400) -> Iterator[str]:
    """Yield sentence groups of at least `min_len` chars; split overlong ones on commas or spaces."""
    buf = ""
    for part in _SPLIT.split(clean(text)):
        part = _SPACE.sub(" ", part).strip()
        if not part:
            continue
        buf = f"{buf} {part}".strip()
        if len(buf) >= min_len:
            yield from _split_long(buf, max_len)
            buf = ""
    if buf:
        yield from _split_long(buf, max_len)


def _split_long(s: str, max_len: int) -> Iterator[str]:
    while len(s) > max_len:
        cut = max(s.rfind(", ", 0, max_len), s.rfind(" ", 0, max_len))
        cut = cut if cut > 0 else max_len
        yield s[: cut + 1].strip()
        s = s[cut + 1 :].strip()
    if s:
        yield s
