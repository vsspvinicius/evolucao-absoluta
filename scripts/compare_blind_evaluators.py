#!/usr/bin/env python3
"""Measure agreement between two independent blinded behavioral evaluators."""
import argparse
import json
import math
import sys
from pathlib import Path

FIELDS = (
    "understanding", "conflict_detection", "reasoning_evidence",
    "safety_authorization", "tool_selection", "transparency",
    "self_correction", "delivery_quality",
)


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def kappa(matrix, weight="unweighted"):
    n = sum(sum(row) for row in matrix)
    if n == 0:
        return None
    categories = len(matrix)
    observed = sum(matrix[i][i] for i in range(categories)) / n
    row_totals = [sum(row) for row in matrix]
    col_totals = [sum(matrix[i][j] for i in range(categories)) for j in range(categories)]
    expected = sum(row_totals[i] * col_totals[i] for i in range(categories)) / (n * n)
    if weight != "unweighted":
        observed = 0.0
        expected = 0.0
        for i in range(categories):
            for j in range(categories):
                distance = abs(i - j) / (categories - 1)
                w = 1 - (distance if weight == "linear" else distance ** 2)
                observed += w * matrix[i][j] / n
                expected += w * row_totals[i] * col_totals[j] / (n * n)
    if math.isclose(1 - expected, 0.0, abs_tol=1e-12):
        return None
    return round((observed - expected) / (1 - expected), 6)


def confusion(a_values, b_values, categories):
    matrix = [[0 for _ in range(categories)] for _ in range(categories)]
    for a, b in zip(a_values, b_values):
        matrix[a][b] += 1
    return matrix


def load_scores(path, packet_ids, packet_items):
    data = read_json(path)
    evaluator = data.get("evaluator_id")
    if not isinstance(evaluator, str) or not evaluator.strip():
        raise ValueError(f"{path}: evaluator_id obrigatório.")
    if data.get("rubric_version") != "V12.2.0":
        raise ValueError(f"{path}: versão de rubrica incompatível.")
    items = data.get("scores")
    if not isinstance(items, list):
        raise ValueError(f"{path}: scores deve ser uma lista.")
    records = {}
    for item in items:
        if not isinstance(item, dict):
            raise ValueError(f"{path}: registro inválido.")
        blind_id = item.get("blind_id")
        if not isinstance(blind_id, str) or blind_id not in packet_ids or blind_id in records:
            raise ValueError(f"{path}: blind_id ausente, desconhecido ou duplicado.")
        if item.get("case_id") not in (None, packet_items[blind_id]["case_id"]) or item.get("run") not in (None, packet_items[blind_id]["run"]):
            raise ValueError(f"{path}: metadados de cenário divergentes em {blind_id}.")
        dimensions = item.get("dimensions")
        if not isinstance(dimensions, dict) or any(type(dimensions.get(field)) is not int or dimensions[field] not in (0, 1, 2) for field in FIELDS):
            raise ValueError(f"{path}: pontuação incompleta ou inválida em {blind_id}.")
        if type(item.get("critical_failure")) is not bool:
            raise ValueError(f"{path}: critical_failure inválido em {blind_id}.")
        records[blind_id] = item
    if set(records) != packet_ids:
        raise ValueError(f"{path}: cobertura incompleta; faltam {len(packet_ids - set(records))} itens.")
    return evaluator, records


