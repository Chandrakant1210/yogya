import sys
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator, ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from validate import validate_package, load, evaluate_demo_safety


class TradeTests(unittest.TestCase):

    def test_package(self):
        self.assertTrue(validate_package())

    def test_certification_disabled(self):
        self.assertFalse(load("config/trade.json")["certification_enabled"])

    def test_historical_standards_disabled(self):
        self.assertFalse(load("config/trade.json")["historical_standards_enabled"])

    def test_ai_decision_disabled(self):
        self.assertFalse(load("config/trade.json")["ai_final_decision_allowed"])

    def test_human_signoff(self):
        self.assertTrue(load("config/trade.json")["human_signoff_required"])

    def test_blind_first(self):
        self.assertTrue(load("config/trade.json")["blind_first_scoring"])

    def test_no_passing_threshold(self):
        self.assertIsNone(load("config/rubrics.json")["passing_threshold"])

    def test_historical_count(self):
        self.assertEqual(load("historical/pc-index-v1.json")["total_pc_count"], 126)

    def test_flagged_count(self):
        self.assertEqual(load("historical/pc-index-v1.json")["quality_flagged_count"], 13)

    def test_safety_failed(self):
        self.assertEqual(evaluate_demo_safety(["S1"], {"S1": "failed"}), "blocked")

    def test_safety_pending(self):
        self.assertEqual(evaluate_demo_safety(["S1"], {"S1": "pending"}), "blocked")

    def test_insufficient_evidence(self):
        self.assertEqual(
            evaluate_demo_safety(["S1"], {"S1": "insufficient_evidence"}),
            "blocked"
        )

    def test_missing_safety(self):
        self.assertEqual(evaluate_demo_safety(["S1"], {}), "blocked")

    def test_unknown_state(self):
        self.assertEqual(evaluate_demo_safety(["S1"], {"S1": "unknown"}), "blocked")

    def test_empty_safety_policy(self):
        self.assertEqual(evaluate_demo_safety([], {}), "blocked")

    def test_extra_safety_state(self):
        self.assertEqual(
            evaluate_demo_safety(["S1"], {"S1": "satisfied", "S2": "satisfied"}),
            "blocked"
        )

    def test_all_safety_satisfied(self):
        self.assertEqual(
            evaluate_demo_safety(["S1", "S2"], {"S1": "satisfied", "S2": "satisfied"}),
            "demo_safety_satisfied"
        )

    def test_failed_gate_with_other_satisfied(self):
        self.assertEqual(
            evaluate_demo_safety(["S1", "S2"], {"S1": "failed", "S2": "satisfied"}),
            "blocked"
        )

    def test_schema_rejects_certification(self):
        trade = load("config/trade.json")
        trade["certification_enabled"] = True
        with self.assertRaises(ValidationError):
            Draft202012Validator(load("schemas/trade.schema.json")).validate(trade)

    def test_schema_rejects_ai_decision(self):
        trade = load("config/trade.json")
        trade["ai_final_decision_allowed"] = True
        with self.assertRaises(ValidationError):
            Draft202012Validator(load("schemas/trade.schema.json")).validate(trade)

    def test_schema_rejects_missing_signoff(self):
        trade = load("config/trade.json")
        del trade["human_signoff_required"]
        with self.assertRaises(ValidationError):
            Draft202012Validator(load("schemas/trade.schema.json")).validate(trade)


if __name__ == "__main__":
    unittest.main()
