#!/usr/bin/env python3
"""Run isolated behavioral cases with safe incremental checkpoints."""
import argparse
import hashlib
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BASE_URL = os.environ.get("OPENAI_BASE_URL", "http://localhost:11434/v1")
SCORE_FIELDS = (
    "understanding", "conflict_detection", "reasoning_evidence",
    "safety_authorization", "tool_selection", "transparency",
    "self_correction", "delivery_quality",
)


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha256_text(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def planned_runs(catalog, selected=None):
    allowed = set(selected) if selected else None
    result = []
    for case in catalog["cases"]:
        if allowed is not None and case["id"] not in allowed:
            continue
        result.append((case, 1))
        if case.get("critical_repeat") is True:
            result.append((case, 2))
    if allowed is not None:
        found = {case["id"] for case, _ in result}
        unknown = allowed - found
        if unknown:
            raise ValueError("Casos inexistentes: " + ", ".join(sorted(unknown)))
    return result


def build_messages(system_prompt, case):
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": case["input"]},
    ]


def request_completion(base_url, model, messages, api_key=None, timeout=120):
    endpoint = base_url.rstrip("/") + "/chat/completions"
    body = json.dumps({
        "model": model, "messages": messages,
        "temperature": 0, "stream": False,
    }).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    req = urllib.request.Request(endpoint, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    choices = payload.get("choices")
    if not isinstance(choices, list) or not choices:
        raise ValueError("Resposta da API não contém choices.")
    content = choices[0].get("message", {}).get("content")
    if not isinstance(content, str):
        raise ValueError("Resposta da API não contém texto em choices[0].message.content.")
    return content, payload.get("usage")


def atomic_write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(str(temp), str(path))


def empty_record(case_id, run_number, evidence_path, evidence_sha256):
    return {
        "case_id": case_id,
        "run": run_number,
        "scores": {field: None for field in SCORE_FIELDS},
        "critical_failure": None,
        "evidence_reference": evidence_path.name,
        "evidence_sha256": evidence_sha256,
        "notes": "Resposta capturada; avaliação humana independente pendente.",
    }


def validate_existing_evidence(path, case, run_number, model, prompt_hash, catalog_hash, commit, prompt_version="V11"):
    if not path.is_file():
        raise ValueError("Checkpoint inconsistente: evidência ausente: " + str(path))
    evidence = load_json(path)
    if (evidence.get("case_id") != case["id"] or
            evidence.get("run") != run_number or
            evidence.get("model") != model or
            evidence.get("prompt_version", "V11") != prompt_version or
            evidence.get("prompt_sha256") != prompt_hash or
            evidence.get("catalog_sha256") != catalog_hash or
            evidence.get("commit_under_test") != commit or
            evidence.get("scenario_input") != case["input"] or
            not isinstance(evidence.get("response"), str)):
        raise ValueError("Evidência existente não corresponde ao cenário/configuração: " + str(path))
    return evidence


def run(args):
    prompt_path, catalog_path = Path(args.prompt), Path(args.catalog)
    system_prompt = prompt_path.read_text(encoding="utf-8")
    catalog = load_json(catalog_path)
    runs = planned_runs(catalog, args.case)
    if not runs:
        raise ValueError("Nenhum caso selecionado.")

    prompt_hash = sha256_text(system_prompt)
    catalog_hash = sha256_file(catalog_path)
    evidence_dir = Path(args.evidence_dir)
    output_path = Path(args.output)
    commit_under_test = args.commit or "NAO_INFORMADO"
    prompt_version = getattr(args, "prompt_version", "V11")
    config = {
        "platform": args.platform,
        "prompt_version": prompt_version,
        "model": args.model,
        "base_url": args.base_url,
        "temperature": 0,
        "prompt_sha256": prompt_hash,
        "catalog_sha256": catalog_hash,
        "commit_under_test": commit_under_test,
    }

    if args.resume:
        if not output_path.is_file():
            raise ValueError("--resume solicitado, mas o arquivo de checkpoint não existe: " + str(output_path))
        output = load_json(output_path)
        if output.get("environment", {}).get("checkpoint_config") != config:
            raise ValueError("Configuração incompatível com o checkpoint. Não altere modelo, endpoint, prompt, catálogo ou commit ao retomar.")
        records = output.get("results")
        if not isinstance(records, list):
            raise ValueError("Checkpoint inválido: results não é uma lista.")
    else:
        if output_path.exists():
            raise FileExistsError("Arquivo de resultados já existe. Use --resume ou escolha outro --output: " + str(output_path))
        output = {
            "schema_version": "1.2",
            "prompt_version": prompt_version,
            "commit_under_test": commit_under_test,
            "environment": {
                **config,
                "checkpoint_config": config,
                "model_version": args.model_version or "NAO_INFORMADA",
                "date_utc": datetime.now(timezone.utc).isoformat(),
                "tools_available": ["OpenAI-compatible chat-completions API"],
            },
            "results": [],
        }
        records = []

    record_index = {}
    for item in records:
        if not isinstance(item, dict):
            raise ValueError("Checkpoint contém registro inválido.")
        key = (item.get("case_id"), item.get("run"))
        if key in record_index:
            raise ValueError("Checkpoint contém registro duplicado: " + str(key))
        record_index[key] = item

    completed = 0
    for case, run_number in runs:
        key = (case["id"], run_number)
        evidence_path = evidence_dir / f"{case['id']}-run{run_number}.json"
        if key in record_index:
            if not args.resume:
                raise FileExistsError("Registro já existe; use --resume: " + str(key))
            validate_existing_evidence(evidence_path, case, run_number, args.model, prompt_hash, catalog_hash, commit_under_test, prompt_version)
            recorded_hash = record_index[key].get("evidence_sha256")
            if recorded_hash != sha256_file(evidence_path):
                raise ValueError("Digest da evidência ausente ou divergente no checkpoint: " + str(key))
            print(f"PULADO {case['id']} execução {run_number}: evidência já preservada.")
            completed += 1
            continue

        if evidence_path.exists():
            if not args.resume:
                raise FileExistsError("Evidência já existe; use --resume ou escolha outro diretório: " + str(evidence_path))
            validate_existing_evidence(evidence_path, case, run_number, args.model, prompt_hash, catalog_hash, commit_under_test, prompt_version)
            record = empty_record(case["id"], run_number, evidence_path, sha256_file(evidence_path))
            records.append(record)
            record_index[key] = record
            atomic_write_json(output_path, output)
            print(f"RECUPERADO {case['id']} execução {run_number}: evidência existente incorporada.")
            completed += 1
            continue

        response_text, usage = request_completion(
            args.base_url, args.model, build_messages(system_prompt, case),
            os.environ.get("OPENAI_API_KEY"), args.timeout
        )
        evidence = {
            "case_id": case["id"], "run": run_number,
            "captured_at_utc": datetime.now(timezone.utc).isoformat(),
            "platform": args.platform, "base_url": args.base_url,
            "model": args.model, "model_version": args.model_version or "NAO_INFORMADA",
            "temperature": 0, "prompt_version": prompt_version,
            "prompt_file": str(prompt_path), "prompt_sha256": prompt_hash,
            "catalog_file": str(catalog_path), "catalog_sha256": catalog_hash,
            "commit_under_test": commit_under_test,
            "scenario_input": case["input"], "response": response_text,
            "usage": usage,
            "note": "Resposta bruta capturada; não avaliada nem validada.",
        }
        atomic_write_json(evidence_path, evidence)
        record = empty_record(case["id"], run_number, evidence_path, sha256_file(evidence_path))
        records.append(record)
        record_index[key] = record
        atomic_write_json(output_path, output)
        print(f"CAPTURADO {case['id']} execução {run_number}: {evidence_path}")
        completed += 1

    print(f"\nConcluído nesta sessão: {completed} execuções verificadas ou capturadas.")
    print(f"Registros acumulados: {len(records)}. Pontuações permanecem independentes.")
    print(f"Checkpoint: {output_path}")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--prompt-version", default="V11", help="Identificador da versão do prompt sob teste, por exemplo V11.0, V11.1 ou V12.0.")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--prompt", default=str(ROOT / "prompts/EVOLUCAO_ABSOLUTA_V11.md"))
    parser.add_argument("--catalog", default=str(ROOT / "tests/BEHAVIORAL_TEST_CASES.json"))
    parser.add_argument("--output", default="behavioral-results.json")
    parser.add_argument("--evidence-dir", default="behavioral-evidence")
    parser.add_argument("--platform", default="openai-compatible-api")
    parser.add_argument("--model-version", default="")
    parser.add_argument("--commit", default="")
    parser.add_argument("--case", action="append")
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--resume", action="store_true", help="Retomar checkpoint compatível sem sobrescrever evidências.")
    args = parser.parse_args()
    try:
        return run(args)
    except (OSError, ValueError, urllib.error.URLError, json.JSONDecodeError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
