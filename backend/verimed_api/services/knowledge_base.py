from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from ..config import get_settings


@dataclass(frozen=True)
class KnowledgeEntry:
    title: str
    snippet: str
    source: str
    citation_url: str | None
    stance: str
    tags: list[str]


class KnowledgeBase:
    def __init__(self, path: Path | None = None) -> None:
        settings = get_settings()
        self.path = path or settings.knowledge_base_path
        self.entries = self._load_entries()

    def _load_entries(self) -> list[KnowledgeEntry]:
        raw_entries = json.loads(self.path.read_text(encoding="utf-8"))
        return [KnowledgeEntry(**entry) for entry in raw_entries]

    def search(self, query: str, limit: int = 5) -> list[tuple[KnowledgeEntry, float]]:
        query_terms = {term.lower() for term in query.replace("/", " ").split() if len(term) > 2}
        scored: list[tuple[KnowledgeEntry, float]] = []
        for entry in self.entries:
            haystack = " ".join([entry.title, entry.snippet, entry.source, " ".join(entry.tags)]).lower()
            overlap = sum(1 for term in query_terms if term in haystack)
            if overlap == 0:
                continue
            score = min(1.0, 0.2 + overlap / max(4, len(query_terms)))
            scored.append((entry, score))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:limit]
