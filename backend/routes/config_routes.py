import requests
from fastapi import APIRouter
from pydantic import BaseModel
from backend.llm.factory import get_config, save_config, get_provider

router = APIRouter()


class ConfigUpdate(BaseModel):
    provider: str = "openai"
    api_key: str = ""
    model: str = "gpt-4o"
    azure_endpoint: str = ""
    azure_api_version: str = "2024-02-01"
    azure_deployment: str = ""
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "llama3"


@router.get("")
async def get_configuration():
    config = get_config()
    result = dict(config)
    if result.get("api_key"):
        key = result["api_key"]
        result["api_key_preview"] = f"{'*' * max(0, len(key)-4)}{key[-4:]}"
    return result


@router.post("")
async def update_configuration(config: ConfigUpdate):
    save_config(config.model_dump())
    return {"success": True, "message": "Configuration sauvegardée avec succès."}


@router.post("/test")
async def test_connection():
    try:
        provider = get_provider()
        ok = provider.test_connection()
        if ok:
            return {"success": True, "message": "Connexion établie avec succès."}
        return {"success": False, "message": "Connexion échouée. Vérifiez vos paramètres."}
    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/ollama-models")
async def get_ollama_models():
    config = get_config()
    url = config.get("ollama_url", "http://localhost:11434").rstrip("/")
    try:
        r = requests.get(f"{url}/api/tags", timeout=5)
        r.raise_for_status()
        models = [m["name"] for m in r.json().get("models", [])]
        return {"models": models, "error": None}
    except Exception as e:
        return {"models": [], "error": str(e)}
