"""Score serialized cadence traces by independent exhaustive latent-state weighting."""

import argparse
import json
import math
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import NormalDist

PHOTOMETRY = ("non_detection", "low", "medium", "high")


def count_schedules(config: dict) -> int:
    options = []
    for window in range(config["windows"]):
        options.append(
            [0]
            + [
                band["minutes"]
                for source in config["sources"]
                for band in config["bands"]
                if source["first"] <= window <= source["last"]
            ]
        )
    return sum(sum(costs) <= config["budget_minutes"] for costs in product(*options))


def infer(config: dict, source: dict, observations: list[dict]) -> dict:
    rows = []
    for k, model in enumerate(config["classes"]):
        for p, phase in enumerate(config["phases"]):
            weight = source["class_prior"][k] * source["phase_prior"][p]
            for result in observations:
                if result["source"] != source["id"] or result["outcome"] == "missing":
                    continue
                index = next(
                    i for i, band in enumerate(config["bands"]) if band["id"] == result["band"]
                )
                band = config["bands"][index]
                mean = (
                    source["scale"]
                    * model["amplitude"][index]
                    * model["retention"] ** (result["window"] + phase)
                )
                gaussian = NormalDist(mean, band["sigma"])
                low = (
                    gaussian.cdf(result["lower_flux"]) if result["lower_flux"] is not None else 0.0
                )
                high = (
                    gaussian.cdf(result["upper_flux"]) if result["upper_flux"] is not None else 1.0
                )
                weight *= high - low
            rows.append((model["id"], phase, weight))
    normalizer = sum(row[2] for row in rows)
    classes = {
        model["id"]: sum(weight for name, _, weight in rows if name == model["id"]) / normalizer
        for model in config["classes"]
    }
    phases = [
        sum(weight for _, i, weight in rows if i == phase) / normalizer
        for phase in config["phases"]
    ]
    return {
        "class_probabilities": classes,
        "phase_probabilities": phases,
        "predicted_class": max(classes, key=classes.get),
    }


def equal(left: object, right: object) -> bool:
    if isinstance(left, dict) and isinstance(right, dict):
        return left.keys() == right.keys() and all(equal(left[key], right[key]) for key in left)
    if isinstance(left, list) and isinstance(right, list):
        return len(left) == len(right) and all(
            equal(a, b) for a, b in zip(left, right, strict=False)
        )
    if isinstance(left, float) and isinstance(right, (float, int)):
        return math.isclose(left, right, rel_tol=0, abs_tol=1e-12)
    return left == right


def replay_score(config: dict, public: dict, evaluator: dict) -> dict:
    sources = {row["id"]: row for row in config["sources"]}
    bands = {band["id"]: band for band in config["bands"]}
    potential = {
        (row["result"]["window"], row["result"]["source"], row["result"]["band"]): row["result"]
        for row in evaluator["potential"]
    }
    budget = config["budget_minutes"]
    n_windows = config["windows"]
    remaining = budget
    released = []
    if len(public["events"]) != n_windows + 1:
        raise ValueError("Missing public window or final classification event")
    for window, event in enumerate(public["events"]):
        view = {"window": window, "remaining_minutes": remaining, "observations": released}
        minute = window * config["window_minutes"]
        if event["pre_action"] != view or event["window"] != window or event["minute"] != minute:
            raise ValueError("Invalid pre-action record or clock")
        if event["decision"] in ("wait", "classify"):
            expected = "classify" if window == n_windows else "wait"
            if (
                expected != event["decision"]
                or event["cost_minutes"]
                or "reveal" in event
                or "exposure" in event
            ):
                raise ValueError("Idle or terminal event has invalid exposure or cost")
            continue
        if event["decision"] != "observe" or window == n_windows:
            raise ValueError("Invalid action")
        action = event["exposure"]
        source, band = sources[action["source"]], bands[action["band"]]
        cost = band["minutes"]
        if not source["first"] <= window <= source["last"] or action["window"] != window:
            raise ValueError("Exposure outside visibility")
        if cost > remaining or cost != event["cost_minutes"]:
            raise ValueError("Exposure exceeds remaining budget or has incorrect cost")
        result = event["reveal"]
        if result != potential[window, source["id"], band["id"]]:
            raise ValueError("Selected channel differs from the matched evaluator trace")
        bounds = (None, *band["edges"], None)
        if result["outcome"] == "missing":
            low, high = None, None
        else:
            index = PHOTOMETRY.index(result["outcome"])
            low, high = bounds[index : index + 2]
        expected_result = action | {
            "minute": minute,
            "uncertainty": band["sigma"],
            "outcome": result["outcome"],
            "lower_flux": low,
            "upper_flux": high,
        }
        if result != expected_result:
            raise ValueError("Unexpected photometry metadata or fields")
        remaining -= cost
        released.append(result)
    terminal = public["terminal"]
    if (
        terminal["spent_minutes"] != budget - remaining
        or terminal["attempted_exposures"] != len(released)
        or terminal["unvisited_sources"]
        != [name for name in sources if not any(row["source"] == name for row in released)]
    ):
        raise ValueError("Terminal exposure ledger disagrees with the replay")
    counts = {"missing": 0, "non_detection": 0, "detected": 0}
    for result in released:
        label = result["outcome"]
        counts[label if label in counts else "detected"] += 1
    if terminal["outcomes"] != counts:
        raise ValueError("Terminal outcome counts disagree with the replay")
    by_class = {
        model["id"]: {"count": 0, "loss_sum": 0.0, "correct": 0} for model in config["classes"]
    }
    for name, source in sources.items():
        forecast = infer(config, source, released)
        if not equal(forecast, terminal["predictions"][name]):
            raise ValueError(f"Independent forecast differs for {name}")
        actual = evaluator["labels"][name]
        by_class[actual]["count"] += 1
        by_class[actual]["correct"] += forecast["predicted_class"] == actual
        by_class[actual]["loss_sum"] -= math.log(forecast["class_probabilities"][actual])
    rare = by_class[config["rare_class"]]
    scores = {
        "by_class": by_class,
        "mean_log_loss": sum(row["loss_sum"] for row in by_class.values()) / len(sources),
        "rare_recall": rare["correct"] / rare["count"] if rare["count"] else None,
    }
    if not equal(scores, evaluator["score"]):
        raise ValueError("Reported evaluator score differs from independent score")
    return scores


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("config", "public", "evaluator"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    config, public = args.config.read_bytes(), args.public.read_bytes()
    events, evaluator = json.loads(public), json.loads(args.evaluator.read_bytes())
    if (
        sha256(public).hexdigest() != evaluator["public_sha256"]
        or sha256(config).hexdigest() != events["config_sha256"]
    ):
        raise ValueError("Inconsistent config or trace digest")
    print(json.dumps(replay_score(json.loads(config), events, evaluator), sort_keys=True))


if __name__ == "__main__":
    main()
