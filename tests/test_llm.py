"""Unit tests for the LLM adapter's JSON parsing and one-shot repair.

These exercise the structured-output plumbing without touching Ollama.
"""
from __future__ import annotations

import pytest

from src.llm import LLMClient, LLMError
from src.schemas import SearchQueries


def test_try_parse_plain_json():
    obj, err = LLMClient._try_parse('{"queries": ["a", "b"]}', SearchQueries)
    assert obj and obj.queries == ["a", "b"] and err == ""


def test_try_parse_code_fenced_json():
    obj, _ = LLMClient._try_parse('```json\n{"queries": ["a"]}\n```', SearchQueries)
    assert obj and obj.queries == ["a"]


def test_try_parse_embedded_json():
    obj, _ = LLMClient._try_parse('Sure! {"queries": ["a"]} hope that helps',
                                  SearchQueries)
    assert obj and obj.queries == ["a"]


def test_try_parse_rejects_garbage():
    obj, err = LLMClient._try_parse("not json at all", SearchQueries)
    assert obj is None and err


def test_repair_attempt_then_success(monkeypatch):
    llm = LLMClient.__new__(LLMClient)  # bypass network __init__
    llm.model = "fake"
    llm.temperature = 0.0
    llm.stats = []
    seq = ["broken {", '{"queries": ["ok"]}']  # first bad, repair good

    def fake_chat(messages, fmt=None):
        return seq.pop(0), {"prompt_tokens": 1, "output_tokens": 1}

    llm._chat = fake_chat
    out = llm.generate_structured("sys", "user", SearchQueries, role="planner")
    assert out.queries == ["ok"]
    assert llm.stats[-1].repaired is True  # repair was used and recorded


def test_repair_exhausted_raises(monkeypatch):
    llm = LLMClient.__new__(LLMClient)
    llm.model = "fake"
    llm.temperature = 0.0
    llm.stats = []

    def fake_chat(messages, fmt=None):
        return "still broken", {"prompt_tokens": 1, "output_tokens": 1}

    llm._chat = fake_chat
    with pytest.raises(LLMError):
        llm.generate_structured("sys", "user", SearchQueries, role="planner")
