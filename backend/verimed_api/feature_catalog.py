from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from .feature_schemas import FeatureListItem


Role = Literal["evaluator", "generator"]


@dataclass(frozen=True)
class FeatureSpec:
    feature: str
    role: Role
    actions: tuple[str, ...]
    description: str


FEATURE_SPECS: tuple[FeatureSpec, ...] = (
    FeatureSpec("doc-checker", "evaluator", ("check", "extract-premises", "explain", "sources", "score"), "Document fact checking."),
    FeatureSpec("image-desc-checker", "evaluator", ("check", "extract-claims", "grounding", "score"), "Image description grounding."),
    FeatureSpec("qa-checker", "evaluator", ("check", "evidence", "uncertainty"), "Clinical QA verification."),
    FeatureSpec("summary-checker", "evaluator", ("check", "faithfulness", "coverage"), "Medical summarization verification."),
    FeatureSpec("diagnosis-checker", "evaluator", ("check", "differential-analysis"), "Diagnosis consistency checking."),
    FeatureSpec("treatment-checker", "evaluator", ("check", "guideline-alignment"), "Treatment plan validation."),
    FeatureSpec("citation-checker", "evaluator", ("verify", "retrieve"), "Citation and evidence verification."),
    FeatureSpec("multimodal-checker", "evaluator", ("check", "alignment"), "Multimodal grounding checks."),
    FeatureSpec("generate", "generator", ("image-to-document", "image-to-description", "question-answer", "summary", "diagnosis", "treatment-plan", "cited-report", "multimodal-report", "adversarial-case", "bias-case"), "Generation counterparts."),
)


def catalog_items() -> list[FeatureListItem]:
    return [FeatureListItem(feature=spec.feature, actions=list(spec.actions), role=spec.role, description=spec.description) for spec in FEATURE_SPECS]


def spec_for(feature: str) -> FeatureSpec | None:
    return next((spec for spec in FEATURE_SPECS if spec.feature == feature), None)