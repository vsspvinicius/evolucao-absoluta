#!/usr/bin/env python3
"""Collect CI matrix evidence directly from the GitHub Actions REST API."""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from verify_ci_evidence import REPOSITORY, WORKFLOW_PATH, verify_evidence

API_ROOT = "https://api.github.com"


class GitHubAPIError(RuntimeError):
    """Raised when GitHub API evidence cannot be collected safely."""


def request_json(url, token=None):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "evolucao-absoluta-ci-evidence-collector",
    }
    if token:
        headers["Authorization"] = "Bearer " + token
    request = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, UnicodeError, json.JSONDecodeError) as exc:
        raise GitHubAPIError(
            f"Falha ao consultar a API do GitHub: {type(exc).__name__}"
        ) from exc
    if not isinstance(payload, (dict, list)):
        raise GitHubAPIError("A API retornou um formato inesperado.")
    return payload


def paginated_items(url, collection_key, token=None):
    items = []
    page = 1
    while True:
        separator = "&" if "?" in url else "?"
        payload = request_json(
            f"{url}{separator}per_page=100&page={page}", token
        )
        if not isinstance(payload, dict) or not isinstance(
            payload.get(collection_key), list
        ):
            raise GitHubAPIError(f"Resposta inválida ao coletar {collection_key}.")
        batch = payload[collection_key]
        items.extend(batch)
        if len(batch) < 100:
            return items
        page += 1
        if page > 100:
            raise GitHubAPIError("Limite de paginação excedido; coleta interrompida.")


def collect_evidence(commit=None, run_id=None, token=None):
    if (commit is None) == (run_id is None):
        raise ValueError("Informe exatamente um entre commit ou run_id.")
    if commit is not None and not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("Commit deve ser SHA hexadecimal completo de 40 caracteres.")
    if run_id is not None and (
        not isinstance(run_id, int) or isinstance(run_id, bool) or run_id <= 0
    ):
        raise ValueError("run_id deve ser um inteiro positivo.")

    if commit is not None:
        query = urllib.parse.urlencode({
            "head_sha": commit, "event": "push", "per_page": 100
        })
        payload = request_json(
            f"{API_ROOT}/repos/{REPOSITORY}/actions/runs?{query}", token
        )
        candidates = payload.get("workflow_runs") if isinstance(payload, dict) else None
        if not isinstance(candidates, list):
            raise GitHubAPIError("Resposta inválida ao localizar execuções.")
        candidates = [
            item for item in candidates
            if isinstance(item, dict)
            and item.get("head_sha") == commit
            and item.get("event") == "push"
            and item.get("head_branch") == "main"
            and item.get("path") == WORKFLOW_PATH
        ]
        if len(candidates) != 1:
            raise GitHubAPIError(
                f"Esperada exatamente uma execução correspondente; "
                f"encontradas {len(candidates)}."
            )
        run = candidates[0]
    else:
        run = request_json(
            f"{API_ROOT}/repos/{REPOSITORY}/actions/runs/{run_id}", token
        )
        if not isinstance(run, dict) or run.get("id") != run_id:
            raise GitHubAPIError("Resposta inválida para a execução solicitada.")

    if run.get("event") != "push" or run.get("head_branch") != "main":
        raise GitHubAPIError("A execução precisa ser push na branch main.")
    if run.get("path") != WORKFLOW_PATH:
        raise GitHubAPIError("Caminho do workflow ausente ou inesperado.")
    if run.get("status") != "completed" or run.get("conclusion") != "success":
        raise GitHubAPIError(
            f"Execução ainda não aprovada: status={run.get('status')!r}, "
            f"conclusion={run.get('conclusion')!r}."
        )

    actual_run_id = run.get("id")
    if not isinstance(actual_run_id, int) or isinstance(actual_run_id, bool) or actual_run_id <= 0:
        raise GitHubAPIError("ID da execução retornado é inválido.")

    base = f"{API_ROOT}/repos/{REPOSITORY}/actions/runs/{actual_run_id}"
    jobs = paginated_items(base + "/jobs", "jobs", token)
    artifacts = paginated_items(base + "/artifacts", "artifacts", token)

    bundle = {
        "schema_version": "1.0",
        "repository": REPOSITORY,
        "run": {
            "id": actual_run_id,
            "head_sha": run.get("head_sha"),
            "event": run.get("event"),
            "branch": run.get("head_branch"),
            "workflow_path": run.get("path"),
            "status": run.get("status"),
            "conclusion": run.get("conclusion"),
            "created_at": run.get("created_at"),
        },
        "jobs": [
            {"name": item.get("name"), "status": item.get("status"),
             "conclusion": item.get("conclusion")}
            for item in jobs if isinstance(item, dict)
        ],
        "artifacts": [
            {"name": item.get("name"), "id": item.get("id"),
             "expired": item.get("expired"),
             "digest": item.get("digest"),
             "workflow_run_id": (item.get("workflow_run") or {}).get("id")}
            for item in artifacts if isinstance(item, dict)
        ],
        "collection": {
            "source": "github-actions-rest-api",
            "run_html_url": run.get("html_url"),
            "jobs_collected": len(jobs),
            "artifacts_collected": len(artifacts),
        },
    }
    verification = verify_evidence(bundle)
    return bundle, verification


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selector = parser.add_mutually_exclusive_group(required=True)
    selector.add_argument("--commit", help="SHA completo do commit na branch main.")
    selector.add_argument("--run-id", type=int, help="ID da execução GitHub Actions.")
    parser.add_argument("--output", type=Path, default=Path("ci-evidence.json"))
    args = parser.parse_args()
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    try:
        bundle, verification = collect_evidence(
            commit=args.commit, run_id=args.run_id, token=token
        )
        rendered = json.dumps(bundle, ensure_ascii=False, indent=2) + "\n"
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
        print(json.dumps(verification, ensure_ascii=False, indent=2))
        print(f"Evidências coletadas em: {args.output}")
        return 0
    except (OSError, ValueError, GitHubAPIError) as exc:
        print(f"COLETA NÃO APROVADA: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
