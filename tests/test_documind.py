"""Tests for DocuMind phases 1-2.

These use a FAKE client instead of the real API, so they need no API key,
cost nothing, and always give the same result. This is called "mocking".
"""

from types import SimpleNamespace

import pytest
from documind import chat, llm
from documind.config import Settings, load_settings
from documind.prompts import build_summary_messages
from documind.summarize import (
    DocumentSummary,
    SummaryError,
    read_document,
    summarize_text,
)

SETTINGS = Settings(model="claude-opus-5-5", effort="medium")


def make_usage(input_tokens=100, output_tokens=50):
    return SimpleNamespace(
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cache_read_input_tokens=0,
        cache_creation_input_tokens=0,
    )


# ---------- Fakes that imitate the parts of the SDK we use ----------


class FakeStream:
    def __init__(self, chunks, stop_reason="end_turn"):
        self.text_stream = iter(chunks)
        self._final = SimpleNamespace(
            stop_reason=stop_reason,
            usage=make_usage(),
            content=[SimpleNamespace(type="text", text="".join(chunks))],
        )

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def get_final_message(self):
        return self._final


class FakeMessages:
    def __init__(self, stream=None, parsed=None, stop_reason="end_turn"):
        self._stream = stream
        self._parsed = parsed
        self._stop_reason = stop_reason
        self.calls = []

    def stream(self, **kwargs):
        # Snapshot the history: the real SDK serializes it at call time
        self.calls.append({**kwargs, "messages": list(kwargs["messages"])})
        return self._stream

    def parse(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(
            stop_reason=self._stop_reason,
            usage=make_usage(),
            parsed_output=self._parsed,
        )


def fake_client(messages: FakeMessages):
    return SimpleNamespace(beta=SimpleNamespace(messages=messages))


# ---------- config + llm ----------


def test_settings_defaults(monkeypatch):
    monkeypatch.delenv("DOCUMIND_MODEL", raising=False)
    monkeypatch.delenv("DOCUMIND_EFFORT", raising=False)
    settings = load_settings()
    assert settings.model == "claude-opus-5-5"
    assert settings.effort == "medium"


def test_invalid_effort_is_rejected(monkeypatch):
    monkeypatch.setenv("DOCUMIND_EFFORT", "super-high")
    with pytest.raises(ValueError, match="DOCUMIND_EFFORT"):
        load_settings()


def test_request_options_enable_fallback_for_opus():
    options = llm.request_options(SETTINGS)
    assert options["fallbacks"] == "default"
    assert options["betas"] == [llm.FALLBACK_BETA]
    assert options["output_config"] == {"effort": "medium"}


def test_request_options_skip_fallback_for_haiku():
    options = llm.request_options(Settings(model="claude-haiku-5-5", effort="low"))
    assert "fallbacks" not in options
    assert "betas" not in options


def test_estimate_cost():
    # 1M input tokens at $4 + 1M output tokens at $20
    assert llm.estimate_cost("claude-opus-5-5", 1_000_000, 1_000_000) == pytest.approx(
        24.0
    )
    assert llm.estimate_cost("unknown-model", 10, 10) is None


def test_usage_tracker_adds_up():
    tracker = llm.UsageTracker(model="claude-opus-5-5")
    tracker.add(make_usage(1000, 500))
    tracker.add(make_usage(1000, 500))
    assert (tracker.requests, tracker.input_tokens, tracker.output_tokens) == (
        2,
        2000,
        1000,
    )
    assert "2 request(s)" in tracker.summary()


def test_missing_api_key_gives_friendly_error(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(llm.MissingAPIKeyError, match=".env"):
        llm.make_client()


# ---------- phase 1: chat ----------


def test_chat_streams_and_keeps_history():
    messages = FakeMessages(stream=FakeStream(["Hel", "lo!"]))
    session = chat.ChatSession(fake_client(messages), SETTINGS)

    reply = session.send("Hi")

    assert reply == "Hello!"
    assert [m["role"] for m in session.messages] == ["user", "assistant"]
    assert messages.calls[0]["system"] == chat.CHAT_SYSTEM_PROMPT
    assert session.usage.requests == 1


def test_chat_resends_full_history_each_turn():
    messages = FakeMessages(stream=FakeStream(["ok"]))
    session = chat.ChatSession(fake_client(messages), SETTINGS)
    session.send("first")
    messages._stream = FakeStream(["ok again"])
    session.send("second")

    sent = messages.calls[1]["messages"]
    assert [m["role"] for m in sent] == ["user", "assistant", "user"]


def test_chat_drops_refused_turn():
    messages = FakeMessages(stream=FakeStream([], stop_reason="refusal"))
    session = chat.ChatSession(fake_client(messages), SETTINGS)
    assert session.send("something") == ""
    assert session.messages == []


# ---------- phase 2: summarize ----------

SAMPLE = DocumentSummary(
    title="Virtual environments",
    summary="They isolate packages per project.",
    key_points=["One per project", "Don't commit .venv"],
    tags=["python", "venv"],
    difficulty="beginner",
)


def test_summary_messages_include_few_shot_example():
    msgs = build_summary_messages("My doc")
    assert [m["role"] for m in msgs] == ["user", "assistant", "user"]
    assert "My doc" in msgs[-1]["content"]


def test_summarize_returns_validated_object():
    messages = FakeMessages(parsed=SAMPLE)
    result = summarize_text(fake_client(messages), SETTINGS, "some text")
    assert result.title == "Virtual environments"
    assert messages.calls[0]["output_format"] is DocumentSummary


def test_summarize_raises_on_refusal():
    messages = FakeMessages(parsed=None, stop_reason="refusal")
    with pytest.raises(SummaryError, match="declined"):
        summarize_text(fake_client(messages), SETTINGS, "some text")


def test_read_document_errors(tmp_path):
    with pytest.raises(SummaryError, match="not found"):
        read_document(tmp_path / "missing.md")

    pdf = tmp_path / "file.pdf"
    pdf.write_text("x")
    with pytest.raises(SummaryError, match="Unsupported"):
        read_document(pdf)

    empty = tmp_path / "empty.md"
    empty.write_text("   ")
    with pytest.raises(SummaryError, match="empty"):
        read_document(empty)


def test_read_document_ok(tmp_path):
    doc = tmp_path / "notes.md"
    doc.write_text("# Notes\nhello", encoding="utf-8")
    assert read_document(doc).startswith("# Notes")
