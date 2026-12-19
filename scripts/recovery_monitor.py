#!/usr/bin/env python3
"""Monitor task-plan states and propose controlled recovery actions."""
import argparse
import json
import sys
from pathlib import Path

VALID={"planned","authorized","in_progress","completed","blocked","failed"}

def monitor(plan, observations=None):
    errors=[]
    if not isinstance(plan,dict) or plan.get("schema_version")!="1.0" or not isinstance(plan.get("tasks"),list):
        return {"status":"BLOCKED","errors":["Plano inválido."]}
    tasks=plan["tasks"]; by_id={}
    for i,t in enumerate(tasks):
        if not isinstance(t,dict) or not isinstance(t.get("id"),str) or not t["id"].strip() or t["id"] in by_id:
            errors.append(f"Tarefa {i}: objeto/ID inválido ou duplicado.");continue
        by_id[t["id"]]=t
        if t.get("state") not in VALID:errors.append(f"{t['id']}: estado inválido.")
        if not isinstance(t.get("depends_on",[]),list):errors.append(f"{t['id']}: dependências inválidas.")
    if errors:return {"status":"BLOCKED","errors":errors}
    for tid,t in by_id.items():
        for dep in t.get("depends_on",[]):
            if dep not in by_id:errors.append(f"{tid}: dependência inexistente {dep}.")
    if errors:return {"status":"BLOCKED","errors":errors}
    observations=observations or []
    if not isinstance(observations,list):return {"status":"BLOCKED","errors":["observations deve ser lista."]}
    obs_by={}
    for i,o in enumerate(observations):
        if not isinstance(o,dict) or not isinstance(o.get("task_id"),str) or not isinstance(o.get("reason"),str) or not o["reason"].strip():
            errors.append(f"Observação {i}: task_id e reason obrigatórios.");continue
        if o["task_id"] not in by_id:errors.append(f"Observação {i}: tarefa inexistente.")
        obs_by.setdefault(o["task_id"],[]).append(o)
    if errors:return {"status":"BLOCKED","errors":errors}
    impacted={}
    def descendants(tid):
        found=set();stack=[tid]
        while stack:
            cur=stack.pop()
            for child,task in by_id.items():
                if cur in task.get("depends_on",[]) and child not in found:
                    found.add(child);stack.append(child)
        return sorted(found)
    issues=[]; recommendations=[]
    for tid,t in by_id.items():
        state=t["state"]
        if state not in {"blocked","failed"}:continue
        affected=descendants(tid);impacted[tid]=affected
        related=obs_by.get(tid,[])
        reasons=[x["reason"] for x in related] or [t.get("last_reason","Motivo não documentado.")]
        issues.append({"task_id":tid,"state":state,"reasons":reasons,"dependent_tasks_affected":affected})
        recommendations.append({"recovery_id":"REC-"+tid,"task_id":tid,"trigger_state":state,
          "diagnostic_questions":["A causa foi identificada e registrada?","A dependência ou recurso externo continua indisponível?","A tarefa pode ser retomada sem duplicar efeitos?"],
          "options":[
            {"option":"retry_after_cause_resolved","description":"Retomar após corrigir a causa e verificar idempotência.","requires_human_approval":True},
            {"option":"revise_task_plan","description":"Replanejar escopo, critérios ou dependências.","requires_human_approval":True},
            {"option":"replace_or_cancel","description":"Substituir ou cancelar a tarefa e reavaliar dependentes.","requires_human_approval":True}
          ],"recommended_next_step":"Investigar a causa, registrar evidências e submeter uma opção à autorização humana.",
          "execution_performed":False})
    blocked_by=[]
    for tid,t in by_id.items():
        incomplete=[d for d in t.get("depends_on",[]) if by_id[d]["state"]!="completed"]
        if incomplete and t["state"] not in {"completed","failed","blocked"}:
            blocked_by.append({"task_id":tid,"waiting_for":incomplete})
    return {"schema_version":"1.0","status":"REVIEW_REQUIRED" if issues or blocked_by else "NO_FAILURES_DETECTED",
      "plan_id":plan.get("plan_id"),"summary":{"tasks":len(tasks),"completed":sum(t["state"]=="completed" for t in tasks),
      "in_progress":sum(t["state"]=="in_progress" for t in tasks),"blocked":sum(t["state"]=="blocked" for t in tasks),
      "failed":sum(t["state"]=="failed" for t in tasks),"issues":len(issues),"tasks_waiting_on_dependencies":len(blocked_by)},
      "issues":issues,"dependency_waits":blocked_by,"recovery_recommendations":recommendations,
      "governance":["Monitoramento é análise de estados registrados, não telemetria em tempo real.",
      "Causa não é inferida como fato sem evidência; observações são declarações fornecidas.",
      "Nenhuma tarefa é repetida, alterada, cancelada ou executada automaticamente.",
      "Toda recuperação exige revisão e autorização humana.","Este relatório não autentica eventos, fontes ou evidências."]}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan",nargs="?",default="architecture/execution_plan.example.json")
    p.add_argument("--state",help="Plano com estados/eventos registrados; se omitido, gera estado inicial.")
    p.add_argument("--observations")
    p.add_argument("--output")
    a=p.parse_args()
    try:
        if a.state:plan=json.loads(Path(a.state).read_text(encoding="utf-8"))
        else:
            from scripts.execution_planner import build_plan
            plan=build_plan(json.loads(Path(a.plan).read_text(encoding="utf-8")))
        observations=json.loads(Path(a.observations).read_text(encoding="utf-8")) if a.observations else []
        report=monitor(plan,observations)
        rendered=json.dumps(report,ensure_ascii=False,indent=2);print(rendered)
        if a.output:
            with Path(a.output).open("x",encoding="utf-8") as f:f.write(rendered+"\n")
        return 1 if report["status"]=="BLOCKED" else 0
    except (OSError,UnicodeError,json.JSONDecodeError) as exc:
        print(f"ERRO: {exc}",file=sys.stderr);return 2
if __name__=="__main__":sys.exit(main())
