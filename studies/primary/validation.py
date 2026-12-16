"""Finite-law telescope oracle with rational path masses and implemented policies."""
from fractions import Fraction
from itertools import product
from math import prod
from random import Random


def _weather(p):
    keep = p["weather_persistence"]
    clear = p["clear_rate"]
    for path in product((False, True), repeat=4):
        probs = [clear] + [keep*w + (1-keep)*clear for w in path[:-1]]
        yield path, prod(q if w else 1-q for q, w in zip(probs, path))


def _accuracy(p, half):
    return [half + (p["accuracy"]-half)*(1-p[name])**t
            for t in range(4) for name in ("early_decay", "late_decay")]


def generate(seed, p):
    rng = Random(seed)
    paths, mass = zip(*_weather(p))
    weather = rng.choices(paths, mass)[0]
    pair = rng.getrandbits(2)
    truth = [pair >> 1, pair & 1]
    readings = [truth[i % 2] ^ int(rng.random() >= q) for i, q in enumerate(_accuracy(p, .5))]
    return dict(classes=truth, weather=list(weather), photometry=[readings[i:i+2] for i in range(0, 8, 2)])


def _outcomes(truth, d):
    abstain = d["labels"].count(None)
    wrong = sum(v is not None and v != truth[i] for i, v in enumerate(d["labels"]))
    count = len(d["exposures"]) - d["exposures"].count(-1)
    return wrong, abstain, count


def score(world, decision, p):
    wrong, abstain, used = _outcomes(world["classes"], decision)
    if used > p["capacity"]:
        raise ValueError("exposure limit")
    miss = sum(1-q if c else q for c, q in zip(world["classes"], decision["posteriors"], strict=True))
    return dict(score=wrong+abstain*p["abstention"]+used*p["exposure_cost"],
                recovery=miss/2, abstentions=abstain, exposures=used, incorrect=wrong)


def _enumerate(op, p):
    r = {k: Fraction(str(v)) for k, v in p.items()}
    accuracy = _accuracy(r, Fraction(1, 2))
    truth = list(product((0, 1), repeat=2))
    readings = {}
    for bits in product((0, 1), repeat=8):
        readings[bits] = [(c, prod(a if b == label else 1-a
                                    for b, label, a in zip(bits, c*4, accuracy))/4)
                          for c in truth]
    mass = [Fraction(0)]*6
    count = 0
    for weather, rain_mass in _weather(r):
        for bits, cases in readings.items():
            obs = op.observe(dict(weather=weather, photometry=list(zip(bits[::2], bits[1::2]))), p)
            arms = [op.decide(obs, p, op.SPEC[key]) for key in ("baseline", "proposal")]
            for c, conditional in cases:
                count += 1
                prob = rain_mass*conditional
                costs = []
                for arm in arms:
                    wrong, abstain, paid = _outcomes(c, arm)
                    costs.append(wrong+abstain*r["abstention"]+paid*r["exposure_cost"])
                a, b = costs
                mass[0] += prob
                mass[1] += prob*a
                mass[2] += prob*b
                mass[3] += prob*(a > b)
                mass[4] += prob*(a < b)
                mass[5] += prob*(arms[0] != arms[1])
    if mass[0] != 1 or count != 16384:
        raise ArithmeticError("path coverage")
    return dict(paths=count, rolling=float(mass[1]), contingent=float(mass[2]),
                gain=float(mass[1]-mass[2]), win=float(mass[3]), loss=float(mass[4]),
                distinct=float(mass[5]))


def diagnostics(op):
    return {f"{phase}_{k}": v for phase, update in op.SPEC["settings"].items()
            for k, v in _enumerate(op, op.SPEC["parameters"] | update).items()}
