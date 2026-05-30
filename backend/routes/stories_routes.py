import json
import re
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from backend.llm.factory import get_provider
from backend.exporters.formatters import format_stories
from backend.exporters.pdf_exporter import generate_pdf

router = APIRouter()

SYSTEM_PROMPT = (
    "Tu es un expert Agile et Product Owner expérimenté. "
    "Tu génères des user stories précises, bien structurées et directement utilisables en sprint planning. "
    "Tu réponds toujours avec du JSON valide uniquement, sans texte avant ou après, sans markdown."
)


def parse_json(text: str):
    text = re.sub(r"```json\s*", "", text)
    text = re.sub(r"```\s*", "", text)
    text = text.strip()
    match = re.search(r"(\[.*\]|\{.*\})", text, re.DOTALL)
    if match:
        text = match.group(1)
    return json.loads(text)


class StoryRequest(BaseModel):
    need: str


class ExportRequest(BaseModel):
    stories: list
    format: str


@router.post("/generate")
async def generate_stories(request: StoryRequest):
    try:
        provider = get_provider()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    prompt = f"""Génère des user stories au format Agile pour le besoin suivant :

{request.need}

Réponds avec un tableau JSON (entre 3 et 10 user stories). Chaque user story :
- id : "US-001", "US-002", etc.
- title : titre court et explicite
- as_a : rôle de l'utilisateur
- i_want : fonctionnalité souhaitée
- so_that : bénéfice attendu
- priority : "Must Have" | "Should Have" | "Could Have" | "Won't Have"
- score : entier de 1 à 10
- acceptance_criteria : tableau de chaînes
- story_points : 1, 2, 3, 5, 8 ou 13

Réponds UNIQUEMENT avec le tableau JSON."""

    try:
        raw = provider.generate(prompt, SYSTEM_PROMPT)
        stories = parse_json(raw)
        if not isinstance(stories, list):
            stories = [stories]
        return {"stories": stories}
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="La réponse du modèle n'est pas du JSON valide. Réessayez.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/export")
async def export_stories(request: ExportRequest):
    fmt = request.format.lower()
    try:
        if fmt == "pdf":
            content = generate_pdf("user_stories", request.stories)
            return Response(content=content, media_type="application/pdf",
                            headers={"Content-Disposition": "attachment; filename=user_stories.pdf"})
        content, media_type, filename = format_stories(request.stories, fmt)
        return Response(content=content.encode("utf-8"), media_type=media_type,
                        headers={"Content-Disposition": f"attachment; filename={filename}"})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
