import json
import unittest
from copy import deepcopy
from pathlib import Path

from scripts.robustness import study, summarize


class RobustnessTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1]
        self.pilot = json.loads((root / "evidence/pilot.json").read_text())

    def test_matched_world_influence(self):
        result = study(self.pilot)
        self.assertEqual(result["panel"]["values"], [-0.086, -0.161, 0.066])
        exact = self.pilot["pilot"]["means"]
        self.assertAlmostEqual(
            result["outputs"]["all_worlds"]["balanced_loss_difference"],
            exact["deadline"]["balanced_log_loss"] - exact["uncertainty"]["balanced_log_loss"],
        )
        self.assertEqual(result["outputs"]["balanced_loss_reversals"], [7])
        omissions = result["outputs"]["omissions"]
        self.assertAlmostEqual(omissions[1]["fast_recall_difference"], 1 / 6)
        self.assertAlmostEqual(omissions[7]["fast_recall_difference"], -1 / 6)

    def test_empty_fast_class_and_unmatched_spend(self):
        case = {
            "fast": {"count": 0, "correct": 0, "loss_sum": 0},
            "slow": {"count": 1, "correct": 1, "loss_sum": 0.5},
        }
        result = summarize([{"deadline": case, "uncertainty": deepcopy(case)}])
        self.assertIsNone(result["balanced_loss_difference"])
        self.assertIsNone(result["fast_recall_difference"])
        self.assertEqual(result["ordinary_loss_difference"], 0)
        self.pilot["pilot"]["worlds"]["deadline"][0]["spent_minutes"] += 1
        with self.assertRaisesRegex(ValueError, "equal time"):
            study(self.pilot)
