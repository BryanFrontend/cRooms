from pathlib import Path

import pytest

from crooms.config import PersonaConfig
from crooms.personas import build_history, load_persona
from crooms.transcript import Transcript


@pytest.fixture
def prompt_file(tmp_path: Path) -> Path:
    p = tmp_path / "prompt.txt"
    p.write_text("You are a test persona.\n")
    return p


def test_load_persona_reads_prompt_file(prompt_file: Path):
    cfg = PersonaConfig(name="Test", glyph="?", prompt_file=str(prompt_file))
    persona = load_persona("lambda", cfg)
    assert persona.system_prompt == "You are a test persona."
    assert persona.name == "Test"
    assert persona.key == "lambda"


def test_load_persona_missing_file_raises(tmp_path: Path):
    cfg = PersonaConfig(name="Test", glyph="?", prompt_file=str(tmp_path / "nope.txt"))
    with pytest.raises(FileNotFoundError):
        load_persona("lambda", cfg)


def test_build_history_empty_transcript_lambda_sees_seed(tmp_path: Path):
    t = Transcript(tmp_path / "t.jsonl")
    history = build_history(t, "lambda", "the seed message")
    assert history == [{"role": "user", "content": "the seed message"}]


def test_build_history_empty_transcript_delta_sees_nothing(tmp_path: Path):
    t = Transcript(tmp_path / "t.jsonl")
    history = build_history(t, "delta", "the seed message")
    assert history == []


def test_build_history_perspective_swap(tmp_path: Path):
    """The core correctness property: each speaker sees its own turns as
    'assistant' and the other's turns as 'user', regardless of whose
    perspective build_history is called for."""
    t = Transcript(tmp_path / "t.jsonl")
    t.append("lambda", "lambda turn 1")
    t.append("delta", "delta turn 1")
    t.append("lambda", "lambda turn 2")

    lambda_view = build_history(t, "lambda", "seed")
    assert lambda_view == [
        {"role": "user", "content": "seed"},
        {"role": "assistant", "content": "lambda turn 1"},
        {"role": "user", "content": "delta turn 1"},
        {"role": "assistant", "content": "lambda turn 2"},
    ]

    delta_view = build_history(t, "delta", "seed")
    assert delta_view == [
        {"role": "user", "content": "lambda turn 1"},
        {"role": "assistant", "content": "delta turn 1"},
        {"role": "user", "content": "lambda turn 2"},
    ]


def test_build_history_ignores_system_and_error_entries(tmp_path: Path):
    t = Transcript(tmp_path / "t.jsonl")
    t.append("system", "connection opened.")
    t.append("lambda", "real turn")
    t.append("error", "oops")

    lambda_view = build_history(t, "lambda", "seed")
    assert lambda_view == [
        {"role": "user", "content": "seed"},
        {"role": "assistant", "content": "real turn"},
    ]
