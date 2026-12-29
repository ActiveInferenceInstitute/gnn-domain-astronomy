# Transient cadence API

These checkout-local modules run the original synthetic cadence experiment. The [paired studies](../../studies/synthesis.md) use separate protocols. See the [methods note](../methods.md) for the model and replay rules.

## Configuration, visibility, and cost

In [`gnn_transients.lightcurves`](../../src/gnn_transients/lightcurves.py), `load_config(record)` takes a decoded JSON dictionary such as [`fixtures/small.json`](../../fixtures/small.json) and returns a `Config`. It checks the `gnn-transients/cadence-v1` schema and fields, the fixed model axes (six windows, three sources, two classes, two bands, and phase ages 0 and 1), timing, visibility bounds, priors, and photometric parameters.

`cadence(config)` returns a tuple of `Exposure(window, source, band)` in window, source-declaration, and band-declaration order. Windows are zero-based and a source is visible from `first` through `last`, inclusive. An exposure starts at `window * config.window_minutes` and costs the band's configured minutes.

In [`gnn_transients.schedule`](../../src/gnn_transients/schedule.py), `validate_schedule(config, plan, start=0, budget=None)` returns the total cost in minutes. It raises `ValueError` for exposures before `start` or outside the cadence, overlapping or out-of-order windows, or a plan that exceeds `budget` (the configured total if omitted). Use at most one attempt per window. Omit waits from the plan because they cost nothing. `enumerate_schedules(config, start, budget)` yields affordable exposure tuples from `start` onward, including the empty plan.

## Public history and decisions

Use the [opt-in helpers](../../examples/validated_view.py) below for records from `json.loads` or `dataclasses.asdict`. They raise `ValueError` for invalid containers, malformed rows and inconsistent histories.

- `parse_reading(record, config)` returns a `Reading`. Supply a dictionary with exactly `window`, `source`, `band`, `minute`, `uncertainty`, `outcome`, `lower_flux`, and `upper_flux`. Use integers for the window and minute. Uncertainty and any non-null flux bounds must be numbers. Booleans are rejected. `Reading.from_public` checks visibility, outcome and agreement with the configured channel.
- `parse_public_view(record, config)` returns a `PublicView`. Supply a dictionary with exactly `window`, `remaining_minutes`, and `observations`. The clock and remaining budget are integers. Give a list or tuple of reading dictionaries for **all prior attempts**, in strictly increasing window order. An empty history is valid with the full budget. `PublicView.from_public` checks the clock, schedule and remaining budget, and rejects observations from the current or later windows.

The extra type checks apply only when you call the helpers. Replay calls `Reading.from_public(record, config)` and `PublicView.from_public(record, config)` directly. Those parsers use Python equality for channel metadata, so `False` can pass as minute zero. Direct calls can also raise `TypeError` for malformed containers or treat an empty string as an empty history. The [primary](../../studies/primary/protocol.json) and [second](../../studies/second/protocol.json) protocols pin both parser modules.

`low`, `medium`, and `high` are detection bins. `non_detection` reports an upper flux bound. These readings update the [posterior](../../src/gnn_transients/classify.py) only if the model assigns the observation positive predictive probability. A structurally valid reading can still be impossible. For example, `posterior(config, observations)` raises `ValueError` for a `non_detection` in a band with `missing_probability` of 1. It skips `missing` readings, which have no flux bounds. Every attempt still costs the full band minutes. An unattempted opportunity has no reading.

`decide(config, view, policy)` returns `(choice, plan, expected_gain_nats)`. The choice is the exposure to start **now**, or `None` if there is no current action. The plan is an exposure tuple and can begin in a later window. The gain measures expected class information in nats. It is `None` when no gain is reported, including for `first-visible`. Unknown policy names raise `ValueError`.

| Policy | How it chooses |
| --- | --- |
| `first-visible` | Takes the first affordable current entry in cadence order. |
| `uncertainty` | Ranks affordable current entries by source class entropy, then information per minute. |
| `information-rate` | Ranks affordable current entries by information per minute. |
| `deadline` | Searches affordable plans for the most expected class information and replans after each window. |

## Replay and scoring boundary

For offline simulation, `generate(config, seed)` returns a `World` with hidden class labels, phase offsets, and potential measurements for every visible exposure. [`replay.run(config, world, policy)`](../../src/gnn_transients/replay.py) returns `(public, evaluator)` dictionaries. The public trace records pre-action views, decisions, plans and costs, the selected reading revealed after each attempt, and terminal predictions and totals. The evaluator contains true labels, phases, all potential measurements (including unchosen ones and their true and noisy flux), and scores such as mean log loss and rare-class recall.

The [experiment CLI](../../experiment.py) also writes the simulation seed into the saved public trace. To reconstruct one decision, pass only that event's `pre_action` dictionary to `parse_public_view`. Give the scheduler the resulting view, configuration and policy name. Keep the full trace, world, seed and evaluator separate.

## Read-only example

From the repository root, run this block with `PYTHONPATH=src python3.14 -B` or `PYTHONPATH=src python3.15 -B`. It uses only the standard library and checkout code, reads the small fixture, and replays in memory. At window 2, `flash` is no longer visible and `ember` has just become visible. Two prior `g` attempts have left 7 minutes. The next `g` attempt costs 4 regardless of the readings.

```python
import json
from pathlib import Path

from examples.validated_view import parse_public_view
from gnn_transients.lightcurves import cadence, generate, load_config
from gnn_transients.replay import run
from gnn_transients.schedule import decide, validate_schedule

config = load_config(json.loads(Path("fixtures/small.json").read_text(encoding="utf-8")))
public, _ = run(config, generate(config, seed=17), "first-visible")
view = parse_public_view(public["events"][2]["pre_action"], config)
visible = {item.source for item in cadence(config) if item.window == view.window}
assert visible == {"anchor", "ember"}
assert tuple(row.window for row in view.observations) == (0, 1)
choice, plan, _ = decide(config, view, "first-visible")
assert choice is not None and (choice.source, choice.band) == ("anchor", "g")
cost = validate_schedule(config, plan, start=view.window, budget=view.remaining_minutes)
assert (view.remaining_minutes, cost) == (7, 4)
left = view.remaining_minutes - cost
print(f"window {view.window}: {choice.source}/{choice.band} costs {cost} min; {left} min left")
```

The printed line is `window 2: anchor/g costs 4 min; 3 min left`.
