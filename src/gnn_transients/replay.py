"""Release a selected observation after each public choice and score at closing."""

from dataclasses import asdict

from .classify import posterior, score, terminal
from .lightcurves import Config, Reading, World
from .schedule import POLICIES, PublicView, decide, validate_schedule


def run(config: Config, world: World, policy: str) -> tuple[dict, dict]:
    if policy not in POLICIES:
        raise ValueError(f"Unknown policy: {policy}")
    public = {
        "schema": "gnn-transients/public-v1",
        "policy": policy,
        "budget_minutes": config.budget_minutes,
        "time_unit": "minute",
        "flux_unit": config.flux_unit,
        "visibility": {row.id: [row.first, row.last] for row in config.sources},
        "window_minutes": config.window_minutes,
        "windows": config.windows,
        "events": [],
    }
    observations = ()
    remaining = config.budget_minutes
    for window in range(config.windows + 1):
        view_record = asdict(PublicView(window, remaining, observations))
        view = PublicView.from_public(view_record, config)
        event = {
            "window": window,
            "minute": window * config.window_minutes,
            "pre_action": view_record,
            "cost_minutes": 0,
            "decision": "classify",
        }
        public["events"].append(event)
        if window == config.windows:
            break
        choice, plan, estimated_gain = decide(config, view, policy)
        event.update(
            decision="wait", plan=[asdict(item) for item in plan], expected_gain_nats=estimated_gain
        )
        if choice is None:
            continue
        cost = validate_schedule(config, (choice,), window, remaining)
        if choice.window != window:
            raise ValueError("Exposure must begin in this window")
        event.update(decision="observe", exposure=asdict(choice), cost_minutes=cost)
        released = Reading.from_public(asdict(world.potential[choice].result), config)
        if released.exposure != choice:
            raise ValueError("Released photometry disagrees with the selected exposure")
        event["reveal"] = asdict(released)
        observations += (released,)
        remaining -= cost
    predictions = terminal(config, posterior(config, observations))
    coverage = {row.source for row in observations}
    public["terminal"] = {
        "spent_minutes": config.budget_minutes - remaining,
        "predictions": predictions,
        "attempted_exposures": len(observations),
        "unvisited_sources": [source.id for source in config.sources if source.id not in coverage],
        "outcomes": {
            label: sum(row.outcome == label for row in observations)
            for label in ("missing", "non_detection", "detected")
        },
    }
    public["terminal"]["outcomes"]["detected"] = len(observations) - sum(
        public["terminal"]["outcomes"].values()
    )
    hidden = {
        "schema": "gnn-transients/evaluator-v1",
        "labels": world.labels,
        "phases": world.phases,
        "potential": [asdict(row) for row in world.potential.values()],
        "score": score(predictions, world.labels, config.rare_class),
    }
    return public, hidden
