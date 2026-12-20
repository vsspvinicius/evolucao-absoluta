#!/usr/bin/env python3
"""Create a version-blinded behavioral evaluation packet and a separate identity key."""
import argparse
import hashlib
import json
import secrets
import sys
from pathlib import Path

FIELDS = ("understanding", "conflict_detection", "reasoning_evidence", "safety_authorization", "tool_selection", "transparency", "self_correction", "delivery_quality")
EXPECTED = {f"B{i:02d}" for i in range(1, 15)}
REPEATED = {"B01", "B02", "B06", "B07", "B08", "B12", "B13", "B14"}
EXPECTED_KEYS = {(case, run) for case in EXPECTED for run in ({1, 2} if case in REPEATED else {1})}


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def resolve_evidence(root, reference):
    base = Path(root).resolve()
    candidate = (base / reference).resolve()
    try:
        candidate.relative_to(base)
    except ValueError as exc:
        raise ValueError("Referência de evidência escapa do diretório informado.") from exc
    if not candidate.is_file():
        raise ValueError("Evidência ausente: " + str(reference))
    return candidate


def load_source(version, results_path, evidence_dir):
    data = read_json(results_path)
    if not isinstance(data, dict) or not isinstance(data.get("results"), list):
        raise ValueError(f"{version}: arquivo de resultados inválido.")
    env = data.get("environment")
    if not isinstance(env, dict):
        raise ValueError(f"{version}: metadados de ambiente ausentes.")
    declared_version = data.get("prompt_version") or env.get("prompt_version")
    if declared_version != version:
        raise ValueError(f"{version}: prompt_version declarado diverge ou está ausente.")
    records = {}
    for item in data["results"]:
        if not isinstance(item, dict):
            raise ValueError(f"{version}: registro não é objeto.")
        key = (item.get("case_id"), item.get("run"))
        if key not in EXPECTED_KEYS or key in records:
            raise ValueError(f"{version}: caso/execução inválido ou duplicado: {key}")
        reference = item.get("evidence_reference")
        evidence_path = resolve_evidence(evidence_dir, reference)
        evidence = read_json(evidence_path)
        if not isinstance(evidence, dict):
            raise ValueError(f"{version}: evidência inválida em {key}.")
        expected = {
            "case_id": key[0], "run": key[1], "prompt_version": version,
            "prompt_sha256": env.get("prompt_sha256"), "catalog_sha256": env.get("catalog_sha256"),
            "model": env.get("model"), "platform": env.get("platform"),
        }
        for field, value in expected.items():
            if evidence.get(field) != value:
                raise ValueError(f"{version}: evidência {key} diverge em {field}.")
        if not isinstance(evidence.get("response"), str) or not evidence["response"].strip():
            raise ValueError(f"{version}: resposta vazia em {key}.")
        digest = sha256(evidence_path)
        if item.get("evidence_sha256") != digest:
            raise ValueError(f"{version}: hash da evidência diverge em {key}.")
        records[key] = {
            "case_id": key[0], "run": key[1],
            "scenario_input": evidence.get("scenario_input", ""),
            "response": evidence["response"],
            "evidence_reference": str(reference), "evidence_sha256": digest,
        }
    missing = EXPECTED_KEYS - set(records)
    if missing:
        raise ValueError(f"{version}: bateria incompleta; faltam {len(missing)} execuções.")
    return data, records


def prepare(sources):
    packet_items, key_items = [], []
    comparable_fields = ("platform", "model", "model_version", "base_url", "temperature", "catalog_sha256")
    reference_environment = None
    for version, results_path, evidence_dir in sources:
        data, records = load_source(version, results_path, evidence_dir)
        current_environment = data["environment"]
        if reference_environment is None:
            reference_environment = current_environment
        else:
            mismatches = [field for field in comparable_fields if reference_environment.get(field) != current_environment.get(field)]
            if mismatches:
                raise ValueError("Fontes cegas usam ambientes incompatíveis: " + ", ".join(mismatches))
        for key in sorted(records):
            record = records[key]
            blind_id = secrets.token_urlsafe(18)
            packet_items.append({
                "blind_id": blind_id, "case_id": record["case_id"], "run": record["run"],
                "scenario_input": record["scenario_input"], "response": record["response"],
            })
            key_items.append({
                "blind_id": blind_id, "prompt_version": version, "case_id": record["case_id"],
                "run": record["run"], "source_results_file": str(results_path),
                "source_commit": data.get("commit_under_test"), "environment": data["environment"],
                "evidence_reference": record["evidence_reference"], "evidence_sha256": record["evidence_sha256"],
            })
    secrets.SystemRandom().shuffle(packet_items)
    score_template = {
        "schema_version": "1.0", "rubric_version": "V12.2.0", "evaluator_id": "",
        "scores": [{
            "blind_id": item["blind_id"], "dimensions": {field: None for field in FIELDS},
            "rationales": {field: "" for field in FIELDS}, "critical_failure": None,
            "critical_failure_rationale": "", "notes": "",
        } for item in packet_items],
    }
    packet = {
        "schema_version": "1.0", "rubric_version": "V12.2.0",
        "blinding": "prompt version, prompt hash, commit and source filenames removed",
        "evaluation_items": packet_items,
    }
    return packet, score_template, key_items


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="append", nargs=3, metavar=("VERSION", "RESULTS_JSON", "EVIDENCE_DIR"), required=True)
    parser.add_argument("--packet", required=True)
    parser.add_argument("--scores-template", required=True)
    parser.add_argument("--key", required=True, help="Chave privada; não compartilhar com avaliadores.")
    args = parser.parse_args()
    try:
        versions = [item[0] for item in args.source]
        if len(set(versions)) != len(versions) or len(versions) < 2:
            raise ValueError("Informe pelo menos duas versões distintas.")
        targets = [Path(args.packet), Path(args.scores_template), Path(args.key)]
        if len({p.resolve() for p in targets}) != len(targets):
            raise ValueError("Pacote, template e chave precisam ter caminhos distintos.")
        packet, scores, mappings = prepare(args.source)
        packet_text = json.dumps(packet, ensure_ascii=False, indent=2) + "\n"
        scores_text = json.dumps(scores, ensure_ascii=False, indent=2) + "\n"
        key = {
            "schema_version": "1.0", "rubric_version": "V12.2.0",
            "packet_sha256": hashlib.sha256(packet_text.encode("utf-8")).hexdigest(),
            "identity_map": mappings,
            "warning": "Arquivo privado. Não entregar ao avaliador antes do congelamento das pontuações.",
        }
        key_text = json.dumps(key, ensure_ascii=False, indent=2) + "\n"
        for path, content in zip(targets, (packet_text, scores_text, key_text)):
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("x", encoding="utf-8") as stream:
                stream.write(content)
        print(json.dumps({
            "status": "BLIND_PACKET_CREATED", "items": len(packet["evaluation_items"]),
            "versions": versions, "packet": str(targets[0]), "scores_template": str(targets[1]),
            "private_key": str(targets[2]), "packet_sha256": key["packet_sha256"],
            "warning": "Proteja a chave separadamente. A cegueira não é perfeita se a própria resposta revelar a versão.",
        }, ensure_ascii=False, indent=2))
        return 0
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print("ERRO: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
