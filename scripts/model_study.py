"""Integrate all reachable outcomes before selecting a first visit or wait."""

import json
import sys
from dataclasses import asdict, dataclass, replace
from functools import cache
from math import fsum, isclose
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from gnn_transients.classify import channel, condition, information, posterior  # noqa: E402
from gnn_transients.lightcurves import OUTCOMES, Exposure, cadence, load_config, reading  # noqa: E402
from gnn_transients.schedule import PublicView, decide, validate_schedule  # noqa: E402


def fixture():
    return load_config(json.loads((ROOT / "fixtures/small.json").read_bytes()))


@dataclass(frozen=True)
class Value:
    gain: float = 0.0
    minutes: float = 0.0
    first: Exposure | None = None
    immediate: float = 0.0
    branches: tuple = ()


def evaluate(config, budget):
    if type(budget) is not int or not 0 <= budget <= config.budget_minutes:
        raise ValueError("budget must fit the configured observing night")
    costs = {band.id: band.minutes for band in config.bands}
    menu = cadence(config)
    channels = {a: channel(config, a) for a in menu}
    minimum = min(costs.values())

    @cache
    def kernel(visit, prior):
        likelihood = channels[visit]
        gain = information(prior, (likelihood,), len(config.phases))
        chance = tuple(condition(prior, column)[1] for column in zip(*likelihood, strict=True))
        if not isclose(fsum(chance), 1.0):
            raise ValueError("incomplete outcome distribution")
        return gain, chance

    def solve(start, remaining, history, adaptive):
        if start >= config.windows or remaining < minimum:
            return Value()
        if adaptive:
            # Choosing the first future visit also specifies every preceding wait.
            choices = (v for v in menu if v.window >= start and costs[v.band] <= remaining)
        else:
            visit, _, _ = decide(config, PublicView(start, remaining, history), "deadline")
            if visit is None:
                return solve(start + 1, remaining, history, False)
            choices = (visit,)
        weights = posterior(config, history)
        best = None
        for visit in choices:
            cost = costs[visit.band]
            immediate, probabilities = kernel(visit, weights[visit.source])
            gain, minutes = immediate, float(cost)
            branches = []
            if remaining - cost >= minimum and visit.window + 1 < config.windows:
                for outcome, chance in zip(OUTCOMES, probabilities, strict=True):
                    if not chance:
                        continue
                    revealed = reading(config, visit, outcome)
                    child = solve(visit.window + 1, remaining - cost, history + (revealed,), adaptive)
                    gain += chance * child.gain
                    minutes += chance * child.minutes
                    if not history:
                        branches.append({"outcome": outcome, "chance": chance,
                                         "continuation": child.gain,
                                         "next": asdict(child.first) if child.first else None})
            elif not history:
                branches = [{"outcome": y, "chance": p, "continuation": 0, "next": None}
                            for y, p in zip(OUTCOMES, probabilities, strict=True) if p]
            if (best is None or gain > best.gain + 1e-12
                    or (abs(gain - best.gain) <= 1e-12 and (minutes, visit) < (best.minutes, best.first))):
                best = Value(gain, minutes, visit, immediate, tuple(branches))
        return best or Value()

    _, committed, utility = decide(config, PublicView(0, budget, ()), "deadline")
    row = {
        "budget": budget,
        "committed": {"gain": utility, "minutes": validate_schedule(config, committed, budget=budget),
                      "plan": [asdict(v) for v in committed]},
        "deadline": asdict(solve(0, budget, (), False)),
        "adaptive": asdict(solve(0, budget, (), True)),
    }
    row["adaptive_gain_over_deadline"] = row["adaptive"]["gain"] - row["deadline"]["gain"]
    kernel.cache_clear()
    return row


def study():
    config = fixture()
    rows = [evaluate(config, budget) for budget in (6, 10, 12, 15)]
    top = rows[-1]
    extension = replace(config, sources=tuple(
        replace(s, last=s.last + 1) if s.id == "flash" else s for s in config.sources
    ))
    changed = evaluate(extension, config.budget_minutes)
    changed["flash_last_window"] = next(s.last for s in extension.sources if s.id == "flash")
    return {
        "question": "What is the expected benefit of planning explicitly for contingent observations?",
        "finding": (f"At {top['budget']} minutes, full contingent planning changes expected class information "
                    f"by {top['adaptive_gain_over_deadline']:.6f} nats relative to deadline replanning. "
                    f"An extra flash window increases the advantage to "
                    f"{changed['adaptive_gain_over_deadline']:.6f} nats."),
        "limitation": "Gains average over the assumed channel and priors. The objective gives no extra rare-class weight.",
        "budgets": rows, "extended_visibility": changed,
    }


def recompute() -> bytes:
    return (json.dumps(study(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    (ROOT / "evidence/model-study.json").write_bytes(recompute())
