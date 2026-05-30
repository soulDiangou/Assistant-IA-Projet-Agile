import requests
from .base import LLMProvider


class OllamaProvider(LLMProvider):
    def __init__(self, url: str = "http://localhost:11434", model: str = "llama3"):
        self.url = url.rstrip("/")
        self.model = model

    def generate(self, prompt: str, system_prompt: str = "") -> str:
        payload = {"model": self.model, "stream": False}
        if system_prompt:
            payload["system"] = system_prompt
        payload["prompt"] = prompt
        response = requests.post(f"{self.url}/api/generate", json=payload, timeout=180)
        response.raise_for_status()
        return response.json()["response"]

    def test_connection(self) -> bool:
        try:
            r = requests.get(f"{self.url}/api/tags", timeout=5)
            return r.ok
        except Exception:
            return False
