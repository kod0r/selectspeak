from selectspeak import selection


def test_copy_selection_does_not_wipe_clipboard_when_initial_paste_fails(monkeypatch):
    """When pyperclip.paste() fails at the start, copy_selection must not restore an empty
    clipboard and wipe whatever was there before."""
    import pyperclip

    copy_calls = []
    paste_state = {"n": 0}

    def fake_paste():
        paste_state["n"] += 1
        if paste_state["n"] == 1:
            raise pyperclip.PyperclipException("no clipboard")
        return "newly selected text"

    def fake_copy(value):
        copy_calls.append(value)

    monkeypatch.setattr(pyperclip, "paste", fake_paste)
    monkeypatch.setattr(pyperclip, "copy", fake_copy)
    monkeypatch.setattr(selection, "_send_copy", lambda: None)
    monkeypatch.setattr(selection.time, "monotonic", lambda: 0.0)
    monkeypatch.setattr(selection.time, "sleep", lambda x: None)

    result = selection.copy_selection(timeout=10.0)

    assert result == "newly selected text"
    # sentinel was copied
    assert any(str(c).startswith("selectspeak-") for c in copy_calls)
    # the clipboard was NOT wiped with an empty string
    assert "" not in copy_calls
    assert None not in copy_calls


def test_copy_selection_restores_previous_when_paste_succeeds(monkeypatch):
    """When the initial paste succeeds, the previous clipboard content is restored afterwards."""
    import pyperclip

    copy_calls = []
    paste_state = {"n": 0}

    def fake_paste():
        paste_state["n"] += 1
        if paste_state["n"] == 1:
            return "previous clipboard text"
        return "newly selected text"

    def fake_copy(value):
        copy_calls.append(value)

    monkeypatch.setattr(pyperclip, "paste", fake_paste)
    monkeypatch.setattr(pyperclip, "copy", fake_copy)
    monkeypatch.setattr(selection, "_send_copy", lambda: None)
    monkeypatch.setattr(selection.time, "monotonic", lambda: 0.0)
    monkeypatch.setattr(selection.time, "sleep", lambda x: None)

    result = selection.copy_selection(timeout=10.0)

    assert result == "newly selected text"
    # previous content restored
    assert "previous clipboard text" in copy_calls
