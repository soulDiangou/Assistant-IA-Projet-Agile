import json
import re
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from backend.llm.factory import get_provider
from backend.exporters.formatters import format_report
from backend.exporters.pdf_exporter import generate_pdf

router = APIRouter()

SYSTEM_PROMPT = (
    "Tu es un expert QA et responsable qualité. "
    "Tu génères des rapports de test professionnels, structurés et précis. "
    "Tu réponds toujours avec du JSON valide uniquement, sans texte avant ou après, sans markdown."
)


def parse_json(text: str):
    text = re.sub(r"```json\s*", "", text)
    text = re.sub(r"```\s*", "", text)
    text = text.strip()
    match = re.search(r"(\{.*\})", text, re.DOTALL)
    if match:
        text = match.group(1)
    return json.loads(text)


class ReportRequest(BaseModel):
    results: str


class ExportRequest(BaseModel):
    report: dict
    format: str


@router.post("/generate")
async def generate_report(request: ReportRequest):
    try:
        provider = get_provider()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    prompt = f"""Génère un rapport de test professionnel en JSON pour les résultats suivants :

{request.results}

Réponds avec un objet JSON structuré :
{{
  "title": "Rapport de test - [contexte]",
  "context": "Description du contexte et du périmètre de test",
  "summary": {{
    "total": 0,
    "passed": 0,
    "failed": 0,
    "blocked": 0,
    "not_tested": 0,
    "pass_rate": "0%"
  }},
  "test_details": [
    {{
      "id": "TC-001",
      "title": "Titre du cas de test",
      "status": "PASS" | "FAIL" | "BLOCKED" | "NOT_TESTED",
      "comment": "Observations ou détails"
    }}
  ],
  "analysis": "Analyse détaillée des résultats et des tendances observées",
  "recommendations": ["Recommandation 1", "Recommandation 2"]
}}

Réponds UNIQUEMENT avec le JSON."""

    try:
        raw = provider.generate(prompt, SYSTEM_PROMPT)
        report = parse_json(raw)
        return {"report": report}
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="La réponse du modèle n'est pas du JSON valide. Réessayez.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/export")
async def export_report(request: ExportRequest):
    fmt = request.format.lower()
    try:
        if fmt == "pdf":
            content = generate_pdf("report", request.report)
            return Response(content=content, media_type="application/pdf",
                            headers={"Content-Disposition": "attachment; filename=rapport_test.pdf"})
        content, media_type, filename = format_report(request.report, fmt)
        return Response(content=content.encode("utf-8"), media_type=media_type,
                        headers={"Content-Disposition": f"attachment; filename={filename}"})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
