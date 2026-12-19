#!/usr/bin/env python3
"""Run the opportunity, decision and outcome engines as one auditable pipeline."""
import argparse
import json
import sys
from pathlib import Path

from scripts.opportunity_engine import diagnose
from scripts.decision_engine import evaluate as decide
from scripts.outcome_engine import evaluate as evaluate_outcomes

def run_pipeline(opportunity_data, inventory, outcome_data):
    diagnosis = diagnose(opportunity_data, inventory)
    if diagnosis.get("status") == "BLOCKED":
        return {"status":"BLOCKED","stage":"opportunity_diagnosis","diagnosis":diagnosis,"errors":diagnosis.get("errors",[])}
    decision = decide(diagnosis["decision_engine_input"])
    if decision.get("status") == "BLOCKED":
        return {"status":"BLOCKED","stage":"decision_selection","diagnosis":diagnosis,"decision":decision,"errors":decision.get("errors",[])}
    outcomes = evaluate_outcomes(outcome_data)
    if outcomes.get("status") == "BLOCKED":
        return {"status":"BLOCKED","stage":"outcome_analysis","diagnosis":diagnosis,"decision":decision,"outcomes":outcomes,"errors":outcomes.get("errors",[])}
    known = {p["id"] for p in diagnosis["opportunities"]}
    warnings = []
    for result in outcomes.get("results", []):
        if result.get("proposal_id") not in known:
            warnings.append("Resultado " + str(result.get("record_id")) + " referencia proposta ausente nesta execução: " + str(result.get("proposal_id")))
    selected = {p["id"] for p in decision.get("portfolio",{}).get("selected",[])}
    for result in outcomes.get("results", []):
        if result.get("proposal_id") in known and result.get("proposal_id") not in selected:
            warnings.append("Resultado " + str(result.get("record_id")) + " refere proposta não selecionada neste portfólio; confirmar se é histórico ou entrada indevida.")
    warnings.extend(diagnosis.get("warnings",[]))
    warnings.extend(decision.get("warnings",[]))
    warnings.extend(outcomes.get("warnings",[]))
    return {
        "schema_version":"1.0",
        "status":"REVIEW_REQUIRED" if warnings or decision.get("status") != "READY_FOR_HUMAN_DECISION" else "READY_FOR_HUMAN_REVIEW",
        "pipeline":["opportunity_diagnosis","decision_selection","outcome_analysis"],
        "diagnosis":diagnosis,
        "decision":decision,
        "outcomes":outcomes,
        "cross_references":{"known_proposal_ids":sorted(known),"selected_proposal_ids":sorted(selected)},
        "warnings":warnings,
        "governance":["Seleção não autoriza execução.","Resultados observados não provam causalidade.","Revisão humana obrigatória antes de agir ou alterar pesos."]
    }

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--opportunities",default="architecture/opportunity_diagnostic.example.json")
    parser.add_argument("--inventory",default="architecture/capability_map.json")
    parser.add_argument("--outcomes",default="architecture/outcome_records.example.json")
    parser.add_argument("--output")
    args=parser.parse_args()
    try:
        data=[json.loads(Path(p).read_text(encoding="utf-8")) for p in (args.opportunities,args.inventory,args.outcomes)]
        report=run_pipeline(*data)
        rendered=json.dumps(report,ensure_ascii=False,indent=2)
        print(rendered)
        if args.output:
            with Path(args.output).open("x",encoding="utf-8") as stream: stream.write(rendered+"\n")
        return 1 if report["status"]=="BLOCKED" else 0
    except (OSError,UnicodeError,json.JSONDecodeError) as exc:
        print(f"ERRO: {exc}",file=sys.stderr); return 2

if __name__=="__main__":
    sys.exit(main())
