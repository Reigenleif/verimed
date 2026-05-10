from __future__ import annotations

from pathlib import Path

from docx import Document as DocxDocument
from pypdf import PdfReader


class DocumentProcessor:
    supported_extensions = {".txt", ".pdf", ".docx"}

    def extract_text(self, path: Path) -> str:
        suffix = path.suffix.lower()
        if suffix == ".txt":
            return path.read_text(encoding="utf-8", errors="ignore")
        if suffix == ".pdf":
            reader = PdfReader(str(path))
            pages = [page.extract_text() or "" for page in reader.pages]
            return "\n".join(pages).strip()
        if suffix == ".docx":
            document = DocxDocument(str(path))
            return "\n".join(paragraph.text for paragraph in document.paragraphs).strip()
        raise ValueError(f"Unsupported file type: {suffix}")

    def extract_claim_candidates(self, text: str) -> list[str]:
        sentences = [segment.strip() for segment in text.replace("\n", " ").split(".")]
        claims: list[str] = []
        for sentence in sentences:
            cleaned = sentence.strip()
            if len(cleaned) < 20:
                continue
            lowered = cleaned.lower()
            signal_words = [
                "cure",
                "treat",
                "causes",
                "safe",
                "risk",
                "dose",
                "vaccine",
                "drug",
                "antibiotic",
                "blood pressure",
                "diabetes",
                "%",
                "mg",
            ]
            if any(word in lowered for word in signal_words):
                claims.append(cleaned)
        return claims[:10]
