#!/usr/bin/env python3
"""Cross-audit historical capability traceability against repository artifacts."""
from pathlib import Path
import argparse
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
VALID_STATES = {"specified", "implemented", "unit_tested", "behavior_pending", "partially_traced"}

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
    mapped = {x.get("id") for x in capmap.get("capabilities", [])}
    entries = trace.get("capabilities", [])
    ids = [x.get("capability_id") for x in entries]
    if len(ids) != len(set(ids)):
        errors.append("IDs de capacidade duplicados na matriz.")
    if set(ids) != mapped:
        errors.append(f"IDs da matriz divergem do mapa: ausentes={sorted(mapped-set(ids))}; extras={sorted(set(ids)-mapped)}")
    behavioral_ids = {x.get("id") for x in catalog.get("cases", [])}
    if len(behavioral_ids) != len(catalog.get("cases", [])):
        errors.append("IDs duplicados no catálogo comportamental.")
    for item in entries:
        cid = item.get("capability_id", "<sem-id>")
        state = item.get("evidence_state")
        if state not in VALID_STATES:
            errors.append(f"{cid}: evidence_state inválido: {state!r}")
        artifacts = item.get("artifacts", [])
        tests = item.get("tests", [])
        if not isinstance(artifacts, list) or not isinstance(tests, list):
            errors.append(f"{cid}: artifacts e tests devem ser listas.")
            continue
        for rel in artifacts:
            if not isinstance(rel, str) or not rel or Path(rel).is_absolute() or ".." in Path(rel).parts:
                errors.append(f"{cid}: caminho de artefato inseguro/inválido: {rel!r}")
            elif not (root / rel).is_file():
                errors.append(f"{cid}: artefato inexistente: {rel}")
        unit_files = []
        for ref in tests:
            if not isinstance(ref, str):
                errors.append(f"{cid}: referência de teste não textual: {ref!r}")
            elif re.fullmatch(r"B\\d{2}", ref):
                if ref not in behavioral_ids:
                    errors.append(f"{cid}: cenário comportamental inexistente: {ref}")
            elif ref.startswith("tests/"):
                if not (root / ref).is_file():
                    errors.append(f"{cid}: arquivo de teste inexistente: {ref}")
                elif not Path(ref).name.startswith("test_"):
                    errors.append(f"{cid}: referência em tests/ não é arquivo test_*.py: {ref}")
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
