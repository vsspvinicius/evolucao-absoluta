#!/usr/bin/env python3
"""Build a clean portable ZIP and its SHA-256 checksum manifest."""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_PARTS = {".git", "__pycache__", ".pytest_cache", ".venv", "venv", "dist", "build", ".idea", ".vscode"}
EXCLUDED_NAMES = {".env", ".env.local", ".env.production", "credentials.json"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".pem", ".key"}
EXCLUDED_TOP_LEVEL = {"blind", "private", "secrets", "evidence", "checkpoints", "credentials"}


def included(path):
    rel = path.relative_to(ROOT)
    return not (
        any(x in EXCLUDED_PARTS for x in rel.parts)
        or any(part.lower() in EXCLUDED_TOP_LEVEL for part in rel.parts)
        or path.name in EXCLUDED_NAMES
        or path.name.startswith(".env.")
        or path.suffix.lower() in EXCLUDED_SUFFIXES
        or path.name.endswith((".tmp", ".secret", ".token"))
    ) and path.is_file()


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build(output):
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    version = manifest["version"]
    output = Path(output)
    if not output.is_absolute():
        output = ROOT / output
    output.parent.mkdir(parents=True, exist_ok=True)
    archive_root = f"evolucao-absoluta-{version}"
    files = sorted(p for p in ROOT.rglob("*") if included(p) and p != output)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            archive.write(path, f"{archive_root}/{path.relative_to(ROOT).as_posix()}")
    with zipfile.ZipFile(output, "r") as archive:
        bad = archive.testzip()
        names = archive.namelist()
        if bad:
            raise RuntimeError(f"ZIP corrompido: {bad}")
        if not any(n.endswith("/ea.py") for n in names):
            raise RuntimeError("Distribuição sem ea.py.")
        if any("/.env" in n or n.endswith((".pem", ".key")) for n in names):
            raise RuntimeError("Possível segredo incluído.")
    checksum_path = Path(str(output) + ".sha256")
    checksum_path.write_text(f"{sha256_file(output)}  {output.name}\n", encoding="utf-8")
    return {
        "version": version,
        "output": str(output),
        "checksum_file": str(checksum_path),
        "sha256": sha256_file(output),
        "files": len(files),
        "bytes": output.stat().st_size,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="dist/evolucao-absoluta-portable.zip")
    args = parser.parse_args()
    print(json.dumps(build(args.output), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
