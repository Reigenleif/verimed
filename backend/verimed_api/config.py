from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR.parent / "data"
DEFAULT_DB_PATH = DATA_DIR / "verimed.db"


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv("DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH.as_posix()}")
    storage_dir: Path = Path(os.getenv("VERIMED_STORAGE_DIR", DATA_DIR / "storage"))
    knowledge_base_path: Path = DATA_DIR / "medical_corpus.json"
    ollama_url: str = os.getenv("OLLAMA_URL", "http://localhost:11434")
    llama_cpp_url: str = os.getenv("LLAMA_CPP_URL", "http://localhost:8080")
    provider: str = os.getenv("VERIMED_PROVIDER", "auto")
    model_name: str = os.getenv("VERIMED_MODEL_NAME", "gemma3")
    request_timeout_seconds: float = float(os.getenv("VERIMED_REQUEST_TIMEOUT_SECONDS", "30"))


def get_settings() -> Settings:
    return Settings()
