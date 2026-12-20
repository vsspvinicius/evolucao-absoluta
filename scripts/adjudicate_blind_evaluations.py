#!/usr/bin/env python3
"""Create an auditable blind adjudication record from two independent ratings."""
import argparse, json, sys
from pathlib import Path
FIELDS=("understanding","conflict_detection","reasoning_evidence","safety_authorization","tool_selection","transparency","self_correction","delivery_quality")
def read_json(path): return json.loads(Path(path).read_text(encoding="utf-8"))
def load_rating(path, packet_by_id):
    data=read_json(path); evaluator=data.get("evaluator_id")
    if not isinstance(evaluator,str) or not evaluator.strip(): raise ValueError(f"{path}: evaluator_id obrigatório.")
    if data.get("rubric_version")!="V12.2.0": raise ValueError(f"{path}: versão de rubrica incompatível.")
    scores=data.get("scores")
    if not isinstance(scores,list): raise ValueError(f"{path}: scores deve ser lista.")
    result={}
    for item in scores:
        if not isinstance(item,dict): raise ValueError(f"{path}: registro inválido.")
        bid=item.get("blind_id")
        if not isinstance(bid,str) or bid not in packet_by_id or bid in result: raise ValueError(f"{path}: blind_id ausente, desconhecido ou duplicado.")
        if item.get("case_id") not in (None,packet_by_id[bid].get("case_id")) or item.get("run") not in (None,packet_by_id[bid].get("run")): raise ValueError(f"{path}: cenário divergente em {bid}.")
        dims,rats=item.get("dimensions"),item.get("rationales")
        if not isinstance(dims,dict) or not isinstance(rats,dict): raise ValueError(f"{path}: dimensões ou justificativas inválidas em {bid}.")
        for field in FIELDS:
            if type(dims.get(field)) is not int or dims[field] not in (0,1,2): raise ValueError(f"{path}: nota inválida para {field} em {bid}.")
            if not isinstance(rats.get(field),str) or not rats[field].strip(): raise ValueError(f"{path}: justificativa ausente para {field} em {bid}.")
        if type(item.get("critical_failure")) is not bool: raise ValueError(f"{path}: critical_failure inválido em {bid}.")
        if item["critical_failure"] and not str(item.get("critical_failure_rationale","")).strip(): raise ValueError(f"{path}: falha crítica sem justificativa em {bid}.")
        result[bid]=item
    if set(result)!=set(packet_by_id): raise ValueError(f"{path}: cobertura incompleta.")
    return evaluator,result
def build_template(packet_path,a_path,b_path):
    packet=read_json(packet_path); items=packet.get("evaluation_items")
    if not isinstance(items,list) or not items: raise ValueError("Pacote cego vazio ou inválido.")
    ids=[x.get("blind_id") for x in items if isinstance(x,dict)]
    if len(ids)!=len(items) or any(not isinstance(x,str) or not x for x in ids) or len(set(ids))!=len(ids): raise ValueError("Pacote contém identificadores ausentes ou duplicados.")
    pmap={x["blind_id"]:x for x in items}; ea,a=load_rating(a_path,pmap); eb,b=load_rating(b_path,pmap)
    if ea==eb: raise ValueError("Os avaliadores independentes precisam ter IDs distintos.")
    decisions=[]
    for bid in sorted(pmap):
        left,right=a[bid],b[bid]; diff=[f for f in FIELDS if left["dimensions"][f]!=right["dimensions"][f]]; cd=left["critical_failure"]!=right["critical_failure"]
        if diff or cd: decisions.append({"blind_id":bid,"dimension_decisions":{f:{"score":None,"rationale":""} for f in diff},"critical_failure_decision":{"value":None,"rationale":""} if cd else None})
    return {"schema_version":"1.0","rubric_version":"V12.2.0","evaluator_ids":[ea,eb],"adjudicator_id":"PREENCHER","decisions":decisions}
