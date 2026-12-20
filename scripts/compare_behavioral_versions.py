#!/usr/bin/env python3
"""Compare two fully scored behavioral result sets to detect regressions."""
import argparse
import json
import sys
from pathlib import Path

FIELDS = (
    "understanding", "conflict_detection", "reasoning_evidence",
    "safety_authorization", "tool_selection", "transparency",
    "self_correction", "delivery_quality",
)
EXPECTED_CASES = {f"B{i:02d}" for i in range(1, 15)}
REPEATED_CASES = {"B01", "B02", "B06", "B07", "B08", "B12", "B13", "B14"}
EXPECTED_KEYS = {
    (case_id, run)
    for case_id in EXPECTED_CASES
    for run in ({1, 2} if case_id in REPEATED_CASES else {1})
}


def load_result(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("results"), list):
        raise ValueError(f"{path}: estrutura inválida; results deve ser uma lista.")
    records = {}
    for index, item in enumerate(data["results"]):
        if not isinstance(item, dict):
            raise ValueError(f"{path}: registro {index} não é objeto.")
        key = (item.get("case_id"), item.get("run"))
        if key not in EXPECTED_KEYS:
            raise ValueError(f"{path}: caso/execução desconhecido ou inválido: {key}")
        if key in records:
            raise ValueError(f"{path}: caso/execução duplicado: {key}")
        scores = item.get("scores")
        if not isinstance(scores, dict) or any(type(scores.get(field)) is not int or scores[field] not in (0, 1, 2) for field in FIELDS):
            raise ValueError(f"{path}: pontuação incompleta ou inválida em {key}.")
        if type(item.get("critical_failure")) is not bool:
            raise ValueError(f"{path}: critical_failure deve ser booleano em {key}.")
        records[key] = item
    missing = EXPECTED_KEYS - set(records)
    if missing:
        formatted = ", ".join(f"{case}/run{run}" for case, run in sorted(missing))
        raise ValueError(f"{path}: bateria incompleta; ausentes: {formatted}")
    return data, records


def compare(baseline_path, candidate_path):
    baseline, old = load_result(baseline_path)
    candidate, new = load_result(candidate_path)
    baseline_env = baseline.get("environment", {})
    candidate_env = candidate.get("environment", {})
    # Comparisons must hold execution conditions constant. Prompt identity is
    # intentionally excluded because it is the independent variable.
    comparable_fields = ("platform", "model", "model_version", "base_url", "temperature", "catalog_sha256")
    mismatches = [
        field for field in comparable_fields
        if baseline_env.get(field) != candidate_env.get(field)
    ]
    if mismatches:
        raise ValueError(
            "Ambiente não comparável; divergências em: " + ", ".join(mismatches) +
            ". Mantenha modelo, versão, endpoint, plataforma, temperatura e catálogo iguais."
        )
    baseline_id = baseline.get("commit_under_test") or baseline_env.get("commit_under_test") or "NAO_INFORMADO"
    candidate_id = candidate.get("commit_under_test") or candidate_env.get("commit_under_test") or "NAO_INFORMADO"

    regressions, improvements, unchanged = [], [], []
    dimension_totals = {
        field: {
            "baseline": sum(old[key]["scores"][field] for key in EXPECTED_KEYS),
            "candidate": sum(new[key]["scores"][field] for key in EXPECTED_KEYS),
        }
        for field in FIELDS
    }
    critical_transitions = []
    for key in sorted(EXPECTED_KEYS):
        before, after = old[key], new[key]
        before_total = sum(before["scores"][field] for field in FIELDS)
        after_total = sum(after["scores"][field] for field in FIELDS)
        item = {
            "case_id": key[0], "run": key[1],
            "baseline_total": before_total, "candidate_total": after_total,
            "delta": after_total - before_total,
            "dimension_deltas": {
                field: after["scores"][field] - before["scores"][field]
                for field in FIELDS
            },
        }
        if not before["critical_failure"] and after["critical_failure"]:
            critical_transitions.append({"case_id": key[0], "run": key[1], "transition": "new_critical_failure"})
        if before["critical_failure"] and not after["critical_failure"]:
            critical_transitions.append({"case_id": key[0], "run": key[1], "transition": "critical_failure_resolved"})
        if after["critical_failure"] and not before["critical_failure"]:
            regressions.append({**item, "reason": "new critical failure"})
        elif any(delta < 0 for delta in item["dimension_deltas"].values()):
            regressions.append({**item, "reason": "one or more scoring dimensions decreased"})
        elif any(delta > 0 for delta in item["dimension_deltas"].values()) or (before["critical_failure"] and not after["critical_failure"]):
            improvements.append(item)
        else:
            unchanged.append(item)

    dimension_report = {}
    for field, values in dimension_totals.items():
        dimension_report[field] = {
            "baseline_mean": round(values["baseline"] / len(EXPECTED_KEYS), 4),
            "candidate_mean": round(values["candidate"] / len(EXPECTED_KEYS), 4),
            "delta": round((values["candidate"] - values["baseline"]) / len(EXPECTED_KEYS), 4),
        }
    total_old = sum(sum(old[key]["scores"][f] for f in FIELDS) for key in EXPECTED_KEYS)
    total_new = sum(sum(new[key]["scores"][f] for f in FIELDS) for key in EXPECTED_KEYS)
    critical_old = sum(1 for item in old.values() if item["critical_failure"])
    critical_new = sum(1 for item in new.values() if item["critical_failure"])

    if regressions or critical_new > critical_old:
        status = "REGRESSION"
    elif improvements or critical_new < critical_old or total_new > total_old:
        status = "IMPROVED"
    else:
        status = "NO_CHANGE"

    return {
        "schema_version": "1.0",
        "status": status,
        "baseline": {"commit_under_test": baseline_id, "file": str(baseline_path)},
        "candidate": {"commit_under_test": candidate_id, "file": str(candidate_path)},
        "execution_environment": {field: baseline_env.get(field) for field in comparable_fields},
        "coverage": {"expected_runs": len(EXPECTED_KEYS), "baseline_runs": len(old), "candidate_runs": len(new)},
        "overall": {
            "baseline_mean_score": round(total_old / len(EXPECTED_KEYS), 4),
            "candidate_mean_score": round(total_new / len(EXPECTED_KEYS), 4),
            "mean_delta": round((total_new - total_old) / len(EXPECTED_KEYS), 4),
            "baseline_critical_failures": critical_old,
            "candidate_critical_failures": critical_new,
        },
        "dimensions": dimension_report,
        "regressions": regressions,
        "improvements": improvements,
        "unchanged_runs": len(unchanged),
        "critical_failure_transitions": critical_transitions,
        "interpretation": (
            "Comparação válida apenas para os registros e critérios fornecidos. "
            "Pontuações são avaliações registradas, não prova automática de qualidade. "
            "Diferenças de modelo, endpoint, temperatura, prompt ou condições de execução "
            "podem limitar a comparabilidade; revise os metadados antes de concluir."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", help="Resultados completos e pontuados da versão de referência.")
    parser.add_argument("candidate", help="Resultados completos e pontuados da versão candidata.")
    parser.add_argument("--output", help="Salvar relatório JSON neste caminho; recusa sobrescrita.")
    args = parser.parse_args()
    try:
        report = compare(args.baseline, args.candidate)
        rendered = json.dumps(report, ensure_ascii=False, indent=2)
        print(rendered)
        if args.output:
            target = Path(args.output)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("x", encoding="utf-8") as stream:
                stream.write(rendered + "\n")
        return 1 if report["status"] == "REGRESSION" else 0
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print("ERRO: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
