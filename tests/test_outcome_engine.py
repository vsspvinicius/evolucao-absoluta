import unittest
from scripts.outcome_engine import evaluate

def record(**overrides):
    data={"record_id":"OUT-001","proposal_id":"PROP-001","metric":"prazo","unit":"dias",
      "measurement_window":"30 dias após execução","baseline":10,"baseline_note":"Média anterior",
      "expected_value":8,"observed_value":9,"status":"observed","confidence":4,
      "evidence_level":"documented","evidence_source":"relatorio interno"}
    data.update(overrides); return data

class OutcomeEngineTests(unittest.TestCase):
    def test_expected_vs_observed_delta(self):
        r=evaluate({"schema_version":"1.0","records":[record()]})
        self.assertEqual(r["status"],"READY_FOR_HUMAN_REVIEW")
        self.assertEqual(r["results"][0]["delta_observed_minus_expected"],1)
        self.assertEqual(r["results"][0]["deviation_percent"],12.5)
    def test_planned_is_not_measured(self):
        r=evaluate({"schema_version":"1.0","records":[record(status="planned",observed_value=None,evidence_source=None)]})
        self.assertEqual(r["summary"]["measured"],0)
        self.assertIsNone(r["results"][0]["delta_observed_minus_expected"])
    def test_confirmed_requires_documented_evidence(self):
        r=evaluate({"schema_version":"1.0","records":[record(status="confirmed",evidence_level="reported")]})
        self.assertEqual(r["status"],"BLOCKED")
    def test_measured_requires_source(self):
        r=evaluate({"schema_version":"1.0","records":[record(evidence_source=" ")]})
        self.assertEqual(r["status"],"BLOCKED")
    def test_duplicate_ids_blocked(self):
        r=evaluate({"schema_version":"1.0","records":[record(),record()]})
        self.assertEqual(r["status"],"BLOCKED")
    def test_invalid_confidence_blocked(self):
        r=evaluate({"schema_version":"1.0","records":[record(confidence=True)]})
        self.assertEqual(r["status"],"BLOCKED")
    def test_planned_not_reported_as_learning(self):
        r=evaluate({"schema_version":"1.0","records":[record(status="planned",observed_value=None,evidence_source=None)]})
        self.assertIn("Ainda não medido",r["results"][0]["interpretation"])
    def test_missing_expected_does_not_fabricate_delta(self):
        r=evaluate({"schema_version":"1.0","records":[record(expected_value=None)]})
        self.assertIsNone(r["results"][0]["delta_observed_minus_expected"])
    def test_side_effects_warn(self):
        r=evaluate({"schema_version":"1.0","records":[record(side_effects=["custo adicional"])]})
        self.assertTrue(any("efeitos colaterais" in x for x in r["warnings"]))
    def test_nonfinite_number_blocked(self):
        r=evaluate({"schema_version":"1.0","records":[record(observed_value=float("nan"))]})
        self.assertEqual(r["status"],"BLOCKED")

if __name__=="__main__": unittest.main()
