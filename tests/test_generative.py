import unittest

from scripts import generative as study


class TransientStudyTests(unittest.TestCase):
    def test_weather_conditional_and_retry(self):
        case = study.microcase()
        self.assertAlmostEqual(case["clear_after_outage"], 0.30)
        self.assertAlmostEqual(case["retry_value"], 0.09)
        self.assertAlmostEqual(study.retry_value(0.75, 1.0, 0.50, 0.20), 0)

    def test_censored_and_weather_use_different_channels(self):
        beliefs = (study.PRIOR, study.PRIOR)
        outage = study.observe(1, beliefs, 0.7, 0, 0)
        censored = study.observe(1, beliefs, 0.7, 0, 1)
        self.assertEqual(outage[1], beliefs)
        self.assertNotEqual(censored[1][0], beliefs[0])
        self.assertEqual(censored[1][1], beliefs[1])
        self.assertGreater(censored[2], outage[2])

    def test_feasible_exposures_and_release(self):
        record = study.world(50008, study.SPEC["heldout"])
        for run in record["public"].values():
            rows = run["schedule"]
            self.assertLessEqual(sum(row["exposure"] is not None for row in rows), study.CAP)
            for event in rows:
                action = event["exposure"]
                if action is not None:
                    self.assertLessEqual(event["t"] + 1, study.DEADLINES[action // 2])
                for report in event["released"]:
                    self.assertEqual(report["available_at"], event["t"])
                    previous = rows[report["taken_at"]]
                    self.assertEqual(previous["exposure"], report["source"] * 2 + report["band"])
                    self.assertFalse(any(item["taken_at"] == report["taken_at"] for item in previous["released"]))

    def test_exact_contingency_cannot_be_worse_in_model(self):
        beliefs = (study.PRIOR, study.PRIOR)
        sequence = study.best_fixed(0, beliefs, study.CLEAR, study.CAP)
        self.assertLessEqual(study.adaptive(0, beliefs, study.CLEAR, study.CAP)[0],
                             study.sequence_risk(0, beliefs, study.CLEAR, sequence) + 1e-12)

    def test_release_filter_separates_current_action_from_potential_outcome(self):
        bright = {(t, a): 3 for t in range(4) for a in range(4)}
        outage = {(t, a): 0 for t in range(4) for a in range(4)}
        for rule in study.RULES:
            _, bright_trace, _ = study.run_policy(bright, rule)
            _, outage_trace, _ = study.run_policy(outage, rule)
            self.assertEqual(bright_trace[0], outage_trace[0])
            self.assertNotIn("class", bright_trace[0])

    def test_aleatoric_abstention(self):
        self.assertEqual(study.terminal_decision(study.PRIOR), ("abstain", study.ABSTAIN))
        self.assertEqual(study.terminal_decision((1,) + (0,) * 15), (0, 0))
