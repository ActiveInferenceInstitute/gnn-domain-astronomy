import unittest
from fractions import Fraction

from scripts.domain_check import PERSISTENCE, ROOT, outage_law, recompute, study


class OutageStressTests(unittest.TestCase):
    def test_marginal_failure_fixed_as_rescue_probability_shrinks(self):
        p = Fraction(3, 20)
        for persistence in PERSISTENCE:
            law = outage_law(p, persistence)
            self.assertEqual(sum(law.values()), 1)
            self.assertEqual(sum(law[True, v] for v in (False, True)), p)
            self.assertEqual(sum(law[v, True] for v in (False, True)), p)
            self.assertEqual(law[True, False], (1 - persistence) * p * (1 - p))

    def test_same_spend_contrast_matches_changed_branch(self):
        data = study()["measures"]
        self.assertEqual(data["exposure_minutes"], 8)
        difference = data["clear_second_flash_nats"] - data["clear_second_ember_nats"]
        self.assertGreater(difference, 0)
        for row in data["rows"]:
            self.assertAlmostEqual(
                row["retry_minus_fallback_nats"],
                float(Fraction(row["first_failed_second_clear"])) * difference,
            )
        self.assertEqual(data["rows"][-1]["retry_minus_fallback_nats"], 0)
        self.assertGreater(data["rows"][0]["retry_minus_fallback_nats"], 0.02)

    def test_reproduction(self):
        self.assertEqual(recompute(), (ROOT / "evidence/domain-check.json").read_bytes())
