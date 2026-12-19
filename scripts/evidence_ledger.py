#!/usr/bin/env python3
"""Create and verify a hash-chained evidence ledger (tamper-evident, not signed)."""
import argparse, hashlib, json, sys
from pathlib import Path

GENESIS = "0" * 64

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")

def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()

def file_hash(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def build_ledger(results, evidence_dir):
    if not isinstance(results, dict) or not isinstance(results.get("results"), list):
        raise ValueError("Arquivo de resultados inválido.")
    root = Path(evidence_dir).resolve()
    records = sorted(results["results"], key=lambda x: (x["case_id"], x["run"]))
    events, previous = [], GENESIS
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("Registro inválido.")
        ref = record.get("evidence_reference")
        if not isinstance(ref, str) or not ref:
            raise ValueError("Referência de evidência ausente.")
        path = (root / ref).resolve()
        try:
            path.relative_to(root)
        except ValueError:
            raise ValueError("Referência fora do diretório autorizado: " + ref)
        if not path.is_file():
            raise ValueError("Evidência não encontrada: " + str(path))
        current = file_hash(path)
        if record.get("evidence_sha256") != current:
            raise ValueError("Digest não corresponde à evidência: " + ref)
        payload = {
            "case_id": record.get("case_id"), "run": record.get("run"),
            "evidence_reference": ref, "evidence_sha256": current,
            "model": results.get("environment", {}).get("model"),
            "prompt_sha256": results.get("environment", {}).get("prompt_sha256"),
            "catalog_sha256": results.get("environment", {}).get("catalog_sha256"),
            "commit_under_test": results.get("commit_under_test"),
        }
        event = {"sequence": len(events) + 1, "previous_hash": previous, "payload": payload}
        event["event_hash"] = digest(event)
        previous = event["event_hash"]
        events.append(event)
    return {"schema_version": "1.0", "algorithm": "SHA-256", "genesis": GENESIS,
            "event_count": len(events), "head_hash": previous, "events": events,
            "limitations": ["A cadeia detecta alterações internas quando comparada a uma âncora confiável.",
                            "Sem assinatura ou publicação externa do head_hash, um agente que reescreva todo o ledger pode recalcular a cadeia."]}

def verify_ledger(ledger, results, evidence_dir):
    issues = []
    if not isinstance(ledger, dict) or not isinstance(ledger.get("events"), list):
        return {"status": "BLOCKED", "issues": ["Ledger inválido."]}
    events = ledger["events"]
    previous = GENESIS
    if ledger.get("genesis") != GENESIS:
        issues.append("Genesis inesperado.")
    if ledger.get("event_count") != len(events):
        issues.append("Contagem de eventos divergente.")
    root = Path(evidence_dir).resolve()
    expected_records = sorted(results.get("results", []), key=lambda x: (x.get("case_id", ""), x.get("run", 0)))
    if len(expected_records) != len(events):
        issues.append("Quantidade de eventos não corresponde aos registros.")
    for index, event in enumerate(events):
        if not isinstance(event, dict):
            issues.append(f"Evento {index+1} inválido.")
            continue
        if event.get("sequence") != index + 1 or event.get("previous_hash") != previous:
            issues.append(f"Quebra de sequência/cadeia no evento {index+1}.")
        supplied_hash = event.get("event_hash")
        unsigned = {k: v for k, v in event.items() if k != "event_hash"}
        actual_hash = digest(unsigned)
        if supplied_hash != actual_hash:
            issues.append(f"Hash do evento {index+1} divergente.")
        previous = supplied_hash if isinstance(supplied_hash, str) else actual_hash
        if index < len(expected_records):
            record = expected_records[index]
            payload = event.get("payload", {})
            if (payload.get("case_id"), payload.get("run")) != (record.get("case_id"), record.get("run")):
                issues.append(f"Evento {index+1} não corresponde ao registro.")
            ref = payload.get("evidence_reference")
            if not isinstance(ref, str):
                issues.append(f"Evento {index+1} sem referência válida.")
            else:
                path = (root / ref).resolve()
                try:
                    path.relative_to(root)
                except ValueError:
                    issues.append(f"Evento {index+1} aponta para fora da pasta.")
                    continue
                if not path.is_file() or file_hash(path) != payload.get("evidence_sha256"):
                    issues.append(f"Evidência ausente ou alterada no evento {index+1}.")
                if record.get("evidence_sha256") != payload.get("evidence_sha256"):
                    issues.append(f"Digest do evento {index+1} diverge do registro.")
    if ledger.get("head_hash") != previous:
        issues.append("Head hash divergente.")
    return {"status": "CLEAN" if not issues else "BLOCKED", "event_count": len(events),
            "verified_head_hash": previous, "issues": issues,
            "note": "CLEAN confirma consistência da cadeia e dos arquivos contra os hashes presentes; não comprova autoria sem âncora externa."}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create")
    create.add_argument("results")
    create.add_argument("--evidence-dir", default="behavioral-evidence")
    create.add_argument("--output", default="behavioral-ledger.json")
    verify = sub.add_parser("verify")
    verify.add_argument("ledger")
    verify.add_argument("results")
    verify.add_argument("--evidence-dir", default="behavioral-evidence")
    args = p.parse_args()
    try:
        results = json.loads(Path(args.results).read_text(encoding="utf-8"))
        if args.command == "create":
            output = Path(args.output)
            if output.exists():
                raise FileExistsError("Ledger já existe; não será sobrescrito: " + str(output))
            ledger = build_ledger(results, args.evidence_dir)
            output.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"Ledger criado: {output} | eventos={ledger['event_count']} | head={ledger['head_hash']}")
            return 0
        ledger = json.loads(Path(args.ledger).read_text(encoding="utf-8"))
        report = verify_ledger(ledger, results, args.evidence_dir)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report["status"] == "CLEAN" else 1
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print("ERRO: " + str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
