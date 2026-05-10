from __future__ import annotations

from pathlib import Path

from ..config import get_settings


class LocalFileStore:
    def __init__(self) -> None:
        settings = get_settings()
        self.root = settings.storage_dir
        self.uploads = self.root / "uploads"
        self.results = self.root / "results"
        self.uploads.mkdir(parents=True, exist_ok=True)
        self.results.mkdir(parents=True, exist_ok=True)

    def save_upload(self, name: str, content: bytes) -> Path:
        path = self.uploads / name
        path.write_bytes(content)
        return path

    def save_result(self, name: str, content: str) -> Path:
        path = self.results / name
        path.write_text(content, encoding="utf-8")
        return path
