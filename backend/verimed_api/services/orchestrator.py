from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from fastapi import UploadFile

from ..models import AnalysisRecord, SessionLocal, init_db
from ..schemas import AnalysisResponse, QAResponse, SearchResponse
from .document_processor import DocumentProcessor
from .file_store import LocalFileStore
from .model_client import ModelClient
from .retrieval import RetrievalService
from .scoring import ScoringEngine


@dataclass
class DocumentBundle:
    name: str
    path: Path
    text: str


class VeriMedOrchestrator:
    def __init__(self) -> None:
        init_db()
        self.document_processor = DocumentProcessor()
        self.file_store = LocalFileStore()
        self.retrieval = RetrievalService()
        self.scoring = ScoringEngine()
        self.model_client = ModelClient()

    async def ingest_upload(self, file: UploadFile) -> DocumentBundle:
        raw = await file.read()
        saved = self.file_store.save_upload(file.filename or "uploaded_document", raw)
        text = self.document_processor.extract_text(saved)
        return DocumentBundle(name=file.filename or saved.name, path=saved, text=text)

    def analyze_text(self, document_name: str, text: str, document_type: str = "unknown") -> AnalysisResponse:
        claims = self.document_processor.extract_claim_candidates(text)
        scored_claims = []
        sources: list[str] = []
        risk_notes: list[str] = []

        for claim in claims:
            retrieved = self.retrieval.retrieve(claim, limit=5)
            retrieval_payload = [(hit.title, hit.snippet, hit.stance, hit.score) for hit in retrieved]
            claim_result = self.scoring.score_claim(claim, retrieval_payload)
            scored_claims.append(claim_result)
            sources.extend(hit.source for hit in retrieved)
            if claim_result.label != "supported":
                risk_notes.append(f"{claim_result.label.upper()}: {claim_result.claim}")

        summary = self.model_client.summarize(text)
        confidence = self.scoring.document_confidence(scored_claims)
        analysis = AnalysisResponse(
            document_name=document_name,
            summary=summary,
            confidence_score=confidence,
            risk_notes=risk_notes[:10],
            claims=scored_claims,
            sources=sorted(set(sources)),
        )
        self._persist_analysis(document_name, document_type, text, analysis)
        return analysis

    def answer_question(self, question: str) -> QAResponse:
        retrieval_hits = self.retrieval.retrieve(question, limit=5)
        evidence_lines = [
            f"{hit.title} ({hit.source}{f', {hit.citation_url}' if hit.citation_url else ''}): {hit.snippet}"
            for hit in retrieval_hits
        ]
        answer = self.model_client.answer(question, evidence_lines)
        confidence = 0.8 if retrieval_hits else 0.35
        return QAResponse(answer=answer, confidence=confidence, sources=[hit.source for hit in retrieval_hits])

    def search_claim(self, claim: str, limit: int = 5) -> SearchResponse:
        results = self.retrieval.retrieve(claim, limit=limit)
        return SearchResponse(claim=claim, results=results)

    def list_history(self) -> list[AnalysisRecord]:
        with SessionLocal() as session:
            return session.query(AnalysisRecord).order_by(AnalysisRecord.created_at.desc()).all()

    def get_analysis(self, analysis_id: int) -> AnalysisRecord | None:
        with SessionLocal() as session:
            return session.get(AnalysisRecord, analysis_id)

    def _persist_analysis(self, document_name: str, document_type: str, text: str, analysis: AnalysisResponse) -> None:
        with SessionLocal() as session:
            record = AnalysisRecord(
                document_name=document_name,
                document_type=document_type,
                document_text=text,
                summary=analysis.summary,
                confidence_score=analysis.confidence_score,
                claims_json=json.dumps([claim.model_dump() for claim in analysis.claims]),
                risk_notes_json=json.dumps(analysis.risk_notes),
                sources_json=json.dumps(analysis.sources),
            )
            session.add(record)
            session.commit()

    def provider_status(self) -> str:
        return self.model_client.provider_status()
