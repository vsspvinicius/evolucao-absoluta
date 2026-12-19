#!/usr/bin/env python3
"""Create and verify an integrity anchor for a behavioral evidence ledger.

An anchor is a separately preserved reference, not a digital signature.
"""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = "1.0"
HEX64 = re.compile(r"^[0-9a-f]{64}$")
COMMIT = re.compile(r"^(?:[0-9a-f]{7,40})?$")


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def safe_relative_file(base, reference):
    if not isinstance(reference, str) or not reference.strip():
        raise ValueError("Referência do ledger ausente.")
    root = Path(base).resolve()
    target = (root / reference).resolve()
    try:
        target.relative_to(root)
    except ValueError as exc:
        raise ValueError("Referência do ledger sai do diretório da âncora.") from exc
    if not target.is_file():
        raise ValueError("Arquivo do ledger não encontrado: " + str(target))
    return target


def create_anchor(ledger_path, output_path, git_commit=None):
    ledger_path = Path(ledger_path).resolve()
    output_path = Path(output_path).resolve()
    if output_path.exists():
        raise FileExistsError("Âncora já existe; não será sobrescrita: " + str(output_path))
    if not ledger_path.is_file():
        raise ValueError("Ledger não encontrado: " + str(ledger_path))
    try:
        reference = ledger_path.relative_to(output_path.parent).as_posix()
    except ValueError as exc:
        raise ValueError("Para evitar referências externas ambíguas, mantenha o ledger dentro da pasta da âncora.") from exc
    ledger = load_json(ledger_path)
    if not isinstance(ledger, dict) or not isinstance(ledger.get("events"), list):
        raise ValueError("Ledger inválido.")
    if type(ledger.get("event_count")) is not int or ledger["event_count"] != len(ledger["events"]):
        raise ValueError("Contagem de eventos do ledger inválida.")
    head = ledger.get("head_hash")
    if not isinstance(head, str) or not HEX64.fullmatch(head):
        raise ValueError("head_hash inválido.")
    if git_commit is not None and not COMMIT.fullmatch(git_commit):
        raise ValueError("git_commit deve conter de 7 a 40 caracteres hexadecimais.")
    anchor = {
        "schema_version": SCHEMA_VERSION,
        "algorithm": "SHA-256",
        "ledger_reference": reference,
        "ledger_sha256": sha256_file(ledger_path),
        "head_hash": head,
        "event_count": ledger["event_count"],
        "created_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "git_commit": git_commit,
        "trust_model": "unsigned-integrity-reference",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(anchor, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    return anchor


def verify_anchor(anchor_path):
    anchor_path = Path(anchor_path).resolve()
    anchor = load_json(anchor_path)
    issues = []
    if not isinstance(anchor, dict):
        return {"status": "BLOCKED", "issues": ["Âncora inválida: esperado objeto JSON."]}
    if anchor.get("schema_version") != SCHEMA_VERSION:
        issues.append("Versão de esquema não suportada.")
    if anchor.get("algorithm") != "SHA-256":
        issues.append("Algoritmo inesperado.")
    try:
        ledger_path = safe_relative_file(anchor_path.parent, anchor.get("ledger_reference"))
        ledger = load_json(ledger_path)
        if not isinstance(ledger, dict) or not isinstance(ledger.get("events"), list):
            issues.append("Ledger inválido.")
        else:
            if not isinstance(anchor.get("ledger_sha256"), str) or not HEX64.fullmatch(anchor["ledger_sha256"]):
                issues.append("Digest do ledger na âncora é inválido.")
            elif sha256_file(ledger_path) != anchor["ledger_sha256"]:
                issues.append("SHA-256 do arquivo ledger diverge da âncora.")
            if anchor.get("head_hash") != ledger.get("head_hash"):
                issues.append("head_hash diverge do ledger.")
            if type(anchor.get("event_count")) is not int or anchor["event_count"] != ledger.get("event_count") or ledger.get("event_count") != len(ledger["events"]):
                issues.append("event_count diverge do ledger.")
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        issues.append(str(exc))
    timestamp = anchor.get("created_at_utc")
    if not isinstance(timestamp, str) or not timestamp.endswith("Z"):
        issues.append("created_at_utc ausente ou sem marcador UTC.")
    else:
        try:
            datetime.fromisoformat(timestamp[:-1] + "+00:00")
        except ValueError:
            issues.append("created_at_utc inválido.")
    commit = anchor.get("git_commit")
    if commit is not None and (not isinstance(commit, str) or not COMMIT.fullmatch(commit)):
        issues.append("git_commit inválido.")
    return {
        "status": "CLEAN" if not issues else "BLOCKED",
        "anchor": str(anchor_path),
        "ledger_reference": anchor.get("ledger_reference"),
        "ledger_sha256": anchor.get("ledger_sha256"),
        "head_hash": anchor.get("head_hash"),
        "event_count": anchor.get("event_count"),
        "issues": issues,
        "trust_note": "CLEAN confirma correspondência com esta âncora. Não comprova autoria se a própria âncora não estiver preservada em local independente e protegido.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create", help="Criar âncora sem sobrescrever arquivo existente.")
    create.add_argument("ledger")
    create.add_argument("--output", default="behavioral-ledger.anchor.json")
    create.add_argument("--git-commit")
    verify = sub.add_parser("verify", help="Verificar uma âncora e seu ledger.")
    verify.add_argument("anchor")
    args = parser.parse_args()
    try:
        if args.command == "create":
            anchor = create_anchor(args.ledger, args.output, args.git_commit)
            print("Âncora criada: " + str(Path(args.output)))
            print("ledger_sha256=" + anchor["ledger_sha256"])
            print("head_hash=" + anchor["head_hash"])
            print("event_count=" + str(anchor["event_count"]))
            return 0
        result = verify_anchor(args.anchor)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["status"] == "CLEAN" else 1
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print("ERRO: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
