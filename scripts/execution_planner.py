#!/usr/bin/env python3
"""Build dependency-aware execution plans and validate human-recorded task events."""
import argparse
import json
import sys
from pathlib import Path

TASK_STATES={"planned","authorized","in_progress","completed","blocked","failed"}
EVENTS={"authorize","start","complete","block","fail"}

def build_plan(data):
    errors=[]
    if not isinstance(data,dict) or data.get("schema_version")!="1.0":
        return {"status":"BLOCKED","errors":["Schema inválido; esperado 1.0."]}
    tasks=data.get("tasks")
    if not isinstance(tasks,list) or not tasks or len(tasks)>200:
        return {"status":"BLOCKED","errors":["tasks deve conter de 1 a 200 tarefas."]}
    by_id={}
    for i,t in enumerate(tasks):
        if not isinstance(t,dict):
            errors.append(f"Tarefa {i} deve ser objeto."); continue
        tid=t.get("id")
        if not isinstance(tid,str) or not tid.strip() or tid in by_id:
            errors.append(f"Tarefa {i}: ID inválido ou duplicado."); continue
        by_id[tid]=t
        for field in ("title","description","proposal_id","acceptance_criteria"):
            if not isinstance(t.get(field),str) or not t[field].strip():
                errors.append(f"{tid}: {field} obrigatório.")
        deps=t.get("depends_on",[])
        if not isinstance(deps,list) or any(not isinstance(x,str) for x in deps):
            errors.append(f"{tid}: depends_on deve ser lista de IDs.")
        if not isinstance(t.get("requires_authorization"),bool):
            errors.append(f"{tid}: requires_authorization deve ser booleano.")
        if t.get("risk_level","normal") not in {"low","normal","high","critical"}:
            errors.append(f"{tid}: risk_level inválido.")
        elif t.get("risk_level","normal") in {"high","critical"} and t.get("requires_authorization") is not True:
            errors.append(f"{tid}: risco alto/crítico exige autorização explícita.")
    if errors:return {"status":"BLOCKED","errors":errors}
    for tid,t in by_id.items():
        for dep in t.get("depends_on",[]):
            if dep not in by_id: errors.append(f"{tid}: dependência inexistente {dep}.")
            if dep==tid: errors.append(f"{tid}: dependência de si mesma.")
    if errors:return {"status":"BLOCKED","errors":errors}
    order=[]; active=[]; done=set(); cycles=[]
    def visit(tid):
        if tid in active:
            cycles.append(active[active.index(tid):]+[tid]); return
        if tid in done:return
        active.append(tid)
        for dep in by_id[tid].get("depends_on",[]):visit(dep)
        active.pop();done.add(tid);order.append(tid)
    for tid in by_id:visit(tid)
    if cycles:return {"status":"BLOCKED","errors":["Ciclo: "+" -> ".join(c) for c in cycles]}
    planned=[]
    for tid in order:
        t=by_id[tid]
        planned.append({"id":tid,"title":t["title"],"description":t["description"],
          "proposal_id":t["proposal_id"],"depends_on":t.get("depends_on",[]),
          "acceptance_criteria":t["acceptance_criteria"],
          "requires_authorization":t["requires_authorization"],
          "risk_level":t.get("risk_level","normal"),"state":"planned",
          "authorization":None,"execution_evidence":None})
    return {"schema_version":"1.0","status":"READY_FOR_HUMAN_REVIEW","plan_id":data.get("plan_id","PLAN-001"),
      "source_decision_id":data.get("source_decision_id"),"tasks":planned,"execution_events":[],
      "execution_claim":"Nenhuma tarefa foi executada por este planejador.",
      "execution_order":order,"warnings":["Plano é uma proposta; requer revisão e autorização conforme a tarefa."]}

