import unittest
from copy import deepcopy

from studies.primary import operators as a
from studies.second import operators as b


class AstronomyStudies(unittest.TestCase):
    def test_released_reading_and_deadline_cost(self):
        p = a.SPEC["parameters"] | dict(capacity=1, early_deadline=1, clear_rate=0,
                                       accuracy=0.8, exposure_cost=0.02)
        w = dict(classes=[1, 0], weather=[True, False, False, False],
                 photometry=[[1, 0]] * 4)
        d = a.decide(a.observe(w, p), p, "contingent")
        self.assertEqual(d["exposures"], [0, -1, -1, -1])
        self.assertAlmostEqual(d["posteriors"][0], 0.8)
        self.assertEqual(d["labels"], [1, None])
        scores = a.score(w, d, p)
        self.assertAlmostEqual(scores["score"], 0.27)
        self.assertAlmostEqual(scores["recovery"], 0.35)
        delayed = p | dict(release_delay=2)
        changed = a.decide(a.observe(w, delayed), delayed, "contingent")
        self.assertEqual(changed["labels"][0], None)

    def test_contingent_first_action_differs_with_second_slot(self):
        p = a.SPEC["parameters"]
        w = dict(classes=[0, 1], weather=[True, False, True, True],
                 photometry=[[0, 1]] * 4)
        obs = a.observe(w, p)
        self.assertEqual(a.decide(obs, p, "rolling")["exposures"][0], 0)
        self.assertEqual(a.decide(obs, p, "contingent")["exposures"][0], 1)
        q = p | dict(capacity=1)
        self.assertEqual(a.decide(obs, q, "rolling"), a.decide(obs, q, "contingent"))

    def test_prospective_exposures_do_not_enter_current_policy(self):
        p = a.SPEC["parameters"]
        w = dict(classes=[0, 1], weather=[True, True, False, False],
                 photometry=[[0, 1]] * 4)
        obs = a.observe(w, p)
        changed = deepcopy(w)
        changed["classes"].reverse()
        self.assertEqual(a.observe(changed, p), obs)
        future = deepcopy(obs)
        future["frames"][1]["deliveries"]["0"][0] ^= 1
        one = a.decide(obs, p, "contingent")
        two = a.decide(future, p, "contingent")
        self.assertEqual(one["exposures"][0], two["exposures"][0])
        self.assertEqual(one, two)  # Source zero's unselected reading does not enter later beliefs either.

    def test_population_correction_and_empty_sample(self):
        p = b.SPEC["parameters"] | dict(faint_follow=0.25, bright_follow=1,
                                       rapid_efficiency=1, prevalence=0.5)
        w = dict(objects=[[0, 1, True], [0, 1, True], [1, 0, True], [1, 0, False]])
        obs = b.observe(w, p)
        self.assertEqual(obs, dict(spectra=[[0, 2], [1, 0]]))
        self.assertAlmostEqual(b.decide(obs, p, "spectroscopic_fraction")["prevalence"], 1 / 3)
        corrected = b.decide(obs, p, "weighted_fraction")
        self.assertAlmostEqual(corrected["prevalence"], 2 / 3)
        self.assertAlmostEqual(b.score(w, corrected, p)["recovery"], 1 / 6)
        hidden = deepcopy(w)
        hidden["objects"][-1][0] = 0
        self.assertEqual(b.observe(hidden, p), obs)
        self.assertEqual(b.decide(dict(spectra=[[0, 0], [0, 0]]), p,
                                  "weighted_fraction")["prevalence"], 0.5)
