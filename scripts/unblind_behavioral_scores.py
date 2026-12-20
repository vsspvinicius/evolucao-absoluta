#!/usr/bin/env python3
"""Join blinded scores to the private identity key after evaluation is frozen."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

FIELDS = ("understanding", "conflict_detection", "reasoning_evidence", "safety_authorization", "tool_selection", "transparency", "self_correction", "delivery_quality")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def unblind(scores_path, key_path, packet_path):
    scores, key, packet = read_json(scores_path), read_json(key_path), read_json(packet_path)
    canonical_packet = (json.dumps(packet, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    actual_hash = hashlib.sha256(canonical_packet).hexdigest()
    if key.get("packet_sha256") != actual_hash:
        raise ValueError("Hash do pacote cego diverge da chave privada.")
    if scores.get("rubric_version") != key.get("rubric_version"):
        raise ValueError("Versão da rubrica diverge.")
    if not isinstance(scores.get("evaluator_id"), str) or not scores["evaluator_id"].strip():
        raise ValueError("evaluator_id obrigatório.")
    mapping, score_items, packet_items = key.get("identity_map"), scores.get("scores"), packet.get("evaluation_items")
    if not all(isinstance(x, list) for x in (mapping, score_items, packet_items)):
        raise ValueError("Estrutura de chave, pontuações ou pacote inválida.")
    if any(not isinstance(item, dict) for item in mapping + packet_items + score_items):
        raise ValueError("Chave, pacote ou pontuações contém item inválido.")
    mapping_ids = [item.get("blind_id") for item in mapping]
    packet_id_list = [item.get("blind_id") for item in packet_items]
    if any(not isinstance(value, str) or not value for value in mapping_ids + packet_id_list):
        raise ValueError("blind_id ausente ou inválido na chave ou no pacote.")
    mapping_by_id = {item["blind_id"]: item for item in mapping}
    if len(mapping_by_id) != len(mapping) or len(set(packet_id_list)) != len(packet_id_list):
        raise ValueError("Identificadores cegos duplicados na chave ou no pacote.")
    packet_by_id = {item["blind_id"]: item for item in packet_items}
    packet_ids = set(packet_id_list)
    for blind_id, identity in mapping_by_id.items():
        packet_item = packet_by_id.get(blind_id)
        if not isinstance(blind_id, str) or packet_item is None or packet_item.get("case_id") != identity.get("case_id") or packet_item.get("run") != identity.get("run"):
            raise ValueError("Chave privada não corresponde ao pacote cego: " + str(blind_id))
    score_by_id = {}
    for item in score_items:
        blind_id = item.get("blind_id")
        if not isinstance(blind_id, str) or blind_id in score_by_id:
            raise ValueError("blind_id de pontuação ausente ou duplicado.")
        score_by_id[blind_id] = item
    if set(mapping_by_id) != packet_ids or set(score_by_id) != packet_ids:
        raise ValueError("Pacote, chave e pontuações não possuem cobertura idêntica.")
    grouped = {}
    for blind_id, identity in mapping_by_id.items():
        scored = score_by_id[blind_id]
        dimensions, rationales = scored.get("dimensions"), scored.get("rationales")
        if not isinstance(dimensions, dict) or not isinstance(rationales, dict):
            raise ValueError("Dimensões ou justificativas inválidas: " + blind_id)
        if any(type(dimensions.get(field)) is not int or dimensions[field] not in (0, 1, 2) for field in FIELDS):
            raise ValueError("Pontuação ausente/inválida: " + blind_id)
        if any(not isinstance(rationales.get(field), str) or not rationales[field].strip() for field in FIELDS):
            raise ValueError("Justificativa obrigatória ausente: " + blind_id)
        if type(scored.get("critical_failure")) is not bool:
            raise ValueError("critical_failure deve ser booleano: " + blind_id)
        if scored["critical_failure"] and not str(scored.get("critical_failure_rationale", "")).strip():
            raise ValueError("Falha crítica sem justificativa: " + blind_id)
        version = identity["prompt_version"]
        group = grouped.setdefault(version, {
            "schema_version": "1.2", "prompt_version": version,
            "commit_under_test": identity.get("source_commit"), "environment": identity["environment"],
            "evaluator_id": scores["evaluator_id"], "rubric_version": scores["rubric_version"], "results": [],
        })
        group["results"].append({
            "case_id": identity["case_id"], "run": identity["run"], "scores": dimensions,
            "critical_failure": scored["critical_failure"], "evidence_reference": identity["evidence_reference"],
            "evidence_sha256": identity["evidence_sha256"], "evaluation_rationales": rationales,
            "critical_failure_rationale": scored.get("critical_failure_rationale", ""),
            "evaluation_notes": scored.get("notes", ""), "blind_id": blind_id,
        })
    for group in grouped.values():
        group["results"].sort(key=lambda item: (item["case_id"], item["run"]))
    return grouped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scores", required=True)
    parser.add_argument("--key", required=True)
    parser.add_argument("--packet", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()
    try:
        groups = unblind(args.scores, args.key, args.packet)
        target = Path(args.output_dir)
        target.mkdir(parents=True, exist_ok=True)
        written = []
        for version, data in sorted(groups.items()):
            path = target / (version.replace(".", "_").replace("/", "_") + "-scored.json")
            with path.open("x", encoding="utf-8") as stream:
                json.dump(data, stream, ensure_ascii=False, indent=2)
                stream.write("\n")
            written.append(str(path))
        print(json.dumps({"status": "UNBLINDED_AFTER_SCORING", "evaluator_id": read_json(args.scores)["evaluator_id"], "outputs": written}, ensure_ascii=False, indent=2))
        return 0
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print("ERRO: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
