"""Pydantic schemas for validated structured outputs and evidence.

Every value that crosses the model boundary is validated here. The model never
produces executable actions or URLs that are trusted directly — source URLs are
rendered from the evidence registry, not from model output.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


# --------------------------------------------------------------------------
# Evidence
# --------------------------------------------------------------------------
class Source(BaseModel):
    """A single normalized, deduplicated piece of web evidence."""

    id: str = Field(..., description="Stable source id, e.g. 'S1'")
    title: str = ""
    url: str = ""
    snippet: str = ""
    query: str = Field("", description="Query that produced this result")
    retrieved_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    def as_prompt_block(self) -> str:
        """Render as untrusted evidence data for a prompt (never executed)."""
        snippet = (self.snippet or "").strip().replace("\n", " ")
        if len(snippet) > 500:
            snippet = snippet[:500] + "…"
        return f"[{self.id}] {self.title}\nURL: {self.url}\nSnippet: {snippet}"


# --------------------------------------------------------------------------
# Planner
# --------------------------------------------------------------------------
class SearchQueries(BaseModel):
    """Planner output: one or two concise search queries."""

    queries: List[str] = Field(..., min_length=1, max_length=2)

    @field_validator("queries")
    @classmethod
    def _clean(cls, v: List[str]) -> List[str]:
        out: List[str] = []
        for q in v:
            q = (q or "").strip()
            if q and len(q) <= 200:
                out.append(q)
        if not out:
            raise ValueError("no valid, non-empty queries")
        return out[:2]


# --------------------------------------------------------------------------
# Writer
# --------------------------------------------------------------------------
class Candidate(BaseModel):
    """Writer output: a concise answer with citations to source ids."""

    answer: str = Field(..., min_length=1)
    citations: List[str] = Field(default_factory=list)

    @field_validator("citations")
    @classmethod
    def _dedup(cls, v: List[str]) -> List[str]:
        seen, out = set(), []
        for c in v:
            c = (c or "").strip().upper()
            if c and c not in seen:
                seen.add(c)
                out.append(c)
        return out


# --------------------------------------------------------------------------
# Critic
# --------------------------------------------------------------------------
class CriticScores(BaseModel):
    """Per-dimension critic scores (each 0-2). Total is computed in Python."""

    relevance: int = Field(..., ge=0, le=2)
    factual_support: int = Field(..., ge=0, le=2)
    citation_coverage: int = Field(..., ge=0, le=2)
    completeness: int = Field(..., ge=0, le=2)
    uncertainty_handling: int = Field(..., ge=0, le=2)
    critique: str = ""
    missing_information: str = ""
    follow_up_query: Optional[str] = None

    @field_validator("follow_up_query")
    @classmethod
    def _clean_follow_up(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        v = v.strip()
        return v[:200] if v else None

    @property
    def total(self) -> int:
        """Deterministic sum (0-10) — never trust model arithmetic."""
        return (
            self.relevance
            + self.factual_support
            + self.citation_coverage
            + self.completeness
            + self.uncertainty_handling
        )


# --------------------------------------------------------------------------
# Assembled results
# --------------------------------------------------------------------------
class Evaluation(BaseModel):
    """A critic evaluation bound to a specific candidate."""

    scores: CriticScores
    total: int
    valid: bool = Field(..., description="≥1 valid citation and no unknown ids")
    unknown_citations: List[str] = Field(default_factory=list)


class AgentResult(BaseModel):
    """Final result returned by the agent pipeline."""

    question: str
    answer: str
    sources: List[Source]
    score: int
    max_score: int = 10
    grounded: bool
    rounds: int
    elapsed_seconds: float
    model: str
    trace: List[str] = Field(default_factory=list)
    note: str = ""
