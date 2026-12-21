#!/usr/bin/env python3
"""Create a per-run provenance record linking CI, artifacts and report hashes."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

REPOSITORY = "vsspvinicius/evolucao-absoluta"
VERIFIED = "CI_MATRIX_VERIFIED_NOT_VERSION_APPROVED"


def file_hash(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build_record(evidence, verification, evidence_file, verification_file, artifact_verification=None, artifact_verification_file=None):
    if evidence.get("repository") != REPOSITORY or verification.get("repository") != REPOSITORY:
        raise ValueError("Repositório divergente.")
    run = evidence.get("run")
    if not isinstance(run, dict):
        raise ValueError("Execução ausente.")
    run_id, commit = run.get("id"), run.get("head_sha")
    if not isinstance(run_id, int) or isinstance(run_id, bool) or run_id <= 0:
        raise ValueError("ID da execução inválido.")
    if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("SHA de commit inválido.")
    if verification.get("status") != VERIFIED or verification.get("run_id") != run_id or verification.get("commit_sha") != commit:
        raise ValueError("Relatório de verificação não corresponde à execução/commit.")
    artifacts = evidence.get("artifacts")
    if not isinstance(artifacts, list) or len(artifacts) != 6:
        raise ValueError("Esperados seis artifacts.")
    normalized, ids, names = [], set(), set()
    for item in artifacts:
        if not isinstance(item, dict):
            raise ValueError("Artifact malformado.")
        name, artifact_id, digest = item.get("name"), item.get("id"), item.get("digest")
        if not isinstance(name, str) or not name:
            raise ValueError("Nome de artifact inválido.")
        if not isinstance(artifact_id, int) or isinstance(artifact_id, bool) or artifact_id <= 0:
            raise ValueError("ID de artifact inválido.")
        if not isinstance(digest, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
            raise ValueError("Digest SHA-256 inválido.")
        if item.get("workflow_run_id") != run_id or item.get("expired") is not False:
            raise ValueError("Artifact expirado ou de outra execução.")
        if artifact_id in ids or name in names:
            raise ValueError("IDs e nomes devem ser únicos.")
        ids.add(artifact_id)
        names.add(name)
        normalized.append({"name": name, "artifact_id": artifact_id,
                           "archive_digest": digest, "workflow_run_id": run_id})
    archive_report = None
    if artifact_verification is not None:
        if artifact_verification.get("status") != "ARTIFACT_ARCHIVES_VERIFIED" or artifact_verification.get("repository") != REPOSITORY or artifact_verification.get("run_id") != run_id or artifact_verification.get("commit_sha") != commit:
            raise ValueError("Relatório de verificação dos ZIPs não corresponde à execução/commit.")
        verified_archives = artifact_verification.get("verified_artifacts")
        if not isinstance(verified_archives, list) or len(verified_archives) != 6:
            raise ValueError("Esperados seis ZIPs verificados.")
        expected = {item["id"]: item["digest"] for item in artifacts}
        seen = set()
        for item in verified_archives:
            if not isinstance(item, dict):
                raise ValueError("Entrada de ZIP verificado malformada.")
            artifact_id = item.get("artifact_id")
            archive_digest = item.get("sha256")
            if not isinstance(artifact_id, int) or isinstance(artifact_id, bool) or artifact_id <= 0:
                raise ValueError("ID do ZIP verificado inválido.")
            if not isinstance(archive_digest, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", archive_digest):
                raise ValueError("Digest do ZIP verificado inválido.")
            if artifact_id not in expected or artifact_id in seen or archive_digest != expected[artifact_id]:
                raise ValueError("ZIP verificado não corresponde ao artifact coletado.")
            seen.add(artifact_id)
        if len(seen) != 6 or not artifact_verification_file:
            raise ValueError("Relatório de ZIPs incompleto ou sem arquivo de origem.")
        archive_report = {"status": "ARTIFACT_ARCHIVES_VERIFIED", "sha256": file_hash(artifact_verification_file)}
    return {
        "schema_version": "1.0",
        "record_type": "ci-provenance-record",
        "status": "PROVENANCE_RECORDED_NOT_RELEASE_APPROVED",
        "repository": REPOSITORY,
        "source": {
            "commit_sha": commit, "workflow_run_id": run_id,
            "workflow_path": run.get("workflow_path"),
            "branch": run.get("branch"), "event": run.get("event"),
            "created_at": run.get("created_at"),
            "run_url": (evidence.get("collection") or {}).get("run_html_url"),
        },
        "ci_matrix": {"status": VERIFIED, "successful_jobs": verification.get("successful_jobs"),
                      "expected_jobs": verification.get("expected_jobs")},
        "artifacts": sorted(normalized, key=lambda x: x["name"]),
        "artifact_archive_verification": archive_report,
        "reports": [
            {"name": Path(evidence_file).name, "sha256": file_hash(evidence_file)},
            {"name": Path(verification_file).name, "sha256": file_hash(verification_file)},
        ] + ([{"name": Path(artifact_verification_file).name, "sha256": archive_report["sha256"]}] if archive_report else []),
        "limitations": [
            "A verificação de bytes dos ZIPs só é registrada quando relatório ARTIFACT_ARCHIVES_VERIFIED é fornecido.",
            "A assinatura do registro não aprova semanticamente o conteúdo nem a versão.",
            "Não existe encadeamento automático com baseline anterior nesta versão.",
            "A CI não substitui avaliação comportamental independente e aprovação humana."
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("verification", type=Path)
    parser.add_argument("--artifact-verification", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        evidence = json.loads(args.evidence.read_text(encoding="utf-8"))
        verification = json.loads(args.verification.read_text(encoding="utf-8"))
        archive_report = json.loads(args.artifact_verification.read_text(encoding="utf-8")) if args.artifact_verification else None
        record = build_record(evidence, verification, args.evidence, args.verification, archive_report, args.artifact_verification)
        rendered = json.dumps(record, ensure_ascii=False, indent=2) + "\n"
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(rendered)
        print(json.dumps({"status": record["status"], "run_id": record["source"]["workflow_run_id"],
                          "commit_sha": record["source"]["commit_sha"], "artifacts": len(record["artifacts"])}))
        return 0
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print(f"REGISTRO NÃO CRIADO: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
