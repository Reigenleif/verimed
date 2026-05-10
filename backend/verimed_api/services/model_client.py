from __future__ import annotations

import requests

from ..config import get_settings


class ModelClient:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.qa_model_name = self.settings.model_name
        self.active_provider = self._resolve_provider()

    def _resolve_provider(self) -> str:
        provider = self.settings.provider.lower().strip()
        if provider in {"ollama", "llama_cpp", "demo"}:
            return provider
        # Auto-mode picks the first healthy provider; demo is last-resort fallback.
        if self._check_ollama():
            return "ollama"
        if self._check_llama_cpp():
            return "llama_cpp"
        return "demo"

    def _check_ollama(self) -> bool:
        try:
            response = requests.get(
                f"{self.settings.ollama_url.rstrip('/')}/api/tags",
                timeout=self.settings.request_timeout_seconds,
            )
            return response.status_code == 200
        except requests.RequestException:
            return False

    def _check_llama_cpp(self) -> bool:
        probe_urls = [
            f"{self.settings.llama_cpp_url.rstrip('/')}/health",
            f"{self.settings.llama_cpp_url.rstrip('/')}/v1/models",
        ]
        for url in probe_urls:
            try:
                response = requests.get(url, timeout=self.settings.request_timeout_seconds)
                if response.status_code == 200:
                    return True
            except requests.RequestException:
                continue
        return False

    def _call_ollama(self, prompt: str, max_tokens: int = 220) -> str:
        response = requests.post(
            f"{self.settings.ollama_url.rstrip('/')}/api/generate",
            json={
                "model": self.qa_model_name,
                "prompt": prompt,
                "stream": False,
                "options": {"num_predict": max_tokens},
            },
            timeout=self.settings.request_timeout_seconds,
        )
        response.raise_for_status()
        payload = response.json()
        return str(payload.get("response", "")).strip()

    def _call_llama_cpp(self, prompt: str, max_tokens: int = 220) -> str:
        # Prefer OpenAI-compatible endpoint when available.
        response = requests.post(
            f"{self.settings.llama_cpp_url.rstrip('/')}/v1/chat/completions",
            json={
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": max_tokens,
                "temperature": 0.1,
            },
            timeout=self.settings.request_timeout_seconds,
        )
        if response.status_code == 404:
            # Fallback to legacy llama.cpp completion API.
            fallback = requests.post(
                f"{self.settings.llama_cpp_url.rstrip('/')}/completion",
                json={"prompt": prompt, "n_predict": max_tokens, "temperature": 0.1},
                timeout=self.settings.request_timeout_seconds,
            )
            fallback.raise_for_status()
            payload = fallback.json()
            return str(payload.get("content", "")).strip()

        response.raise_for_status()
        payload = response.json()
        choices = payload.get("choices", [])
        if not choices:
            return ""
        message = choices[0].get("message", {})
        return str(message.get("content", "")).strip()

    def _generate(self, prompt: str, max_tokens: int = 220) -> str:
        if self.active_provider == "ollama":
            return self._call_ollama(prompt, max_tokens=max_tokens)
        if self.active_provider == "llama_cpp":
            return self._call_llama_cpp(prompt, max_tokens=max_tokens)
        return ""

    def summarize(self, text: str) -> str:
        prompt = (
            "You are a medical document summarization assistant. "
            "Summarize the following document in 4 concise sentences and avoid unsupported claims.\n\n"
            f"Document:\n{text[:6000]}"
        )
        if self.active_provider in {"ollama", "llama_cpp"}:
            try:
                response = self._generate(prompt, max_tokens=220)
                if response:
                    return response
            except requests.RequestException:
                pass
        return self._fallback_summary(text)

    def answer(self, question: str, evidence: list[str]) -> str:
        if self.active_provider in {"ollama", "llama_cpp"}:
            prompt = "\n".join(
                [
                    "You are a medical QA assistant.",
                    "Use only the provided evidence. If evidence is insufficient, say so clearly.",
                    f"Question: {question}",
                    "Evidence:",
                    *[f"- {item}" for item in evidence],
                ]
            )
            try:
                response = self._generate(prompt, max_tokens=260)
                if response:
                    return response
            except requests.RequestException:
                pass
        return self._fallback_answer(question, evidence)

    def _fallback_summary(self, text: str) -> str:
        sentences = [segment.strip() for segment in text.replace("\n", " ").split(".") if segment.strip()]
        if not sentences:
            return "No readable text was extracted from the document."
        return ". ".join(sentences[:4]) + ("." if len(sentences) > 4 else "")

    def _fallback_answer(self, question: str, evidence: list[str]) -> str:
        if evidence:
            return f"Based on the retrieved evidence, the most relevant points are: {'; '.join(evidence[:3])}."
        return f"I could not find enough evidence to answer '{question}' confidently."

    def provider_status(self) -> str:
        return self.active_provider
