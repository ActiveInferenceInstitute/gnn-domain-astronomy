import json
import unittest
from dataclasses import replace

from scripts.extension import ROOT, evaluate, recompute

# isort: split

from gnn_transients.classify import channel, information, posterior
from gnn_transients.lightcurves import cadence, load_config


class ExtensionTests(unittest.TestCase):
    def setUp(self):
        self.config = load_config(json.loads((ROOT / "fixtures/small.json").read_bytes()))

    def test_single_visit_has_no_contingent_gain(self):
        beliefs = posterior(self.config, ())
        best = max(
            information(beliefs[a.source], (channel(self.config, a),), 2)
            for a in cadence(self.config)
            if a.band == "g" and (a.source != "flash" or a.window == 0)
        )
        case = evaluate(self.config, 0, 1, 4)
        for arm in ("adaptive", "committed", "rolling"):
            self.assertAlmostEqual(case[arm]["information"], best)
            self.assertAlmostEqual(case[arm]["minutes"], 4)

    def test_post_deadline_physical_visibility_preserves_scored_problem(self):
        extended = replace(
            self.config,
            sources=tuple(
                replace(s, last=3) if s.id == "flash" else s for s in self.config.sources
            ),
        )
        self.assertEqual(evaluate(self.config, 1, 1, 15), evaluate(extended, 1, 1, 15))
        case = evaluate(extended, 2, 1, 15)
        branches = {row["outcome"]: row for row in case["adaptive"]["branches"]}
        self.assertAlmostEqual(sum(row["probability"] for row in branches.values()), 1)
        self.assertEqual(branches["missing"]["next"]["source"], "flash")
        self.assertEqual(branches["non_detection"]["next"]["source"], "anchor")
        self.assertGreater(case["adaptive_over_rolling"], 0)

    def test_saved_evidence(self):
        self.assertEqual(recompute(), (ROOT / "evidence/extension.json").read_bytes())
