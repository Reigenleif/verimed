from __future__ import annotations

import os

import requests


API_BASE = os.getenv("VERIMED_API_BASE", "http://localhost:8000")


class VeriMedClient:
    def __init__(self, base_url: str = API_BASE) -> None:
        self.base_url = base_url.rstrip("/")

    def health(self) -> dict[str, object]:
        return requests.get(f"{self.base_url}/health", timeout=10).json()

    def catalog(self) -> dict[str, object]:
        return requests.get(f"{self.base_url}/features", timeout=10).json()

    def run(self, feature: str, action: str, payload: dict[str, object]) -> dict[str, object]:
        response = requests.post(f"{self.base_url}/{feature}/{action}", json=payload, timeout=120)
        response.raise_for_status()
        return response.json()
