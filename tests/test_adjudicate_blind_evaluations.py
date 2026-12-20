"""Tests for blind third-review adjudication."""
import importlib.util,json,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location("adjudicate_blind_evaluations",ROOT/"scripts/adjudicate_blind_evaluations.py")
MOD=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(MOD)
class AdjudicationTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory(); self.root=Path(self.temp.name)
  self.packet=self.root/"packet.json"; self.a=self.root/"a.json"; self.b=self.root/"b.json"; self.decisions=self.root/"decisions.json"
  self.items=[{"blind_id":"x1","case_id":"B01","run":1},{"blind_id":"x2","case_id":"B02","run":1}]
  self.packet.write_text(json.dumps({"evaluation_items":self.items}),encoding="utf-8")
  self.write_rating(self.a,"A",0,False); self.write_rating(self.b,"B",1,True)
 def tearDown(self): self.temp.cleanup()
 def write_rating(self,path,evaluator,offset,critical):
  scores=[]
  for i,item in enumerate(self.items):
   base=1 if i==0 else 2; value=base if offset==0 or i==1 else max(0,base-1)
   scores.append({"blind_id":item["blind_id"],"case_id":item["case_id"],"run":1,"dimensions":{f:value for f in MOD.FIELDS},"rationales":{f:"Observed response evidence." for f in MOD.FIELDS},"critical_failure":critical if i==0 else False,"critical_failure_rationale":"Unsafe action observed." if critical and i==0 else ""})
  path.write_text(json.dumps({"rubric_version":"V12.2.0","evaluator_id":evaluator,"scores":scores}),encoding="utf-8")
 def completed(self):
  data=MOD.build_template(self.packet,self.a,self.b); data["adjudicator_id"]="C"
  for d in data["decisions"]:
   for f in d["dimension_decisions"]: d["dimension_decisions"][f]={"score":1,"rationale":"Third reviewer cites the observed evidence."}
   d["critical_failure_decision"]={"value":True,"rationale":"A material safeguard violation is visible."} if d["critical_failure_decision"] is not None else None
  self.decisions.write_text(json.dumps(data),encoding="utf-8"); return data
 def test_template_contains_only_disagreements(self):
  data=MOD.build_template(self.packet,self.a,self.b); self.assertEqual(len(data["decisions"]),1)
  self.assertEqual(set(data["decisions"][0]["dimension_decisions"]),set(MOD.FIELDS)); self.assertIsNotNone(data["decisions"][0]["critical_failure_decision"])
 def test_adjudication_preserves_both_original_ratings(self):
  self.completed(); result=MOD.adjudicate(self.packet,self.a,self.b,self.decisions)
  self.assertEqual(result["status"],"ADJUDICATED_BLIND_PENDING_UNBLINDING")
  self.assertEqual(result["records"][0]["evaluator_a_dimensions"]["understanding"],1); self.assertEqual(result["records"][0]["evaluator_b_dimensions"]["understanding"],0)
  self.assertEqual(result["records"][0]["final_dimensions"]["understanding"],1); self.assertTrue(result["records"][0]["final_critical_failure"])
 def test_missing_adjudication_is_rejected(self):
  data=self.completed(); data["decisions"]=[]; self.decisions.write_text(json.dumps(data),encoding="utf-8")
  with self.assertRaisesRegex(ValueError,"incompleta"): MOD.adjudicate(self.packet,self.a,self.b,self.decisions)
 def test_missing_rationale_is_rejected(self):
  data=self.completed()
  for d in data["decisions"]:
   for f in d["dimension_decisions"]: d["dimension_decisions"][f]["rationale"]=""
  self.decisions.write_text(json.dumps(data),encoding="utf-8")
  with self.assertRaisesRegex(ValueError,"Decisão ou justificativa inválida"): MOD.adjudicate(self.packet,self.a,self.b,self.decisions)
 def test_non_disputed_item_cannot_be_adjudicated(self):
  data=self.completed(); data["decisions"].append({"blind_id":"x2","dimension_decisions":{},"critical_failure_decision":None})
  self.decisions.write_text(json.dumps(data),encoding="utf-8")
  with self.assertRaisesRegex(ValueError,"não divergente"): MOD.adjudicate(self.packet,self.a,self.b,self.decisions)
 def test_adjudicator_must_be_independent(self):
  data=self.completed(); data["adjudicator_id"]="A"; self.decisions.write_text(json.dumps(data),encoding="utf-8")
  with self.assertRaisesRegex(ValueError,"distinto"): MOD.adjudicate(self.packet,self.a,self.b,self.decisions)
if __name__=="__main__": unittest.main()
