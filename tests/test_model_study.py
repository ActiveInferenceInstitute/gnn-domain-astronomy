import json
from dataclasses import replace
import unittest
from math import log

from scripts.model_study import ROOT, evaluate, fixture
from gnn_transients.classify import channel, posterior
from gnn_transients.lightcurves import cadence


class AdaptiveCadenceTests(unittest.TestCase):
    def test_single_visit_matches_direct_joint_log_ratio(self):
        config = fixture()
        priors = posterior(config, ())
        gains = []
        for visit in cadence(config):
            prior = priors[visit.source]
            gain = 0.0
            for outcome in zip(*channel(config, visit), strict=True):
                joint = [p * likelihood for p, likelihood in zip(prior, outcome, strict=True)]
                for start in (0, 2):
                    prob = sum(joint[start:start + 2])
                    if prob:
                        gain += prob * log(prob / (sum(prior[start:start + 2]) * sum(joint)))
            gains.append(gain)
        single = evaluate(config, 6)
        for name in ("adaptive", "deadline", "committed"):
            self.assertAlmostEqual(single[name]["gain"], max(gains), places=10)

    def test_no_budget_for_visit(self):
        no_time = evaluate(fixture(), 3)
        for name in ("adaptive", "deadline", "committed"):
            self.assertEqual(no_time[name]["gain"], 0)
            self.assertEqual(no_time[name]["minutes"], 0)

    def test_information_bounds_and_branch_accounting(self):
        data = json.loads((ROOT / "evidence/model-study.json").read_bytes())
        for row in (*data["budgets"], data["extended_visibility"]):
            self.assertGreaterEqual(row["adaptive"]["gain"] + 1e-10, row["deadline"]["gain"])
            self.assertGreaterEqual(row["deadline"]["gain"] + 1e-10, row["committed"]["gain"])
            for key in ("deadline", "adaptive"):
                policy = row[key]
                self.assertLessEqual(policy["minutes"], row["budget"] + 1e-10)
                self.assertAlmostEqual(sum(b["chance"] for b in policy["branches"]), 1)
                gain = sum(b["chance"] * b["continuation"] for b in policy["branches"])
                self.assertAlmostEqual(gain + policy["immediate"], policy["gain"], places=9)

    def test_extra_visibility_changes_the_conditional_choice(self):
        initial = fixture()
        extension = replace(initial, sources=tuple(
            replace(s, last=2) if s.id == "flash" else s for s in initial.sources
        ))
        row = evaluate(extension, 15)
        self.assertGreater(row["adaptive"]["gain"], row["deadline"]["gain"])
        self.assertEqual(row["deadline"]["first"]["source"], "anchor")
        self.assertEqual(row["adaptive"]["first"]["source"], "flash")
        for branch in row["adaptive"]["branches"]:
            expected = "flash" if branch["outcome"] == "missing" else "anchor"
            self.assertEqual(branch["next"]["source"], expected)
            self.assertEqual(branch["next"]["window"], 2)

    def test_out_of_bounds_budget(self):
        with self.assertRaises(ValueError):
            evaluate(fixture(), -1)
