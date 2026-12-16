"""Finite scheduling with Markov weather and a delayed photometry queue."""

from functools import cache
from itertools import product
from random import Random

SPEC = dict(
    name="Scheduling with delayed photometry",
    question="When do contingent and rolling schedules diverge under exposure caps and release deadlines?",
    unit="classification, abstention and exposure loss per queue",
    direction="min", baseline="rolling", proposal="contingent",
    latent="source_classes", observation="released_photometry", action="exposure_schedule",
    mechanism="Contingent schedules anticipate future weather and released measurements before they arrive.",
    stress="Persistent clouds and a two-slot release lag reduce opportunities to use a retry.",
    recovery="Mean absolute posterior error at the two classification deadlines.",
    limitation="Two sources and a calibrated symmetric binary photometric channel omit class-dependent censoring.",
    parameters=dict(capacity=2, release_delay=1, early_deadline=3, clear_rate=0.60,
                    weather_persistence=0.30, accuracy=0.82, early_decay=0.0,
                    late_decay=0.0, exposure_cost=0.035,
                    abstention=0.25),
    settings=dict(development=dict(capacity=1), mechanism=dict(),
                  stress=dict(release_delay=2, early_deadline=2, clear_rate=0.62,
                              weather_persistence=0.85, early_decay=0.14, late_decay=0.06)),
)

LATE_DEADLINE = 4
IDLE = -1


def _accuracy(t, source, p):
    decay = p["late_decay"] if source else p["early_decay"]
    return 0.5 + (p["accuracy"] - 0.5) * (1 - decay) ** t


def generate(seed, p):
    rng = Random(seed)
    classes = [rng.randrange(2) for _ in range(2)]
    clear = rng.random() < p["clear_rate"]
    weather = []
    for _ in range(LATE_DEADLINE):
        weather.append(clear)
        if rng.random() >= p["weather_persistence"]:
            clear = rng.random() < p["clear_rate"]
    photometry = [[kind if rng.random() < _accuracy(t, source, p) else 1 - kind
                   for source, kind in enumerate(classes)] for t, _ in enumerate(weather)]
    return dict(classes=classes, weather=weather, photometry=photometry)


def observe(world, p):
    # Weather frames are public at their own clocks. Photometry is released only
    # for a selected exposure, and only when its release clock is reached.
    frames = [dict(clear=clear, deliveries={}) for clear in world["weather"]]
    frames.append(dict(deliveries={}))
    for t, frame in enumerate(frames[:-1]):
        release = t + p["release_delay"]
        if frame["clear"] and release <= LATE_DEADLINE:
            frames[release]["deliveries"][str(t)] = list(world["photometry"][t])
    return dict(frames=frames)


@cache
def _planner(parameters):
    p = dict(parameters)
    deadlines = (p["early_deadline"], LATE_DEADLINE)
    delay = p["release_delay"]

    @cache
    def belief(source, evidence):
        rapid = slow = 0.5
        for taken, reading in evidence:
            accuracy = _accuracy(taken, source, p)
            rapid *= accuracy if reading else 1 - accuracy
            slow *= 1 - accuracy if reading else accuracy
        return rapid / (rapid + slow) if rapid + slow else 0.5

    def available(t, cap):
        return (IDLE, *(i for i, deadline in enumerate(deadlines)
                        if cap and t + delay <= deadline))

    def risk(t, evidence):
        return sum(min(belief(i, evidence[i]), 1 - belief(i, evidence[i]), p["abstention"])
                   for i, deadline in enumerate(deadlines) if deadline == t)

    @cache
    def releases(t, evidence, pending):
        waiting = tuple(item for item in pending if item[0] > t)
        outcomes = [(1.0, evidence)]
        for release, source in pending:
            if release != t:
                continue
            expanded = []
            taken = t - delay
            accuracy = _accuracy(taken, source, p)
            for mass, counts in outcomes:
                q = (1 - accuracy) + (2 * accuracy - 1) * belief(source, counts[source])
                for probability, reading in ((1 - q, 0), (q, 1)):
                    if probability:
                        after = list(counts)
                        after[source] += ((taken, reading),)
                        expanded.append((mass * probability, tuple(after)))
            outcomes = expanded
        return waiting, tuple(outcomes)

    @cache
    def search(t, cap, evidence, pending, clear, fixed):
        # "fixed" contains the rest of an open-loop plan, or None for adaptation.
        best = (float("inf"), IDLE)
        for action in available(t, cap) if fixed is None else fixed[:1]:
            booked = pending + ((t + delay, action),) if action != IDLE and clear else pending
            remaining = cap - (action != IDLE)
            waiting, outcomes = releases(t + 1, evidence, booked)
            value = p["exposure_cost"] if action != IDLE else 0.0
            chance = (p["weather_persistence"] * clear
                      + (1 - p["weather_persistence"]) * p["clear_rate"])
            tail = None if fixed is None else fixed[1:]
            for mass, after in outcomes:
                future = risk(t + 1, after)
                if t + 1 < LATE_DEADLINE:
                    if chance:
                        future += chance * search(t + 1, remaining, after, waiting, True, tail)[0]
                    if chance < 1:
                        future += (1 - chance) * search(t + 1, remaining, after, waiting, False, tail)[0]
                value += mass * future
            if value < best[0] - 1e-12:
                best = (value, action)
        return best

    @cache
    def choose(t, cap, evidence, pending, clear, arm):
        if arm == "contingent":
            return search(t, cap, evidence, pending, clear, None)[1]
        schedules = product(*(available(clock, cap) for clock in range(t, LATE_DEADLINE)))
        feasible = (plan for plan in schedules if sum(a != IDLE for a in plan) <= cap)
        best = min(feasible, key=lambda plan: round(search(t, cap, evidence, pending, clear, plan)[0], 12))
        return best[0]

    return choose, belief


def decide(obs, p, arm):
    choose, belief = _planner(tuple(sorted(p.items())))
    evidence, pending, actions = [(), ()], [], []
    deadlines = (p["early_deadline"], LATE_DEADLINE)
    probabilities = [None, None]
    remaining = p["capacity"]
    for t, frame in enumerate(obs["frames"]):
        due = [(taken, source, frame["deliveries"][str(taken)][source])
               for release, source, taken in pending if release == t]
        for taken, source, reading in due:
            evidence[source] += ((taken, reading),)
        pending = [item for item in pending if item[0] > t]
        for source, deadline in enumerate(deadlines):
            if t == deadline:
                probabilities[source] = belief(source, evidence[source])
        if t == LATE_DEADLINE:
            break
        waiting = tuple((release, source) for release, source, _ in pending)
        action = choose(t, remaining, tuple(evidence), waiting, frame["clear"], arm)
        actions.append(action)
        if action != IDLE:
            remaining -= 1
            if frame["clear"]:
                pending.append((t + p["release_delay"], action, t))
    labels = [None if min(q, 1 - q) > p["abstention"] else int(q > 0.5)
              for q in probabilities]
    return dict(exposures=actions, labels=labels, posteriors=probabilities)


def score(world, decision, p):
    loss = sum(p["abstention"] if label is None else label != kind
               for label, kind in zip(decision["labels"], world["classes"]))
    cost = p["exposure_cost"] * sum(a != IDLE for a in decision["exposures"])
    error = sum(abs(q - kind) for q, kind in zip(decision["posteriors"], world["classes"])) / 2
    return dict(score=loss + cost, recovery=error)
