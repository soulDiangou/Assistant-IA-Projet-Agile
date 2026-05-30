import json
import re
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from backend.llm.factory import get_provider
from backend.exporters.formatters import format_testcases
from backend.exporters.pdf_exporter import generate_pdf

router = APIRouter()

SYSTEM_PROMPT = (
    "Tu es un expert QA et testeur logiciel expérimenté. "
    "Tu génères des cas de test structurés, précis et exhaustifs. "
    "Tu réponds toujours avec du JSON valide uniquement, sans texte avant ou après, sans markdown."
)

MAX_TEST_CASES = 15


def parse_json(text: str):
    text = re.sub(r"```json\s*", "", text)
    text = re.sub(r"```\s*", "", text)
    text = text.strip()
    match = re.search(r"(\[.*\]|\{.*\})", text, re.DOTALL)
    if match:
        text = match.group(1)
    return json.loads(text)


class TestCaseRequest(BaseModel):
    user_story: str


class ExportRequest(BaseModel):
    test_cases: list
    format: str


@router.post("/generate")
async def generate_test_cases(request: TestCaseRequest):
    try:
        provider = get_provider()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    prompt = f"""Génère des cas de test structurés pour la user story suivante :

{request.user_story}

Génère MAXIMUM {MAX_TEST_CASES} cas de test. Inclus des cas positifs, négatifs et limites.
Réponds avec un tableau JSON. Chaque cas de test :
- id : "TC-001", "TC-002", etc.
- title : titre explicite du cas de test
- type : "Fonctionnel" | "Non-fonctionnel" | "Limite" | "Négatif"
- prerequisites : prérequis (chaîne)
- steps : tableau d'étapes (chaînes)
- expected_result : résultat attendu (chaîne)
- priority : "Haute" | "Moyenne" | "Basse"

Réponds UNIQUEMENT avec le tableau JSON."""

    try:
        raw = provider.generate(prompt, SYSTEM_PROMPT)
        cases = parse_json(raw)
        if not isinstance(cases, list):
            cases = [cases]

        has_more = len(cases) > MAX_TEST_CASES
        cases = cases[:MAX_TEST_CASES]

        warning = None
        if has_more:
            warning = (
                f"Plus de {MAX_TEST_CASES} cas de test seraient nécessaires pour une couverture complète. "
                f"{MAX_TEST_CASES} cas ont été générés. Vous pouvez demander une génération complémentaire."
            )

        return {"test_cases": cases, "warning": warning, "has_more": has_more}
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="La réponse du modèle n'est pas du JSON valide. Réessayez.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/export")
async def export_test_cases(request: ExportRequest):
    fmt = request.format.lower()
    try:
        if fmt == "pdf":
            content = generate_pdf("test_cases", request.test_cases)
            return Response(content=content, media_type="application/pdf",
                            headers={"Content-Disposition": "attachment; filename=cas_de_test.pdf"})
        content, media_type, filename = format_testcases(request.test_cases, fmt)
        return Response(content=content.encode("utf-8"), media_type=media_type,
                        headers={"Content-Disposition": f"attachment; filename={filename}"})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
