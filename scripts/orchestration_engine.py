#!/usr/bin/env python3
"""Coordinate diagnostic, decision, outcome, planning and monitoring engines."""
import argparse, json, sys
from pathlib import Path
from scripts.pipeline_engine import run_pipeline
from scripts.execution_planner import build_plan
from scripts.recovery_monitor import monitor
from scripts.security_policy import decide as decide_tool_request

def orchestrate(mission, opportunity_data, inventory, outcome_data, execution_plan_data=None, execution_state=None, observations=None, tool_requests=None):
    if not isinstance(mission,dict) or not isinstance(mission.get("mission_id"),str) or not mission["mission_id"].strip() or not isinstance(mission.get("objective"),str) or not mission["objective"].strip():
        return {"schema_version":"1.0","status":"BLOCKED","stage":"mission_contract","errors":["mission_id e objective são obrigatórios."]}
    if not isinstance(mission.get("constraints",[]),list) or not isinstance(mission.get("success_criteria",[]),list):
        return {"schema_version":"1.0","status":"BLOCKED","stage":"mission_contract","errors":["constraints e success_criteria devem ser listas."]}
    if tool_requests is None:
        tool_requests=[]
    if not isinstance(tool_requests,list):
        return {"schema_version":"1.0","mission_id":mission["mission_id"],"status":"BLOCKED","stage":"tool_security_gate","errors":["tool_requests deve ser uma lista."]}
    tool_gate_reports=[]
    for index, request in enumerate(tool_requests):
        try:
            decision=decide_tool_request(request)
            tool_gate_reports.append({"index":index,**decision})
        except (TypeError,ValueError) as exc:
            tool_gate_reports.append({"index":index,"decision":"BLOCKED","reason":str(exc),"execution_performed":False})
    if any(item["decision"]=="BLOCKED" for item in tool_gate_reports):
        return {"schema_version":"1.0","mission_id":mission["mission_id"],"objective":mission["objective"],"status":"BLOCKED","stage":"tool_security_gate","tool_gate_reports":tool_gate_reports,"execution_plan":None,"monitoring":None,"decision_boundary":{"tasks_were_executed":False},"governance":["Solicitação de ferramenta bloqueada antes do planejamento."]}
    pipeline=run_pipeline(opportunity_data,inventory,outcome_data)
    stages=[{"name":"mission_contract","status":"completed"},{"name":"diagnosis_decision_outcomes","status":pipeline.get("status","UNKNOWN")}]
    if pipeline.get("status")=="BLOCKED":
        return {"schema_version":"1.0","mission_id":mission["mission_id"],"objective":mission["objective"],"status":"BLOCKED","stages":stages,"pipeline":pipeline,"execution_plan":None,"monitoring":None,"governance":["Etapas seguintes não foram processadas após bloqueio."]}
    plan=None; monitoring_report=None
    if execution_state is not None:
        monitoring_report=monitor(execution_state,observations)
        stages.append({"name":"execution_monitoring","status":monitoring_report.get("status","UNKNOWN")})
    elif execution_plan_data is not None:
        plan=build_plan(execution_plan_data)
        stages.append({"name":"execution_planning","status":plan.get("status","UNKNOWN")})
        if plan.get("status")!="BLOCKED":
            monitoring_report=monitor(plan,observations)
            stages.append({"name":"initial_state_monitoring","status":monitoring_report.get("status","UNKNOWN")})
    status="REVIEW_REQUIRED" if pipeline.get("status")=="REVIEW_REQUIRED" or (monitoring_report and monitoring_report.get("status")=="REVIEW_REQUIRED") or any(item["decision"]=="REQUIRES_APPROVAL" for item in tool_gate_reports) else "READY_FOR_HUMAN_REVIEW"
    if plan and plan.get("status")=="BLOCKED":status="REVIEW_REQUIRED"
    return {"schema_version":"1.0","mission_id":mission["mission_id"],"objective":mission["objective"],"status":status,"stages":stages,"pipeline":pipeline,"execution_plan":plan,"monitoring":monitoring_report,
      "tool_gate_reports":tool_gate_reports,"decision_boundary":{"selected_proposals_are_authorized":False,"tasks_were_executed":False,"authorization_required_for_external_actions":True,"tool_requests_executed":False},
      "governance":["Coordena funções determinísticas existentes; não é agente autônomo geral.","Seleção não concede autorização de execução.","Planos e estados são analisados; tarefas externas não são executadas.","Estados e evidências não são autenticados pelo núcleo.","Etapa bloqueada impede alegações de sucesso global.","Revisão humana é necessária antes de qualquer ação externa."]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mission",default="architecture/mission.example.json")
    p.add_argument("--opportunities",default="architecture/opportunity_diagnostic.example.json")
    p.add_argument("--inventory",default="architecture/capability_map.json")
    p.add_argument("--outcomes",default="architecture/outcome_records.example.json")
    p.add_argument("--execution-plan",default="architecture/execution_plan.example.json")
    p.add_argument("--execution-state");p.add_argument("--observations");p.add_argument("--output")
    a=p.parse_args()
    try:
        mission=json.loads(Path(a.mission).read_text(encoding="utf-8"))
        opp,inv,out=[json.loads(Path(x).read_text(encoding="utf-8")) for x in (a.opportunities,a.inventory,a.outcomes)]
        plan=json.loads(Path(a.execution_plan).read_text(encoding="utf-8")) if a.execution_plan and not a.execution_state else None
        state=json.loads(Path(a.execution_state).read_text(encoding="utf-8")) if a.execution_state else None
        obs=json.loads(Path(a.observations).read_text(encoding="utf-8")) if a.observations else []
        report=orchestrate(mission,opp,inv,out,plan,state,obs)
        rendered=json.dumps(report,ensure_ascii=False,indent=2);print(rendered)
        if a.output:
            with Path(a.output).open("x",encoding="utf-8") as f:f.write(rendered+"\n")
        return 1 if report["status"]=="BLOCKED" else 0
    except (OSError,UnicodeError,json.JSONDecodeError) as exc:
        print(f"ERRO: {exc}",file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
