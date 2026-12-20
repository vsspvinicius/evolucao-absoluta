#!/usr/bin/env python3
"""Verify that a supplied GitHub Actions evidence bundle proves the full CI matrix."""
import argparse
import json
import re
import sys
from pathlib import Path

SCHEMA_VERSION = "1.0"
REPOSITORY = "vsspvinicius/evolucao-absoluta"
WORKFLOW_PATH = ".github/workflows/validate.yml"
EXPECTED_JOBS = {
    f"Checks on {os_name} / Python {python_version}"
    for os_name in ("ubuntu-latest", "windows-latest", "macos-latest")
    for python_version in ("3.10", "3.13")
}
EXPECTED_ARTIFACTS = {
    f"evolucao-absoluta-portable-{os_name}-py{python_version}"
    for os_name in ("ubuntu-latest", "windows-latest", "macos-latest")
    for python_version in ("3.10", "3.13")
}


def verify_evidence(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("O pacote de evidências deve ser um objeto JSON.")
    if bundle.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("schema_version ausente ou incompatível.")
    if bundle.get("repository") != REPOSITORY:
        raise ValueError("Repositório inesperado.")
    run = bundle.get("run")
    if not isinstance(run, dict):
        raise ValueError("Dados da execução ausentes.")
    run_id = run.get("id")
    if not isinstance(run_id, int) or isinstance(run_id, bool) or run_id <= 0:
        raise ValueError("ID da execução inválido.")
    sha = run.get("head_sha")
    if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("head_sha deve ser um SHA-1 completo de 40 caracteres hexadecimais.")
    if run.get("event") != "push" or run.get("branch") != "main":
        raise ValueError("A execução precisa ser um push na branch main.")
    if run.get("workflow_path") != WORKFLOW_PATH:
        raise ValueError("Workflow inesperado.")
    if run.get("status") != "completed" or run.get("conclusion") != "success":
        raise ValueError("A execução não terminou com conclusão success.")

    jobs = bundle.get("jobs")
    if not isinstance(jobs, list):
        raise ValueError("jobs deve ser uma lista.")
    job_names = []
    for job in jobs:
        if not isinstance(job, dict):
            raise ValueError("Cada job deve ser um objeto.")
        name = job.get("name")
        if not isinstance(name, str):
            raise ValueError("Nome de job inválido.")
        job_names.append(name)
        if job.get("status") != "completed" or job.get("conclusion") != "success":
            raise ValueError(f"Job não aprovado: {name}")
    if len(job_names) != len(set(job_names)) or set(job_names) != EXPECTED_JOBS:
        missing = sorted(EXPECTED_JOBS - set(job_names))
        unexpected = sorted(set(job_names) - EXPECTED_JOBS)
        raise ValueError(f"Matriz divergente; ausentes={missing}; inesperados={unexpected}.")

    artifacts = bundle.get("artifacts")
    if not isinstance(artifacts, list):
        raise ValueError("artifacts deve ser uma lista.")
    artifact_names = []
    artifact_ids = []
    for artifact in artifacts:
        if not isinstance(artifact, dict):
            raise ValueError("Cada artefato deve ser um objeto.")
        name = artifact.get("name")
        artifact_id = artifact.get("id")
        if not isinstance(name, str):
            raise ValueError("Nome de artefato inválido.")
        if not isinstance(artifact_id, int) or isinstance(artifact_id, bool) or artifact_id <= 0:
            raise ValueError(f"ID de artefato inválido: {name}")
        if artifact.get("expired") is not False:
            raise ValueError(f"Artefato expirado ou estado de expiração desconhecido: {name}")
        if artifact.get("workflow_run_id") != run_id:
            raise ValueError(f"Artefato não pertence à execução declarada: {name}")
        digest = artifact.get("digest")
        if not isinstance(digest, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
            raise ValueError(f"Digest SHA-256 ausente ou inválido: {name}")
        artifact_names.append(name)
        artifact_ids.append(artifact_id)
    if (len(artifact_names) != len(set(artifact_names))
            or len(artifact_ids) != len(set(artifact_ids))
            or set(artifact_names) != EXPECTED_ARTIFACTS):
        missing = sorted(EXPECTED_ARTIFACTS - set(artifact_names))
        unexpected = sorted(set(artifact_names) - EXPECTED_ARTIFACTS)
        raise ValueError(f"Conjunto de artefatos divergente; ausentes={missing}; inesperados={unexpected}.")

    return {
        "schema_version": SCHEMA_VERSION,
        "status": "CI_MATRIX_VERIFIED_NOT_VERSION_APPROVED",
        "repository": REPOSITORY,
        "run_id": run_id,
        "commit_sha": sha,
        "successful_jobs": len(job_names),
        "expected_jobs": len(EXPECTED_JOBS),
        "artifacts": len(artifact_names),
        "artifact_digests_verified": len(artifact_names),
        "limitations": [
            "O verificador valida a estrutura e os estados declarados no pacote; não consulta a API do GitHub.",
            "A origem e a integridade do pacote de evidências precisam ser verificadas separadamente.",
            "Aprovação da matriz CI não equivale a aprovação humana de uma versão estável.",
            "A matriz não substitui avaliação comportamental independente do agente."
        ]
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        bundle = json.loads(args.evidence.read_text(encoding="utf-8"))
        result = verify_evidence(bundle)
        rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        print(rendered, end="")
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(rendered)
        return 0
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