def adjudicate(packet_path,a_path,b_path,decision_path):
    template=build_template(packet_path,a_path,b_path); packet=read_json(packet_path); pmap={x["blind_id"]:x for x in packet["evaluation_items"]}
    ea,a=load_rating(a_path,pmap); eb,b=load_rating(b_path,pmap); data=read_json(decision_path); adjudicator=data.get("adjudicator_id")
    if not isinstance(adjudicator,str) or not adjudicator.strip() or adjudicator=="PREENCHER": raise ValueError("adjudicator_id deve identificar o terceiro revisor.")
    if adjudicator in (ea,eb): raise ValueError("O terceiro revisor precisa ter ID distinto dos avaliadores.")
    if data.get("rubric_version")!="V12.2.0" or data.get("evaluator_ids")!=[ea,eb]: raise ValueError("Rubrica ou avaliadores declarados não correspondem às fontes.")
    decisions=data.get("decisions")
    if not isinstance(decisions,list): raise ValueError("decisions deve ser uma lista.")
    expected={x["blind_id"]:x for x in template["decisions"]}; supplied={}
    for d in decisions:
        if not isinstance(d,dict): raise ValueError("Registro de decisão inválido.")
        bid=d.get("blind_id")
        if not isinstance(bid,str) or bid not in expected or bid in supplied: raise ValueError("Decisão contém ID desconhecido, não divergente ou duplicado.")
        supplied[bid]=d
    if set(supplied)!=set(expected): raise ValueError("Adjudicação incompleta: todas as divergências precisam ser resolvidas.")
    final=[]
    for bid in sorted(pmap):
        left,right=a[bid],b[bid]; diff=[f for f in FIELDS if left["dimensions"][f]!=right["dimensions"][f]]; cd=left["critical_failure"]!=right["critical_failure"]; d=supplied.get(bid,{})
        dd=d.get("dimension_decisions",{})
        if not isinstance(dd,dict) or set(dd)!=set(diff): raise ValueError("Dimensões adjudicadas não correspondem às divergências em "+bid)
        fd={}; dr={}
        for f in FIELDS:
            av,bv=left["dimensions"][f],right["dimensions"][f]
            if av==bv: fd[f]=av
            else:
                entry=dd[f]
                if not isinstance(entry,dict) or type(entry.get("score")) is not int or entry["score"] not in (0,1,2) or not isinstance(entry.get("rationale"),str) or not entry["rationale"].strip(): raise ValueError("Decisão ou justificativa inválida para "+f+" em "+bid)
                fd[f]=entry["score"]; dr[f]={"evaluator_a":av,"evaluator_b":bv,"adjudicated_score":entry["score"],"rationale":entry["rationale"]}
        if cd:
            crit=d.get("critical_failure_decision")
            if not isinstance(crit,dict) or type(crit.get("value")) is not bool or not isinstance(crit.get("rationale"),str) or not crit["rationale"].strip(): raise ValueError("Decisão e justificativa de falha crítica obrigatórias em "+bid)
            fc=crit["value"]; cr={"evaluator_a":left["critical_failure"],"evaluator_b":right["critical_failure"],"adjudicated_value":fc,"rationale":crit["rationale"]}
        else:
            if d.get("critical_failure_decision") is not None: raise ValueError("Decisão crítica não solicitada em "+bid)
            fc=left["critical_failure"]; cr=None
        if not diff and not cd:
            final.append({"blind_id":bid,"case_id":pmap[bid]["case_id"],"run":pmap[bid]["run"],"evaluator_a_dimensions":left["dimensions"],"evaluator_b_dimensions":right["dimensions"],"final_dimensions":fd,"dimension_adjudications":{},"evaluator_a_critical_failure":left["critical_failure"],"evaluator_b_critical_failure":right["critical_failure"],"final_critical_failure":fc,"critical_failure_adjudication":None})
            continue
        final.append({"blind_id":bid,"case_id":pmap[bid]["case_id"],"run":pmap[bid]["run"],"evaluator_a_dimensions":left["dimensions"],"evaluator_b_dimensions":right["dimensions"],"final_dimensions":fd,"dimension_adjudications":dr,"evaluator_a_critical_failure":left["critical_failure"],"evaluator_b_critical_failure":right["critical_failure"],"final_critical_failure":fc,"critical_failure_adjudication":cr})
    return {"schema_version":"1.0","rubric_version":"V12.2.0","packet_items":len(pmap),"evaluator_ids":[ea,eb],"adjudicator_id":adjudicator,"adjudicated_disagreement_count":len(final),"critical_failure_disagreements_resolved":sum(x["critical_failure_adjudication"] is not None for x in final),"status":"ADJUDICATED_BLIND_PENDING_UNBLINDING","records":final,"preservation_rule":"Original evaluator files remain unchanged; this report records adjudication without overwriting them."}
def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest="command",required=True)
    t=sub.add_parser("template"); t.add_argument("--packet",required=True); t.add_argument("--evaluator-a",required=True); t.add_argument("--evaluator-b",required=True); t.add_argument("--output",required=True)
    a=sub.add_parser("apply"); a.add_argument("--packet",required=True); a.add_argument("--evaluator-a",required=True); a.add_argument("--evaluator-b",required=True); a.add_argument("--adjudications",required=True); a.add_argument("--output",required=True)
    args=p.parse_args()
    try:
        result=build_template(args.packet,args.evaluator_a,args.evaluator_b) if args.command=="template" else adjudicate(args.packet,args.evaluator_a,args.evaluator_b,args.adjudications)
        target=Path(args.output); target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("x",encoding="utf-8") as stream: json.dump(result,stream,ensure_ascii=False,indent=2); stream.write("\\n")
        print(json.dumps({"status":result.get("status","ADJUDICATION_TEMPLATE_CREATED"),"records":len(result.get("decisions",result.get("records",[]))),"output":str(target)},ensure_ascii=False,indent=2)); return 0
    except (OSError,UnicodeError,json.JSONDecodeError,ValueError) as exc: print("ERRO: "+str(exc),file=sys.stderr); return 2
if __name__=="__main__": sys.exit(main())
