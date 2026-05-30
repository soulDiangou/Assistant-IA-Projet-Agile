import uvicorn
import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.routes.config_routes import router as config_router
from backend.routes.stories_routes import router as stories_router
from backend.routes.testcases_routes import router as testcases_router
from backend.routes.robot_routes import router as robot_router
from backend.routes.report_routes import router as report_router

CONFIG_FILE = Path("config.json")
if not CONFIG_FILE.exists():
    CONFIG_FILE.write_text(json.dumps({
        "provider": "openai",
        "api_key": "",
        "model": "gpt-4o",
        "azure_endpoint": "",
        "azure_api_version": "2024-02-01",
        "azure_deployment": "",
        "ollama_url": "http://localhost:11434",
        "ollama_model": "llama3"
    }, indent=2))

app = FastAPI(title="Assistant IA dans projet Agile", version="1.0.0")

app.include_router(config_router, prefix="/api/config")
app.include_router(stories_router, prefix="/api/stories")
app.include_router(testcases_router, prefix="/api/testcases")
app.include_router(robot_router, prefix="/api/robot")
app.include_router(report_router, prefix="/api/report")

app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/")
async def serve_index():
    return FileResponse("frontend/index.html")

@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    file_path = Path("frontend") / full_path
    if file_path.exists() and file_path.is_file():
        return FileResponse(file_path)
    return FileResponse("frontend/index.html")

if __name__ == "__main__":
    print("\n🚀 Démarrage de l'Assistant IA dans projet Agile...")
    print("📍 Interface web  : http://localhost:8000")
    print("📚 Docs API       : http://localhost:8000/docs")
    print("   (Ctrl+C pour arrêter)\n")
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=False)
