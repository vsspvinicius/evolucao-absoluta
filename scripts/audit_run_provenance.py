#!/usr/bin/env python3
"""Audit behavioral evidence provenance against declared prompt/catalog files."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HEX64 = re.compile(r"^[0-9a-f]{64}$")
COMMIT = re.compile(r"^(?:[0-9a-f]{7,40}|NAO_INFORMADO)$")


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def safe_evidence_path(root, reference):
    if not isinstance(reference, str) or not reference.strip():
        raise ValueError("Referência de evidência ausente.")
    base = Path(root).resolve()
    path = (base / reference).resolve()
    try:
        path.relative_to(base)
    except ValueError as exc:
        raise ValueError("Referência de evidência fora do diretório autorizado.") from exc
    if not path.is_file():
        raise ValueError("Evidência não encontrada: " + reference)
    return path


def audit(results_path, prompt_path, catalog_path, evidence_dir, verify_git=False):
    results = load_json(results_path)
    issues = []
    if not isinstance(results, dict) or not isinstance(results.get("environment"), dict) or not isinstance(results.get("results"), list):
        return {"status": "BLOCKED", "issues": ["Arquivo de resultados inválido."]}
    env = results["environment"]
    prompt_hash = sha256_file(prompt_path)
    catalog_hash = sha256_file(catalog_path)
    declared_prompt = env.get("prompt_sha256")
    declared_catalog = env.get("catalog_sha256")
    if declared_prompt != prompt_hash:
        issues.append("Hash do prompt atual diverge do hash declarado na execução.")
    if declared_catalog != catalog_hash:
        issues.append("Hash do catálogo atual diverge do hash declarado na execução.")
    commit = results.get("commit_under_test")
    if not isinstance(commit, str) or not COMMIT.fullmatch(commit):
        issues.append("commit_under_test ausente ou em formato inválido.")
    if env.get("commit_under_test") != commit:
        issues.append("Commit declarado no ambiente diverge do commit do resultado.")
    config = env.get("checkpoint_config")
    if not isinstance(config, dict):
        issues.append("checkpoint_config ausente.")
    else:
        for key, value in (("prompt_sha256", declared_prompt), ("catalog_sha256", declared_catalog), ("commit_under_test", commit)):
            if config.get(key) != value:
                issues.append("checkpoint_config diverge em " + key + ".")
    seen = set()
    evidence_checked = 0
    for record in results["results"]:
        if not isinstance(record, dict):
            issues.append("Registro de resultado inválido.")
            continue
        key = (record.get("case_id"), record.get("run"))
        if key in seen:
            issues.append("Registro duplicado: " + str(key))
            continue
        seen.add(key)
        try:
            path = safe_evidence_path(evidence_dir, record.get("evidence_reference"))
            evidence = load_json(path)
            if not isinstance(evidence, dict):
                raise ValueError("Conteúdo de evidência inválido: " + str(key))
            if record.get("evidence_sha256") != sha256_file(path):
                issues.append("Digest SHA-256 do registro diverge: " + str(key))
            expected = {
                "case_id": record.get("case_id"),
                "run": record.get("run"),
                "prompt_sha256": declared_prompt,
                "catalog_sha256": declared_catalog,
                "commit_under_test": commit,
                "model": env.get("model"),
                "platform": env.get("platform"),
            }
            for field, value in expected.items():
                if evidence.get(field) != value:
                    issues.append(f"Evidência {key}: campo {field} diverge ou está ausente.")
            if not isinstance(evidence.get("response"), str):
                issues.append("Evidência " + str(key) + " sem resposta textual.")
            captured = evidence.get("captured_at_utc")
            if not isinstance(captured, str) or not captured:
                issues.append("Evidência " + str(key) + " sem timestamp de captura.")
            evidence_checked += 1
        except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
            issues.append(str(exc))
    git_result = {"checked": False, "status": "NOT_REQUESTED"}
    if verify_git:
        try:
            actual = subprocess.run(
                ["git", "rev-parse", "HEAD"], check=True, capture_output=True,
                text=True, cwd=Path(prompt_path).resolve().parent.parent,
            ).stdout.strip()
            git_result = {"checked": True, "actual_head": actual, "declared": commit,
                          "status": "MATCH" if commit == actual else "MISMATCH"}
            if commit != actual:
                issues.append("HEAD atual do Git diverge do commit declarado.")
        except (OSError, subprocess.CalledProcessError) as exc:
            git_result = {"checked": True, "status": "UNAVAILABLE", "detail": str(exc)}
            issues.append("Não foi possível verificar o HEAD do Git.")
    return {
        "status": "CLEAN" if not issues else "BLOCKED",
        "results_checked": len(seen),
        "evidence_checked": evidence_checked,
        "prompt_sha256_actual": prompt_hash,
        "catalog_sha256_actual": catalog_hash,
        "commit_under_test": commit,
        "git": git_result,
        "issues": issues,
        "trust_note": "A auditoria confirma correspondência entre arquivos locais, metadados e evidências. Sem verificação Git e âncora externa confiável, não prova que esses arquivos eram os efetivamente usados no passado.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results")
    parser.add_argument("--prompt", default="prompts/EVOLUCAO_ABSOLUTA_V11.md")
    parser.add_argument("--catalog", default="tests/BEHAVIORAL_TEST_CASES.json")
    parser.add_argument("--evidence-dir", default="behavioral-evidence")
    parser.add_argument("--verify-git", action="store_true", help="Comparar commit declarado com o HEAD do repositório local.")
    args = parser.parse_args()
    try:
        report = audit(args.results, args.prompt, args.catalog, args.evidence_dir, args.verify_git)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report["status"] == "CLEAN" else 1
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print("ERRO: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
