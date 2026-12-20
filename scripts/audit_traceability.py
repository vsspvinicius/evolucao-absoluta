#!/usr/bin/env python3
"""Cross-audit historical capability traceability against repository artifacts."""
from pathlib import Path
import argparse
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
VALID_STATES = {"specified", "implemented", "unit_tested", "behavior_pending", "partially_traced"}
VALID_CONFIDENCE = {"low", "medium", "high"}


def safe_file(root, rel):
    """Return a repository-contained file path; reject traversal and symlink escapes."""
    if not isinstance(rel, str) or not rel or "\\\\" in rel:
        return None
    candidate = Path(rel)
    if candidate.is_absolute() or ".." in candidate.parts:
        return None
    base = root.resolve()
    resolved = (base / candidate).resolve()
    try:
        resolved.relative_to(base)
    except ValueError:
        return None
    return resolved if resolved.is_file() else None

def audit(root=ROOT):
    errors, warnings = [], []
    def load(rel):
        try:
            return json.loads((root / rel).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{rel}: não foi possível ler JSON: {exc}")
            return {}
    trace = load("architecture/capability_traceability.json")
    capmap = load("architecture/capability_map.json")
    catalog = load("tests/BEHAVIORAL_TEST_CASES.json")
    capabilities = capmap.get("capabilities", [])
    entries = trace.get("capabilities", [])
    cases = catalog.get("cases", [])
    if not isinstance(capabilities, list) or not isinstance(entries, list) or not isinstance(cases, list):
        return {"ok": False, "capabilities": 0, "errors": ["Estrutura de capabilities/cases deve ser lista."], "warnings": []}
    if any(not isinstance(x, dict) for x in capabilities + entries + cases):
        return {"ok": False, "capabilities": len(entries), "errors": ["Cada capacidade/caso deve ser objeto."], "warnings": []}
    mapped = {x.get("id") for x in capabilities}
    ids = [x.get("capability_id") for x in entries]
    if len(ids) != len(set(ids)):
        errors.append("IDs de capacidade duplicados na matriz.")
    if set(ids) != mapped:
        errors.append(f"IDs da matriz divergem do mapa: ausentes={sorted(mapped-set(ids))}; extras={sorted(set(ids)-mapped)}")
    behavioral_ids = {x.get("id") for x in cases}
    if len(behavioral_ids) != len(cases):
        errors.append("IDs duplicados no catálogo comportamental.")
    for item in entries:
        cid = item.get("capability_id", "<sem-id>")
        state = item.get("evidence_state")
        if state not in VALID_STATES:
            errors.append(f"{cid}: evidence_state inválido: {state!r}")
        confidence = item.get("mapping_confidence")
        if confidence not in VALID_CONFIDENCE:
            errors.append(f"{cid}: mapping_confidence inválida: {confidence!r}")
        artifacts = item.get("artifacts", [])
        tests = item.get("tests", [])
        if not isinstance(artifacts, list) or not isinstance(tests, list):
            errors.append(f"{cid}: artifacts e tests devem ser listas.")
            continue
        for rel in artifacts:
            if safe_file(root, rel) is None:
                errors.append(f"{cid}: artefato ausente ou caminho fora do repositório: {rel!r}")
        unit_files = []
        for ref in tests:
            if not isinstance(ref, str):
                errors.append(f"{cid}: referência de teste não textual: {ref!r}")
            elif re.fullmatch(r"B\d{2}", ref):
                if ref not in behavioral_ids:
                    errors.append(f"{cid}: cenário comportamental inexistente: {ref}")
            elif ref.startswith("tests/"):
                if not ref.endswith(".py") or not Path(ref).name.startswith("test_"):
                    errors.append(f"{cid}: referência deve apontar para arquivo tests/test_*.py: {ref}")
                elif safe_file(root, ref) is None:
                    errors.append(f"{cid}: arquivo de teste ausente ou fora do repositório: {ref}")
                else:
                    unit_files.append(ref)
            else:
                errors.append(f"{cid}: referência de teste em formato desconhecido: {ref}")
        if state == "unit_tested" and not unit_files:
            errors.append(f"{cid}: estado unit_tested sem arquivo de teste unitário referenciado.")
        if state == "implemented" and not artifacts:
            errors.append(f"{cid}: estado implemented sem artefato.")
        if state == "behavior_pending" and not item.get("gaps"):
            warnings.append(f"{cid}: behavior_pending sem lacuna explicativa.")
        if state == "partially_traced" and item.get("mapping_confidence") == "high":
            errors.append(f"{cid}: parcialmente rastreada não pode declarar confiança alta.")
        if state == "validated":
            errors.append(f"{cid}: validated não é permitido sem protocolo/evidência comportamental.")
    if trace.get("global_validation_state") != "behavioral-agent-validation-pending":
        errors.append("Estado global deve permanecer behavioral-agent-validation-pending.")
    return {"ok": not errors, "capabilities": len(entries), "errors": errors, "warnings": warnings}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    result = audit(args.root.resolve())
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1

if __name__ == "__main__":
    sys.exit(main())
