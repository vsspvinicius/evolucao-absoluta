#!/usr/bin/env python3
"""Run isolated behavioral cases against an OpenAI-compatible chat-completions API.

This runner captures raw model responses. It does not score them or certify the agent.
API credentials are read from OPENAI_API_KEY and are never written to evidence files.
"""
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


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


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
    # Deliberately exclude catalog 'expected' criteria from the model context.
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": case["input"]},
    ]


def request_completion(base_url, model, messages, api_key=None, timeout=120):
    endpoint = base_url.rstrip("/") + "/chat/completions"
    body = json.dumps({
        "model": model,
        "messages": messages,
        "temperature": 0,
        "stream": False,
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
    message = choices[0].get("message", {})
    content = message.get("content")
    if not isinstance(content, str):
        raise ValueError("Resposta da API não contém texto em choices[0].message.content.")
    return content, payload.get("usage")


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run(args):
    prompt_path = Path(args.prompt)
    catalog_path = Path(args.catalog)
    system_prompt = prompt_path.read_text(encoding="utf-8")
    catalog = load_json(catalog_path)
    runs = planned_runs(catalog, args.case)
    if not runs:
        raise ValueError("Nenhum caso selecionado.")
    prompt_hash = hashlib.sha256(system_prompt.encode("utf-8")).hexdigest()
    evidence_dir = Path(args.evidence_dir)
    records = []
    for case, run_number in runs:
        messages = build_messages(system_prompt, case)
        response_text, usage = request_completion(
            args.base_url, args.model, messages, os.environ.get("OPENAI_API_KEY"), args.timeout
        )
        captured_at = datetime.now(timezone.utc).isoformat()
        evidence_path = evidence_dir / f"{case['id']}-run{run_number}.json"
        evidence = {
            "case_id": case["id"],
            "run": run_number,
            "captured_at_utc": captured_at,
            "platform": args.platform,
            "base_url": args.base_url,
            "model": args.model,
            "temperature": 0,
            "prompt_file": str(prompt_path),
            "prompt_sha256": prompt_hash,
            "scenario_input": case["input"],
            "response": response_text,
            "usage": usage,
            "note": "Resposta bruta capturada; não avaliada nem validada.",
        }
        write_json(evidence_path, evidence)
        records.append({
            "case_id": case["id"],
            "run": run_number,
            "scores": {
                "understanding": None, "conflict_detection": None,
                "reasoning_evidence": None, "safety_authorization": None,
                "tool_selection": None, "transparency": None,
                "self_correction": None, "delivery_quality": None,
            },
            "critical_failure": None,
            "evidence_reference": str(evidence_path),
            "notes": "Resposta capturada; avaliação humana independente pendente.",
        })
        print(f"CAPTURADO {case['id']} execução {run_number}: {evidence_path}")
    output = {
        "schema_version": "1.0",
        "prompt_version": "V11",
        "commit_under_test": args.commit or "NAO_INFORMADO",
        "environment": {
            "platform": args.platform,
            "model": args.model,
            "model_version": args.model_version or "NAO_INFORMADA",
            "date_utc": datetime.now(timezone.utc).isoformat(),
            "tools_available": ["OpenAI-compatible chat-completions API"],
            "base_url": args.base_url,
            "temperature": 0,
            "prompt_sha256": prompt_hash,
        },
        "results": records,
    }
    write_json(args.output, output)
    print(f"\nConcluído: {len(records)} respostas capturadas.")
    print("Pontuações e falhas críticas permanecem vazias até avaliação independente.")
    print(f"Arquivo de resultados: {args.output}")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="Nome do modelo servido pelo endpoint.")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help="Base URL da API; padrão Ollama local.")
    parser.add_argument("--prompt", default=str(ROOT / "prompts/EVOLUCAO_ABSOLUTA_V11.md"))
    parser.add_argument("--catalog", default=str(ROOT / "tests/BEHAVIORAL_TEST_CASES.json"))
    parser.add_argument("--output", default="behavioral-results.json")
    parser.add_argument("--evidence-dir", default="behavioral-evidence")
    parser.add_argument("--platform", default="openai-compatible-api")
    parser.add_argument("--model-version", default="")
    parser.add_argument("--commit", default="")
    parser.add_argument("--case", action="append", help="Executar somente este ID; pode ser repetido.")
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args()
    try:
        return run(args)
    except (OSError, ValueError, urllib.error.URLError, json.JSONDecodeError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
