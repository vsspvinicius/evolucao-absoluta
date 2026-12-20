#!/usr/bin/env python3
"""Compare two repository-health reports and identify evidence-backed regressions."""
import argparse
import json
import sys
from pathlib import Path


def _items(report, key):
    value = report.get(key, [])
    if not isinstance(value, list):
        raise ValueError(f"Campo {key!r} deve ser uma lista.")
    return {str(item) for item in value}


def compare_reports(baseline, current):
    if not isinstance(baseline, dict) or not isinstance(current, dict):
        raise ValueError("Os relatórios devem ser objetos JSON.")
    regressions = []
    improvements = []
    for key, label in (
        ("errors", "erro"),
        ("warnings", "aviso"),
        ("unmapped_test_files", "arquivo de teste sem rastreabilidade"),
        ("capabilities_without_behavioral_case_mapping", "capacidade sem cenário comportamental mapeado"),
    ):
        before, after = _items(baseline, key), _items(current, key)
        regressions.extend({"type": key, "item": item, "description": f"Novo {label}: {item}"}
                           for item in sorted(after - before))
        improvements.extend({"type": key, "item": item, "description": f"Resolvido {label}: {item}"}
                            for item in sorted(before - after))

    old_state = baseline.get("repository_health", "UNKNOWN")
    new_state = current.get("repository_health", "UNKNOWN")
    rank = {"CLEAN": 0, "REVIEW_REQUIRED": 1, "BLOCKED": 2}
    if old_state in rank and new_state in rank and rank[new_state] > rank[old_state]:
        regressions.append({
            "type": "repository_health",
            "item": f"{old_state}->{new_state}",
            "description": f"Estado global piorou de {old_state} para {new_state}."
        })
    if old_state in rank and new_state in rank and rank[new_state] < rank[old_state]:
        improvements.append({
            "type": "repository_health",
            "item": f"{old_state}->{new_state}",
            "description": f"Estado global melhorou de {old_state} para {new_state}."
        })

    old_version = baseline.get("version")
    new_version = current.get("version")
    return {
        "schema_version": "1.0",
        "baseline_version": old_version,
        "current_version": new_version,
        "baseline_commit": baseline.get("ci_evidence", {}).get("commit_sha"),
        "current_commit": current.get("ci_evidence", {}).get("commit_sha"),
        "regression_count": len(regressions),
        "improvement_count": len(improvements),
        "status": "REGRESSION_DETECTED" if regressions else "NO_NEW_REGRESSIONS_DETECTED",
        "regressions": regressions,
        "improvements": improvements,
        "limitations": [
            "A comparação só detecta diferenças nos campos estruturados listados; não avalia qualidade do código nem cobertura real.",
            "Relatórios devem ser produzidos pelo mesmo schema e critérios para comparação válida.",
            "Ausência de regressões detectadas não equivale a aprovação comportamental ou ausência de defeitos.",
            "O relatório atual não é autenticado; use artefatos CI confiáveis e attestations para estabelecer proveniência."
        ]
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("current", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--fail-on-regression", action="store_true")
    args = parser.parse_args()
    try:
        baseline = json.loads(args.baseline.read_text(encoding="utf-8"))
        current = json.loads(args.current.read_text(encoding="utf-8"))
        result = compare_reports(baseline, current)
        rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        print(rendered, end="")
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(rendered)
        return 1 if args.fail_on_regression and result["regression_count"] else 0
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
