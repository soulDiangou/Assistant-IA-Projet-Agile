import json
import csv
import io
from datetime import datetime


def _now():
    return datetime.now().strftime("%d/%m/%Y à %H:%M")


# ─── User Stories ────────────────────────────────────────────────────────────

def format_stories(stories: list, fmt: str) -> tuple:
    if fmt == "json":
        return json.dumps(stories, indent=2, ensure_ascii=False), "application/json", "user_stories.json"

    if fmt == "csv":
        out = io.StringIO()
        fields = ["id", "title", "as_a", "i_want", "so_that", "priority", "score", "story_points"]
        w = csv.DictWriter(out, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for s in stories:
            w.writerow({f: s.get(f, "") for f in fields})
        return out.getvalue(), "text/csv", "user_stories.csv"

    if fmt == "markdown":
        lines = [f"# User Stories\n\n*Généré le {_now()}*\n"]
        for s in stories:
            lines.append(f"## {s.get('id','')} — {s.get('title','')}\n")
            lines.append(f"**Priorité :** {s.get('priority','')} &nbsp;|&nbsp; **Score :** {s.get('score','')} &nbsp;|&nbsp; **Story Points :** {s.get('story_points','')}\n")
            lines.append(f"**En tant que** {s.get('as_a','')}, **je veux** {s.get('i_want','')}, **afin de** {s.get('so_that','')}.\n")
            if s.get("acceptance_criteria"):
                lines.append("**Critères d'acceptation :**")
                for ac in s["acceptance_criteria"]:
                    lines.append(f"- {ac}")
            lines.append("")
        return "\n".join(lines), "text/markdown", "user_stories.md"

    if fmt == "text":
        lines = ["USER STORIES", "=" * 60, f"Généré le {_now()}", ""]
        for s in stories:
            lines += [
                f"{s.get('id','')} — {s.get('title','')}",
                f"Priorité : {s.get('priority','')}  |  Score : {s.get('score','')}  |  Points : {s.get('story_points','')}",
                f"En tant que {s.get('as_a','')},",
                f"Je veux {s.get('i_want','')},",
                f"Afin de {s.get('so_that','')}.",
            ]
            if s.get("acceptance_criteria"):
                lines.append("Critères d'acceptation :")
                for ac in s["acceptance_criteria"]:
                    lines.append(f"  • {ac}")
            lines.append("-" * 40)
        return "\n".join(lines), "text/plain", "user_stories.txt"

    if fmt == "jira":
        pmap = {"Must Have": "High", "Should Have": "Medium", "Could Have": "Low", "Won't Have": "Lowest"}
        issues = []
        for s in stories:
            desc = (f"*En tant que* {s.get('as_a','')}\n"
                    f"*Je veux* {s.get('i_want','')}\n"
                    f"*Afin de* {s.get('so_that','')}\n\n"
                    f"*Critères d'acceptation :*\n")
            for ac in s.get("acceptance_criteria", []):
                desc += f"* {ac}\n"
            issues.append({
                "externalId": s.get("id", ""),
                "summary": s.get("title", ""),
                "issueType": "Story",
                "description": desc,
                "priority": {"name": pmap.get(s.get("priority", ""), "Medium")},
                "customFieldValues": [{"fieldName": "Story Points", "value": str(s.get("story_points", 1))}],
            })
        data = {"projects": [{"key": "PROJ", "issues": issues}]}
        return json.dumps(data, indent=2, ensure_ascii=False), "application/json", "user_stories_jira.json"

    if fmt == "xray":
        data = {"tests": [{"testKey": s.get("id",""), "summary": s.get("title",""),
                            "type": "Story",
                            "definition": f"En tant que {s.get('as_a','')}, je veux {s.get('i_want','')}, afin de {s.get('so_that','')}."}
                           for s in stories]}
        return json.dumps(data, indent=2, ensure_ascii=False), "application/json", "user_stories_xray.json"

    raise ValueError(f"Format non supporté : {fmt}")


# ─── Test Cases ───────────────────────────────────────────────────────────────

def format_testcases(cases: list, fmt: str) -> tuple:
    if fmt == "json":
        return json.dumps(cases, indent=2, ensure_ascii=False), "application/json", "cas_de_test.json"

    if fmt == "csv":
        out = io.StringIO()
        fields = ["id", "title", "type", "prerequisites", "expected_result", "priority"]
        w = csv.DictWriter(out, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for c in cases:
            row = {f: c.get(f, "") for f in fields}
            w.writerow(row)
        return out.getvalue(), "text/csv", "cas_de_test.csv"

    if fmt == "markdown":
        lines = [f"# Cas de test\n\n*Généré le {_now()}*\n"]
        for c in cases:
            lines.append(f"## {c.get('id','')} — {c.get('title','')}\n")
            lines.append(f"**Type :** {c.get('type','')} &nbsp;|&nbsp; **Priorité :** {c.get('priority','')}\n")
            if c.get("prerequisites"):
                lines.append(f"**Prérequis :** {c['prerequisites']}\n")
            if c.get("steps"):
                lines.append("**Étapes :**")
                for i, step in enumerate(c["steps"], 1):
                    lines.append(f"{i}. {step}")
            lines.append(f"\n**Résultat attendu :** {c.get('expected_result','')}\n")
            lines.append("")
        return "\n".join(lines), "text/markdown", "cas_de_test.md"

    if fmt == "text":
        lines = ["CAS DE TEST", "=" * 60, f"Généré le {_now()}", ""]
        for c in cases:
            lines += [
                f"{c.get('id','')} — {c.get('title','')}",
                f"Type : {c.get('type','')}  |  Priorité : {c.get('priority','')}",
                f"Prérequis : {c.get('prerequisites','')}",
                "Étapes :",
            ]
            for i, step in enumerate(c.get("steps", []), 1):
                lines.append(f"  {i}. {step}")
            lines.append(f"Résultat attendu : {c.get('expected_result','')}")
            lines.append("-" * 40)
        return "\n".join(lines), "text/plain", "cas_de_test.txt"

    if fmt == "jira":
        tests = []
        for c in cases:
            steps = [{"index": i+1, "step": s, "result": ""} for i, s in enumerate(c.get("steps", []))]
            steps[-1]["result"] = c.get("expected_result", "") if steps else ""
            tests.append({
                "testType": "Manual",
                "summary": f"{c.get('id','')} - {c.get('title','')}",
                "precondition": c.get("prerequisites", ""),
                "steps": steps,
            })
        data = {"tests": tests}
        return json.dumps(data, indent=2, ensure_ascii=False), "application/json", "cas_de_test_jira.json"

    if fmt == "xray":
        tests = []
        for c in cases:
            steps = [{"action": s, "data": "", "result": ""} for s in c.get("steps", [])]
            if steps:
                steps[-1]["result"] = c.get("expected_result", "")
            tests.append({
                "testKey": c.get("id", ""),
                "summary": c.get("title", ""),
                "type": "Manual",
                "steps": steps,
            })
        data = {"tests": tests}
        return json.dumps(data, indent=2, ensure_ascii=False), "application/json", "cas_de_test_xray.json"

    raise ValueError(f"Format non supporté : {fmt}")


# ─── Report ───────────────────────────────────────────────────────────────────

def format_report(report: dict, fmt: str) -> tuple:
    if fmt == "json":
        return json.dumps(report, indent=2, ensure_ascii=False), "application/json", "rapport_test.json"

    if fmt == "markdown":
        s = report.get("summary", {})
        lines = [
            f"# {report.get('title', 'Rapport de test')}\n",
            f"*Généré le {_now()}*\n",
            "## Contexte\n",
            report.get("context", ""),
            "\n## Synthèse\n",
            f"| Indicateur | Valeur |",
            f"|------------|--------|",
            f"| Total cas  | {s.get('total', 0)} |",
            f"| Passés     | {s.get('passed', 0)} |",
            f"| Échoués    | {s.get('failed', 0)} |",
            f"| Bloqués    | {s.get('blocked', 0)} |",
            f"| Non testés | {s.get('not_tested', 0)} |",
            f"| Taux de réussite | **{s.get('pass_rate', '0%')}** |",
            "\n## Détail par cas de test\n",
        ]
        for d in report.get("test_details", []):
            status_icon = {"PASS": "✅", "FAIL": "❌", "BLOCKED": "🚫", "NOT_TESTED": "⏭️"}.get(d.get("status",""), "❓")
            lines.append(f"- {status_icon} **{d.get('id','')}** — {d.get('title','')} : {d.get('comment','')}")
        lines += [
            "\n## Analyse\n",
            report.get("analysis", ""),
            "\n## Recommandations\n",
        ]
        for rec in report.get("recommendations", []):
            lines.append(f"- {rec}")
        return "\n".join(lines), "text/markdown", "rapport_test.md"

    if fmt == "text":
        s = report.get("summary", {})
        lines = [
            report.get("title", "RAPPORT DE TEST").upper(),
            "=" * 60,
            f"Généré le {_now()}",
            "",
            "CONTEXTE",
            "-" * 40,
            report.get("context", ""),
            "",
            "SYNTHÈSE",
            "-" * 40,
            f"Total        : {s.get('total', 0)}",
            f"Passés       : {s.get('passed', 0)}",
            f"Échoués      : {s.get('failed', 0)}",
            f"Bloqués      : {s.get('blocked', 0)}",
            f"Non testés   : {s.get('not_tested', 0)}",
            f"Taux réussite: {s.get('pass_rate', '0%')}",
            "",
            "DÉTAIL PAR CAS DE TEST",
            "-" * 40,
        ]
        for d in report.get("test_details", []):
            lines.append(f"[{d.get('status','')}] {d.get('id','')} — {d.get('title','')} : {d.get('comment','')}")
        lines += [
            "",
            "ANALYSE",
            "-" * 40,
            report.get("analysis", ""),
            "",
            "RECOMMANDATIONS",
            "-" * 40,
        ]
        for rec in report.get("recommendations", []):
            lines.append(f"  • {rec}")
        return "\n".join(lines), "text/plain", "rapport_test.txt"

    raise ValueError(f"Format non supporté : {fmt}")
