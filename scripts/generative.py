"""Exact finite transient scheduling with weather, censoring and deadlines."""

from functools import cache
from itertools import product
from math import erf, exp, log, sqrt

from gnn_research.probability import normalize, posterior
from gnn_research.runtime import released, rng


SPEC = {
    "question": "Does planning for released outcomes improve classification before a source deadline?",
    "finding": "Paired cost of class decisions and abstentions under shared weather",
    "limitation": "Synthetic light curves and a single queue with two paid exposures model scheduling rather than a survey.",
    "unit": "decision loss per pair of sources",
    "baseline": "rolling",
    "proposal": "contingent",
    "direction": "min",
    "development": "calibrated_visibility",
    "heldout": "persistent_cloud",
    "roles": {"source": "HiddenState", "weather": "HiddenState", "exposure": "Action", "record": "Observation"},
    "parameters": {"exposure_cap": 2, "exposure_cost": 0.025, "abstain_loss": 0.32,
                   "clear_rate": 0.73, "weather_persistence": 0.58, "release_delay": 1},
}

CAP = SPEC["parameters"]["exposure_cap"]
FEE = SPEC["parameters"]["exposure_cost"]
ABSTAIN = SPEC["parameters"]["abstain_loss"]
CLEAR = SPEC["parameters"]["clear_rate"]
STICKY = SPEC["parameters"]["weather_persistence"]
if SPEC["parameters"]["release_delay"] != 1:
    raise ValueError("This scheduler requires next-clock delivery")
DEADLINES = (2, 4)
IDLE = -1
OUTCOMES = ("outage", "censored", "faint", "bright")
RULES = ("fixed", "myopic", "rolling", "contingent")
LATENTS = tuple(product(range(2), (0, 1), (0.82, 1.30), (-0.12, 0.17)))
PRIOR = tuple((0.51 if kind == 0 else 0.49) / 8 for kind, _, _, _ in LATENTS)
SCENARIOS = {
    "calibrated_visibility": (CLEAR, STICKY, PRIOR),
    "persistent_cloud": (0.65, 0.80, normalize(
        tuple(p * (1.3 if phase else 0.7) * (1.2 if amplitude < 1 else 0.8)
              for p, (_, phase, amplitude, _) in zip(PRIOR, LATENTS)))),
}


def weather_forecast(p_clear, stationary=CLEAR, persistence=STICKY):
    return persistence * p_clear + (1 - persistence) * stationary


def retry_value(stationary, persistence, alternative, fallback):
    return weather_forecast(0.0, stationary, persistence) * (alternative - fallback)


def cdf(value, center, sigma):
    return 0.5 * (1 + erf((value - center) / (sigma * sqrt(2))))


@cache
def photometry(t, action):
    target, band = divmod(action, 2)
    results = []
    for kind, phase, amplitude, color in LATENTS:
        age = t + phase + 0.35 * target
        decay = 0.62 if kind == 0 else 0.14
        band_shift = (0.20 if kind == 0 else -0.16) + color
        center = amplitude * exp(-decay * age) * (1 + band_shift if band else 1 - band_shift)
        threshold, separator = ((0.26, 0.53) if band else (0.23, 0.58))
        c_lo, c_hi = cdf(threshold, center, 0.14), cdf(separator, center, 0.14)
        results.append((c_lo, c_hi - c_lo, 1 - c_hi))
    return tuple(tuple(row[i] for row in results) for i in range(3))


def class_post(weights):
    return sum(weights[:8]), sum(weights[8:])


def terminal_decision(weights):
    p = class_post(weights)
    label = int(p[1] > p[0])
    if 1 - p[label] > ABSTAIN:
        return "abstain", ABSTAIN
    return label, 1 - p[label]


def actions(t, remaining):
    return (IDLE, *(2 * source + band for source in range(2) for band in range(2)
                    if remaining and t + 1 <= DEADLINES[source]))


def observe(t, beliefs, clear, action, outcome):
    if action == IDLE:
        return 1.0, beliefs, weather_forecast(clear)
    if outcome == 0:
        return 1 - clear, beliefs, weather_forecast(0.0)
    source = action // 2
    prior = beliefs[source]
    law = photometry(t, action)[outcome - 1]
    mass = sum(p * q for p, q in zip(prior, law))
    if mass == 0:
        return 0.0, beliefs, weather_forecast(1.0)
    after = list(beliefs)
    after[source] = posterior(prior, law)
    return clear * mass, tuple(after), weather_forecast(1.0)


def deadline_risk(t, beliefs):
    return sum(terminal_decision(beliefs[i])[1] for i, due in enumerate(DEADLINES) if due == t)


def possible_outcomes(t, beliefs, clear, action):
    for outcome in range(1 if action == IDLE else len(OUTCOMES)):
        mass, after, next_clear = observe(t, beliefs, clear, action, outcome)
        if mass > 0:
            yield mass, after, next_clear


