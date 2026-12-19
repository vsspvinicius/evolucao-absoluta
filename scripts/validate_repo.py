#!/usr/bin/env python3
"""Static repository checks for EVOLUÇÃO ABSOLUTA."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
errors = []
required = [
    "README.md", "CHANGELOG.md",
    "prompts/EVOLUCAO_ABSOLUTA_V10.md", "prompts/EVOLUCAO_ABSOLUTA_V11.md",
    "docs/ARCHITECTURE.md", "docs/GOVERNANCE.md", "docs/INSTALLATION.md",
    "docs/VERSION_HISTORY.md", "tests/TEST_PLAN.md", "tests/ACCEPTANCE_CRITERIA.md",
    "tests/BEHAVIORAL_TEST_CASES.json", "tests/BEHAVIORAL_RESULTS_TEMPLATE.json",
    "scripts/evaluate_behavioral_results.py", "tests/test_evaluate_behavioral_results.py",
    "scripts/run_behavioral_tests.py", "tests/test_run_behavioral_tests.py",
    "docs/BEHAVIORAL_RUNNER.md", "docs/INCREMENTAL_BEHAVIORAL_EXECUTION.md",
    "docs/RESOURCE_AWARE_VALIDATION.md", "docs/EVIDENCE_AUDIT.md",
    "scripts/audit_behavioral_evidence.py", "tests/test_audit_behavioral_evidence.py",
    "scripts/evidence_ledger.py", "tests/test_evidence_ledger.py", "docs/EVIDENCE_LEDGER.md",
    "scripts/anchor_evidence_ledger.py", "tests/test_anchor_evidence_ledger.py",
    "docs/EVIDENCE_ANCHORS.md",
    "scripts/audit_run_provenance.py", "tests/test_audit_run_provenance.py",
    "docs/RUN_PROVENANCE_AUDIT.md",
    "scripts/compare_behavioral_versions.py", "tests/test_compare_behavioral_versions.py",
    "docs/VERSION_REGRESSION_AUDIT.md",
    "architecture/capability_map.json", "scripts/audit_architecture.py",
    "tests/test_audit_architecture.py", "docs/ARCHITECTURE_CAPABILITY_AUDIT.md",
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
    if manifest.get("version") != "11.2.0":
        errors.append("manifest.json: versão não corresponde à V11.2.0")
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
    expected_runs = {(case_id, run) for case_id in ids for run in ({1, 2} if case_id in {"B01", "B02", "B06", "B07", "B08", "B12", "B13", "B14"} else {1})}
    actual_runs = [(item.get("case_id"), item.get("run")) for item in template.get("results", [])]
    if len(actual_runs) != len(expected_runs) or set(actual_runs) != expected_runs:
        errors.append("Template de resultados deve conter exatamente as 22 execuções previstas, sem duplicatas")
except (OSError, json.JSONDecodeError, AttributeError) as exc:
    errors.append(f"Artefatos comportamentais inválidos: {exc}")

readme = ROOT / "README.md"
if readme.exists():
    content = readme.read_text(encoding="utf-8")
    for target in ("docs/INSTALLATION.md", "docs/GOVERNANCE.md", "CHANGELOG.md", "docs/EVIDENCE_ANCHORS.md", "docs/RUN_PROVENANCE_AUDIT.md", "docs/VERSION_REGRESSION_AUDIT.md", "docs/ARCHITECTURE_CAPABILITY_AUDIT.md"):
        if target not in content:
            errors.append(f"README: referência documental ausente: {target}")

if errors:
    print("FALHA — verificações estáticas:")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)

print(f"OK — {len(required)} arquivos obrigatórios, manifesto, seções V11, catálogo comportamental e referências.")
print("Observação: estas verificações não validam comportamento do agente nem execução em plataformas externas.")
