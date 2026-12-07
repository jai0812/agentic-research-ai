"""Unit tests for search normalization and evidence gathering (mocked DDGS).

Mocks are explicitly NOT evidence of live execution; the real end-to-end run is
recorded separately in evaluation/results.jsonl.
"""
from __future__ import annotations

import src.search as search


def _fake_results(mapping):
    """Return a fake raw_search(query) that serves canned results per query."""
    def _inner(query, max_results=5):
        return [dict(r, _backend="fake") for r in mapping.get(query, [])]
    return _inner


def test_dedup_and_ids(monkeypatch):
    mapping = {
        "q1": [
            {"title": "A", "href": "https://a.com", "body": "aa"},
            {"title": "B", "href": "https://b.com", "body": "bb"},
        ],
        "q2": [
            {"title": "A-dup", "href": "https://a.com", "body": "dup"},  # duplicate URL
            {"title": "C", "href": "https://c.com", "body": "cc"},
        ],
    }
    monkeypatch.setattr(search, "raw_search", _fake_results(mapping))
    sources, log = search.gather_evidence(["q1", "q2"])
    urls = [s.url for s in sources]
    assert urls == ["https://a.com", "https://b.com", "https://c.com"]  # deduped
    assert [s.id for s in sources] == ["S1", "S2", "S3"]  # stable ids


def test_skip_non_public_and_malformed(monkeypatch):
    mapping = {
        "q": [
            {"title": "good", "href": "https://good.com", "body": "x"},
            {"title": "local", "href": "http://127.0.0.1/secret", "body": "x"},
            {"title": "file", "href": "file:///etc/passwd", "body": "x"},
            {"title": "empty", "href": "", "body": "x"},
        ]
    }
    monkeypatch.setattr(search, "raw_search", _fake_results(mapping))
    sources, _ = search.gather_evidence(["q"])
    assert [s.url for s in sources] == ["https://good.com"]


def test_evidence_cap(monkeypatch):
    many = [{"title": f"t{i}", "href": f"https://x{i}.com", "body": "b"} for i in range(20)]
    monkeypatch.setattr(search, "raw_search", _fake_results({"q": many}))
    sources, _ = search.gather_evidence(["q"], max_items=8)
    assert len(sources) == 8


def test_search_failure_is_reported_not_fatal(monkeypatch):
    def boom(query, max_results=5):
        raise search.SearchError("all backends failed")
    monkeypatch.setattr(search, "raw_search", boom)
    sources, log = search.gather_evidence(["q"])
    assert sources == []
    assert any("FAILED" in line for line in log)


def test_follow_up_excludes_existing_urls(monkeypatch):
    mapping = {"q": [{"title": "C", "href": "https://c.com", "body": "cc"}]}
    monkeypatch.setattr(search, "raw_search", _fake_results(mapping))
    sources, _ = search.gather_evidence(
        ["q"], start_index=5, existing_urls={"https://c.com"}
    )
    assert sources == []  # already seen → excluded
