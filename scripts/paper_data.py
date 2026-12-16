"""Regenerate the matched synthetic queue pilot and check it with an independent scorer."""

# ruff: noqa: E402

import sys
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from independent_scorer import count_schedules, replay_score

from experiment import digest, encode, read_json, verify_binding
from gnn_transients.lightcurves import OUTCOMES, cadence, generate, load_config
from gnn_transients.replay import run
from gnn_transients.schedule import POLICIES, enumerate_schedules

SEEDS = tuple(range(10))
EXAMPLE = 17
LABELS = {
    "first-visible": "First visible",
    "uncertainty": "Uncertainty",
    "information-rate": "Information/min",
    "deadline": "Deadline",
}


def row(seed: int, public: dict, score: dict) -> dict:
    visits = [event for event in public["events"] if event["decision"] == "observe"]
    terminal = public["terminal"]
    return {
        "seed": seed,
        "visits": [
            event["exposure"]
            | {"outcome": event["reveal"]["outcome"], "cost_minutes": event["cost_minutes"]}
            for event in visits
        ],
        "spent_minutes": terminal["spent_minutes"],
        "outcomes": terminal["outcomes"],
        "unvisited": terminal["unvisited_sources"],
        "mean_log_loss": score["mean_log_loss"],
        "by_class": score["by_class"],
        "rare_recall": score["rare_recall"],
    }


def summarize(rows: list[dict], rare: str) -> dict:
    totals = {
        label: {
            key: sum(row["by_class"][label][key] for row in rows)
            for key in ("count", "loss_sum", "correct")
        }
        for label in rows[0]["by_class"]
    }
    return {
        "mean_log_loss": mean(row["mean_log_loss"] for row in rows),
        "balanced_log_loss": mean(row["loss_sum"] / row["count"] for row in totals.values()),
        "rare_recall": totals[rare]["correct"] / totals[rare]["count"],
        "class_totals": totals,
        "mean_minutes": mean(row["spent_minutes"] for row in rows),
        "mean_unvisited": mean(len(row["unvisited"]) for row in rows),
        "flash_visited_worlds": sum("flash" not in row["unvisited"] for row in rows),
        "outcomes": {
            label: sum(row["outcomes"][label] for row in rows) for label in rows[0]["outcomes"]
        },
    }


def paired(left: list[dict], right: list[dict]) -> dict:
    result = {}
    for key in ("mean_log_loss", "spent_minutes"):
        values = [a[key] - b[key] for a, b in zip(left, right, strict=True)]
        result[key] = {"mean": mean(values), "world_se": stdev(values) / len(values) ** 0.5}
    return result


def main() -> None:
    raw = (ROOT / "fixtures/small.json").read_bytes()
    record = read_json(raw)
    config = load_config(record)
    binding = read_json((ROOT / "models/transient-cadence.binding.json").read_bytes())
    source_hash = verify_binding(
        config, binding, (ROOT / "models/transient-cadence.gnn.md").read_bytes()
    )
    count = sum(1 for _ in enumerate_schedules(config, 0, config.budget_minutes))
    independent_count = count_schedules(record)
    if count != independent_count:
        raise ValueError("Independent schedule count differs")
    worlds = {policy: [] for policy in POLICIES}
    replay = {}
    for seed in (*SEEDS, EXAMPLE):
        hidden = generate(config, seed)
        for policy in POLICIES:
            public, evaluator = run(config, hidden, policy)
            replay_score(record, read_json(encode(public)), evaluator)
            measured = row(seed, public, evaluator["score"])
            if seed == EXAMPLE:
                replay[policy] = measured | {
                    "predictions": public["terminal"]["predictions"],
                    "initial_plan": public["events"][0]["plan"],
                    "initial_gain_nats": public["events"][0]["expected_gain_nats"],
                }
            else:
                worlds[policy].append(measured)
    means = {policy: summarize(rows, config.rare_class) for policy, rows in worlds.items()}
    matched = [
        (left, right)
        for left, right in zip(worlds["deadline"], worlds["information-rate"], strict=True)
        if left["spent_minutes"] == right["spent_minutes"]
    ]
    equal_difference = [left["mean_log_loss"] - right["mean_log_loss"] for left, right in matched]

    def panel(title: str, unit: str, metric: str, caption: str) -> dict:
        return {
            "title": title,
            "unit": unit,
            "labels": [LABELS[policy] for policy in POLICIES],
            "values": [means[policy][metric] for policy in POLICIES],
            "caption": caption,
        }

    evidence = {
        "title": "Deadline-Aware Follow-up of Fading Astronomical Sources",
        "short": "Scheduling fading transients",
        "question": "Which fading object should a telescope observe before its visibility closes?",
        "findings": "Exact schedule enumeration lets the planner reserve a short-visibility target while accounting for censoring and acquisition failure.",
        "limits": "The pilot uses synthetic templates, three sources, a single telescope, and ten matched worlds.",
        "panels": [
            panel(
                "Class-balanced log loss",
                "nats per source",
                "balanced_log_loss",
                "The score averages slow- and fast-class losses with equal weight across the matched worlds.",
            ),
            panel(
                "Recall of the fast class",
                "fraction of fast sources",
                "rare_recall",
                "The recall calculation uses the same fast sources for each policy and counts every terminal classification.",
            ),
            panel(
                "Sources without an attempt",
                "mean sources per world",
                "mean_unvisited",
                "This metric counts sources whose visibility closed before the policy attempted an exposure.",
            ),
            panel(
                "Exposure time used",
                "mean minutes per world",
                "mean_minutes",
                "Every policy has the same budget ceiling and pays for attempted exposures with missing results.",
            ),
        ],
        "config_sha256": digest(raw),
        "model_sha256": source_hash,
        "fixture": {
            "windows": config.windows,
            "window_minutes": config.window_minutes,
            "budget_minutes": config.budget_minutes,
            "source_count": len(config.sources),
            "band_count": len(config.bands),
            "phase_count": len(config.phases),
            "class_count": len(config.classes),
            "outcomes": OUTCOMES,
            "tolerance": 1e-12,
            "cadence_exposures": len(cadence(config)),
            "legal_schedules": count,
            "independent_count": independent_count,
            "sources": record["sources"],
            "bands": record["bands"],
        },
        "pilot": {
            "seeds": SEEDS,
            "means": means,
            "worlds": worlds,
            "deadline_minus_uncertainty": paired(worlds["deadline"], worlds["uncertainty"]),
            "deadline_minus_information_rate": paired(
                worlds["deadline"], worlds["information-rate"]
            ),
            "equal_spend_subset": {
                "seeds": [left["seed"] for left, _ in matched],
                "mean_log_loss_difference": mean(equal_difference) if matched else None,
            },
        },
        "replay": {"seed": EXAMPLE, "policies": replay},
    }
    (ROOT / "evidence/pilot.json").write_bytes(encode(evidence))
    print(f"{len(SEEDS)} matched worlds, {count} feasible schedules, replay seed {EXAMPLE}")


if __name__ == "__main__":
    main()