def apply_events(plan,events):
    if not isinstance(plan,dict) or plan.get("schema_version")!="1.0" or not isinstance(plan.get("tasks"),list):
        return {"status":"BLOCKED","errors":["Plano inválido."]}
    if not isinstance(events,list):return {"status":"BLOCKED","errors":["events deve ser lista."]}
    out=json.loads(json.dumps(plan)); by_id={t["id"]:t for t in out["tasks"]}; errors=[]
    for i,event in enumerate(events):
        if not isinstance(event,dict):errors.append(f"Evento {i} inválido.");continue
        tid=event.get("task_id"); action=event.get("action"); task=by_id.get(tid)
        if task is None:errors.append(f"Evento {i}: tarefa inexistente {tid}.");continue
        if action not in EVENTS:errors.append(f"{tid}: ação inválida.");continue
        deps=[by_id[d]["state"] for d in task["depends_on"]]
        if action=="authorize":
            if task["state"] not in {"planned","blocked"}:errors.append(f"{tid}: autorização fora de estado permitido.");continue
            if event.get("approved") is not True or not isinstance(event.get("approver"),str) or not event["approver"].strip() or not isinstance(event.get("scope"),str) or not event["scope"].strip():
                errors.append(f"{tid}: autorização exige approved=true, approver e scope.");continue
            task["authorization"]={"approver":event["approver"],"scope":event["scope"],"event_id":event.get("event_id")}
            task["state"]="authorized"
        elif action=="start":
            if task["state"] not in {"planned","authorized"}:errors.append(f"{tid}: não pode iniciar no estado {task['state']}.");continue
            if any(s!="completed" for s in deps):errors.append(f"{tid}: dependências ainda não concluídas.");continue
            if task["requires_authorization"] and task["authorization"] is None:errors.append(f"{tid}: autorização explícita obrigatória.");continue
            task["state"]="in_progress"
        elif action=="complete":
            if task["state"]!="in_progress":errors.append(f"{tid}: conclusão exige in_progress.");continue
            evidence=event.get("evidence")
            if not isinstance(evidence,str) or not evidence.strip():errors.append(f"{tid}: conclusão exige referência de evidência.");continue
            task["execution_evidence"]={"reference":evidence,"recorded_by":event.get("recorded_by")}
            task["state"]="completed"
        elif action in {"block","fail"}:
            if task["state"] not in {"planned","authorized","in_progress"}:errors.append(f"{tid}: não pode registrar {action} no estado {task['state']}.");continue
            reason=event.get("reason")
            if not isinstance(reason,str) or not reason.strip():errors.append(f"{tid}: {action} exige reason.");continue
            task["state"]="blocked" if action=="block" else "failed"
            task["last_reason"]=reason
        out["execution_events"].append(event)
    if errors:return {"status":"BLOCKED","errors":errors,"plan":json.loads(json.dumps(plan)),"applied_events":0}
    out["status"]="COMPLETED" if all(t["state"]=="completed" for t in out["tasks"]) else "IN_PROGRESS" if any(t["state"]=="in_progress" for t in out["tasks"]) else "REVIEW_REQUIRED"
    out["execution_claim"]="Estados refletem eventos registrados; evidências e autorizações não foram autenticadas pelo motor."
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",nargs="?",default="architecture/execution_plan.example.json")
    p.add_argument("--events")
    p.add_argument("--output")
    a=p.parse_args()
    try:
        data=json.loads(Path(a.input).read_text(encoding="utf-8"))
        result=build_plan(data)
        if a.events and result.get("status")!="BLOCKED":
            result=apply_events(result,json.loads(Path(a.events).read_text(encoding="utf-8")))
        rendered=json.dumps(result,ensure_ascii=False,indent=2);print(rendered)
        if a.output:
            with Path(a.output).open("x",encoding="utf-8") as f:f.write(rendered+"\n")
        return 1 if result.get("status")=="BLOCKED" else 0
    except (OSError,UnicodeError,json.JSONDecodeError) as exc:
        print(f"ERRO: {exc}",file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
