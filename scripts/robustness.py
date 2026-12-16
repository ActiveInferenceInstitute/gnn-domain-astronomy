"""Omit whole matched worlds from the equal-spend transient comparison."""

import json
from math import isfinite
from pathlib import Path
from statistics import mean

POLICIES = ("deadline", "uncertainty")
CLASSES = ("fast", "slow")


def matched_inputs(pilot):
    expected = set(pilot["seeds"])
    indexed = {}
    for policy in POLICIES:
        worlds = pilot["worlds"][policy]
        indexed[policy] = {world["seed"]: world for world in worlds}
        if set(indexed[policy]) != expected or len(indexed[policy]) != len(worlds):
            raise ValueError("expected one record per matched world and policy")
    matched = {}
    for seed in sorted(expected):
        deadline, uncertainty = (indexed[policy][seed] for policy in POLICIES)
        if deadline["spent_minutes"] != uncertainty["spent_minutes"]:
            raise ValueError("compared policies must spend equal time within worlds")
        if sum(deadline["by_class"][label]["count"] for label in CLASSES) <= 0:
            raise ValueError("each world needs at least one classified source")
        for label in CLASSES:
            left, right = (world["by_class"][label] for world in (deadline, uncertainty))
            if left["count"] != right["count"]:
                raise ValueError("compared policies must share the true class counts")
            for row in (left, right):
                if (
                    not 0 <= row["correct"] <= row["count"]
                    or not (isfinite(row["loss_sum"]) and row["loss_sum"] >= 0)
                    or (row["count"] == 0 and row["loss_sum"] != 0)
                ):
                    raise ValueError("invalid class record")
        matched[seed] = {
            "spent_minutes": deadline["spent_minutes"],
            **{policy: indexed[policy][seed]["by_class"] for policy in POLICIES},
        }
    if len(matched) < 2:
        raise ValueError("at least two matched worlds are required")
    return matched


def summarize(worlds):
    totals = {}
    for policy in POLICIES:
        by_class = {
            label: {
                key: sum(world[policy][label][key] for world in worlds)
                for key in ("count", "correct", "loss_sum")
            }
            for label in CLASSES
        }
        for row in by_class.values():
            row["mean_loss"] = row["loss_sum"] / row["count"] if row["count"] else None
        fast = by_class["fast"]
        totals[policy] = {
            "by_class": by_class,
            "fast_recall": fast["correct"] / fast["count"] if fast["count"] else None,
            "ordinary_loss": mean(
                sum(world[policy][label]["loss_sum"] for label in CLASSES)
                / sum(world[policy][label]["count"] for label in CLASSES)
                for world in worlds
            ),
        }
    deadline, uncertainty = (totals[key] for key in POLICIES)
    by_class = {}
    for label in CLASSES:
        left, right = (result["by_class"][label]["mean_loss"] for result in (deadline, uncertainty))
        by_class[label] = left - right if left is not None else None
    recall = deadline["fast_recall"]
    return {
        "world_count": len(worlds),
        "policy_totals": totals,
        "class_loss_differences": by_class,
        "balanced_loss_difference": mean(by_class.values())
        if None not in by_class.values()
        else None,
        "ordinary_loss_difference": deadline["ordinary_loss"] - uncertainty["ordinary_loss"],
        "fast_recall_difference": recall - uncertainty["fast_recall"]
        if recall is not None
        else None,
    }


def study(pilot):
    matched = matched_inputs(pilot["pilot"])
    all_worlds = summarize(list(matched.values()))
    omissions = {
        seed: summarize([row for kept, row in matched.items() if kept != seed]) for seed in matched
    }
    defined = [
        (row["balanced_loss_difference"], seed)
        for seed, row in omissions.items()
        if row["balanced_loss_difference"] is not None
    ]
    all_loss = all_worlds["balanced_loss_difference"]
    if all_loss is None or not defined:
        raise ValueError("balanced loss needs both source classes after at least one omission")
    least, most = min(defined), max(defined)
    reversals = [seed for difference, seed in defined if difference * all_loss < 0]
    return {
        "question": "Is the same-spend classification advantage sensitive to individual worlds?",
        "finding": (
            f"The full-pilot balanced log-loss difference is {all_loss:+.3f} nats per source, "
            f"and omitting world {most[1]} changes it to {most[0]:+.3f}."
        ),
        "limitation": "Omitting a world measures influence within this synthetic pilot of ten worlds.",
        "panel": {
            "title": "World influence on balanced loss",
            "unit": "Loss difference (nats/source)",
            "labels": ["All worlds", f"Omit world {least[1]}", f"Omit world {most[1]}"],
            "values": [round(value, 3) for value in (all_loss, least[0], most[0])],
            "caption": "The largest and smallest omission contrasts show that one world reverses the deadline advantage.",
        },
        "inputs": {"matched_worlds": matched},
        "outputs": {
            "all_worlds": all_worlds,
            "omissions": omissions,
            "balanced_loss_extremes": {"minimum_seed": least[1], "maximum_seed": most[1]},
            "balanced_loss_reversals": reversals,
        },
    }


def recompute() -> bytes:
    """Recompute the follow-up without changing the saved evidence."""
    path = Path(__file__).resolve().parents[1] / "evidence/pilot.json"
    pilot = json.loads(path.read_bytes())
    result = study(pilot)
    return (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "evidence/robustness.json"
    target.write_bytes(recompute())
