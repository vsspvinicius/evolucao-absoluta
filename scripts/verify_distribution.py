#!/usr/bin/env python3
"""Verify a portable ZIP against its SHA-256 sidecar manifest."""
import argparse
import hashlib
import re
from pathlib import Path


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify(archive, checksum_file=None):
    archive = Path(archive)
    checksum_file = Path(checksum_file) if checksum_file else Path(str(archive) + ".sha256")
    if not archive.is_file() or not checksum_file.is_file():
        raise FileNotFoundError("Pacote ZIP ou arquivo .sha256 não encontrado.")
    content = checksum_file.read_text(encoding="utf-8").strip()
    match = re.fullmatch(r"([0-9a-fA-F]{64})\s+\*?(.+)", content)
    if not match:
        raise ValueError("Manifesto SHA-256 inválido.")
    expected, named_file = match.groups()
    if Path(named_file).name != archive.name:
        raise ValueError("O manifesto aponta para um arquivo diferente.")
    actual = sha256_file(archive)
    if actual.lower() != expected.lower():
        raise ValueError("FALHA: SHA-256 divergente; o pacote pode estar corrompido ou alterado.")
    return {"status": "OK", "file": archive.name, "sha256": actual}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", help="Caminho do ZIP portátil")
    parser.add_argument("--checksum", help="Caminho do arquivo .sha256 (padrão: ZIP.sha256)")
    args = parser.parse_args()
    try:
        import json
        print(json.dumps(verify(args.archive, args.checksum), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"ERRO: {exc}\n")


if __name__ == "__main__":
    main()
