#!/usr/bin/env python3
"""Register and compare expected versus observed outcomes without causal claims."""
import argparse
import json
import math
import sys
from pathlib import Path

SCHEMA_VERSION = "1.0"
STATUSES = {"planned", "observed", "confirmed", "disputed", "invalidated"}
EVIDENCE_LEVELS = {"none", "reported", "documented", "independently_verified"}

def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)

def evaluate(data):
    errors, warnings, results = [], [], []
    if not isinstance(data, dict) or data.get("schema_version") != SCHEMA_VERSION:
        return {"status":"BLOCKED","errors":["Schema inválido; esperado 1.0."],"warnings":[],"results":[]}
    records = data.get("records")
    if not isinstance(records, list) or len(records) > 500:
        return {"status":"BLOCKED","errors":["records deve ser uma lista com até 500 registros."],"warnings":[],"results":[]}
    seen = set()
    for i, rec in enumerate(records):
        if not isinstance(rec, dict):
            errors.append(f"Registro {i}: deve ser objeto."); continue
        rid = rec.get("record_id")
        if not isinstance(rid,str) or not rid.strip() or rid in seen:
            errors.append(f"Registro {i}: record_id inválido ou duplicado."); continue
        seen.add(rid)
        for field in ("proposal_id","metric","unit","measurement_window","status"):
            if not isinstance(rec.get(field),str) or not rec[field].strip():
                errors.append(f"{rid}: {field} obrigatório.")
        status = rec.get("status")
        if status not in STATUSES:
            errors.append(f"{rid}: status inválido.")
        level = rec.get("evidence_level","none")
        if level not in EVIDENCE_LEVELS:
            errors.append(f"{rid}: evidence_level inválido.")
        confidence = rec.get("confidence")
        if not isinstance(confidence,int) or isinstance(confidence,bool) or not 1 <= confidence <= 5:
            errors.append(f"{rid}: confidence deve ser inteiro de 1 a 5.")
        baseline = rec.get("baseline")
        expected = rec.get("expected_value")
        observed = rec.get("observed_value")
        for name,value in (("baseline",baseline),("expected_value",expected)):
            if value is not None and not _number(value):
                errors.append(f"{rid}: {name} deve ser número finito ou null.")
        if observed is not None and not _number(observed):
            errors.append(f"{rid}: observed_value deve ser número finito ou null.")
        source = rec.get("evidence_source")
        if status in {"observed","confirmed","disputed"} and (not isinstance(source,str) or not source.strip()):
            errors.append(f"{rid}: status {status} exige evidence_source.")
        if status == "confirmed" and level not in {"documented","independently_verified"}:
            errors.append(f"{rid}: confirmed exige evidência documentada ou verificação independente.")
        if status in {"observed","confirmed","disputed"} and observed is None:
            errors.append(f"{rid}: status {status} exige observed_value.")
        if status == "planned" and observed is not None:
            warnings.append(f"{rid}: registro planejado já contém observed_value; revisar status.")
        delta = percent = None
        if _number(observed) and _number(expected):
            delta = round(observed - expected, 8)
            if expected != 0:
                percent = round((observed - expected) / abs(expected) * 100, 4)
        if status == "planned":
            interpretation = "Ainda não medido; nenhuma conclusão sobre resultado."
        elif observed is None:
            interpretation = "Resultado ausente; medição insuficiente."
        elif expected is None:
            interpretation = "Resultado observado sem previsão numérica comparável."
        elif rec.get("unit") and rec.get("expected_unit",rec.get("unit")) != rec.get("unit"):
            interpretation = "Unidades incompatíveis; comparação bloqueada."
            delta = percent = None
        else:
            interpretation = "Desvio calculado; não demonstra causalidade nem sucesso global."
        if rec.get("side_effects"):
            warnings.append(f"{rid}: efeitos colaterais registrados; avaliar separadamente.")
        if not rec.get("baseline_note"):
            warnings.append(f"{rid}: baseline sem descrição contextual.")
        results.append({
            "record_id":rid,"proposal_id":rec.get("proposal_id"),"metric":rec.get("metric"),
            "status":status,"baseline":baseline,"expected_value":expected,"observed_value":observed,
            "delta_observed_minus_expected":delta,"deviation_percent":percent,
            "confidence":confidence,"evidence_level":level,"interpretation":interpretation
        })
    if errors:
        return {"schema_version":SCHEMA_VERSION,"status":"BLOCKED","errors":errors,"warnings":warnings,"results":[]}
    measured = sum(1 for r in results if r["status"] in {"observed","confirmed","disputed"})
    return {
        "schema_version":SCHEMA_VERSION,
        "status":"REVIEW_REQUIRED" if warnings or any(r["status"] in {"disputed","invalidated"} for r in results) else "READY_FOR_HUMAN_REVIEW",
        "summary":{"records":len(results),"measured":measured,"planned":sum(1 for r in results if r["status"]=="planned")},
        "results":results,"warnings":warnings,"errors":[],
        "limitations":[
            "O motor valida registros e calcula desvios; não coleta métricas nem verifica fontes.",
            "Diferença entre previsto e observado não prova que a proposta causou o resultado.",
            "Comparações exigem mesma métrica, unidade e janela de medição; baseline ausente limita interpretação.",
            "Confirmação é uma classificação humana apoiada por evidência documentada, não autenticação criptográfica.",
            "Efeitos colaterais e custo de oportunidade precisam de avaliação explícita.",
            "Nenhum peso do motor de decisão é alterado automaticamente."
        ]
    }

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",nargs="?",default="architecture/outcome_records.example.json")
    parser.add_argument("--output")
    args=parser.parse_args()
    try:
        report=evaluate(json.loads(Path(args.input).read_text(encoding="utf-8")))
        rendered=json.dumps(report,ensure_ascii=False,indent=2)
        print(rendered)
        if args.output:
            with Path(args.output).open("x",encoding="utf-8") as f: f.write(rendered+"\n")
        return 1 if report["status"]=="BLOCKED" else 0
    except (OSError,UnicodeError,json.JSONDecodeError) as exc:
        print(f"ERRO: {exc}",file=sys.stderr); return 2

if __name__=="__main__":
    sys.exit(main())
