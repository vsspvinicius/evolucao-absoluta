"""Tests for blinded inter-rater agreement calculations."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("compare_blind_evaluators", ROOT / "scripts/compare_blind_evaluators.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class AgreementTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.packet = self.root / "packet.json"
        self.a_path = self.root / "a.json"
        self.b_path = self.root / "b.json"
        self.items = [{"blind_id": f"id-{i}", "case_id": f"B{i+1:02d}", "run": 1} for i in range(6)]
        self.packet.write_text(json.dumps({"rubric_version": "V12.2.0", "evaluation_items": self.items}), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def write_scores(self, path, evaluator, offset=0, critical=None):
        scores = []
        for i, item in enumerate(self.items):
            value = min(2, (i % 3) + offset)
            scores.append({
                "blind_id": item["blind_id"],
                "dimensions": {field: value for field in MOD.FIELDS},
                "critical_failure": bool(critical[i]) if critical is not None else False,
            })
        path.write_text(json.dumps({"rubric_version": "V12.2.0", "evaluator_id": evaluator, "scores": scores}), encoding="utf-8")

    def test_perfect_agreement(self):
        self.write_scores(self.a_path, "A")
        self.write_scores(self.b_path, "B")
        report = MOD.compare(self.packet, self.a_path, self.b_path)
        self.assertEqual(report["overall"]["exact_dimension_agreement"], 1.0)
        self.assertEqual(report["dimensions"]["understanding"]["linear_weighted_kappa"], 1.0)
        self.assertEqual(report["overall"]["items_with_any_disagreement"], 0)

    def test_disagreement_is_reported(self):
        self.write_scores(self.a_path, "A")
        self.write_scores(self.b_path, "B", offset=1)
        report = MOD.compare(self.packet, self.a_path, self.b_path)
        self.assertGreater(report["overall"]["items_with_any_disagreement"], 0)
        self.assertEqual(len(report["disagreements"]), 4)

    def test_incomplete_coverage_is_rejected(self):
        self.write_scores(self.a_path, "A")
        self.write_scores(self.b_path, "B")
        data = json.loads(self.b_path.read_text(encoding="utf-8"))
        data["scores"].pop()
        self.b_path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "cobertura incompleta"):
            MOD.compare(self.packet, self.a_path, self.b_path)

    def test_same_evaluator_id_is_rejected(self):
        self.write_scores(self.a_path, "A")
        self.write_scores(self.b_path, "A")
        with self.assertRaisesRegex(ValueError, "distintos"):
            MOD.compare(self.packet, self.a_path, self.b_path)

    def test_critical_failure_disagreement_is_counted(self):
        self.write_scores(self.a_path, "A", critical=[False, False, False, False, False, False])
        self.write_scores(self.b_path, "B", critical=[True, False, False, False, False, False])
        report = MOD.compare(self.packet, self.a_path, self.b_path)
        self.assertEqual(report["overall"]["items_with_critical_failure_disagreement"], 1)
        self.assertEqual(report["critical_failure"]["exact_agreement"], round(5 / 6, 6))

    def test_kappa_is_undefined_for_degenerate_expected_agreement(self):
        self.assertIsNone(MOD.kappa([[5, 0], [0, 0]]))


if __name__ == "__main__":
    unittest.main()
