from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


Verdict = Literal["TRUE", "PARTIALLY TRUE", "FALSE", "NOT ENOUGH EVIDENCE"]


class FeatureRequest(BaseModel):
    content: str = ""
    reference: str | None = None
    image_notes: str | None = None
    limit: int = Field(default=5, ge=1, le=10)
    developer_mode: bool = False


class EvidenceItem(BaseModel):
    title: str
    snippet: str
    source: str
    citation_url: str | None = None
    stance: str
    score: float = Field(ge=0.0, le=1.0)


class AgentTraceStep(BaseModel):
    agent: str
    action: str
    detail: str
    confidence: float = Field(ge=0.0, le=1.0)


class EvaluationResponse(BaseModel):
    feature: str
    action: str
    claims: list[str] = Field(default_factory=list)
    evidence: list[EvidenceItem] = Field(default_factory=list)
    verdict: Verdict
    confidence: float = Field(ge=0.0, le=1.0)
    explanation: str
    agent_trace: list[AgentTraceStep] = Field(default_factory=list)
    generated_text: str | None = None


class FeatureListItem(BaseModel):
    feature: str
    actions: list[str]
    role: Literal["evaluator", "generator"]
    description: str


class FeatureCatalogResponse(BaseModel):
    items: list[FeatureListItem]