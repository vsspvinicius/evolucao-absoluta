#!/usr/bin/env python3
"""Aggregate repository health signals without overstating validation."""
import argparse
import importlib.util
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Não foi possível carregar {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _read_json(path, errors):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        errors.append(f"{path}: {exc}")
        return {}


def build_report(root=ROOT, ci_env=None):
    root = Path(root).resolve()
    ci_env = dict(os.environ if ci_env is None else ci_env)
    errors, warnings, facts = [], [], []
    manifest = _read_json(root / "manifest.json", errors)
    trace = _read_json(root / "architecture/capability_traceability.json", errors)
    capmap = _read_json(root / "architecture/capability_map.json", errors)

    for rel, module_name, function_name, args in (
        ("scripts/audit_traceability.py", "ea_traceability_audit", "audit", (root,)),
        ("scripts/audit_architecture.py", "ea_architecture_audit", "audit", (capmap,)),
    ):
        try:
            module = _load_module(root / rel, module_name)
            result = getattr(module, function_name)(*args)
            ok = result.get("ok", result.get("status") != "BLOCKED")
            facts.append({"audit": module_name, "ok": ok,
                          "status": result.get("status", "OK" if ok else "BLOCKED"),
                          "errors": result.get("errors", []), "warnings": result.get("warnings", [])})
            if not ok:
                errors.append(f"{module_name}: auditor encontrou bloqueios.")
            warnings.extend(f"{module_name}: {item}" for item in result.get("warnings", []))
        except (OSError, RuntimeError, ValueError, TypeError) as exc:
            errors.append(f"{module_name}: falha ao executar auditor: {exc}")

    version = manifest.get("version")
    default_prompt = manifest.get("default_prompt")
    try:
        readme = (root / "README.md").read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        readme = ""
        errors.append(f"README.md: {exc}")
    if not version:
        errors.append("manifest.json: versão ausente.")
    elif f"**{version}**" not in readme:
        warnings.append("README.md não declara explicitamente a versão do manifesto.")
    if not default_prompt or not (root / str(default_prompt)).is_file():
        errors.append("manifest.json: prompt padrão ausente ou inexistente.")
    elif str(default_prompt) not in readme:
        warnings.append("README.md e manifest.json podem divergir sobre o prompt padrão.")

    raw_capabilities = capmap.get("capabilities", []) if isinstance(capmap, dict) else []
    raw_trace_entries = trace.get("capabilities", []) if isinstance(trace, dict) else []
    capabilities = raw_capabilities if isinstance(raw_capabilities, list) else []
    trace_entries = raw_trace_entries if isinstance(raw_trace_entries, list) else []
    if not isinstance(raw_capabilities, list):
        errors.append("architecture/capability_map.json: capabilities deve ser uma lista.")
    if not isinstance(raw_trace_entries, list):
        errors.append("architecture/capability_traceability.json: capabilities deve ser uma lista.")
    test_refs = set()
    for item in trace_entries:
        if not isinstance(item, dict):
            continue
        refs = item.get("tests", [])
        if isinstance(refs, list):
            test_refs.update(
                ref for ref in refs
                if isinstance(ref, str) and ref.startswith("tests/") and ref.endswith(".py")
            )
    tests_dir = root / "tests"
    test_files = sorted(str(path.relative_to(root)).replace("\\", "/")
                        for path in tests_dir.glob("test_*.py")) if tests_dir.is_dir() else []
    unmapped_tests = sorted(set(test_files) - test_refs)
    if unmapped_tests:
        warnings.append(f"{len(unmapped_tests)} arquivos de teste não estão associados à matriz de rastreabilidade.")
    capabilities_without_tests = sorted(
        item.get("id", "<sem-id>") for item in capabilities
        if isinstance(item, dict) and not item.get("test_cases")
    )
    if capabilities_without_tests:
        warnings.append("Capacidades sem mapeamento de casos comportamentais: " + ", ".join(capabilities_without_tests))

    ci = {
        "run_id": ci_env.get("GITHUB_RUN_ID"),
        "run_attempt": ci_env.get("GITHUB_RUN_ATTEMPT"),
        "commit_sha": ci_env.get("GITHUB_SHA"),
        "workflow": ci_env.get("GITHUB_WORKFLOW"),
        "capture_point": "after_unit_test_step_in_validate_workflow" if ci_env.get("GITHUB_RUN_ID") else None,
        "interpretation": (
            "O passo de auditoria foi alcançado após o passo de testes no workflow; isso não substitui resultados individuais dos jobs nem valida comportamento do agente."
            if ci_env.get("GITHUB_RUN_ID") else
            "Nenhuma evidência de execução CI foi fornecida neste ambiente."
        )
    }
    if not ci["run_id"]:
        warnings.append("Sem metadados de CI; execução dos testes não pode ser inferida por este relatório.")

    return {
        "schema_version": "1.0",
        "repository_health": "BLOCKED" if errors else ("REVIEW_REQUIRED" if warnings else "CLEAN"),
        "version": version,
        "default_prompt": default_prompt,
        "summary": {
            "capabilities_in_inventory": len(capabilities),
            "capabilities_in_traceability": len(trace_entries),
            "python_test_files": len(test_files),
            "unmapped_test_files": len(unmapped_tests),
            "capabilities_without_behavioral_case_mapping": len(capabilities_without_tests),
            "errors": len(errors),
            "warnings": len(warnings)
        },
        "component_audits": facts,
        "unmapped_test_files": unmapped_tests,
        "capabilities_without_behavioral_case_mapping": capabilities_without_tests,
        "ci_evidence": ci,
        "errors": errors,
        "warnings": warnings,
        "limitations": [
            "Este relatório agrega verificações existentes; não substitui testes unitários, integração ou avaliação comportamental.",
            "Mapeamento de teste indica associação declarada, não cobertura efetiva nem aprovação.",
            "Arquivos de teste sem referência na matriz podem ser legítimos; a lista é um alerta de rastreabilidade.",
            "O registro CI é capturado após o passo de testes por ordem do workflow, mas não contém resultados detalhados de cada matriz.",
            "Nenhuma pontuação global é calculada: sem critério empírico, uma nota de saúde seria enganosa."
        ]
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = build_report(args.root)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    print(rendered, end="")
    if args.output:
        try:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(rendered)
        except OSError as exc:
            print(f"ERRO ao gravar relatório: {exc}", file=sys.stderr)
            return 2
    return 1 if report["repository_health"] == "BLOCKED" else 0


if __name__ == "__main__":
    sys.exit(main())
