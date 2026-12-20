#!/usr/bin/env python3
"""Verify GitHub artifact attestations with a pinned identity policy."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

MIN_GH_VERSION = (2, 102, 0)
DEFAULT_REPOSITORY = "vsspvinicius/evolucao-absoluta"
DEFAULT_SIGNER = (
    "vsspvinicius/evolucao-absoluta/.github/workflows/ci-evidence.yml"
)
DEFAULT_SOURCE_REF = "refs/heads/main"


class AttestationVerificationError(RuntimeError):
    """Raised when provenance verification cannot be completed safely."""


def parse_gh_version(output):
    match = re.search(r"gh version (\d+)\.(\d+)\.(\d+)", output)
    if not match:
        raise AttestationVerificationError("Não foi possível identificar a versão do GitHub CLI.")
    return tuple(int(part) for part in match.groups())


def verify_artifact_attestations(
    artifact_paths,
    repository=DEFAULT_REPOSITORY,
    signer_workflow=DEFAULT_SIGNER,
    source_ref=DEFAULT_SOURCE_REF,
    gh_executable="gh",
    run=subprocess.run,
):
    if not artifact_paths:
        raise ValueError("Informe pelo menos um arquivo para verificar.")
    try:
        version_result = run(
            [gh_executable, "version"],
            capture_output=True, text=True, check=False, timeout=20,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise AttestationVerificationError(
            f"GitHub CLI indisponível: {type(exc).__name__}"
        ) from exc
    if version_result.returncode != 0:
        raise AttestationVerificationError("Não foi possível consultar a versão do GitHub CLI.")
    version = parse_gh_version(version_result.stdout)
    if version < MIN_GH_VERSION:
        raise AttestationVerificationError(
            "GitHub CLI desatualizado; exige versão 2.102.0 ou superior."
        )

    verified = []
    for raw_path in artifact_paths:
        path = Path(raw_path)
        if not path.is_file():
            raise AttestationVerificationError(f"Arquivo de evidência ausente: {path}")
        command = [
            gh_executable, "attestation", "verify", str(path),
            "--repo", repository,
            "--signer-workflow", signer_workflow,
            "--source-ref", source_ref,
            "--format", "json",
        ]
        try:
            result = run(
                command, capture_output=True, text=True, check=False, timeout=120,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise AttestationVerificationError(
                f"Falha ao executar verificação criptográfica: {type(exc).__name__}"
            ) from exc
        if result.returncode != 0:
            detail = (result.stderr or result.stdout or "sem detalhes").strip()
            raise AttestationVerificationError(
                f"Attestation não verificada para {path.name}: {detail[:1000]}"
            )
        verified.append({
            "file": path.name,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "status": "VERIFIED",
        })

    return {
        "schema_version": "1.0",
        "status": "ATTESTATIONS_VERIFIED",
        "repository": repository,
        "signer_workflow": signer_workflow,
        "source_ref": source_ref,
        "github_cli_version": ".".join(str(part) for part in version),
        "minimum_github_cli_version": ".".join(str(part) for part in MIN_GH_VERSION),
        "verified_artifacts": verified,
        "limitations": [
            "Verifica a assinatura, identidade do signer e proveniência declarada; não aprova o conteúdo semântico do relatório.",
            "A proveniência do workflow de pós-execução identifica o código confiável da branch padrão; o SHA da CI original permanece registrado no relatório coletado.",
            "A verificação exige acesso ao serviço de attestations do GitHub e à infraestrutura Sigstore, salvo uso de bundle e trusted root offline.",
            "A autenticação criptográfica não substitui revisão humana nem avaliação comportamental do agente."
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifacts", nargs="+", type=Path)
    parser.add_argument("--repo", default=DEFAULT_REPOSITORY)
    parser.add_argument("--signer-workflow", default=DEFAULT_SIGNER)
    parser.add_argument("--source-ref", default=DEFAULT_SOURCE_REF)
    parser.add_argument("--gh-executable", default="gh")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        report = verify_artifact_attestations(
            args.artifacts, repository=args.repo,
            signer_workflow=args.signer_workflow,
            source_ref=args.source_ref, gh_executable=args.gh_executable,
        )
        rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        print(rendered, end="")
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(rendered)
        return 0
    except (OSError, ValueError, AttestationVerificationError) as exc:
        print(f"ATTESTATION NÃO VERIFICADA: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
