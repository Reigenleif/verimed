from __future__ import annotations

from .knowledge_base import KnowledgeBase
from ..schemas import SearchHit


class RetrievalService:
    def __init__(self, knowledge_base: KnowledgeBase | None = None) -> None:
        self.knowledge_base = knowledge_base or KnowledgeBase()

    def retrieve(self, query: str, limit: int = 5) -> list[SearchHit]:
        results = []
        for entry, score in self.knowledge_base.search(query, limit=limit):
            results.append(
                SearchHit(
                    title=entry.title,
                    snippet=entry.snippet,
                    source=entry.source,
                    citation_url=entry.citation_url,
                    stance=entry.stance,
                    score=score,
                )
            )
        return results
