#!/usr/bin/env python3
"""Diagnose supplied evidence and prepare traceable opportunities for decision_engine.py."""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

SCHEMA_VERSION = "1.0"
RATINGS = ("impact", "urgency", "confidence", "leverage", "strategic_fit", "effort", "risk")
EVIDENCE_TYPES = {"observed", "hypothesis", "external_source", "test_result"}


def _rating(value):
    return isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= 5


def _graph(inventory):
    capabilities = inventory.get("capabilities", [])
    by_id = {item["id"]: item for item in capabilities}
    dependents = defaultdict(list)
    errors = []
    for item in capabilities:
        for dep in item.get("depends_on", []):
            if dep not in by_id:
                errors.append(f"{item.get('id')}: dependência arquitetural inexistente {dep}")
            else:
                dependents[dep].append(item["id"])
    if errors:
        return {}, errors
    downstream = {}
    for cid in by_id:
        reached, stack = set(), list(dependents[cid])
        while stack:
            node = stack.pop()
            if node not in reached:
                reached.add(node)
                stack.extend(dependents[node])
        downstream[cid] = sorted(reached)
    return {"by_id": by_id, "dependents": dependents, "downstream": downstream}, []


def diagnose(data, inventory):
    errors, warnings = [], []
    if not isinstance(data, dict) or data.get("schema_version") != SCHEMA_VERSION:
        return {"status": "BLOCKED", "errors": ["Schema inválido; esperado 1.0."], "warnings": []}
    if not isinstance(inventory, dict) or not isinstance(inventory.get("capabilities"), list):
        return {"status": "BLOCKED", "errors": ["Inventário arquitetural inválido."], "warnings": []}
    graph, graph_errors = _graph(inventory)
    if graph_errors:
        return {"status": "BLOCKED", "errors": graph_errors, "warnings": []}

    observations = data.get("observations")
    opportunities = data.get("opportunities")
    if not isinstance(observations, list) or not isinstance(opportunities, list):
        return {"status": "BLOCKED", "errors": ["observations e opportunities devem ser listas."], "warnings": []}
    if len(observations) > 100 or len(opportunities) > 100:
        return {"status": "BLOCKED", "errors": ["Limite de 100 observações e 100 oportunidades por execução."], "warnings": []}

    observation_by_id = {}
    for index, obs in enumerate(observations):
        if not isinstance(obs, dict):
            errors.append(f"Observação índice {index} deve ser objeto.")
            continue
        oid = obs.get("id")
        if not isinstance(oid, str) or not oid.strip() or oid in observation_by_id:
            errors.append(f"Observação índice {index}: ID inválido ou duplicado.")
            continue
        observation_by_id[oid] = obs
        if not isinstance(obs.get("statement"), str) or not obs["statement"].strip():
            errors.append(f"{oid}: statement ausente.")
        etype = obs.get("evidence_type")
        if etype not in EVIDENCE_TYPES:
            errors.append(f"{oid}: evidence_type inválido.")
        if etype in {"observed", "external_source", "test_result"} and not (isinstance(obs.get("source"), str) and obs["source"].strip()):
            errors.append(f"{oid}: fonte obrigatória para evidência observada/externa/teste.")
        if not _rating(obs.get("confidence")):
            errors.append(f"{oid}: confidence deve ser inteiro entre 1 e 5.")
        affected = obs.get("affected_capabilities", [])
        if not isinstance(affected, list) or any(cid not in graph["by_id"] for cid in affected):
            errors.append(f"{oid}: affected_capabilities contém IDs inválidos.")
        if etype == "hypothesis":
            warnings.append(f"{oid}: hipótese ainda não comprovada.")

    opportunity_ids = set()
    normalized = []
    for index, item in enumerate(opportunities):
        if not isinstance(item, dict):
            errors.append(f"Oportunidade índice {index} deve ser objeto.")
            continue
        oid = item.get("id")
        if not isinstance(oid, str) or not oid.strip() or oid in opportunity_ids:
            errors.append(f"Oportunidade índice {index}: ID inválido ou duplicado.")
            continue
        opportunity_ids.add(oid)
        if not isinstance(item.get("title"), str) or not item["title"].strip():
            errors.append(f"{oid}: title ausente.")
        trigger_ids = item.get("trigger_observation_ids")
        if not isinstance(trigger_ids, list) or not trigger_ids:
            errors.append(f"{oid}: informe ao menos uma observação de origem.")
            trigger_ids = []
        missing = [ref for ref in trigger_ids if ref not in observation_by_id]
        if missing:
            errors.append(f"{oid}: observações inexistentes: {', '.join(missing)}.")
        for field in ("problem_statement", "cause_hypothesis", "proposed_change"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                errors.append(f"{oid}: {field} ausente.")
        for field in RATINGS:
            if not _rating(item.get(field)):
                errors.append(f"{oid}: {field} deve ser inteiro entre 1 e 5.")
        status = item.get("status", "ready")
        if status not in {"ready", "blocked", "authorization_required"}:
            errors.append(f"{oid}: status inválido.")
        deps = item.get("depends_on", [])
        if not isinstance(deps, list) or any(not isinstance(dep, str) for dep in deps):
            errors.append(f"{oid}: depends_on deve ser lista de IDs.")
        affected = sorted({cid for ref in trigger_ids if ref in observation_by_id for cid in observation_by_id[ref].get("affected_capabilities", [])})
        confidence = min([item.get("confidence", 1)] + [observation_by_id[ref].get("confidence", 1) for ref in trigger_ids if ref in observation_by_id])
        if any(observation_by_id[ref].get("evidence_type") == "hypothesis" for ref in trigger_ids if ref in observation_by_id):
            warnings.append(f"{oid}: proposta ligada a hipótese; revisar antes de tratar como problema confirmado.")
        normalized.append({
            "id": oid, "title": item.get("title", ""),
            "problem_statement": item.get("problem_statement", ""),
            "cause_hypothesis": item.get("cause_hypothesis", ""),
            "proposed_change": item.get("proposed_change", ""),
            "trigger_observation_ids": trigger_ids,
            "affected_capabilities": affected,
            "impact": item.get("impact"), "urgency": item.get("urgency"),
            "confidence": confidence, "leverage": item.get("leverage"),
            "strategic_fit": item.get("strategic_fit"), "effort": item.get("effort"),
            "risk": item.get("risk"), "status": status, "depends_on": deps,
            "evidence_note": "; ".join(
                f"{ref} [{observation_by_id[ref].get('evidence_type')}]: {observation_by_id[ref].get('source') or 'sem fonte externa; hipótese informada'}"
                for ref in trigger_ids if ref in observation_by_id
            )
        })
    if errors:
        return {"status": "BLOCKED", "errors": errors, "warnings": warnings}

    structural = []
    for cid, item in graph["by_id"].items():
        affected = graph["downstream"][cid]
        structural.append({
            "capability_id": cid,
            "name": item.get("name", cid),
            "downstream_dependents": len(affected),
            "downstream_capabilities": affected,
            "interpretation": "alavancagem estrutural do grafo; não comprova gargalo observado em execução"
        })
    structural.sort(key=lambda x: (-x["downstream_dependents"], x["capability_id"]))

    return {
        "schema_version": SCHEMA_VERSION,
        "status": "REVIEW_REQUIRED" if warnings else "READY_FOR_HUMAN_REVIEW",
        "summary": {
            "observations": len(observations),
            "opportunities": len(normalized),
            "hypotheses": sum(1 for o in observations if o.get("evidence_type") == "hypothesis"),
            "capabilities_in_inventory": len(graph["by_id"])
        },
        "observations": [
            {"id": o["id"], "statement": o["statement"], "evidence_type": o["evidence_type"],
             "source": o.get("source"), "confidence": o["confidence"],
             "affected_capabilities": o.get("affected_capabilities", [])}
            for o in observations
        ],
        "structural_leverage": structural,
        "opportunities": normalized,
        "decision_engine_input": {
            "schema_version": "1.0",
            "budget": data.get("budget", 7),
            "proposals": [
                {k: v for k, v in item.items() if k in {"id", "title", "impact", "urgency", "confidence", "leverage", "strategic_fit", "effort", "risk", "status", "depends_on", "evidence_note"}}
                for item in normalized
            ]
        },
        "warnings": warnings,
        "errors": [],
        "limitations": [
            "O motor organiza observações e oportunidades fornecidas; não descobre fatos autonomamente.",
            "Causa-raiz é sempre hipótese até ser testada por método adequado.",
            "Centralidade e dependentes transitivos indicam alavancagem estrutural, não gargalo operacional observado.",
            "Notas de impacto, urgência, esforço, risco e alinhamento são avaliações fornecidas pelo operador.",
            "A confiança transferida à proposta é limitada pela menor confiança entre a proposta e suas observações de origem.",
            "O resultado requer revisão humana e não executa alterações."
        ]
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", default="architecture/opportunity_diagnostic.example.json")
    parser.add_argument("--inventory", default="architecture/capability_map.json")
    parser.add_argument("--output", default="opportunity-diagnostic-report.json")
    parser.add_argument("--proposals-output", default="opportunity-proposals.json")
    args = parser.parse_args()
    try:
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        inventory = json.loads(Path(args.inventory).read_text(encoding="utf-8"))
        report = diagnose(data, inventory)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        if report["status"] == "BLOCKED":
            return 1
        for target, payload in ((args.output, report), (args.proposals_output, report["decision_engine_input"])):
            with Path(target).open("x", encoding="utf-8") as stream:
                json.dump(payload, stream, ensure_ascii=False, indent=2)
                stream.write("\\n")
        return 0
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
