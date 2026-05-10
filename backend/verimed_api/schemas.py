from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


ClaimLabel = Literal["supported", "contradicted", "uncertain"]


class ClaimResult(BaseModel):
    claim: str
    label: ClaimLabel
    confidence: float = Field(ge=0.0, le=1.0)
    explanation: str
    evidence: list[str] = Field(default_factory=list)


class AnalysisResponse(BaseModel):
    document_name: str
    summary: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    risk_notes: list[str] = Field(default_factory=list)
    claims: list[ClaimResult] = Field(default_factory=list)
    sources: list[str] = Field(default_factory=list)
    document_id: int | None = None
    created_at: datetime | None = None


class QARequest(BaseModel):
    question: str


class QAResponse(BaseModel):
    answer: str
    confidence: float = Field(ge=0.0, le=1.0)
    sources: list[str] = Field(default_factory=list)


class SearchRequest(BaseModel):
    claim: str
    limit: int = Field(default=5, ge=1, le=10)


class SearchHit(BaseModel):
    title: str
    snippet: str
    source: str
    citation_url: str | None = None
    stance: Literal["supporting", "contradicting", "neutral"]
    score: float = Field(ge=0.0, le=1.0)


class SearchResponse(BaseModel):
    claim: str
    results: list[SearchHit]


class HistoryItem(BaseModel):
    id: int
    document_name: str
    summary: str
    confidence_score: float
    created_at: datetime


class HistoryResponse(BaseModel):
    items: list[HistoryItem]