@cache
def fixed_sequences(t, remaining):
    if t == max(DEADLINES):
        return ((),)
    return tuple((action, *later) for action in actions(t, remaining)
                 for later in fixed_sequences(t + 1, remaining - int(action != IDLE)))


@cache
def sequence_risk(t, beliefs, clear, sequence):
    locked = deadline_risk(t, beliefs)
    if not sequence:
        return locked
    action, *rest = sequence
    return locked + FEE * (action != IDLE) + sum(
        mass * sequence_risk(t + 1, after, next_clear, tuple(rest))
        for mass, after, next_clear in possible_outcomes(t, beliefs, clear, action))


def best_fixed(t, beliefs, clear, remaining):
    return min(fixed_sequences(t, remaining),
               key=lambda seq: (sequence_risk(t, beliefs, clear, seq), seq))


@cache
def adaptive(t, beliefs, clear, remaining):
    locked = deadline_risk(t, beliefs)
    if t == max(DEADLINES):
        return locked, IDLE
    choices = []
    for action in actions(t, remaining):
        use = int(action != IDLE)
        value = FEE * use + sum(
            mass * adaptive(t + 1, after, next_clear, remaining - use)[0]
            for mass, after, next_clear in possible_outcomes(t, beliefs, clear, action))
        choices.append((locked + value, action))
    return min(choices)


def choose(t, beliefs, clear, remaining, rule, committed):
    if rule == "fixed":
        return committed[t]
    if rule == "rolling":
        return best_fixed(t, beliefs, clear, remaining)[0]
    if rule == "contingent":
        return adaptive(t, beliefs, clear, remaining)[1]
    return min(actions(t, remaining), key=lambda action: (
        FEE * (action != IDLE) + sum(
            mass * sum(terminal_decision(after[i])[1] for i, due in enumerate(DEADLINES) if t < due)
            for mass, after, _ in possible_outcomes(t, beliefs, clear, action)), action))


def make_world(seed, scenario):
    clear, sticky, population = SCENARIOS[scenario]
    latents = tuple(rng(seed, "source", i).choices(range(len(LATENTS)), population)[0] for i in range(2))
    weather = []
    outcomes = {}
    for t in range(max(DEADLINES)):
        probability = weather_forecast(weather[-1], clear, sticky) if weather else clear
        weather.append(rng(seed, "weather", t).random() < probability)
        for action in range(4):
            if not weather[-1]:
                outcomes[t, action] = 0
                continue
            response = [row[latents[action // 2]] for row in photometry(t, action)]
            outcomes[t, action] = 1 + rng(seed, "flux-band", t, action).choices(range(3), response)[0]
    return latents, weather, outcomes


def run_policy(outcomes, rule):
    beliefs, clear = (PRIOR, PRIOR), CLEAR
    committed = best_fixed(0, beliefs, clear, CAP) if rule == "fixed" else ()
    remaining = CAP
    inbox = []
    pending_action = IDLE
    decisions = []
    trace = []
    for t in range(max(DEADLINES) + 1):
        available = released(inbox, t)
        inbox = [entry for entry in inbox if entry["available_at"] > t]
        if t:
            outcome = OUTCOMES.index(available[0]["status"]) if available else 0
            _, beliefs, clear = observe(t - 1, beliefs, clear, pending_action, outcome)
        for i, due in enumerate(DEADLINES):
            if due == t:
                decisions.append({"source": i, "deadline": t, "p_class": class_post(beliefs[i]),
                                  "decision": terminal_decision(beliefs[i])[0]})
        if t == max(DEADLINES):
            trace.append({"t": t, "released": available, "exposure": None, "clear_prior": clear})
            break
        action = choose(t, beliefs, clear, remaining, rule, committed)
        pending_action = action
        if action != IDLE:
            remaining -= 1
            inbox.append({"taken_at": t, "available_at": t + 1, "source": action // 2,
                          "band": action % 2, "status": OUTCOMES[outcomes[t, action]]})
        trace.append({"t": t, "released": available, "exposure": None if action == IDLE else action,
                      "clear_prior": clear})
    return decisions, trace, CAP - remaining


def world(seed, scenario):
    latents, weather, outcomes = make_world(seed, scenario)
    labels = [LATENTS[i][0] for i in latents]
    scores = {}
    recovery = {}
    public = {}
    for rule in RULES:
        decisions, trace, used = run_policy(outcomes, rule)
        scores[rule] = FEE * used + sum(
            ABSTAIN if decision["decision"] == "abstain" else int(decision["decision"] != labels[i])
            for i, decision in enumerate(decisions))
        recovery[rule] = -sum(log(decision["p_class"][labels[i]])
                              for i, decision in enumerate(decisions)) / len(labels)
        public[rule] = {"schedule": trace, "decisions": decisions}
    return {"scores": scores, "recovery": recovery, "public": public, "truth": {
        "class": labels, "latents": [LATENTS[i] for i in latents], "weather": weather}}


def microcase():
    return {"clear_after_outage": weather_forecast(0.0, 0.75, 0.6),
            "retry_value": retry_value(0.75, 0.6, 0.50, 0.20)}
