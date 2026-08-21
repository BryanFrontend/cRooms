from pathlib import Path

from crooms.transcript import Transcript


def test_append_and_reload(tmp_path: Path):
    path = tmp_path / "session.jsonl"
    t = Transcript(path)
    t.append("lambda", "hello from lambda")
    t.append("delta", "hello from delta")

    assert t.depth == 2
    assert len(t) == 2

    # simulate a fresh process resuming
    t2 = Transcript(path)
    assert t2.depth == 2
    turns = list(t2.turns())
    assert turns[0].speaker == "lambda"
    assert turns[0].text == "hello from lambda"
    assert turns[1].speaker == "delta"


def test_system_and_error_entries_dont_count_toward_depth(tmp_path: Path):
    path = tmp_path / "session.jsonl"
    t = Transcript(path)
    t.append("system", "connection opened.")
    t.append("lambda", "first real turn")
    t.append("error", "something broke")

    assert t.depth == 1
    assert len(t) == 3
    assert next(iter(t.turns())).text == "first real turn"


def test_depth_increments_correctly_across_alternating_turns(tmp_path: Path):
    path = tmp_path / "session.jsonl"
    t = Transcript(path)
    for i in range(6):
        speaker = "lambda" if i % 2 == 0 else "delta"
        entry = t.append(speaker, f"turn {i}")
        assert entry.depth == i

    assert t.depth == 6


def test_render_markdown_contains_all_entries(tmp_path: Path):
    path = tmp_path / "session.jsonl"
    t = Transcript(path)
    t.append("lambda", "alpha")
    t.append("delta", "beta")

    md = t.render_markdown(title="test session")
    assert "test session" in md
    assert "alpha" in md
    assert "beta" in md
    assert "PERSONA λ" in md
    assert "PERSONA ∴" in md


def test_export_markdown_writes_file(tmp_path: Path):
    path = tmp_path / "session.jsonl"
    out = tmp_path / "session.md"
    t = Transcript(path)
    t.append("lambda", "hi")

    t.export_markdown(out)
    assert out.exists()
    assert "hi" in out.read_text()
