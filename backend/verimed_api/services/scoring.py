from __future__ import annotations

from ..schemas import ClaimResult


class ScoringEngine:
    def score_claim(self, claim: str, retrieval_results: list[tuple[str, str, str, float]]) -> ClaimResult:
        support = sum(score for _, _, stance, score in retrieval_results if stance == "supporting")
        contradict = sum(score for _, _, stance, score in retrieval_results if stance == "contradicting")
        if support > contradict * 1.2 and support >= 0.25:
            label = "supported"
            confidence = min(0.98, 0.45 + support)
        elif contradict > support * 1.2 and contradict >= 0.25:
            label = "contradicted"
            confidence = min(0.98, 0.45 + contradict)
        else:
            label = "uncertain"
            confidence = min(0.75, 0.35 + max(support, contradict))

        evidence = [title for title, _, _, _ in retrieval_results[:3]]
        explanation_parts = []
        if label == "supported":
            explanation_parts.append("Retrieved evidence aligns with the claim.")
        elif label == "contradicted":
            explanation_parts.append("Retrieved evidence conflicts with the claim.")
        else:
            explanation_parts.append("The evidence is mixed or too weak to decide confidently.")
        if evidence:
            explanation_parts.append(f"Top sources: {', '.join(evidence)}.")

        return ClaimResult(
            claim=claim,
            label=label,
            confidence=round(confidence, 3),
            explanation=" ".join(explanation_parts),
            evidence=evidence,
        )

    def document_confidence(self, claims: list[ClaimResult]) -> float:
        if not claims:
            return 0.4
        return round(sum(claim.confidence for claim in claims) / len(claims), 3)
