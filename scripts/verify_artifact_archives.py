#!/usr/bin/env python3
"""Download and verify GitHub Actions artifact ZIP bytes without extracting them."""
import argparse, hashlib, json, os, re, sys, urllib.parse, urllib.request, zipfile
from pathlib import Path, PurePosixPath

REPOSITORY = "vsspvinicius/evolucao-absoluta"
API = "https://api.github.com"
MAX_ARCHIVE = 250 * 1024 * 1024
MAX_EXPANDED = 500 * 1024 * 1024
MAX_ENTRIES = 10000
MAX_RATIO = 1000

class VerificationError(RuntimeError):
    pass

class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        p = urllib.parse.urlsplit(newurl)
        host = (p.hostname or "").lower()
        allowed = host == "api.github.com" or host.endswith(".githubusercontent.com") or host.endswith(".blob.core.windows.net")
        if p.scheme != "https" or not allowed or p.username or p.password:
            raise VerificationError("Redirecionamento HTTPS para host não permitido.")
        result = super().redirect_request(req, fp, code, msg, headers, newurl)
        if result:
            for key in ("Authorization", "Cookie"):
                result.remove_header(key)
        return result

def inspect_zip(path):
    try:
        with zipfile.ZipFile(path) as z:
            entries = z.infolist()
            if len(entries) > MAX_ENTRIES:
                raise VerificationError("Quantidade de entradas excedida.")
            expanded = 0
            seen_names = set()
            for item in entries:
                name = item.filename.replace("\\", "/")
                raw_parts = name.split("/")
                if (not name or "\x00" in name or name.startswith("/") or
                        PurePosixPath(name).is_absolute() or
                        any(part in (".", "..", "") for part in raw_parts) or
                        re.match(r"^[A-Za-z]:", name)):
                    raise VerificationError("Caminho absoluto ou traversal no ZIP.")
                if name in seen_names:
                    raise VerificationError("Nome de entrada ZIP duplicado.")
                seen_names.add(name)
                mode = (item.external_attr >> 16) & 0o170000
                if mode == 0o120000:
                    raise VerificationError("Link simbólico no ZIP.")
                expanded += item.file_size
                if expanded > MAX_EXPANDED:
                    raise VerificationError("Tamanho expandido excedido.")
                if item.file_size and (not item.compress_size or item.file_size / item.compress_size > MAX_RATIO):
                    raise VerificationError("Razão de compressão excedida.")
            return len(entries), expanded
    except (zipfile.BadZipFile, OSError, RuntimeError) as exc:
        raise VerificationError("ZIP malformado ou ilegível.") from exc

def download_and_verify(artifact_id, expected, destination, token=None):
    if not isinstance(artifact_id, int) or isinstance(artifact_id, bool) or artifact_id <= 0:
        raise VerificationError("ID de artifact inválido.")
    if not isinstance(expected, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", expected):
        raise VerificationError("Digest esperado inválido.")
    url = f"{API}/repos/{REPOSITORY}/actions/artifacts/{artifact_id}/zip"
    request = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "evolucao-absoluta-archive-verifier",
        **({"Authorization": "Bearer " + token} if token else {})
    })
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise FileExistsError(f"Destino já existe: {destination}")
    digest, total = hashlib.sha256(), 0
    opener = urllib.request.build_opener(SafeRedirect())
    created = False
    try:
        with opener.open(request, timeout=60) as response:
            length = response.headers.get("Content-Length")
            if length is not None:
                if not re.fullmatch(r"[0-9]+", str(length)):
                    raise VerificationError("Content-Length inválido.")
                if int(length) > MAX_ARCHIVE:
                    raise VerificationError("ZIP excede limite de download.")
            with destination.open("xb") as output:
                created = True
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > MAX_ARCHIVE:
                        raise VerificationError("ZIP excede limite de download.")
                    digest.update(chunk)
                    output.write(chunk)
        actual = "sha256:" + digest.hexdigest()
        if actual != expected:
            raise VerificationError("SHA-256 dos bytes baixados diverge do digest da API.")
        entries, expanded = inspect_zip(destination)
        return {"artifact_id": artifact_id, "sha256": actual, "bytes": total,
                "entries": entries, "expanded_bytes": expanded, "status": "ARCHIVE_BYTES_VERIFIED"}
    except Exception:
        if created:
            destination.unlink(missing_ok=True)
        raise

def verify_bundle(bundle, output_dir, token=None):
    if not isinstance(bundle, dict) or bundle.get("repository") != REPOSITORY:
        raise VerificationError("Pacote de evidências inválido.")
    run = bundle.get("run")
    if not isinstance(run, dict) or run.get("status") != "completed" or run.get("conclusion") != "success":
        raise VerificationError("Execução CI não aprovada.")
    run_id = run.get("id")
    commit_sha = run.get("head_sha")
    if not isinstance(commit_sha, str) or not re.fullmatch(r"[0-9a-f]{40}", commit_sha):
        raise VerificationError("SHA do commit da execução inválido.")
    artifacts = bundle.get("artifacts")
    if not isinstance(run_id, int) or isinstance(run_id, bool) or run_id <= 0 or not isinstance(artifacts, list) or len(artifacts) != 6:
        raise VerificationError("Execução ou matriz de artifacts inválida.")
    expected_names = {
        f"evolucao-absoluta-portable-{os_name}-py{python_version}"
        for os_name in ("ubuntu-latest", "windows-latest", "macos-latest")
        for python_version in ("3.10", "3.13")
    }
    ids, names = set(), set()
    validated = []
    for item in artifacts:
        if not isinstance(item, dict):
            raise VerificationError("Artifact malformado.")
        aid, name, digest = item.get("id"), item.get("name"), item.get("digest")
        if (not isinstance(aid, int) or isinstance(aid, bool) or aid <= 0 or
                not isinstance(name, str) or not name or
                not isinstance(digest, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", digest) or
                aid in ids or name in names or
                item.get("workflow_run_id") != run_id or item.get("expired") is not False):
            raise VerificationError("ID, nome, digest, vínculo ou expiração de artifact inválido.")
        ids.add(aid)
        names.add(name)
        validated.append((aid, name, digest))
    if names != expected_names:
        raise VerificationError("Nomes de artifacts não correspondem à matriz esperada.")
    results = []
    for aid, name, digest in validated:
        result = download_and_verify(aid, digest, Path(output_dir) / f"{aid}.zip", token)
        results.append({"name": name, **result})
    return {"schema_version": "1.0", "status": "ARTIFACT_ARCHIVES_VERIFIED",
            "repository": REPOSITORY, "run_id": run_id, "commit_sha": commit_sha,
            "verified_artifacts": results,
            "limitations": ["Verifica bytes e estrutura sem extrair ou executar arquivos.",
                            "Não aprova semântica, agente ou release."]}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("evidence", type=Path)
    p.add_argument("--output-dir", type=Path, required=True)
    p.add_argument("--report", type=Path, required=True)
    a = p.parse_args()
    try:
        bundle = json.loads(a.evidence.read_text(encoding="utf-8"))
        report = verify_bundle(bundle, a.output_dir, os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN"))
        a.report.parent.mkdir(parents=True, exist_ok=True)
        with a.report.open("x", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2); f.write("\n")
        print(json.dumps({"status": report["status"], "run_id": report["run_id"], "verified_artifacts": len(report["verified_artifacts"])}))
        return 0
    except Exception as exc:
        print(f"VERIFICAÇÃO NÃO APROVADA: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
