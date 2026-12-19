#!/usr/bin/env python3
"""Rank improvement proposals and select a dependency-safe portfolio."""
import argparse
import itertools
import json
import sys
from pathlib import Path

SCHEMA_VERSION = "1.0"
DIMENSIONS = {
    "impact": 0.30,
    "urgency": 0.20,
    "confidence": 0.15,
    "leverage": 0.15,
    "strategic_fit": 0.20,
}
FIELDS = set(DIMENSIONS) | {"effort", "risk"}
MAX_PROPOSALS = 20


def _valid_score(value):
    return isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= 5


def evaluate(data):
    errors, warnings = [], []
    if not isinstance(data, dict) or data.get("schema_version") != SCHEMA_VERSION:
        return {"status": "BLOCKED", "errors": ["Schema inválido; esperado 1.0."], "warnings": []}
    budget = data.get("budget")
    proposals = data.get("proposals")
    if not isinstance(budget, int) or isinstance(budget, bool) or budget < 0:
        errors.append("budget deve ser inteiro não negativo.")
    if not isinstance(proposals, list) or not proposals:
        errors.append("proposals deve ser uma lista não vazia.")
    elif len(proposals) > MAX_PROPOSALS:
        errors.append(f"Máximo de {MAX_PROPOSALS} propostas para busca exata de portfólio.")
    if errors:
        return {"status": "BLOCKED", "errors": errors, "warnings": warnings}

    by_id = {}
    for index, item in enumerate(proposals):
        if not isinstance(item, dict):
            errors.append(f"Proposta índice {index} não é objeto.")
            continue
        pid = item.get("id")
        if not isinstance(pid, str) or not pid.strip():
            errors.append(f"Proposta índice {index} sem ID válido.")
            continue
        if pid in by_id:
            errors.append(f"ID duplicado: {pid}")
            continue
        by_id[pid] = item
        if not isinstance(item.get("title"), str) or not item["title"].strip():
            errors.append(f"{pid}: title ausente.")
        for field in FIELDS:
            if not _valid_score(item.get(field)):
                errors.append(f"{pid}: {field} deve ser inteiro entre 1 e 5.")
        deps = item.get("depends_on", [])
        if not isinstance(deps, list) or any(not isinstance(dep, str) for dep in deps):
            errors.append(f"{pid}: depends_on deve ser lista de IDs.")
        if item.get("status", "ready") not in {"ready", "blocked", "authorization_required"}:
            errors.append(f"{pid}: status inválido.")
        if item.get("status", "ready") != "ready":
            warnings.append(f"{pid}: não elegível ({item.get('status')}).")
        if item.get("evidence_note") is None:
            warnings.append(f"{pid}: ausência de observação de evidência; confiança deve refletir a incerteza.")
    if errors:
        return {"status": "BLOCKED", "errors": errors, "warnings": warnings}

    for pid, item in by_id.items():
        for dep in item.get("depends_on", []):
            if dep not in by_id:
                errors.append(f"{pid}: dependência de proposta inexistente {dep}.")
            elif dep == pid:
                errors.append(f"{pid}: proposta não pode depender de si mesma.")
    if errors:
        return {"status": "BLOCKED", "errors": errors, "warnings": warnings}

    cycle_paths = []
    def visit(node, active, done):
        if node in active:
            cycle_paths.append(active[active.index(node):] + [node])
            return
        if node in done:
            return
        active.append(node)
        for dep in by_id[node].get("depends_on", []):
            visit(dep, active, done)
        active.pop()
        done.add(node)
    done = set()
    for pid in by_id:
        visit(pid, [], done)
    if cycle_paths:
        return {"status": "BLOCKED", "errors": ["Ciclo de dependências: " + " -> ".join(c) for c in cycle_paths], "warnings": warnings}

    ranked = {}
    for pid, item in by_id.items():
        weighted = sum(item[field] * weight for field, weight in DIMENSIONS.items())
        effort_multiplier = 0.5 + item["effort"] / 5
        risk_multiplier = 1 - (item["risk"] - 1) * 0.10
        score = round(weighted / effort_multiplier * risk_multiplier, 3)
        ranked[pid] = {
            "id": pid, "title": item["title"], "score": score,
            "weighted_value": round(weighted, 3),
            "effort": item["effort"], "risk": item["risk"],
            "status": item.get("status", "ready"),
            "depends_on": item.get("depends_on", []),
            "eligible": item.get("status", "ready") == "ready",
            "explanation": "Pontuação orientativa: valor ponderado ajustado por esforço e risco; não é previsão de retorno."
        }

    eligible_ids = [pid for pid, item in ranked.items() if item["eligible"]]
    best = {"score": 0.0, "effort": 0, "ids": []}
    for size in range(len(eligible_ids) + 1):
        for subset_tuple in itertools.combinations(eligible_ids, size):
            subset = set(subset_tuple)
            if any(not set(by_id[pid].get("depends_on", [])).issubset(subset) for pid in subset):
                continue
            effort = sum(by_id[pid]["effort"] for pid in subset)
            if effort > budget:
                continue
            value = sum(ranked[pid]["score"] for pid in subset)
            if value > best["score"] or (value == best["score"] and effort < best["effort"]):
                best = {"score": round(value, 3), "effort": effort, "ids": sorted(subset)}
    selected = [ranked[pid] for pid in best["ids"]]
    excluded = []
    for pid in sorted(by_id):
        if pid in best["ids"]:
            continue
        item = ranked[pid]
        reasons = []
        if not item["eligible"]:
            reasons.append("status não permite seleção")
        missing = sorted(set(item["depends_on"]) - set(best["ids"]))
        if missing:
            reasons.append("dependências não selecionadas: " + ", ".join(missing))
        if item["effort"] > budget:
            reasons.append("esforço individual excede orçamento")
        if not reasons:
            reasons.append("não integra o melhor portfólio dentro do orçamento")
        excluded.append({"id": pid, "reasons": reasons})

    ordered = sorted(ranked.values(), key=lambda x: (-x["score"], x["effort"], x["id"]))
    return {
        "schema_version": SCHEMA_VERSION,
        "status": "REVIEW_REQUIRED" if warnings else "READY_FOR_HUMAN_DECISION",
        "budget": budget,
        "weights": DIMENSIONS,
        "ranking": ordered,
        "portfolio": {
            "selected": selected,
            "total_effort": best["effort"],
            "budget_remaining": budget - best["effort"],
            "combined_score": best["score"],
            "excluded": excluded
        },
        "warnings": warnings,
        "errors": [],
        "limitations": [
            "As notas de 1 a 5 são julgamentos fornecidos pelo operador, não fatos descobertos automaticamente.",
            "Pontuação não representa retorno financeiro, probabilidade de sucesso ou causalidade.",
            "Dependências modelam pré-requisitos entre propostas, não todas as dependências arquiteturais do catálogo.",
            "A seleção é uma recomendação; execução, compromisso e autorização permanecem separados.",
            "A busca exata é limitada a 20 propostas para manter custo computacional previsível."
        ]
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", default="architecture/improvement_proposals.example.json")
    parser.add_argument("--output")
    args = parser.parse_args()
    try:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        report = evaluate(data)
        rendered = json.dumps(report, ensure_ascii=False, indent=2)
        print(rendered)
        if args.output:
            with Path(args.output).open("x", encoding="utf-8") as stream:
                stream.write(rendered + "\\n")
        return 1 if report["status"] == "BLOCKED" else 0
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
