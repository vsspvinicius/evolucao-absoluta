import unittest
from scripts.execution_planner import build_plan
from scripts.recovery_monitor import monitor
DATA={"schema_version":"1.0","plan_id":"P1","tasks":[
{"id":"A","title":"A","description":"a","proposal_id":"P","depends_on":[],"acceptance_criteria":"ok","requires_authorization":False,"risk_level":"normal"},
{"id":"B","title":"B","description":"b","proposal_id":"P","depends_on":["A"],"acceptance_criteria":"ok","requires_authorization":False,"risk_level":"normal"},
{"id":"C","title":"C","description":"c","proposal_id":"P","depends_on":["B"],"acceptance_criteria":"ok","requires_authorization":False,"risk_level":"normal"}]}
class RecoveryMonitorTests(unittest.TestCase):
 def test_clean_plan_reports_no_failures(self):
  report=monitor(build_plan(DATA))
  self.assertEqual(report["status"],"REVIEW_REQUIRED")
  self.assertEqual(report["summary"]["failed"],0)
  self.assertEqual(report["summary"]["blocked"],0)
 def test_failure_reports_transitive_dependents(self):
  p=build_plan(DATA);p["tasks"][0]["state"]="failed";p["tasks"][0]["last_reason"]="recurso indisponível"
  r=monitor(p);self.assertEqual(r["issues"][0]["dependent_tasks_affected"],["B","C"])
 def test_blocked_task_recommends_review_not_retry(self):
  p=build_plan(DATA);p["tasks"][1]["state"]="blocked"
  r=monitor(p);self.assertTrue(all(x["requires_human_approval"] for x in r["recovery_recommendations"][0]["options"]))
 def test_dependency_waits_are_reported(self):
  p=build_plan(DATA);p["tasks"][1]["state"]="in_progress"
  r=monitor(p);self.assertTrue(any(x["task_id"]=="B" for x in r["dependency_waits"]))
 def test_observation_requires_existing_task(self):
  self.assertEqual(monitor(build_plan(DATA),[{"task_id":"UNKNOWN","reason":"falhou"}])["status"],"BLOCKED")
 def test_recovery_never_claims_execution(self):
  p=build_plan(DATA);p["tasks"][0]["state"]="failed"
  r=monitor(p);self.assertFalse(r["recovery_recommendations"][0]["execution_performed"])
 def test_rejects_invalid_task_state(self):
  p=build_plan(DATA);p["tasks"][0]["state"]="magic"
  self.assertEqual(monitor(p)["status"],"BLOCKED")
 def test_flags_missing_cause(self):
  p=build_plan(DATA);p["tasks"][0]["state"]="failed"
  self.assertIn("Motivo não documentado.",monitor(p)["issues"][0]["reasons"])
if __name__=="__main__":unittest.main()
