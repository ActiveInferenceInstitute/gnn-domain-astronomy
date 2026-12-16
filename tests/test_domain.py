"""Offline scheduling, inference and information-boundary regressions."""

# ruff: noqa: E402

import json
import math
import subprocess
import sys
import unittest
from dataclasses import asdict, replace
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from independent_scorer import count_schedules, replay_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiment import encode, verify_binding
from gnn_transients.classify import condition, entropy, information, posterior
from gnn_transients.lightcurves import Exposure, Reading, generate, load_config, reading
from gnn_transients.replay import run
from gnn_transients.schedule import (
    POLICIES,
    PublicView,
    decide,
    enumerate_schedules,
    validate_schedule,
)


class DomainTests(unittest.TestCase):
    def setUp(self) -> None:
        self.record = json.loads((ROOT / "fixtures/small.json").read_bytes())
        self.config = load_config(self.record)
        self.world = generate(self.config, 17)

    def test_overflowing_flux_is_rejected_before_scheduling(self) -> None:
        self.record["sources"][0]["scale"] = 1e308
        with self.assertRaisesRegex(ValueError, "Non-finite source flux"):
            load_config(self.record)

    def test_hand_computed_binary_update_and_gain(self) -> None:
        prior = (0.5, 0.5)
        update, evidence = condition(prior, (0.8, 0.2))
        self.assertEqual(update, (0.8, 0.2))
        self.assertEqual(evidence, 0.5)
        value = information(prior, (((0.8, 0.2), (0.2, 0.8)),), 1)
        self.assertAlmostEqual(value, math.log(2) + 0.8 * math.log(0.8) + 0.2 * math.log(0.2))

    def test_identical_class_channel_has_zero_value(self) -> None:
        common = (0.1, 0.3, 0.1, 0.2, 0.3)
        value = information((0.42, 0.18, 0.28, 0.12), ((common,) * 4,), 2)
        self.assertAlmostEqual(value, 0.0, places=14)

    def test_missing_and_nondetection_are_distinct(self) -> None:
        exposure = Exposure(1, "flash", "g")
        missing = reading(self.config, exposure, "missing")
        faint = reading(self.config, exposure, "non_detection")
        prior = posterior(self.config, ())
        self.assertEqual(prior, posterior(self.config, (missing,)))
        updated = posterior(self.config, (faint,))
        self.assertGreater(sum(updated["flash"][2:]), sum(prior["flash"][2:]))
        self.assertEqual(updated["anchor"], prior["anchor"])
        self.assertIsNone(missing.upper_flux)
        self.assertEqual(faint.upper_flux, 1.2)
        self.assertLess(entropy(updated["flash"]), entropy(prior["flash"]))

    def test_missing_attempt_spends_minutes_and_slot(self) -> None:
        public, _ = run(self.config, self.world, "first-visible")
        first, following, *_ = public["events"]
        self.assertEqual((first["reveal"]["outcome"], first["cost_minutes"]), ("missing", 4))
        self.assertEqual(following["pre_action"]["remaining_minutes"], 11)
        self.assertEqual(following["window"], 1)

    def test_rejects_invisible_overlap_and_overbudget(self) -> None:
        for bad, reason in (
            ((Exposure(2, "flash", "g"),), "outside"),
            ((Exposure(0, "anchor", "g"), Exposure(0, "flash", "r")), "overlap"),
            (
                (
                    Exposure(0, "anchor", "r"),
                    Exposure(1, "anchor", "r"),
                    Exposure(2, "anchor", "r"),
                ),
                "budget",
            ),
        ):
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                validate_schedule(self.config, bad)

    def test_enumeration_agrees_with_independent_product(self) -> None:
        plans = tuple(enumerate_schedules(self.config, 0, self.config.budget_minutes))
        self.assertEqual(len(plans), len(set(plans)))
        self.assertEqual(len(plans), count_schedules(self.record))
        self.assertEqual(len(plans), 703)
        for plan in plans:
            self.assertLessEqual(validate_schedule(self.config, plan), self.config.budget_minutes)
        view = PublicView(0, self.config.budget_minutes, ())
        chosen, best, value = decide(self.config, view, "deadline")
        self.assertIsNone(chosen)
        self.assertEqual(best[0], Exposure(1, "flash", "g"))
        self.assertGreater(value, 0)

    def test_hiding_futures_preserves_prior_decisions(self) -> None:
        for policy in POLICIES:
            with self.subTest(policy=policy):
                first, _ = run(self.config, self.world, policy)
                chosen = {
                    Exposure(**row["exposure"])
                    for row in first["events"]
                    if row["decision"] == "observe"
                }
                changed = {
                    key: row
                    if key in chosen
                    else replace(
                        row, true_flux=1e8, noisy_flux=1e8, result=reading(self.config, key, "high")
                    )
                    for key, row in self.world.potential.items()
                }
                second, _ = run(self.config, replace(self.world, potential=changed), policy)
                self.assertEqual(first, second)
                future = next(key for key in chosen if key.window > 0)
                potential = dict(self.world.potential)
                potential[future] = replace(
                    potential[future],
                    true_flux=1e8,
                    noisy_flux=1e8,
                    result=reading(self.config, future, "high"),
                )
                later, _ = run(self.config, replace(self.world, potential=potential), policy)
                self.assertEqual(first["events"][: future.window], later["events"][: future.window])

    def test_forbidden_hidden_fields_are_rejected(self) -> None:
        view = {"window": 0, "remaining_minutes": 15, "observations": (), "phase": 1}
        with self.assertRaisesRegex(ValueError, "forbidden"):
            PublicView.from_public(view, self.config)
        selected = self.world.potential[Exposure(0, "anchor", "g")].result
        with self.assertRaisesRegex(ValueError, "forbidden"):
            Reading.from_public(asdict(selected) | {"true_flux": 3.2}, self.config)

    def test_binding_rejects_stale_source(self) -> None:
        raw = (ROOT / "models/transient-cadence.gnn.md").read_bytes()
        binding = json.loads((ROOT / "models/transient-cadence.binding.json").read_bytes())
        self.assertEqual(verify_binding(self.config, binding, raw), sha256(raw).hexdigest())
        with self.assertRaisesRegex(ValueError, "source digest"):
            verify_binding(self.config, binding, raw + b"\n")

    def test_cli_determinism_and_independent_score(self) -> None:
        encodings = []
        with TemporaryDirectory() as folder:
            for attempt in range(2):
                output = Path(folder) / f"run-{attempt}.json"
                subprocess.run(
                    [
                        sys.executable,
                        "experiment.py",
                        "--config",
                        "fixtures/small.json",
                        "--seed",
                        "17",
                        "--output",
                        str(output),
                    ],
                    check=True,
                    cwd=ROOT,
                    capture_output=True,
                )
                raw = output.read_bytes()
                public, hidden = (
                    json.loads(raw),
                    json.loads(output.with_suffix(".evaluator.json").read_bytes()),
                )
                self.assertEqual(hidden["public_sha256"], sha256(raw).hexdigest())
                score = replay_score(self.record, public, hidden)
                self.assertAlmostEqual(score["mean_log_loss"], 0.049027539706175814, places=12)
                self.assertEqual(public["terminal"]["spent_minutes"], 14)
                self.assertFalse({"potential", "labels", "phases", "score"} & set(public))
                del public["execution"]
                encodings.append((encode(public), encode(hidden["score"])))
        self.assertEqual(*encodings)
