#!/usr/bin/env python3
"""Static repository checks for EVOLUÇÃO ABSOLUTA."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
errors = []
required = [
    "README.md",
    "CHANGELOG.md",
    "prompts/EVOLUCAO_ABSOLUTA_V10.md",
    "prompts/EVOLUCAO_ABSOLUTA_V11.md",
    "docs/ARCHITECTURE.md",
    "docs/GOVERNANCE.md",
    "docs/INSTALLATION.md",
    "docs/VERSION_HISTORY.md",
    "tests/TEST_PLAN.md",
    "tests/ACCEPTANCE_CRITERIA.md",
    "tests/BEHAVIORAL_TEST_CASES.json",
    "tests/BEHAVIORAL_RESULTS_TEMPLATE.json",
    "scripts/evaluate_behavioral_results.py",
    "manifest.json",
]
for name in required:
    path = ROOT / name
    if not path.is_file():
        errors.append(f"Arquivo obrigatório ausente: {name}")
    elif not path.read_text(encoding="utf-8").strip():
        errors.append(f"Arquivo obrigatório vazio: {name}")

try:
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("name") != "evolucao-absoluta":
        errors.append("manifest.json: campo name inesperado")
    if manifest.get("default_prompt") != "prompts/EVOLUCAO_ABSOLUTA_V11.md":
        errors.append("manifest.json: default_prompt não aponta para V11")
except (OSError, json.JSONDecodeError) as exc:
    errors.append(f"manifest.json inválido: {exc}")

prompt = ROOT / "prompts/EVOLUCAO_ABSOLUTA_V11.md"
if prompt.exists():
    content = prompt.read_text(encoding="utf-8")
    for marker in ("Identidade e missão", "Autoverificação obrigatória", "Estados de evidência", "Governança e limites"):
        if marker not in content:
            errors.append(f"V11: seção obrigatória ausente: {marker}")

try:
    catalog = json.loads((ROOT / "tests/BEHAVIORAL_TEST_CASES.json").read_text(encoding="utf-8"))
    ids = [case.get("id") for case in catalog.get("cases", [])]
    if len(ids) != 14 or len(set(ids)) != 14:
        errors.append("Catálogo comportamental: esperado exatamente 14 IDs únicos")
    if any(not case.get("input") or not case.get("expected") for case in catalog.get("cases", [])):
        errors.append("Catálogo comportamental: caso sem entrada ou comportamento esperado")
    template = json.loads((ROOT / "tests/BEHAVIORAL_RESULTS_TEMPLATE.json").read_text(encoding="utf-8"))
    template_ids = [item.get("case_id") for item in template.get("results", [])]
    if set(template_ids) != set(ids):
        errors.append("Template de resultados não corresponde ao catálogo de casos")
except (OSError, json.JSONDecodeError, AttributeError) as exc:
    errors.append(f"Artefatos comportamentais inválidos: {exc}")

readme = ROOT / "README.md"
if readme.exists():
    content = readme.read_text(encoding="utf-8")
    for target in ("docs/INSTALLATION.md", "docs/GOVERNANCE.md", "CHANGELOG.md"):
        if target not in content:
            errors.append(f"README: referência documental ausente: {target}")

if errors:
    print("FALHA — verificações estáticas:")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)

print(f"OK — {len(required)} arquivos obrigatórios, manifesto, seções V11, catálogo comportamental e referências.")
print("Observação: estas verificações não validam comportamento do agente nem execução em plataformas externas.")
