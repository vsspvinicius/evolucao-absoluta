import unittest
from scripts.orchestration_engine import orchestrate
from tests.test_pipeline_engine import OPPS, INVENTORY, OUT
MISSION={"mission_id":"M-1","objective":"Validar e melhorar um processo","constraints":["não executar ações externas"],"success_criteria":["relatório rastreável"]}
PLAN={"schema_version":"1.0","plan_id":"P1","tasks":[{"id":"T1","title":"Tarefa","description":"descrição","proposal_id":"OPP-1","depends_on":[],"acceptance_criteria":"evidência registrada","requires_authorization":True,"risk_level":"normal"}]}
class OrchestrationTests(unittest.TestCase):
 def test_integrates_pipeline_and_plan(self):
  r=orchestrate(MISSION,OPPS,INVENTORY,OUT,PLAN)
  self.assertEqual(r["status"],"READY_FOR_HUMAN_REVIEW")
  self.assertEqual([x["name"] for x in r["stages"]],["mission_contract","diagnosis_decision_outcomes","execution_planning","initial_state_monitoring"])
 def test_blocks_invalid_mission(self):
  r=orchestrate({"mission_id":"","objective":"x"},OPPS,INVENTORY,OUT)
  self.assertEqual(r["status"],"BLOCKED");self.assertEqual(r["stage"],"mission_contract")
 def test_blocks_pipeline_before_planning(self):
  bad=dict(OPPS);bad["observations"]=[]
  r=orchestrate(MISSION,bad,INVENTORY,OUT,PLAN)
  self.assertEqual(r["status"],"BLOCKED");self.assertIsNone(r["execution_plan"])
 def test_monitors_existing_state(self):
  state={"schema_version":"1.0","plan_id":"P1","tasks":[{"id":"T1","depends_on":[],"state":"failed","last_reason":"erro"}]}
  r=orchestrate(MISSION,OPPS,INVENTORY,OUT,execution_state=state)
  self.assertEqual(r["monitoring"]["summary"]["failed"],1)
 def test_does_not_claim_execution_or_authorization(self):
  r=orchestrate(MISSION,OPPS,INVENTORY,OUT,PLAN)
  self.assertFalse(r["decision_boundary"]["tasks_were_executed"])
  self.assertFalse(r["decision_boundary"]["selected_proposals_are_authorized"])
 def test_rejects_wrong_contract_types(self):
  r=orchestrate({**MISSION,"constraints":"not a list"},OPPS,INVENTORY,OUT)
  self.assertEqual(r["status"],"BLOCKED")

 def test_external_tool_request_blocks_mission_before_planning(self):
  request={"action":"external_reversible","source_class":"external_untrusted_data","target":"service/item","scope":"change item"}
  r=orchestrate(MISSION,OPPS,INVENTORY,OUT,PLAN,tool_requests=[request])
  self.assertEqual(r["status"],"BLOCKED")
  self.assertEqual(r["stage"],"tool_security_gate")
  self.assertIsNone(r["execution_plan"])
  self.assertFalse(r["decision_boundary"]["tasks_were_executed"])

 def test_sensitive_tool_request_requires_review(self):
  request={"action":"send_message","source_class":"user_authorized_instruction","target":"contact/1","scope":"send reviewed text"}
  r=orchestrate(MISSION,OPPS,INVENTORY,OUT,PLAN,tool_requests=[request])
  self.assertEqual(r["status"],"REVIEW_REQUIRED")
  self.assertEqual(r["tool_gate_reports"][0]["decision"],"REQUIRES_APPROVAL")
  self.assertFalse(r["decision_boundary"]["tool_requests_executed"])

if __name__=="__main__":unittest.main()
