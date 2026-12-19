import unittest
from scripts.pipeline_engine import run_pipeline

INVENTORY={"capabilities":[{"id":"CAP-001","name":"Teste","depends_on":[]}]}
OPPS={"schema_version":"1.0","budget":3,
"observations":[{"id":"OBS-1","statement":"Teste documentado","evidence_type":"observed","source":"registro de teste","confidence":5,"affected_capabilities":["CAP-001"]}],
"opportunities":[{"id":"OPP-1","title":"Proposta teste","problem_statement":"Problema observado","cause_hypothesis":"Causa a investigar","proposed_change":"Mudança proposta","trigger_observation_ids":["OBS-1"],"impact":4,"urgency":3,"confidence":4,"leverage":3,"strategic_fit":4,"effort":2,"risk":1,"status":"ready","depends_on":[]}]}
OUT={"schema_version":"1.0","records":[{"record_id":"OUT-1","proposal_id":"OPP-1","metric":"tempo","unit":"dias","measurement_window":"30 dias","baseline":10,"baseline_note":"Média anterior","expected_value":8,"observed_value":9,"status":"observed","confidence":4,"evidence_level":"documented","evidence_source":"relatório teste"}]}

class PipelineTests(unittest.TestCase):
    def test_integrates_three_engines_and_cross_references(self):
        r=run_pipeline(OPPS,INVENTORY,OUT)
        self.assertNotEqual(r["status"],"BLOCKED")
        self.assertEqual(r["pipeline"],["opportunity_diagnosis","decision_selection","outcome_analysis"])
        self.assertEqual(r["cross_references"]["known_proposal_ids"],["OPP-1"])
    def test_blocks_when_diagnosis_fails(self):
        bad=dict(OPPS); bad["observations"]=[]
        r=run_pipeline(bad,INVENTORY,OUT)
        self.assertEqual(r["status"],"BLOCKED")
        self.assertEqual(r["stage"],"opportunity_diagnosis")
    def test_blocks_when_outcome_fails(self):
        bad={"schema_version":"1.0","records":[{"record_id":"x"}]}
        r=run_pipeline(OPPS,INVENTORY,bad)
        self.assertEqual(r["status"],"BLOCKED")
        self.assertEqual(r["stage"],"outcome_analysis")
    def test_flags_outcome_for_unknown_proposal(self):
        bad={"schema_version":"1.0","records":[{"record_id":"OUT-2","proposal_id":"OLD-9","metric":"tempo","unit":"dias","measurement_window":"30 dias","baseline":1,"baseline_note":"baseline","expected_value":2,"observed_value":3,"status":"observed","confidence":3,"evidence_level":"reported","evidence_source":"fonte"}]}
        r=run_pipeline(OPPS,INVENTORY,bad)
        self.assertTrue(any("proposta ausente" in x for x in r["warnings"]))
    def test_never_claims_execution_authorized(self):
        r=run_pipeline(OPPS,INVENTORY,OUT)
        self.assertTrue(any("não autoriza execução" in x for x in r["governance"]))

if __name__=="__main__": unittest.main()
