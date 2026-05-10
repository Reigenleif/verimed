from __future__ import annotations

from dataclasses import dataclass, field

from ..feature_schemas import AgentTraceStep, EvaluationResponse, EvidenceItem, FeatureRequest
from ..schemas import ClaimResult
from .document_processor import DocumentProcessor
from .model_client import ModelClient
from .retrieval import RetrievalService
from .scoring import ScoringEngine
from .toolbox import ToolBox


@dataclass
class AgentRuntime:
    document_processor: DocumentProcessor = field(default_factory=DocumentProcessor)
    retrieval: RetrievalService = field(default_factory=RetrievalService)
    scoring: ScoringEngine = field(default_factory=ScoringEngine)
    model_client: ModelClient = field(default_factory=ModelClient)
    tools: ToolBox = field(default_factory=ToolBox)

    def __post_init__(self) -> None:
        self.tools.register("extract_claims", self.document_processor.extract_claim_candidates)
        self.tools.register("retrieve", lambda query, limit: self.retrieval.retrieve(query, limit))
        self.tools.register("score", lambda claim, hits: self.scoring.score_claim(claim, hits))

    def run(self, feature: str, action: str, payload: FeatureRequest, depth: int = 0, trace: list[AgentTraceStep] | None = None) -> EvaluationResponse:
        trace = list(trace or [])
        trace.append(AgentTraceStep(agent="orchestrator", action="plan", detail=f"{feature}/{action}", confidence=0.8))
        seed_text = self._seed_text(feature, payload)
        claims = self.tools.call("extract_claims", seed_text) or [seed_text[:120] or "No claim extracted."]
        trace.append(AgentTraceStep(agent="premise-extraction", action="extract", detail=f"{len(claims)} claims identified.", confidence=0.72))
        evidence = self._evidence(claims, payload.limit)
        scored = [self.tools.call("score", claim, self._score_payload(evidence)) for claim in claims]
        verdict, confidence, explanation = self._verdict(scored, evidence, feature, action)
        trace.append(AgentTraceStep(agent="verification", action="score", detail=explanation, confidence=confidence))
        if confidence < 0.62 and depth == 0:
            trace.append(AgentTraceStep(agent="critic", action="recheck", detail="Confidence below threshold; re-running with refined context.", confidence=0.45))
            refined = FeatureRequest(content=f"{payload.content} {payload.reference or ''}".strip(), reference=payload.reference, image_notes=payload.image_notes, limit=payload.limit, developer_mode=payload.developer_mode)
            return self.run(feature, action, refined, depth=1, trace=trace)
        generated_text = self._generate(feature, action, seed_text, evidence)
        return EvaluationResponse(feature=feature, action=action, claims=[claim.claim for claim in scored], evidence=evidence, verdict=verdict, confidence=confidence, explanation=explanation, agent_trace=trace, generated_text=generated_text)

    def _seed_text(self, feature: str, payload: FeatureRequest) -> str:
        parts = [payload.content, payload.reference or "", payload.image_notes or ""]
        if feature.startswith("image") or feature.startswith("multimodal"):
            return " ".join(part for part in parts if part).strip()
        return payload.content or payload.reference or payload.image_notes or ""

    def _evidence(self, claims: list[str], limit: int) -> list[EvidenceItem]:
        hits = self.retrieval.retrieve(" ".join(claims[:2]), limit=limit)
        return [EvidenceItem(**hit.model_dump()) for hit in hits]

    def _score_payload(self, evidence: list[EvidenceItem]) -> list[tuple[str, str, str, float]]:
        return [(item.title, item.snippet, item.stance, item.score) for item in evidence]

    def _verdict(self, scored: list[ClaimResult], evidence: list[EvidenceItem], feature: str, action: str) -> tuple[str, float, str]:
        labels = [claim.label for claim in scored]
        confidence = round(min(0.98, max(0.35, sum(claim.confidence for claim in scored) / max(1, len(scored)) + len(evidence) * 0.04)), 3)
        if labels and all(label == "supported" for label in labels):
            return "TRUE", confidence, f"{feature}/{action} found aligned evidence for all extracted claims."
        if "contradicted" in labels and "supported" in labels:
            return "PARTIALLY TRUE", confidence, f"{feature}/{action} found mixed evidence across the extracted claims."
        if labels and all(label == "contradicted" for label in labels):
            return "FALSE", confidence, f"{feature}/{action} found conflicting evidence for the extracted claims."
        return "NOT ENOUGH EVIDENCE", confidence, f"{feature}/{action} did not surface enough aligned evidence to decide confidently."

    def _generate(self, feature: str, action: str, seed_text: str, evidence: list[EvidenceItem]) -> str:
        prompt = f"{feature}/{action}: {seed_text}\nEvidence: {'; '.join(item.title for item in evidence[:3])}"
        if action in {"summary", "question-answer", "diagnosis", "treatment-plan", "cited-report"}:
            return self.model_client.answer(prompt, [item.snippet for item in evidence])
        return self.model_client.summarize(prompt)