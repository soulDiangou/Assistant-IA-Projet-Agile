import json
from pathlib import Path
from .base import LLMProvider
from .openai_provider import OpenAIProvider
from .anthropic_provider import AnthropicProvider
from .azure_provider import AzureOpenAIProvider
from .ollama_provider import OllamaProvider

CONFIG_FILE = Path("config.json")


def get_config() -> dict:
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    return {}


def save_config(config: dict):
    CONFIG_FILE.write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")


def get_provider() -> LLMProvider:
    config = get_config()
    provider = config.get("provider", "openai")

    if provider == "openai":
        api_key = config.get("api_key", "")
        if not api_key:
            raise ValueError("Clé API OpenAI non configurée.")
        return OpenAIProvider(api_key=api_key, model=config.get("model", "gpt-4o"))

    elif provider == "anthropic":
        api_key = config.get("api_key", "")
        if not api_key:
            raise ValueError("Clé API Anthropic non configurée.")
        return AnthropicProvider(api_key=api_key, model=config.get("model", "claude-sonnet-4-6"))

    elif provider == "azure":
        api_key = config.get("api_key", "")
        if not api_key:
            raise ValueError("Clé API Azure OpenAI non configurée.")
        return AzureOpenAIProvider(
            api_key=api_key,
            endpoint=config.get("azure_endpoint", ""),
            deployment=config.get("azure_deployment", ""),
            api_version=config.get("azure_api_version", "2024-02-01"),
        )

    elif provider == "ollama":
        return OllamaProvider(
            url=config.get("ollama_url", "http://localhost:11434"),
            model=config.get("ollama_model", "llama3"),
        )

    else:
        raise ValueError(f"Provider inconnu : {provider}")
