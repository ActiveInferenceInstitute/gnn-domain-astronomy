"""Separate a scientific decision deadline from a telescope visibility window."""

import json
import sys
from dataclasses import asdict, dataclass, replace
from functools import cache
from math import fsum
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from gnn_transients.classify import (  # noqa: E402
    channel,
    class_marginal,
    condition,
    entropy,
    information,
    posterior,
)
from gnn_transients.lightcurves import OUTCOMES, Exposure, load_config  # noqa: E402
from gnn_transients.schedule import enumerate_schedules  # noqa: E402

CUTOFFS = (0, 1, 2, 3)
EPSILON = 1e-12


@dataclass(frozen=True)
class Decision:
    information: float = 0.0
    minutes: float = 0.0
    first: Exposure | None = None
    branches: tuple = ()


def evaluate(config, cutoff, flash_weight, budget):
    costs = {band.id: band.minutes for band in config.bands}
    ids = tuple(source.id for source in config.sources)
    limit = {
        source.id: (cutoff if source.id == "flash" else source.last) for source in config.sources
    }
    weights = tuple(flash_weight if source == "flash" else 1.0 for source in ids)
    n_phases = len(config.phases)
    prior = tuple(posterior(config, ())[source] for source in ids)
    plans = tuple(
        plan
        for plan in enumerate_schedules(config, 0, budget)
        if all(a.window <= limit[a.source] for a in plan)
    )
    channels = {visit: channel(config, visit) for plan in plans for visit in plan}
    visits = tuple(sorted(channels))

    @cache
    def fixed(start, remaining, belief):
        best_plan = ()
        best_gain = 0.0
        best_cost = 0
        for plan in plans:
            if plan and plan[0].window < start:
                continue
            cost = sum(costs[visit.band] for visit in plan)
            if cost > remaining:
                continue
            gain = fsum(
                weight
                * information(
                    p, tuple(channels[visit] for visit in plan if visit.source == source), n_phases
                )
                for p, source, weight in zip(belief, ids, weights, strict=True)
            )
            if gain > best_gain + EPSILON or (
                abs(gain - best_gain) <= EPSILON and (cost, plan) < (best_cost, best_plan)
            ):
                best_plan, best_gain, best_cost = plan, gain, cost
        return best_plan, best_gain, best_cost

    @cache
    def solve(start, remaining, belief, rolling):
        if rolling:
            plan, _, _ = fixed(start, remaining, belief)
            options = plan[:1]
        else:
            options = (a for a in visits if a.window >= start and costs[a.band] <= remaining)
        best = Decision()
        for visit in options:
            source = ids.index(visit.source)
            prior_mass = belief[source]
            cost = costs[visit.band]
            before = entropy(class_marginal(prior_mass, n_phases))
            results = []
            for label, column in zip(OUTCOMES, zip(*channels[visit], strict=True), strict=True):
                updated, chance = condition(prior_mass, column)
                if not chance:
                    continue
                updated_belief = belief[:source] + (updated,) + belief[source + 1 :]
                child = solve(visit.window + 1, remaining - cost, updated_belief, rolling)
                after = entropy(class_marginal(updated, n_phases))
                gain = weights[source] * (before - after) + child.information
                results.append((label, chance, gain, child))
            total = fsum(chance * gain for _, chance, gain, _ in results)
            minutes = cost + fsum(chance * child.minutes for _, chance, _, child in results)
            if total > best.information + EPSILON or (
                abs(total - best.information) <= EPSILON
                and best.first is not None
                and (minutes, visit) < (best.minutes, best.first)
            ):
                first_branches = (
                    tuple(
                        {
                            "outcome": label,
                            "probability": chance,
                            "continuation": child.information,
                            "next": asdict(child.first) if child.first else None,
                        }
                        for label, chance, _, child in results
                    )
                    if start == 0
                    else ()
                )
                best = Decision(total, minutes, visit, first_branches)
        return best

    committed, gain, spent = fixed(0, budget, prior)
    rolling = solve(0, budget, prior, True)
    adaptive = solve(0, budget, prior, False)
    if adaptive.information + EPSILON < max(rolling.information, gain):
        raise ValueError("Contingent search failed to cover an admissible schedule")
    result = {
        "flash_last_scored_window": cutoff,
        "flash_weight": flash_weight,
        "budget_minutes": budget,
        "committed": {
            "information": gain,
            "minutes": spent,
            "plan": [asdict(visit) for visit in committed],
        },
        "rolling": asdict(rolling),
        "adaptive": asdict(adaptive),
        "adaptive_over_rolling": adaptive.information - rolling.information,
        "adaptive_over_committed": adaptive.information - gain,
    }
    solve.cache_clear()
    fixed.cache_clear()
    return result


def study():
    config = load_config(json.loads((ROOT / "fixtures/small.json").read_bytes()))
    config = replace(
        config,
        sources=tuple(
            replace(source, last=max(CUTOFFS)) if source.id == "flash" else source
            for source in config.sources
        ),
    )
    rows = [
        evaluate(config, cutoff, weight, budget)
        for cutoff in CUTOFFS
        for weight in (1, 3)
        for budget in (10, 15)
    ]
    selected = [row for row in rows if row["flash_weight"] == 1 and row["budget_minutes"] == 15]
    return {
        "schema": "gnn-transients/scientific-deadline-extension-v1",
        "analysis": "Exact class information before source-specific scientific deadlines.",
        "flash_last_visible_window": max(CUTOFFS),
        "rows": rows,
        "plot": {
            "title": "Value of contingent scheduling by flash deadline",
            "unit": "expected nats",
            "labels": [f"Window {row['flash_last_scored_window']}" for row in selected],
            "values": [row["adaptive_over_rolling"] for row in selected],
            "caption": "Fully contingent minus rolling-plan expected class information. "
            "All sources have equal weight and the ceiling is 15 exposure minutes.",
        },
    }


def recompute():
    return (json.dumps(study(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    (ROOT / "evidence/extension.json").write_bytes(recompute())
