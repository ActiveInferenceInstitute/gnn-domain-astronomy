"""Check the new trace at the policy boundary and against the frozen schedule."""

import unittest
from copy import deepcopy
from itertools import product
from unittest.mock import patch

from examples.trace import primary_trace
from studies.primary import operators as op
from studies.primary import sequential as seq


class ExposureReleases(unittest.TestCase):
    def setUp(self):
        self.p = op.SPEC["parameters"].copy()
        self.world = dict(classes=[1, 0], weather=[True] * 4, photometry=[[1, 0] for _ in range(4)])

    def test_unselected_tick_and_other_source_are_absent_from_inputs(self):
        p = self.p | {"capacity": 1}
        self.assertEqual(
            seq.observe(self.world, p), {"frames": [{"clear": True, "deliveries": []}]}
        )
        trace = primary_trace(self.world, p)
        for arm in trace["arms"].values():
            self.assertEqual(arm["decision"]["exposures"], [0, -1, -1, -1])
            self.assertEqual(
                arm["observation"]["frames"][1]["deliveries"],
                [{"taken": 0, "source": 0, "reading": 1}],
            )
        changed = deepcopy(self.world)
        changed["photometry"][0][1] = 1
        changed["photometry"][2] = [0, 1]
        self.assertEqual(primary_trace(changed, p), trace)
        # No eager access, even if the simulator omitted every unselected reading.
        self.assertEqual(primary_trace(self.world | {"photometry": [[1]]}, p), trace)
        changed["photometry"][0][0] = 0
        for name, result in primary_trace(changed, p)["arms"].items():
            self.assertNotEqual(result["inputs"], trace["arms"][name]["inputs"])
            self.assertEqual(result["decision"]["labels"], [0, None])

    def test_one_arm_cannot_see_the_other_arms_purchase(self):
        before = primary_trace(self.world, self.p)["arms"]
        self.assertEqual(before["rolling"]["decision"]["exposures"][0], 0)
        self.assertEqual(before["contingent"]["decision"]["exposures"][0], 1)
        self.world["photometry"][0][0] = 0
        after = primary_trace(self.world, self.p)["arms"]
        self.assertNotEqual(before["rolling"]["inputs"], after["rolling"]["inputs"])
        self.assertEqual(before["contingent"], after["contingent"])

    def test_deliver_one_scalar_at_each_deadline_and_hide_future_weather(self):
        p = self.p | {"release_delay": 2, "early_deadline": 2}
        snapshots = []
        schedule = iter([0, -1, 1, -1])

        def choose(obs, params, arm):
            snapshots.append(obs)
            return next(schedule)

        with patch.object(seq, "decide", choose):
            final, decision = seq.play(self.world, p, "contingent")
        self.assertEqual([len(o["frames"]) for o in snapshots], [1, 2, 3, 4])
        for snapshot in snapshots:
            self.assertNotIn("exposure", snapshot["frames"][-1])
        self.assertEqual(snapshots[1]["frames"][-1]["deliveries"], [])
        self.assertEqual(
            snapshots[2]["frames"][-1]["deliveries"], [dict(taken=0, source=0, reading=1)]
        )
        self.assertEqual(final["frames"][4], {"deliveries": [dict(taken=2, source=1, reading=0)]})
        self.assertEqual(decision["labels"], [1, 0])

    def test_clouds_do_not_deliver_and_invalid_exposures_do_not_read(self):
        cloudy = self.world | {"weather": [False] * 4, "photometry": []}
        with patch.object(seq, "decide", side_effect=[0, -1, -1, -1]):
            obs, decision = seq.play(cloudy, self.p, "rolling")
        self.assertFalse(any(frame["deliveries"] for frame in obs["frames"]))
        self.assertEqual(decision["posteriors"], [0.5, 0.5])
        for actions in ([0, 1], [-1, -1, -1, 0], [2]):
            with self.subTest(actions=actions), patch.object(seq, "decide", side_effect=actions):
                with self.assertRaises(ValueError):
                    seq.play(cloudy, self.p | {"capacity": 1}, "rolling")

    def test_policy_and_posterior_parity_on_all_weather_paths(self):
        for setting in op.SPEC["settings"].values():
            p = self.p | setting
            for path in product((True, False), repeat=4):
                world = self.world | {"weather": path}
                for arm in ("rolling", "contingent"):
                    _, decision = seq.play(world, p, arm)
                    self.assertEqual(decision, op.decide(op.observe(world, p), p, arm))
