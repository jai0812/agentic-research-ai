"""Unit tests for the agent loop with mocked LLM and search.

Covered: invalid citations rejected; low score triggers exactly one follow-up;
higher valid candidate retained; tie prefers earliest; no-results handled;
malformed-JSON repair; baseline skips search.

Mocks are NOT evidence of live execution (see evaluation/results.jsonl).
"""
from __future__ import annotations

import pytest

import src.agent as agent
from src.schemas import Candidate, CriticScores, SearchQueries, Source


# --------------------------------------------------------------------------
# A scriptable fake LLM keyed by role.
# --------------------------------------------------------------------------
class FakeLLM:
    def __init__(self, scripts, model="fake:0"):
        # scripts: dict role -> list of objects to return in order
        self.scripts = {k: list(v) for k, v in scripts.items()}
        self.model = model
        self.calls = []
        self.baseline_calls = 0

    def generate_structured(self, system, user, schema, role="structured"):
        self.calls.append(role)
        return self.scripts[role].pop(0)

    def generate_text(self, system, user, role="text"):
        self.calls.append(role)
        if role == "baseline":
            self.baseline_calls += 1
            return "baseline answer (no search)"
        return "text"


def _src(n):
    return [Source(id=f"S{i}", title=f"t{i}", url=f"https://x{i}.com", snippet="s")
            for i in range(1, n + 1)]


def _patch_search(monkeypatch, rounds):
    """rounds: list of (sources, log) returned by successive gather_evidence calls."""
    seq = list(rounds)

    def fake_gather(queries, start_index=1, existing_urls=None, max_items=8):
        return seq.pop(0) if seq else ([], ["no more"])

    monkeypatch.setattr(agent.search, "gather_evidence", fake_gather)


# --------------------------------------------------------------------------
def test_invalid_citation_marks_ungrounded():
    sources = _src(2)
    cand = Candidate(answer="Claim [S9].", citations=["S9"])  # S9 not retrieved
    scores = CriticScores(relevance=2, factual_support=2, citation_coverage=2,
                          completeness=2, uncertainty_handling=2)
    ev = agent.evaluate(cand, scores, sources)
    assert ev.valid is False
    assert ev.unknown_citations == ["S9"]
    assert ev.total == 10  # score still computed in Python


def test_valid_citation_is_grounded():
    sources = _src(2)
    cand = Candidate(answer="Claim [S1].", citations=["S1"])
    scores = CriticScores(relevance=1, factual_support=1, citation_coverage=1,
                          completeness=1, uncertainty_handling=1)
    ev = agent.evaluate(cand, scores, sources)
    assert ev.valid is True and ev.unknown_citations == [] and ev.total == 5


def test_low_score_triggers_exactly_one_followup(monkeypatch):
    _patch_search(monkeypatch, [(_src(2), ["r1"]), (_src(4)[2:], ["r2"])])
    low = CriticScores(relevance=1, factual_support=1, citation_coverage=1,
                       completeness=1, uncertainty_handling=1, follow_up_query="more")
    high = CriticScores(relevance=2, factual_support=2, citation_coverage=2,
                        completeness=2, uncertainty_handling=1)
    fake = FakeLLM({
        "planner": [SearchQueries(queries=["q"])],
        "writer": [Candidate(answer="A [S1]", citations=["S1"]),
                   Candidate(answer="B [S3]", citations=["S3"])],
        "critic": [low, high],
    })
    res = agent.run_agent("question", llm=fake)
    assert res.rounds == 2
    assert fake.calls.count("writer") == 2  # exactly one refinement, not a loop
    assert fake.calls.count("critic") == 2
    assert res.score == 9 and res.grounded is True  # higher candidate retained


def test_adequate_round1_skips_followup(monkeypatch):
    _patch_search(monkeypatch, [(_src(3), ["r1"])])
    high = CriticScores(relevance=2, factual_support=2, citation_coverage=2,
                        completeness=2, uncertainty_handling=0)  # total 8 == threshold
    fake = FakeLLM({
        "planner": [SearchQueries(queries=["q"])],
        "writer": [Candidate(answer="A [S1]", citations=["S1"])],
        "critic": [high],
    })
    res = agent.run_agent("question", llm=fake)
    assert res.rounds == 1
    assert fake.calls.count("writer") == 1  # no follow-up needed


def test_higher_valid_candidate_retained_tie_prefers_earliest():
    sources = _src(2)
    c1 = Candidate(answer="e [S1]", citations=["S1"])
    c2 = Candidate(answer="l [S2]", citations=["S2"])
    s = CriticScores(relevance=2, factual_support=2, citation_coverage=1,
                     completeness=1, uncertainty_handling=1)  # total 7 both
    e1 = agent.evaluate(c1, s, sources)
    e2 = agent.evaluate(c2, s, sources)
    best = agent._best([(c1, e1, 1), (c2, e2, 2)])
    assert best[0] is c1  # tie → earliest


def test_valid_preferred_over_higher_invalid():
    sources = _src(2)
    invalid = Candidate(answer="x [S9]", citations=["S9"])
    valid = Candidate(answer="y [S1]", citations=["S1"])
    hi = CriticScores(relevance=2, factual_support=2, citation_coverage=2,
                      completeness=2, uncertainty_handling=2)  # 10 but invalid cites
    lo = CriticScores(relevance=1, factual_support=1, citation_coverage=1,
                      completeness=0, uncertainty_handling=0)  # 3 but valid
    e_inv = agent.evaluate(invalid, hi, sources)
    e_val = agent.evaluate(valid, lo, sources)
    best = agent._best([(invalid, e_inv, 1), (valid, e_val, 2)])
    assert best[0] is valid  # grounded beats higher-but-ungrounded


def test_no_results_reports_insufficient(monkeypatch):
    _patch_search(monkeypatch, [([], ["search FAILED"])])
    fake = FakeLLM({"planner": [SearchQueries(queries=["q"])], "writer": [], "critic": []})
    res = agent.run_agent("question", llm=fake)
    assert res.grounded is False and res.note == "no_evidence" and res.score == 0
    assert "insufficient" in res.answer.lower()


def test_baseline_skips_search(monkeypatch):
    def explode(*a, **k):
        raise AssertionError("baseline must not call search")
    monkeypatch.setattr(agent.search, "gather_evidence", explode)
    fake = FakeLLM({"planner": [], "writer": [], "critic": []})
    out = agent.run_baseline(fake, "question")
    assert "baseline" in out and fake.baseline_calls == 1


def test_planner_falls_back_on_bad_output():
    class BadLLM(FakeLLM):
        def generate_structured(self, system, user, schema, role="structured"):
            raise RuntimeError("malformed")
    fake = BadLLM({})
    qs = agent.plan_queries(fake, "What is X?")
    assert qs == ["What is X?"]  # graceful fallback to the raw question
