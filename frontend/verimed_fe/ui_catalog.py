from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PageSpec:
    title: str
    feature: str
    actions: tuple[str, ...]
    primary_label: str
    secondary_label: str | None = None
    helper: str = ""
    generator_action: str | None = None
    accepts_upload: tuple[str, ...] = ()
    needs_image_notes: bool = False


PAGES: tuple[PageSpec, ...] = (
    PageSpec("Document Checker", "doc-checker", ("check", "extract-premises", "explain", "sources", "score"), "Document text", "Reference summary", "Upload a PDF, DOCX, or TXT and verify its claims.", "image-to-document", ("pdf", "docx", "txt")),
    PageSpec("Image Description Checker", "image-desc-checker", ("check", "extract-claims", "grounding", "score"), "Image description", "Ground truth notes", "Verify how well a caption matches the image description.", "image-to-description", ("png", "jpg", "jpeg", "webp"), True),
    PageSpec("QA Checker", "qa-checker", ("check", "evidence", "uncertainty"), "Question", "Reference answer", "Check whether a clinical answer is supported.", "question-answer"),
    PageSpec("Summary Checker", "summary-checker", ("check", "faithfulness", "coverage"), "Source text", "Candidate summary", "Evaluate whether a summary stays faithful to the source.", "summary"),
    PageSpec("Diagnosis Checker", "diagnosis-checker", ("check", "differential-analysis"), "Clinical case", "Proposed diagnosis", "Compare a diagnosis against the case context.", "diagnosis"),
    PageSpec("Treatment Checker", "treatment-checker", ("check", "guideline-alignment"), "Case notes", "Treatment plan", "Assess treatment guidance against the case.", "treatment-plan"),
    PageSpec("Citation Checker", "citation-checker", ("verify", "retrieve"), "Report text", "Citations or references", "Verify cited evidence and retrieve supporting snippets.", "cited-report"),
    PageSpec("Multimodal Checker", "multimodal-checker", ("check", "alignment"), "Text context", "Image notes", "Align image signals with the accompanying text.", "multimodal-report", (), True),
    PageSpec("Generate", "generate", ("image-to-document", "image-to-description", "question-answer", "summary", "diagnosis", "treatment-plan", "cited-report", "multimodal-report", "adversarial-case", "bias-case"), "Prompt or input text", "Reference context", "Create generator outputs for any supported feature."),
)


def page_titles() -> list[str]:
    return [page.title for page in PAGES]


def page_for(title: str) -> PageSpec:
    return next(page for page in PAGES if page.title == title)
