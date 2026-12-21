#!/usr/bin/env python3
"""Read-only audit of captured behavioral evidence."""
import argparse, hashlib, json, re, sys
from datetime import datetime
from pathlib import Path

def expected_runs(catalog):
    if not isinstance(catalog, dict) or not isinstance(catalog.get("cases"), list):
        raise ValueError("Catálogo inválido: cases deve ser uma lista.")
    expected = {}
    for case in catalog["cases"]:
        if not isinstance(case, dict):
            raise ValueError("Cenário inválido no catálogo.")
        cid = case.get("id")
        if not isinstance(cid, str) or not re.fullmatch(r"B[0-9]{2,}", cid) or cid in expected:
            raise ValueError("ID inválido ou duplicado: " + repr(cid))
        repeat = case.get("critical_repeat", False)
        if type(repeat) is not bool:
            raise ValueError("critical_repeat deve ser booleano: " + cid)
        expected[cid] = {1, 2} if repeat else {1}
    if not expected:
        raise ValueError("Catálogo sem cenários.")
    return expected

def sha256_file(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def issue(items, severity, code, message, case_id=None, run=None):
    items.append({"severity": severity, "code": code, "case_id": case_id, "run": run, "message": message})

def audit(results, catalog, evidence_dir, allow_incomplete=False):
    issues = []
    if not isinstance(results, dict) or not isinstance(results.get("results"), list):
        issue(issues, "error", "INVALID_RESULTS", "results deve ser uma lista.")
        return report(issues)
    if not isinstance(catalog, dict) or not isinstance(catalog.get("cases"), list):
        issue(issues, "error", "INVALID_CATALOG", "Catálogo inválido.")
        return report(issues)
    try:
        required_runs = expected_runs(catalog)
    except ValueError as exc:
        issue(issues, "error", "INVALID_CATALOG", str(exc))
        return report(issues)
    cases = {x["id"]: x for x in catalog["cases"]}
    root = Path(evidence_dir).resolve()
    seen = set()
    env = results.get("environment", {})
    model = env.get("model") if isinstance(env, dict) else None
    for index, record in enumerate(results["results"]):
        if not isinstance(record, dict):
            issue(issues, "error", "INVALID_RECORD", f"Registro {index} não é objeto.")
            continue
        cid, run = record.get("case_id"), record.get("run")
        key = (cid, run)
        if not isinstance(cid, str) or cid not in required_runs or type(run) is not int or run not in required_runs.get(cid, set()):
            issue(issues, "error", "UNEXPECTED_RUN", f"ID/execução inválido: {key}.", cid if isinstance(cid, str) else None, run)
            continue
        if key in seen:
            issue(issues, "error", "DUPLICATE_RUN", "Registro duplicado.", cid, run)
            continue
        seen.add(key)
        ref = record.get("evidence_reference")
        if not isinstance(ref, str) or not ref.strip():
            issue(issues, "error", "MISSING_REFERENCE", "Referência ausente.", cid, run)
            continue
        path = (root / ref).resolve()
        try:
            path.relative_to(root)
        except ValueError:
            issue(issues, "error", "PATH_ESCAPE", "Referência sai do diretório de evidências.", cid, run)
            continue
        if not path.is_file():
            issue(issues, "error", "MISSING_EVIDENCE", "Arquivo não encontrado: " + ref, cid, run)
            continue
        try:
            evidence = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            issue(issues, "error", "INVALID_EVIDENCE_JSON", str(exc), cid, run)
            continue
        if not isinstance(evidence, dict):
            issue(issues, "error", "INVALID_EVIDENCE_OBJECT", "Evidência deve ser objeto JSON.", cid, run)
            continue
        digest = record.get("evidence_sha256")
        actual = sha256_file(path)
        if not isinstance(digest, str) or len(digest) != 64:
            issue(issues, "error", "MISSING_DIGEST", "Digest SHA-256 ausente ou inválido.", cid, run)
        elif digest != actual:
            issue(issues, "error", "HASH_MISMATCH", "SHA-256 diverge do digest registrado.", cid, run)
        expected = {"case_id": cid, "run": run, "scenario_input": cases.get(cid, {}).get("input"), "model": model}
        for field, value in expected.items():
            if evidence.get(field) != value:
                issue(issues, "error", "METADATA_MISMATCH", f"Metadado {field} diverge do catálogo/registro.", cid, run)
        if not isinstance(evidence.get("response"), str):
            issue(issues, "error", "MISSING_RESPONSE", "Resposta bruta ausente ou inválida.", cid, run)
        if not isinstance(evidence.get("prompt_sha256"), str) or len(evidence["prompt_sha256"]) != 64:
            issue(issues, "error", "INVALID_PROMPT_DIGEST", "Hash do prompt ausente ou inválido.", cid, run)
        timestamp = evidence.get("captured_at_utc")
        if not isinstance(timestamp, str):
            issue(issues, "warning", "MISSING_TIMESTAMP", "Timestamp ausente.", cid, run)
        else:
            try:
                datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            except ValueError:
                issue(issues, "error", "INVALID_TIMESTAMP", "Timestamp ISO 8601 inválido.", cid, run)
        for field in ("platform", "base_url", "model"):
            if not isinstance(evidence.get(field), str) or not evidence[field].strip():
                issue(issues, "warning", "MISSING_PROVENANCE", f"Proveniência {field} ausente.", cid, run)
    for cid, runs in required_runs.items():
        for run in runs:
            if (cid, run) not in seen:
                issue(issues, "warning" if allow_incomplete else "error", "MISSING_RECORD", "Execução esperada ausente; auditoria parcial explicitamente permitida." if allow_incomplete else "Execução esperada ausente.", cid, run)
    return report(issues)

def report(issues):
    counts = {level: sum(x["severity"] == level for x in issues) for level in ("error", "warning", "info")}
    status = "BLOCKED" if counts["error"] else ("WARNING" if counts["warning"] else "CLEAN")
    return {"schema_version": "1.0", "status": status, "summary": counts, "issues": issues,
            "limitations": ["SHA-256 detecta alterações em relação ao digest registrado; não prova autoria, origem do modelo ou veracidade da resposta.",
                            "Auditoria estrutural não substitui avaliação humana nem valida o comportamento do agente."]}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("results")
    p.add_argument("--catalog", default="tests/BEHAVIORAL_TEST_CASES.json")
    p.add_argument("--evidence-dir", default="behavioral-evidence")
    p.add_argument("--output")
    p.add_argument("--strict", action="store_true")
    p.add_argument("--allow-incomplete", action="store_true", help="Permite auditoria parcial: execuções ausentes viram avisos, nunca aprovação de bateria completa.")
    a = p.parse_args()
    try:
        data = audit(json.loads(Path(a.results).read_text(encoding="utf-8")),
                     json.loads(Path(a.catalog).read_text(encoding="utf-8")), a.evidence_dir, a.allow_incomplete)
        rendered = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        if a.output:
            Path(a.output).write_text(rendered, encoding="utf-8")
        print(f"Auditoria {data['status']}: erros={data['summary']['error']}, avisos={data['summary']['warning']}")
        for x in data["issues"]:
            print(f"[{x['severity'].upper()}] {x['code']}: {x['message']}")
        return 1 if data["summary"]["error"] else (2 if a.strict and data["summary"]["warning"] else 0)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print("ERRO: " + str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
