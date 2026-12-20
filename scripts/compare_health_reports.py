#!/usr/bin/env python3
"""Compare compatible repository-health reports and identify structured regressions."""
import argparse
import json
import sys
from pathlib import Path

SUPPORTED_SCHEMA = "1.0"


def _items(report, key):
    value = report.get(key, [])
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise ValueError(f"Campo {key!r} deve ser uma lista de strings.")
    return set(value)


def _validate_report(report, label):
    if not isinstance(report, dict):
        raise ValueError(f"{label}: relatório deve ser um objeto JSON.")
    schema = report.get("schema_version")
    if schema != SUPPORTED_SCHEMA:
        raise ValueError(f"{label}: schema_version incompatível ou ausente: {schema!r}.")
    state = report.get("repository_health")
    if state not in {"CLEAN", "REVIEW_REQUIRED", "BLOCKED"}:
        raise ValueError(f"{label}: repository_health inválido ou ausente.")
    evidence = report.get("ci_evidence", {})
    if not isinstance(evidence, dict):
        raise ValueError(f"{label}: ci_evidence deve ser um objeto.")
    for field in ("errors", "warnings", "unmapped_test_files",
                  "capabilities_without_behavioral_case_mapping"):
        _items(report, field)


def compare_reports(baseline, current):
    _validate_report(baseline, "baseline")
    _validate_report(current, "current")
    regressions, improvements = [], []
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

    old_state, new_state = baseline["repository_health"], current["repository_health"]
    rank = {"CLEAN": 0, "REVIEW_REQUIRED": 1, "BLOCKED": 2}
    if rank[new_state] > rank[old_state]:
        regressions.append({"type": "repository_health", "item": f"{old_state}->{new_state}",
                            "description": f"Estado global piorou de {old_state} para {new_state}."})
    if rank[new_state] < rank[old_state]:
        improvements.append({"type": "repository_health", "item": f"{old_state}->{new_state}",
                             "description": f"Estado global melhorou de {old_state} para {new_state}."})

    base_ci, current_ci = baseline.get("ci_evidence", {}), current.get("ci_evidence", {})
    base_sha, current_sha = base_ci.get("commit_sha"), current_ci.get("commit_sha")
    evidence_complete = all(isinstance(x, str) and x for x in (base_sha, current_sha))
    return {
        "schema_version": SUPPORTED_SCHEMA,
        "baseline_version": baseline.get("version"),
        "current_version": current.get("version"),
        "baseline_commit": base_sha,
        "current_commit": current_sha,
        "baseline_run_id": base_ci.get("run_id"),
        "current_run_id": current_ci.get("run_id"),
        "identity_confidence": "COMMIT_IDENTIFIED" if evidence_complete else "LOCAL_OR_INCOMPLETE",
        "regression_count": len(regressions),
        "improvement_count": len(improvements),
        "status": "REGRESSION_DETECTED" if regressions else "NO_NEW_REGRESSIONS_DETECTED",
        "regressions": regressions,
        "improvements": improvements,
        "limitations": [
            "A comparação só detecta diferenças nos campos estruturados listados; não avalia qualidade do código nem cobertura real.",
            "Schemas diferentes ou ausentes são rejeitados; migrações entre schemas exigem conversão explícita.",
            "Commit identificado não significa CI aprovada; run_id é metadado, não verificação de conclusão.",
            "Ausência de regressões detectadas não equivale a aprovação comportamental ou ausência de defeitos.",
            "O comparador não autentica os relatórios nem escolhe uma baseline aprovada."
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
