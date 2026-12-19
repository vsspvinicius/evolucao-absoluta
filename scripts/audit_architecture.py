#!/usr/bin/env python3
"""Audit the capability inventory, dependency graph and structural complexity."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ALLOWED_STATUS = {"specified", "analyzed", "implemented", "unit_tested", "behaviorally_validated", "monitored"}
STATUS_RANK = {name: index for index, name in enumerate(
    ("specified", "analyzed", "implemented", "unit_tested", "behaviorally_validated", "monitored")
)}
ALLOWED_CRITICALITY = {"critical", "high", "medium", "low"}
EXPECTED_CASES = {f"B{i:02d}" for i in range(1, 15)}


def audit(data, source_root=None):
    errors, warnings = [], []
    if not isinstance(data, dict) or data.get("schema_version") != "1.0" or not isinstance(data.get("capabilities"), list):
        return {"status": "BLOCKED", "errors": ["Formato/schema inválido."], "warnings": [], "summary": {}}
    items = data["capabilities"]
    by_id = {}
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            errors.append(f"Capacidade índice {index} não é objeto.")
            continue
        cid = item.get("id")
        if not isinstance(cid, str) or not cid.strip():
            errors.append(f"Capacidade índice {index} sem ID válido.")
            continue
        if cid in by_id:
            errors.append(f"ID duplicado: {cid}")
            continue
        by_id[cid] = item
        for field in ("name", "module", "responsibility"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                errors.append(f"{cid}: campo {field} ausente/inválido.")
        if item.get("status") not in ALLOWED_STATUS:
            errors.append(f"{cid}: status inválido.")
        if item.get("criticality") not in ALLOWED_CRITICALITY:
            errors.append(f"{cid}: criticidade inválida.")
        if not isinstance(item.get("requirements"), list) or not item["requirements"]:
            errors.append(f"{cid}: requirements deve ser lista não vazia.")
        if not isinstance(item.get("depends_on"), list):
            errors.append(f"{cid}: depends_on deve ser lista.")
        if not isinstance(item.get("test_cases"), list):
            errors.append(f"{cid}: test_cases deve ser lista.")
        else:
            unknown_cases = set(item["test_cases"]) - EXPECTED_CASES
            if unknown_cases:
                errors.append(f"{cid}: casos de teste desconhecidos: {sorted(unknown_cases)}.")
        if item.get("status") in {"unit_tested", "behaviorally_validated", "monitored"}:
            warnings.append(f"{cid}: status {item['status']} requer evidência externa rastreável; o inventário não comprova execução.")

    graph = {cid: [] for cid in by_id}
    for cid, item in by_id.items():
        for dep in item.get("depends_on", []) if isinstance(item.get("depends_on"), list) else []:
            if dep not in by_id:
                errors.append(f"{cid}: dependência inexistente {dep}.")
            else:
                graph[cid].append(dep)

    visiting, visited, topo, cycles = set(), set(), [], []
    def visit(node, stack):
        if node in visiting:
            cycles.append(stack[stack.index(node):] + [node])
            return
        if node in visited:
            return
        visiting.add(node)
        for dep in graph[node]:
            visit(dep, stack + [dep])
        visiting.remove(node)
        visited.add(node)
        topo.append(node)
    for node in graph:
        visit(node, [node])
    if cycles:
        errors.append("Ciclos de dependência: " + "; ".join(" -> ".join(cycle) for cycle in cycles))

    dependents = {cid: [] for cid in by_id}
    for cid, deps in graph.items():
        for dep in deps:
            dependents[dep].append(cid)
    referenced = {dep for deps in graph.values() for dep in deps}
    roots = sorted(cid for cid in by_id if not graph[cid])
    leaves = sorted(cid for cid in by_id if not dependents[cid])
    no_tests = sorted(cid for cid, item in by_id.items() if not item.get("test_cases"))
    if no_tests:
        warnings.append("Capacidades sem casos de teste associados: " + ", ".join(no_tests))
    names = [item.get("name", "").strip().casefold() for item in by_id.values()]
    duplicate_names = [name for name, count in Counter(names).items() if name and count > 1]
    if duplicate_names:
        warnings.append("Nomes de capacidade repetidos: " + ", ".join(duplicate_names))
    responsibilities = {}
    for cid, item in by_id.items():
        normalized = " ".join(item.get("responsibility", "").casefold().split())
        responsibilities.setdefault(normalized, []).append(cid)
    duplicate_responsibilities = [ids for ids in responsibilities.values() if len(ids) > 1]
    if duplicate_responsibilities:
        warnings.append("Responsabilidades textualmente idênticas: " + repr(duplicate_responsibilities))

    module_counts = Counter(item.get("module", "unknown") for item in by_id.values())
    dependency_count = sum(len(deps) for deps in graph.values())
    max_dependencies = max((len(deps) for deps in graph.values()), default=0)
    if max_dependencies > 5:
        warnings.append("Módulo com mais de cinco dependências diretas; revisar acoplamento.")
    if len(by_id) > 40:
        warnings.append("Inventário com mais de 40 capacidades; revisar granularidade e custo de manutenção.")

    impact = {}
    for cid in by_id:
        affected, frontier = set(), list(dependents[cid])
        while frontier:
            current = frontier.pop()
            if current not in affected:
                affected.add(current)
                frontier.extend(dependents[current])
        impact[cid] = sorted(affected)

    report = {
        "schema_version": "1.0",
        "architecture_version": data.get("architecture_version", "unknown"),
        "status": "BLOCKED" if errors else ("REVIEW_REQUIRED" if warnings else "CLEAN"),
        "summary": {
            "capabilities": len(by_id),
            "modules": len(module_counts),
            "dependency_edges": dependency_count,
            "root_capabilities": len(roots),
            "leaf_capabilities": len(leaves),
            "warnings": len(warnings),
            "errors": len(errors),
        },
        "roots": roots,
        "leaves": leaves,
        "topological_order": topo if not cycles else [],
        "module_counts": dict(sorted(module_counts.items())),
        "direct_dependents": {cid: sorted(values) for cid, values in dependents.items()},
        "downstream_impact": impact,
        "capabilities_without_test_mapping": no_tests,
        "warnings": warnings,
        "errors": errors,
        "limitations": [
            "Sobreposição semântica entre responsabilidades exige revisão humana; igualdade textual não detecta sinônimos.",
            "Mapeamento de casos indica intenção de cobertura, não evidência de teste aprovado.",
            "Contagem de módulos e dependências é indicador estrutural, não medida universal de complexidade.",
            "Status declarado não é promovido nem validado automaticamente."
        ]
    }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", nargs="?", default="architecture/capability_map.json")
    parser.add_argument("--output")
    args = parser.parse_args()
    try:
        data = json.loads(Path(args.inventory).read_text(encoding="utf-8"))
        report = audit(data)
        rendered = json.dumps(report, ensure_ascii=False, indent=2)
        print(rendered)
        if args.output:
            target = Path(args.output)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("x", encoding="utf-8") as stream:
                stream.write(rendered + "\n")
        return 1 if report["status"] == "BLOCKED" else 0
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
