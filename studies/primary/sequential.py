"""Action-dependent, clocked photometry for new primary-study traces."""

from copy import deepcopy

from .operators import IDLE, LATE_DEADLINE, SPEC, _planner


def observe(world, p):
    """Only the current weather is known before the first selection."""
    return {"frames": [{"clear": world["weather"][0], "deliveries": []}]}


def _evidence(frames):
    readings = [(), ()]
    for frame in frames:
        for item in frame["deliveries"]:
            readings[item["source"]] += ((item["taken"], item["reading"]),)
    return tuple(readings)


def decide(obs, p, arm):
    """Plan one exposure from a prefix ending at the current clock."""
    frames = obs["frames"]
    now = len(frames) - 1
    remaining = p["capacity"]
    pending = []
    for taken, frame in enumerate(frames[:-1]):
        source = frame["exposure"]
        if source != IDLE:
            remaining -= 1
            release = taken + p["release_delay"]
            if frame["clear"] and release > now:
                pending.append((release, source))
    choose, _ = _planner(tuple(sorted(p.items())))
    return choose(now, remaining, _evidence(frames), tuple(pending), frames[-1]["clear"], arm)


def play(world, p, arm):
    """Validate and charge each action before advancing to the next frame."""
    if arm not in (SPEC["baseline"], SPEC["proposal"]):
        raise ValueError("unknown arm")
    delay = p["release_delay"]
    remaining = p["capacity"]
    deadlines = (p["early_deadline"], LATE_DEADLINE)
    if type(delay) is not int or delay < 1 or type(remaining) is not int or remaining < 0:
        raise ValueError("invalid exposure calendar")
    obs = observe(world, p)
    frames = obs["frames"]
    for t in range(LATE_DEADLINE):
        action = decide(deepcopy(obs), p.copy(), arm)
        if type(action) is not int or action not in (IDLE, 0, 1):
            raise ValueError("invalid source")
        if action != IDLE:
            if not remaining or t + delay > deadlines[action]:
                raise ValueError("exposure over capacity or past its deadline")
            remaining -= 1
        frames[t]["exposure"] = action

        clock = t + 1
        frame = {"deliveries": []}
        if clock < LATE_DEADLINE:
            frame["clear"] = world["weather"][clock]
        taken = clock - delay
        if taken >= 0 and frames[taken]["clear"]:
            source = frames[taken]["exposure"]
            if source != IDLE:
                reading = world["photometry"][taken][source]
                frame["deliveries"].append(dict(taken=taken, source=source, reading=reading))
        frames.append(frame)

    _, belief = _planner(tuple(sorted(p.items())))
    probabilities = [
        belief(source, _evidence(frames[: deadline + 1])[source])
        for source, deadline in enumerate(deadlines)
    ]
    labels = [None if min(q, 1 - q) > p["abstention"] else int(q > 0.5) for q in probabilities]
    exposures = [frame["exposure"] for frame in frames[:-1]]
    return obs, dict(exposures=exposures, labels=labels, posteriors=probabilities)