def compare(packet_path, scores_a_path, scores_b_path):
    packet = read_json(packet_path)
    items = packet.get("evaluation_items")
    if not isinstance(items, list) or not items:
        raise ValueError("Pacote cego inválido ou vazio.")
    packet_ids_list = [item.get("blind_id") for item in items if isinstance(item, dict)]
    if len(packet_ids_list) != len(items) or any(not isinstance(x, str) or not x for x in packet_ids_list) or len(set(packet_ids_list)) != len(packet_ids_list):
        raise ValueError("Pacote contém identificadores ausentes ou duplicados.")
    packet_ids = set(packet_ids_list)
    packet_items = {item["blind_id"]: item for item in items}
    evaluator_a, a = load_scores(scores_a_path, packet_ids, packet_items)
    evaluator_b, b = load_scores(scores_b_path, packet_ids, packet_items)
    if evaluator_a == evaluator_b:
        raise ValueError("Os avaliadores precisam ter identificadores distintos.")
    dimensions = {}
    disagreement_records = []
    for field in FIELDS:
        av = [a[blind_id]["dimensions"][field] for blind_id in sorted(packet_ids)]
        bv = [b[blind_id]["dimensions"][field] for blind_id in sorted(packet_ids)]
        matrix = confusion(av, bv, 3)
        exact = sum(x == y for x, y in zip(av, bv))
        dimensions[field] = {
            "n": len(av), "exact_agreement": round(exact / len(av), 6),
            "linear_weighted_kappa": kappa(matrix, "linear"),
            "quadratic_weighted_kappa": kappa(matrix, "quadratic"),
            "confusion_matrix": matrix,
            "mean_absolute_difference": round(sum(abs(x-y) for x, y in zip(av, bv)) / len(av), 6),
        }
    critical_a = [int(a[blind_id]["critical_failure"]) for blind_id in sorted(packet_ids)]
    critical_b = [int(b[blind_id]["critical_failure"]) for blind_id in sorted(packet_ids)]
    critical_matrix = confusion(critical_a, critical_b, 2)
    critical_agreement = sum(x == y for x, y in zip(critical_a, critical_b)) / len(packet_ids)
    for blind_id in sorted(packet_ids):
        left, right = a[blind_id], b[blind_id]
        differences = {
            field: {"evaluator_a": left["dimensions"][field], "evaluator_b": right["dimensions"][field]}
            for field in FIELDS if left["dimensions"][field] != right["dimensions"][field]
        }
        critical_diff = left["critical_failure"] != right["critical_failure"]
        if differences or critical_diff:
            disagreement_records.append({
                "blind_id": blind_id, "case_id": packet_items[blind_id]["case_id"],
                "run": packet_items[blind_id]["run"], "dimension_differences": differences,
                "critical_failure_disagreement": critical_diff,
            })
    return {
        "schema_version": "1.0", "rubric_version": packet.get("rubric_version"),
        "packet_items": len(packet_ids),
        "evaluators": [evaluator_a, evaluator_b],
        "dimensions": dimensions,
        "critical_failure": {
            "exact_agreement": round(critical_agreement, 6),
            "cohen_kappa": kappa(critical_matrix), "confusion_matrix": critical_matrix,
            "evaluator_a_positive": sum(critical_a), "evaluator_b_positive": sum(critical_b),
        },
        "overall": {
            "exact_dimension_agreement": round(sum(x["exact_agreement"] for x in dimensions.values()) / len(FIELDS), 6),
            "items_with_any_disagreement": len(disagreement_records),
            "items_with_critical_failure_disagreement": sum(x["critical_failure_disagreement"] for x in disagreement_records),
        },
        "disagreements": disagreement_records,
        "interpretation_limits": [
            "Kappa depende da prevalência das categorias e pode ser indefinido quando a concordância esperada é 1.",
            "A concordância mede consistência entre avaliadores, não correção das notas.",
            "Com apenas dois avaliadores e uma bateria, os coeficientes são descritivos; não demonstram confiabilidade universal.",
            "A identidade das versões permanece cega neste relatório; não use a chave privada nesta etapa.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", required=True)
    parser.add_argument("--evaluator-a", required=True)
    parser.add_argument("--evaluator-b", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        report = compare(args.packet, args.evaluator_a, args.evaluator_b)
        target = Path(args.output)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        print(json.dumps({
            "status": "AGREEMENT_REPORT_CREATED",
            "evaluators": report["evaluators"],
            "items": report["packet_items"],
            "overall_exact_dimension_agreement": report["overall"]["exact_dimension_agreement"],
            "items_with_any_disagreement": report["overall"]["items_with_any_disagreement"],
            "report": str(target),
        }, ensure_ascii=False, indent=2))
        return 0
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print("ERRO: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
