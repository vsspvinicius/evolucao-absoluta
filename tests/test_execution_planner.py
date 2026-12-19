import unittest
from scripts.execution_planner import build_plan,apply_events

DATA={"schema_version":"1.0","plan_id":"PLAN-T","source_decision_id":"DEC-T","tasks":[
{"id":"T1","title":"Preparar","description":"Preparar ambiente","proposal_id":"P1","depends_on":[],"acceptance_criteria":"Ambiente revisado","requires_authorization":True,"risk_level":"normal"},
{"id":"T2","title":"Executar","description":"Executar etapa","proposal_id":"P1","depends_on":["T1"],"acceptance_criteria":"Saída verificada","requires_authorization":False,"risk_level":"low"}]}

class ExecutionPlannerTests(unittest.TestCase):
 def test_orders_dependencies(self):
  r=build_plan(DATA);self.assertEqual(r["execution_order"],["T1","T2"])
 def test_rejects_missing_dependency(self):
  d={"schema_version":"1.0","tasks":[dict(DATA["tasks"][0],depends_on=["NO"])]}
  self.assertEqual(build_plan(d)["status"],"BLOCKED")
 def test_rejects_cycle(self):
  tasks=[dict(DATA["tasks"][0],depends_on=["T2"]),dict(DATA["tasks"][1],depends_on=["T1"])]
  self.assertEqual(build_plan({"schema_version":"1.0","tasks":tasks})["status"],"BLOCKED")
 def test_requires_explicit_authorization(self):
  p=build_plan(DATA);r=apply_events(p,[{"task_id":"T1","action":"start"}])
  self.assertEqual(r["status"],"BLOCKED")
 def test_authorization_and_completion_require_evidence(self):
  p=build_plan(DATA)
  events=[{"task_id":"T1","action":"authorize","approved":True,"approver":"humano","scope":"T1"},
  {"task_id":"T1","action":"start"},{"task_id":"T1","action":"complete","evidence":"relatorio-001"},
  {"task_id":"T2","action":"start"},{"task_id":"T2","action":"complete","evidence":"teste-002"}]
  r=apply_events(p,events);self.assertEqual(r["status"],"COMPLETED")
 def test_rejects_dependent_task_before_prerequisite(self):
  p=build_plan(DATA);r=apply_events(p,[{"task_id":"T2","action":"start"}])
  self.assertEqual(r["status"],"BLOCKED")
 def test_rejects_completion_without_evidence(self):
  p=build_plan(DATA);r=apply_events(p,[{"task_id":"T1","action":"start","approver":"x"}])
  self.assertEqual(r["status"],"BLOCKED")
 def test_event_batch_is_atomic_on_error(self):
  p=build_plan(DATA);r=apply_events(p,[{"task_id":"T1","action":"start"},{"task_id":"T2","action":"start"}])
  self.assertEqual(r["status"],"BLOCKED")
  self.assertEqual(r["plan"]["tasks"][0]["state"],"planned")
 def test_high_risk_requires_authorization(self):
  task=dict(DATA["tasks"][0],risk_level="critical",requires_authorization=False)
  self.assertEqual(build_plan({"schema_version":"1.0","tasks":[task]})["status"],"BLOCKED")
 def test_plan_does_not_claim_execution(self):
  self.assertIn("Nenhuma tarefa foi executada",build_plan(DATA)["execution_claim"])
if __name__=="__main__":unittest.main()
