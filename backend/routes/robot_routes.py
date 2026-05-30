import json
import re
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from backend.llm.factory import get_provider
from backend.exporters.pdf_exporter import generate_pdf

router = APIRouter()

SYSTEM_PROMPT = (
    "Tu es un expert en automatisation de tests avec Robot Framework. "
    "Tu génères des scripts Robot Framework complets, bien structurés et directement exécutables. "
    "Tu utilises SeleniumLibrary ou BuiltIn selon le contexte."
)


class RobotRequest(BaseModel):
    test_cases: str


class ExportRequest(BaseModel):
    script: str
    format: str


@router.post("/generate")
async def generate_robot_script(request: RobotRequest):
    try:
        provider = get_provider()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    prompt = f"""Génère un script Robot Framework complet pour les cas de test suivants :

{request.test_cases}

Le script doit :
- Inclure les sections *** Settings ***, *** Variables ***, *** Test Cases ***, *** Keywords ***
- Utiliser SeleniumLibrary si des interactions UI sont nécessaires, sinon BuiltIn
- Avoir des noms de tests et keywords en français explicites
- Inclure des [Documentation] pour chaque test
- Inclure des [Tags] pertinents
- Gérer le setup et teardown si nécessaire

Génère UNIQUEMENT le code Robot Framework, sans explication."""

    try:
        script = provider.generate(prompt, SYSTEM_PROMPT)
        script = re.sub(r"```robot\s*", "", script)
        script = re.sub(r"```\s*$", "", script, flags=re.MULTILINE)
        script = script.strip()
        return {"script": script}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/export")
async def export_robot_script(request: ExportRequest):
    fmt = request.format.lower()
    try:
        if fmt == "pdf":
            content = generate_pdf("robot", request.script)
            return Response(content=content, media_type="application/pdf",
                            headers={"Content-Disposition": "attachment; filename=robot_tests.pdf"})
        elif fmt == "robot":
            return Response(content=request.script.encode("utf-8"), media_type="text/plain",
                            headers={"Content-Disposition": "attachment; filename=tests.robot"})
        elif fmt == "markdown":
            md = f"# Scripts Robot Framework\n\n```robot\n{request.script}\n```\n"
            return Response(content=md.encode("utf-8"), media_type="text/markdown",
                            headers={"Content-Disposition": "attachment; filename=robot_tests.md"})
        else:
            return Response(content=request.script.encode("utf-8"), media_type="text/plain",
                            headers={"Content-Disposition": "attachment; filename=robot_tests.txt"})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
